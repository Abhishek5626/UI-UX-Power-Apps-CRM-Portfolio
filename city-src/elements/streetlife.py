# Street life for city.py: street trees in tree pits (Main Street + Harbour Road), lantern lamps, benches, ~26 people
# (people.py figures, colour variants) on the pavements, in Studio Square and on the promenade, 3 Indian street dogs
# (animals.py, fawn pariah coat, no collar) near the square and the promenade, and tree clusters in leftover block corners.
# Everything repeated is a COLLECTION INSTANCE of one template (people, dogs, lamps, benches, pits): cheap on the GPU.
# Plan metres in, world units out (x * mu). Use: counts, placed = add_street_life(root, mu, cross, inners, boxes, trees, ground_z)
import math, random, sys, os
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import ground as G
from ground import mat, lin, PAVE_Z
try:
    import PIL  # noqa: F401  (layout_plan draws its plan image with PIL; Blender's python has none: stub it as city.py does)
except ImportError:
    import types
    _s = types.ModuleType('PIL'); _s.Image = _s.ImageDraw = types.SimpleNamespace()
    _s.ImageFont = types.SimpleNamespace(truetype=lambda *a, **k: None); sys.modules['PIL'] = _s
import layout_plan as L

TREE_STEP, LAMP_STEP = 13.0, 19.5
KERB_TREE, KERB_LAMP, KERB_MIN = 1.3, 1.0, 1.0     # metres from the kerb face (props >= 1.0 m: Say Hello rule)
HERO = (4, 14)                                       # web/config.js heroStart: kept clear
DOG = dict(coat='#8E6C4C', muzzle='#5C4130', ear='#6A4B34', brow='#5E4430', collar='#8E6C4C')   # fawn pariah, no collar
_TPL = {}
ISLANDS = None   # city_fill sets city.py's kerbed islands (x0, y0, x1, y1, ..): exact kerb lines for kerb_dist


def hides_place(x, y, tall):   # blocks.py ok_tree rule: no crown in front of a place or its pin on screen (camera az -45)
    s, sn = math.sqrt(2), math.sin(math.radians(35))
    for nm, (px, py), f, k, s_ in L.PLACES:
        du = ((x + y) - (px + py)) / s
        dt, dp = (x - y) / s, (px - py) / s
        vt, vp = (y - x) / s * sn, (py - px) / s * sn
        if abs(du) < 8.5 and dt > dp - 6 and vt < vp + 13 and vt + tall > vp - 4.5:
            return True
    return False


def kerb_dist(x, y, r=1.0):
    """Metres from (x, y) to the kerb line: + on a kerbed island (pavement side), - on a carriageway (junctions included),
    99 off the street grid (promenade, beach). r = city.py R_CORNER."""
    if ISLANDS:
        best = -1e3
        for x0, y0, x1, y1, *_ in ISLANDS:
            qx, qy = abs(x - (x0 + x1) / 2) - ((x1 - x0) / 2 - r), abs(y - (y0 + y1) / 2) - ((y1 - y0) / 2 - r)
            best = max(best, -(math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r))
        if best > 0:
            return best
    for nm, ax, at, a0, a1, cw, pw in L.STREETS:   # streets that end at another street run on through its pavement gap (+7 m)
        u, v = (x, y) if ax == 'x' else (y, x)
        if a0 - 7 < u < a1 + 7 and abs(v - at) < cw / 2:
            return -(cw / 2 - abs(v - at))
    return 99.0


def _template(key, build):
    """Build once into a hidden collection (not linked to the scene); returns the collection to instance."""
    if key in _TPL:
        return _TPL[key]
    before = set(bpy.data.objects)
    build()
    col = bpy.data.collections.new('TPL_' + key)
    for o in set(bpy.data.objects) - before:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    _TPL[key] = col
    return col


def _inst(key, build, loc_w, heading_deg=0.0, name=None):
    e = bpy.data.objects.new(name or ('SL_' + key), None)
    e.instance_type, e.instance_collection = 'COLLECTION', _template(key, build)
    e.location, e.rotation_euler = loc_w, (0, 0, math.radians(heading_deg))
    bpy.context.scene.collection.objects.link(e)
    return e


def _bench(mu):
    m_w = mat('sl_bench_wood', lin('#6E5641'), 0.7, bump=0.3, bscale=200, wood=True, bevel=0.004 * mu / 0.2114)
    m_m = bpy.data.materials.get('lamp_charcoal') or mat('sl_bench_iron', lin('#34373A'), 0.55, bevel=0.002)
    bw, bm = bmesh.new(), bmesh.new()
    box = lambda b, x0, y0, z0, x1, y1, z1: G._prism(b, [(x0 * mu, y0 * mu), (x1 * mu, y0 * mu), (x1 * mu, y1 * mu), (x0 * mu, y1 * mu)], z0 * mu, z1 * mu)
    for i in range(3):   # seat slats (front faces -Y)
        box(bw, -0.8, -0.22 + i * 0.15, 0.42, 0.8, -0.1 + i * 0.15, 0.46)
    for i in range(2):   # back slats
        box(bw, -0.8, 0.2, 0.58 + i * 0.16, 0.8, 0.24, 0.7 + i * 0.16)
    for x in (-0.68, 0.68):
        box(bm, x - 0.03, -0.22, 0.0, x + 0.03, 0.2, 0.42)
        box(bm, x - 0.03, 0.2, 0.0, x + 0.03, 0.25, 0.9)
    for b, m, n in ((bw, m_w, 'bench_wood'), (bm, m_m, 'bench_iron')):
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); me.materials.append(m)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(n, me))


def _pit(mu):
    soil = mat('sl_pit_soil', lin('#4A433D'), 0.95, bump=0.9, bscale=180, fine=0.25, fscale=50, bevel=0.0)
    edge = mat('sl_pit_edge', lin('#5A5C5E'), 0.5, bump=0.1, bevel=0.002)
    b0, b1 = bmesh.new(), bmesh.new()
    s, t, z = 0.55, 0.06, PAVE_Z
    G._prism(b0, [(-s * mu, -s * mu), (s * mu, -s * mu), (s * mu, s * mu), (-s * mu, s * mu)], (z - 0.05) * mu, (z - 0.01) * mu)
    for r in ((-s - t, -s - t, s + t, -s), (-s - t, s, s + t, s + t), (-s - t, -s, -s, s), (s, -s, s + t, s)):   # iron grille frame
        G._prism(b1, [(r[0] * mu, r[1] * mu), (r[2] * mu, r[1] * mu), (r[2] * mu, r[3] * mu), (r[0] * mu, r[3] * mu)], (z - 0.02) * mu, (z + 0.008) * mu)
    for b, m, n in ((b0, soil, 'pit_soil'), (b1, edge, 'pit_edge')):
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); me.materials.append(m)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(n, me))


# people templates: the six audited specs + colour variants (all original). shortcut: 10 looks reused by instancing, add more for close-ups
LOOKS = {
    'A': ('A', {}), 'A2': ('A', dict(top_col='#7A3A2E', legs_col='#4A4A44', prop='none', arms=('swing_back', 'swing_fwd'))),
    'B': ('B', {}), 'B2': ('B', dict(top_col='#C08A2E', legs_col='#5A3A5E', stripes=())),
    'C': ('C', {}), 'C2': ('C', dict(top_col='#2E5E8A')),
    'D': ('D', {}), 'D2': ('D', dict(top_col='#5E7A4A', glasses=False)),
    'E': ('E', dict(balloon=False, prop='none', arms=('hang', 'hang'))),
    'F': ('F', {}),
}


def _person(look, mu):
    from people import make_person
    k, over = LOOKS[look]
    if k == 'F':
        over = dict(over, seat_h=0.45 * mu)
    make_person(k, (0, 0, 0), 0.0, G.TOWN_SCALE, **over)


def add_street_life(root, mu, cross, inners, boxes, block_trees, ground_z=None, seed=3):
    """cross = crossing centres [(x, y, ..)]; inners = block interior rects; boxes = filler lot rects; block_trees = trunk points (m);
    ground_z(x, y) -> (z metres, hit name) for the clusters (None = skip clusters). Returns (counts, placed list of (kind, x, y, r))."""
    rng = random.Random(seed)
    from blocks import _inst as tree_inst
    plots = [(c, n) for n, c, f, k, s in L.PLACES]
    H = L.PLOT / 2
    n = dict(tree=0, pit=0, lamp=0, bench=0, person=0, dog=0, cluster_tree=0)
    placed = []          # (kind, x, y, radius) in plan metres

    def free(x, y, r):
        return all(math.hypot(x - a, y - b) >= r + rr for k, a, b, rr in placed)

    def near_plot(x, y, m):
        return any(abs(x - c[0]) < H + m and abs(y - c[1]) < H + m for c, nm in plots)

    def door_clear(x, y, m):   # place doors sit mid-front of each plot
        return all(math.hypot(x - c[0], y - (c[1] - H)) >= m for c, nm in plots)

    def cross_clear(x, y, m):
        return all(math.hypot(x - c[0], y - c[1]) >= m for c in cross)

    streets = {s[0]: s for s in L.STREETS}

    def side_street_clear(x, at_y, m):   # stay off junction mouths (N-S streets crossing this E-W street)
        for nm, ax, at, a0, a1, cw, pw in L.STREETS:
            if ax == 'y' and a0 - 7 <= at_y <= a1 + 7 and abs(x - at) < cw / 2 + pw + m:   # +7: streets that END here (Centre Ave at Main St)
                return False
        return True

    on_ground = lambda x, y: ground_z is None or ground_z(x, y)[0] is not None   # past the ground bound there is nothing to stand on
    def W(x, y, z=None):   # world point on the real ground under (x, y) (square brick / promenade may differ from PAVE_Z)
        if z is None:
            z = (ground_z(x, y)[0] if ground_z else None) or PAVE_Z
        return Vector((x * mu, y * mu, z * mu))
    # ---- street trees in pits
    for nm, side_set in (('Main Street', (-1, 1)), ('Harbour Road', (-1, 1)), ('Market Lane', (-1, 1))):
        _, ax, at, a0, a1, cw, pw = streets[nm]
        for sd in side_set:
            y = at + sd * (cw / 2 + KERB_TREE)
            x = a0 + 6 + (TREE_STEP / 2 if sd > 0 else 0)
            while x < a1 - 6:
                ok = (side_street_clear(x, at, 2.5) and cross_clear(x, y, 5.0) and door_clear(x, y, 5.5) and not near_plot(x, y, 1.0)
                      and not hides_place(x, y, 5.0) and not (sd > 0 and nm == 'Main Street' and L.SQUARE[0] - 1 < x < L.SQUARE[2] + 1)
                      and math.hypot(x - HERO[0], y - HERO[1]) > 6 and free(x, y, 1.2) and on_ground(x, y)
                      and kerb_dist(x, y) >= 0.95)   # pit (0.61 half) + kerb body (0.24) on pavement only
                if ok:
                    tree_inst('tree%d' % rng.choice((3, 7, 11, 19)), root, (x, y, PAVE_Z - 0.01), rng.uniform(0.85, 1.05), rng.uniform(0, 6.28))
                    _inst('pit', lambda: _pit(mu), W(x, y, 0.0))
                    placed.append(('tree', x, y, 1.2)); n['tree'] += 1; n['pit'] += 1
                x += TREE_STEP
    # ---- lamps: alternating sides every LAMP_STEP on each street (19.5 m per side), >= 4 m from doors
    from lamp import make_lamp
    for nm in ('Main Street', 'Harbour Road'):
        _, ax, at, a0, a1, cw, pw = streets[nm]
        x, sd = a0 + 9, -1
        while x < a1 - 6:
            y = at + sd * (cw / 2 + KERB_LAMP)
            for dx in (0, 2, -2, 4, -4):
                xx = x + dx
                if (side_street_clear(xx, at, 1.0) and cross_clear(xx, y, 3.0) and door_clear(xx, y, 4.0) and not near_plot(xx, y, 0.6)
                        and free(xx, y, 1.4) and math.hypot(xx - HERO[0], y - HERO[1]) > 4 and on_ground(xx, y)):
                    _inst('lamp', lambda: make_lamp((0, 0, 0), 0.0, G.TOWN_SCALE, 'lantern', lit=True), W(xx, y))
                    placed.append(('lamp', xx, y, 0.4)); n['lamp'] += 1
                    break
            x += LAMP_STEP / 2; sd = -sd
    # ---- benches (face -Y = toward the camera): square edges, Main Street, promenade
    sq = L.SQUARE
    benches = [(sq[0] + 3.0, sq[1] + 3.5, 0), (sq[2] - 3.0, sq[1] + 3.5, 0), (sq[0] + 1.5, sq[1] + 10.5, -90), (sq[2] - 1.5, sq[1] + 10.5, 90),
               (-75, 5.4, 0), (75, -5.4, 180), (-30, (L.COAST_Y + L.BEACH_Y) / 2 + 0.6, 0), (40, (L.COAST_Y + L.BEACH_Y) / 2 + 0.6, 0)]
    seats = []
    for bx, by, hd in benches:
        if free(bx, by, 1.2) and cross_clear(bx, by, 3) and not near_plot(bx, by, 0.5) and math.hypot(bx - HERO[0], by - HERO[1]) > 4:
            e = _inst('bench', lambda: _bench(mu), W(bx, by), hd)
            placed.append(('bench', bx, by, 1.0)); n['bench'] += 1; seats.append((bx, by, hd, e.location.z / mu))
    # ---- people: walkers along pavements (heading along the street), standers + sitters in the square and on the promenade
    spots = []
    for nm in ('Main Street', 'Harbour Road', 'Market Lane'):
        _, ax, at, a0, a1, cw, pw = streets[nm]
        for sd in (-1, 1):
            band = (cw / 2 + KERB_MIN + 0.3, cw / 2 + pw - 0.5)
            k = {'Main Street': 4, 'Harbour Road': 3, 'Market Lane': 2}[nm]
            for _ in range(k):
                spots.append(('walk', rng.uniform(-95, 75), at + sd * rng.uniform(*band), rng.choice((90, -90))))
    for _ in range(5):
        spots.append(('stand', rng.uniform(sq[0] + 2, sq[2] - 2), rng.uniform(sq[1] + 2, sq[3] - 3), rng.uniform(-60, 60)))
    pz = (L.COAST_Y + L.BEACH_Y) / 2
    for _ in range(4):
        spots.append(('walk', rng.uniform(-75, 65), pz + rng.uniform(-1.2, 0.6), rng.choice((90, -90))))
    walk_looks, stand_looks = ['A', 'A2', 'B', 'B2', 'E'], ['C', 'C2', 'D', 'D2']
    for kind, x, y, hd in spots:
        for _try in range(6):
            if (free(x, y, 1.0) and cross_clear(x, y, 2.5) and door_clear(x, y, 2.5) and not near_plot(x, y, 0.3)
                    and math.hypot(x - HERO[0], y - HERO[1]) > 3 and side_street_clear(x, y if kind == 'walk' else 1e9, 0.5) and on_ground(x, y)):
                break
            x += rng.uniform(-4, 4)
        else:
            continue
        look = rng.choice(walk_looks if kind == 'walk' else stand_looks)
        _inst('p_' + look, lambda lk=look: _person(lk, mu), W(x, y), hd)
        placed.append(('person', x, y, 0.4)); n['person'] += 1
        if kind == 'walk' and rng.random() < 0.25 and free(x + 0.0, y + 0.7 * (1 if y < 0 else -1), 0.4):   # a pair walking together
            y2 = y + 0.7 * (1 if y < 0 else -1)
            lk2 = rng.choice([l for l in walk_looks if l != look])
            _inst('p_' + lk2, lambda lk=lk2: _person(lk, mu), W(x + 0.3, y2), hd)
            placed.append(('person', x + 0.3, y2, 0.4)); n['person'] += 1
    for bx, by, hd, bz in seats[:3]:   # sitters: spec F on the seat front edge (floor point under the hips)
        off = Vector((0.25, -0.12, 0)); off.rotate(__import__('mathutils').Euler((0, 0, math.radians(hd))))
        _inst('p_F', lambda: _person('F', mu), W(bx + off.x, by + off.y, bz), hd)   # floor z of the bench: a ray there would land on the seat
        n['person'] += 1
    # ---- street dogs: near the square and on the promenade
    from animals import make_animal
    for kx, ky, hd, pose in ((sq[2] + 2.0, sq[1] + 1.2, -30, 'sit'), (sq[0] - 1.5, -4.6, 70, 'stand'), (-10, pz + 0.4, -100, 'stand')):
        for _try in range(6):
            if free(kx, ky, 0.8) and cross_clear(kx, ky, 2.0) and not near_plot(kx, ky, 0.3) and math.hypot(kx - HERO[0], ky - HERO[1]) > 2.5:
                break
            kx += 1.5
        _inst('dog_' + pose, lambda p=pose: make_animal('dog', (0, 0, 0), 0.0, G.TOWN_SCALE, pose=p, colours=DOG), W(kx, ky), hd)
        placed.append(('dog', kx, ky, 0.6)); n['dog'] += 1
    # ---- tree clusters in leftover block corners (soft ground only, away from lots, plots and other trunks)
    if ground_z:
        for q in inners:
            for cx, cy in ((q[0] + 2.4, q[1] + 2.4), (q[2] - 2.4, q[1] + 2.4), (q[0] + 2.4, q[3] - 2.4), (q[2] - 2.4, q[3] - 2.4)):
                got = 0
                for j in range(rng.randint(2, 3)):
                    x, y = cx + rng.uniform(-1.4, 1.4), cy + rng.uniform(-1.4, 1.4)
                    if not (q[0] + 1.4 < x < q[2] - 1.4 and q[1] + 1.4 < y < q[3] - 1.4):
                        continue
                    if near_plot(x, y, 2.0 + 1.8) or any(b[0] - 1.8 < x < b[2] + 1.8 and b[1] - 1.8 < y < b[3] + 1.8 for b in boxes):
                        continue
                    if any(math.hypot(x - a, y - b) < 3.2 for a, b in block_trees) or hides_place(x, y, 5.0) or not free(x, y, 2.0):
                        continue
                    z, hit = ground_z(x, y)
                    if not hit or not hit.startswith(('blk_lawn', 'blk_bed', 'blk_base')):
                        continue
                    tree_inst('tree%d' % rng.choice((3, 7, 11, 19)), root, (x, y, z - 0.01), rng.uniform(0.75, 1.1), rng.uniform(0, 6.28))
                    block_trees.append((x, y)); placed.append(('tree', x, y, 1.0)); n['cluster_tree'] += 1; got += 1
    return n, placed


if __name__ == '__main__':   # small test: Main Street west of the square at walk scale (<= 400 px, 16 samples)
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != 'CPU'
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = 'GPU', 16, True
    sc.view_settings.view_transform = 'AgX'
    MU = G.TOWN_SCALE / G.ADULT_M
    ROOT = bpy.data.objects.new('city', None); sc.collection.objects.link(ROOT); ROOT.scale = (MU,) * 3
    G.make_pavement((-40, 3.5, 20, 6.5), parent=ROOT); G.make_pavement((-40, -6.5, 20, -3.5), parent=ROOT)
    G.make_pavement((L.SQUARE[0], L.SQUARE[1], L.SQUARE[2], L.SQUARE[3]), parent=ROOT)
    import time
    t0 = time.time()
    n, placed = add_street_life(ROOT, MU, [(3.9, 0), (-40, 5)], [], [], [], None)
    print('STREETLIFE counts', n, 'build %.0f s' % (time.time() - t0))
    assert n['tree'] >= 10 and n['lamp'] >= 10 and 20 <= n['person'] <= 34 and n['dog'] == 3, n
    for k, x, y, r in placed:   # nothing on a carriageway
        for nm, ax, at, a0, a1, cw, pw in L.STREETS:
            if ax == 'x' and a0 < x < a1:
                assert abs(y - at) > cw / 2 + 0.2, (k, x, y, nm)
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
    bg = next(nn for nn in w.node_tree.nodes if nn.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = lin('#D8DADF'); bg.inputs['Strength'].default_value = 0.3
    l = bpy.data.lights.new('SUN', 'SUN'); l.energy = 7.3; o = bpy.data.objects.new('SUN', l); sc.collection.objects.link(o)
    o.rotation_euler = (math.radians(45), 0, math.radians(43))
    EL, AZ = math.radians(35), math.radians(-45)
    VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))
    cd = bpy.data.cameras.new('cam'); cd.type, cd.ortho_scale, cd.clip_end = 'ORTHO', 30 * MU, 600
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam)
    cam.location = Vector((-6 * MU, 6 * MU, 0)) + VIEW * 200
    cam.rotation_euler = (-VIEW).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 400, 300
    if argv:
        sc.render.filepath = argv[0]
        bpy.ops.render.render(write_still=True)
