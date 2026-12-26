# Reusable TOWN ANIMALS (dog, cat) for the portfolio city, in the clay/vinyl style of people.py (ref/user_12_people.jpg).
# Bodies are chains of overlapping ellipsoids fused by voxel remesh + smooth; ears, muzzle, tail, paws, chest are separate masses.
#
# Import (no side effects):
#   sys.path.insert(0, elements_dir); from animals import make_animal, TOWN_SCALE
#   root = make_animal('dog', (x, y, 0), heading_deg=70, scale=TOWN_SCALE, pose='sit', colours={'coat': '#8C5226'}, head_yaw=-25)
# kind 'dog' (poses stand, sit) | 'cat' (poses walk, sit).  heading: degrees about Z; at 0 the animal faces -Y (as people.py).
# scale: world height of a standing 1.75 m ADULT (the same number you give make_person), so animals stay in proportion.
# size: toy-style enlargement beside people (the reference enlarges animals); default SIZE = dog 1.42, cat 1.93; 1.0 = real-life scale.
# colours: any of coat muzzle (dog: dark muzzle tip; cat: small pale patch) ear inner chest (cat bib; walk pose has a lighter default) ring (cat tail rings) brow (dog)
#          pupil (dog) whisker (cat) nose tongue collar (dog: bandana; cat: flat collar; None drops it) tag (cat bell) (hex) and
#          eyes 'disc' (round open whites, pupils looking up and towards head_yaw, floating brows) | 'arc' (closed, happy).
# head_yaw: degrees, positive = towards the animal's left.  head_tilt: roll in degrees (default: dog 10, cat 0).
# Returns the root empty; feet are on the root's z.
#
# Run: blender -b -P animals.py -- <absolute out.png> <samples> [width px, default 1600]
# Line-up on people.py's line-up rig (render, camera, backdrop, lights, world copied unchanged) + adult 'A' for scale.
# Also writes <out>.json (build seconds, ratios, px heights, head centre px, lit / shade RGB per part: mask = ray-cast pixels of
# that part, lit = surface normal . sun > 0.3, shade = < -0.1) and <out>.lab.npy (per-pixel part index, names in the json '_parts').

import sys, os, math, time, json
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import clay, lin, P, spline, circ, TOWN_SCALE  # noqa: E402  (read-only reuse of the people recipes)

R = math.radians
ADULT_M = 1.75   # animals are modelled in metres (forward, left, up); root scale = scale / ADULT_M

COLOURS = {  # BASE colours; the high-key rig washes them out (rendered values are in <out>.json)
    'dog': dict(coat='#7B594E', muzzle='#4A2A17', ear='#4A2A17', brow='#4E2E16', nose='#1A1413', tongue='#B0525E', collar='#00646C', pupil='#20140E', eyes='disc'),
    'cat': dict(coat='#52637F', muzzle='#7E90A4', ear='#52637F', inner='#A07C78', ring='#353E4E', chest='#9CB2CE', nose='#F4B4AE',
                whisker='#C4CCDC', collar='#E0604C', tag='#A89700', eyes='arc'),
}
SIZE = {'dog': 1.42, 'cat': 1.93}                                 # default enlargement beside people
VOX = {'dog': 0.0038, 'cat': 0.0026}                              # fuse voxel, metres
PAW = {'dog': (0.068, 0.056, 0.038), 'cat': (0.036, 0.031, 0.021)}  # half sizes forward, left, up
HEAD = {'dog': (0.086, 0.081, 0.077), 'cat': (0.062, 0.071, 0.060)}
HSCALE = {'dog': 1.0, 'cat': 1.22}   # whole-head scale (cat head = 0.36 of its height)
RELAX = 24        # smooth iterations on the fused body (10 left voxel rows showing on the flanks)
SHEEN = 0.075     # flock sheen weight on coat materials
GRAIN = 130.0     # flock grain: noise scale per metre (period about 8 mm), bump 0.5
BROW_UP = 1.0     # dog brow centre above the eye centre, in white diameters (half a diameter clear above the white)


def _lr(f):
    """Both sides: f(+1) and f(-1)."""
    return [f(1), f(-1)]


def _skeleton(kind, pose):
    """All sizes in metres, points (forward, left, up), radii one number or (forward, left, up)."""
    if kind == 'dog' and pose == 'stand':   # chunky toy: big head on a 45 degree neck, deep chest, belly rising to the loin, short tapered legs
        fx = lambda s: 0.03 * s             # stagger: left pair apart, right pair together, so all four legs read in 3/4 view
        return dict(
            torso=[((-0.13, 0, 0.40), (0.13, 0.115, 0.125)), ((0.0, 0, 0.385), (0.13, 0.118, 0.145)), ((0.13, 0, 0.36), (0.13, 0.125, 0.17))],
            legs=[[((0.14 + fx(s), s * 0.07, 0.31), 0.052), ((0.152 + fx(s), s * 0.07, 0.17), 0.044), ((0.163 + fx(s), s * 0.07, 0.05), 0.036)] for s in (1, -1)]   # raked 5 degrees
            + [[((-0.165 - fx(s), s * 0.072, 0.31), 0.052), ((-0.15 - fx(s), s * 0.072, 0.21), 0.048), ((-0.192 - fx(s), s * 0.072, 0.125), 0.038),
                ((-0.187 - fx(s), s * 0.072, 0.05), 0.036)] for s in (1, -1)],                                                                                 # stifle, hock bend 25 to 30 degrees
            thighs=_lr(lambda s: ((-0.165 - fx(s), s * 0.075, 0.33), (0.072, 0.052, 0.11))),
            paws=_lr(lambda s: (0.173 + fx(s), s * 0.07, 0.036)) + _lr(lambda s: (-0.177 - fx(s), s * 0.072, 0.036)),
            neck=[((0.14, 0, 0.41), (0.11, 0.12, 0.13)), ((0.20, 0, 0.51), (0.10, 0.108, 0.10)), ((0.26, 0, 0.57), 0.09), ((0.29, 0, 0.60), 0.088)],
            head=(0.33, 0, 0.70), hscale=1.35, pitch=9, tilt=10,
            tail=[(-0.23, 0, 0.46), (-0.33, 0, 0.52), (-0.41, 0, 0.62), (-0.40, 0, 0.74)], tail_r=(0.046, 0.020),
            chest=None, apex=(0.03, 0, -0.19), turn=-65, shoulder=0.53)   # turn: bandana point over the right shoulder (a chest-front point is always in the head's shade)
    if kind == 'dog' and pose == 'sit':     # chest mass low over the forelegs
        return dict(
            torso=[((-0.17, 0, 0.16), (0.15, 0.125, 0.15)), ((-0.04, 0, 0.32), (0.135, 0.12, 0.135)), ((0.07, 0, 0.46), (0.13, 0.125, 0.125)),
                   ((0.12, 0, 0.43), (0.10, 0.135, 0.125))],
            legs=[[((0.13, s * 0.075, 0.40), 0.052), ((0.15, s * 0.075, 0.20), 0.044), ((0.16, s * 0.075, 0.055), 0.041)] for s in (1, -1)]
            + [[((-0.02, s * 0.13, 0.10), 0.045), ((0.03, s * 0.13, 0.045), 0.04)] for s in (1, -1)],
            thighs=_lr(lambda s: ((-0.10, s * 0.115, 0.15), (0.14, 0.06, 0.13))),
            paws=_lr(lambda s: (0.185, s * 0.075, 0.036)) + _lr(lambda s: (0.06, s * 0.13, 0.036)),
            neck=[((0.08, 0, 0.47), (0.125, 0.138, 0.12)), ((0.115, 0, 0.57), (0.10, 0.118, 0.10)), ((0.145, 0, 0.65), 0.095), ((0.16, 0, 0.69), 0.093)],
            head=(0.19, 0, 0.772), hscale=1.175, collar_at=0.7, pitch=9, tilt=10,
            tail=[(-0.30, 0, 0.04), (-0.42, -0.04, 0.035), (-0.50, -0.13, 0.03), (-0.49, -0.23, 0.03)], tail_r=(0.032, 0.014),
            chest=None, apex=(0.05, 0, -0.19), shoulder=0.60)
    if kind == 'cat' and pose == 'walk':    # diagonal gait, tail up; neck as wide as the head
        ft = {(1, 1): 0.165, (1, -1): 0.075, (-1, 1): -0.165, (-1, -1): -0.075}     # (front/hind, side) -> foot forward position
        return dict(
            torso=[((-0.11, 0, 0.185), (0.08, 0.072, 0.068)), ((0.0, 0, 0.18), (0.078, 0.075, 0.068)), ((0.10, 0, 0.18), (0.075, 0.072, 0.072))],
            legs=[[((e * 0.105, s * 0.036, 0.15), 0.0295), ((ft[e, s] - 0.012, s * 0.036, 0.03), 0.025)] for e in (1, -1) for s in (1, -1)],
            thighs=_lr(lambda s: ((-0.11, s * 0.04, 0.16), (0.055, 0.034, 0.065))),
            paws=[(ft[e, s], s * 0.036, 0.02) for e in (1, -1) for s in (1, -1)],
            neck=[((0.125, 0, 0.21), (0.066, 0.076, 0.062)), ((0.165, 0, 0.268), (0.058, 0.076, 0.052))],
            head=(0.19, 0, 0.318), pitch=0, collar_at=0.0,
            tail=[(-0.17, 0, 0.21), (-0.225, 0, 0.30), (-0.225, 0, 0.40), (-0.19, 0, 0.47)], tail_r=(0.031, 0.027),
            chest=None, bib=((0.10, 0.18), (0.10, 0.085), (30, -88), 0.046), chest_hex='#F0F6FF', shoulder=0.25)   # bib: arc centre (forward, up), radii, degrees from-to, half width; faces away from the sun: lighter base
    if kind == 'cat' and pose == 'sit':     # upright pear: body widens downward to 0.55 of height, chin up, tail wrapped round the feet
        return dict(
            torso=[((-0.05, 0, 0.095), (0.10, 0.11, 0.095)), ((0.0, 0, 0.185), (0.088, 0.095, 0.09)), ((0.035, 0, 0.245), (0.074, 0.08, 0.075))],
            legs=[[((0.075, s * 0.04, 0.20), 0.0295), ((0.095, s * 0.04, 0.03), 0.025)] for s in (1, -1)],
            thighs=_lr(lambda s: ((-0.03, s * 0.08, 0.075), (0.09, 0.045, 0.075))),
            paws=_lr(lambda s: (0.11, s * 0.04, 0.02)) + _lr(lambda s: (0.06, s * 0.095, 0.02)),
            neck=[((0.05, 0, 0.275), (0.066, 0.078, 0.06)), ((0.06, 0, 0.30), (0.06, 0.076, 0.05))],
            head=(0.07, 0, 0.323), pitch=14, collar_at=-1.7,
            tail=[(-0.14, 0, 0.035), (-0.17, 0.09, 0.034), (-0.09, 0.175, 0.034), (0.05, 0.18, 0.034)], tail_r=(0.036, 0.031),
            chest=((0.082, 0, 0.225), (0.04, 0.042, 0.06)), shoulder=0.28)
    raise ValueError("kind/pose must be dog: stand|sit, cat: walk|sit (got %r, %r)" % (kind, pose))


def _sphere(u=16, v=10):
    V = [(0, 0, 1)] + [(math.sin(math.pi * i / v) * math.cos(2 * math.pi * j / u), math.sin(math.pi * i / v) * math.sin(2 * math.pi * j / u),
                        math.cos(math.pi * i / v)) for i in range(1, v) for j in range(u)] + [(0, 0, -1)]
    g = lambda i, j: 1 + (i - 1) * u + j % u
    F = [(0, g(1, j), g(1, j + 1)) for j in range(u)] + [(len(V) - 1, g(v - 1, j + 1), g(v - 1, j)) for j in range(u)]
    for i in range(1, v - 1):
        for j in range(u):
            F += [(g(i, j), g(i + 1, j), g(i + 1, j + 1)), (g(i, j), g(i + 1, j + 1), g(i, j + 1))]
    return np.array(V), np.array(F)


_SV, _SF = _sphere(28, 18)   # 16 x 10 left the blobs' latitude rings showing as rows on the flanks


class _Soup:
    """Ellipsoids collected as matrices, turned into one mesh with numpy (one bmesh op per sphere took 30 s per animal)."""
    def __init__(self):
        self.M = []

    def blob(self, c, r, rot=None):
        self.M.append(np.array(Matrix.Translation(c) @ (rot or Matrix()) @ Matrix.Diagonal((r[0], r[1], r[2], 1))))

    def mesh(self, name):
        A = np.array(self.M)
        V = np.einsum('nij,vj->nvi', A[:, :3, :3], _SV) + A[:, None, :3, 3]
        F = _SF[None] + (np.arange(len(A)) * len(_SV))[:, None, None]
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.reshape(-1, 3).tolist(), [], F.reshape(-1, 3).tolist())
        return me


def _chain(bm, pts, M=None):
    """Overlapping ellipsoids along a polyline in the frame M (default: the animal)."""
    M = M or Matrix()
    rot = M.to_3x3().to_4x4()
    pts = [(Vector(p), Vector((r,) * 3) if isinstance(r, (int, float)) else Vector(r)) for p, r in pts]
    for (p0, r0), (p1, r1) in zip(pts, pts[1:] or pts):
        n = max(1, int((p1 - p0).length / (0.2 * max(min(min(r0), min(r1)), 0.004))))
        for i in range(n + 1):
            p, r = p0.lerp(p1, i / n), r0.lerp(r1, i / n)
            bm.blob(M @ P(*p), (r[1], r[0], r[2]), rot)


def make_animal(kind, location=(0, 0, 0), heading_deg=0.0, scale=TOWN_SCALE, pose=None, colours=None, head_yaw=0.0, size=None, head_tilt=None):
    """Build one animal; returns the root empty (parts are its children, modifiers applied).
    root['seconds'], ['height_m'] (model metres, before size), ['shoulder_m'], ['head_ratio'] (skull / height), ['leg_ratio']
    (chest underside / height), ['eye_ratio'] (eye width / head width), ['head_local'], ['parts'] = {class: object name} are set for measuring."""
    pose = pose or {'dog': 'stand', 'cat': 'walk'}.get(kind)
    sk = _skeleton(kind, pose)
    c = dict(COLOURS[kind], **(colours or {}))
    if 'chest_hex' in sk and 'chest' not in (colours or {}):
        c['chest'] = sk['chest_hex']
    size = SIZE[kind] if size is None else size
    t0, col, nm, parts, vox = time.time(), bpy.context.scene.collection, '%s_%s' % (kind, pose), [], VOX[kind]

    def obj(name, bm, m, voxel=0.0, smooth=0):
        me = bm.mesh(nm + '.' + name)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.materials.append(m)
        ob = bpy.data.objects.new(nm + '.' + name, me)
        col.objects.link(ob)
        if voxel:
            md = ob.modifiers.new('fuse', 'REMESH')
            md.mode, md.voxel_size, md.use_smooth_shade = 'VOXEL', voxel, True
        if smooth:
            md = ob.modifiers.new('relax', 'SMOOTH')
            md.factor, md.iterations = 0.5, smooth
        parts.append(ob)
        return ob

    def tube(name, splines, m):
        cu = bpy.data.curves.new(nm + '.' + name, 'CURVE')
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', 1.0, 3, True
        for sp_ in splines:
            sp = cu.splines.new('POLY')
            sp.points.add(len(sp_) - 1)
            for p, (v, r) in zip(sp.points, sp_):
                p.co, p.radius = (v[0], v[1], v[2], 1), r
        cu.materials.append(m)
        ob = bpy.data.objects.new(nm + '.' + name, cu)
        col.objects.link(ob)
        parts.append(ob)

    def wrap(name, grid, m, off, thick, sub=0):
        """Cloth sheet (rows of points) laid on the coat: shrinkwrapped outside the body, given thickness."""
        nv = len(grid[0])
        me = bpy.data.meshes.new(nm + '.' + name)
        me.from_pydata([tuple(p) for row in grid for p in row], [],
                       [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(len(grid) - 1) for j in range(nv - 1)])
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.materials.append(m)
        ob = bpy.data.objects.new(nm + '.' + name, me)
        col.objects.link(ob)
        md = ob.modifiers.new('lay', 'SHRINKWRAP')
        md.target, md.wrap_method, md.wrap_mode, md.offset = body, 'NEAREST_SURFACEPOINT', 'OUTSIDE_SURFACE', off
        md = ob.modifiers.new('thick', 'SOLIDIFY')
        md.thickness, md.offset = thick, 0.0
        if sub:
            md = ob.modifiers.new('round', 'SUBSURF')
            md.levels = md.render_levels = sub
        parts.append(ob)

    def mat(key, rough=0.75, bump=0.5, sss=0.2):      # matte flocked clay: fine grain bump, a little subsurface so shadow sides stay fresh
        m = clay('an_%s%d' % (key, sss * 100), c[key], rough, bump=bump, var=0.04, sss=sss, fine=GRAIN)
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')   # flock: a thin pale sheen keeps shade sides from going ink-saturated
        for k_, v_ in (('Sheen Weight', SHEEN), ('Specular IOR Level', 0.12), ('Sheen Roughness', 0.5), ('Sheen Tint', (1.0, 0.85, 0.7, 1.0)), ('Subsurface Radius', (1.0, 0.8, 0.6))):
            if k_ in b.inputs:
                b.inputs[k_].default_value = v_
        return m

    hr, HS = HEAD[kind], sk.get('hscale', HSCALE[kind])
    ks = HS if kind == 'dog' else 1.0     # dog face details follow the per-pose head scale
    MH = (Matrix.Translation(P(*sk['head'])) @ Matrix.Rotation(R(head_yaw), 4, 'Z') @ Matrix.Rotation(R(-sk['pitch']), 4, 'X')
          @ Matrix.Rotation(R(sk.get('tilt', 0) if head_tilt is None else head_tilt), 4, 'Y') @ Matrix.Scale(HS, 4))

    def hs(az, el, k=1.0):
        """Point on the head ellipsoid; az degrees towards the animal's left, el up; k > 1 = proud."""
        d = Vector((math.cos(R(el)) * math.cos(R(az)), math.cos(R(el)) * math.sin(R(az)), math.sin(R(el))))
        return MH @ P(*(d * k / math.sqrt(sum((d[i] / hr[i]) ** 2 for i in range(3)))))

    def disc(bm, az, el, r, lift, flat=0.35):
        """Flat round patch on the head (white of the eye, pupil, brow)."""
        p = hs(az, el)
        n = (p - MH.translation).normalized()
        rx = r if isinstance(r, tuple) else (r, r)
        bm.blob(p + n * lift, (rx[0], rx[1], flat * min(rx)), n.to_track_quat('Z', 'Y').to_matrix().to_4x4())

    # ---------------- body: torso, legs, neck, skull fused into one coat mass
    bm = _Soup()
    _chain(bm, sk['torso'])
    for leg in sk['legs']:
        _chain(bm, leg)
    for th in sk['thighs']:
        _chain(bm, [th])
    _chain(bm, sk['neck'])
    _chain(bm, [((0, 0, 0), hr)], MH)
    if kind == 'cat':   # cheek fluff: the reference cat's head is wider than tall
        for s in (1, -1):
            _chain(bm, [((0.012, s * 0.042, -0.022), (0.036, 0.034, 0.03))], MH)
    else:               # muzzle root in coat colour; only the tip is dark
        _chain(bm, [((0.05, 0, -0.040), (0.06, 0.066, 0.046)), ((0.10, 0, -0.038), (0.05, 0.056, 0.042))], MH)
    body = obj('body', bm, mat('coat'), vox, RELAX)

    # ---------------- tail (separate mass)
    tp = spline([P(*p) for p in sk['tail']], 6)
    bm = _Soup()
    for i, p in enumerate(tp):
        r = sk['tail_r'][0] + (sk['tail_r'][1] - sk['tail_r'][0]) * i / (len(tp) - 1)
        bm.blob(p, (r, r, r))
        if i:
            bm.blob((p + tp[i - 1]) / 2, (r, r, r))
    obj('tail', bm, mat('coat'), vox * 0.8, 4)
    if kind == 'cat':   # three darker rings near the tail's end (part keeps the name 'tailtip' for the measuring scripts)
        bm = _Soup()
        for f in (0.58, 0.74, 0.90):
            i = int(f * (len(tp) - 1))
            r = (sk['tail_r'][0] + (sk['tail_r'][1] - sk['tail_r'][0]) * f) * 1.09
            bm.blob(tp[i], (r, r, 0.5 * r), (tp[i + 1] - tp[i - 1]).to_track_quat('Z', 'Y').to_matrix().to_4x4())
        obj('tailtip', bm, mat('ring'))

    # ---------------- paws in coat colour with three toes (no socks); cat bib
    bm = _Soup()
    pf, pl, pu = PAW[kind]
    for p in sk['paws']:
        _chain(bm, [(p, (pf, pl, pu))])
        for j in (-1, 0, 1):
            _chain(bm, [((p[0] + pf * 0.62, p[1] + j * pl * 0.56, pu * 0.72), (pf * 0.42, pl * 0.36, pu * 0.72))])
    obj('paws', bm, mat('coat'), vox * 0.8, 2)
    if sk['chest']:
        bm = _Soup()
        _chain(bm, [sk['chest']])
        obj('chest', bm, mat('chest'), vox, 3)
    if sk.get('bib'):   # flush patch laid on the coat from the collar down to between the forelegs (part keeps the name 'chest')
        (bf, bu), (rf, ru), (a0, a1), hw = sk['bib']
        wrap('chest', [[P(bf + rf * math.cos(R(a0 + (a1 - a0) * i / 12)), hw * (1 - abs((i / 12 - 0.3) / (0.3 if i < 4 else 0.7)) ** 2.5) ** 0.6 * (j / 4 - 1), bu + ru * math.sin(R(a0 + (a1 - a0) * i / 12)))
                         for j in range(9)] for i in range(13)], mat('chest'), 0.0012, 0.0016, 1)     # rounded top under the chin, point between the forelegs

    # ---------------- head parts
    M_DARK = clay('an_eye', '#0E0B0A', 0.35, bump=0, var=0)
    if kind == 'dog':
        (mx, mu_), (mf, ml, mv) = MUZ = ((0.133, -0.038), (0.042, 0.057, 0.043))     # dark muzzle tip: centre (forward, up), radii
        bm = _Soup()
        _chain(bm, [((mx, 0, mu_), (mf, ml, mv))], MH)
        obj('muzzle', bm, mat('muzzle', sss=0), vox * 0.7, 3)
        mfront = lambda l, u: mx + mf * math.sqrt(max(0.03, 1 - (l / ml) ** 2 - ((u - mu_) / mv) ** 2))
        tube('mouth', [[(MH @ P(mfront(0.052 * t, u_), 0.052 * t, u_), (0.003 - 0.001 * t * t) * ks)      # closed mouth: one soft line, corners turned up
                        for t, u_ in ((i / 6, mu_ - 0.020 + 0.022 * abs(i / 6) ** 2.2) for i in range(-6, 7))]], M_DARK)
        bm = _Soup()    # tiny tongue tip under the line
        _chain(bm, [((mfront(0, mu_ - 0.028), 0, mu_ - 0.029), (0.004, 0.009, 0.008))], MH)
        obj('tongue', bm, clay('an_tongue', c['tongue'], 0.5, bump=0, var=0))
        bm = _Soup()
        _chain(bm, [((0.168, 0, -0.016), (0.022, 0.03, 0.022))], MH)
        obj('nose', bm, clay('an_nose', c['nose'], 0.4, bump=0, var=0))
        bm = _Soup()    # drooping rounded ear flaps
        for s in (1, -1):
            _chain(bm, [((-0.025, s * 0.07, 0.055), (0.034, 0.018, 0.024)), ((-0.015, s * 0.094, 0.028), (0.038, 0.015, 0.028)),
                        ((-0.006, s * 0.101, 0.008), (0.032, 0.013, 0.022))], MH)     # 0.6 of head height
        obj('ears', bm, mat('ear', sss=0), vox * 0.6, 3)
        EAZ, EEL, ER = 11.5, 8.0, 0.0121        # eye whites 0.13 of head width (auditor's 3/4-view measure), 0.35 of head height under the crown
    else:
        bm = _Soup()    # small cream muzzle bump
        lobes = [((0.042, s * 0.008, -0.024), (0.0165, 0.017, 0.014)) for s in (1, -1)]
        for lb in lobes:
            _chain(bm, [lb], MH)
        obj('muzzle', bm, mat('muzzle'), vox * 0.7, 3)
        bm = _Soup()
        _chain(bm, [((0.062, 0, -0.012), (0.0055, 0.008, 0.005))], MH)
        obj('nose', bm, clay('an_nose', c['nose'], 0.4, bump=0, var=0))

        def front(l, u):    # forward surface of the muzzle lobes at (left, up)
            return max(cf + rf * math.sqrt(max(0.0, 1 - ((l - cl) / rl) ** 2 - ((u - cu) / ru) ** 2)) for (cf, cl, cu), (rf, rl, ru) in lobes)
        tube('mouth', [[(MH @ P(front(q.x, q.y) + 0.0008, q.x, q.y), 0.0014 * HS) for q in spline(
            [Vector((l, u, 0)) for l, u in ((-0.015, -0.027), (-0.008, -0.032), (0.0, -0.028), (0.008, -0.032), (0.015, -0.027))], 4)]], M_DARK)   # tiny smile
        bo, bi = _Soup(), _Soup()   # small upright triangles 0.25 of head height tall, 0.25 of head width in from the centre line, round tips, pink inner
        for s in (1, -1):
            _chain(bo, [((-0.008, s * 0.036, 0.048), (0.010, 0.021, 0.012)), ((-0.010, s * 0.037, 0.073), (0.006, 0.006, 0.006))], MH)   # triangle, round tip
            _chain(bi, [((0.001, s * 0.036, 0.050), (0.006, 0.012, 0.008)), ((-0.003, s * 0.037, 0.068), (0.0035, 0.004, 0.004))], MH)
        obj('ears', bo, mat('ear'), vox * 0.6, 2)
        obj('inner', bi, mat('inner'), vox * 0.6, 1)
        tube('whiskers', [[(MH @ P(0.052 - 0.004 * t, s * (0.024 + 0.046 * t), -0.022 + j * 0.010 * t - 0.005 * t * t), 0.00035 * HS * (1 - 0.5 * t))
                           for t in (0, 0.25, 0.5, 0.75, 1)] for s in (1, -1) for j in (-1, 1)], clay('an_whisker', c['whisker'], 0.5, bump=0, var=0))
        EAZ, EEL, ER = 31.0, 14.0, 0.0125
    if c['eyes'] == 'arc':  # closed happy eyes: dark arcs 0.13 of head width, ends turned down; no brows
        tube('eye_arc', [[(hs(sg * EAZ + 9.0 * i / 5, EEL + 7.0 * (1 - (i / 5) ** 2), 1.012), (0.0042 - 0.0014 * (i / 5) ** 2) * (ER / 0.0125) * HS)
                          for i in range(-5, 6)] for sg in (-1, 1)], M_DARK)
        eye_w = 18.0 / 57.3 * hr[1] * 0.93
    else:                   # round open whites close together, pupil 0.7 of the white looking up and towards head_yaw, tiny glint, floating brows
        bw, bp, bg = _Soup(), _Soup(), _Soup()
        D, look = 2 * ER, (head_yaw > 0) - (head_yaw < 0)
        dpm = 57.3 / (0.97 * hr[0])                             # degrees of elevation per metre on the head
        dpa = lambda el: dpm / max(math.cos(R(el)), 0.3)        # degrees of azimuth per metre at that elevation
        for sg in (-1, 1):
            disc(bw, sg * EAZ, EEL, ER * ks, 0.25 * ER * ks, flat=0.5)
            pa, pe = sg * EAZ + look * 0.14 * ER * dpa(EEL), EEL + 0.16 * ER * dpm
            disc(bp, pa, pe, 0.7 * ER * ks, 0.60 * ER * ks)
            disc(bg, pa - 0.22 * ER * dpa(EEL), pe + 0.22 * ER * dpm, 0.13 * ER * ks, 0.78 * ER * ks, flat=0.6)
        obj('eye_white', bw, clay('an_eye_white', '#F2EEE8', 0.3, bump=0, var=0))
        obj('eye_pupil', bp, clay('an_pupil', c.get('pupil', '#20140E'), 0.35, bump=0, var=0))
        obj('eye_glint', bg, clay('an_eye_white', '#F2EEE8', 0.3, bump=0, var=0))
        bel = EEL + BROW_UP * D * dpm                           # brow centre above the eye centre
        tube('brows', [[(hs(sg * (EAZ + 2.0 + t * 0.6 * D * dpa(bel)), bel + (0.22 * (1 - t * t) - t * 0.6 * math.tan(R(12))) * D * dpm, 1.02),
                         0.0048 * ks * (1 - 0.45 * t * t)) for t in (i / 4 for i in range(-4, 5))] for sg in (-1, 1)], mat('brow', sss=0))
        eye_w = D

    # ---------------- neckwear laid on the coat: dog = bandana (band + triangle at the chest), cat = flat collar + bell
    if c.get('collar'):
        rv = lambda r: Vector((r,) * 3) if isinstance(r, (int, float)) else Vector(r)
        (a, ra), (b, rb) = (sk['neck'][1], sk['neck'][2]) if kind == 'dog' else (sk['neck'][0], sk['neck'][1])
        t = sk.get('collar_at', 0.4 if kind == 'dog' else 0.0)
        cc, rr = P(*a).lerp(P(*b), t), rv(ra).lerp(rv(rb), t) * 1.03       # rr = (forward, left, up) radii
        ax = (P(*b) - P(*a)).normalized()
        fw = (P(1, 0, 0) - ax * P(1, 0, 0).dot(ax)).normalized()
        sd = ax.cross(fw)
        ring = lambda th, k=1.0: cc + (fw * math.cos(th) * rr[0] + sd * math.sin(th) * rr[1]) * k
        m_c = clay('an_collar', c['collar'], 0.6, bump=0.2, var=0.03, fine=GRAIN)
        m_c.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.15     # warm sun gloss greys teal and purple
        if kind == 'dog':
            tube('collar', [circ(cc, ax, rr[0], 0.015, 32)], m_c)
            tn = R(sk.get('turn', 0))     # bandana point turned about the neck (negative = towards the right shoulder)
            apex = cc + Matrix.Rotation(tn, 3, ax) @ P(*sk['apex'])
            wrap('bandana', [[ring(tn + R(85) * (i / 8 - 1), 1.05).lerp(apex, 0.96 * j / 9) for j in range(10)] for i in range(17)], m_c, 0.008, 0.012, 1)
        else:
            w = 0.022       # about 0.03 m at the default size
            wrap('collar', [[ring(2 * math.pi * i / 32) + ax * (w * (j - 0.5)) for j in range(2)] for i in range(33)], m_c, 0.004, 0.006)
            bm = _Soup()
            bm.blob(cc + fw * (rr[0] + 0.011) - ax * (w / 2 + 0.006), (0.012, 0.012, 0.012))
            obj('tag', bm, clay('an_tag', c['tag'], 0.35, bump=0, var=0))

    # ---------------- root; modifiers applied so buildings get plain meshes; feet put on z = 0
    root = bpy.data.objects.new('animal_' + nm, None)
    col.objects.link(root)
    for ob in parts:
        ob.parent = root
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    new = [(ob, bpy.data.meshes.new_from_object(ob.evaluated_get(dg))) for ob in parts if ob.type == 'MESH' and ob.modifiers]
    for ob, me in new:
        old = ob.data
        ob.modifiers.clear()
        ob.data = me
        bpy.data.meshes.remove(old)
    def zr(obs):
        z = np.concatenate([np.array([v.co.z for v in ob.data.vertices]) for ob in obs])
        return z.min(), z.max()
    low = zr([ob for ob in parts if ob.type == 'MESH'])[0]
    top = zr([ob for ob in parts if ob.name.split('.')[1] in ('body', 'ears')])[1]     # head / ear top: a raised tail does not count
    for ob in parts:
        ob.location.z -= low
    assert all(len(ob.data.vertices) > 8 for ob in parts if ob.type == 'MESH'), nm + ': a part vanished in the voxel fuse'
    root.location, root.rotation_euler, root.scale = location, (0, 0, R(heading_deg)), (scale / ADULT_M * size,) * 3
    pn = {ob.name.split('.')[1]: ob.name for ob in parts}
    root['kind'], root['pose'], root['parts'] = kind, pose, pn
    root['height_m'], root['shoulder_m'] = top - low, sk['shoulder']
    root['head_ratio'] = 2 * hr[2] * HS / (top - low)
    root['leg_ratio'] = (sk['torso'][-1][0][2] - sk['torso'][-1][1][2]) / (top - low)
    root['eye_ratio'], root['size'] = eye_w / (2 * (hr[1] + (0.005 if kind == 'cat' else 0))), size
    root['head_local'] = tuple(MH.translation - Vector((0, 0, low)))
    root['seconds'] = time.time() - t0
    return root


# ================================================================ line-up render (only when run as a script)
if __name__ == '__main__':
    import numpy as np
    from people import make_person
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [width px]"
    OUT, SAMPLES, RX = a[0], int(a[1]) if len(a) > 1 else 64, int(a[2]) if len(a) > 2 else 1600
    RY = RX * 9 // 16

    # ---------------- render (copied unchanged from people.py)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != 'CPU'
    assert any(d.use for d in prefs.devices), "no OptiX GPU device (CPU fallback not allowed)"
    sc.cycles.device = 'GPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception:
        pass
    sc.cycles.max_bounces = 10
    sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = 'AgX'
    for look in ('AgX - Very High Contrast', 'Very High Contrast'):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RX, RY, 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = OUT
    sc.view_settings.exposure = -0.12  # no grade on the PNG

    EL, AZ = R(12), R(-66)      # people.py's line-up camera
    VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))
    RIGHT = Vector((-math.sin(AZ), math.cos(AZ), 0))
    UP = VIEW.cross(RIGHT) * -1 if VIEW.cross(RIGHT).z < 0 else VIEW.cross(RIGHT)
    BACK = Vector((-math.cos(AZ), -math.sin(AZ), 0))

    # ---------------- the line-up: adult A for scale, then the four animals. Headings 70 show the sunlit flank in 3/4
    # profile, -30 the sunlit front (the sun never moves, the figures turn). Row across the sun, as people.py.
    SC, Z0 = 1.0, 0.03
    LINE = [('dog', 'stand', -0.60, 70, -32), ('dog', 'sit', 0.16, -30, 12), ('cat', 'walk', 0.84, 70, -30), ('cat', 'sit', 1.40, -30, 10)]
    roots = {'adult': make_person('A', (-1.3, 0, Z0), -30, SC)}
    for kind, pose, x, hd, yaw in LINE:
        roots['%s_%s' % (kind, pose)] = make_animal(kind, (x, 0, Z0), hd, SC, pose, head_yaw=yaw)
    print('BUILD seconds: ' + ' '.join('%s %.2f' % (k, r['seconds']) for k, r in roots.items()))

    def box(name, m, c, size):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        bmesh.ops.translate(bm, vec=c, verts=bm.verts)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        return ob

    box('plinth', clay('plinth', '#CFCBC3', 0.75, bump=0.25, var=0.04, fine=120), (0, 0.45, 0.015), (4.3, 2.2, 0.03))
    cd = bpy.data.cameras.new('cam')
    cd.type, cd.clip_end = 'ORTHO', 100
    cam = bpy.data.objects.new('cam', cd)
    cd.ortho_scale, tgt, dist = 3.79337, RIGHT * -0.04487 + UP * 0.50423, 10    # people.py's pinned frame
    cam.location = tgt + VIEW * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam

    # ---------------- backdrop (copied)
    fm = bpy.data.materials.new('backdrop')
    fm.use_nodes = True
    N, L = fm.node_tree.nodes, fm.node_tree.links
    fb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    fb.inputs['Roughness'].default_value = 0.9
    dot = N.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], dot.inputs[0])
    dot.inputs[1].default_value = BACK
    mr = N.new('ShaderNodeMapRange')
    g0, g1 = [(s_ * cd.ortho_scale * RY / RX / 2 - tgt.dot(UP)) / math.sin(EL) for s_ in (-1, 1)]
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = g0, g1
    L.new(dot.outputs['Value'], mr.inputs['Value'])
    gm = N.new('ShaderNodeMixRGB')
    gm.inputs['Color1'].default_value, gm.inputs['Color2'].default_value = lin('#9FA9BA'), lin('#7897BC')
    L.new(mr.outputs['Result'], gm.inputs['Fac'])
    L.new(gm.outputs['Color'], fb.inputs['Base Color'])
    box('floor', fm, (0, 0, -0.05), (80, 80, 0.1))

    # ---------------- light + world (copied unchanged)
    WORLD, SUN, FILL = 0.13, 7.3, 1.3
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = lin('#D8DADF')
    bg.inputs['Strength'].default_value = WORLD

    def kelvin(l, k, fallback):
        try:
            l.use_temperature, l.temperature = True, k
        except AttributeError:
            l.color = fallback

    def light(kind, loc, energy, color, size, target=(0, 0, 0.4), k=0):
        l = bpy.data.lights.new(kind, kind)
        l.energy, l.color = energy, color
        if k:
            l.color = (1, 1, 1)
            kelvin(l, k, color)
        l.angle = size
        ob = bpy.data.objects.new(kind, l)
        ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(ob)

    SUN_AZ = R(-137)
    SUN_LOC = Vector((12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65))
    light('SUN', SUN_LOC, SUN, (1.0, 0.80, 0.60), R(18), k=4300)
    light('SUN', (1.5, -1.5, 7.5), FILL * 1.045, (1.0, 0.89, 0.75), R(60))
    X1 = 0.65
    _l = bpy.data.lights.new('shade_fill', 'AREA')
    _l.shape, _l.size, _l.size_y, _l.energy, _l.color = 'RECTANGLE', 8.0, 1.4, 620.0, (1.0, 1.0, 1.0)
    _o = bpy.data.objects.new('shade_fill', _l)
    _o.location = (X1 + 12, 1.0, 0.75)
    _o.rotation_euler = (Vector((X1, 1.0, 0.45)) - Vector(_o.location)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(_o)

    bpy.ops.render.render(write_still=True)

    # ---------------- measure: ray-cast every pixel of each figure's box, read the PNG there
    img = bpy.data.images.load(OUT)
    img.colorspace_settings.name = 'Non-Color'
    IW, IH = img.size
    px = (np.array(img.pixels[:], dtype=np.float32).reshape(IH, IW, 4)[:, :, :3] * 255)
    dg = bpy.context.evaluated_depsgraph_get()
    MW, sun = cam.matrix_world, SUN_LOC.normalized()
    ray = MW.to_3x3() @ Vector((0, 0, -1))
    k = IW / cd.ortho_scale
    res, lab, names = {}, np.zeros((IH, IW), np.uint8), ['']
    for key, r_ in roots.items():
        kids = {ob.name for ob in r_.children}
        pts = [MW.inverted() @ (ob.matrix_world @ Vector(c)) for ob in r_.children for c in ob.bound_box]
        x0, x1 = (int(f(p.x for p in pts) * k + IW / 2) for f in (min, max))
        y0, y1 = (int(f(p.y for p in pts) * k + IH / 2) for f in (min, max))
        acc, rows = {}, []
        for y in range(max(y0 - 1, 0), min(y1 + 2, IH)):
            for x in range(max(x0 - 1, 0), min(x1 + 2, IW)):
                hit, _, nrm, _, ob, _ = sc.ray_cast(dg, MW @ Vector(((x + 0.5 - IW / 2) / k, (y + 0.5 - IH / 2) / k, 0)), ray)
                if hit and ob.name in kids:
                    part = ob.name.split('.')[1]
                    if key + '.' + part not in names:
                        names.append(key + '.' + part)
                    lab[IH - 1 - y, x] = names.index(key + '.' + part)
                    if part not in ('tail', 'tailtip', 'whiskers'):
                        rows.append(y)
                    acc.setdefault(part, []).append((nrm.dot(sun), px[y, x]))
        d = {'px_height': max(rows) - min(rows) + 1, 'seconds': round(r_['seconds'], 2)}
        if 'head_local' in r_:
            hp = MW.inverted() @ (r_.matrix_world @ Vector(r_['head_local']))
            d['head_xy'] = [int(hp.x * k + IW / 2), int(IH / 2 - hp.y * k)]
        for f in ('height_m', 'shoulder_m', 'head_ratio', 'leg_ratio', 'eye_ratio', 'size'):
            if f in r_:
                d[f] = round(r_[f], 3)
        for part in ('body', 'chest', 'muzzle', 'ears', 'paws', 'tailtip', 'collar', 'bandana'):
            v = acc.get(part, [])
            for nm_, sel in (('lit', [c for n_, c in v if n_ > 0.3]), ('shade', [c for n_, c in v if n_ < -0.1])):
                if len(sel) > 8:
                    d['%s_%s' % (part, nm_)] = [int(q) for q in np.mean(sel, axis=0)]
        res[key] = d
        print(key, json.dumps(d))
    res['_parts'] = names
    np.save(OUT + '.lab.npy', lab)
    json.dump(res, open(OUT + '.json', 'w'), indent=1)
