# r5 fixes (29 Dec audit of the r4b finals). Called from city.py after city_fill, before the shots. Outside the ground cache.
# 1 Studio Square: the herringbone (8 mm joints, < 1 px) read as a blank beige plaza -> a large-format stone paving shader sized for
#   the views (1.2 x 0.6 m slabs, 4 cm joints, per-slab tone, dark border band, a ring medallion at the centre, wear on the door path
#   and grime at the edges) + low edge features (bollards on the Main Street side, benches, planters) + 9 people. The middle
#   (hero start, door path) stays open.
# 2 street / arrival: pedestrians on the pavements and cars driving in the lanes (left-hand traffic), placed inside each frame.
# 3 life: camera nudged (screen shift / width) so no person or vehicle straddles the frame edge.
import math, random
import bpy
from mathutils import Vector
import numpy as np
import ground as G
from ground import lin, PAVE_Z
import layout_plan as L
import streetlife as SL
import density as DN

DOOR = (-2.6, 2.6)            # door path x band (studio door at x 0) kept open from Main Street to the plot
HERO_R = 4.5                  # hero start (SL.HERO) kept open


def _paving_mat(mu):
    """Large-format stone on world metres: brick texture slabs + border band + rings + wear + grime."""
    m = bpy.data.materials.new('r5_square_stone')
    m.use_nodes = True
    nt = m.node_tree
    N, Ln = nt.nodes, nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 0.72
    x0, y0, x1, y1 = L.SQUARE
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def node(t, **kw):
        n = N.new(t)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def math_(op, a, bb=None, c=None):
        n = node('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, bb, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                Ln.new(v, n.inputs[i])
        return n.outputs[0]

    def mix(fac, a, bb):
        n = node('ShaderNodeMix', data_type='RGBA')
        for i, v in ((0, fac), (6, a), (7, bb)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            elif isinstance(v, tuple):
                n.inputs[i].default_value = v
            else:
                Ln.new(v, n.inputs[i])
        return n.outputs[2]

    geo = node('ShaderNodeNewGeometry')
    met = node('ShaderNodeVectorMath', operation='SCALE')
    Ln.new(geo.outputs['Position'], met.inputs[0]); met.inputs['Scale'].default_value = 1.0 / mu   # world -> metres
    sep = node('ShaderNodeSeparateXYZ'); Ln.new(met.outputs[0], sep.inputs[0])
    X, Y = sep.outputs[0], sep.outputs[1]
    c = lambda h: tuple(lin(h))   # lin() is already RGBA
    # slabs: running bond, 1.2 x 0.6 m, 4 cm joints; per-slab tone between two stones
    br = node('ShaderNodeTexBrick', offset=0.5, offset_frequency=2, squash=1.0, squash_frequency=2)
    Ln.new(met.outputs[0], br.inputs['Vector'])
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 1.2
    br.inputs['Row Height'].default_value = 0.6
    br.inputs['Mortar Size'].default_value = 0.04
    br.inputs['Mortar Smooth'].default_value = 0.3
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Color1'].default_value = c('#8C8A82')
    br.inputs['Color2'].default_value = c('#74726B')
    br.inputs['Mortar'].default_value = c('#4C4A46')
    slab_col, joint = br.outputs['Color'], br.outputs['Fac']
    # border band 0.9 m inside the pale edge: darker granite slabs (same joints)
    dx = math_('MINIMUM', math_('SUBTRACT', X, x0), math_('SUBTRACT', x1, X))
    dy = math_('MINIMUM', math_('SUBTRACT', Y, y0), math_('SUBTRACT', y1, Y))
    de = math_('MINIMUM', dx, dy)                                   # metres to the square edge
    band = math_('SUBTRACT', 1.0, math_('GREATER_THAN', de, 1.2))   # 1 inside the band
    band_col = mix(joint, c('#5F5D58'), c('#46443F'))
    col = mix(band, slab_col, band_col)
    # medallion: two dark rings round the square centre (r 2.9-3.3 and 1.1-1.35 m) + a lighter disc inside the small ring
    r = math_('SQRT', math_('ADD', math_('POWER', math_('SUBTRACT', X, cx), 2), math_('POWER', math_('SUBTRACT', Y, cy), 2)))
    ring1 = math_('MULTIPLY', math_('GREATER_THAN', r, 2.9), math_('LESS_THAN', r, 3.3))
    ring2 = math_('MULTIPLY', math_('GREATER_THAN', r, 1.1), math_('LESS_THAN', r, 1.35))
    disc = math_('LESS_THAN', r, 1.1)
    col = mix(disc, col, c('#9C978C'))
    col = mix(math_('ADD', ring1, ring2), col, c('#4E4C47'))
    # wear: soft lighter polish along the door path + blotchy noise; grime: darker 0.5 m inside the edge
    nz = node('ShaderNodeTexNoise'); Ln.new(met.outputs[0], nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 0.45; nz.inputs['Detail'].default_value = 4.0
    blot = math_('MULTIPLY', math_('SUBTRACT', nz.outputs['Fac'], 0.5), 0.5)       # -0.25..0.25
    path = math_('MAXIMUM', math_('SUBTRACT', 1.0, math_('MULTIPLY', math_('ABSOLUTE', X), 0.45)), 0.0)   # 1 on x 0, 0 beyond 2.2 m
    wear = math_('MAXIMUM', math_('ADD', math_('MULTIPLY', path, 0.22), blot), 0.0)
    col = mix(math_('MULTIPLY', wear, math_('SUBTRACT', 1.0, joint)), col, c('#A39E92'))
    grime = math_('MULTIPLY', math_('SUBTRACT', 1.0, math_('MINIMUM', math_('DIVIDE', de, 0.6), 1.0)), 0.35)
    col = mix(grime, col, c('#3E3C38'))
    # fine speckle (close-ups) as a value jitter
    sp = node('ShaderNodeTexNoise'); Ln.new(met.outputs[0], sp.inputs['Vector'])
    sp.inputs['Scale'].default_value = 30.0
    col = mix(math_('MULTIPLY', sp.outputs['Fac'], 0.18), col, c('#5A5852'))
    Ln.new(col, b.inputs['Base Color'])
    # joints recessed: bump from the mortar mask
    bump = node('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35; bump.inputs['Distance'].default_value = 0.004 * mu
    Ln.new(math_('SUBTRACT', 1.0, joint), bump.inputs['Height'])
    Ln.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def _bollard(mu):
    b = DN._B(mu)
    b.cyl(DN._m('bollard', '#3A3D40', 0.5, 0.004), (0, 0, PAVE_Z), 0.09, 0.78, seg=16)
    b.cyl(DN._m('bollard_band', '#C9C2B6', 0.5, 0.002), (0, 0, PAVE_Z + 0.62), 0.095, 0.06, seg=16)
    b.finish('bollard')


def _planter(mu):
    """Long low stone planter 2.2 x 0.8 m, 0.45 m high, three clipped shrubs."""
    b = DN._B(mu)
    b.box(DN._m('edge', '#C9C2B6', 0.7, 0.01), -1.1, -0.4, PAVE_Z, 1.1, 0.4, PAVE_Z + 0.45)
    b.box(DN._m('pl_soil', '#4A433D', 0.95, 0.0), -1.0, -0.3, PAVE_Z + 0.45, 1.0, 0.3, PAVE_Z + 0.47)
    for i, x in enumerate((-0.62, 0.0, 0.62)):
        b.ball(DN._m('shrub%d' % (i % 2), ('#4F6E3E', '#5E7E46')[i % 2], 0.8, 0.0), (x, 0, PAVE_Z + 0.62), 0.3 + 0.04 * (i % 2), squash=0.85)
    b.finish('sq_planter')


def run(sc, root, mu, cams, cross, seed=55):
    rng = random.Random(seed)
    bpy.context.view_layer.update()
    n = dict(square_mats=0, bollard=0, bench=0, planter=0, person=0, car=0)
    occ = [(o.location.x / mu, o.location.y / mu) for o in sc.objects if o.name.startswith(('SL_', 'DN_'))]
    veh = [(o.location.x / mu, o.location.y / mu) for o in sc.objects if o.name.startswith('DN_') and o.name[3:].startswith(('car', 'sc#', 'cycle'))]
    dg = bpy.context.evaluated_depsgraph_get()

    def ground_z(x, y):   # city_fill.ground_z: first hit under 1 m
        q = Vector((x * mu, y * mu, 12 * mu))
        for _ in range(12):
            h = sc.ray_cast(dg, q, Vector((0, 0, -1)))
            if not h[0]:
                return None
            if h[1].z / mu < 1.0:
                return h[1].z / mu
            q = h[1] - Vector((0, 0, 1e-4))
        return None

    def free(x, y, r):
        return all(math.hypot(x - a, y - b) >= r for a, b in occ)

    def inst(key, build, x, y, hd=0.0, z=None):
        z = ground_z(x, y) if z is None else z
        SL._inst(key, build, Vector((x * mu, y * mu, (PAVE_Z if z is None else z) * mu)), hd, name='R5_' + key)
        occ.append((x, y))

    def person(x, y, hd, look=None, z=None):
        look = look or rng.choice(['A', 'A2', 'B', 'B2', 'C', 'C2', 'D', 'D2'])
        inst('p_' + look, lambda lk=look: SL._person(lk, mu), x, y, hd, z)
        n['person'] += 1

    # ---- 1a square paving: every herringbone brick mesh inside the square gets the stone shader
    sx0, sy0, sx1, sy1 = L.SQUARE
    stone = _paving_mat(mu)
    for o in sc.objects:
        if o.type != 'MESH' or not o.name.startswith('gk_brick'):
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if sx0 - 0.5 <= min(v.x for v in bb) / mu and max(v.x for v in bb) / mu <= sx1 + 0.5 and sy0 - 0.5 <= min(v.y for v in bb) / mu \
                and max(v.y for v in bb) / mu <= sy1 + 0.5:
            o.data.materials.clear(); o.data.materials.append(stone); n['square_mats'] += 1
    # ---- 1b edge features (all under 1 m: nothing hides the studio). Bollards on the Main Street side, door path left open
    x = sx0 + 1.0
    while x <= sx1 - 1.0:
        if not (DOOR[0] - 0.4 < x < DOOR[1] + 0.4) and free(x, sy0 + 0.75, 0.6):
            inst('bollard', lambda: _bollard(mu), x, sy0 + 0.75, z=0.0); n['bollard'] += 1
        x += 1.6
    for xe, hd in ((sx0 + 1.3, 90), (sx1 - 1.3, 270)):   # benches face into the square, a planter between each pair
        for k, y in enumerate((sy0 + 6.0, sy0 + 9.0, sy0 + 12.0)):
            if k == 1:
                if free(xe, y, 1.2):
                    inst('sq_planter', lambda: _planter(mu), xe, y, 90, z=0.0); n['planter'] += 1
                continue
            if free(xe, y, 1.2):
                z = ground_z(xe, y)
                inst('bench', lambda: SL._bench(mu), xe, y, hd, z=z); n['bench'] += 1
                if k == 0:   # a sitter on the first bench of each side (seat offset (0.25, -0.12) rotated with the bench)
                    a = math.radians(hd)
                    person(xe + 0.25 * math.cos(a) + 0.12 * math.sin(a), y + 0.25 * math.sin(a) - 0.12 * math.cos(a), hd, look='F', z=z)
    # ---- 1c people: a group of 3, a pair talking, 3 walkers; never on the door path or the hero start
    def open_ok(x, y):
        return not (DOOR[0] < x < DOOR[1]) and math.hypot(x - SL.HERO[0], y - SL.HERO[1]) > HERO_R and free(x, y, 1.0)
    a0 = rng.uniform(0, 6.28)
    for i in range(3):
        a = a0 + i * 2.09
        px, py = -8.0 + 0.6 * math.cos(a), 14.5 + 0.6 * math.sin(a)
        if open_ok(px, py):
            person(px, py, math.degrees(a) - 90)
    for px, py, hd in ((10.5, 19.0, 90), (11.2, 19.0, 270), (-5.5, 9.5, 120), (-11.0, 20.0, 200), (9.0, 8.4, 70)):
        if open_ok(px, py):
            person(px, py, hd + rng.uniform(-15, 15))
    sq_people = n['person']
    # ---- 2 street / arrival: pedestrians and lane traffic inside the frame
    def frame_pts(key, k):
        cam = cams[key][0]
        W, H = cams[key][1]
        fr = [cam.matrix_world @ p for p in cam.data.view_frame(scene=sc)]
        fwd = (cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))).normalized()
        pts = []
        for _ in range(k):
            u, v = rng.uniform(0.12, 0.88), rng.uniform(0.18, 0.88)
            p = fr[3].lerp(fr[0], u).lerp(fr[2].lerp(fr[1], u), v)
            t = (PAVE_Z * mu - p.z) / fwd.z
            q = (p + fwd * t) / mu
            pts.append((q.x, q.y))
        return pts

    def cross_clear(x, y, m):
        return all(math.hypot(x - c[0], y - c[1]) >= m for c in cross)

    nudge = {k: _unclip(sc, mu, cams, k, _casters(sc, mu, cams, k)) for k in ('street', 'arrival')}   # frame first, then fill it
    bpy.context.view_layer.update()   # matrix_world of the moved cameras
    trunks = [(o.matrix_world.translation.x / mu, o.matrix_world.translation.y / mu) for o in sc.objects if o.name.startswith('tree_branch')]
    view_n = {}
    for key, want_p, want_c in (('street', 7, 2), ('arrival', 7, 2)):
        np0, nc0 = n['person'], n['car']
        for x, y in frame_pts(key, 600):
            if n['person'] - np0 >= want_p:
                break
            kd = SL.kerb_dist(x, y)
            if 0.5 < kd < 2.2 and free(x, y, 2.2) and cross_clear(x, y, 2.0):
                if rng.random() < 0.35 and n['person'] - np0 <= want_p - 2:   # a pair walking together
                    hd = rng.choice((0, 90, 180, 270))
                    person(x, y, hd); person(x + 0.6 * math.cos(math.radians(hd)), y + 0.6 * math.sin(math.radians(hd)), hd)
                else:
                    person(x, y, rng.choice((0, 90, 180, 270)) + rng.uniform(-20, 20))
        cands = []
        for nm, ax, at, a0_, a1, cw, pw in L.STREETS:   # lane centres, left-hand traffic
            for x, y in frame_pts(key, 300):
                u = x if ax == 'x' else y
                v = y if ax == 'x' else x
                if not (a0_ + 3 < u < a1 - 3) or abs(v - at) > cw / 2:
                    continue
                for sd in (1, -1):
                    lv = at + sd * cw / 4
                    px, py = (u, lv) if ax == 'x' else (lv, u)
                    hd = (0 if sd > 0 else 180) if ax == 'x' else (90 if sd < 0 else 270)
                    ends = [(px + 2.0 * math.cos(math.radians(hd)) * s, py + 2.0 * math.sin(math.radians(hd)) * s) for s in (-1, 1)]
                    if all(SL.kerb_dist(*e) < -0.6 for e in ends) and cross_clear(px, py, 4.5):
                        cands.append((px, py, hd))
        rng.shuffle(cands)
        for px, py, hd in cands:
            if n['car'] - nc0 >= want_c:
                break
            if all(math.hypot(px - a, py - b) >= 6.0 for a, b in veh) and free(px, py, 3.2) \
                    and all(math.hypot(px - a, py - b) >= 3.6 for a, b in trunks):   # 3.2: no pavement-tree crown over the car on screen
                c_ = rng.choice(DN.CAR_COLS)
                inst('car' + c_, lambda c_=c_: DN.car(mu, c_), px, py, hd); n['car'] += 1; veh.append((px, py))
        view_n[key] = (n['person'] - np0, n['car'] - nc0)
    # ---- 3 life camera: smallest nudge so no person / vehicle straddles the frame edge
    nudge['life'] = _unclip(sc, mu, cams, 'life')
    st = dict(n, square_people=sq_people, views=view_n, nudge=nudge)
    print('CITY r5 fixes', st)
    return st


def _boxes(sc, mu, cam):
    """World corner sets (N, 8, 3) of people / vehicle instances (name has p_, car, sc#, cycle) near the camera target."""
    out, names = [], []
    for o in sc.objects:
        if o.instance_type != 'COLLECTION' or not o.instance_collection:
            continue
        k = o.name.split('_', 1)[-1]
        if not k.startswith(('p_', 'car', 'sc#', 'cycle')):
            continue
        pts = [o.matrix_world @ (ob.matrix_world @ Vector(c)) for ob in o.instance_collection.all_objects if ob.type == 'MESH' for c in ob.bound_box]
        if pts:
            out.append([p[:] for p in pts]); names.append(o.name)
    return names, out


def _casters(sc, mu, cams, key, nx=30, ny=22):
    """World corner sets of whatever casts a shadow on the road in this frame (2+ of the nx x ny road rays), from a centre sun ray.
    r5 cause: off-frame street trees + the 18 deg sun disc make shadow blobs with no visible caster; the frame must hold the caster."""
    cam = cams[key][0]
    dg = bpy.context.evaluated_depsgraph_get()
    sd = -(bpy.data.objects['SUN'].matrix_world.to_quaternion() @ Vector((0, 0, -1))).normalized()
    fr = [cam.matrix_world @ p for p in cam.data.view_frame(scene=sc)]
    fwd = (cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))).normalized()
    hits = {}
    for i in range(nx):
        for j in range(ny):
            p = fr[3].lerp(fr[0], (i + 0.5) / nx).lerp(fr[2].lerp(fr[1], (i + 0.5) / nx), (j + 0.5) / ny) - fwd * 50
            h = sc.ray_cast(dg, p, fwd)
            if not h[0] or not h[4].name.startswith('gk_road'):
                continue
            s_ = sc.ray_cast(dg, h[1] + sd * 0.002, sd)
            if s_[0] and s_[4]:
                k = (s_[4].name, tuple(round(c, 2) for c in s_[5].translation))
                hits.setdefault(k, [0, [(s_[5] @ Vector(c))[:] for c in s_[4].bound_box]])[0] += 1
    return [b for c, b in hits.values() if c >= 2]


def _unclip(sc, mu, cams, key, must_in=()):
    cam, (W, H) = cams[key]
    q = cam.matrix_world.to_quaternion()
    right, up = np.array((q @ Vector((1, 0, 0)))[:]), np.array((q @ Vector((0, 1, 0)))[:])
    loc = np.array(cam.location[:])
    names, boxes = _boxes(sc, mu, cam)

    def count(du, dv, ow):
        c = loc + (right * du + up * dv) * mu
        hw, hh = ow * mu / 2, ow * mu / 2 * H / W
        bad = []
        for nm, b in zip(names, boxes):
            p = np.array(b) - c
            sx, sy = p @ right, p @ up
            inside = (np.abs(sx) <= hw) & (np.abs(sy) <= hh)
            if inside.any() and not inside.all():
                bad.append(nm)
        return bad

    def inside_all(b, du, dv, ow):
        p = np.array(b) - (loc + (right * du + up * dv) * mu)
        return bool(((np.abs(p @ right) <= ow * mu / 2) & (np.abs(p @ up) <= ow * mu / 2 * H / W)).all())

    ow0 = cam.data.ortho_scale / mu
    before = count(0, 0, ow0)
    out0 = sum(not inside_all(b, 0, 0, ow0) for b in must_in)
    best = (len(before) + 5 * out0, 0.0, 0.0, 0.0, ow0)
    for ow in (ow0, ow0 + 1.0, ow0 + 2.0, ow0 + 3.0):
        for du in np.arange(-4.0, 4.01, 0.5):
            for dv in np.arange(-1.5, 1.51, 0.5):
                c = len(count(du, dv, ow)) + 5 * sum(not inside_all(b, du, dv, ow) for b in must_in)
                cost = (c, abs(du) + abs(dv) + (ow - ow0))
                if cost < (best[0], best[1]):
                    best = (c, cost[1], du, dv, ow)
    c, _, du, dv, ow = best
    cam.location = cam.location + Vector((right * du + up * dv)[:]) * mu
    cam.data.ortho_scale = ow * mu
    return dict(before=len(before), casters=len(must_in), casters_off_before=out0, after_cost=c, shift_m=(float(du), float(dv)), width_m=round(float(ow), 2))
