# Single stylised person (passer-by with a takeaway coffee) for the portfolio city. Style target: ref/user_12_people.jpg.
# Run: blender -b -P person.py -- <abs out.png> <samples> [size] [camera] [town]     camera = portrait (default) | iso | head
# Also writes <out>.json with pixel positions of named landmarks (for measuring).
# Render setup, colour management, sun, world, overhead fill, shade fill and backdrop gradient are copied from
# diorama_shop.py. Everything else is new: the figure is built from lofted tubes fused by voxel remesh + smooth.
import sys, os, math, json
import bpy, bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

R = math.radians
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [size] [camera]"
OUT, SAMPLES, RES = a[0], int(a[1]) if len(a) > 1 else 64, int(a[2]) if len(a) > 2 else 1200
CAMERA = a[3] if len(a) > 3 else 'portrait'
assert CAMERA in ('portrait', 'iso', 'head'), "camera must be portrait, iso or head"
TOWN = 'town' in a[4:]  # town copy (small iso render only): head x1.1, beard trimmed to the jaw, shoes 12% darker with dark soles, cup x1.2
SCALE = 0.347 if CAMERA == 'iso' else 1.0  # iso check at TRUE town scale: about 52 px tall in a 600 px frame

# ---------------------------------------------------------------- render (copied unchanged)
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
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = OUT
EXPOSURE = -0.12  # no grade on the PNG: colour comes from the scene
sc.view_settings.exposure = EXPOSURE


def lin(h):
    """#RRGGBB -> linear RGBA."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


# ---------------------------------------------------------------- materials (object coords: pattern scales with him)
def clay(name, hexc, rough=0.7, weave='', wscale=60.0, bump=0.3, var=0.06, mixc=None, mixf=0.3, sheen=0.0,
         sss=0.0, fine=350.0):
    """Matte clay/vinyl Principled. weave: 'twill' (diagonal denim), 'plain' (canvas grid) or '' (fine noise)."""
    m = bpy.data.materials.new(name)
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
        w.inputs['Detail'].default_value, w.inputs['Detail Scale'].default_value = 2.0, 3.0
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
        # sum, not max: with max a surface facing one axis sits on that axis' crest and the weave drops out in bands
        h = math_('MULTIPLY', math_('ADD', math_('ADD', wave('X', wscale, 0.6), wave('Y', wscale, 0.6)), wave('Z', wscale, 0.6)), 0.5)
    else:
        h = noise(fine)
    hsv = N.new('ShaderNodeHueSaturation')
    mr = N.new('ShaderNodeMapRange')
    for k, v in (('From Min', 0.3), ('From Max', 0.7), ('To Min', 1 - var), ('To Max', 1 + var)):
        mr.inputs[k].default_value = v
    L.new(noise(7.0, 4.0), mr.inputs['Value'])
    L.new(mr.outputs['Result'], hsv.inputs['Value'])
    if mixc:
        mx = N.new('ShaderNodeMixRGB')
        mx.inputs['Color1'].default_value, mx.inputs['Color2'].default_value = lin(hexc), lin(mixc)
        L.new(math_('MULTIPLY', h, mixf), mx.inputs['Fac'])
        L.new(mx.outputs['Color'], hsv.inputs['Color'])
    else:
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
    return m


# base colours are stronger than the rendered targets: the high-key rig washes them out (LESSONS)
SKIN_HEX, SHIRT_HEX, DENIM_HEX = '#6E4E3A', '#885BE3', '#556F9E'  # r5: shirt base hue +8 degrees (was #765BE3), denim saturation x0.6 at the same value (was #24509E). r4: the brief's base 150,128,225 rendered lit 205,187,220 (hue 272, sat 15); 122,96,226 then 118,91,227 are the measured corrections
M_SKIN = clay('skin', SKIN_HEX, 0.6, bump=0.04, var=0.03, sss=0.12, fine=500)  # matte, no coat
M_SHIRT = clay('overshirt', SHIRT_HEX, 0.8, weave='plain', wscale=74, bump=0.1, var=0.04)  # no emission, ever (LESSONS)
M_TEE = clay('tee', '#D9CDB2', 0.85, weave='plain', wscale=74, bump=0.1, var=0.03, sheen=0.2)
M_DENIM = clay('denim', DENIM_HEX, 0.8, weave='twill', wscale=80, bump=0.07, var=0.08, mixc='#6A90CC', mixf=0.03, sheen=0.1)  # r4: twill bump x0.26 (x0.35 still measured above the shirt at 1200 px) and paler-thread mix 0.25 -> 0.03 so the weave is quieter than the shirt's
M_DENIMIN = clay('denim_inside', '#5F7CB6', 0.85, weave='twill', wscale=80, bump=0.07, var=0.06, mixc='#A9BEDF', mixf=0.5)
M_THREAD = clay('thread', '#E0B56A', 0.7, bump=0, var=0)
M_RIVET = clay('rivet', '#B07A3C', 0.35, bump=0, var=0)
M_SEAM = clay('denim_seam', '#6F8AB8', 0.8, weave='twill', wscale=80, bump=0.07, var=0.05)
HAIR_HEX = '#33221A'  # r5: lighter warm brown so the clumps show (renders about 70,50,38)
M_HAIR = clay('hair', HAIR_HEX, 0.7, bump=0.05, var=0.04, fine=160)  # hair and brows
M_BEARD = clay('beard', HAIR_HEX, 0.85, bump=0.05, var=0.04, fine=160)  # r5: beard + moustache, one matte mass in the hair colour
M_EYE = clay('eye', '#0E0B0A', 0.18, bump=0, var=0)
M_WHITE = clay('eye_white', '#F2EEE8', 0.3, bump=0, var=0)
M_MOUTH = clay('mouth', '#B46A64', 0.7, bump=0, var=0)  # r5: soft pink, renders about 205,120,105
M_SHOE = clay('sneaker', '#B9B4AC' if TOWN else '#D2CCC4', 0.45, bump=0.08, var=0.02, fine=300)
M_SOLE = clay('sole', '#2E2A3C' if TOWN else '#8E6CDC', 0.6, bump=0.15, var=0.03, fine=200)
M_LACE = clay('lace', '#D6D0C6', 0.8, bump=0.2, var=0.0)
CANVAS = dict(hexc='#C4BAA2', rough=0.9, weave='plain', wscale=110, bump=0.15, var=0.04, mixc='#E6DECC', mixf=0.3)
M_CANVAS, M_TOTE = clay('canvas', **CANVAS), clay('tote', **CANVAS)
M_CUP = clay('cup', '#D2CEC6', 0.5, bump=0.05, var=0.02)
M_KRAFT = clay('kraft', '#8E6238', 0.8, weave='plain', wscale=70, bump=0.3, var=0.06)
M_BUTTON = clay('button', '#D8D2C4', 0.4, bump=0, var=0)
M_PLINTH = clay('plinth', '#CFCBC3', 0.75, bump=0.25, var=0.04, fine=120)


# ---------------------------------------------------------------- geometry helpers
def P(f, l, u):
    """Figure frame (forward, left, up) -> world. He faces -Y; his left is +X."""
    return Vector((l, -f, u))


def cr(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return [0.5 * (2 * b_ + (c_ - a_) * t + (2 * a_ - 5 * b_ + 4 * c_ - d_) * t2 + (3 * b_ - a_ - 3 * c_ + d_) * t3)
            for a_, b_, c_, d_ in zip(p0, p1, p2, p3)]


def ring(c, rx, ry=None, yaw=0.0, a0=0.0, a1=360.0):
    return [c[0], c[1], c[2], rx, rx if ry is None else ry, yaw, a0, a1]


def loft(bm, rings, side=(1, 0, 0), seg=32, sub=4, cap='round', n=2.0, mod=None, open_=False, capk=1.0):
    """Smooth tube through rings (Catmull-Rom between them). Cross-section = (super)ellipse rx along `side`, ry across.
    open_ = sheet over the arc a0..a1 (degrees) instead of a closed tube. mod(s, angle) adds to the radius.
    Returns the interpolated ring frames [(c, u, v, t, rx, ry, a0, a1, s)]."""
    rs = []
    for i in range(len(rings) - 1):
        q = [rings[max(i - 1, 0)], rings[i], rings[i + 1], rings[min(i + 2, len(rings) - 1)]]
        rs += [cr(*q, k / sub) for k in range(sub)]
    rs.append(list(rings[-1]))
    C, side, info, s = [Vector(r[:3]) for r in rs], Vector(side), [], 0.0
    for j, r in enumerate(rs):
        t = (C[min(j + 1, len(C) - 1)] - C[max(j - 1, 0)]).normalized()
        u0 = (side - t * side.dot(t)).normalized()
        v0, y = t.cross(u0), R(r[5])
        if j:
            s += (C[j] - C[j - 1]).length
        info.append((C[j], u0 * math.cos(y) + v0 * math.sin(y), v0 * math.cos(y) - u0 * math.sin(y), t, r[3], r[4], r[6], r[7], s))
    M = seg + 1 if open_ else seg

    def mk(i, off=0.0, k=1.0):
        c, u, v, t, rx, ry, a0, a1, s_ = info[i]
        out = []
        for m in range(M):
            ang = R(a0 + (a1 - a0) * m / seg)
            ca, sa = math.cos(ang), math.sin(ang)
            if n != 2.0:
                ca, sa = math.copysign(abs(ca) ** (2 / n), ca), math.copysign(abs(sa) ** (2 / n), sa)
            d_ = mod(s_, ang) if mod else 0.0
            out.append(bm.verts.new(c + t * off + u * ((rx + d_) * k * ca) + v * ((ry + d_) * k * sa)))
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
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0, matrix=M)


def axes(x, y, z):
    return Matrix((x, y, z)).transposed().to_4x4()


PARTS = []


def obj(name, bm, m, voxel=0.0, smooth=0, solid=0.0, subsurf=0):
    """Mesh object. voxel = fuse all shells into one skin (voxel remesh), then `smooth` relax passes."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    if solid:
        md = ob.modifiers.new('solid', 'SOLIDIFY')
        md.thickness, md.offset = solid, 0.0
    if subsurf:
        md = ob.modifiers.new('sub', 'SUBSURF')
        md.levels = md.render_levels = subsurf
    if voxel:
        md = ob.modifiers.new('fuse', 'REMESH')
        md.mode, md.voxel_size, md.use_smooth_shade = 'VOXEL', voxel, True
    if smooth:
        md = ob.modifiers.new('relax', 'SMOOTH')
        md.factor, md.iterations = 0.5, smooth
    PARTS.append(ob)
    return ob


def tube(name, splines, m):
    """Round tubes from point lists [(Vector, radius), ...] (seams, brows, smile, laces)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', 1.0, 3, True
    for s in splines:
        sp = cu.splines.new('POLY')
        sp.points.add(len(s) - 1)
        for p, (v, r) in zip(sp.points, s):
            p.co, p.radius = (v[0], v[1], v[2], 1), r
    cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(ob)
    PARTS.append(ob)
    return ob


def sstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def pw(pts, x):
    """Piecewise-linear lookup in [(x, y), ...]."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * min(1.0, max(0.0, (x - x0) / (x1 - x0)))
    return pts[-1][1]


def strip(name, m, rows, solid=0.002):
    """Thin crisp cloth strip through rows of points (each row = the points across the strip)."""
    bm = bmesh.new()
    G = [[bm.verts.new(p) for p in row] for row in rows]
    for ra, rb in zip(G, G[1:]):
        for k in range(len(ra) - 1):
            bm.faces.new((ra[k], ra[k + 1], rb[k + 1], rb[k]))
    return obj(name, bm, m, solid=solid)


def circ(c, ax, r, rt=0.0012, n=28):
    """Stitch ring (for tube) of radius r round axis ax at c."""
    ax = ax.normalized()
    x = ax.orthogonal().normalized()
    y = ax.cross(x)
    return [(c + (x * math.cos(6.2832 * i / n) + y * math.sin(6.2832 * i / n)) * r, rt) for i in range(n + 1)]


# ================================================================ THE FIGURE (height 1.0; about 5.9 heads)
# Mid-stride: right leg forward and planted, left leg back on its toe, hips turned right-forward, shoulders the other
# way, right forearm up with the cup, left arm swinging forward outside the tote, head turned a little to his left.
def lean(z):
    return 0.03 + 0.07 * max(0.0, z - 0.5)


def yaw_at(z):  # degrees; positive = right side forward (shoulders, with the cup arm), negative = left side forward (hips)
    return -6 + 16 * sstep(0.5, 0.8, z)


def tors(z, l, f=0.0):
    y = R(yaw_at(z))
    return P(lean(z) + f * math.cos(y) - l * math.sin(y), l * math.cos(y) + f * math.sin(y), z)


def trings(rows, grow=0.0):
    return [ring(P(lean(z), 0, z), rx + grow, ry + grow, yaw_at(z)) for z, rx, ry in rows]


VOX = 0.0035

# ---------------------------------------------------------------- T-shirt (cream, untucked) + crew collar
TEE = [(0.592, 0.098, 0.074), (0.612, 0.104, 0.079), (0.635, 0.118, 0.087), (0.68, 0.131, 0.092), (0.74, 0.139, 0.094),
       (0.785, 0.127, 0.080), (0.806, 0.084, 0.058), (0.818, 0.050, 0.045)]  # tucked in, so the waistband shows
bm = bmesh.new()
loft(bm, trings(TEE), seg=48, capk=0.25)
loft(bm, [ring(P(lean(0.818) + 0.047 * math.sin(R(t)) * 0.92, 0.047 * math.cos(R(t)), 0.820 - 0.006 * math.sin(R(t))), 0.005)
          for t in range(0, 361, 30)], side=(0, 0, 1), seg=10, sub=2, cap=None)  # collar rib, dips at the front
obj('tee', bm, M_TEE, voxel=VOX, smooth=3)

# ---------------------------------------------------------------- overshirt: thin open shell + sleeves fused; collar, placket, pocket, seams stay crisp
#        z      rx     ry     gap (degrees each side of the front centre): worn open, flaring a little at the hem
SHIRT = [(0.414, 0.127, 0.112, 46), (0.478, 0.127, 0.103, 37), (0.54, 0.128, 0.100, 27), (0.60, 0.126, 0.096, 22), (0.68, 0.138, 0.099, 15),
         (0.74, 0.146, 0.102, 15), (0.785, 0.135, 0.089, 24), (0.806, 0.093, 0.066, 42), (0.816, 0.066, 0.058, 62)]
SHIRT_T = 0.005  # shortcut: 2.5% of head height, 2% does not survive the voxel fuse; thinner needs a smaller voxel
SO = SHIRT_T / 2 + 0.0008  # shell centre -> just above the cloth surface
bm = bmesh.new()
SH = loft(bm, [ring(P(lean(z) + 0.012 * sstep(0.50, 0.42, z), 0, z), rx, ry, yaw_at(z), -90 + g, 270 - g) for z, rx, ry, g in SHIRT], seg=64, open_=True)

S_R, E_R = P(0.065, -0.118, 0.776), P(0.012, -0.221, 0.622)  # r5: elbow swivelled 12 degrees further out about the shoulder-wrist line (arm lengths kept)
# left arm: upper arm 25 degrees back, elbow bent 20 forward (shoulder-to-wrist swing 15), hand just behind the tote
S_L, E_L, W_L = P(0.035, 0.118, 0.776), P(-0.039, 0.156, 0.616), P(-0.054, 0.168, 0.440)
ARM_K = 0.885  # r5: free arm 8% shorter overall (the hand keeps its size, so both segments take it): same bend and swing
E_L, W_L = S_L.lerp(E_L, ARM_K), S_L.lerp(E_L, ARM_K) + (W_L - E_L) * ARM_K
# the cup and the hand around it come first: the right wrist follows from them
CUP_C = P(0.252, -0.077, 0.688)
CUP_A = Vector(P(0.08, 0.05, 1.0)).normalized()
CE1 = (Vector((-1, 0, 0)) - CUP_A * Vector((-1, 0, 0)).dot(CUP_A)).normalized()   # from the cup towards the palm (his right)
CE2 = CUP_A.cross(CE1)                                            # forward
CK = 1.2 if TOWN else 1.0
cup_r = lambda h: CK * (0.027 + 0.009 * (h / CK + 0.055) / 0.10)
PALM_R = CUP_C + CE1 * (cup_r(0) + 0.019) - CUP_A * 0.002
W_R = PALM_R - CE2 * 0.055 + CE1 * 0.004 - CUP_A * 0.006


ROLL = {True: 0.42, False: 0.10}  # sleeve end along the forearm. r5: the cup sleeve is rolled down to mid-forearm, because that
# forearm's camera flank faces away from the sun at every reachable elbow angle (normal . sun -0.5): less of it shows
FOLDS = ((-0.058, 0.010, 0.0045, 0.5), (-0.034, 0.013, 0.0060, -0.3), (-0.012, 0.009, 0.0050, 0.2))  # offset from the elbow, width, height, angle
CUFF_R = lambda roll: 0.0445 - 0.012 * (roll - 0.10)


def sleeve(bm, S, E, W, neck, roll):
    d, up = W - E, (S - E).normalized()
    bis = (up + d.normalized()).normalized()  # inside of the elbow bend: the folds sit there
    se = (S - E).length + 0.03
    Z = Vector((0, 0, 1))

    def crease(s, ang):  # r5: three irregular soft folds above the elbow instead of the regular ripple
        return sum(h * math.exp(-((s - se - o) / w_) ** 2) * max(0.0, math.cos(ang - a_)) for o, w_, h, a_ in FOLDS) \
            + 0.0015 * math.sin(6.283 * s / 0.05 + 2 * math.sin(ang))
    # r5: the sleeve head starts lower and narrower, inside the shoulder slope: no pad bump above the seam
    loft(bm, [ring(S + neck * 0.035 - Z * 0.016, 0.026), ring(S + neck * 0.004 - Z * 0.010, 0.037), ring(S.lerp(E, 0.5) - bis * 0.003, 0.043),
              ring(E - bis * 0.004, 0.041), ring(E + d * 0.10, 0.040), ring(E + d * roll, CUFF_R(roll) - 0.0045)][:5 if roll <= 0.10 else 6], side=bis, mod=crease)
    loft(bm, [ring(E + d * (roll - 0.04), CUFF_R(roll)), ring(E + d * (roll + 0.07), CUFF_R(roll) + 0.0005), ring(E + d * (roll + 0.18), CUFF_R(roll))],
         side=bis, cap='flat')  # cuff band of the rolled sleeve


sleeve(bm, S_R, E_R, W_R, Vector((1, 0, 0)), ROLL[True])
sleeve(bm, S_L, E_L, W_L, Vector((-1, 0, 0)), ROLL[False])
obj('overshirt', bm, M_SHIRT, voxel=0.0022, smooth=2, solid=SHIRT_T + 0.001)


def on_shirt(z, g, right=True, out=0.0):
    """Point on the shirt shell at height z, g degrees from the front centre."""
    i = max(1, next((k for k, q in enumerate(SH) if q[0].z >= z), len(SH) - 1))
    qa, qb = SH[i - 1], SH[i]
    f = min(1.0, max(0.0, (z - qa[0].z) / (qb[0].z - qa[0].z)))
    ang = R(270 - g if right else -90 + g)
    pt = lambda q: q[0] + q[1] * (q[4] + out) * math.cos(ang) + q[2] * (q[5] + out) * math.sin(ang)
    return pt(qa).lerp(pt(qb), f)


gapz = lambda z: pw([(r[0], r[3]) for r in SHIRT], z)
STITCH, ZP = [], [0.417 + (0.792 - 0.417) * i / 34 for i in range(35)]
for right in (False, True):  # placket strips with two stitch lines
    strip('placket', M_SHIRT, [[on_shirt(z, gapz(z) + 0.4 + 9.6 * k / 3, right, SO + 0.0012) for k in range(4)] for z in ZP])
    STITCH += [[(on_shirt(z, gapz(z) + dg, right, SO + 0.0014), 0.0011) for z in ZP] for dg in (1.5, 8.8)]
bm = bmesh.new()
for i in range(-1, 5):  # six small buttons on his right placket, buttonholes hinted on the left
    z = 0.510 + 0.062 * i
    blob(bm, on_shirt(z, gapz(z) + 5.2, True, SO + 0.0026), (0.0048,) * 3)
    STITCH.append([(on_shirt(z, gapz(z) + dg, False, SO + 0.0014), 0.0013) for dg in (3.6, 6.8)])
obj('buttons', bm, M_BUTTON)
PK = [29 + 19 * i / 8 for i in range(9)]  # chest pocket on his left, pointed bottom, stitched outline
pk_bot = lambda g: 0.700 + 0.010 * abs(g - 38.5) / 9.5
strip('pocket', M_SHIRT, [[on_shirt(pk_bot(g) + (0.752 - pk_bot(g)) * k / 3, g, False, SO + 0.0012) for k in range(4)] for g in PK])
STITCH.append([(on_shirt(z, g, False, SO + 0.0014), 0.0011) for z, g in
               [(0.749, 30)] + [(pk_bot(g) + 0.003, g) for g in (30, 34, 38.5, 43, 47)] + [(0.749, 47)]])
STITCH.append([(on_shirt(0.744, g, False, SO + 0.0014), 0.0011) for g in (30, 38.5, 47)])
STITCH.append([(on_shirt(0.423, g, False, SO + 0.0006), 0.0011) for g in range(50, 181, 4)]
              + [(on_shirt(0.423, g, True, SO + 0.0006), 0.0011) for g in range(180, 49, -4)])  # hem stitch
for right, S, E, W in ((True, S_R, E_R, W_R), (False, S_L, E_L, W_L)):  # shoulder seam, armhole seam, cuff stitches
    STITCH.append([(on_shirt(z, 92, right, SO + 0.0006), 0.0013) for z in (0.814, 0.808, 0.800, 0.790)])
    STITCH.append(circ(S + (E - S).normalized() * 0.03 - Vector((0, 0, 0.006)), E - S, 0.0395 + SO))
    STITCH += [circ(E + (W - E) * (ROLL[right] + k), W - E, CUFF_R(ROLL[right]) + 0.0005 + SO) for k in (-0.015, 0.155)]

CB, G0 = SH[-1], 56.0  # collar: a band standing on the top ring, two pointed flaps folded open over it


def band(g, right, dz, ro=0.0):
    ang = R(270 - g if right else -90 + g)
    return CB[0] + Vector((0, 0, dz)) + CB[1] * (0.056 + ro) * math.cos(ang) + CB[2] * (0.052 + ro) * math.sin(ang)


GB = [G0 + (180 - G0) * i / 20 for i in range(21)]
strip('collar_band', M_SHIRT, [[band(g, rt, dz) for dz in (-0.004, 0.005, 0.013)]
                               for g, rt in [(g, False) for g in GB] + [(g, True) for g in GB[-2::-1]]], solid=0.004)
for right in (False, True):  # two small pointed flaps lying flat on the shoulder slope (fall 1.1% of his height, about 2 cm)
    rows = []
    for i in range(17):
        u_ = i / 16
        g = G0 + (135 - G0) * u_
        B = band(g, right, 0.014, 0.002)
        D = on_shirt(0.816 - pw([(0, 0.0138), (0.5, 0.0096), (1, 0.0012)], u_), g - 14.4 * (1 - u_) ** 2, right, SO + 0.0035)
        rows.append([B.lerp(D, t) for t in (0, 0.25, 0.5, 0.75, 1)])
    strip('collar_flap', M_SHIRT, rows, solid=0.003)
tube('shirt_seams', [[(v, r_ * 1.8) for v, r_ in s_] for s_ in STITCH], M_SHIRT)  # raised ridges in the cloth colour, no ink lines

# ---------------------------------------------------------------- feet first: the legs follow the ankles
ANK = Vector((0, -0.008, 0.075))  # shoe-local: x across, y heel -> toe, z up from the ground


def shoe(name, ankle, yaw, pitch):
    """White sneaker: upper, sole, laces. Pitched shoes rest on the toe tip. Returns (ankle world point, matrix)."""
    Rm = Matrix.Rotation(R(180 + yaw), 4, 'Z') @ Matrix.Rotation(R(-pitch), 4, 'X')
    M = Matrix.Translation(ankle) @ Rm @ Matrix.Translation(-ANK)
    zmin = min((M @ Vector(p)).z for p in ((0, -0.05, 0), (0, 0.114, 0), (0.035, 0.07, 0), (-0.035, 0.07, 0)))
    M = Matrix.Translation((0, 0, -zmin)) @ M
    bm = bmesh.new()
    loft(bm, [ring((0, y, 0.011), w, 0.011) for y, w in ((-0.044, 0.022), (-0.028, 0.029), (0.0, 0.031), (0.035, 0.030),
                                                         (0.07, 0.036), (0.095, 0.031), (0.106, 0.022))], n=4.0, capk=0.4, seg=24)
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    obj(name + '_sole', bm, M_SOLE)
    bm = bmesh.new()
    loft(bm, [ring((0, y, cz), rx, rz) for y, cz, rx, rz in (
        (-0.038, 0.050, 0.022, 0.038), (-0.015, 0.050, 0.029, 0.040), (0.012, 0.046, 0.030, 0.036), (0.040, 0.038, 0.031, 0.028),
        (0.070, 0.031, 0.033, 0.021), (0.095, 0.027, 0.028, 0.016), (0.104, 0.024, 0.021, 0.012))], n=2.6, capk=0.5, seg=24)
    loft(bm, [ring((0, 0.012, 0.070), 0.017, 0.006), ring((0, 0.035, 0.068), 0.016, 0.006), ring((0, 0.06, 0.056), 0.014, 0.005)],
         capk=0.5, seg=16)  # tongue
    loft(bm, [ring((0.027 * math.cos(R(t)), -0.012 + 0.027 * math.sin(R(t)), 0.086 - 0.008 * math.sin(R(t))), 0.0075)
              for t in range(0, 361, 30)], side=(0, 0, 1), seg=10, sub=2, cap=None)  # padded collar
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    obj(name + '_upper', bm, M_SHOE, voxel=0.0025, smooth=3)
    top = [(0.012, 0.082), (0.04, 0.068), (0.07, 0.054), (0.095, 0.044)]
    tube(name + '_laces', [[(M @ Vector((x, y + 0.004 * abs(x) / 0.017 * (1 if i % 2 else -1), pw(top, y) + 0.004 - 0.008 * (x / 0.017) ** 2)), 0.0032)
                            for x in (-0.017, -0.009, 0.0, 0.009, 0.017)] for i, y in enumerate((0.034, 0.048, 0.062, 0.076))], M_LACE)
    return M @ ANK, M


A_L, _ = shoe('shoeL', P(0.140, 0.068, 0.075), -7, 0)
A_R, _ = shoe('shoeR', P(-0.165, -0.080, 0.135), 5, 55)  # back foot clearly on its toe

# ---------------------------------------------------------------- jeans: pelvis + two legs fused, rolled cuffs, seams
H_R, K_R = tors(0.53, -0.056), P(-0.005, -0.070, 0.298)
H_L, K_L = tors(0.53, 0.056), P(0.105, 0.064, 0.300)
LEG_T, LEG_S = 0.85, 0.935  # thigh / shin scale; targets are measured in the render (0.62 / 0.55 of head width)
PELVIS = [(0.505, 0.086, 0.076), (0.53, 0.108, 0.084), (0.57, 0.110, 0.084), (0.612, 0.106, 0.080)]


def on_hip(z, g, out=0.0, wb=False):
    """Point on the pelvis (or the waistband) g degrees from the front centre, + = his left."""
    rx, ry = (0.111, 0.085) if wb else (pw([(r[0], r[1]) for r in PELVIS], z), pw([(r[0], r[2]) for r in PELVIS], z))
    return tors(z, (rx + out) * math.sin(R(g)), (ry + out) * math.cos(R(g)))


bm = bmesh.new()
loft(bm, trings(PELVIS), seg=40)
SEAMS, CUFFS, ANKLES, THREAD = [], [], [], []
for sgn, H, K, A in ((1, H_L, K_L, A_L), (-1, H_R, K_R, A_R)):
    sh = (K - A).normalized()
    hem = A + sh * 0.045
    sk, send = (H - K).length, (H - K).length + (K - hem).length

    def crease(s, ang, sk=sk, send=send):
        back = 0.5 - 0.5 * math.sin(ang)  # the loft's 90 degrees faces forward
        return 0.004 * math.exp(-((s - sk) / 0.045) ** 2) * math.sin(6.283 * s / 0.03) * (0.25 + 0.75 * back) \
            + 0.004 * math.exp(-((s - send + 0.06) / 0.05) ** 2) * math.sin(6.283 * s / 0.027 + 1.5 * math.sin(2 * ang)) \
            + 0.002 * math.sin(6.283 * s / 0.09 + 2 * math.sin(ang + sgn))
    info = loft(bm, [ring(H, 0.059 * LEG_T), ring(H.lerp(K, 0.45) + P(0.006, sgn * 0.004, 0), 0.062 * LEG_T), ring(K, 0.054 * (LEG_T + LEG_S) / 2),
                     ring(K.lerp(hem, 0.5) - P(0.006, 0, 0), 0.050 * LEG_S), ring(hem, 0.046 * LEG_S)], mod=crease, capk=0.3)
    SEAMS.append([(c + u * sgn * (rx - 0.0003), 0.0022) for c, u, v, t, rx, ry, a0, a1, s in info[2:-1]])  # outseam ridge
    CUFFS.append((hem, sh))
    ANKLES.append((A, sh))
obj('jeans', bm, M_DENIM, voxel=VOX, smooth=4)
tube('jeans_seams', SEAMS, M_SEAM)  # one tonal outseam
bm = bmesh.new()
for hem, sh in CUFFS:  # rolled cuff (3.7% of his height) shows the pale inside of the denim
    loft(bm, [ring(hem - sh * 0.002, 0.0535 * LEG_S), ring(hem + sh * 0.013, 0.0545 * LEG_S), ring(hem + sh * 0.027, 0.0535 * LEG_S)], cap='flat')
obj('jeans_cuffs', bm, M_DENIMIN, voxel=0.003, smooth=2)
bm = bmesh.new()  # waistband, belt loops, button, fly, front pocket curves
loft(bm, trings([(0.588, 0.1105, 0.0845), (0.600, 0.111, 0.085), (0.612, 0.1105, 0.0845)]), seg=48, cap='flat')
for g in (-150, -85, -20, 20, 85, 150):
    blob(bm, on_hip(0.600, g, 0.002, True), (0.004, 0.004, 0.016))
obj('waistband', bm, M_DENIM)
bm = bmesh.new()
blob(bm, on_hip(0.600, 0, 0.002, True), (0.0065, 0.004, 0.0065))
obj('jeans_button', bm, M_RIVET)
THREAD += [[(on_hip(z, g, 0.0012, True), 0.0011) for g in range(-180, 181, 6)] for z in (0.5905, 0.6095)]
THREAD.append([(on_hip(z, g, 0.0022), 0.0012) for z, g in ((0.586, 8), (0.56, 8), (0.54, 7.5), (0.525, 5), (0.515, 0))])  # fly J-stitch
THREAD.append([(on_hip(z, 0, 0.0022), 0.0012) for z in (0.586, 0.56, 0.535, 0.515)])
for sg in (-1, 1):
    THREAD.append([(on_hip(0.586 - 0.045 * math.sin(R(90 * (g - 32) / 56)), sg * g, 0.0022), 0.0012) for g in range(32, 89, 4)])
tube('jeans_thread', THREAD, M_THREAD)

# ---------------------------------------------------------------- skin: head + neck, forearms + hands, ankles
HS = 1.10 if TOWN else 1.0
HA, HB, HC, HN = 0.0745 * HS, 0.085 * HS, 0.0947 * HS, 2.6      # head half-width / half-depth / half-height, superellipsoid power
HEAD_W = 2 * HA * 1.05
HEAD_C = P(lean(0.950) + 0.004, 0, 0.951 + 0.0947 * (HS - 1))
MH = Matrix.Translation(HEAD_C) @ Matrix.Rotation(R(32), 4, 'Z') @ Matrix.Rotation(R(4), 4, 'Y')  # turned to the camera side
MH3 = MH.to_3x3().to_4x4()


def hdir(d, k=1.0):
    """Head-local surface point along direction d (rounded-box skull, narrower jaw), pushed out by factor k."""
    s = (abs(d.x / HA) ** HN + abs(d.y / HB) ** HN + abs(d.z / HC) ** HN) ** (-1 / HN)
    p = d * s
    p.x *= 1 - 0.15 * min(1.0, max(0.0, -p.z / HC)) ** 2
    return p * k


def hs(phi, el, k=1.0):
    """phi: 0 = face front, + = his left; el: elevation. Degrees."""
    return hdir(Vector((math.sin(R(phi)) * math.cos(R(el)), -math.cos(R(phi)) * math.cos(R(el)), math.sin(R(el)))), k)


bm = bmesh.new()  # one smooth skin form: skull, nose bump and plain ear lumps fused; no rims, no grooves
for v in bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)['verts']:
    v.co = hdir(v.co.normalized())
blob(bm, hs(0, -9, 1.03), Vector((0.0095, 0.012, 0.012)) * HS)
for sg in (-1, 1):
    blob(bm, hs(sg * 93, -6), Vector((0.0075, 0.011, 0.017)) * HS)
bmesh.ops.transform(bm, matrix=MH, verts=bm.verts)
loft(bm, [ring(P(lean(0.79), 0, 0.785), 0.038), ring(P(lean(0.83) + 0.002, 0, 0.83), 0.035), ring(HEAD_C - Vector((0, 0, 0.06 * HS)), 0.035)])
obj('head', bm, M_SKIN, voxel=0.003, smooth=4)


def shell(name, m, kfn, seg=144, rg=108):
    """Separate raised mass on the head: the whole skull pushed out by kfn(d, phi, el). Where kfn < 0 the shell is
    under the skin, so its visible edge (hairline, cheek line) is a soft bevel, never a drawn line."""
    bm = bmesh.new()
    for v in bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rg, radius=1.0)['verts']:
        d = v.co.normalized()
        v.co = MH @ hdir(d, 1 + kfn(d, math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(max(-1.0, min(1.0, d.z))))))
    return obj(name, bm, m)


HAIRLINE = [(0, 43), (25, 42), (45, 38), (58, 28), (68, 16), (78, 10), (100, 9), (116, -8), (135, -27), (180, -31)]
# r5: five separate rounded clumps running front to back, swept diagonally to his left (uneven pitch and height),
# valleys about 3 to 4% of the head deep, plus a quiff about 10% of the head rising over the brow
QUIFF = Vector((0.166, -0.621, 0.766)).normalized()


def hair_k(d, ph, el):
    top = sstep(12, 48, el)
    base = 0.03 + 0.06 * top                              # short tapered sides, full top
    u = math.degrees(math.asin(max(-1.0, min(1.0, 0.82 * d.x + 0.46 * d.y))))
    t = (u + 4 * math.sin(R(2.3 * u + 40)) + 78) / 23.0   # five clumps across the top and front as the camera sees it
    amp = HAIR_AMP * (0.8 + 0.4 * ((math.floor(t) * 37) % 5) / 4)
    lob = math.sin(math.pi * (t - math.floor(t))) ** 0.7  # rounded clump, crisp valley
    ridge = amp * lob * (0.85 + 0.15 * math.sin(R(3.1 * math.degrees(math.asin(d.y)) + 70 * math.floor(t))))  # each clump swells and dips
    # the lower edge of the mass IS the hairline; over the forehead each clump ends in its own rounded tip
    edge = sstep(-1.0, 3.5, el - pw(HAIRLINE, abs(ph)) + 5.0 * (lob - 0.6) * sstep(60, 30, abs(ph)))
    q = math.exp(-(math.degrees(d.angle(QUIFF)) / 20) ** 2)
    return -0.03 + edge * (0.03 + base + top * ridge * (1 + 1.2 * q) + 0.09 * q)  # the quiff is made of the clumps, not a smooth roll


HAIR_AMP = 0.06  # shortcut: 3% valleys (0.04) did not read as bands at 400 px; valleys are 5 to 7%
shell('hair', M_HAIR, hair_k)
BEARD_TOP = [(0, -20), (20, -20), (30, -25), (45, -23), (60, -17), (70, -4), (80, 14), (88, 14)]  # moustache top, clean cheek line, sideburn
MOUTH_TOP, MOUTH_HW, MOUTH_H = -28.5, 15.0, 7.6  # r5: small D-shaped smile inside the beard; degrees (0.2 head wide, 0.06 high in the render)
BEARD_BOT = lambda ph: -44.0 if TOWN else -48.0 - 9.0 * math.cos(R(3 * ph)) ** 2  # lower edge: three soft lobes (chin + two jaw); the neck shows
MOUTH_EDGE = lambda ph: MOUTH_TOP + 1.0 * (ph / MOUTH_HW) ** 2  # flat top edge, corners lifted a degree


def mouth_sd(ph, el):
    """> 0 inside the D (flat edge on top, round below)."""
    u, v = ph / MOUTH_HW, (MOUTH_EDGE(ph) - el) / MOUTH_H
    return min(v, 1 - math.hypot(u, v))


def beard_k(d, ph, el):  # r5: no moustache slab, no skin gap: one mass from under the nose to the jaw, a shallow bed for the mouth
    full = sstep(-1.2, 2.5, min(pw(BEARD_TOP, abs(ph)) - el, 88 - abs(ph), el - BEARD_BOT(ph)))
    taper = 1 - 0.7 * sstep(-25, 12, el) * sstep(55, 75, abs(ph))        # thins up the sideburn into the hair
    chin = 0.0 if TOWN else 0.012 * math.exp(-((el + 52) / 18) ** 2 - (ph / 45) ** 2)
    return -0.03 + full * (0.03 + 0.05 * taper + chin) - 0.022 * sstep(-0.1, 0.25, mouth_sd(ph, el))  # about 5% of the head proud, hugging the jaw


shell('beard', M_BEARD, beard_k)
EYE_PHI, EYE_EL, EYE_K = 16.0, 5.0, 0.0565
EYE_R = EYE_K * HEAD_W      # lidless white discs; size is tuned on the RENDERED disc / head width
PUP_R = 0.58 * EYE_R  # renders 0.5 of the disc on the auditor's mask (0.5 rendered 0.43)
EYE_NEAR = 0.93
BROW_UP = 14.0  # degrees of elevation from the eye centre to the brow centre


def cap(bm, phi, el, rad, k0, k1, dx=0.0):
    """Round patch lying ON the skull: edge flush (k0), centre slightly proud (k1), a short skirt under the skin. No rim."""
    c = hs(phi, el)
    n = c.normalized()
    tx = Vector((0, 0, 1)).cross(n).normalized()   # his left
    tz = n.cross(tx)
    c = c + tx * dx
    rows = [[bm.verts.new(MH @ hdir((c + (tx * math.cos(0.19635 * j) + tz * math.sin(0.19635 * j)) * rad * q).normalized(),
                                    0.975 if q > 1 else k0 + (k1 - k0) * (1 - q * q))) for j in range(32)] for q in (0.25, 0.5, 0.75, 0.9, 1.0, 1.03)]
    ctr = bm.verts.new(MH @ hdir(c.normalized(), k1))
    for j in range(32):
        bm.faces.new((ctr, rows[0][j], rows[0][(j + 1) % 32]))
        for ra, rb in zip(rows, rows[1:]):
            bm.faces.new((ra[j], rb[j], rb[(j + 1) % 32], ra[(j + 1) % 32]))


bw, bp, bh = bmesh.new(), bmesh.new(), bmesh.new()
for sg in (-1, 1):
    ek = EYE_NEAR if sg > 0 else 1.0  # r5: the camera-side disc is drawn smaller so both RENDER equal (0.09 of the head)
    cap(bw, sg * EYE_PHI, EYE_EL, EYE_R * ek, 1.006, 1.014)
    cap(bp, sg * EYE_PHI, EYE_EL, PUP_R * ek, 1.016, 1.020, dx=-sg * 0.08 * EYE_R)  # centred in the RENDER (each rendered 1 px inward)
    blob(bh, MH @ (hs(sg * EYE_PHI, EYE_EL, 1.02) + Vector((0.0012 * HS, -0.0006, 0.0016 * HS))), (0.0011 * HS,) * 3)
obj('eye_white', bw, M_WHITE)
obj('eye_pupil', bp, M_EYE)
obj('eye_glint', bh, M_WHITE)
# r5: thin (0.25 disc), 1.2 discs long, 0.7 disc above the eye top, gentle arch, INNER ends about 8 degrees higher (friendly)
BROW = lambda sg, i: MH @ hs(sg * (EYE_PHI - 7.5 + 15 * i / 8), EYE_EL + BROW_UP + 1.2 * math.sin(3.1416 * i / 8) + 1.0 * (1 - i / 4), 1.012)
tube('brows', [[(BROW(sg, i), (0.0022 - 0.0008 * (abs(i - 4) / 4) ** 2) * HS) for i in range(9)] for sg in (-1, 1)], M_HAIR)
BROW_TOP = BROW(1, 4)
MOUTH_ENDS = (MH @ hs(-MOUTH_HW, MOUTH_EDGE(MOUTH_HW), 1.036), MH @ hs(MOUTH_HW, MOUTH_EDGE(MOUTH_HW), 1.036))


def mouth_patch(name, m, k, r1, t0, t1, vmax=9.0):
    """Flat patch on the mouth bed: polar fan over the D (radius r1, angle t0..t1 from his right), cut at vmax."""
    bm = bmesh.new()
    def pt(r_, t):
        u, v = r_ * math.cos(t), min(vmax, r_ * math.sin(t))
        return bm.verts.new(MH @ hs(u * MOUTH_HW, MOUTH_EDGE(u * MOUTH_HW) - v * MOUTH_H, k))
    rows = [[pt(r1 * q / 6, t0 + (t1 - t0) * j / 24) for j in range(25)] for q in range(1, 7)]
    c = pt(0, 0)
    for j in range(24):
        bm.faces.new((c, rows[0][j], rows[0][j + 1]))
        for ra, rb in zip(rows, rows[1:]):
            bm.faces.new((ra[j], rb[j], rb[j + 1], ra[j + 1]))
    return obj(name, bm, m)


mouth_patch('mouth', M_MOUTH, 1.037, 1.1, -0.12, 3.2616)          # its rim runs under the beard: the beard edge is the lip line
mouth_patch('teeth', M_WHITE, 1.040, 0.93, 0.03, 3.1116, vmax=0.24)  # thin white strip along the top edge

HAND_K, HAND_KY = 1.03, 1.18  # hand about 0.8 of the head, longer rather than fatter
HAND_LEN = HAND_K * HAND_KY * (0.07 + 0.05 * 1.0 + 0.0095)


def hand(bm, W, ydir, zdir, k=HAND_K, curl=1.0):
    """Mitten hand from the wrist W: y to the fingertips, z out of the back of the hand, thumb on +x. Four flat fingers
    overlap so far that the fuse leaves one rounded block with three shallow creases; the thumb stays separate."""
    y = ydir.normalized()
    z = (zdir - y * zdir.dot(y)).normalized()
    x = y.cross(z)
    T = lambda px, py, pz: W + (x * px + y * py * HAND_KY + z * pz) * k
    blob(bm, T(0, 0.042, 0), (0.036 * k, 0.044 * k * HAND_KY, 0.017 * k), axes(x, y, z))
    for fx, ln in ((-0.0246, 0.93), (-0.0082, 1.0), (0.0082, 1.0), (0.0246, 0.95)):
        loft(bm, [ring(T(fx, 0.06, 0), 0.014 * k, 0.0108 * k), ring(T(fx, 0.07 + 0.03 * ln, -0.007 * curl), 0.014 * k, 0.0106 * k),
                  ring(T(fx, 0.07 + 0.05 * ln, -0.024 * curl), 0.0125 * k, 0.0095 * k)], side=x, seg=12)
    loft(bm, [ring(T(0.026, 0.018, -0.004), 0.0128 * k), ring(T(0.05, 0.045, -0.012), 0.012 * k), ring(T(0.055, 0.072, -0.022), 0.0105 * k)],
         side=z, seg=12)


bm = bmesh.new()  # left arm: swung back (it opposes the forward left leg), relaxed and slightly curled
dL = W_L - E_L
loft(bm, [ring(E_L + dL * 0.04, 0.037), ring(E_L + dL * 0.55, 0.034), ring(W_L, 0.027), ring(W_L + dL.normalized() * 0.02, 0.026)])
hand(bm, W_L, dL, Vector((1, 0.25, 0)), curl=1.0)
obj('armL', bm, M_SKIN, voxel=0.0022, smooth=3)

bm = bmesh.new()  # right arm: palm on the cup's right, four separate fingers round the FRONT, thumb round his side
dR = W_R - E_R
loft(bm, [ring(E_R + dR * 0.04, 0.037), ring(E_R + dR * 0.55, 0.034), ring(W_R, 0.027), ring(PALM_R - CE2 * 0.014, 0.025)])
blob(bm, PALM_R, (0.019, 0.038, 0.046), axes(CE1, CE2, CUP_A))
for h, t1 in ((-0.036, 132), (-0.019, 138), (-0.002, 138), (0.015, 133)):
    rr = cup_r(h) + 0.002 + 0.0105 * 0.8
    loft(bm, [ring(CUP_C + CUP_A * h + (CE1 * math.cos(R(t)) + CE2 * math.sin(R(t))) * rr, 0.0098 * (1 - 0.1 * i / 6), 0.0105 * (1 - 0.1 * i / 6))
              for i, t in enumerate([12 + (t1 - 12) * i / 6 for i in range(7)])], side=CUP_A, seg=12, sub=3)
rr = cup_r(0.03) + 0.002 + 0.0105
loft(bm, [ring(CUP_C + CUP_A * (0.020 + 0.012 * i / 4) + (CE1 * math.cos(R(t)) + CE2 * math.sin(R(t))) * rr, 0.013 - 0.001 * i / 4)
          for i, t in enumerate([-12 - 24 * i for i in range(5)])], side=CUP_A, seg=12, sub=3)  # thumb on his side
obj('armR', bm, M_SKIN, voxel=0.0022, smooth=3)

bm = bmesh.new()
for A, sh in ANKLES:
    loft(bm, [ring(A - sh * 0.01, 0.024), ring(A + sh * 0.03, 0.025), ring(A + sh * 0.08, 0.028)])  # slimmer: must stay inside the shoe collar now the cuffs are narrow
obj('ankles', bm, M_SKIN)

# ---------------------------------------------------------------- takeaway cup
bm = bmesh.new()
loft(bm, [ring(CUP_C + CUP_A * h, cup_r(h)) for h in (-0.055 * CK, -0.02 * CK, 0.02 * CK, 0.045 * CK)], side=CE1, cap='flat', seg=40, sub=2)
loft(bm, [ring(CUP_C + CUP_A * h * CK, r_ * CK) for h, r_ in ((0.043, 0.0385), (0.052, 0.0385), (0.056, 0.031), (0.064, 0.030))],
     side=CE1, cap='flat', seg=40, sub=3)  # lid with a raised centre
obj('cup', bm, M_CUP)
bm = bmesh.new()
loft(bm, [ring(CUP_C + CUP_A * h, cup_r(h) + 0.0022) for h in (-0.036 * CK, -0.01 * CK, 0.026 * CK)], side=CE1, cap='flat', seg=40, sub=2)
obj('cup_sleeve', bm, M_KRAFT)

# ---------------------------------------------------------------- thin canvas tote hanging vertically at the left hip from a
# cross-body strap (over the right shoulder); the strap meets the top edge at two points; the bean is a flat print
BAG_W, BAG_H, BAG_L = 0.15, 0.20, 0.145
BAG_C = P(0.055, BAG_L, 0.455)
bm = bmesh.new()
se = lambda q: math.copysign(abs(q) ** (1 / 3), q)   # rounded-box mapping: soft corners
for v in bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=48, radius=1.0)['verts']:
    x, y, z = (se(c) for c in v.co.normalized())
    thick = 0.0045 + 0.004 * sstep(0.6, -0.6, z)             # a little fuller towards the bottom
    sag = 0.03 * BAG_W * (1 - y * y) * sstep(0.2, 1.0, z)    # the top edge dips 3% between the two strap points
    v.co = BAG_C + Vector((x * thick, -y * BAG_W / 2, z * BAG_H / 2 - sag))
obj('tote', bm, M_TOTE, subsurf=1)


def add_print(m, cy, cz, ra, rb, tilt, hexc, xmin):
    """Flat print in the material (no relief): a tilted oval with an S-shaped gap, on faces with object X > xmin."""
    N, L = m.node_tree.nodes, m.node_tree.links
    hsv = next(n for n in N if n.type == 'HUE_SAT')

    def mt(op, x, y=0.0):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs['Value']
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs[0])
    Y, Z, c, s = mt('SUBTRACT', sep.outputs['Y'], cy), mt('SUBTRACT', sep.outputs['Z'], cz), math.cos(R(tilt)), math.sin(R(tilt))
    u = mt('DIVIDE', mt('ADD', mt('MULTIPLY', Y, c), mt('MULTIPLY', Z, s)), ra)
    v = mt('DIVIDE', mt('SUBTRACT', mt('MULTIPLY', Z, c), mt('MULTIPLY', Y, s)), rb)
    oval = mt('LESS_THAN', mt('ADD', mt('MULTIPLY', u, u), mt('MULTIPLY', v, v)), 1.0)
    line = mt('GREATER_THAN', mt('ABSOLUTE', mt('SUBTRACT', u, mt('MULTIPLY', mt('SINE', mt('MULTIPLY', v, 3.1416)), 0.22))), 0.10)
    mx = N.new('ShaderNodeMixRGB')
    mx.inputs['Color2'].default_value = lin(hexc)
    L.new(hsv.inputs['Color'].links[0].from_socket, mx.inputs['Color1'])
    L.new(mt('MULTIPLY', mt('MULTIPLY', oval, line), mt('GREATER_THAN', sep.outputs['X'], xmin)), mx.inputs['Fac'])
    L.new(mx.outputs['Color'], hsv.inputs['Color'])


add_print(M_TOTE, BAG_C.y, BAG_C.z - 0.012, 0.036, 0.054, 20, '#6B4226', BAG_C.x)


def body_n(p):
    z = min(p.z, 0.775)
    return (p - P(lean(z), 0, z)).normalized()


SP = [on_shirt(z, g, r_, SO + o) for z, g, r_, o in (
    (0.598, 62, False, 0.004), (0.64, 48, False, 0.004), (0.68, 24, False, 0.004), (0.725, 8, True, 0.006), (0.785, 36, True, 0.008),
    (0.806, 64, True, 0.012), (0.811, 92, True, 0.012), (0.800, 128, True, 0.010), (0.76, 165, True, 0.004), (0.70, 165, False, 0.004),
    (0.64, 138, False, 0.004), (0.598, 110, False, 0.004))]
SP = [(p, body_n(p)) for p in SP]
BX = Vector((1, 0, 0))  # the two strap ends lie on the outer face, just below the top corners
SP = [(P(0.110, BAG_L + 0.007, 0.535), BX)] + SP + [(P(0.000, BAG_L + 0.007, 0.535), BX)]
Q, rows = [SP[0]] + SP + [SP[-1]], []
for i in range(1, len(Q) - 2):
    rows += [(Vector(cr(Q[i - 1][0], Q[i][0], Q[i + 1][0], Q[i + 2][0], k / 4)), Q[i][1].lerp(Q[i + 1][1], k / 4).normalized()) for k in range(4)]
rows.append(SP[-1])
strip('tote_strap', M_CANVAS, [[p - w_ * 0.009, p + w_ * 0.009] for (p, n_), w_ in
                               ((rows[i], (rows[min(i + 1, len(rows) - 1)][0] - rows[max(i - 1, 0)][0]).cross(rows[i][1]).normalized())
                                for i in range(len(rows)))], solid=0.003)

# ---------------------------------------------------------------- plinth + root (so the same figure drops into the town)
bm = bmesh.new()
loft(bm, [ring((0, 0, -0.03), 0.45), ring((0, 0, 0.0), 0.45)], cap='flat', seg=96, sub=1)
plinth = obj('plinth', bm, M_PLINTH)
root = bpy.data.objects.new('person_root', None)
sc.collection.objects.link(root)
root.scale, root.location = (SCALE,) * 3, (0, 0, 0.03 * SCALE)
HEADING = -30  # he walks 30 degrees towards the sun side: the camera is 54 degrees to his left (the stride reads) and his face is lit
root.rotation_euler = (0, 0, R(HEADING))
for ob in PARTS:
    ob.parent = root

# ---------------------------------------------------------------- camera
if CAMERA == 'iso':
    EL, AZ = R(35), R(-45)   # the shared town camera
else:
    EL, AZ = R(12), R(-66)   # 3/4 front from his left, a little above eye level
VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))
RIGHT = Vector((-math.sin(AZ), math.cos(AZ), 0))
UP = VIEW.cross(RIGHT) * -1 if VIEW.cross(RIGHT).z < 0 else VIEW.cross(RIGHT)
BACK = Vector((-math.cos(AZ), -math.sin(AZ), 0))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
xs, ys, zs = [], [], []
for ob in PARTS:
    if ob is plinth:
        continue
    eo = ob.evaluated_get(dg)
    for c in eo.bound_box:
        w_ = eo.matrix_world @ Vector(c)
        xs.append(w_.dot(RIGHT)); ys.append(w_.dot(UP)); zs.append(w_.z)
ZTOP, ZBOT = max(zs), min(zs)
FIG_H = (ZTOP - root.location.z) / SCALE
assert ZBOT > root.location.z - 0.002 * SCALE, "a part sinks into the plinth: %.4f" % ((ZBOT - root.location.z) / SCALE)
cd = bpy.data.cameras.new('cam')
cd.type, cd.clip_end = 'ORTHO', 100
cam = bpy.data.objects.new('cam', cd)
if CAMERA == 'iso':
    cd.ortho_scale, tgt, dist = 3.5, Vector((0, 0, 0.5)), 14
else:
    cd.ortho_scale = max((max(ys) - min(ys)) / 0.84, (max(xs) - min(xs)) / 0.90)
    tgt, dist = RIGHT * (max(xs) + min(xs)) / 2 + UP * (max(ys) + min(ys)) / 2, 10
if CAMERA == 'head':  # face close-up for tuning
    HW = root.matrix_world @ HEAD_C
    cd.ortho_scale, tgt = 0.40, RIGHT * HW.dot(RIGHT) + UP * (HW.dot(UP) - 0.035)
cam.location = tgt + VIEW * dist
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(cam)
sc.camera = cam

# ---------------------------------------------------------------- backdrop: the shared cool-to-warm vertical gradient
fm = bpy.data.materials.new('backdrop')
fm.use_nodes = True
N, L = fm.node_tree.nodes, fm.node_tree.links
fb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
fb.inputs['Roughness'].default_value = 0.9
BD_BOT, BD_TOP = '#9FA9BA', '#7897BC'  # bases; the render reads #D4CECA (bottom) to #BCC3C9 (top)
dot = N.new('ShaderNodeVectorMath')
dot.operation = 'DOT_PRODUCT'
L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], dot.inputs[0])
dot.inputs[1].default_value = BACK
mr = N.new('ShaderNodeMapRange')
if CAMERA == 'iso':   # same span as the shop: (y - x) from -2.96 to 5.67
    g0, g1 = -2.96 * 0.70711, 5.67 * 0.70711
else:                 # frame bottom to frame top, measured along the floor
    g0, g1 = [(s_ * cd.ortho_scale / 2 - tgt.dot(UP)) / math.sin(EL) for s_ in (-1, 1)]
mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = g0, g1
L.new(dot.outputs['Value'], mr.inputs['Value'])
gm = N.new('ShaderNodeMixRGB')
gm.inputs['Color1'].default_value, gm.inputs['Color2'].default_value = lin(BD_BOT), lin(BD_TOP)
L.new(mr.outputs['Result'], gm.inputs['Fac'])
L.new(gm.outputs['Color'], fb.inputs['Base Color'])
bmf = bmesh.new()
bmesh.ops.create_cube(bmf, size=1.0)
bmesh.ops.scale(bmf, vec=(80, 80, 0.1), verts=bmf.verts)
bmesh.ops.translate(bmf, vec=(0, 0, -0.05), verts=bmf.verts)
mef = bpy.data.meshes.new('floor')
bmf.to_mesh(mef)
bmf.free()
mef.materials.append(fm)
sc.collection.objects.link(bpy.data.objects.new('floor', mef))

# ---------------------------------------------------------------- light + world (copied unchanged from diorama_shop.py)
WORLD, SUN, FILL = 0.13, 7.3, 1.3
w = bpy.data.worlds.new('sky')
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = lin('#D8DADF')  # slightly cool-neutral ambient fill
bg.inputs['Strength'].default_value = WORLD


def kelvin(l, k, fallback):
    try:
        l.use_temperature, l.temperature = True, k
    except AttributeError:
        l.color = fallback


def light(kind, loc, energy, color, size, target=(0, 0, 0.4), k=0, spread=0):
    l = bpy.data.lights.new(kind, kind)
    l.energy, l.color = energy, color
    if k:
        l.color = (1, 1, 1)
        kelvin(l, k, color)
    if spread:
        l.spread = spread
    if kind == 'SUN':
        l.angle = size
    else:
        l.size = size
    ob = bpy.data.objects.new(kind, l)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(ob)


SUN_AZ = R(-137)
light('SUN', (12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65), SUN, (1.0, 0.80, 0.60), R(18), k=4300)  # big soft warm key
light('SUN', (1.5, -1.5, 7.5), FILL * 1.045, (1.0, 0.89, 0.75), R(60))  # near-overhead warm-neutral fill
X1 = 0.65  # the shop's shaded wall: its wide cool panel also lifts his shaded (+X) side
SHADE_COL, SHADE_W = (1.0, 1.0, 1.0), 620.0
_l = bpy.data.lights.new('shade_fill', 'AREA')
_l.shape, _l.size, _l.size_y, _l.energy, _l.color = 'RECTANGLE', 8.0, 1.4, SHADE_W, SHADE_COL
_o = bpy.data.objects.new('shade_fill', _l)
_o.location = (X1 + 12, 1.0, 0.75)
_o.rotation_euler = (Vector((X1, 1.0, 0.45)) - Vector(_o.location)).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(_o)

# ---------------------------------------------------------------- self-check + landmarks
bpy.context.view_layer.update()
HEAD_H = FIG_H - (MH @ hs(0, -90)).z
SH_W = (S_L.x + 0.05) - (S_R.x - 0.05)
CROTCH = 0.505 - 0.076 * 0.3
EYE_SP = ((MH @ hs(EYE_PHI, EYE_EL)) - (MH @ hs(-EYE_PHI, EYE_EL))).length
print('MODEL height %.3f | head/total %.3f | shoulder/head width %.2f | leg share %.3f | hand/head %.2f | foot/head %.2f'
      % (FIG_H, HEAD_H / FIG_H, SH_W / HEAD_W, CROTCH / FIG_H, HAND_LEN / HEAD_H, 0.16 / HEAD_H))
print('MODEL neck tall/head %.2f wide/headw %.2f | eye/headw %.3f pupil %.3f spacing %.3f | cuff/height %.3f | weave period/height %.4f'
      % (((MH @ hs(0, -90)).z - 0.820) / HEAD_H, 0.07 / HEAD_W, 2 * EYE_R / HEAD_W, PUP_R / EYE_R, EYE_SP / HEAD_W, 0.039 / FIG_H, 0.314 / 74 / FIG_H))
print('MODEL brow above eye / disc %.2f | mouth / headw %.3f | hair top proud / head %.3f | leg / headw %.2f'
      % ((BROW_TOP - MH @ hs(EYE_PHI, EYE_EL)).length / (2 * EYE_R), (MOUTH_ENDS[0] - MOUTH_ENDS[1]).length / HEAD_W,
         (FIG_H - (MH @ hs(0, 90)).z) / HEAD_H, 2 * 0.062 * LEG_T / HEAD_W))
assert 0.185 < HEAD_H / FIG_H < (0.24 if TOWN else 0.21) and (0.43 if TOWN else 0.45) < CROTCH / FIG_H < 0.56, "proportions left the reference range"
dL_, dR_ = dL.normalized(), dR.normalized()
pts = {
    'top': HEAD_C + Vector((0, 0, FIG_H - HEAD_C.z)), 'chin': MH @ hs(0, -90), 'sole': Vector((A_L.x, A_L.y, 0)),
    'crotch': P(lean(0.47), 0, CROTCH), 'shL': S_L + Vector((0.053, 0, 0)), 'shR': S_R - Vector((0.053, 0, 0)),
    'headL': MH @ hs(90, 5, 1.09), 'headR': MH @ hs(-90, 5, 1.09), 'wristL': W_L, 'tipL': W_L + dL_ * HAND_LEN,
    'skin_face': MH @ hs(36, -8), 'skin_brow': MH @ hs(18, 31), 'browL': BROW_TOP, 'mouthA': MOUTH_ENDS[0], 'mouthB': MOUTH_ENDS[1], 'skin_armL': E_L + dL * 0.6 + Vector((0.02, -0.025, 0)),
    'skin_armR': E_R + dR * 0.6 + Vector((0, -0.02, 0.025)),
    'shirt_lit': on_shirt(0.66, 40), 'shirt_slvR': S_R.lerp(E_R, 0.45) + Vector((-0.01, -0.047, 0)),
    'shirt_left': on_shirt(0.60, 40, right=False), 'shirt_slvL': S_L.lerp(E_L, 0.45) + Vector((0.03, -0.038, 0)),
    'denim_thigh': H_R.lerp(K_R, 0.55) + Vector((0.02, -0.062, 0)), 'denim_shin': K_R.lerp(A_R, 0.4) + Vector((0.02, -0.05, 0)),
    'denim_back': H_L.lerp(K_L, 0.6) + Vector((0.03, -0.058, 0)), 'tee': P(lean(0.66) + 0.092, 0.0, 0.66),
    'plinth': P(0.30, -0.25, 0.0), 'plinth_shadow': P(-0.10, 0.25, 0.0) + Vector((0.12, 0.12, 0)),
    'eyeL': MH @ hs(EYE_PHI, EYE_EL), 'eyeR': MH @ hs(-EYE_PHI, EYE_EL), 'hair': MH @ hs(40, 62, 1.2), 'beard': MH @ hs(40, -48, 1.09),
    'shoe': A_L + Vector((0.02, -0.065, -0.04)), 'bag': BAG_C + Vector((0.012, 0.045, -0.07)), 'cuffL': K_L.lerp(A_L, 0.72) + Vector((0.03, -0.045, 0)),
    'hipL': H_L, 'kneeL': K_L, 'ankL': A_L, 'hipR': H_R, 'kneeR': K_R, 'ankR': A_R, 'faA': E_R + dR * 0.45, 'faB': E_R + dR * 0.95,
    'pocket': on_shirt(0.728, 38.5, False, SO), 'collar_tip': on_shirt(0.772, 30, False, SO),
}
px = {}
for k, p in pts.items():
    v = world_to_camera_view(sc, cam, root.matrix_world @ Vector(p))
    px[k] = [round(v.x * RES), round((1 - v.y) * RES)]
px['_model'] = {'height': FIG_H, 'head_over_total': HEAD_H / FIG_H, 'shoulder_over_head_w': SH_W / HEAD_W,
                'leg_share': CROTCH / FIG_H, 'hand_over_head': HAND_LEN / HEAD_H, 'foot_over_head': 0.16 / HEAD_H}


def leg_px(H, K, t, lim=0.075):
    """Rendered width (px) of ONE trouser leg at t along H->K: evaluated jeans vertices in a thin slab, measured across the
    leg's screen axis. The tote, the shirt hem and the other leg hide the thighs in the picture, so pixels cannot give this."""
    je = bpy.data.objects['jeans'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    s2 = lambda p: Vector(world_to_camera_view(sc, cam, root.matrix_world @ p).xy) * RES
    c, ax = H.lerp(K, t), (K - H).normalized()
    a2 = (s2(K) - s2(H)).normalized()
    ds = [(s2(v.co) - s2(c)).dot(Vector((-a2.y, a2.x))) for v in je.data.vertices
          if abs((v.co - c).dot(ax)) < 0.006 and ((v.co - c) - ax * (v.co - c).dot(ax)).length < lim]
    assert len(ds) > 20, 'leg slab empty'
    return max(ds) - min(ds)


px['_leg_px'] = {'thighL': leg_px(H_L, K_L, 0.6), 'shinL': leg_px(K_L, A_L, 0.5), 'thighR': leg_px(H_R, K_R, 0.6), 'shinR': leg_px(K_R, A_R, 0.5)}
px['_frame_fill'] = (max(ys) - min(ys)) / cd.ortho_scale
json.dump(px, open(OUT + '.json', 'w'))

bpy.ops.render.render(write_still=True)
