# City step 8 (called from city.py after the cache load + ground checks): every PLACEHOLDER_mass box becomes a filler house
# (fillers.py) on its own pad, then street life (streetlife.py). Not inside the cached ground block, so the cache stays valid.
# Checks: no PLACEHOLDER_ left, filler max height < the lowest place, fillers + street life sit on the ground (<= 3 cm),
# nothing on a carriageway. Returns stats; writes city_blends/fill_points.json (filler south-wall points for the probes).
import math, json, os
import bpy
from mathutils import Vector
import layout_plan as L
import fillers as F
import streetlife as SL
from streetlife import add_street_life
from ground import PAVE_Z


def _top(col, MU):
    """Building top of a place (metres): its meshes minus pin, sign, balloon and halo parts."""
    zs = [max((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in col.all_objects
          if o.type == 'MESH' and not o.name.lower().startswith(('pin', 'sign', 'balloon', 'halo', 'plot', 'string'))]
    return max(zs) / MU if zs else None


def run(sc, ROOT, MU, islands, cross, placed, out_dir):
    inv = ROOT.matrix_world.inverted()
    boxes = []
    for o in [o for o in ROOT.children_recursive if o.name.startswith('PLACEHOLDER_mass')]:
        pts = [inv @ (o.matrix_world @ Vector(c)) for c in o.bound_box]
        boxes.append((min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts)))
        bpy.data.objects.remove(o, do_unlink=True)
    left = [o.name for o in bpy.data.objects if o.name.startswith('PLACEHOLDER_')]
    assert not left, left[:5]
    tops = {k: _top(bpy.data.collections[k], MU) for k in placed}
    low = min([t for t in tops.values() if t] or [99])
    F.MAX_H = min(F.MAX_H, low - 0.45)   # cap, not assert: tallest filler ~0.45 m under the lowest place (Nike 5.51 m)   # fillers stay under the lowest place roofline
    dg = bpy.context.evaluated_depsgraph_get()

    def ground_z(x, y):
        q = Vector((x * MU, y * MU, 12 * MU))
        for _ in range(12):   # skip anything over 1 m (crowns, pins, lamp heads): the first hit below is the ground
            h = sc.ray_cast(dg, q, Vector((0, 0, -1)))
            if not h[0]:
                return None, None
            if h[1].z / MU < 1.0:
                return h[1].z / MU, h[4].name
            q = h[1] - Vector((0, 0, 1e-4))
        return None, None

    # ground under every lot (before building): pads must be flush
    off = []
    for b in boxes:
        for x, y in ((b[0] + 0.2, b[1] + 0.2), (b[2] - 0.2, b[1] + 0.2), (b[0] + 0.2, b[3] - 0.2), (b[2] - 0.2, b[3] - 0.2)):
            z, hit = ground_z(x, y)
            if z is None or abs(z - PAVE_Z) > 0.03:
                off.append((round(x, 1), round(y, 1), z and round(z, 3), hit))
    built, hs, pts, hs_low = [], [], [], []
    for i, b in enumerate(sorted(boxes, key=lambda b: (round(b[1]), b[0]))):
        cx, cy, w, d = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, b[2] - b[0], b[3] - b[1]
        avoid = {tuple(c.split('|')) for (x, y, c) in built if math.hypot(x - cx, y - cy) < 18}
        r = F.make_filler(w, d, 1009 + i * 53, (cx, cy, PAVE_Z), ROOT, avoid=avoid)
        r.name = 'FILLER_%03d' % i
        built.append((cx, cy, r['combo'])); hs.append(r['h'])
        if not r.get('tall'):
            hs_low.append(r['h'])   # tall lots (fillers.py: >= 18 m from every place, off the pins) may pass the lowest place
        pts.append([cx * MU, (b[1] + 1.4) * MU, 1.4 * MU])   # a point on the south wall (house front at lot front + setback)
    nb_same = sum(1 for i, a in enumerate(built) for c in built[i + 1:] if math.hypot(a[0] - c[0], a[1] - c[1]) < 18 and a[2] == c[2])
    trees = [((inv @ o.matrix_world.translation).x, (inv @ o.matrix_world.translation).y) for o in ROOT.children_recursive
             if o.name.split('.')[0] == 'tree_branch']
    inners = [(x0 + (s[3][6] if s[3] else 0) + 0.5, y0 + (s[0][6] if s[0] else 0) + 0.5, x1 - (s[1][6] if s[1] else 0) - 0.5,
               y1 - (s[2][6] if s[2] else 0) - 0.5) for x0, y0, x1, y1, s in islands]
    SL.ISLANDS = islands   # exact kerb lines for streetlife.kerb_dist (pits on pavement only)
    n, life = add_street_life(ROOT, MU, cross, inners, boxes, trees, ground_z)
    # checks after placement: street-life ground under each prop (props hidden from the rays), nothing on a carriageway
    sl = [o for o in sc.objects if o.name.startswith('SL_')]
    for o in sl:
        o.hide_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    floating, on_road = [], []
    for o in sl:
        x, y, zo = (o.location / MU)[:]
        if o.name.startswith('SL_pit'):
            continue   # pits are modelled at PAVE_Z with location z 0
        z, hit = ground_z(x, y)
        if z is None or abs(z - zo) > 0.03:
            floating.append((o.name, round(x, 1), round(y, 1), z and round(z, 3), round(zo, 3), hit))
    for k, x, y, rr in life:
        if SL.kerb_dist(x, y) < 0.25:   # junction mouths included (the old per-street test missed streets that end at another)
            on_road.append((k, round(x, 1), round(y, 1), round(SL.kerb_dist(x, y), 2)))
    for o in sl:
        o.hide_viewport = False
    import time
    t_d = time.time()
    if '--no-density' not in __import__('sys').argv:   # 28 Dec density pass: courts, people, parked vehicles, lights, trees, boats
        import density
        st_d = density.run(sc, ROOT, MU, inners, boxes, life, ground_z, cross)
        print('CITY density pass %.0f s' % (time.time() - t_d))
    json.dump({'filler_south_points_world': pts}, open(os.path.join(out_dir, 'fill_points.json'), 'w'))
    st = dict(fillers=len(built), filler_h=(round(min(hs), 2), round(max(hs), 2)), place_tops={k: round(v, 2) for k, v in tops.items() if v},
              lowest_place=round(low, 2), same_combo_neighbours=nb_same, lots_off_ground=off[:6], life=n,
              life_floating=floating[:6], life_on_road=on_road[:6], density=locals().get('st_d'))
    # close-up target: the filler lot within 14 m of Main Street with the most people + street trees within 11 m
    ppl = [(x, y) for k, x, y, r in life if k in ('person', 'dog', 'tree', 'lamp', 'bench')]
    st['view'] = max(((x, y) for x, y, c in built if abs(y) < 14 and -60 < x < 60),
                     key=lambda p: sum(math.hypot(p[0] - a, p[1] - b) < 11 for a, b in ppl), default=(62, 2))
    print('CITY s8 fill', st)
    if max(hs_low or [0]) >= low or on_road or floating or off:   # report, never kill a render run
        print('CITY s8 fill CHECK FAILED', st)
    return st
