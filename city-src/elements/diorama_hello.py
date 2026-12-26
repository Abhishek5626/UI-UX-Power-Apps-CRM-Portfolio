# Isometric diorama: SAY HELLO, the client's contact place (a small rounded post office / letter house) on its own base plate. Style: ref/user_10.
# Run: blender -b -P diorama_hello.py -- <abs out.png> <samples> [size] [b:x0,y0,x1,y1 | detail]     (samples 0 = geometry checks only, no render)
# Also writes <out>.json with pixel polygons of named surfaces and projected points of the prop groups (for measuring).
# COPY of diorama_work.py's shared rig (render, camera, backdrop, sun, fills, world, plate, plinth, glass, paving recipe, helpers),
# copied verbatim below; diorama_work.py itself is untouched. New here (block SAY HELLO): the post office, its props, sign, pin, two people.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import citymode as cm  # city mode: -- --city <abs out.blend> (citymode.py)

# ---- copied unchanged from diorama_shop.py, lines 63-572
import bpy, bmesh, random, json
from mathutils import Vector, Matrix, Euler, noise
from bpy_extras.object_utils import world_to_camera_view

random.seed(7)
R = math.radians
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [size]"
OUT, SAMPLES, RES = a[0], int(a[1]) if len(a) > 1 else 64, int(a[2]) if len(a) > 2 else 1200
MODE = a[3] if len(a) > 3 else ''  # 'emblem' = head-on view of the main sign only
VAR = a[4] if len(a) > 4 else ''   # r4: yellow test variant for the M (v1 | v2 | v3); '' = the adopted recipe

# ---------------------------------------------------------------- render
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
sc.view_settings.exposure = 0.0
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = OUT


OSC, SHY = 3.6, 0.03   # r3 reframe
EL, AZ = R(35), R(-45)  # camera angles (used early by the glass highlight cards)
VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))
EXPOSURE = -0.12  # no grade on the PNG: colour comes from the scene
sc.view_settings.exposure = EXPOSURE
print('LOOK', sc.view_settings.look)


def lin(h):
    """#RRGGBB -> linear RGBA."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def shades(h, pct, n=5):
    """n linear colours around #h, spread +/-pct in display value."""
    c = lin(h)
    return [tuple(x * (1 + pct * (2 * i / (n - 1) - 1)) ** 2.2 for x in c[:3]) + (1,) for i in range(n)]


# ---------------------------------------------------------------- materials
def mat(name, col=None, rough=0.6, bump=0.0, bscale=250, drift=0.0, dscale=4.0, metallic=0.0,
        rand=None, wood=False, bevel=0.007, fine=0.0, fscale=140, rvar=0.0, pores=0.0, pscale=30,
        island=False, hue=0.0, transl=0.0):
    """Principled + fine bump + value drift + bevel-shader soft edges.
    rand = list of linear colours picked per object (per mesh island if island=True).
    wood = grain along the object. fine = small-scale value noise, rvar = roughness noise, pores = dark pits,
    hue = random hue shift (node units), transl = translucent mix (leaves, petals, cloth)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metallic
    geo = N.new('ShaderNodeNewGeometry')
    co = N.new('ShaderNodeTexCoord').outputs['Generated'] if wood else geo.outputs['Position']
    rnd = geo.outputs['Random Per Island'] if island else N.new('ShaderNodeObjectInfo').outputs['Random']
    hsv = N.new('ShaderNodeHueSaturation')

    def noise(scale, detail):
        n = N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        L.new(co, n.inputs['Vector'])
        return n.outputs['Fac']

    def remap(src, f0, f1, t0, t1):
        mr = N.new('ShaderNodeMapRange')
        for k, v in (('From Min', f0), ('From Max', f1), ('To Min', t0), ('To Max', t1)):
            mr.inputs[k].default_value = v
        L.new(src, mr.inputs['Value'])
        return mr.outputs['Result']

    def math_(op, x, y):
        n = N.new('ShaderNodeMath')
        n.operation = op
        L.new(x, n.inputs[0])
        L.new(y, n.inputs[1])
        return n.outputs['Value']

    if rand:
        ramp = N.new('ShaderNodeValToRGB')
        els = ramp.color_ramp.elements
        while len(els) < len(rand):
            els.new(0.5)
        for i, c in enumerate(rand):
            els[i].position = i / max(1, len(rand) - 1)
            els[i].color = c
        L.new(rnd, ramp.inputs['Fac'])
        L.new(ramp.outputs['Color'], hsv.inputs['Color'])
    else:
        hsv.inputs['Color'].default_value = col
    if hue:
        wn = N.new('ShaderNodeTexWhiteNoise')
        wn.noise_dimensions = '1D'
        L.new(rnd, wn.inputs['W'])
        L.new(remap(wn.outputs['Value'], 0, 1, 0.5 - hue, 0.5 + hue), hsv.inputs['Hue'])
    vals, pore = [], None
    if drift:
        vals.append(remap(noise(dscale, 6), 0.25, 0.75, 1 - drift, 1 + drift))
    if fine:
        vals.append(remap(noise(fscale, 3), 0.3, 0.7, 1 - fine, 1 + fine))
    if pores:
        vo = N.new('ShaderNodeTexVoronoi')
        vo.inputs['Scale'].default_value = pscale
        L.new(co, vo.inputs['Vector'])
        pore = remap(vo.outputs['Distance'], 0.0, 0.2, 0.0, 1.0)  # 0 in the pit, 1 outside
        vals.append(remap(pore, 0, 1, 1 - pores, 1))
    if vals:
        v = vals[0]
        for x in vals[1:]:
            v = math_('MULTIPLY', v, x)
        L.new(v, hsv.inputs['Value'])
    if rvar:
        L.new(remap(noise(dscale * 6, 3), 0.25, 0.75, rough - rvar, rough + rvar), b.inputs['Roughness'])
    L.new(hsv.outputs['Color'], b.inputs['Base Color'])
    bev = N.new('ShaderNodeBevel')
    bev.inputs['Radius'].default_value = bevel
    if bump:
        h = noise(bscale, 4)
        if pore:
            h = math_('ADD', h, math_('MULTIPLY', pore, pore))
        bp = N.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.004
        L.new(h, bp.inputs['Height'])
        L.new(bp.outputs['Normal'], bev.inputs['Normal'])
    L.new(bev.outputs['Normal'], b.inputs['Normal'])
    if transl:
        tl = N.new('ShaderNodeBsdfTranslucent')
        L.new(hsv.outputs['Color'], tl.inputs['Color'])
        mx = N.new('ShaderNodeMixShader')
        mx.inputs['Fac'].default_value = transl
        L.new(b.outputs['BSDF'], mx.inputs[1])
        L.new(tl.outputs['BSDF'], mx.inputs[2])
        L.new(mx.outputs['Shader'], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    return m


def emit(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = col
    b.inputs['Emission Color'].default_value = col
    b.inputs['Emission Strength'].default_value = strength
    return m


GLASS_K = 0.12


def glass_mat():
    """Architectural glass: mostly clear (light passes without caustics), a little sharp reflection."""
    m = bpy.data.materials.new('glass')
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.remove(next(n for n in N if n.type == 'BSDF_PRINCIPLED'))
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    tr = N.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = (0.94, 0.97, 0.96, 1)
    # shadow rays see the glass as nearly opaque: the strong room lamps stay indoors (no flood on deck/backdrop)
    # and the sun does not wash the rooms out. Outdoor warm spill comes from two small area lights instead.
    sh = N.new('ShaderNodeMixRGB')
    sh.inputs['Color1'].default_value = (0.94, 0.97, 0.96, 1)
    sh.inputs['Color2'].default_value = (0.02, 0.02, 0.02, 1)
    L.new(N.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], sh.inputs['Fac'])
    L.new(sh.outputs['Color'], tr.inputs['Color'])
    gl = N.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0.02
    mx = N.new('ShaderNodeMixShader')
    # IOR 1.45 gives ~7% reflection at this camera's fixed 55 deg view of a wall (orthographic: one angle per pane),
    # boosted to GLASS_K so the highlight card reads at this size. A constant, not a Fresnel node.
    mx.inputs['Fac'].default_value = GLASS_K
    L.new(tr.outputs['BSDF'], mx.inputs[1])
    L.new(gl.outputs['BSDF'], mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])
    return m


DOOR_HEX = '#B9A8F0'  # target RENDERED colour; base below is tuned so the lit door lands near it
DOOR_LIN, DOOR_GLOW = lin('#5C36EE'), 1.0
PL_BUMP, PL_FINE = 0.45, 0.22  # r5: shaded-wall pepper down (target high-pass SD <= 5, lit >= 4)
M_PLASTER = mat('plaster', lin('#E8E6E3'), 0.85, bump=PL_BUMP, bscale=170, drift=0.025, dscale=5, fine=PL_FINE, fscale=170, rvar=0.06)
M_STONE = mat('stone', lin('#E9E1D2'), 0.75, bump=0.8, bscale=70, drift=0.07, dscale=7, bevel=0.01, fine=0.12,
               fscale=90, rvar=0.08, pores=0.5, pscale=22)
M_STEP = mat('stepstone', lin('#CFC6B6'), 0.75, bump=0.4, bscale=140, drift=0.1, dscale=9)
M_PAVER = mat('paver', rand=shades('#CFC6B6', 0.03),
              rough=0.78, bump=0.4, bscale=140, drift=0.05, dscale=9, fine=0.12, pores=0.4, pscale=30, bevel=0.003)
M_JOINT = mat('joint', lin('#C1B8A9'), 0.95, bump=0.6, bscale=300)
M_ROCK = mat('rock', rand=[lin('#8F8B84'), lin('#A39E95'), lin('#7E7A74')], rough=0.85, bump=0.7, bscale=60,
             drift=0.18, dscale=18, fine=0.06, bevel=0.0)
BARK_HEX = '#9C8A78'  # renders near #6B5238 (L ~78)
BLOSSOM_HEX = '#FBE9F0'  # r5: pink, much stronger than the rendered target (L154, sat 21%)
M_BARK = mat('bark', lin(BARK_HEX), 0.9, bump=0.9, bscale=70, drift=0.25, dscale=30, fine=0.1, fscale=200, bevel=0.0)
M_BLOSSOM = mat('blossom', rand=shades(BLOSSOM_HEX, 0.05),
                rough=0.6, bevel=0.0, island=True, transl=0.55)  # near-white petals: translucent without a pink shadow
M_FLOWER = mat('flower', rand=[lin('#8E6CF0'), lin('#B9A8F0'), lin('#A488F2')], rough=0.6, bevel=0.0, island=True,
               transl=0.3)
M_CURT = mat('curtain', lin('#F3ECE0'), 0.9, bump=0.3, bscale=500, bevel=0.0, transl=0.35)
M_MAT = mat('doormat', lin('#A98456'), 0.95, bump=1.0, bscale=600, fine=0.12, fscale=400, bevel=0.003)
M_CAN = mat('can', lin('#8FB0A0'), 0.35, drift=0.04, dscale=20, bevel=0.002)
M_MAIL = mat('mailbox', lin('#F2EDE4'), 0.4, drift=0.03, dscale=20, bevel=0.004)
M_PLINTH = mat('plinth', lin('#3A3531'), 0.8)
M_WOOD = mat('wood', lin('#B88E66'), 0.5, bump=0.25, bscale=40, drift=0.16, dscale=7, wood=True, bevel=0.004)
M_DECK = mat('deck', lin('#93796A'), 0.5, bump=0.25, bscale=40, drift=0.08, dscale=7, wood=True, bevel=0.004)
M_WOODD = mat('wood_dark', lin('#5B3A26'), 0.45, bump=0.2, bscale=40, drift=0.12, dscale=7, wood=True, bevel=0.003)
M_FLOORW = mat('floor_wood', lin('#D9B88E'), 0.4, bump=0.15, bscale=30, drift=0.14, dscale=14, wood=True, bevel=0.002)
M_DOOR = mat('door', DOOR_LIN, 0.5, bevel=0.004)
_b = next(n for n in M_DOOR.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
# shortcut: faint self-glow, a warm key alone cannot reach #B9A8F0 under AgX; drop it if the lighting turns neutral
_b.inputs['Emission Color'].default_value = (0.26, 0.09, 1.0, 1)
_b.inputs['Emission Strength'].default_value = DOOR_GLOW
M_SHUT = mat('shutter', lin('#C3B4EE'), 0.55, bevel=0.003)
TILE_HEX = '#C78D66'  # r5: toward the #E8A07A family (rendered target hue 22, sat 50%, L165)
M_TILE = mat('tile', rand=shades(TILE_HEX, 0.06),
             rough=0.7, bump=0.35, bscale=220, drift=0.08, dscale=30, bevel=0.003)
M_ROOFB = mat('roof_base', lin('#9A4A2E'), 0.8)
M_TERRA = mat('terracotta', lin('#D58D68'), 0.7, bump=0.3, bscale=200, drift=0.06, dscale=12, bevel=0.005)
M_SOIL = mat('soil', lin('#4A3628'), 0.9, bump=0.6, bscale=300)
LEAF_HEX, CORE_HEX = '#69AE8C', '#84A482'  # bases much paler than the rendered target (#5E8A3A): shade + AgX saturate
M_LEAF = mat('leaf', rand=shades(LEAF_HEX, 0.08), rough=0.6, bevel=0.0, island=True, hue=0.012, transl=0.45)
M_IVY = M_LEAF
# the topiary ball shows its self-shaded side to the camera: paler base so it renders like the sunlit hedges
TOPI_HEX = '#9CCBA6'
M_TOPI = mat('topiary', rand=shades(TOPI_HEX, 0.08), rough=0.6, bevel=0.0, island=True, hue=0.012, transl=0.45)
M_LEAFD = mat('leaf_core', lin(CORE_HEX), 0.8, bump=0.5, bscale=120, bevel=0.0)
LAWN_HEX = '#5A8552'  # r5: greener, more saturated (rendered target hue 80, sat 45%, L135)
M_LAWN = mat('lawn', lin(LAWN_HEX), 0.9, bump=1.0, bscale=420, drift=0.05, dscale=9, bevel=0.006)
M_GRAVB = mat('gravel_bed', lin('#CFC7B8'), 0.9, bump=0.8, bscale=260)
M_PEB = mat('pebble', rand=[lin('#E4DDD0'), lin('#CFC8BA'), lin('#BDB5A6'), lin('#EDE8DE'), lin('#C9BBA6')],
            rough=0.75, bevel=0.0)
M_BRASS = mat('brass', lin('#C9A15A'), 0.3, metallic=1.0, bevel=0.0)
M_SOFA = mat('sofa', lin('#8FA79A'), 0.9, bump=0.3, bscale=400, bevel=0.012)
M_INT = mat('interior_paint', lin('#EDBE84'), 0.85, bump=0.3, bscale=200, bevel=0.0)
M_RUG = mat('rug', lin('#E0B070'), 0.95, bump=0.5, bscale=500)
M_BED = mat('bed', lin('#F1ECE4'), 0.9, bump=0.2, bscale=400, bevel=0.012)
M_BOOK = mat('books', rand=[lin('#C96A4A'), lin('#E6D3A8'), lin('#6F8FA8'), lin('#B9A8F0'), lin('#7FA07A')],
             rough=0.6, bevel=0.002)
M_SHADE = emit('lampshade', lin('#FFB45E'), 28.6)
M_LANT = emit('lantern_glow', (1.0, 0.62, 0.30, 1), 22.0)  # ~2700 K, half the round-2 power
M_GLASS = glass_mat()
GLINT_E = 0.9  # t2 at 0.22 showed the room under the wide front streak is L199: 0.9 adds 8 (14% toward white); r5: was 4.0 (streaks rendered opaque, L240); about 15% white over the room
M_GLINT = emit('glint', (1, 1, 1, 1), GLINT_E)


# ---------------------------------------------------------------- geometry helpers
def finish(name, bm, m, loc=(0, 0, 0), rot=(0, 0, 0), smooth=0):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for i, p in enumerate(me.polygons):
        p.use_smooth = i < smooth
    if m:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.rotation_euler = loc, rot
    sc.collection.objects.link(ob)
    return ob


def box(c, s, m, rot=(0, 0, 0), name='box'):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    return finish(name, bm, m, c, rot)


def cyl(c, r, h, m, seg=14, r2=None, name='cyl', rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    return finish(name, bm, m, c, rot, smooth=seg if seg >= 20 else 0)


def merged(name, V, F, xf, m):
    """One mesh from many transformed copies of a small template (leaves, petals); each copy is its own island."""
    vs, fs, n = [], [], len(V)
    for k, M in enumerate(xf):
        vs += [tuple(M @ v) for v in V]
        fs += [tuple(i + k * n for i in f) for f in F]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set('use_smooth', [True] * len(fs))
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


def tube(name, splines, m):
    """Tapered round tubes from point lists [(Vector, radius), ...] (stems, trunk, branches, handles)."""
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
    return ob


def inst(me, loc, rot=(0, 0, 0), scale=(1, 1, 1), name='i'):
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.rotation_euler, ob.scale = loc, rot, scale
    sc.collection.objects.link(ob)
    return ob


def cut(target, c, s):
    cb = box(c, s, None, name='cutter')
    cb.hide_render = True
    md = target.modifiers.new('cut', 'BOOLEAN')
    md.object, md.operation, md.solver = cb, 'DIFFERENCE', 'EXACT'


def bevel_mod(ob, w, seg=3):
    md = ob.modifiers.new('bev', 'BEVEL')
    md.width, md.segments = w, seg


def ico_mesh(name, m, sub=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    ob = finish(name, bm, m, smooth=10 ** 6 if sub > 1 else 0)
    me = ob.data
    bpy.data.objects.remove(ob)
    return me


# ---------------------------------------------------------------- plate + floor
PLATE_T, FLOOR_Z = 0.12, -0.17
plate = box((0, 0, -PLATE_T / 2), (2.2, 2.2, PLATE_T), M_STONE, name='plate')
bevel_mod(plate, 0.014, 4)
box((0, 0, (FLOOR_Z - PLATE_T) / 2), (2.12, 2.12, -FLOOR_Z - PLATE_T), M_PLINTH, name='plinth')  # recess = contact shadow

FLOOR_HEX = '#AFB4C0'
fm = bpy.data.materials.new('backdrop')
fm.use_nodes = True
N, L = fm.node_tree.nodes, fm.node_tree.links
fb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
fb.inputs['Roughness'].default_value = 0.9
# vertical screen gradient: screen-up on the floor is world (y - x); frame bottom = -2.96, top = 5.67
BD_BOT, BD_TOP = '#9FA9BA', '#7897BC'  # bases; tuned so the render reads #D4CECA (bottom) to #BCC3C9 (top)
xyz = N.new('ShaderNodeSeparateXYZ')
L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], xyz.inputs['Vector'])
sub = N.new('ShaderNodeMath')
sub.operation = 'SUBTRACT'
L.new(xyz.outputs['Y'], sub.inputs[0])
L.new(xyz.outputs['X'], sub.inputs[1])
mr = N.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -2.96, 5.67
L.new(sub.outputs['Value'], mr.inputs['Value'])
gm = N.new('ShaderNodeMixRGB')
gm.inputs['Color1'].default_value, gm.inputs['Color2'].default_value = lin(BD_BOT), lin(BD_TOP)
L.new(mr.outputs['Result'], gm.inputs['Fac'])
L.new(gm.outputs['Color'], fb.inputs['Base Color'])
box((0, 0, FLOOR_Z - 0.05), (80, 80, 0.1), fm, name='floor')

STREAKS = []


def glint(side, u, z, w, h, bw=0.075):
    """Diagonal highlight on a big pane. An iso camera looking down makes glass mirror the ground, so a softbox
    in the sky can never show: this card sits on the mirrored view ray and is seen by glossy rays only."""
    P, S = side
    nrm = Vector(P(0, 1, 0)) - Vector(P(0, 0, 0))
    off = (2 * nrm.dot(VIEW) * nrm - VIEW) * 0.03
    z0, z1 = z - h / 2 + 0.05, z + h / 2 - 0.015
    q = [Vector(P(u - 0.34 * w, 0, z0)), Vector(P(u - 0.34 * w + bw, 0, z0)),
         Vector(P(u + 0.02 * w + bw, 0, z1)), Vector(P(u + 0.02 * w, 0, z1))]
    STREAKS.append(q)
    ob = merged('glint', [v + off for v in q], [(0, 1, 2, 3)], [Matrix()], M_GLINT)
    ob.visible_camera = ob.visible_diffuse = ob.visible_transmission = ob.visible_shadow = False
    ob.visible_volume_scatter = False

def table(cx, cy, z0, w, d, h):
    box((cx, cy, z0 + h), (w, d, 0.014), M_WOOD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((cx + sx * (w / 2 - 0.015), cy + sy * (d / 2 - 0.015), z0 + h / 2), (0.014, 0.014, h), M_WOOD)


def chair(cx, cy, z0, face):  # face = +1 backrest on +x side, -1 on -x side
    box((cx, cy, z0 + 0.075), (0.075, 0.075, 0.012), M_WOODD)
    box((cx + face * 0.034, cy, z0 + 0.125), (0.01, 0.075, 0.1), M_WOODD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((cx + sx * 0.03, cy + sy * 0.03, z0 + 0.035), (0.01, 0.01, 0.07), M_WOODD)

def kelvin(l, k, fallback):
    try:
        l.use_temperature, l.temperature = True, k
    except AttributeError:
        l.color = fallback


def room_light(loc, watts):
    l = bpy.data.lights.new('room', 'POINT')
    l.energy, l.shadow_soft_size = watts, 0.04
    l.color = ROOM_COL
    ob = bpy.data.objects.new('room', l)
    ob.location = loc
    sc.collection.objects.link(ob)


# Amber, deeper than a 2700 K blackbody: AgX bleaches a true 2700 K lamp to pink-cream (sat 16-20%) at window
# brightness. Low watts on purpose: brighter only washes the rooms to white.
# r3: half-way from the old amber (1.0, 0.92, 0.18) to #FFD9B0; the full #FFD9B0 pulled the glow hue to 22-26 (keep 29-33)
ROOM_W, ROOM_COL = 44.0, (1.0, 0.807, 0.307)
GROUND_K = 0.38  # r5: big sliders were clipping

def card(ln, wd, droop, cup):
    """Curved leaf card: pointed, drooping along its length, cupped across. Returns (verts, faces)."""
    V = []
    for t, hw in ((0, 0.15), (0.3, 0.5), (0.65, 0.42), (1, 0.04)):
        y, z = ln * t, -droop * ln * t * t
        V += [Vector((-wd * hw, y, z + cup * wd * hw)), Vector((0, y, z)), Vector((wd * hw, y, z + cup * wd * hw))]
    F = [(r * 3 + c, r * 3 + c + 1, r * 3 + c + 4, r * 3 + c + 3) for r in range(3) for c in range(2)]
    return V, F


LEAF = card(0.02, 0.011, 0.25, 0.35)
PETAL = ([Vector((0, 0, 0))] + [Vector((0.008 * math.cos(i * 1.2566), 0.008 * math.sin(i * 1.2566), 0.003))
                                for i in range(5)], [(0, i + 1, (i + 1) % 5 + 1) for i in range(5)])
CORE = ico_mesh('core', M_LEAFD, 2)


def rand_rot(rng=random):
    return Euler((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28))).to_matrix().to_4x4()


def plant(base, r, n, squash=1.0, m=None, flowers=0):
    """Dark core + n curved leaves in one mesh (each leaf its own island for colour and hue)."""
    base = Vector(base)
    inst(CORE, base + Vector((0, 0, r * 0.35 * squash)), scale=(r * 0.72, r * 0.72, r * 0.72 * squash), name='core')
    xf, fl = [], []
    for i in range(n + flowers):
        d = Vector((random.gauss(0, 1), random.gauss(0, 1), abs(random.gauss(0, 1)) * 1.2 - 0.25)).normalized()
        if i >= n:
            d.z = abs(d.z) + 0.3
            d.normalize()
        p = base + Vector((d.x * r, d.y * r, (d.z * r + r * 0.35) * squash)) * random.uniform(0.7, 1.0)
        if i >= n:
            fl.append(Matrix.Translation(p * 1.0 + d * 0.006) @ rand_rot() @ Matrix.Scale(random.uniform(0.6, 1.0), 4))
            continue
        q = d.to_track_quat('Y', 'Z').to_matrix().to_4x4()
        sz = (r / 0.14) ** 0.5 * random.uniform(0.55, 1.0)
        xf.append(Matrix.Translation(p) @ q @ Matrix.Rotation(random.uniform(0, 6.28), 4, 'Y') @ Matrix.Scale(sz, 4))
    merged('leaves', LEAF[0], LEAF[1], xf, m or M_LEAF)
    if fl:
        merged('flowers', PETAL[0], PETAL[1], fl, M_FLOWER)


def planter(cx, cy, w, d, h, z0=0.0):
    t = 0.012
    for s in (-1, 1):
        box((cx, cy + s * (d / 2 - t / 2), z0 + h / 2), (w, t, h), M_TERRA)
        box((cx + s * (w / 2 - t / 2), cy, z0 + h / 2), (t, d - 2 * t, h), M_TERRA)
    box((cx, cy, z0 + h - 0.012), (w - 2 * t, d - 2 * t, 0.006), M_SOIL)
    lng = max(w, d)
    k = max(1, round(lng / 0.11))
    for i in range(k):  # shrubs along the long axis
        o = -lng / 2 + (i + 0.5) * lng / k + random.uniform(-0.01, 0.01)
        plant((cx + o, cy, z0 + h - 0.01) if w >= d else (cx, cy + o, z0 + h - 0.01), min(w, d, lng / k) * 0.55, 1400)


def lantern(cx, cy, z0):
    box((cx, cy, z0 + 0.006), (0.06, 0.06, 0.012), M_WOODD)
    box((cx, cy, z0 + 0.058), (0.04, 0.04, 0.086), M_LANT)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((cx + sx * 0.023, cy + sy * 0.023, z0 + 0.058), (0.007, 0.007, 0.092), M_WOODD)
    box((cx, cy, z0 + 0.108), (0.068, 0.068, 0.01), M_WOODD)

def pot(x, y, r, h, n, flowers=0):
    cyl((x, y, h / 2), r * 0.8, h, M_TERRA, r2=r, seg=24)
    cyl((x, y, h + 0.004), r * 1.08, 0.008, M_TERRA, seg=24)
    cyl((x, y, h + 0.006), r * 0.92, 0.006, M_SOIL, seg=24)
    plant((x, y, h), r * 1.15, n, flowers=flowers)


# ---- end of copy
# ---- copied from diorama_shop.py, lines 590-626; r2: wood saturation x0.8 (CLAD_HEX was #9E6A42, FASC_HEX #836144)
CLAD_HEX, FASC_HEX, ROOF_HEX, GREEN_HEX, GREENS_HEX = '#9E897A', '#83766A', '#58727A', '#1A4544', '#356152'  # r4: wood saturation down (r3 #9E7A5F / #836C58 rendered per-pixel sat 69; t1 at base sat x0.8, #9E816B / #837161, gave 63; target 55)  # t1: #23483A rendered olive (hue 97) under the warm sun, so the lit base is bluer at the same luma
M_GREEN = mat('green_panel', lin(GREEN_HEX), 0.5, bump=0.2, bscale=200, drift=0.06, dscale=6, fine=0.06, fscale=120, rvar=0.06)
M_GREENS = mat('green_panel_shade', lin(GREENS_HEX), 0.5, bump=0.2, bscale=200, drift=0.06, dscale=6, fine=0.06, fscale=120, rvar=0.06)
M_ROOFG = mat('roof_green', lin(ROOF_HEX), 0.45, drift=0.04, dscale=5, rvar=0.06, bevel=0.003)  # r2: greyed, +/-4% value
# generated coords stretch the noise along a board's long axis: that is the grain
M_CLAD = mat('clad', rand=shades(CLAD_HEX, 0.07), rough=0.55, bump=0.2, bscale=40, drift=0.3, dscale=4, fine=0.16,
             fscale=14, wood=True, bevel=0.004)
M_FASC = mat('fascia', lin(FASC_HEX), rough=0.55, bump=0.2, bscale=40, drift=0.3, dscale=4, fine=0.16, fscale=14, wood=True,
             bevel=0.004)  # darker board so the white lettering reads
# r4: the shaded right-hand slats get their own bases, value x1.4 (rendered L65 was a dark slab)
CLADS_HEX, FASCS_HEX = '#C29E83', '#A08A77'  # t1: base x1.4 (#DDB596 / #B79E88) rendered L114, x1.75; target L91, so base x1.225
M_CLADS = mat('clad_shade', rand=shades(CLADS_HEX, 0.07), rough=0.55, bump=0.2, bscale=40, drift=0.3, dscale=4, fine=0.16,
              fscale=14, wood=True, bevel=0.004)
M_FASCS = mat('fascia_shade', lin(FASCS_HEX), rough=0.55, bump=0.2, bscale=40, drift=0.3, dscale=4, fine=0.16, fscale=14, wood=True,
              bevel=0.004)
M_WOODO = mat('wood_out', lin('#B89676'), 0.5, bump=0.25, bscale=40, drift=0.16, dscale=7, wood=True, bevel=0.004)  # r4: outdoor furniture, M_WOOD at saturation x0.8 (interior wood unchanged: it sets the glow hue)
M_PLBOX = mat('planter_box', lin('#B3A596'), 0.7, bump=0.3, bscale=200, drift=0.06, dscale=12, bevel=0.005)  # r4: ground planter boxes, greige instead of salmon terracotta
M_FRAME = mat('frame', lin('#2A2E2C'), 0.4, bevel=0.002)
M_BRICK = mat('brick', rand=shades('#B5A08C', 0.09), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9, fine=0.12,
              pores=0.3, pscale=40, bevel=0.004)
M_STEEL = mat('steel', lin('#B9BCC0'), 0.3, metallic=1.0, bevel=0.0)
M_WHITE = mat('white', lin('#F4F1EA'), 0.4, bevel=0.002)
def glow(m, col, strength):
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value = col
    b.inputs['Emission Strength'].default_value = strength
    return m


EMB_HEX = '#005E3D'  # renders lighter in sun: lands in the #00704A family
M_EMB = glow(mat('emblem_green', lin(EMB_HEX), 0.6, bevel=0.0), lin(EMB_HEX), 0.3)      # reads in shade too
M_BAND = mat('band_green', lin('#1F4A3A'), 0.5, bump=0.2, bscale=200, drift=0.05, dscale=6, bevel=0.003)
M_LETTER = glow(mat('letter', lin('#F4F1EA'), 0.4, bevel=0.0), lin('#F4F1EA'), 1.5)
TREE_HEX, TRUNK_HEX = '#A0CBA6', '#6D6762'  # r4: base unchanged; the bigger crown shades the trunk (t1 at -15% value overshot: median L74)
M_TRUNK = mat('trunk', lin(TRUNK_HEX), 0.9, bump=0.9, bscale=70, drift=0.25, dscale=30, fine=0.1, fscale=200, bevel=0.0)
M_TREE = mat('tree_leaf', rand=shades(TREE_HEX, 0.14), rough=0.6, bevel=0.0, island=True, hue=0.015, transl=0.45)
M_DARK = mat('menu', lin('#2B2D2B'), 0.6, bevel=0.002)
M_PASTRY = mat('pastry', rand=[lin('#D9A45C'), lin('#C98A4A'), lin('#E6C08A')], rough=0.7, bevel=0.0)
M_PEND = emit('pendant', lin('#FFB45E'), 7.0)
CLOTH = {k: mat('cloth_' + k, lin(h), 0.85, bevel=0.0) for k, h in (
    ('apron', '#2F7D57'), ('cream', '#EFE6D2'), ('blue', '#9DBCE2'), ('sage', '#9DBB94'), ('white', '#F2EFEA'),
    ('blush', '#EBC3B4'), ('denim', '#7C93B4'), ('khaki', '#CDB995'), ('grey', '#9A9FA6'), ('shoe', '#5A4A40'),
    ('skin1', '#E2B594'), ('skin2', '#B98562'), ('skin3', '#8C5C3E'), ('skin4', '#F0CBAE'),
    ('hair1', '#2E2420'), ('hair2', '#6B4A30'), ('hair3', '#9A552E'), ('hair4', '#C9A46A'))}

# ---- end of copy
# ---- copied unchanged from diorama_shop.py, lines 628-634
def FR(y0):  # wall-space helpers: u along the wall, n outward from the face, z up
    return (lambda u, n, z: (u, y0 - n, z), lambda du, dn, dz: (du, dn, dz))


def SD(x1):
    return (lambda u, n, z: (x1 + n, u, z), lambda du, dn, dz: (dn, du, dz))

# ---- end of copy
# ================================================================ SAY HELLO (new): a small rounded post office / letter house
# Own massing: single storey on a rounded-rectangle plan (1.3 m corner radius), a low tiled cushion dome over a deep cream eave
# (not Studio's flat terrace, Travel's steep gable or Work's sawtooth). Own palette: soft sky-blue render, cream trim, ochre
# dome tiles, warm red accents (door, postbox). Story: ONE theme shape = a giant classic pillar postbox in the open front-left
# paving, a man posting a letter into it, a parcel-counter window glowing warm with a pigeonhole rack, a brass letter slot in
# the red door, a porthole on the shaded side, a bench with a woman reading a letter, cream planters.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import make_person, TOWN_SCALE
from signpill import make_sign
from pin import make_pin, link_pins
MU = TOWN_SCALE / 1.75                      # scene units per metre
BX0, BY0 = -0.80, -0.30                     # same anchor as My Studio, Travel and My Work
mx, my, mz = (lambda v: BX0 + v * MU), (lambda v: BY0 + v * MU), (lambda v: v * MU)
HX0, HX1, HY0, HY1 = 0.4, 6.6, 1.2, 5.4     # 6.2 x 4.2 m
RC, EH, EO = 1.3, 3.9, 0.32                 # plan corner radius, wall height, eave overhang
ZE0, ZE1 = EH - 0.06, EH + 0.16             # cream eave slab
RH, FTOP, NCO = 1.40, 0.16, 13              # r2: dome rise, plan scale at the crown (top ~1.0 x 0.75 m), tile courses
TOPZ = ZE1 + RH
GND, ZF = 0.008, 0.17
FRONT, SIDE = FR(my(HY0)), SD(mx(HX1))
DOOR = (1.85, 2.85, ZF, 2.35)               # u0, u1, z0, z1 (m) on the front
WIN = (3.35, 4.95, 0.95, 2.35)              # parcel counter window
PY_, PZ_, PR_ = 3.3, 2.05, 0.52             # side porthole: centre y, z, radius
DR, WD = 0.2, 0.34                          # door recess, window recess
PIN_LIFT = 1.85
SG = 1.12
SIGN_UNDER = 2.78

WALL_HEX, WALLS_HEX = '#5E9BE0', '#93B2D6'   # lit render / shade-face base (own shade target);  t2 #8DB6DA rendered (210,216,216) sat .02, shade #86A6C8 (88,112,130) L108 sat .32
ROOF_HEX, ROOFS_HEX = '#987A0E', '#C5AE8F'   # r5: kept (a wider blend to a greyer base fixed sat but doubled the row steps: max 25)   # r4: shade eave rows went khaki (sat .29) on #BCAFA2
     # r2 shade: #C9AE88 rendered sat .62 on the new dome
   # t5 #9A6A12 lit (235,168,108) hue 28 apricot; t4 #B88E2A lit (245,196,147): the sunlit slope bleaches; t3 #C48C3C lit (249,196,156) hue 26 peach; t2 #D29A3E: lit (252,204,166) bleached, shade slope (171,108,0) sat 1.0
RED_HEX, REDD_HEX, DOOR_HEX, REDS_HEX = '#A0221C', '#8A3A32', '#765254', '#B4655A'   # r2 door: r1 #9A4A42 (223,105,71) sat .68 competed with the postbox
   # t6 #9A4840: shade face (165,37,3) sat .98; t5 shade #C89088: shade L = lit L, no form; t4 #B0362E lit (248,122,102) salmon; t2 #C4372C shade face (205,36,0) sat 1.0
M_PLC = mat('plinth_course', lin('#CFC2B2'), 0.8, bump=0.2, bscale=160, drift=0.04, dscale=8, bevel=0.003)
M_TRIMW = mat('trim_cream', lin('#F2EADB'), 0.5, bevel=0.003)
M_PLBOXW = mat('planter_cream', lin('#E2D6C4'), 0.7, bump=0.3, bscale=200, drift=0.06, dscale=12, bevel=0.005)
M_RED = mat('postbox_red', lin(RED_HEX), 0.35, bump=0.05, bscale=300, drift=0.03, dscale=6, bevel=0.004)
M_REDD = mat('postbox_red_deep', lin(REDD_HEX), 0.45, bevel=0.003)
M_DOORR = mat('door_red', lin(DOOR_HEX), 0.45, bump=0.05, bscale=200, bevel=0.004)
M_SLIT = mat('slot_dark', lin('#3E2622'), 0.7, bevel=0.0)
M_KRAFT = mat('kraft', rand=[lin('#B88A58'), lin('#A97C4C'), lin('#C49A68')], rough=0.8, bump=0.2, bscale=300, bevel=0.003)
M_ROOF = mat('roof_tile', lin(ROOF_HEX), rough=0.7, bump=0.25, bscale=180, drift=0.05, dscale=8, bevel=0.0)   # r3: ONE tile tone (r2 random tone per course island = bullseye rings)


def shade_blend(m, lit_hex, shade_hex, lo=0.3, hi=0.85):
    """Faces turned to +X (the shaded side) blend to their own base by the normal (no step on the curves): own shade target."""
    N, L = m.node_tree.nodes, m.node_tree.links
    bc = next(n for n in N if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']
    src = bc.links[0].from_socket
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange')
    mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = lo, hi
    L.new(sep.outputs['X'], mr.inputs['Value'])
    mul = N.new('ShaderNodeMixRGB')
    mul.blend_type, mul.inputs['Fac'].default_value = 'MULTIPLY', 1.0
    L.new(src, mul.inputs['Color1'])
    mul.inputs['Color2'].default_value = tuple(s / l for s, l in zip(lin(shade_hex)[:3], lin(lit_hex)[:3])) + (1,)
    mix = N.new('ShaderNodeMixRGB')
    L.new(mr.outputs['Result'], mix.inputs['Fac'])
    L.new(src, mix.inputs['Color1'])
    L.new(mul.outputs['Color'], mix.inputs['Color2'])
    L.new(mix.outputs['Color'], bc)
    return m


M_WALL = shade_blend(mat('render_blue', lin(WALL_HEX), 0.85, bump=0.12, bscale=170, drift=0.035, dscale=5, fine=0.04, fscale=170, rvar=0.04),
                     WALL_HEX, WALLS_HEX)
shade_blend(M_ROOF, ROOF_HEX, ROOFS_HEX)


def shade_desat(m, sat, val, zlo, zhi, ramp=(0.1, 0.4)):   # r5: chroma only on the shade face (r4 sat .63 > lit .51); value x0.9 (desat lifts luma)
    N, L = m.node_tree.nodes, m.node_tree.links
    bc = next(n for n in N if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']
    src = bc.links[0].from_socket
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs['Vector'])
    up, dn = N.new('ShaderNodeMapRange'), N.new('ShaderNodeMapRange')
    pos = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], pos.inputs['Vector'])
    for r_, (a_, b_, c_, d_), o_ in ((up, (ramp[0], ramp[1], 0, 1), sep), (dn, (zlo, zhi, 0, 1), pos)):   # dn: none on the eave rows (already sat .44), full from zhi up
        r_.interpolation_type = 'SMOOTHSTEP'
        r_.inputs['From Min'].default_value, r_.inputs['From Max'].default_value, r_.inputs['To Min'].default_value, r_.inputs['To Max'].default_value = a_, b_, c_, d_
        L.new(o_.outputs['X' if o_ is sep else 'Z'], r_.inputs['Value'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(up.outputs['Result'], mul.inputs[0]); L.new(dn.outputs['Result'], mul.inputs[1])
    hsv = N.new('ShaderNodeHueSaturation')
    hsv.inputs['Saturation'].default_value, hsv.inputs['Value'].default_value = sat, val
    L.new(mul.outputs['Value'], hsv.inputs['Fac'])
    L.new(src, hsv.inputs['Color'])
    L.new(hsv.outputs['Color'], bc)




def tile_joints(m, cx, cy, n=72, width=0.10, k=0.84, phase=0.0, k_shade=None):
    """Radial tile joints on the dome: thin darker lines every 360/n degrees around the plan centre (reads close up only)."""
    N, L = m.node_tree.nodes, m.node_tree.links
    bc = next(nd for nd in N if nd.type == 'BSDF_PRINCIPLED').inputs['Base Color']
    src = bc.links[0].from_socket
    xyz = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], xyz.inputs['Vector'])
    dx, dy, at, fr = (N.new('ShaderNodeMath') for _ in range(4))
    dx.operation, dy.operation, at.operation, fr.operation = 'SUBTRACT', 'SUBTRACT', 'ARCTAN2', 'PINGPONG'
    L.new(xyz.outputs['X'], dx.inputs[0]); dx.inputs[1].default_value = cx
    L.new(xyz.outputs['Y'], dy.inputs[0]); dy.inputs[1].default_value = cy
    L.new(dy.outputs[0], at.inputs[0]); L.new(dx.outputs[0], at.inputs[1])
    sc_ = N.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = n / (2 * math.pi)
    L.new(at.outputs[0], sc_.inputs[0])
    ph = N.new('ShaderNodeMath'); ph.inputs[1].default_value = phase
    L.new(sc_.outputs[0], ph.inputs[0])
    L.new(ph.outputs[0], fr.inputs[0]); fr.inputs[1].default_value = 0.5     # 0 at each joint, 0.5 mid-tile
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.0, width
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = k, 1.0
    if k_shade is not None:   # r3: shallower joints on the +X shade face (r2 shade texture 11.6, lit 5.6)
        sx = N.new('ShaderNodeSeparateXYZ'); L.new(N.new('ShaderNodeNewGeometry').outputs['Normal'], sx.inputs['Vector'])
        km = N.new('ShaderNodeMapRange'); km.interpolation_type = 'SMOOTHSTEP'
        km.inputs['From Min'].default_value, km.inputs['From Max'].default_value = 0.05, 0.5
        km.inputs['To Min'].default_value, km.inputs['To Max'].default_value = k, k_shade
        L.new(sx.outputs['X'], km.inputs['Value']); L.new(km.outputs['Result'], mr.inputs['To Min'])
    L.new(fr.outputs[0], mr.inputs['Value'])
    mul = N.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
    L.new(src, mul.inputs[0]); L.new(mr.outputs['Result'], mul.inputs['Scale'])
    L.new(mul.outputs[0], bc)


M_ROOF2 = M_ROOF.copy()
tile_joints(M_ROOF, mx((HX0 + HX1) / 2), my((HY0 + HY1) / 2), n=96, width=0.18, k=0.56, k_shade=1.0)   # r2: joints read at 1200 (r1 lit tex 2.75)
tile_joints(M_ROOF2, mx((HX0 + HX1) / 2), my((HY0 + HY1) / 2), phase=0.5, n=96, width=0.18, k=0.56, k_shade=1.0)
shade_blend(M_RED, RED_HEX, REDS_HEX)
shade_blend(M_DOORR, DOOR_HEX, REDS_HEX)


def emit_only(name, col, strength):
    m = emit(name, col, strength)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (0, 0, 0, 1), 1.0
    return m


GLOW_COL, GLOW_E = (1.0, 0.58, 0.22, 1), 8.0   # t7 (1,.66,.3) at 5: glass 0.89x the lit wall, pale;  # t2 2.2: glass L144, 0.68x the wall
CGLOW_COL = (1.0, 0.66, 0.0, 1)   # r5: hue 41 lemon at .78   # r4: hue ~36 (r3 .7)   # r3: yellower (r2 .66: glass hue 28-34)
GLOWB_K, RACK_E = 0.21, 0.78   # r4: yellower + dimmer back wall; AgX frontier here: L198/s.49, L208/s.42, L212/s.38 (L>=210 + s>=.45 hits 0 px in the whole frame)   # r3
COUNTER_W = 3.2   # r2: counter only, warmer + yellower (r1 shared GLOW_COL: glass (232,183,146) hue 26 sat .37)
M_GLOWB = emit_only('counter_glow', CGLOW_COL, GLOW_E * GLOWB_K)   # r3: back wall dimmer (bleached to (254,234,196)), rack + letters self-lit instead (x1.5 bleached the back wall: AgX desaturates)
M_WOODL = mat('rack_maple', lin('#F2C060'), 0.6, bevel=0.002)   # r2: pale warm rack: dark wood pulled the pane to L 186
M_PAPER = mat('letter_paper', lin('#F6D070'), 0.7, bevel=0.0)   # r2: warm envelopes in the rack (cream read white in the glow)
for _m, _c, _e in ((M_WOODL, (1.0, 0.66, 0.1, 1), RACK_E), (M_PAPER, (1.0, 0.66, 0.12, 1), RACK_E * 0.8), (M_KRAFT, (1.0, 0.7, 0.25, 1), RACK_E * 0.7)):   # r3: rack read (194,135,6), too dark
    _b = next(n for n in _m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    _b.inputs['Emission Color'].default_value, _b.inputs['Emission Strength'].default_value = _c, _e
M_REVEAL = mat('win_reveal', lin('#4E5A66'), 0.8, bevel=0.0)   # r2: dark recess inside the cream frame
M_GLOWP = emit_only('porthole_glow', GLOW_COL, GLOW_E * 0.25)   # t3 at 2.9: bleached (239,226,206)
M_GLOWD = emit_only('door_glow', GLOW_COL, GLOW_E * 0.4)
next(n for n in M_GLASS.node_tree.nodes if n.type == 'MIX_SHADER').inputs['Fac'].default_value = 0.04


def rrect(x0, x1, y0, y1, r, seg=10):
    """Rounded rectangle outline (m), counter-clockwise from the front-right corner."""
    r = max(r, 0.02)
    P = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        P += [(cx + r * math.cos(R(a0 + 90 * k / seg)), cy + r * math.sin(R(a0 + 90 * k / seg))) for k in range(seg + 1)]
    return P


def smooth_by_angle(ob, deg=30):
    try:
        ob.data.set_sharp_from_angle(angle=R(deg))
    except AttributeError:
        for p in ob.data.polygons:
            p.use_smooth = abs(p.normal.z) < 0.5


def prism(name, pts, z0, z1, m):
    bm = bmesh.new()
    lo = [bm.verts.new((mx(x), my(y), mz(z0))) for x, y in pts]
    hi = [bm.verts.new((mx(x), my(y), mz(z1))) for x, y in pts]
    n = len(pts)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bm.faces.new(hi)
    bm.faces.new(list(reversed(lo)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(name, bm, m)
    smooth_by_angle(ob)
    return ob


def cutc(target, c, r, d, rot):
    cb = cyl(c, r, d, None, seg=48, name='cutter', rot=rot)
    cb.hide_render = True
    md = target.modifiers.new('cut', 'BOOLEAN')
    md.object, md.operation, md.solver = cb, 'DIFFERENCE', 'EXACT'


# ---------------------------------------------------------------- shell: rounded render walls, cream plinth and eave
walls = prism('walls', rrect(HX0, HX1, HY0, HY1, RC), 0, EH, M_WALL)
plinthb = prism('plinth_band', rrect(HX0 - 0.04, HX1 + 0.04, HY0 - 0.04, HY1 + 0.04, RC + 0.04), 0, 0.32, M_PLC)
eave = prism('eave', rrect(HX0 - EO, HX1 + EO, HY0 - EO, HY1 + EO, RC + EO), ZE0, ZE1, M_TRIMW)
SHELLS = [walls, plinthb]


# ---------------------------------------------------------------- dome: overlapping tile courses on ONE convex curve
# r2: rings SCALE toward the plan centre (r1 used a uniform inset: the ellipse went flat early = plateau + 3 terraces).
TH0 = R(18)
_B = RH / (1 - math.sin(TH0))
DCX, DCY = (HX0 + HX1) / 2, (HY0 + HY1) / 2
DAX, DAY, DR0 = (HX1 - HX0) / 2 + EO - 0.06, (HY1 - HY0) / 2 + EO - 0.06, RC + EO - 0.06
TH1 = math.acos(FTOP * math.cos(TH0))
LIP = 0.038   # r3: shade-face texture 11.6 -> ~8 (lips dominate there); r2: 2-3 px shadow lip under each row (r1 0.10 read as terraces)


_TH = [TH0 + i * (TH1 - TH0) / 400 for i in range(401)]   # r2: rows equal in slope length (equal-angle rows went wide + flat near the crown: bullseye)
_ARC = [0.0]
for _a0, _a1 in zip(_TH, _TH[1:]):
    _ARC.append(_ARC[-1] + math.hypot(DAY * (math.cos(_a1) - math.cos(_a0)) / math.cos(TH0), _B * (math.sin(_a1) - math.sin(_a0))))


def prof(t):   # (plan scale, rise) along a quarter-ellipse from 18 deg at the eave to the crown ring, t = share of slope length
    i = min(range(401), key=lambda j: abs(_ARC[j] - t * _ARC[-1]))
    th = _TH[i]
    return math.cos(th) / math.cos(TH0), _B * (math.sin(th) - math.sin(TH0))


for _m in (M_ROOF, M_ROOF2):   # r5 (after prof): eave rows keep their sat .44
    shade_desat(_m, 0.68, 0.9, mz(ZE1 + prof(0.1)[1]), mz(ZE1 + prof(0.22)[1]))


def ring(f, z, g=0.0):
    return [(mx(x), my(y), mz(z)) for x, y in rrect(DCX - DAX * f - g, DCX + DAX * f + g, DCY - DAY * f - g, DCY + DAY * f + g, DR0 * f + g)]


def build_dome():
    bm = bmesh.new()
    for k in range(NCO):
        f0, z0 = prof(k / NCO)
        f1, z1 = prof((k + 1) / NCO)
        lip = LIP * (0.5 if k <= 4 else 1.0) if k else 0.0   # r4: half lips on the 4 lowest rows (shade-side steps 12-16 L)
        rings = [ring(f0, ZE1 + z0 - lip * 0.9, lip), ring(f0, ZE1 + z0 + 0.012, lip * 0.55), ring(f1, ZE1 + z1 + 0.01)]
        V = [[bm.verts.new(p) for p in r_] for r_ in rings]
        n = len(V[0])
        for a_, b_ in zip(V, V[1:]):
            for i in range(n):
                bm.faces.new((a_[i], a_[(i + 1) % n], b_[(i + 1) % n], b_[i])).material_index = k % 2   # alternate rows: staggered joints
        if k == NCO - 1:
            bm.faces.new(V[-1]).material_index = k % 2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish('roof_dome', bm, M_ROOF)
    ob.data.materials.append(M_ROOF2)
    smooth_by_angle(ob, 40)
    zt = ZE1 + prof(1)[1]   # crown cap + brass finial
    cyl((mx(DCX), my(DCY), mz(zt + 0.03)), mz(0.42), mz(0.08), M_TRIMW, seg=40, name='roof_cap')
    cyl((mx(DCX), my(DCY), mz(zt + 0.11)), mz(0.08), mz(0.1), M_TRIMW, seg=20, name='roof_cap')
    bpy.ops.mesh.primitive_uv_sphere_add(radius=mz(0.1), location=(mx(DCX), my(DCY), mz(zt + 0.25)), segments=24, ring_count=12)
    fb = bpy.context.active_object
    fb.name = 'roof_finial'
    fb.data.materials.clear()
    fb.data.materials.append(M_BRASS)
    for p in fb.data.polygons:
        p.use_smooth = True
    return ob


dome = build_dome()


# ---------------------------------------------------------------- front: red door with brass letter slot
P, S = FRONT


def opening(u0, u1, z0, z1, depth):
    for t_ in SHELLS:
        cut(t_, P(mx((u0 + u1) / 2), mz((0.12 - depth) / 2), mz((z0 + z1) / 2)), S(mz(u1 - u0), mz(depth + 0.12), mz(z1 - z0)))


def surround(u0, u1, z0, z1, w=0.13, proud=0.05, sill=False):
    uc, zc = (u0 + u1) / 2, (z0 + z1) / 2
    for s_ in (-1, 1):
        box(P(mx(uc + s_ * ((u1 - u0) / 2 + w / 2)), mz(proud / 2), mz(zc + w / 2)), S(mz(w), mz(proud), mz(z1 - z0 + w)), M_TRIMW, name='surround')
    box(P(mx(uc), mz(proud / 2), mz(z1 + w / 2)), S(mz(u1 - u0 + 2 * w), mz(proud), mz(w)), M_TRIMW, name='surround')


du0, du1, dz0, dz1 = DOOR
duc = (du0 + du1) / 2
opening(du0, du1, dz0, dz1, DR)
box(P(mx(duc), -mz(DR - 0.03), mz((dz0 + dz1) / 2)), S(mz(du1 - du0), mz(0.06), mz(dz1 - dz0)), M_DOORR, name='door_leaf')
box(P(mx(duc), -mz(DR - 0.065), mz(1.85)), S(mz(0.52), mz(0.01), mz(0.62)), M_GLOWD, name='door_glow')      # vision pane
box(P(mx(duc), -mz(DR - 0.07), mz(1.85)), S(mz(0.52), mz(0.004), mz(0.62)), M_GLASS, name='glass_door')
for s_ in (-1, 1):   # cream glazing bars round the vision pane
    box(P(mx(duc + s_ * 0.29), -mz(DR - 0.07), mz(1.85)), S(mz(0.06), mz(0.02), mz(0.7)), M_TRIMW, name='door_bar')
    box(P(mx(duc), -mz(DR - 0.07), mz(1.85 + s_ * 0.34)), S(mz(0.64), mz(0.02), mz(0.06)), M_TRIMW, name='door_bar')
SLOT_Z = 1.08
box(P(mx(duc), -mz(DR - 0.075), mz(SLOT_Z)), S(mz(0.46), mz(0.03), mz(0.13)), M_BRASS, name='letter_slot')
box(P(mx(duc), -mz(DR - 0.095), mz(SLOT_Z - 0.005)), S(mz(0.36), mz(0.012), mz(0.04)), M_SLIT, name='letter_slit')
cyl(P(mx(du1 - 0.17), -mz(DR - 0.10), mz(1.0)), mz(0.05), mz(0.08), M_BRASS, seg=20, rot=(R(90), 0, 0), name='door_knob')
surround(du0, du1, dz0, dz1)
box((mx(duc), my(HY0 - 0.27), mz(0.085)), (mz(du1 - du0 + 0.5), mz(0.54), mz(0.17)), M_STEP, name='door_step')

# ---------------------------------------------------------------- front: parcel counter window (warm glow, pigeonholes, parcels)
wu0, wu1, wz0, wz1 = WIN
wuc = (wu0 + wu1) / 2
opening(wu0, wu1, wz0, wz1, WD)
box(P(mx(wuc), -mz(WD - 0.01), mz((wz0 + wz1) / 2)), S(mz(wu1 - wu0), mz(0.02), mz(wz1 - wz0)), M_GLOWB, name='counter_glow')
box(P(mx(wuc), -mz(WD / 2), mz(wz0 + 0.03)), S(mz(wu1 - wu0), mz(WD), mz(0.06)), M_WOODL, name='counter_top')
PH0, PH1, NCOL, NROW = wz0 + 0.62, wz1 - 0.06, 6, 3      # pigeonhole rack on the back wall (upper part)
for k in range(NCOL + 1):
    box(P(mx(wu0 + 0.05 + k * (wu1 - wu0 - 0.1) / NCOL), -mz(WD - 0.07), mz((PH0 + PH1) / 2)), S(mz(0.03), mz(0.1), mz(PH1 - PH0)), M_WOODL, name='pigeon_v')
for k in range(NROW + 1):
    box(P(mx(wuc), -mz(WD - 0.07), mz(PH0 + k * (PH1 - PH0) / NROW)), S(mz(wu1 - wu0 - 0.1), mz(0.1), mz(0.03)), M_WOODL, name='pigeon_h')
_rl = random.Random(4)
for k in range(NCOL):
    for j in range(NROW):
        if _rl.random() < 0.55:
            cw = (wu1 - wu0 - 0.1) / NCOL
            box(P(mx(wu0 + 0.05 + (k + 0.5) * cw + _rl.uniform(-0.03, 0.03)), -mz(WD - 0.06), mz(PH0 + j * (PH1 - PH0) / NROW + 0.1)),
                S(mz(cw * 0.6), mz(0.06), mz(0.14)), M_PAPER, name='letters')
for u_, w_, d_, h_ in ((wu0 + 0.3, 0.42, 0.2, 0.3), (wu0 + 0.62, 0.3, 0.18, 0.2), (wu0 + 0.6, 0.26, 0.16, 0.16)):   # parcels on the counter
    box(P(mx(u_), -mz(WD - 0.16), mz(wz0 + 0.06 + h_ / 2 + (0.2 if w_ == 0.26 else 0))), S(mz(w_), mz(d_), mz(h_)), M_KRAFT, name='parcel')
M_GLASSC = M_GLASS.copy()   # r2: counter pane reflects less sky (cool reflection cut the warm glass to sat .29 at 300)
next(n for n in M_GLASSC.node_tree.nodes if n.type == 'MIX_SHADER').inputs['Fac'].default_value = 0.015
next(n for n in M_GLASSC.node_tree.nodes if n.type == 'MIX_RGB').inputs['Color1'].default_value = (1.0, 0.92, 0.0, 1)   # r4 less blue (r3 .88/.36 sat .40);  r3 deeper yellow (r2 .96/.66)  # yellow-tinted pane: cuts blue, not light
box(P(mx(wuc), -mz(0.03), mz((wz0 + wz1) / 2)), S(mz(wu1 - wu0), mz(0.004), mz(wz1 - wz0)), M_GLASSC, name='glass_win')
glint(FRONT, mx(wuc), mz((wz0 + wz1) / 2), mz(wu1 - wu0) / 2, mz(wz1 - wz0) * 0.6, bw=0.012)   # r2: thinner streak (0.03 whitened the warm pane)
box(P(mx(wuc), mz(0.0), mz((wz0 + wz1) / 2)), S(mz(0.07), mz(0.06), mz(wz1 - wz0)), M_TRIMW, name='win_mullion')
RVW = 0.09   # r2: ~5 px dark reveal ring just inside the opening, in front of the glass
for s_ in (-1, 1):
    box(P(mx(wuc + s_ * ((wu1 - wu0) / 2 - RVW / 2)), -mz(0.01), mz((wz0 + wz1) / 2)), S(mz(RVW), mz(0.03), mz(wz1 - wz0)), M_REVEAL, name='win_reveal')
    box(P(mx(wuc), -mz(0.01), mz((wz0 + wz1) / 2 + s_ * ((wz1 - wz0) / 2 - RVW / 2))), S(mz(wu1 - wu0), mz(0.03), mz(RVW)), M_REVEAL, name='win_reveal')
surround(wu0, wu1, wz0, wz1)
_l = bpy.data.lights.new('counter_lamp', 'POINT')   # r2: warm light on the pale rack + counter (lit diffuse keeps its colour; brighter glow only bleached)
_l.energy, _l.color, _l.shadow_soft_size = COUNTER_W * 1.3, (1.0, 0.64, 0.08), 0.05   # r4 brighter + yellower
_o = bpy.data.objects.new('counter_lamp', _l)
_o.location = P(mx(wuc), -mz(0.12), mz(wz1 - 0.12))
sc.collection.objects.link(_o)
box(P(mx(wuc), mz(0.12), mz(wz0 - 0.035)), S(mz(wu1 - wu0 + 0.36), mz(0.3), mz(0.07)), M_TRIMW, name='counter_ledge')
for s_ in (-1, 1):
    box(P(mx(wuc + s_ * 0.55), mz(0.2), mz(wz0 - 0.2)), S(mz(0.06), mz(0.06), mz(0.26)), M_TRIMW, name='ledge_bracket')

# ---------------------------------------------------------------- side (+X, shade): round porthole with a cream ring and cross bars
PSx = mx(HX1)
cutc(walls, (PSx, my(PY_), mz(PZ_)), mz(PR_), mz(0.5), (0, R(90), 0))
cyl((PSx - mz(0.22), my(PY_), mz(PZ_)), mz(PR_), mz(0.02), M_GLOWP, seg=48, rot=(0, R(90), 0), name='porthole_glow')
cyl((PSx - mz(0.03), my(PY_), mz(PZ_)), mz(PR_), mz(0.004), M_GLASS, seg=48, rot=(0, R(90), 0), name='glass_port')
bpy.ops.mesh.primitive_torus_add(major_radius=mz(PR_ + 0.06), minor_radius=mz(0.08), major_segments=48, minor_segments=12,
                                 location=(PSx + mz(0.02), my(PY_), mz(PZ_)), rotation=(0, R(90), 0))
_t = bpy.context.active_object
_t.name = 'porthole_ring'
_t.data.materials.clear()
_t.data.materials.append(M_TRIMW)
for p in _t.data.polygons:
    p.use_smooth = True
box((PSx - mz(0.02), my(PY_), mz(PZ_)), (mz(0.03), mz(0.05), mz(2 * PR_)), M_TRIMW, name='port_bar')
box((PSx - mz(0.02), my(PY_), mz(PZ_)), (mz(0.03), mz(2 * PR_), mz(0.05)), M_TRIMW, name='port_bar')

# ---------------------------------------------------------------- outside: neutral paving (copied recipe from diorama_work.py)
NB, CELL = 46, 0.046


def in_rr(x, y, x0, x1, y0, y1, r):
    dx, dy = max(x0 + r - x, 0, x - (x1 - r)), max(y0 + r - y, 0, y - (y1 - r))
    return x0 < x < x1 and y0 < y < y1 and dx * dx + dy * dy < r * r


def infield(i, j):
    if not (0 <= i < NB and 0 <= j < NB):
        return False
    x, y = ((i + 0.5 - NB / 2) * CELL - BX0) / MU, ((j + 0.5 - NB / 2) * CELL - BY0) / MU
    return not (in_rr(x, y, HX0 - 0.1, HX1 + 0.1, HY0 - 0.1, HY1 + 0.1, RC + 0.1) or (du0 - 0.3 < x < du1 + 0.3 and HY0 - 0.6 < y < HY0))


M_BRICK = mat('brick_hello', rand=shades('#C1C1C0', 0.03), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9, fine=0.12,
              pores=0.3, pscale=40, bevel=0.004)   # Travel r5 paving: shared street neutral (228,215,203)
box((0, 0, 0.0015), (NB * CELL + 0.006, NB * CELL + 0.006, 0.003), M_JOINT, name='joints')
for i in range(NB):
    for j in range(NB):
        if not infield(i, j):
            continue
        r = (i - j) % 4
        di, dj = {0: (1, 0), 1: (-1, 0), 2: (0, -1), 3: (0, 1)}[r]
        pair = infield(i + di, j + dj)
        if pair and r in (1, 3):
            continue
        ci, cj = (i + di / 2, j + dj / 2) if pair else (i, j)
        sx, sy = (2 if pair and di else 1), (2 if pair and dj else 1)
        h = 0.008 + random.uniform(-0.0015, 0.0)
        box(((ci + 0.5 - NB / 2) * CELL, (cj + 0.5 - NB / 2) * CELL, h / 2), (sx * CELL - 0.004, sy * CELL - 0.004, h),
            M_BRICK, rot=(0, 0, random.uniform(-0.012, 0.012)), name='brick')

GROUPS = {}


def grouped(name, fn):
    o0 = set(sc.objects)
    fn()
    GROUPS[name] = set(sc.objects) - o0


# ---------------------------------------------------------------- planters (copied planter_strip from diorama_work.py) + round pots
def planter_strip(x0, x1, y0, y1, h=0.4):
    cx, cy, w, d = mx((x0 + x1) / 2), my((y0 + y1) / 2), mz(x1 - x0), mz(y1 - y0)
    t = mz(0.06)
    for s_ in (-1, 1):
        box((cx, cy + s_ * (d / 2 - t / 2), mz(h / 2)), (w, t, mz(h)), M_PLBOXW, name='planter')
        box((cx + s_ * (w / 2 - t / 2), cy, mz(h / 2)), (t, d - 2 * t, mz(h)), M_PLBOXW, name='planter')
    box((cx, cy, mz(h - 0.06)), (w - 2 * t, d - 2 * t, mz(0.02)), M_SOIL, name='planter_soil')
    lng = max(w, d)
    k = max(1, round(lng / 0.085))
    for i in range(k):
        o = -lng / 2 + (i + 0.5) * lng / k + random.uniform(-0.008, 0.008)
        plant((cx + o, cy, mz(h - 0.05)) if w >= d else (cx, cy + o, mz(h - 0.05)), min(w, d) * random.uniform(0.62, 0.78), 900)


def round_pot(x, y, r, h, pr):
    cyl((mx(x), my(y), mz(h / 2)), mz(r * 0.86), mz(h), M_PLBOXW, seg=32, r2=mz(r))
    cyl((mx(x), my(y), mz(h + 0.02)), mz(r * 1.06), mz(0.05), M_PLBOXW, seg=32)
    cyl((mx(x), my(y), mz(h + 0.035)), mz(r * 0.92), mz(0.02), M_SOIL, seg=32)
    plant((mx(x), my(y), mz(h)), mz(pr), 1500)


grouped('planterW', lambda: planter_strip(wu0 - 0.05, wu1 + 0.05, HY0 - 0.52, HY0 - 0.06, h=0.36))
grouped('planterS', lambda: planter_strip(HX1 + 0.06, HX1 + 0.5, 2.1, 4.5, h=0.38))
POT1 = (1.35, 0.72)
# r4: front tip = ONE group: a low planter along the front edge + three stepped pots (tall back, small front), gaps <=10 px (r3 pair stood alone: band 60% plain)
FPOTS = [((-0.2, -2.6), 0.3, 0.75, 0.36), ((-0.8, -2.7), 0.27, 0.52, 0.32), ((-0.6, -3.3), 0.22, 0.34, 0.27)]   # r5: group mirrored + moved to the lantern corner (r4 at the front tip: 149 px from any prop)
grouped('pots', lambda: round_pot(POT1[0], POT1[1], 0.3, 0.55, 0.36))
grouped('fpots', lambda: ([round_pot(x, y, r, h, pr) for (x, y), r, h, pr in FPOTS], planter_strip(-0.2, 1.55, -3.55, -3.15, h=0.3)))

# ---------------------------------------------------------------- theme shape: a giant classic pillar postbox (front-left paving)
PBX, PBY, PBR = 1.45, -1.55, 0.46
PB_H, PB_DH = 1.43, 0.27                      # r2: body top, dome rise: 2.0 m in all (r1 2.54 m = 1.56x the man, toy-scale)
POSTER = (PBX + 1.12 * math.cos(R(-5)), PBY + 1.12 * math.sin(R(-5)))   # r2: slot turned 30 deg toward the camera (r1 at 25 deg: edge-on)   # t2: (1.0, 0.1) overlapped the box by 4 px; profile-ish, 25 deg off the screen axis
SLOT_A = math.atan2(POSTER[1] - PBY, POSTER[0] - PBX)   # the slot faces him
SLOT_PZ = 1.09   # r3: at the hand height of the reaching arm (r2 1.29 = shoulder: hand read as scratching his head)
ARM_A = 'table'


def build_postbox():
    c = lambda z: (mx(PBX), my(PBY), mz(z))
    cyl(c(0.07), mz(PBR + 0.08), mz(0.14), M_REDD, seg=48, name='pb_base')
    cyl(c(0.17), mz(PBR + 0.03), mz(0.06), M_RED, seg=48, name='pb_foot')
    cyl(c((0.2 + PB_H) / 2), mz(PBR), mz(PB_H - 0.2), M_RED, seg=48, name='pb_body')
    cyl(c(PB_H + 0.05), mz(PBR + 0.06), mz(0.1), M_RED, seg=48, name='pb_rim')
    cyl(c(PB_H + 0.12), mz(PBR + 0.02), mz(0.05), M_REDD, seg=48, name='pb_rim2')
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=16, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context='VERTS')
    ob = finish('pb_dome', bm, M_RED, loc=c(PB_H + 0.145), smooth=10 ** 6)
    ob.scale = (mz(PBR + 0.03), mz(PBR + 0.03), mz(PB_DH))
    cyl(c(PB_H + 0.145 + PB_DH + 0.02), mz(0.07), mz(0.08), M_REDD, seg=24, name='pb_knob')
    ca, sa = math.cos(SLOT_A), math.sin(SLOT_A)
    f = lambda d, z: (mx(PBX + ca * d), my(PBY + sa * d), mz(z))
    rot = (0, 0, SLOT_A + R(90))
    box(f(PBR + 0.035, SLOT_PZ + 0.07), (mz(0.5), mz(0.12), mz(0.07)), M_RED, rot=rot, name='pb_hood')       # hood over the slot
    box(f(PBR - 0.005, SLOT_PZ), (mz(0.42), mz(0.06), mz(0.07)), M_SLIT, rot=rot, name='pb_slot')
    box(f(PBR + 0.005, SLOT_PZ - 0.62), (mz(0.32), mz(0.04), mz(0.24)), M_TRIMW, rot=rot, name='pb_plate')    # collection plate
    for dz_ in (0.40, 0.92):   # two raised bands on the body
        cyl(c(dz_), mz(PBR + 0.015), mz(0.05), M_RED, seg=48, name='pb_band')


grouped('postbox', build_postbox)

# ---------------------------------------------------------------- r4: street tree = copy of diorama_work.py r5 open_tree (passed at 0.6-0.7 cover)
TRX, TRY = 8.22, 2.80   # trunk base (m), kept from r3: front-right paving
TREE_A0, TREE_DA = R(40), R(30)   # r4: branches fan +X..+Y (screen right): the wall/roof sit screen-left, the plate edge at +X
LEAF_N = (300, 400)
PXU = 1200 / OSC   # px per scene unit at 1200
TREE_TR = (0.12, 0.105, 0.1)   # r4: trunk radius base / 1 m / fork, 12-16 px at y 700-760 (Work 0.09/0.075/0.065 read 5-9 px here)


def _near_port(sx, sy, pad=0.3):   # leaf centre within the porthole rim + ~8 px + a leaf length (screen, metres on the wall)
    b0 = Vector((mx(TRX), my(TRY), mz(0.13)))
    rt = Vector((0, 0, 1)).cross(VIEW).normalized(); up = VIEW.cross(rt)
    sp = lambda w: (PXU * w.dot(rt), -PXU * w.dot(up))
    cx, cy = sp(Vector((mx(HX1), my(PY_), mz(PZ_))) - b0)
    (ux, uy), (vx, vy) = sp(Vector((0, mz(1), 0))), sp(Vector((0, 0, mz(1))))
    dx, dy = sx - 890 - cx, sy - 855 - cy
    det = ux * vy - uy * vx
    a, b = (dx * vy - dy * vx) / det, (ux * dy - uy * dx) / det
    return a * a + b * b < (PR_ + pad) ** 2


def open_tree(cx, cy, z0, seed=7):
    """Copied from diorama_work.py r5 open_tree: forked trunk, visible branches, irregular leaf clusters along the twig ends."""
    rng = random.Random(seed)
    base = Vector((mx(cx), my(cy), mz(z0)))
    fork = base + Vector((0, mz(0.65), mz(2.3)))   # r4: lean toward +Y (screen right), away from the wall
    st, tips = [[(base, mz(TREE_TR[0])), (base + Vector((0, mz(0.12), mz(1.0))), mz(TREE_TR[1])), (fork, mz(TREE_TR[2]))]], []
    for k in range(4):
        a = TREE_A0 + k * TREE_DA + rng.uniform(-0.2, 0.2)
        d = Vector((math.cos(a), math.sin(a), 0))
        p1 = fork + d * mz(rng.uniform(0.4, 0.6)) + Vector((0, 0, mz(rng.uniform(0.7, 1.1))))   # r4: wider crown (Work 0.3-0.5)
        st.append([(fork, mz(0.06)), (p1, mz(0.04))])
        for j in range(3):
            b = a + rng.uniform(-0.6, 0.6)
            e = Vector((math.cos(b), math.sin(b), 0))
            p2 = p1 + e * mz(rng.uniform(0.25, 0.5)) + Vector((0, 0, mz(rng.uniform(0.3, 0.9))))
            st.append([(p1, mz(0.025)), (p2, mz(0.012))])
            tips.append((p1, p2))
    lo = fork + Vector((mz(0.75), mz(-0.3), mz(0.02)))   # r5: one lower cluster to the camera/right side (r4 crown bottom y 697 on a 158 px bare stem)
    st.append([(fork - Vector((0, mz(0.1), mz(0.35))), mz(0.045)), (lo, mz(0.025))])
    tips += [(lo + Vector((mz(-0.1), mz(0.15), mz(0.5))), lo), (lo + Vector((mz(0.15), mz(-0.1), mz(0.45))), lo + Vector((mz(-0.15), mz(0.05), 0)))]   # rises into the main crown: one mass, not a second ball
    tube('tree_branch', st, M_TRUNK)
    xf, base0 = [], Vector((mx(cx), my(cy), mz(0.13)))   # base0 projects to the trunk_base px (890, 855) at 1200
    _RT = Vector((0, 0, 1)).cross(VIEW).normalized()
    _UP = VIEW.cross(_RT)
    for p1, p2 in tips:   # Work r5: 4-5 bigger uneven clumps per twig: ~65% cover, gaps still show branches
        for _ in range(rng.randint(6, 7)):   # r4: lerp from 0.0 also fills the crown core round each limb (0.41 fill)
            c = p1.lerp(p2, rng.uniform(0.0, 1.1)) + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.6))) * mz(0.16)
            rr = mz(rng.uniform(0.2, 0.3))
            for _ in range(rng.randint(LEAF_N[0], LEAF_N[1])):   # r4: denser, solid clumps (Work 80-130 read 0.35 fill here)
                g = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.7)))
                q = c + g * rr * 0.7
                v = q - base0
                sx, sy = 890 + PXU * v.dot(_RT), 855 - PXU * v.dot(_UP)
                if g.length > 2.6 or _near_port(sx, sy) or max(abs(q.x), abs(q.y)) > 1.06 or (sx < 922 and sy < 614):   # r5: + gauss tails (stray bits) + porthole clearance
                    continue   # shortcut: leaves past the plate edge or over the roof/eave on screen (x<905, y<600 at 1200) are dropped, not regrown
                d = (q - c).normalized() if (q - c).length > 1e-6 else Vector((0, 0, 1))
                xf.append(Matrix.Translation(q) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Y') @ Matrix.Scale(rng.uniform(0.9, 1.35), 4))
    merged('tree_leaves', LEAF[0], LEAF[1], xf, M_LEAF)
    cyl((mx(cx), my(cy), mz(0.06)), mz(0.42), mz(0.12), M_PLBOXW, seg=32, name='tree_ring')   # r3 low cream tree ring in the paving
    cyl((mx(cx), my(cy), mz(0.125)), mz(0.36), mz(0.01), M_SOIL, seg=32, name='tree_soil')


_rs = random.getstate()   # keep the people's random draws as in r1
grouped('tree', lambda: open_tree(TRX, TRY, 0.12))
random.setstate(_rs)

# ---------------------------------------------------------------- r2: one street lantern in the front paving, warm pool (Work r5 recipe)
LNX, LNY, LNZ = PBX - 0.76, PBY - 0.76, 2.35   # r3: post ~40 px left of the postbox body (one posting group); r2 stood alone mid-paving
LAMP_GLASS, LAMP_E = '#FFA000', 1.2   # Work r5 #FFB000 at 1.5 rendered (255,225,193) sat .24 here
M_LANTD = mat('lantern_dark', lin('#2E2A26'), 0.4, metallic=0.6, bevel=0.002)
M_LAMP = emit_only('street_lamp', lin(LAMP_GLASS), LAMP_E)   # black base: the sunlit diffuse washed the amber out


def build_lantern():
    c = lambda z: (mx(LNX), my(LNY), mz(z))
    cyl(c(0.06), mz(0.16), mz(0.12), M_LANTD, seg=24, name='lamp_foot')
    cyl(c((0.12 + LNZ - 0.2) / 2), mz(0.05), mz(LNZ - 0.32), M_LANTD, seg=16, name='lamp_post')
    box(c(LNZ - 0.19), (mz(0.2), mz(0.2), mz(0.04)), M_LANTD, name='lamp_base')
    box(c(LNZ), (mz(0.16), mz(0.16), mz(0.34)), M_LAMP, name='lamp_glow')
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            box((mx(LNX + sx_ * 0.08), my(LNY + sy_ * 0.08), mz(LNZ)), (mz(0.022), mz(0.022), mz(0.36)), M_LANTD, name='lamp_bar')
    box(c(LNZ + 0.2), (mz(0.24), mz(0.24), mz(0.05)), M_LANTD, name='lamp_cap')
    box(c(LNZ + 0.25), (mz(0.1), mz(0.1), mz(0.05)), M_LANTD, name='lamp_cap')


grouped('lantern', build_lantern)
_l = bpy.data.lights.new('lamp_pool', 'SPOT')
_l.energy, _l.color, _l.shadow_soft_size, _l.spot_size, _l.spot_blend = 44.0, (1.0, 0.77, 0.42), 0.02, R(48), 1.0   # r4: yellower (r3 (1,.6,.2): pool hue 26, redder than the lamp)
_l.use_shadow = False   # r5: 44 W, 48 deg cone + tint (1,.68,.34): centre L241 sat .13 (t: 15 W read -9 L)  # r4: the post shadowed the pool centre into a hot ring round the base; no shadow = brightest at the centre
_o = bpy.data.objects.new('lamp_pool', _l)
_o.location = (mx(LNX), my(LNY), mz(LNZ - 0.25))
_o.rotation_euler = (0, 0, 0)   # straight down
sc.collection.objects.link(_o)


def warm_pool(m, cx, cy, r0, r1, tint):   # copied from diorama_work.py r4: warm the paving colour itself under the pool
    N, L = m.node_tree.nodes, m.node_tree.links
    bc = next(n for n in N if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']
    src = bc.links[0].from_socket
    d = N.new('ShaderNodeVectorMath')
    d.operation, d.inputs[1].default_value = 'DISTANCE', (cx, cy, 0)
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], d.inputs[0])
    mr = N.new('ShaderNodeMapRange')
    mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = r0, r1, 1.0, 0.0
    L.new(d.outputs['Value'], mr.inputs['Value'])
    mix = N.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    L.new(mr.outputs['Result'], mix.inputs['Fac'])
    L.new(src, mix.inputs['Color1'])
    mix.inputs['Color2'].default_value = tint
    L.new(mix.outputs['Color'], bc)


warm_pool(M_BRICK, mx(LNX), my(LNY), mz(0.0), mz(0.95), (1.0, 0.68, 0.34, 1))   # r4: amber from the centre, smooth falloff; a MIX to bright amber bleached to sat .11 under AgX (r3 tint 1/.46/0 from 0.35 m: sat .60 ring)   # r3: ~80x40 px pool (r2 0.2-0.9 m, tint .8/.38: sat .22)

# ---------------------------------------------------------------- bench + a woman reading a letter on it
BNX, BNY = 7.6, 1.66   # r3: front-left of the leaning tree, seat edge ~40 px from the trunk base; r2 8.05, 3.65


def build_bench():   # copied from diorama_work.py (Travel r5 bench), red legs
    for k in range(3):
        box((mx(BNX), my(BNY - 0.155 + k * 0.155), mz(0.43)), (mz(1.5), mz(0.13), mz(0.04)), M_TRIMW, name='bench_slat')
    for sx_ in (-0.62, 0.62):
        box((mx(BNX + sx_), my(BNY), mz(0.205)), (mz(0.05), mz(0.44), mz(0.41)), M_REDD, name='bench_leg')


grouped('bench', build_bench)
_r = random.getstate()
grouped('personF', lambda: make_person('F', (mx(BNX - 0.25), my(BNY + 0.02), GND), 0, TOWN_SCALE, seat_h=mz(0.45), prop_col='#F2EADB'))
POSTER_HEAD = math.degrees(SLOT_A + math.pi) + 90   # heading 0 faces -Y: facing angle + 90
grouped('personA', lambda: make_person('A', (mx(POSTER[0]), my(POSTER[1]), GND), POSTER_HEAD, TOWN_SCALE, pose='stand',
                                       arms=(ARM_A, 'hang'), prop=None))   # r3: the camera-side (left) arm posts; r2 used the far arm
random.setstate(_r)
bpy.context.view_layer.update()
_hand = max((o for o in GROUPS['personA'] if o.name.startswith('A.hand')), key=lambda o: (o.matrix_world @ Vector(o.bound_box[6])).z)
_hc = sum((_hand.matrix_world @ Vector(c) for c in _hand.bound_box), Vector()) / 8
_ca, _sa = math.cos(SLOT_A), math.sin(SLOT_A)
# r3: envelope half inside the slot, tilted up 15 deg; the man is slid (not turned) so his hand holds its outer end
ENV = box((mx(PBX + _ca * (PBR + 0.10)), my(PBY + _sa * (PBR + 0.10)), mz(SLOT_PZ + 0.0)), (mz(0.36), mz(0.28), mz(0.03)), M_TRIMW,
          rot=(R(-25), 0, SLOT_A + R(90)), name='envelope')   # r4: slid out past the flap + tilted to the camera (r3 0.03 out: a white sliver)
_dl = Vector((mx(PBX + _ca * (PBR + 0.27)), my(PBY + _sa * (PBR + 0.27)), _hc.z)) - _hc
_dl.z = 0
for o in GROUPS['personA']:
    if o.parent is None or o.parent not in GROUPS['personA']:
        o.location += _dl
bpy.context.view_layer.update()
_ft = sum((o.matrix_world.translation for o in GROUPS['personA'] if o.parent is None), Vector()) / max(1, len([o for o in GROUPS['personA'] if o.parent is None]))
print('POSTER hand z %.3f m | slot z %.2f m | man root %.2f m from the box axis' % (_hc.z / MU, SLOT_PZ, math.hypot(_ft.x - mx(PBX), _ft.y - my(PBY)) / MU))
GROUPS['personA'].add(ENV)

X1, Y0, DOORU = mx(HX1), my(HY0), mx(duc)

# ---- copied from diorama_studio.py (world, lights, camera), lantern pool removed
WORLD, SUN, FILL, SPILL = 0.13, 7.3, 1.3, 1.0
DECK_K = 0.1  # r5: deck by the slider was bleached
DOOR_K = 0.3  # r3: was 0.6; the pier side by the door rendered 78% saturated
w = bpy.data.worlds.new('sky')
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = lin('#D8DADF')  # slightly cool-neutral ambient fill
bg.inputs['Strength'].default_value = WORLD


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

SUN_AZ = R(-137)  # +X wall and deck in shade, front wall lit, and the sun clears the low front eave to reach the tree crown
light('SUN', (12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65), SUN, (1.0, 0.80, 0.60), R(18), k=4300)  # big soft warm key
# near-overhead neutral fill (a sun: no falloff, flat backdrop): lifts the floor shadow more than the shaded wall
# r4: warmer, was (1.0, 0.94, 0.86) at FILL: the floor shadow shows the backdrop's own blue base under this light
# (sat 25-27%). Neither removing the pier strip nor a neutral shade fill moved it (t1 25.4, t2 24.6). Energy +4.5% holds luma.
light('SUN', (1.5, -1.5, 7.5), FILL * 1.045, (1.0, 0.89, 0.75), R(60))  # warm-neutral: keeps the shadow on the cool backdrop from going blue

light('AREA', (X1 + 0.04, 0.22, 0.30), SPILL * DECK_K, (1.0, 0.55, 0.25), 0.3, target=(X1 + 0.11, 0.22, 0.0), k=3000, spread=R(110))
light('AREA', (DOORU, Y0 - 0.05, 0.46), SPILL * DOOR_K, (1.0, 0.55, 0.25), 0.3, target=(DOORU, Y0 - 0.14, 0.0), k=3000, spread=R(110))

# r2 shade fill: a wide, low, far, cool panel on the shaded (+X) side. Nearly horizontal light: it lifts the +X faces
# (dark green wall, sign side) and barely touches the floor or the sunlit front; 8 wide = no visible second shadow.
SHADE_K = 0.15 * 0.84  # r2: x0.84 (user_05 lit / shade 1.67)  # NIKE: local shade fill cut again for an all-white building (white lit / shaded: t1 at 0.45 1.25, t2 at 0.30 1.29; user_05 1.7)  # r2: this fill was made for the shop's dark green; it flattened white walls (lit/shaded 1.09, want 1.3)
SHADE_COL = (0.85, 0.93, 1.0)  # r2: cool (user_05 shade wall hue 213)  # r4: neutral, was (0.80, 0.90, 1.0): shadow sat -0.8 pt only, green wall L51 -> 55
SHADE_W = 620.0 * SHADE_K  # t1: 1500 -> green wall L93, shaded wood 138, p5 87 (flat); t2: 480 -> 50 / 89 / 65; t3: 560 -> 54 / 93 / 66
_l = bpy.data.lights.new('shade_fill', 'AREA')
_l.shape, _l.size, _l.size_y, _l.energy, _l.color = 'RECTANGLE', 8.0, 1.4, SHADE_W, SHADE_COL
_o = bpy.data.objects.new('shade_fill', _l)
_o.location = (X1 + 12, 1.0, 0.75)
_o.rotation_euler = (Vector((X1, 1.0, 0.45)) - Vector(_o.location)).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(_o)

# ---------------------------------------------------------------- camera (orthographic, isometric-style)
cd = bpy.data.cameras.new('cam')
cd.type, cd.ortho_scale, cd.clip_end = 'ORTHO', OSC, 100
cd.shift_y = SHY + 0.002   # Hello: equal top/bottom margins (geometry check: 104 / 80 px at +0.012)
cam = bpy.data.objects.new('cam', cd)
tgt = Vector((0, 0, 0.5))
cam.location = tgt + VIEW * 14
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
# ---- end of copy

# ---------------------------------------------------------------- name sign + map pin (after the camera: the pin faces it)
# Sign on the sunlit front over door + counter window: warm theme (coral ring + dot) on the sky-blue render; pin 'lilac' (4th colour).
import signpill
SIGNU = (du0 + wu1) / 2
SIGN = make_sign('Say Hello', (mx(SIGNU), my(HY0), 0.0), 0, TOWN_SCALE * SG, mount='fascia', theme='coral', badge=False,   # no dot: 'Say Hello' with a dot needs 3.24 m vs 3.18
                 door_top=SIGN_UNDER / SG - 0.30, facade_w=(HX1 - HX0) / SG, roof_z=EH / SG)
PINX, PINY = (HX0 + HX1) / 2, (HY0 + HY1) / 2
PIN = make_pin((mx(PINX), my(PINY), mz(TOPZ + 0.12 + PIN_LIFT)), cm.theme('lilac'), TOWN_SCALE, hover=0.75, blob=False)
for _n in bpy.data.objects[PIN['halo']].data.materials[0].node_tree.nodes:   # Travel r2: warm, faint halo
    if _n.type == 'EMISSION':
        _n.inputs['Color'].default_value = lin('#78543C')
    if _n.type == 'MATH':
        _n.inputs[1].default_value = 0.36 * 0.09 / 0.12
link_pins(sc)
_sw, _sc = SIGN['size_m'][0], SIGN['center_m']
print('SIGN fits %s need %.2f limit %.2f | pill %.2f x %.2f m | underside %.2f top %.2f | opening heads %.2f | wall top %.2f' % (
    SIGN['fits'], SIGN['need_m'], SIGN['limit_m'], _sw, SIGN['size_m'][1], _sc - SIGN['size_m'][1] / 2, _sc + SIGN['size_m'][1] / 2, dz1, EH))

cm.finish(sc, 'say_hello')  # city mode: save the place and quit (no-op otherwise)

# ---------------------------------------------------------------- self-check + sample polygons
bpy.context.view_layer.update()
_solid = [o for o in sc.objects if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render and o.name != 'floor'
          and not o.name.startswith(('glint', 'cutter')) and not o.get('pin_part')]
off = [(o.name, round(max(max(abs((o.matrix_world @ Vector(c)).x), abs((o.matrix_world @ Vector(c)).y)) for c in o.bound_box), 3)) for o in _solid]
off = [t for t in off if t[1] > 1.1005]
assert not off, "parts hang off the plate: %s" % off[:6]


def _px(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [v.x * RES, (1 - v.y) * RES]


def _q(side, u0, u1, z0, z1, n=0.0):
    P = side[0]
    f = mx if side is FRONT else my
    return [_px(P(f(u), n, mz(z))) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]


def _g(x0, x1, y0, y1, z):
    return [_px((mx(x), my(y), z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def _pts(obs, step=1):
    dg, P = bpy.context.evaluated_depsgraph_get(), []
    for o in obs:
        if o.type in ('MESH', 'CURVE'):
            me = o.evaluated_get(dg).to_mesh()
            P += [_px(o.matrix_world @ v.co) for v in me.vertices]
    return P[::step]


_bb = []
for o in sc.objects:
    if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render and o.name != 'floor' and not o.name.startswith(('glint', 'cutter')):
        for c in o.bound_box:
            _bb.append(_px(o.matrix_world @ Vector(c)))
_xs, _ys = [p[0] for p in _bb], [p[1] for p in _bb]
print('FRAME bbox x %.0f..%.0f y %.0f..%.0f of %d' % (min(_xs), max(_xs), min(_ys), max(_ys), RES))
GROUPS['sign'] = {o for o in sc.objects if o.name.startswith('signpill') or (o.parent and o.parent.name.startswith('signpill'))}
GROUPS['pin'] = {o for o in sc.objects if o.get('pin_part')}


def _curve(cx, cy, a0, a1, z0, z1, r=RC):   # patch on a curved wall corner (centre cx, cy), angles in degrees
    return [_px((mx(cx + r * math.cos(R(a))), my(cy + r * math.sin(R(a))), mz(z))) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))]


def _roofp(t0, t1, side):   # patch on the dome between course params t0..t1, on the front (-Y) or side (+X) slope
    pts = []
    for t, k in ((t0, 0), (t1, 0), (t1, 1), (t0, 1)):
        f, z = prof(t)
        if side == 'front':
            pts.append(_px((mx(DCX - 0.6 + k * 1.2), my(DCY - DAY * f), mz(ZE1 + z))))
        else:
            pts.append(_px((mx(DCX + DAX * f), my(DCY - 0.5 + k * 1.0), mz(ZE1 + z))))
    return pts


px = {'wallF': _q(FRONT, du1 + 0.15, wu0 - 0.15, 0.45, 2.2), 
      'wallC_left': _curve(HX0 + RC, HY0 + RC, 200, 255, 0.5, 3.4), 'wallC_right': _curve(HX1 - RC, HY0 + RC, -80, -10, 0.5, 3.4),
      'wallS': _q(SIDE, 2.55, 2.68, 0.5, 3.4), 'wallS2': _q(SIDE, 3.92, 4.05, 0.5, 3.4),
      'glassW': _q(FRONT, wu0 + RVW + 0.03, wu1 - RVW - 0.03, wz0 + RVW + 0.03, wz1 - RVW - 0.03, -mz(0.03)), 'door': _q(FRONT, du0 + 0.05, du1 - 0.05, 0.3, 1.45, -mz(DR - 0.03)),
      'slot': _q(FRONT, duc - 0.23, duc + 0.23, SLOT_Z - 0.065, SLOT_Z + 0.065, -mz(DR - 0.09)),
      'roofF': _roofp(0.15, 0.55, 'front'), 'roofS': _roofp(0.15, 0.55, 'side'), 'eave': _q(FRONT, 2.2, 4.8, ZE0 + 0.02, ZE1 - 0.02, mz(EO)),
      'sign': _q(FRONT, SIGNU - _sw / 2, SIGNU + _sw / 2, _sc - 0.35, _sc + 0.35, mz(0.22)),
      'paving': _g(4.5, 5.6, -3.2, -2.2, GND), 'paving2': _g(-1.0, 0.0, 1.8, 3.2, GND), 'frame_bbox': [min(_xs), min(_ys), max(_xs), max(_ys)],
      'ppm': RES / OSC * MU,
      'pin_tip': _px((mx(PINX), my(PINY), mz(TOPZ + 0.12 + PIN_LIFT + 0.75))),
      'port_c': _px((mx(HX1), my(PY_), mz(PZ_))), 'port_r_px': mz(PR_) * RES / OSC,
      'pb_lit': [_px((mx(PBX + PBR * math.cos(R(a))), my(PBY + PBR * math.sin(R(a))), mz(z))) for a, z in ((-125, 0.5), (-85, 0.5), (-85, 1.35), (-125, 1.35))],
      'pb_face': [_px((mx(PBX + PBR * math.cos(R(a))), my(PBY + PBR * math.sin(R(a))), mz(z))) for a, z in ((-75, 0.5), (-15, 0.5), (-15, 1.35), (-75, 1.35))],
      'slot_pb': _px((mx(PBX + math.cos(SLOT_A) * PBR), my(PBY + math.sin(SLOT_A) * PBR), mz(SLOT_PZ)))}
for k_, g_ in GROUPS.items():
    if g_:
        px['pts_' + k_] = _pts(g_, 1 if k_ in ('postbox', 'bench', 'sign', 'pin') else 3)
px['pts_roof'] = _pts([dome] + [o for o in sc.objects if o.name.startswith(('roof_cap', 'roof_finial'))], 2)
px['pts_trunk'] = _pts([o for o in sc.objects if o.name.startswith('tree_branch')])
px['pts_leaves'] = _pts([o for o in sc.objects if o.name.startswith('tree_leaves')])[::7]
px['lamp_pool'] = _g(LNX - 0.55, LNX + 0.55, LNY - 0.55, LNY + 0.55, GND)
px['lamp_body'] = [_px((mx(LNX + a_), my(LNY - 0.081), mz(LNZ + b_))) for a_, b_ in ((-0.06, -0.13), (0.06, -0.13), (0.06, 0.13), (-0.06, 0.13))]
px['porthole'] = [_px((mx(HX1), my(PY_ + PR_ * math.cos(R(a_))), mz(PZ_ + PR_ * math.sin(R(a_))))) for a_ in range(0, 360, 15)]
px['wallF'] = px['wallF']
px['pts_walls'] = _pts([walls, eave], 1)
px['pts_handA'] = _pts([o for o in GROUPS['personA'] if o.name.startswith('A.hand')] + [ENV])
px['plate'] = [_px((x_, y_, GND)) for x_, y_ in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1))]
# r3 measuring points: lit radial (cap -> eave down the front slope), named edges for the group distances
px['roof_radial'] = [_px((mx(DCX - 0.5 * prof(t)[0]), my(DCY - DAY * prof(t)[0]) - 0.004, mz(ZE1 + prof(t)[1] + 0.03))) for t in [i / 60 for i in range(61)]]
px['trunk_base'] = _px((mx(TRX), my(TRY), mz(0.13)))
px['bench_edge'] = [_px((mx(BNX + u), my(BNY + 0.155 + 0.065), mz(0.45))) for u in [i / 20 * 1.5 - 0.75 for i in range(21)]] + \
                   [_px((mx(BNX + 0.75), my(BNY + v), mz(0.45))) for v in [i / 10 * 0.44 - 0.22 for i in range(11)]]
px['lamp_post'] = [_px((mx(LNX), my(LNY), mz(z))) for z in (0.4, 1.0, 1.6)]
px['pb_edge'] = [_px((mx(PBX + PBR * math.cos(R(a_))), my(PBY + PBR * math.sin(R(a_))), mz(1.0))) for a_ in range(0, 360, 5)]
px['lamp_foot'] = _px((mx(LNX), my(LNY), GND))
px['env'] = _pts([ENV])
px['headA'] = _pts([o for o in GROUPS['personA'] if o.name.startswith(('A.head', 'A.hair', 'A.ears', 'A.brim'))], 2)
json.dump(px, open(OUT + '.json', 'w'))
print('PROPS', {k: [round(min(p[0] for p in v)), round(min(p[1] for p in v)), round(max(p[0] for p in v)), round(max(p[1] for p in v))]
                for k, v in px.items() if k.startswith('pts_') and v})
if SAMPLES == 0:
    print('CHECK ONLY: no render')
    sys.exit(0)
if MODE.startswith('b:'):
    _b = [float(v) for v in MODE[2:].split(',')]
    sc.render.use_border, sc.render.use_crop_to_border = True, False
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = _b[0], _b[2], 1 - _b[3], 1 - _b[1]
if MODE == 'detail':   # front close-up: same camera, tighter ortho centred on door, counter window and postbox
    _f = px['pts_postbox'] + px['door'] + px['glassW'] + px['sign'] + px['pts_roof'] + px['pts_tree'] + px['pts_lantern'] + px['lamp_pool'] + px['pts_fpots']   # r4: + lantern, pool, front pots;  r3: + the whole tree (r2 cut it)
    _fx, _fy = (min(p[0] for p in _f) + max(p[0] for p in _f)) / 2, (min(p[1] for p in _f) + max(p[1] for p in _f)) / 2
    _span = max(max(p[0] for p in _f) - min(p[0] for p in _f), max(p[1] for p in _f) - min(p[1] for p in _f))
    DOS = OSC * _span / (RES - 2 * 50)   # >=40 px air round the union at the detail scale
    _sy = cd.shift_y * OSC + (0.5 - _fy / RES) * OSC
    cd.ortho_scale, cd.shift_x, cd.shift_y = DOS, (_fx / RES - 0.5) * OSC / DOS, _sy / DOS
bpy.ops.render.render(write_still=True)
