# Reusable TOWN PEOPLE SET for the portfolio city. Derived from the audited figure in person.py (lofted tubes fused by
# voxel remesh, approved face recipe, clumped hair shells) with the round 5 audit's town fixes applied.
#
# Import (no side effects):   from people import make_person, SPECS, TOWN_SCALE
#   root = make_person('A', location=(x, y, z), heading=-30, scale=TOWN_SCALE)          # or a spec dict
#   root = make_person('F', (x, y, z), 90, TOWN_SCALE, seat_h=0.09)                     # any spec field can be overridden
# heading: degrees about Z; at 0 the figure faces -Y.  scale: world height of a standing ADULT (child = scale * 0.62).
# Seated figures: location is the FLOOR point under the hips, seat_h the seat top above it in world units
# (None = natural, 0.25 of body units); feet reach forward on a low seat and dangle on a high one.
#
# Run: blender -b -P people.py -- <absolute out.png> <samples> [lineup|small] [resolution percent]
# Also writes <out>.json: build seconds, head/height and measured colours per figure (the ONE measuring script).
# Render setup, lights, world and backdrop are copied unchanged from person.py.
import sys, os, math, time, json
import bpy, bmesh
from mathutils import Vector, Matrix

R = math.radians
TOWN_SCALE = 0.37  # adult about 52 px tall in the shared 600 px isometric frame (ortho scale 3.5, elevation 35)

# ---------------------------------------------------------------- the six specs (original designs)
# skin / hair / top / legs / shoes are BASE colours; the high-key rig washes them out (see <out>.json for rendered).
# arms = (left, right) actions: swing_back swing_fwd hang cup strap phone xhi xlo table balloon book
# round 2 fields: fem (waist/hips/shoulders), limb + leg (children), high_waist, belt, collar, stripes + stripe_col, rib,
# star, socks, lean_back, head_pitch, head_yaw. round 3: eyes='arc', pocket, round 4: gaze=(phi, el) pupil offset in degrees, relax, stance, mouth=(width/head, curve, radius), mouth_col. balloon=False drops the string and lets the arm hang.
SPECS = {
    'A': dict(name='A', pose='walk', skin='#6E4E3A', hair='short', hair_col='#33221A', beard=True,
              top='shirt', top_col='#5A34B4', open=True, tee_col='#748082', hem=0.45, sleeve=0.30,
              legs='jeans', legs_col='#385C9E', shoe_col='#3A2E28', arms=('swing_back', 'cup'), prop='cup'),
    'B': dict(name='B', pose='walk', fem=True, skin='#B58163', hair='long', hair_col='#17130F', tail=True,
              top='tee', top_col='#702A5E', hem=0.632, sleeve=0.30, high_waist=True, belt='#3A2218',
              stripes=((0.652, 0.697), (0.727, 0.772)), stripe_col='#1C2748',
              legs='wide', legs_col='#30467A', shoe_col='#5A3220', arms=('swing_bent', 'strap'), prop='shoulder_bag',
              prop_col='#6E3B2A'),
    'C': dict(name='C', pose='stand', fem=True, skin='#BC8A6C', hair='bob', hair_col='#3A251B',
              top='dress', top_col='#247C3A', hem=0.305, sleeve='short', belt='#3A2218', collar='#F0E6D2', pocket=True, head_yaw=12, head_pitch=8, gaze=(-1.0, -1.3),
              legs='leggings', legs_col='#34364E', shoe_col='#4A3B36', arms=('hang', 'phone'), prop='phone'),
    'D': dict(name='D', pose='stand', skin='#553627', hair='bald', hair_col='#8E8A84', beard=True, glasses=True,
              top='jumper', top_col='#2E50A2', head_yaw=40, relax=True, hem=0.47, sleeve=0.85, grow=0.006, collar='#E6E2D8', rib=True,
              legs='trousers', legs_col='#3A3D45', shoe_col='#3B2A22', arms=('xlo', 'xhi'), prop='laptop_bag',
              prop_col='#B58A4A'),
    'E': dict(name='E', pose='stand', height=0.62, head=0.30, limb=1.3, leg=0.85, skin='#8D5C42', hair='cap',
              hair_col='#17130F', cap_col='#782A28', top='tee', top_col='#78703E', hem=0.50, sleeve='short',
              star='#142887', socks=True, head_pitch=-10, stance=0.09, mouth=(0.25, 7.0, 0.0045), mouth_col='#4E1C16', eyes='arc',
              legs='shorts', legs_col='#2F4F8F', shoe_col='#2E7C86', arms=('hang', 'balloon'), prop='balloon',
              balloon=True, prop_col='#4A90D9'),
    'F': dict(name='F', pose='sit', fem=True, skin='#8C6146', hair='long', hair_col='#17130F', bun=True,
              top='shirt', top_col='#148C84', hem=0.50, sleeve=0.85, lean_back=8, head_pitch=20, head_yaw=33, mouth=(0.18, 5.5, 0.0021), gaze=(-0.8, -1.0),
              stripes=((0.555, 0.600), (0.655, 0.700), (0.745, 0.780)), stripe_col='#1D4850',
              legs='trousers', legs_col='#6E4046', shoe_col='#5E3F2C', arms=('book', 'book'), prop='book',
              prop_col='#69261F', seat_h=None),
}


def shade(h, k):
    """#RRGGBB darkened by k."""
    return '#%02X%02X%02X' % tuple(int(int(h[i:i + 2], 16) * k) for i in (1, 3, 5))


def lin(h):
    """#RRGGBB -> linear RGBA."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


# round 5 cloth: thin sheen tinted with the garment's own colour + a little same-colour subsurface (keeps shadow sides fresh; no shadow tricks)
CLOTH = dict(rough=0.85, bump=0.08, sheen=0.15, sss=0.10)
CLOTH_SSS_SCALE = 0.05
PLEAT, PLEATS = 0.020, 10    # modelled crest to valley (about 0.012 survives the voxel fuse); 10 round the skirt = 5 to 6 seen from any side


def clay(name, hexc, rough=0.7, weave='', wscale=60.0, bump=0.3, var=0.06, sheen=0.0, sss=0.0, fine=350.0):
    """Matte clay/vinyl Principled (person.py's, cached by name + colour so figures share materials)."""
    key = '%s_%s' % (name, hexc)
    m = bpy.data.materials.get(key)
    if m:
        return m
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    co = N.new('ShaderNodeTexCoord').outputs['Object']

    def noise(scale, detail=3.0):
        n = N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, detail
        L.new(co, n.inputs['Vector'])
        return n.outputs['Fac']

    def wave(direction, scale, dist=1.2):
        w = N.new('ShaderNodeTexWave')
        w.wave_type, w.bands_direction = 'BANDS', direction
        w.inputs['Scale'].default_value, w.inputs['Distortion'].default_value = scale, dist
        L.new(co, w.inputs['Vector'])
        return w.outputs['Fac']

    def math_(op, x, y):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs['Value']

    if weave == 'twill':
        h = wave('DIAGONAL', wscale)
    elif weave == 'plain':
        h = math_('MULTIPLY', math_('ADD', math_('ADD', wave('X', wscale, 0.6), wave('Y', wscale, 0.6)), wave('Z', wscale, 0.6)), 0.5)
    else:
        h = noise(fine)
    hsv = N.new('ShaderNodeHueSaturation')
    mr = N.new('ShaderNodeMapRange')
    for k, v in (('From Min', 0.3), ('From Max', 0.7), ('To Min', 1 - var), ('To Max', 1 + var)):
        mr.inputs[k].default_value = v
    L.new(noise(7.0, 4.0), mr.inputs['Value'])
    L.new(mr.outputs['Result'], hsv.inputs['Value'])
    hsv.inputs['Color'].default_value = lin(hexc)
    L.new(hsv.outputs['Color'], b.inputs['Base Color'])
    if bump:
        bp = N.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = bump, 0.002
        L.new(math_('ADD', h, math_('MULTIPLY', noise(fine), 0.5)), bp.inputs['Height'])
        L.new(bp.outputs['Normal'], b.inputs['Normal'])
    for k, v in (('Sheen Weight', sheen), ('Subsurface Weight', sss), ('Subsurface Scale', 0.02),
                 ('Subsurface Radius', (1.0, 0.5, 0.35))):
        if k in b.inputs and (v or k == 'Subsurface Scale'):
            b.inputs[k].default_value = v
    if sheen:   # cloth: sheen tint and subsurface radius = the garment's own colour
        c = lin(hexc)
        b.inputs['Sheen Tint'].default_value = c
        b.inputs['Subsurface Radius'].default_value = [x / max(c[:3]) for x in c[:3]]
        b.inputs['Subsurface Scale'].default_value = CLOTH_SSS_SCALE
    return m


# ---------------------------------------------------------------- geometry helpers (from person.py)
def P(f, l, u):
    """Figure frame (forward, left, up) -> local. The figure faces -Y; its left is +X."""
    return Vector((l, -f, u))


def cr(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return [0.5 * (2 * b_ + (c_ - a_) * t + (2 * a_ - 5 * b_ + 4 * c_ - d_) * t2 + (3 * b_ - a_ - 3 * c_ + d_) * t3)
            for a_, b_, c_, d_ in zip(p0, p1, p2, p3)]


def ring(c, rx, ry=None, yaw=0.0, a0=0.0, a1=360.0):
    return [c[0], c[1], c[2], rx, rx if ry is None else ry, yaw, a0, a1]


def loft(bm, rings, side=(1, 0, 0), seg=24, sub=4, cap='round', n=2.0, open_=False, capk=1.0):
    """Smooth tube through rings (Catmull-Rom between them); open_ = sheet over the arc a0..a1 (degrees)."""
    rs = []
    for i in range(len(rings) - 1):
        q = [rings[max(i - 1, 0)], rings[i], rings[i + 1], rings[min(i + 2, len(rings) - 1)]]
        rs += [cr(*q, k / sub) for k in range(sub)]
    rs.append(list(rings[-1]))
    C, side, info = [Vector(r[:3]) for r in rs], Vector(side), []
    for j, r in enumerate(rs):
        t = (C[min(j + 1, len(C) - 1)] - C[max(j - 1, 0)]).normalized()
        u0 = side - t * side.dot(t)
        u0 = u0.normalized() if u0.length > 1e-4 else t.orthogonal().normalized()
        v0, y = t.cross(u0), R(r[5])
        info.append((C[j], u0 * math.cos(y) + v0 * math.sin(y), v0 * math.cos(y) - u0 * math.sin(y), t, r[3], r[4], r[6], r[7]))
    M = seg + 1 if open_ else seg

    def mk(i, off=0.0, k=1.0):
        c, u, v, t, rx, ry, a0, a1 = info[i]
        out = []
        for m in range(M):
            ang = R(a0 + (a1 - a0) * m / seg)
            ca, sa = math.cos(ang), math.sin(ang)
            if n != 2.0:
                ca, sa = math.copysign(abs(ca) ** (2 / n), ca), math.copysign(abs(sa) ** (2 / n), sa)
            out.append(bm.verts.new(c + t * off + u * (rx * k * ca) + v * (ry * k * sa)))
        return out

    loops, poles = [mk(j) for j in range(len(info))], []
    if not open_ and cap:
        for i, sg in ((0, -1), (len(info) - 1, 1)):
            rc = min(info[i][4], info[i][5])
            if cap == 'round':
                ex = [mk(i, sg * rc * capk * k, math.sqrt(1 - k * k)) for k in (0.38, 0.71, 0.92)]
                pole = info[i][0] + info[i][3] * sg * rc * capk
            else:
                e = min(0.005, rc * 0.3)
                ex = [mk(i, sg * e, 1 - e / rc), mk(i, sg * e, 0.5)]
                pole = info[i][0] + info[i][3] * sg * e
            loops = (ex[::-1] + loops) if sg < 0 else (loops + ex)
            poles.append((bm.verts.new(pole), sg))
    for la, lb in zip(loops, loops[1:]):
        for m in range(seg):
            m2 = m + 1 if open_ else (m + 1) % seg
            bm.faces.new((la[m], la[m2], lb[m2], lb[m]))
    for pv, sg in poles:
        lp = loops[0] if sg < 0 else loops[-1]
        for m in range(seg):
            bm.faces.new((pv, lp[m], lp[(m + 1) % seg]))
    return info


def blob(bm, c, r, rot=None):
    M = Matrix.Translation(c) @ (rot or Matrix()) @ Matrix.Diagonal((r[0], r[1], r[2], 1))
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0, matrix=M)


def pillow(bm, c, r, rot=None):
    """Rounded box (soft corners) with half sizes r."""
    se = lambda q: math.copysign(abs(q) ** (1 / 3), q)
    M = Matrix.Translation(c) @ (rot or Matrix())
    for v in bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=1.0)['verts']:
        v.co = M @ Vector([se(q) * h for q, h in zip(v.co.normalized(), r)])


def axes(x, y, z):
    return Matrix((x, y, z)).transposed().to_4x4()


def sstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def pw(pts, x):
    """Piecewise-linear lookup in [(x, y), ...]."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * min(1.0, max(0.0, (x - x0) / (x1 - x0)))
    return pts[-1][1]


def circ(c, ax, r, rt=0.0012, n=24):
    ax = ax.normalized()
    x = ax.orthogonal().normalized()
    y = ax.cross(x)
    return [(c + (x * math.cos(6.2832 * i / n) + y * math.sin(6.2832 * i / n)) * r, rt) for i in range(n + 1)]


def spline(pts, n=5):
    """Catmull-Rom through points -> denser list."""
    Q, out = [pts[0]] + list(pts) + [pts[-1]], []
    for i in range(1, len(Q) - 2):
        out += [Vector(cr(Q[i - 1], Q[i], Q[i + 1], Q[i + 2], k / n)) for k in range(n)]
    return out + [Vector(pts[-1])]


def ik(S, W, la, lb, pole):
    """Two-bone arm: elbow for shoulder S and wrist target W (clamped to reach), bent towards pole."""
    d = W - S
    L = min(d.length, (la + lb) * 0.999)
    dh = d.normalized()
    a_ = (la * la - lb * lb + L * L) / (2 * L)
    pp = pole - dh * pole.dot(dh)
    return S + dh * a_ + pp.normalized() * math.sqrt(max(la * la - a_ * a_, 0.0)), S + dh * L


VOX = 0.0045                 # town use: person.py fused at 0.0022 to 0.0035 (close-up); this is about 2 px in the line-up
UA, FA = 0.148, 0.143        # arm segments: 8% shorter than the round 5 free arm, used for BOTH arms
REACH = math.sqrt(UA * UA + FA * FA + 2 * UA * FA * math.cos(R(20)))  # relaxed arm = elbow bent 20 degrees
HAND_K, HAND_KY = 0.76, 1.18  # round 2: hands x0.8 (was 0.95)
CHIN = 0.856                 # chin height in body units (adult body below the chin is person.py's)
SHIRT = [(0.414, 0.127, 0.112, 46), (0.478, 0.127, 0.103, 37), (0.54, 0.128, 0.100, 27), (0.60, 0.126, 0.096, 22), (0.68, 0.138, 0.099, 15),
         (0.74, 0.146, 0.102, 15), (0.785, 0.135, 0.089, 24), (0.806, 0.093, 0.066, 42), (0.816, 0.066, 0.058, 62)]
DRESS = [(0.305, 0.138, 0.112, 0), (0.40, 0.132, 0.106, 0), (0.50, 0.124, 0.099, 0), (0.55, 0.120, 0.095, 0),
         (0.625, 0.100, 0.078, 0)]  # round 4: fitted waist, A-line skirt, knee hem = 1.15 x the hip width
# round 4: the open overshirt follows the body (tee / pelvis + 0.012), hangs straight below the hip; g = half front gap (0.08 m)
OVERSHIRT = [(0.414, 0.123, 0.102, 19), (0.478, 0.123, 0.100, 19), (0.54, 0.124, 0.098, 19), (0.60, 0.122, 0.094, 19), (0.68, 0.141, 0.103, 16),
             (0.74, 0.146, 0.104, 16), (0.785, 0.135, 0.090, 20), (0.806, 0.093, 0.066, 42), (0.816, 0.066, 0.058, 62)]
TEE = [(0.592, 0.098, 0.074), (0.612, 0.104, 0.079), (0.635, 0.118, 0.087), (0.68, 0.131, 0.092), (0.74, 0.139, 0.094),
       (0.785, 0.127, 0.080), (0.806, 0.084, 0.058), (0.818, 0.050, 0.045)]
PELVIS = [(0.505, 0.086, 0.076), (0.53, 0.108, 0.084), (0.57, 0.110, 0.084), (0.612, 0.106, 0.080)]
HAIRLINES = {
    'short': [(0, 43), (25, 42), (45, 38), (58, 28), (68, 16), (78, 10), (100, 9), (116, -8), (135, -27), (180, -31)],
    'long': [(0, 42), (30, 40), (48, 33), (60, 20), (70, 6), (80, -4), (100, -12), (120, -30), (180, -44)],
    'bob': [(0, 41), (8, 35), (20, 28), (38, 26), (50, 10), (60, -24), (74, -40), (180, -46)],  # fringe split at the centre
}
HAIR_P = {'short': (0.03, 0.06, 0.06), 'long': (0.05, 0.04, 0.04), 'bob': (0.06, 0.05, 0.075), 'cap': (0.03, 0.0, 0.0)}  # side, top, clump amp
HAIR_TOP = {'short': 1.085, 'long': 1.06, 'bob': 1.07, 'cap': 1.06, 'bald': 1.0}  # head height incl. hair / skull height
ARM_OFF = {'swing_back': (-0.074, 0.040, -0.27), 'swing_bent': (-0.105, 0.045, -0.255), 'swing_fwd': (0.10, 0.03, -0.26), 'hang': (0.035, 0.055, -0.28)}


def make_person(spec, location=(0, 0, 0), heading=0.0, scale=1.0, **over):
    """Build one figure. spec = key of SPECS or a dict with the same fields; **over overrides fields
    (e.g. seat_h=0.09, balloon=False, top_col='#...'). Returns the root empty; all parts are its children.
    root['seconds'], root['head_ratio'], root['parts'] = {class: object name} are set for measuring."""
    s = dict(SPECS[spec] if isinstance(spec, str) else spec, **over)
    t0, col, nm, parts = time.time(), bpy.context.scene.collection, s['name'], []

    def obj(name, bm, m, voxel=0.0, smooth=0, solid=0.0):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(nm + '.' + name)
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.materials.append(m)
        ob = bpy.data.objects.new(nm + '.' + name, me)
        col.objects.link(ob)
        if solid:
            md = ob.modifiers.new('solid', 'SOLIDIFY')
            md.thickness, md.offset = solid, 0.0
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
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', 1.0, 2, True
        for sp_ in splines:
            sp = cu.splines.new('POLY')
            sp.points.add(len(sp_) - 1)
            for p, (v, r) in zip(sp.points, sp_):
                p.co, p.radius = (v[0], v[1], v[2], 1), r
        cu.materials.append(m)
        ob = bpy.data.objects.new(nm + '.' + name, cu)
        col.objects.link(ob)
        parts.append(ob)
        return ob

    # ---------------- proportions: body below the chin is fixed, the head is sized from head/height
    pose, fem, style = s['pose'], s.get('fem', False), s['hair']
    hr = s.get('head', 0.208)                       # adult: 0.189 x 1.1 (town fix)
    LEGD = -(1 - s.get('leg', 1.0)) * 0.455         # shorter legs (children): the hips and all above come down
    CH = CHIN + LEGD                                # standing chin height
    lk = s.get('limb', 1.0)                         # limb thickness (children 1.3)
    head_h = CH * hr / (1 - hr)
    HC = head_h / 2 / HAIR_TOP[style]
    HS = HC / 0.0947
    T = CH + head_h
    kw = scale * s.get('height', 1.0) / T           # world units per body unit
    walk, sit = pose == 'walk', pose == 'sit'
    zh = ((s['seat_h'] / kw if s.get('seat_h') is not None else 0.25) + 0.05) if sit else 0.53 + LEGD  # hip joint height
    dz = zh - 0.53
    lean = (lambda z: 0.03 + 0.07 * max(0.0, z - 0.5)) if walk else (lambda z: (0.03 - math.tan(R(s.get('lean_back', 0)))) * max(0.0, z - 0.5))
    yaw_at = (lambda z: -6 + 16 * sstep(0.5, 0.8, z)) if walk else (lambda z: 0.0)
    U = lambda f, l, u: P(f, l, u + dz)             # upper body follows the hips (seated)

    def tors(z, l, f=0.0):
        y = R(yaw_at(z))
        return U(lean(z) + f * math.cos(y) - l * math.sin(y), l * math.cos(y) + f * math.sin(y), z)

    # women, relative to the man's body: hips x1.05, waist x0.78, shoulders x0.88, slimmer neck and arms
    sf = 0.88 if fem else 1.0
    wk = (lambda z: pw([(0.55, 1.05), (0.625, 0.85), (0.70, 0.87), (0.76, 0.88), (0.82, 0.94)], z)) if fem else (lambda z: 1.0)
    ak, nk = (0.85 if fem else 1.0) * lk, 0.82 if fem else 1.0
    grow, hem = s.get('grow', 0.0), s['hem']
    shk = 1.0 if s.get('height', 1.0) < 0.8 else 1.15 * (1.0 if fem else 1.134)   # round 3: adults x1.15; round 4: men x1.08; round 5: x1.05 more
    shw = lambda z: pw([(0.68, 1.0), (0.74, shk), (0.785, shk), (0.806, 1 + (shk - 1) * 0.4), (0.816, 1.0)], z)
    pale = sum(int(s['skin'][i:i + 2], 16) for i in (1, 3, 5)) >= 330
    base = [(z, rx * wk(z) * shw(z), ry * wk(z), g) for z, rx, ry, g in (OVERSHIRT if s.get('open') else SHIRT)]
    if s['top'] == 'dress':
        rows = DRESS + [r for r in base if r[0] > 0.66]
    else:
        rows = [(hem,) + tuple(pw([(r[0], r[i]) for r in base], hem) for i in (1, 2, 3))] + [r for r in base if r[0] > hem + 0.012]

    def surf(z, l, front=1, out=0.008):
        """Point just off the top's surface at height z, l to the left; front = 1 or -1 (back)."""
        rx, ry = (pw([(r[0], r[i]) for r in rows], z) + grow for i in (1, 2))
        return tors(z, l, front * (ry * math.sqrt(max(0.06, 1 - (l / rx) ** 2)) + out))

    M_SKIN = clay('skin', s['skin'], 0.6, bump=0.04, var=0.03, sss=0.12, fine=500)
    M_TOP = clay('top', s['top_col'], weave='plain', wscale=74, var=0.04, **CLOTH)  # no emission, ever
    M_HAIR = clay('hair', s['hair_col'], 0.7, bump=0.05, var=0.04, fine=160)

    # ---------------- feet first, then legs
    ANK = Vector((0, -0.008, 0.075))
    M_SHOE = clay('shoe', s['shoe_col'], 0.45, bump=0.08, var=0.02, fine=300)
    M_SOLE = clay('sole', '#2E2A3C', 0.6, bump=0.15, var=0.03, fine=200)  # dark soles, never the ground colour

    def shoe(name, ankle, yaw, pitch, ground=True):
        M = Matrix.Translation(ankle) @ Matrix.Rotation(R(180 + yaw), 4, 'Z') @ Matrix.Rotation(R(-pitch), 4, 'X') @ Matrix.Translation(-ANK)
        if ground:
            zmin = min((M @ Vector(p)).z for p in ((0, -0.05, 0), (0, 0.114, 0), (0.035, 0.07, 0), (-0.035, 0.07, 0)))
            M = Matrix.Translation((0, 0, -zmin)) @ M
        bm = bmesh.new()
        loft(bm, [ring((0, y, 0.011), w, 0.011) for y, w in ((-0.044, 0.022), (-0.028, 0.029), (0.0, 0.031), (0.035, 0.030),
                                                             (0.07, 0.036), (0.095, 0.031), (0.106, 0.022))], n=4.0, capk=0.4)
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        obj(name + '_sole', bm, M_SOLE)
        bm = bmesh.new()
        loft(bm, [ring((0, y, cz), rx, rz) for y, cz, rx, rz in (
            (-0.038, 0.050, 0.022, 0.038), (-0.015, 0.050, 0.029, 0.040), (0.012, 0.046, 0.030, 0.036), (0.040, 0.038, 0.031, 0.028),
            (0.070, 0.031, 0.033, 0.021), (0.095, 0.027, 0.028, 0.016), (0.104, 0.024, 0.021, 0.012))], n=2.6, capk=0.5)
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        obj(name + '_upper', bm, M_SHOE)
        return M @ ANK

    H_L, H_R = tors(0.53, 0.056), tors(0.53, -0.056)
    if walk:    # left leg forward and planted, right leg back on its toe
        A_L, A_R = shoe('shoeL', P(0.140, 0.068, 0.075), -7, 0), shoe('shoeR', P(-0.165, -0.080, 0.135), 5, 55)
        K_L, K_R = P(0.105, 0.064, 0.300), P(-0.005, -0.070, 0.298)
    elif sit:   # thighs horizontal, shins vertical; low seat = feet forward, high seat = feet dangle
        SHIN = 0.225
        fx = math.sqrt(max(0.0, SHIN ** 2 - min(SHIN, zh - 0.075) ** 2))
        az = max(0.075, zh - SHIN)
        A_L, A_R = (shoe('shoe' + n_, P(0.23 + fx, sg * 0.066, az), sg * 6, 0, ground=az <= 0.0751) for n_, sg in (('L', 1), ('R', -1)))
        K_L, K_R = P(0.23, 0.066, zh), P(0.23, -0.066, zh)
    else:       # standing, left foot a little forward, toes out
        st_, rlx = s.get('stance', 0.069), s.get('relax')   # relax: weight on the left leg, right knee forward
        A_L = shoe('shoeL', P(0.030, st_ + 0.001, 0.075), 10, 0)
        A_R = shoe('shoeR', P(0.012, -st_ - 0.014, 0.075), -20, 0) if rlx else shoe('shoeR', P(-0.012, -st_ + 0.001, 0.075), -8, 0)
        kz = 0.075 + (zh - 0.075) * 0.4945
        K_L, K_R = P(0.030, st_ - 0.003, kz), (P(0.052, -st_ - 0.004, kz - 0.006) if rlx else P(0.004, -st_ + 0.005, kz))
    LEGS = ((1, H_L, K_L, A_L), (-1, H_R, K_R, A_R))
    kind = s['legs']
    if kind != 'bare':
        denim = kind == 'jeans'
        M_LEG = clay('denim' if denim else 'legs', s['legs_col'], weave='twill' if denim else 'plain', wscale=80,
                     var=0.08 if denim else 0.04, **CLOTH)
        bm, bc = bmesh.new(), bmesh.new()
        pk, tk = 0.92 if s['top'] == 'dress' else 1.05 if fem else 1.0, 0.85 if fem else 1.0
        pel = [(z, rx * pk, ry * pk) for z, rx, ry in PELVIS[:3]]
        if s.get('high_waist'):  # the waistband climbs to the waist; the top is tucked inside it
            pel += [(0.60, 0.113, 0.087), (0.625, 0.107, 0.082), (0.648, 0.108, 0.083)]
        else:
            pel.append((PELVIS[3][0], PELVIS[3][1] * tk, PELVIS[3][2] * tk))
        loft(bm, [ring(tors(z, 0), rx, ry, yaw_at(z)) for z, rx, ry in pel], seg=32)
        for sgn, H, K, A in LEGS:
            sh = (K - A).normalized()
            if kind == 'shorts':
                loft(bm, [ring(H, 0.052 * lk), ring(H.lerp(K, 0.45), 0.056 * lk), ring(H.lerp(K, 0.78), 0.059 * lk)], cap='flat')
                continue
            rr = {'wide': (0.052, 0.056, 0.054, 0.053, 0.051), 'leggings': (0.046, 0.045, 0.038, 0.036, 0.028)}.get(
                kind, (0.050, 0.053, 0.048, 0.0468, 0.043))
            hm = A + sh * (0.02 if kind in ('wide', 'leggings') else 0.045)
            loft(bm, [ring(H, rr[0]), ring(H.lerp(K, 0.45) + P(0.006, sgn * 0.004, 0), rr[1]), ring(K, rr[2]),
                      ring(K.lerp(hm, 0.5) - P(0.006, 0, 0), rr[3]), ring(hm, rr[4])], capk=0.3)
            if denim:   # rolled cuff shows the pale inside
                loft(bc, [ring(hm - sh * 0.002, 0.050), ring(hm + sh * 0.013, 0.051), ring(hm + sh * 0.027, 0.050)], cap='flat')
        obj('legs', bm, M_LEG, voxel=VOX, smooth=4)
        if denim:
            obj('cuffs', bc, clay('denim_inside', '#5F7CB6', weave='twill', wscale=80, **CLOTH))
        else:
            bc.free()
    bm = bmesh.new()    # skin: ankles, or whole legs under shorts / a dress
    for sgn, H, K, A in LEGS:
        sh = (K - A).normalized()
        if kind in ('bare', 'shorts'):
            loft(bm, [ring(H.lerp(K, 0.3), 0.044 * lk), ring(K, 0.037 * lk), ring(K.lerp(A, 0.4), 0.037 * lk), ring(A - sh * 0.01, 0.026 * lk)])
        else:
            loft(bm, [ring(A - sh * 0.01, 0.024), ring(A + sh * 0.03, 0.025), ring(A + sh * 0.08, 0.028)])
    obj('legskin', bm, M_SKIN)
    if s.get('socks'):  # striped socks (town-size detail)
        bs, bq = bmesh.new(), bmesh.new()
        for sgn, H, K, A in LEGS:
            sh = (K - A).normalized()
            loft(bs, [ring(A - sh * 0.012, 0.037), ring(A + sh * 0.05, 0.045), ring(A + sh * 0.10, 0.052)], cap='flat')
            for h in (0.030, 0.066):
                loft(bq, [ring(A + sh * h, 0.0445 + h * 0.13), ring(A + sh * (h + 0.018), 0.047 + h * 0.13)], cap='flat')
        obj('socks', bs, clay('sock', s.get('cap_col', '#B5504A'), var=0.03, **CLOTH))
        obj('sock_stripes', bq, clay('sock_stripe', '#F2E8D0', 0.8, bump=0.1, var=0.03))

    # ---------------- arms: wrist targets per action, elbow by two-bone IK
    def target(act, sg, S):
        out = P(0, sg, 0)
        if act in ARM_OFF:
            f, l, u = ARM_OFF[act]
            bend = 35 if act == 'swing_bent' else 20
            return S + P(f, sg * l, u).normalized() * math.sqrt(UA * UA + FA * FA + 2 * UA * FA * math.cos(R(bend))), P(-1, 0, 0), out, 1.0, None
        if act == 'cup':
            return U(lean(0.67) + 0.13, sg * 0.135, 0.665), P(-0.4, sg, -0.5), out, 1.5, None
        if act == 'balloon':
            return S + P(0.13, sg * 0.05, -0.015), P(-0.2, sg * 0.6, -1), out, 2.6, None  # fist at shoulder height, elbow bent down
        if act == 'book':   # elbows by the sides, palms on the outer halves of the open book on the lap
            return U(lean(0.62) + 0.125, sg * 0.100, 0.640), P(-1, sg * 0.5, -0.4), Vector((0, 0, 1)), 0.5, P(1, -sg * 0.45, 0.1)
        if act == 'phone':
            return U(lean(0.61) + 0.15, sg * 0.04, 0.61), P(0, sg * 0.6, -1), P(1, 0, 0), 1.3, P(0.6, 0, 1)  # round 5: at chest height, elbow bent, screen to the face
        if act == 'table':  # upper arm down, forearm forward and level, palm down
            return S + P(0.17, -sg * 0.01, -0.125), P(-1, 0, -0.2), Vector((0, 0, 1)), 0.3, P(1, 0, 0)
        tgt = {'strap': surf(0.70, sg * 0.10 * sf, 1, 0.03), 'xhi': surf(0.70, -0.005, 1, 0.03), 'xlo': surf(0.625, 0.075, 1, 0.03)}[act]
        return tgt - P(0.3, -sg * 0.7, 0.55).normalized() * 0.05, P(-0.3, sg, -0.6), P(1, 0, 0), 1.6, None

    def hand(bm, W, ydir, zdir, curl, flip):
        """Mitten hand from the wrist W: y to the fingertips, z out of the back of the hand, thumb on +x (flip for right hands)."""
        k, y = HAND_K, ydir.normalized()
        z = (zdir - y * zdir.dot(y)).normalized()
        x = y.cross(z) * (-1 if flip else 1)
        Tt = lambda px, py, pz: W + (x * px + y * py * HAND_KY + z * pz) * k
        blob(bm, Tt(0, 0.040, 0), (0.034 * k, 0.046 * k * HAND_KY, 0.016 * k), axes(x, y, z))
        # four fingers that overlap only a little: the three valleys between them stay as shallow grooves (no remesh)
        fr = (0.82 if pale else 1.0) * k    # pale skin washes the grooves out under this rig: thinner fingers keep them
        for fx_, ln in ((-0.0246, 0.93), (-0.0082, 1.0), (0.0082, 1.0), (0.0246, 0.95)):
            loft(bm, [ring(Tt(fx_, 0.05, 0), 0.0108 * fr, 0.0108 * fr), ring(Tt(fx_, 0.07 + 0.03 * ln, -0.007 * curl), 0.0106 * fr, 0.0104 * fr),
                      ring(Tt(fx_, 0.07 + 0.05 * ln, -0.024 * curl), 0.0095 * fr, 0.009 * fr)], side=x, seg=12)
        # separate thumb, angled clear of the palm
        loft(bm, [ring(Tt(0.024, 0.016, -0.004), 0.0125 * k), ring(Tt(0.052, 0.040, -0.012), 0.0115 * k), ring(Tt(0.074 if pale else 0.064, 0.066, -0.020), 0.010 * k)],
             side=z, seg=12)
        return x, y, z

    bt, hands = bmesh.new(), {}     # the top: torso + both sleeves in one skin
    is_open = s.get('open', False)
    if is_open:
        loft(bt, [ring(tors(z, 0, 0.016 * sstep(0.52, 0.45, z)), rx, ry, yaw_at(z), -90 + g, 270 - g) for z, rx, ry, g in rows], seg=48, open_=True, sub=6)
        for v in bt.verts:  # two soft slanting folds (0.008 crest to valley) at the waist, strongest at the sides
            z_ = v.co.z - dz
            c = tors(z_, 0)
            d = Vector((v.co.x - c.x, v.co.y - c.y, 0))
            th = math.atan2(d.y, d.x)
            v.co += d.normalized() * 0.005 * (0.45 + 0.55 * abs(math.cos(th))) * math.cos(6.2832 * (z_ - 0.60 - 0.018 * math.sin(th)) / 0.055) * sstep(0.50, 0.545, z_) * sstep(0.665, 0.63, z_)
    else:
        loft(bt, [ring(tors(z, 0), rx + grow, ry + grow, yaw_at(z)) for z, rx, ry, g in rows], seg=48 if s['top'] == 'dress' else 40, capk=0.25)
        if s['top'] == 'dress':     # six soft pleat grooves, 0.012 deep at the hem (one at the front centre, crests between), fading out below the belt
            for v in bt.verts:
                c = tors(v.co.z - dz, 0)
                d = Vector((v.co.x - c.x, v.co.y - c.y, 0))
                if d.length > 1e-4:
                    saw = (math.atan2(d.y, d.x) * PLEATS / 6.2832 + 0.25) % 1.0     # round 5: knife pleats (slow rise, steep return = a dark band each)
                    v.co += d.normalized() * PLEAT * (min(saw / 0.85, (1 - saw) / 0.15) - 0.5) * sstep(0.60, 0.45, v.co.z - dz)
    bcuff = bmesh.new()
    for sg, act in zip((1, -1), s['arms']):
        if act == 'balloon' and not s.get('balloon', True):
            act = 'hang'
        S = tors(0.776, sg * 0.118 * sf * shk)
        Wt, pole, zdir, curl, ydir = target(act, sg, S)
        E, W = ik(S, Wt, UA, FA, pole)
        d, hinge, Z, neck = W - E, (E - S).cross(W - E), Vector((0, 0, 1)), Vector((-sg, 0, 0))
        hinge = hinge if hinge.length > 1e-5 else (E - S).orthogonal()
        head_r = [ring(S + neck * 0.035 - Z * 0.016, 0.026), ring(S + neck * 0.004 - Z * 0.010, 0.037)]
        if s['top'] == 'dress':     # round 4: short sleeve hugging the arm, ending in a cuff
            loft(bt, head_r + [ring(S.lerp(E, 0.3), 0.040 * ak), ring(S.lerp(E, 0.56), 0.038 * ak)], side=hinge, cap='flat')
            loft(bcuff, [ring(S.lerp(E, q), 0.038 * ak + 0.005) for q in (0.49, 0.535, 0.58)], side=hinge, cap='flat')
        elif s['sleeve'] == 'short':
            loft(bt, head_r + [ring(S.lerp(E, 0.3), 0.043 * ak + grow), ring(S.lerp(E, 0.58), 0.045 * ak + grow)], side=hinge, cap='flat')
        elif is_open:   # round 5: two folds (0.008 crest to valley) above the elbow, one below
            loft(bt, head_r + [ring(S.lerp(E, 0.45), 0.041 * ak), ring(S.lerp(E, 0.62), 0.046 * ak), ring(S.lerp(E, 0.74), 0.038 * ak), ring(S.lerp(E, 0.86), 0.046 * ak),
                               ring(E, 0.038 * ak), ring(E + d * 0.14, 0.045 * ak),
                               ring(E + d * s['sleeve'], 0.036 * ak)], side=hinge)
        else:   # both sleeves end at the same point along the forearm
            loft(bt, head_r + [ring(S.lerp(E, 0.5), 0.041 * ak + grow), ring(E, 0.039 * ak + grow), ring(E + d * s['sleeve'], 0.035 * ak + grow)], side=hinge)
        ba = bmesh.new()
        wr = 0.023 * math.sqrt(ak)
        loft(ba, [ring(S.lerp(E, 0.3), 0.033 * ak), ring(E, 0.033 * ak), ring(E + d * 0.55, 0.031 * ak), ring(W, wr), ring(W + d.normalized() * 0.02, wr)], side=hinge)
        bh = bmesh.new()
        hands[sg] = (W,) + hand(bh, W, ydir or d, zdir, curl, sg < 0)
        obj('arm' + 'RL'[sg > 0], ba, M_SKIN, voxel=0.0035, smooth=3)
        obj('hand' + 'RL'[sg > 0], bh, M_SKIN)
    if bcuff.verts:
        obj('cuffs', bcuff, clay('collar', s.get('collar') or shade(s['top_col'], 0.72), var=0.02, **CLOTH))
    else:
        bcuff.free()
    obj('top', bt, M_TOP, voxel=0.003 if is_open else VOX, smooth=2 if is_open else 3, solid=0.006 if is_open else 0.0)
    if is_open:  # the T-shirt under the open shirt
        bm = bmesh.new()
        loft(bm, [ring(tors(z, 0), rx, ry, yaw_at(z)) for z, rx, ry in TEE], seg=40, capk=0.25)
        obj('tee', bm, clay('tee', s['tee_col'], weave='plain', wscale=74, var=0.03, **CLOTH), voxel=VOX, smooth=3)

    # ---------------- head (approved face recipe)
    HA, HB, HN = 0.0745 * HS, 0.085 * HS, 2.6
    HEAD_W = 2 * HA * 1.05
    HEAD_C = U(lean(0.95) + 0.004, 0, CHIN + HC)
    MH = Matrix.Translation(HEAD_C) @ Matrix.Rotation(R(s.get('head_yaw', 25)), 4, 'Z') @ Matrix.Rotation(R(s.get('head_pitch', 0)), 4, 'X') @ Matrix.Rotation(R(4), 4, 'Y')

    def hdir(d, k=1.0):
        q = (abs(d.x / HA) ** HN + abs(d.y / HB) ** HN + abs(d.z / HC) ** HN) ** (-1 / HN)
        p = d * q
        p.x *= 1 - 0.15 * min(1.0, max(0.0, -p.z / HC)) ** 2
        return p * k

    def hs(phi, el, k=1.0):
        """phi: 0 = face front, + = the figure's left; el: elevation. Degrees."""
        return hdir(Vector((math.sin(R(phi)) * math.cos(R(el)), -math.cos(R(phi)) * math.cos(R(el)), math.sin(R(el)))), k)

    bm = bmesh.new()
    for v in bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)['verts']:
        v.co = hdir(v.co.normalized())
    blob(bm, hs(0, -9, 1.03), Vector((0.0095, 0.012, 0.012)) * HS)     # skin-colour nose
    bmesh.ops.transform(bm, matrix=MH, verts=bm.verts)
    loft(bm, [ring(U(lean(0.79), 0, 0.785), 0.038 * nk), ring(U(lean(0.83) + 0.002, 0, 0.83), 0.035 * nk), ring(HEAD_C - Vector((0, 0, 0.06 * HS)), 0.035 * nk)])
    obj('head', bm, M_SKIN, voxel=0.004, smooth=4)
    bm = bmesh.new()    # ears on every head: separate skin lumps 0.14 of the head tall, pushed out through long hair
    for sg in (-1, 1):
        blob(bm, hs(sg * 90, -5, {'long': 1.06, 'bob': 1.13}.get(style, 1.0)), Vector((0.011, 0.012, 0.0133)) * HS)
    bmesh.ops.transform(bm, matrix=MH, verts=bm.verts)
    obj('ears', bm, M_SKIN)

    def shell(name, m, kfn, seg=96, rg=72):
        """Separate raised mass on the head: the skull pushed out by kfn(d, phi, el); under the skin where kfn < 0."""
        bm = bmesh.new()
        for v in bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rg, radius=1.0)['verts']:
            d = v.co.normalized()
            v.co = MH @ hdir(d, 1 + kfn(d, math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(max(-1.0, min(1.0, d.z))))))
        return obj(name, bm, m)

    if style != 'bald':
        key = style if style in HAIRLINES else 'short'
        LINE, (side_k, top_k, AMP) = HAIRLINES[key], HAIR_P[style]
        QUIFF = Vector((0.166, -0.621, 0.766)).normalized()

        def hair_k(d, ph, el):  # clumped mass: rounded clumps with crisp valleys, swept diagonally
            top, aph = sstep(12, 48, el), abs(ph)
            u = math.degrees(math.asin(max(-1.0, min(1.0, 0.82 * d.x + 0.46 * d.y))))
            t = (u + 4 * math.sin(R(2.3 * u + 40)) + 78) / 23.0
            amp = AMP * (0.8 + 0.4 * ((math.floor(t) * 37) % 5) / 4)
            lob = math.sin(math.pi * (t - math.floor(t))) ** 0.7
            ridge = amp * lob * (0.85 + 0.15 * math.sin(R(3.1 * math.degrees(math.asin(max(-1.0, min(1.0, d.y)))) + 70 * math.floor(t))))
            edge = sstep(-1.0, 3.5, el - pw(LINE, aph) + 5.0 * (lob - 0.6) * sstep(60, 30, aph))
            q = math.exp(-(math.degrees(d.angle(QUIFF)) / 20) ** 2) if style == 'short' else 0.0
            bob = 0.10 * sstep(5, -35, el) * sstep(45, 62, aph) if style == 'bob' else 0.0  # the bob swings out at the jaw
            return -0.03 + edge * (0.03 + side_k + top_k * top + (ridge if style == 'cap' else (0.5 + 0.5 * top) * ridge if style == 'bob' else top * ridge) * (1 + 1.2 * q) + 0.09 * q + bob)

        shell('hair', M_HAIR, hair_k)
        bm = bmesh.new()
        if s.get('tail'):   # low ponytail down the back
            b0 = MH @ hs(180, -28, 1.03)
            loft(bm, [ring(b0, 0.026), ring(b0 + P(-0.022, 0, -0.035), 0.033), ring(tors(0.72, 0.005, -0.125), 0.031),
                      ring(tors(0.655, 0.01, -0.118), 0.024), ring(tors(0.61, 0.012, -0.108), 0.010)])
        if s.get('bun'):
            blob(bm, MH @ hs(180, 48, 1.22), (0.046 * HS,) * 3)
            blob(bm, MH @ hs(180, 48, 1.02), (0.034 * HS,) * 3)
        if bm.verts:
            obj('hair2', bm, M_HAIR)
        else:
            bm.free()
    if style == 'cap':
        M_CAP = clay('cap', s['cap_col'], weave='plain', wscale=90, var=0.03, **CLOTH)
        shell('cap', M_CAP, lambda d, ph, el: -0.03 + sstep(-1.0, 2.5, el - 26 + 15 * sstep(60, 150, abs(ph))) * 0.10)
        bm = bmesh.new()    # brim, peak tilted up 15 degrees so the face shows
        BR = MH.to_3x3().to_4x4() @ Matrix.Rotation(R(-15), 4, 'X')
        blob(bm, MH @ hs(0, 28) + BR @ Vector((0, -0.050 * HS, -0.004 * HS)), (0.066 * HS, 0.070 * HS, 0.008 * HS), BR)
        obj('brim', bm, M_CAP)

    MOUTH_TOP, MOUTH_HW, MOUTH_H = -28.5, 15.0, 7.6
    MOUTH_EDGE = lambda ph: MOUTH_TOP + 1.0 * (ph / MOUTH_HW) ** 2
    dark_skin = not pale
    M_MOUTH = clay('mouth', s['mouth_col'] if s.get('mouth_col') else '#8A3F38' if s.get('beard') else '#5E1F1B' if dark_skin else '#7E3A36', 0.7, bump=0, var=0)
    M_WHITE = clay('eye_white', '#F2EEE8', 0.3, bump=0, var=0)
    if s.get('beard'):  # town beard: one matte mass trimmed to the jaw, a shallow bed for the small mouth
        BEARD_TOP = [(0, -20), (20, -20), (30, -25), (45, -23), (60, -17), (70, -4), (80, 14), (88, 14)]

        def mouth_sd(ph, el):
            u, v = ph / MOUTH_HW, (MOUTH_EDGE(ph) - el) / MOUTH_H
            return min(v, 1 - math.hypot(u, v))

        def beard_k(d, ph, el):
            full = sstep(-1.2, 2.5, min(pw(BEARD_TOP, abs(ph)) - el, 88 - abs(ph), el + 44.0))
            taper = 1 - 0.7 * sstep(-25, 12, el) * sstep(55, 75, abs(ph))
            return -0.03 + full * (0.03 + 0.05 * taper) - 0.022 * sstep(-0.1, 0.25, mouth_sd(ph, el))

        shell('beard', clay('beard', s['hair_col'], 0.85, bump=0.05, var=0.04, fine=160), beard_k)

        def mouth_patch(name, m, k, r1, t0, t1, vmax=9.0):
            bm = bmesh.new()

            def pt(r_, t):
                u, v = r_ * math.cos(t), min(vmax, r_ * math.sin(t))
                return bm.verts.new(MH @ hs(u * MOUTH_HW, MOUTH_EDGE(u * MOUTH_HW) - v * MOUTH_H, k))
            rws = [[pt(r1 * q / 6, t0 + (t1 - t0) * j / 24) for j in range(25)] for q in range(1, 7)]
            c = pt(0, 0)
            for j in range(24):
                bm.faces.new((c, rws[0][j], rws[0][j + 1]))
                for ra, rb in zip(rws, rws[1:]):
                    bm.faces.new((ra[j], rb[j], rb[j + 1], ra[j + 1]))
            return obj(name, bm, m)

        mouth_patch('mouth', M_MOUTH, 1.037, 1.1, -0.12, 3.2616)
        mouth_patch('teeth', M_WHITE, 1.040, 0.93, 0.03, 3.1116, vmax=0.24)
    else:               # clear small smile arc, 0.25 head wide
        mw_, mc_, mr_ = s.get('mouth', (0.25, 4.2, 0.0033))     # width / head width, curve (degrees), tube radius
        tube('mouth', [[(MH @ hs(i * 6.0 * mw_, -31.5 + mc_ * (i / 11.0) ** 2, 1.008), mr_ * HS) for i in range(-11, 12)]], M_MOUTH)

    EYE_PHI, EYE_EL = 16.0, 5.0
    EYE_R = 0.0472 * HEAD_W     # renders as discs 0.08 of the head width (0.0565 rendered 0.09)
    PUP_R = 0.80 * EYE_R        # renders 0.65 of the disc (0.58 rendered 0.5): soft dark eyes, not stares
    hy = s.get('head_yaw', 25)  # the head is turned away from the heading: pupils glance back towards it (down at a book)
    GPH, GEL = s['gaze'] if s.get('gaze') else (-0.5, -1.2) if s.get('head_pitch', 0) > 0 else ((-1.2 if hy > 0 else 1.2 if hy < 0 else 0.0), 0.0)

    def cap(bm, phi, el, rad, k0, k1):
        """Round patch lying ON the skull: edge flush (k0), centre slightly proud (k1). No rim."""
        c = hs(phi, el)
        n = c.normalized()
        tx = Vector((0, 0, 1)).cross(n).normalized()
        tz = n.cross(tx)
        rws = [[bm.verts.new(MH @ hdir((c + (tx * math.cos(0.19635 * j) + tz * math.sin(0.19635 * j)) * rad * q).normalized(),
                                       0.975 if q > 1 else k0 + (k1 - k0) * (1 - q * q))) for j in range(32)] for q in (0.25, 0.5, 0.75, 0.9, 1.0, 1.03)]
        ctr = bm.verts.new(MH @ hdir(c.normalized(), k1))
        for j in range(32):
            bm.faces.new((ctr, rws[0][j], rws[0][(j + 1) % 32]))
            for ra, rb in zip(rws, rws[1:]):
                bm.faces.new((ra[j], rb[j], rb[(j + 1) % 32], ra[(j + 1) % 32]))

    if s.get('eyes') == 'arc':  # closed happy eyes: one dark upward arc per eye (about one reference face in six)
        tube('eye_arc', [[(MH @ hs(sg * EYE_PHI + 6.5 * i / 5, EYE_EL - 1.0 + 3.6 * (1 - (i / 5) ** 2), 1.012), (0.0030 - 0.0010 * (i / 5) ** 2) * HS)
                          for i in range(-5, 6)] for sg in (-1, 1)], clay('eye', '#0E0B0A', 0.35, bump=0, var=0))
    else:
        bw, bp, bg = bmesh.new(), bmesh.new(), bmesh.new()
        for sg in (-1, 1):
            cap(bw, sg * EYE_PHI, EYE_EL, EYE_R, 1.006, 1.014)
            cap(bp, sg * EYE_PHI + GPH, EYE_EL + GEL, PUP_R, 1.016, 1.020)
            cap(bg, sg * EYE_PHI + GPH + 1.5, EYE_EL + GEL + 1.7, 0.30 * PUP_R, 1.022, 1.024)   # white glint
        obj('eye_white', bw, M_WHITE)
        obj('eye_glint', bg, M_WHITE)
        obj('eye_pupil', bp, clay('eye', '#0E0B0A', 0.35, bump=0, var=0))
    BROW = lambda sg, i: MH @ hs(sg * (EYE_PHI - 7.5 + 15 * i / 8), EYE_EL + 14.0 + 1.2 * math.sin(3.1416 * i / 8) + 1.0 * (1 - i / 4), 1.012)
    tube('brows', [[(BROW(sg, i), (0.0028 - 0.0009 * (abs(i - 4) / 4) ** 2) * HS) for i in range(9)] for sg in (-1, 1)], M_HAIR)  # thin, raised
    if s.get('glasses'):    # thin dark frames as rings, bridge and temples
        fr, G = 0.0019 * HS, []
        for sg in (-1, 1):
            c = MH @ hs(sg * EYE_PHI, EYE_EL, 1.075)
            G.append(circ(c, MH.to_3x3() @ hs(sg * EYE_PHI, EYE_EL), 1.75 * EYE_R, fr))
            G.append([(MH @ hs(sg * ph, EYE_EL + 1, 1.065 if ph < 50 else 1.03), fr) for ph in (33, 45, 60, 75, 92)])
        G.append([(MH @ hs(ph, EYE_EL + 2, 1.085), fr) for ph in (-6, 0, 6)])
        tube('glasses', G, clay('frame', '#15161A', 0.35, bump=0, var=0))

    # ---------------- one prop
    prop = s.get('prop')
    if prop == 'cup':
        W, x, y, z = hands[-1]
        CK = 1.2    # town: cup x1.2
        cup_r = lambda h: CK * (0.027 + 0.009 * (h / CK + 0.055) / 0.10)
        CA = Vector((0.05, -0.08, 1.0)).normalized()
        CC = W + y * 0.062 * HAND_K - z * (cup_r(0) + 0.015) + Vector((0, 0, 0.012))
        bm = bmesh.new()
        loft(bm, [ring(CC + CA * h, cup_r(h)) for h in (-0.055 * CK, -0.02 * CK, 0.02 * CK, 0.045 * CK)], cap='flat', seg=32, sub=2)
        loft(bm, [ring(CC + CA * h * CK, r_ * CK) for h, r_ in ((0.043, 0.0385), (0.052, 0.0385), (0.056, 0.031), (0.064, 0.030))], cap='flat', seg=32, sub=3)
        obj('cup', bm, clay('cup', '#D2CEC6', 0.5, bump=0.05, var=0.02))
        bm = bmesh.new()
        loft(bm, [ring(CC + CA * h, cup_r(h) + 0.0022) for h in (-0.036 * CK, -0.01 * CK, 0.026 * CK)], cap='flat', seg=32, sub=2)
        obj('cup_sleeve', bm, clay('kraft', '#8E6238', 0.8, weave='plain', wscale=70, bump=0.3))
    elif prop == 'phone':
        W, x, y, z = hands[-1]
        bm = bmesh.new()
        pillow(bm, W + y * 0.092 - z * 0.019, (0.037, 0.078, 0.006), axes(x, y, z))
        obj('phone', bm, clay('phone', '#1E2026', 0.3, bump=0, var=0))
    elif prop == 'balloon':
        W, x, y, z = hands[-1]
        fist = W + y * 0.05 - z * 0.010
        if s.get('balloon', True):
            BC = Vector((fist.x - 0.04, fist.y + 0.02, 1.4 * T))  # centre at 1.4x the child's height
            bm = bmesh.new()
            blob(bm, BC, (0.135, 0.135, 0.165))
            blob(bm, BC - Vector((0, 0, 0.168)), (0.016, 0.016, 0.012))
            obj('balloon', bm, clay('balloon', s['prop_col'], 0.25, bump=0, var=0))
            top = BC - Vector((0, 0, 0.17))
            sr = 0.008 * T / s.get('height', 1.0)   # 0.016 thick at adult scale 1, dark so it survives at town size
            tube('string', [[(p, sr) for p in spline([fist - Vector((0, 0, 0.06)), fist, fist.lerp(top, 0.5) + Vector((0.015, 0, 0)), top])]],
                 clay('string', '#30303A', 0.6, bump=0, var=0))
    elif prop == 'book':    # open book on the lap, tilted up towards the face
        BK, RB = U(lean(0.62) + 0.185, 0, 0.607), Matrix.Rotation(R(-18), 4, 'X')
        bm = bmesh.new()
        pillow(bm, BK + RB @ Vector((0, 0, -0.006)), (0.128, 0.088, 0.005), RB)
        obj('book', bm, clay('book', s.get('prop_col', '#B5404A'), 0.6, bump=0.08, var=0.03))
        bm = bmesh.new()
        for sg in (-1, 1):
            pillow(bm, BK + RB @ Vector((sg * 0.055, 0, 0.004)), (0.052, 0.072, 0.007), RB @ Matrix.Rotation(R(sg * 7), 4, 'Y'))
        obj('pages', bm, clay('pages', '#E9E2D0', 0.7, bump=0.05, var=0.02))
    elif prop in ('shoulder_bag', 'laptop_bag'):
        M_BAG = clay('bag', s['prop_col'], 0.6, weave='plain', wscale=90, bump=0.12, var=0.04)
        bm = bmesh.new()
        if prop == 'shoulder_bag':  # on the right shoulder, hanging at the right hip; the right hand holds the strap
            l0 = -0.19 * sf
            pillow(bm, U(lean(0.5) - 0.02, l0, 0.50), (0.036, 0.085, 0.060))
            pts = [U(lean(0.5) + 0.035, l0, 0.555), surf(0.64, -0.118 * sf), surf(0.72, -0.105 * sf), surf(0.785, -0.10 * sf), tors(0.815, -0.098 * sf),
                   surf(0.775, -0.10 * sf, -1), surf(0.70, -0.112 * sf, -1), surf(0.63, -0.13 * sf, -1), U(lean(0.5) - 0.075, l0, 0.555)]
        else:                       # cross-body: over the right shoulder, bag at the left hip, both hands on the strap
            pillow(bm, U(lean(0.47), 0.178, 0.47), (0.030, 0.110, 0.080))
            pts = [U(lean(0.47) + 0.07, 0.178, 0.548), surf(0.60, 0.10), surf(0.68, 0.02), surf(0.755, -0.06), tors(0.817, -0.092),
                   surf(0.76, -0.05, -1), surf(0.68, 0.03, -1), surf(0.60, 0.11, -1), U(lean(0.47) - 0.07, 0.178, 0.548)]
        obj('bag', bm, M_BAG)
        tube('strap', [[(p, 0.0075) for p in spline(pts)]], M_BAG)

    # ---------------- one bold town-size detail each: stripes, belt, collar, ribbed hem, print
    def band(name, m, z0, z1, out, rib=0):
        """Closed ring of cloth lying on the top between heights z0 and z1; rib = number of vertical ribs round it."""
        bm = bmesh.new()
        rad = lambda z, i: pw([(r[0], r[i]) for r in rows], z) + grow + out
        loft(bm, [ring(tors(z, 0), rad(z, 1), rad(z, 2), yaw_at(z)) for z in (z0, (z0 + z1) / 2, z1)], seg=96 if rib else 48, cap='flat', sub=2)
        if rib:
            for v in bm.verts:
                c = tors(v.co.z - dz, 0)
                d = Vector((v.co.x - c.x, v.co.y - c.y, 0))
                v.co += d * 0.035 * math.sin(rib * math.atan2(d.y, d.x))
        return obj(name, bm, m)

    for i, (z0, z1) in enumerate(s.get('stripes', ())):
        band('stripe%d' % i, clay('stripe', s['stripe_col'], weave='plain', wscale=74, var=0.04, **CLOTH), z0, z1, 0.0035)
    if s.get('belt'):
        hw = bool(s.get('high_waist'))
        zb = 0.632 if hw else 0.625
        band('belt', clay('belt', s['belt'], 0.5, bump=0.05, var=0.02), zb - 0.012, zb + 0.012, 0.010 if hw else 0.006)
        bm = bmesh.new()
        pillow(bm, surf(zb, 0, 1, 0.012 if hw else 0.008), (0.014, 0.005, 0.013))
        obj('buckle', bm, clay('buckle', '#C9A23A', 0.35, bump=0, var=0))
    if s.get('rib'):
        band('rib', clay('rib', shade(s['top_col'], 0.8), var=0.04, **CLOTH), hem - 0.006, hem + 0.032, 0.005, rib=24)
    if s.get('collar'):
        bm = bmesh.new()
        cw = wk(0.815)      # round 3: a small shirt collar lying on the neckline (lobe about 0.12 of the head), open at the front
        loft(bm, [ring(tors(0.817, 0), 0.064 * cw + grow + 0.004, 0.059 * cw + grow + 0.004, 0, -74, 254),
                  ring(tors(0.826, 0), 0.052 * nk + grow, 0.050 * nk + grow, 0, -74, 254),
                  ring(tors(0.837, 0), 0.043 * nk, 0.042 * nk, 0, -74, 254)], seg=40, open_=True)
        obj('collar', bm, clay('collar', s['collar'], var=0.02, **CLOTH), solid=0.005)
    if s.get('star'):
        bm = bmesh.new()
        ZC, LC, RO, RI = 0.672, 0.018, 0.115, 0.048     # round 5: about 0.125 m across at adult scale 1 (the child's chest is 0.15 wide), on the
        # figure's left front = the town camera side at the default heading; a grid that follows the curved chest
        def srad(th):
            a_ = math.floor(th / 36 + 1e-6) * 36
            ra, rb = (RO, RI) if round(a_ / 36) % 2 == 0 else (RI, RO)
            return ra * rb * math.sin(R(36)) / (ra * math.sin(R(th - a_)) + rb * math.sin(R(a_ + 36 - th)))
        c0 = bm.verts.new(surf(ZC, LC, 1, 0.007))
        rg = [[bm.verts.new(surf(ZC + srad(9 * j) * q / 5 * math.cos(R(9 * j)), LC + srad(9 * j) * q / 5 * math.sin(R(9 * j)), 1, 0.007))
               for j in range(40)] for q in range(1, 6)]
        for j in range(40):
            bm.faces.new((c0, rg[0][j], rg[0][(j + 1) % 40]))
            for ra_, rb_ in zip(rg, rg[1:]):
                bm.faces.new((ra_[j], rb_[j], rb_[(j + 1) % 40], ra_[(j + 1) % 40]))
        obj('star', bm, clay('star', s['star'], 0.8, bump=0, var=0))
    if is_open:     # four buttons down the open shirt's left edge (0.012 across at adult scale 1)
        bm = bmesh.new()
        for z in (0.50, 0.56, 0.62, 0.68):
            rx_, g_ = (pw([(r[0], r[i]) for r in rows], z) for i in (1, 3))
            blob(bm, surf(z, rx_ * math.sin(R(g_ + 9)), 1, 0.006), (0.0065, 0.003, 0.0065))
        obj('buttons', bm, clay('button', '#E6DCC8', 0.4, bump=0, var=0))
    if s.get('pocket'):     # patch pocket on the skirt, on a fold crest, clear of the hanging hand
        bm = bmesh.new()
        pillow(bm, surf(0.465, -0.066, 1, 0.008), (0.030, 0.005, 0.033), Matrix.Rotation(R(-22), 4, 'Z') @ Matrix.Rotation(R(-10), 4, 'X'))
        obj('pocket', bm, clay('pocket', shade(s['top_col'], 0.72), weave='plain', wscale=74, var=0.04, **CLOTH))

    # ---------------- root; modifiers are applied so buildings get plain meshes
    root = bpy.data.objects.new('person_' + nm, None)
    col.objects.link(root)
    root.location, root.rotation_euler = location, (0, 0, R(heading))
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
    headz = max((ob.matrix_parent_inverse @ Vector(c)).z for ob in parts if ob.type == 'MESH'
                and ob.name.split('.')[1] in ('head', 'hair', 'cap') for c in ob.bound_box)
    top = headz - dz + LEGD                             # standing height in body units
    lowz = min(Vector(c).z for ob in parts if ob.type == 'MESH' for c in ob.bound_box)
    assert lowz > -0.004, '%s: a part sinks into the ground (%.3f)' % (nm, lowz)
    ratio = (top - CH) / top
    assert abs(ratio - hr) < 0.012, '%s: head/height %.3f, wanted %.3f' % (nm, ratio, hr)
    # shortcut: seat_h used the estimated height (T), the final scale the measured one; they differ by under 2%
    root.scale = (scale * s.get('height', 1.0) / top,) * 3
    hairpart = {'bald': 'beard', 'cap': 'cap'}.get(style, 'hair')
    pn = {ob.name.split('.')[1]: ob.name for ob in parts}   # real names (Blender renames a second copy to X.top.001)
    root['parts'] = {'top': pn['top'], 'legs': pn['legs' if kind != 'bare' else 'top'], 'hair': pn[hairpart],
                     'skin': pn['head'], 'shoe': pn['shoeL_upper']}
    root['eye'] = list(MH @ hs(-EYE_PHI, EYE_EL)) + list(MH @ hs(EYE_PHI, EYE_EL)) + [EYE_R, HEAD_W]
    root['head_ratio'], root['seat_body'], root['seconds'] = ratio, zh - 0.05, time.time() - t0
    return root


# ================================================================ line-up / town-size renders (only when run as a script)
if __name__ == '__main__':
    import numpy as np
    import colorsys
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [lineup|small] [percent]"
    OUT, SAMPLES = a[0], int(a[1]) if len(a) > 1 else 64
    MODE, PCT = a[2] if len(a) > 2 else 'lineup', int(a[3]) if len(a) > 3 else 100
    assert MODE in ('lineup', 'small')
    SMALL = MODE == 'small'

    # ---------------- render (copied unchanged from person.py)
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
    RX, RY = (600, 600) if SMALL else (1600, 900)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RX, RY, PCT
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = OUT
    sc.view_settings.exposure = -0.12  # no grade on the PNG

    # ---------------- camera angles
    EL, AZ = (R(35), R(-45)) if SMALL else (R(12), R(-66))  # shared town camera / person.py's 3/4 front portrait
    VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))
    RIGHT = Vector((-math.sin(AZ), math.cos(AZ), 0))
    UP = VIEW.cross(RIGHT) * -1 if VIEW.cross(RIGHT).z < 0 else VIEW.cross(RIGHT)
    BACK = Vector((-math.cos(AZ), -math.sin(AZ), 0))

    # ---------------- the six figures. The sun throws shadows towards (+0.73, +0.68): rows are laid out so that
    # no figure stands in a neighbour's shadow (lights never change, so the layout does)
    ORDER = 'ABCDEF'
    HEAD = {'A': -30, 'B': -38, 'C': -12, 'D': -24, 'E': -4, 'F': -42}
    SC, Z0 = (TOWN_SCALE, 0.0) if SMALL else (1.0, 0.03)
    if SMALL:
        POS = [RIGHT * (i - 2.5) * 0.40 + BACK * (i - 2.5) * 0.22 for i in range(6)]
    else:
        POS = [Vector(((i - 2.5) * 0.62, 0, 0)) for i in range(6)]
    roots = {}
    for k, p in zip(ORDER, POS):
        roots[k] = make_person(k, (p.x, p.y, Z0), HEAD[k], SC)
    secs = [roots[k]['seconds'] for k in ORDER]
    print('BUILD seconds per figure: ' + ' '.join('%s %.1f' % (k, t) for k, t in zip(ORDER, secs)) + ' | mean %.1f' % (sum(secs) / 6))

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

    # a slatted wooden bench under the seated figure, its back against hers (render only; buildings bring their own)
    rf = roots['F']
    sb, M_WOOD = rf['seat_body'], clay('bench', '#8E6A46', 0.7, bump=0.2, var=0.06, fine=90)
    for c, size in ([((0, y, sb - 0.011), (0.66, 0.085, 0.022)) for y in (-0.105, -0.005, 0.095)]
                    + [((0, 0.113, sb + 0.15), (0.66, 0.018, 0.075)), ((0, 0.127, sb + 0.25), (0.66, 0.018, 0.075))]
                    + [((sx * 0.30, 0.150, 0.28), (0.03, 0.03, 0.56)) for sx in (-1, 1)]
                    + [((sx * 0.30, -0.12, (sb - 0.022) / 2), (0.03, 0.03, sb - 0.022)) for sx in (-1, 1)]
                    + [((sx * 0.30, 0.015, sb - 0.037), (0.03, 0.27, 0.03)) for sx in (-1, 1)]):
        box('F.bench', M_WOOD, c, size).parent = rf
    if SMALL:   # the paving colour of diorama_mcd.py (M_PAVER base #CFC6B6, roughness 0.78)
        box('paving', clay('paver', '#CFC6B6', 0.78, bump=0.2, var=0.03, fine=140), (0, 0, -0.02), (6.0, 6.0, 0.04))
    else:
        box('plinth', clay('plinth', '#CFCBC3', 0.75, bump=0.25, var=0.04, fine=120), (0, 0.45, 0.015), (4.3, 2.2, 0.03))

    bpy.context.view_layer.update()
    xs, ys = [], []
    for r_ in roots.values():
        for ob in r_.children:
            for c in ob.bound_box:
                w_ = ob.matrix_world @ Vector(c)
                xs.append(w_.dot(RIGHT)); ys.append(w_.dot(UP))
    cd = bpy.data.cameras.new('cam')
    cd.type, cd.clip_end = 'ORTHO', 100
    cam = bpy.data.objects.new('cam', cd)
    if SMALL:
        cd.ortho_scale, tgt, dist = 3.5, Vector((0, 0, 0.5)), 14
    else:
        # pinned to the round 2 frame (it was fitted to the old, higher balloon) so rounds compare pixel for pixel
        cd.ortho_scale, tgt, dist = 3.79337, RIGHT * -0.04487 + UP * 0.50423, 10
    cam.location = tgt + VIEW * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam

    # ---------------- backdrop: the shared cool-to-warm vertical gradient (copied)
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
    if SMALL:
        g0, g1 = -2.96 * 0.70711, 5.67 * 0.70711
    else:
        g0, g1 = [(s_ * cd.ortho_scale * RY / RX / 2 - tgt.dot(UP)) / math.sin(EL) for s_ in (-1, 1)]
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = g0, g1
    L.new(dot.outputs['Value'], mr.inputs['Value'])
    gm = N.new('ShaderNodeMixRGB')
    gm.inputs['Color1'].default_value, gm.inputs['Color2'].default_value = lin('#9FA9BA'), lin('#7897BC')
    L.new(mr.outputs['Result'], gm.inputs['Fac'])
    L.new(gm.outputs['Color'], fb.inputs['Base Color'])
    box('floor', fm, (0, 0, -0.05 - (0.04 if SMALL else 0)), (80, 80, 0.1))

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
    light('SUN', (12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65), SUN, (1.0, 0.80, 0.60), R(18), k=4300)
    light('SUN', (1.5, -1.5, 7.5), FILL * 1.045, (1.0, 0.89, 0.75), R(60))
    X1 = 0.65
    _l = bpy.data.lights.new('shade_fill', 'AREA')
    _l.shape, _l.size, _l.size_y, _l.energy, _l.color = 'RECTANGLE', 8.0, 1.4, 620.0, (1.0, 1.0, 1.0)
    _o = bpy.data.objects.new('shade_fill', _l)
    _o.location = (X1 + 12, 1.0, 0.75)
    _o.rotation_euler = (Vector((X1, 1.0, 0.45)) - Vector(_o.location)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(_o)

    bpy.ops.render.render(write_still=True)

    # ---------------- measure (the one shared measuring script): colours are read from the PNG at visible faces
    from bpy_extras.object_utils import world_to_camera_view
    img = bpy.data.images.load(OUT)
    img.colorspace_settings.name = 'Non-Color'
    IW, IH = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(IH, IW, 4)[:, :, :3] * 255
    dg = bpy.context.evaluated_depsgraph_get()

    XY = {}

    def sample(ob, n=1200):
        """Pixels at faces of ob that face the camera and are not hidden. -> array of RGB."""
        me, mw, out, xy = ob.data, ob.matrix_world, [], []
        m3 = mw.to_3x3()
        step = max(1, len(me.polygons) // n)
        for p in (me.polygons[i] for i in range(0, len(me.polygons), step)):
            c, nn = mw @ p.center, (m3 @ p.normal).normalized()
            if nn.dot(VIEW) < 0.3 or sc.ray_cast(dg, c + nn * 0.0006 * SC, VIEW)[0]:
                continue
            v = world_to_camera_view(sc, cam, c)
            x, y = int(v.x * IW), int(v.y * IH)
            if 0 <= x < IW and 0 <= y < IH:
                out.append(px[y, x])
                xy.append([x, IH - 1 - y])
        XY[ob.name] = xy[::max(1, len(xy) // 150)]
        return np.array(out) if out else np.zeros((1, 3))

    def hsv(rgb):
        h, s_, v = colorsys.rgb_to_hsv(*[float(c) / 255 for c in rgb])
        return [round(h * 360), round(s_ * 100), round(v * 100)]

    res = {'_seconds': dict(zip(ORDER, [round(t, 1) for t in secs]))}
    for k in ORDER:
        r_ = roots[k]
        zz = [(ob.matrix_world @ Vector(c)).dot(UP) for ob in r_.children if ob.name.split('.')[1] not in ('balloon', 'string') for c in ob.bound_box]
        d = {'head_over_height': round(r_['head_ratio'], 3), 'px_tall': round((max(zz) - min(zz)) / cd.ortho_scale * IW)}
        for cls, on in r_['parts'].items():
            c = sample(bpy.data.objects[on])
            v = c.max(axis=1)
            lit, shd = c[v >= np.percentile(v, 70)].mean(axis=0), c[v <= np.percentile(v, 30)].mean(axis=0)
            d[cls] = {'rgb': [int(q) for q in np.median(c, axis=0)], 'hsv': hsv(np.median(c, axis=0)), 'lit_hsv': hsv(lit), 'shadow_hsv': hsv(shd), 'n': len(c), 'xy': XY.get(on, [])}
        g = Vector((r_.location.x, r_.location.y, Z0)) + Vector((-0.73, -0.68, 0)) * 0.45 * SC  # sunlit ground in front of the figure
        v = world_to_camera_view(sc, cam, g)
        d['ground'] = hsv(px[int(v.y * IH), int(v.x * IW)])
        d['ground_xy'] = [int(v.x * IW), IH - 1 - int(v.y * IH)]
        e_, kpx = list(r_['eye']), r_.scale.x / cd.ortho_scale * IW
        ec = [world_to_camera_view(sc, cam, r_.matrix_world @ Vector(e_[i:i + 3])) for i in (0, 3)]
        d['eye'] = {'c': [[q.x * IW, IH - 1 - q.y * IH] for q in ec], 'r_px': e_[6] * kpx, 'head_w_px': e_[7] * kpx}
        res[k] = d
        print('MEASURE %s head/height %.3f %dpx | ' % (k, d['head_over_height'], d['px_tall'])
              + ' | '.join('%s %s s%d>%d' % (c_, d[c_]['rgb'], d[c_]['lit_hsv'][1], d[c_]['shadow_hsv'][1]) for c_ in ('top', 'legs', 'hair', 'skin', 'shoe'))
              + ' | shoe V %d ground V %d' % (d['shoe']['hsv'][2], d['ground'][2]))
    json.dump(res, open(OUT + '.json', 'w'), indent=1)
