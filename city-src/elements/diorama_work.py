# Isometric diorama: MY WORK, the client's portfolio gallery (a small sawtooth-roof brick gallery) on its own base plate. Style: ref/user_10.
# Run: blender -b -P diorama_work.py -- <abs out.png> <samples> [size] [b:x0,y0,x1,y1 | detail]     (samples 0 = geometry checks only, no render)
# Also writes <out>.json with pixel polygons of named surfaces and prop boxes (for measuring).
# COPY of diorama_travel.py's shared rig (render, camera, backdrop, sun, fills, world, plate, plinth, glass, paving recipe, helpers),
# copied verbatim below; diorama_travel.py itself is untouched. New here (block MY WORK): the gallery, its props, sign, pin, two visitors.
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

# ================================================================ MY WORK (new): a small sawtooth-roof gallery in the style of ref/user_10
# Own massing (three north-light sawtooth teeth, glazed faces to the shaded side; tall glazed gallery wall on the front),
# own palette (soft clay brick, deeper clay standing-seam roof, sage-green frames, brass), story: framed abstract works on a
# partition behind the glass, ONE theme shape = a giant easel with an abstract canvas in the forecourt, bench, two visitors,
# low planter strip at the building foot.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import make_person, TOWN_SCALE
from signpill import make_sign
from pin import make_pin, link_pins
MU = TOWN_SCALE / 1.75                      # scene units per metre
BX0, BY0 = -0.80, -0.30                     # same anchor as My Studio and Travel
mx, my, mz = (lambda v: BX0 + v * MU), (lambda v: BY0 + v * MU), (lambda v: v * MU)
HX0, HX1, HY0, HY1 = 0.4, 6.4, 1.0, 5.4     # same 6.0 x 4.4 m footprint as Travel (comparison)
EH = 5.0                                    # brick wall height under the teeth
NT, TT = 3, 1.05                            # sawtooth: 3 teeth along X, 1.05 m rise over 2 m (28 deg)
TD = (HX1 - HX0) / NT
TOPZ = EH + TT
SLT = 0.12                                  # roof slab
TH, G, GND = mz(0.2), mz(0.17), 0.008
ZF = 0.17
FRONT, SIDE = FR(my(HY0)), SD(mx(HX1))
GW0, GW1, GZ1 = 0.8, 4.4, 3.2   # t8: was 3.4, sign underside sat 11 px over the glass head             # glazed gallery wall along the front (m) and its head
DOORX = 3.95                                # the right pane of the glazing is the door
ROOM = (0.6, 6.2, 1.2, 5.2, EH - 0.3)

LAMP_GLASS, LAMP_E, WASH_W, WASH_N = '#FFB000', 1.5, 7.0, 0.45   # r5 wash: r4 2.2 W at 0.35 m
SHADE_TINT = (0.86, 1.0, 1.12)              # My Studio's shade-side tint
PIN_LIFT = 1.85                             # pin base above the slab top (m)
CLAY_HEX, CLAYS_HEX, MORTAR_K = '#7A5A55', '#A8948F', 1.15   # r3: brick again (r2 #977B73/#B2A69F read pink plaster)   # r2: calm brick, own shade RGB (r1 #A8502F: lit sat .45, shade .63)
MORTAR_HEX = '#E4D6C8'   # r3: mortar = pale warm grey, lighter and less saturated than the brick   # t2 #A85A3E (234,182,157) sat 0.33  # t1 #C98066 rendered (241,197,177) sat 0.27: pale pink


BR_MORT, BR_VAR = 0.004, 0.97   # r3: 300 px L std ~4 (0.012/0.84 gave 8)


def brick_mat(name, hex_, plane, tint=(1, 1, 1), mk=None, bw=0.39, rh=0.125):
    """Soft clay brick: mat() recipe x a brick texture on the wall plane (plane 'X' = front, 'Y' = side), light mortar."""
    col = tuple(c * t for c, t in zip(lin(hex_)[:3], tint)) + (1,)
    m = mat(name, col, 0.85, bump=0.1, bscale=170, drift=0.04, dscale=5, fine=0.03, fscale=170, rvar=0.04)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    bc = b.inputs['Base Color']
    src = bc.links[0].from_socket if bc.links else None
    xyz = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], xyz.inputs['Vector'])
    cmb = N.new('ShaderNodeCombineXYZ')
    L.new(xyz.outputs[plane], cmb.inputs['X'])
    L.new(xyz.outputs['Z'], cmb.inputs['Y'])
    br = N.new('ShaderNodeTexBrick')
    L.new(cmb.outputs['Vector'], br.inputs['Vector'])
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = mz(BR_MORT)   # r2: half as thin, bricks 1.3x (mortar was busy)
    br.inputs['Brick Width'].default_value = mz(bw)
    br.inputs['Row Height'].default_value = mz(rh)
    br.inputs['Color1'].default_value, br.inputs['Color2'].default_value = (1, 1, 1, 1), (BR_VAR, BR_VAR * 0.99, BR_VAR * 0.98, 1)   # r3: per-brick value step = texture at 300 px
    br.inputs['Mortar'].default_value = (1, 1, 1, 1)
    mul = N.new('ShaderNodeMixRGB')
    mul.blend_type, mul.inputs['Fac'].default_value = 'MULTIPLY', 1.0
    if src:
        L.new(src, mul.inputs['Color1'])
    else:
        mul.inputs['Color1'].default_value = col
    L.new(br.outputs['Color'], mul.inputs['Color2'])
    mix = N.new('ShaderNodeMixRGB')
    L.new(br.outputs['Fac'], mix.inputs['Fac'])
    L.new(mul.outputs['Color'], mix.inputs['Color1'])
    mix.inputs['Color2'].default_value = tuple(c * t for c, t in zip(lin(MORTAR_HEX)[:3], tint)) + (1,)   # r3: own mortar colour (r2: brick x1.15)
    L.new(mix.outputs['Color'], bc)
    return m


M_CLAY = brick_mat('clay_front', CLAY_HEX, 'X')
M_CLAYS = brick_mat('clay_side', CLAYS_HEX, 'Y')   # r2: own shade hex (r1 tint gave (135,74,50) sat .63)   # t2: lit/shade 2.0 vs Travel 1.4
ROOF_HEX = '#485766'   # r5: aiming at rendered (134,132,122);  r4 #445873 rendered (129,136,142) hue 208;  r4: warm zinc as rendered (r3 #415A6C -> hue 127; t2 #5A5850 -> (159,130,94) hue 33 sat .41)
ROOF_HEX_R3 = '#415A6C'   # r3: warm neutral zinc (r2 #3E596D rendered teal, hue 177 = Travel's roof)   # r2: sage-grey zinc, a step away from the brick;  r1 #74493D   # t5 #7E4A3A still orange;   # t1 #9E5A44 read orange next to the brick                        # deeper clay standing seam
M_ROOF = mat('roof_zinc', lin(ROOF_HEX), 0.62, bump=0.1, bscale=200, drift=0.05, dscale=6, bevel=0.003)
M_SEAM = mat('roof_seam', lin('#6E6A62'), 0.5, metallic=0.2, bevel=0.002)
SAGE_HEX = '#6E8F74'
M_SAGE = mat('sage_frame', lin(SAGE_HEX), 0.45, bevel=0.003)
M_TRUSS = mat('truss', lin('#8A6A4E'), 0.8, bevel=0.0)   # r4: faint warm truss behind the north-light glass
M_LINTEL = brick_mat('lintel', '#6A4A44', 'X', bw=0.125, rh=0.25)   # r4: soldier course, a step darker than the wall
M_LINTELS = brick_mat('lintel_s', '#94807A', 'Y', bw=0.125, rh=0.25)
M_GALW = mat('gallery_white', lin('#E9D6BA'), 0.85, bump=0.2, bscale=200, bevel=0.0)
M_FLOORG = mat('floor_gallery', lin('#B8946E'), 0.4, bump=0.15, bscale=30, drift=0.12, dscale=14, wood=True, bevel=0.002)
M_OAKE = mat('oak_easel', lin('#C4A272'), 0.5, bump=0.25, bscale=40, drift=0.16, dscale=7, wood=True, bevel=0.004)
M_CANV = mat('canvas', lin('#F4EEE2'), 0.8, bump=0.3, bscale=500, bevel=0.002)
M_TRIMW = mat('trim_cream', lin('#F2EADB'), 0.5, bevel=0.003)
M_PLBOXW = mat('planter_work', lin('#B9AC9C'), 0.7, bump=0.3, bscale=200, drift=0.06, dscale=12, bevel=0.005)
ART_E = 0.0   # r2: was 0.9 (+ pale hexes): the works washed out behind the glass (blue sat .06)
ART = {k: glow(mat('art_' + k, lin(h), 0.7, bevel=0.0), lin(h), ART_E) for k, h in (
    ('blue', '#0548B8'), ('butter', '#B86A0A'), ('sage', '#2C5228'), ('terra', '#8E2410'), ('cream', '#F3E7CF'))}
PAINT = {k: mat('paint_' + k, lin(h), 0.75, bevel=0.0) for k, h in (
    ('blue', '#3D5F96'), ('butter', '#E6B443'), ('sage', '#89A786'), ('terra', '#C4603F'))}


def emit_only(name, col, strength):
    m = emit(name, col, strength)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (0, 0, 0, 1), 1.0
    return m


next(n for n in M_GLASS.node_tree.nodes if n.type == 'MIX_SHADER').inputs['Fac'].default_value = 0.04   # r2: works washed out at 0.07;  t4: 0.12 mirrored the bright paving over the works
NL_COL, NL_E = (1.0, 0.62, 0.17, 1), 2.0
NL_LO, NL_HI = 0.10, 1.5   # r4: drop >=35 (r3 .25/1.35 gave 32)   # r2: warm lit glass, was (1, .70, .40) at 0.85 = flat cream (211,192,170)
M_GLOWN = emit_only('northlight_glow', NL_COL, NL_E)
_N, _L = M_GLOWN.node_tree.nodes, M_GLOWN.node_tree.links   # r2: gentle top-to-bottom gradient (x1.15 top, x0.5 foot)
_z = _N.new('ShaderNodeSeparateXYZ')
_L.new(_N.new('ShaderNodeNewGeometry').outputs['Position'], _z.inputs['Vector'])
_mr = _N.new('ShaderNodeMapRange')
_mr.inputs['From Min'].default_value, _mr.inputs['From Max'].default_value = mz(EH + 0.16), mz(TOPZ - 0.06)
_mr.inputs['To Min'].default_value, _mr.inputs['To Max'].default_value = NL_E * NL_LO, NL_E * NL_HI   # r3: stronger foot-to-top step (r2 x0.5-1.15 gave L 208 -> 223)
_L.new(_z.outputs['Z'], _mr.inputs['Value'])
_L.new(_mr.outputs['Result'], next(n for n in _N if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'])   # t7: (1, .8, .52) at 1.2 read as blank white panels


def shell(name, x0, x1, y0, y1, z0, z1, m, ms):   # copied from diorama_travel.py
    ob = box((mx((x0 + x1) / 2), my((y0 + y1) / 2), mz((z0 + z1) / 2)), (mz(x1 - x0), mz(y1 - y0), mz(z1 - z0)), m, name=name)
    ob.data.materials.append(ms)
    for p in ob.data.polygons:
        if p.normal.x > 0.9:
            p.material_index = 1
    return ob


# ---------------------------------------------------------------- shell: brick box, hollow gallery room with warm-white liner
walls = shell('walls', HX0, HX1, HY0, HY1, 0, EH, M_CLAY, M_CLAYS)
x0, x1, y0, y1, cz = ROOM
c, s = (mx((x0 + x1) / 2), my((y0 + y1) / 2)), (mz(x1 - x0), mz(y1 - y0))
liner = box(c + (mz(cz) / 2,), (s[0] - 0.002, s[1] - 0.002, mz(cz) - 0.004), M_GALW, name='liner')
cut(walls, c + ((mz(cz) - 0.05) / 2,), s + (mz(cz) + 0.05,))
cut(liner, c + ((mz(cz) - 0.056) / 2,), (s[0] - 0.01, s[1] - 0.01, mz(cz) + 0.044))
box(c + ((G - 0.01) / 2,), (s[0] - 0.012, s[1] - 0.012, G - 0.01), M_PLINTH, name='subfloor')
nb = round((y1 - y0) / 0.16)
for i in range(nb):
    w = (s[1] - 0.012) / nb
    box((c[0], my(y0) + 0.006 + (i + 0.5) * w, G - 0.005), (s[0] - 0.012, w - 0.003, 0.01), M_FLOORG, name='board')
SHELLS = [walls, liner]

# ---------------------------------------------------------------- sawtooth roof: 3 brick teeth (slope up to +X, glazed face to +X)
SA = math.atan2(TT, TD)
NRM = Vector((-math.sin(SA), 0, math.cos(SA)))
for i in range(NT):
    xa, xb = HX0 + i * TD, HX0 + (i + 1) * TD
    bm = bmesh.new()
    a_ = [bm.verts.new((mx(x), my(HY0), mz(z))) for x, z in ((xa, EH - 0.01), (xb, EH - 0.01), (xb, TOPZ))]
    b_ = [bm.verts.new((mx(x), my(HY1), mz(z))) for x, z in ((xa, EH - 0.01), (xb, EH - 0.01), (xb, TOPZ))]
    bm.faces.new(a_)
    bm.faces.new(b_[::-1])
    for k in range(3):
        bm.faces.new((a_[k], b_[k], b_[(k + 1) % 3], a_[(k + 1) % 3]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish('tooth', bm, M_CLAY)
    ob.data.materials.append(M_CLAYS)
    for p in ob.data.polygons:
        if p.normal.x > 0.9:
            p.material_index = 1
    # clay standing-seam slab on the slope, 0.12 m proud of the front and back walls
    hyp = math.hypot(TD, TT)
    cen = Vector((mx((xa + xb) / 2), my((HY0 + HY1) / 2), mz((EH + TOPZ) / 2))) + NRM * mz(SLT / 2)
    box(cen, (mz(hyp + 0.06), mz(HY1 - HY0 + 0.24), mz(SLT)), M_ROOF, rot=(0, -SA, 0), name='roof_slab')
    for k in range(12):   # seams down the slope
        yk = HY0 - 0.05 + (k + 0.5) * (HY1 - HY0 + 0.1) / 12
        box(Vector((mx((xa + xb) / 2), my(yk), mz((EH + TOPZ) / 2))) + NRM * mz(SLT + 0.02), (mz(hyp), mz(0.035), mz(0.04)), M_SEAM, rot=(0, -SA, 0), name='seam')
    # north-light glazing on the vertical +X face: warm glow, sage frame and mullions, glass
    P, S = SD(mx(xb))
    uc, zc, gw, gh = my((HY0 + HY1) / 2), mz((EH + 0.16 + TOPZ - 0.06) / 2), mz(HY1 - HY0 - 0.3), mz(TOPZ - 0.06 - EH - 0.16)
    box(P(uc, mz(0.006), zc), S(gw, 0.002, gh), M_GLOWN, name='nl_glow')   # t1: was inside the tooth face
    t = mz(0.07)
    for s_ in (-1, 1):
        box(P(uc + s_ * (gw / 2 - t / 2), mz(0.03), zc), S(t, mz(0.06), gh), M_SAGE, name='nl_frame')
        box(P(uc, mz(0.03), zc + s_ * (gh / 2 - t / 2)), S(gw, mz(0.06), t), M_SAGE, name='nl_frame')
    for k in range(1, 5):
        box(P(uc - gw / 2 + k * gw / 5, mz(0.03), zc), S(t * 0.6, mz(0.05), gh), M_SAGE, name='nl_mullion')
    # r4: faint roof-truss lines seen through the glass: one chord + one diagonal per pane
    box(P(uc, mz(0.009), zc - gh * 0.12), S(gw, 0.001, mz(0.03)), M_TRUSS, name='nl_truss')
    for k in range(5):
        pw = gw / 5
        ang = math.atan2(gh * 0.8, pw) * (1 if k % 2 else -1)
        box(P(uc - gw / 2 + (k + 0.5) * pw, mz(0.009), zc), S(math.hypot(pw, gh * 0.8), 0.001, mz(0.025)), M_TRUSS, rot=(ang, 0, 0), name='nl_truss')
    box(P(uc, mz(0.012), zc), S(gw, 0.003, gh), M_GLASS, name='glass')

# ---------------------------------------------------------------- front: tall glazed gallery wall (sage frames, door pane, brass pull)
P, S = FRONT
gu, gz, gw, gh = mx((GW0 + GW1) / 2), mz((ZF + GZ1) / 2), mz(GW1 - GW0), mz(GZ1 - ZF)
for t_ in SHELLS:
    cut(t_, P(gu, -TH / 2, gz), S(gw, 0.12, gh))
t = mz(0.09)
for s_ in (-1, 1):
    box(P(gu + s_ * (gw / 2 - t / 2), -0.006, gz), S(t, mz(0.1), gh), M_SAGE, name='gw_frame')
    box(P(gu, -0.006, gz + s_ * (gh / 2 - t / 2)), S(gw, mz(0.1), t), M_SAGE, name='gw_frame')
for k in range(1, 4):
    box(P(mx(GW0 + k * (GW1 - GW0) / 4), -0.006, gz), S(t * 0.7, mz(0.08), gh), M_SAGE, name='gw_mullion')
box(P(mx((GW0 + 3.5) / 2), -0.006, mz(2.55)), S(mz(3.5 - GW0), mz(0.08), t * 0.7), M_SAGE, name='gw_transom')   # door pane keeps its tall glass
box(P(gu, -0.012, gz), S(gw, 0.003, gh), M_GLASS, name='glass')
for k in range(4):
    uu = GW0 + (k + 0.5) * (GW1 - GW0) / 4
    glint(FRONT, mx(uu), gz, mz(0.9) / 3 * 1.0, gh * 0.55, bw=0.03)
box(P(mx(DOORX - 0.3), mz(0.07), mz(ZF + 1.05)), S(mz(0.04), mz(0.04), mz(1.1)), M_BRASS, name='door_pull')
for zz in (0.55, 1.55):
    box(P(mx(DOORX - 0.3), mz(0.04), mz(ZF + zz)), S(mz(0.04), mz(0.06), mz(0.04)), M_BRASS, name='door_pull_stud')
box((mx(DOORX), my(HY0 - 0.2), mz(0.085)), (mz(1.3), mz(0.4), mz(0.17)), M_STEP, name='door_step')
box(P(mx((GW0 + GW1) / 2), mz(0.02), mz(GZ1 + 0.07)), S(mz(GW1 - GW0 + 0.1), mz(0.05), mz(0.05)), M_BRASS, name='gw_head_brass')

box(P(gu, mz(0.02), mz(GZ1 + 0.24)), S(gw + mz(0.3), mz(0.04), mz(0.25)), M_LINTEL, name='lintel')   # r4: soldier-course lintel
# r2: cream plinth course at the wall foot (sill height under the glass) and a slim coping at the wall top, front + side
M_PLC = mat('plinth_course', lin('#CFC2B2'), 0.8, bump=0.2, bscale=160, drift=0.04, dscale=8, bevel=0.003)
PO = 0.04
for u0, u1, h in ((HX0 - PO, GW0, 0.25), (GW0, GW1, ZF), (GW1, HX1 + PO, 0.25)):
    box((mx((u0 + u1) / 2), my(HY0 - PO / 2), mz(h / 2)), (mz(u1 - u0), mz(PO), mz(h)), M_PLC, name='plinth_course')
box((mx(HX1 + PO / 2), my((HY0 + HY1) / 2), mz(0.125)), (mz(PO), mz(HY1 - HY0), mz(0.25)), M_PLC, name='plinth_course')
box((mx((HX0 + HX1) / 2), my(HY0 - 0.025), mz(EH - 0.08)), (mz(HX1 - HX0 + 0.1), mz(0.05), mz(0.16)), M_PLC, name='coping')
box((mx(HX1 + 0.025), my((HY0 + HY1) / 2), mz(EH - 0.08)), (mz(0.05), mz(HY1 - HY0 + 0.1), mz(0.16)), M_PLC, name='coping')

# brass wall lamp on the brick pier
LPU, LPZ = 5.55, 2.05   # r4: a real lantern (r3 14x20 px white blob): dark cap + bracket, amber glass body 0.34 m
LAMP_W, LAMP_AIM, LAMP_COL = 25.0, -1.15, (1.0, 0.42, 0.1)   # r4: r3 20 W (1,.62,.3) gave pool sat .09
M_LANTD = mat('lantern_dark', lin('#2E2A26'), 0.4, metallic=0.6, bevel=0.002)
box(P(mx(LPU), mz(0.03), mz(LPZ + 0.3)), S(mz(0.1), mz(0.06), mz(0.16)), M_LANTD, name='lamp_plate')
box(P(mx(LPU), mz(0.11), mz(LPZ + 0.33)), S(mz(0.04), mz(0.16), mz(0.04)), M_LANTD, name='lamp_bracket')
M_LAMP = emit('wall_lamp', lin(LAMP_GLASS), LAMP_E)
box(P(mx(LPU), mz(0.2), mz(LPZ + 0.06)), S(mz(0.15), mz(0.15), mz(0.34)), M_LAMP, name='lamp_glow')
box(P(mx(LPU), mz(0.2), mz(LPZ + 0.26)), S(mz(0.21), mz(0.21), mz(0.05)), M_LANTD, name='lamp_cap')
box(P(mx(LPU), mz(0.2), mz(LPZ + 0.31)), S(mz(0.09), mz(0.09), mz(0.05)), M_LANTD, name='lamp_cap')
box(P(mx(LPU), mz(0.2), mz(LPZ - 0.13)), S(mz(0.18), mz(0.18), mz(0.035)), M_LANTD, name='lamp_base')
for su_ in (-1, 1):
    for sn_ in (-1, 1):
        box(P(mx(LPU + su_ * 0.075), mz(0.2 + sn_ * 0.075), mz(LPZ + 0.06)), S(mz(0.02), mz(0.02), mz(0.34)), M_LANTD, name='lamp_post')
_l = bpy.data.lights.new('lamp_wash', 'POINT')   # r4: warm wash on the brick round the lantern
_l.energy, _l.color, _l.shadow_soft_size = WASH_W, (1.0, 0.62, 0.36), 0.1   # r5: paler amber (LAMP_COL only saturated the brick), further out = wider; radius must stay clear of the lantern box or it is occluded + soft = brighter, wider wash (r4 1.15x at 300)
_o = bpy.data.objects.new('lamp_wash', _l)
_o.location = P(mx(LPU + 0.15), mz(WASH_N), mz(LPZ + 0.05))   # t2: inside the glass box it lit nothing
sc.collection.objects.link(_o)
_l = bpy.data.lights.new('lamp_pool', 'SPOT')
_l.energy, _l.color, _l.shadow_soft_size, _l.spot_size, _l.spot_blend = LAMP_W, LAMP_COL, 0.02, R(55), 1.0
_o = bpy.data.objects.new('lamp_pool', _l)
_o.location = (mx(LPU), my(HY0) - mz(0.4), mz(LPZ))
_o.rotation_euler = (Vector((mx(LPU), my(HY0 + LAMP_AIM), 0)) - Vector(_o.location)).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(_o)   # t7: M_LANT read as a white blob

# ---------------------------------------------------------------- inside: partition with three framed abstract works, gallery lights
UPPER_K = (0.56, 0.4, 0.24, 1)   # r4: wall above the works seen through the transom (glass z 2.65-3.1 sees z 1.85-2.3): warmer, darker
PY = HY0 + 0.8   # r3: partition nearer the glass (was 1.35): the works drop into the lower glass, the floor band stays ~15%
box((mx(2.65), my(PY + 0.075), mz(1.6)), (mz(3.9), mz(0.15), mz(3.2)), M_GALW, name='partition')


def artwork(u0, u1, z0, z1, blocks):
    """Oak frame + coloured blocks (u0, u1, z0, z1 as fractions, colour) on the partition's -Y face."""
    yf = my(PY) - mz(0.03)
    box(((mx(u0) + mx(u1)) / 2, yf, mz((z0 + z1) / 2)), (mz(u1 - u0), mz(0.05), mz(z1 - z0)), M_OAKE, name='art_frame')
    W, H = u1 - u0 - 0.1, z1 - z0 - 0.1
    for a0, a1, b0, b1, k in blocks:
        box((mx(u0 + 0.05 + W * (a0 + a1) / 2), yf - mz(0.03), mz(z0 + 0.05 + H * (b0 + b1) / 2)), (mz(W * (a1 - a0)), mz(0.012), mz(H * (b1 - b0))), ART[k], name='art')


# r3: one work squarely in each fixed pane; the middle one (pane 1.7-2.6) at eye height
artwork(0.98, 1.52, 1.0, 2.15, ((0, 1, 0.32, 1, 'blue'), (0, 1, 0, 0.32, 'butter')))
artwork(1.77, 2.53, 0.85, 1.75, ((0, 0.62, 0, 1, 'sage'), (0.62, 1, 0, 1, 'blue')))
cyl((mx(1.77 + 0.05 + 0.66 * 0.62), my(PY) - mz(0.075), mz(1.3)), mz(0.2), mz(0.012), ART['terra'], seg=32, rot=(R(90), 0, 0), name='art_disc')
artwork(2.78, 3.32, 1.0, 2.15, ((0, 1, 0, 1, 'butter'), (0.38, 0.6, 0, 1, 'blue')))
ROOM_COL = (1.0, 0.96, 0.90)   # r2: amber light turned the blue work grey (warmth now from the liner glow);  t3: (1, .86, .6) at 12 W washed the works to white
ROOM_K = 0.35
SIDE_W, SIDE_COL = 12.0, (1.0, 0.9, 0.72)
GALW_GLOW, GALW_E, FLOOR_E = '#F2D29E', 2.0, 0.85   # r4: E 1.3 -> 1.55 (lower glass 1.29x brick at 300)   # r2: low lamps keep the works saturated; the glow comes from the softly emissive liner + floor
glow(M_GALW, lin(GALW_GLOW), GALW_E)   # r3: warm back wall (r2 #F3E2C8 x1.05 read near-white, sat .09)
_N, _L = M_GALW.node_tree.nodes, M_GALW.node_tree.links
_b = next(n for n in _N if n.type == 'BSDF_PRINCIPLED')
_z = _N.new('ShaderNodeSeparateXYZ')
_L.new(_N.new('ShaderNodeNewGeometry').outputs['Position'], _z.inputs['Vector'])
_mr = _N.new('ShaderNodeMapRange')
_mr.interpolation_type = 'SMOOTHSTEP'
_mr.inputs['From Min'].default_value, _mr.inputs['From Max'].default_value = mz(1.5), mz(1.95)
_L.new(_z.outputs['Z'], _mr.inputs['Value'])
for _sock in ('Base Color', 'Emission Color'):
    _mx = _N.new('ShaderNodeMixRGB')
    _mx.blend_type = 'MULTIPLY'
    _L.new(_mr.outputs['Result'], _mx.inputs['Fac'])
    _in = _b.inputs[_sock]
    if _in.links:
        _L.new(_in.links[0].from_socket, _mx.inputs['Color1'])
    else:
        _mx.inputs['Color1'].default_value = _in.default_value
    _mx.inputs['Color2'].default_value = UPPER_K
    _L.new(_mx.outputs['Color'], _in)
glow(M_FLOORG, lin('#B88A5C'), FLOOR_E)   # r3: darker wood floor band (r2 x1.5 glowed white)
for lx, ly, lz, lw in ((1.25, PY - 0.5, 2.6, 8.0 * ROOM_K), (2.15, PY - 0.5, 2.6, 8.0 * ROOM_K), (3.05, PY - 0.5, 2.6, 8.0 * ROOM_K), (3.95, PY - 0.5, 2.6, 7.0 * ROOM_K)):   # t1 at 5 W: glass = lit wall
    room_light((mx(lx), my(ly), mz(lz)), lw)
_l = bpy.data.lights.new('side_room', 'POINT')   # r3: warm lamp behind the side slot (r2 used the near-white gallery colour: cold door glow)
_l.energy, _l.shadow_soft_size, _l.color = SIDE_W, 0.04, SIDE_COL
_o = bpy.data.objects.new('side_room', _l)
_o.location = (mx(5.3), my(3.0), mz(3.0))
sc.collection.objects.link(_o)

# ---------------------------------------------------------------- side (+X, shade): one tall slot window with sage frame
P, S = SIDE
SWY0, SWY1 = 2.5, 3.3
SW2 = (4.15, 4.95)   # r4: second lit slot: the side face was one opening in a field of brick
WIN_Z0, WIN_H = 0.95, 1.45   # r5: right opening = a window (sill 0.95 m, above the hedge); r4 both ran to the hedge and read as two doors
for wy0, wy1, z0_, h_ in ((SWY0, SWY1, ZF + 0.3, 2.6), SW2 + (WIN_Z0, WIN_H)):
    su, sz_, sw_, sh_ = my((wy0 + wy1) / 2), mz(z0_ + h_ / 2), mz(wy1 - wy0), mz(h_)
    for t_ in SHELLS:
        cut(t_, P(su, -TH / 2, sz_), S(sw_, 0.12, sh_))
    t = mz(0.08)
    for s_ in (-1, 1):
        box(P(su + s_ * (sw_ / 2 - t / 2), -0.006, sz_), S(t, mz(0.09), sh_), M_SAGE, name='sw_frame')
        box(P(su, -0.006, sz_ + s_ * (sh_ / 2 - t / 2)), S(sw_, mz(0.09), t), M_SAGE, name='sw_frame')
    box(P(su, -0.012, sz_), S(sw_, 0.003, sh_), M_GLASS, name='glass')
    box(P(su, mz(0.02), sz_ + sh_ / 2 + mz(0.125)), S(sw_ + mz(0.24), mz(0.04), mz(0.25)), M_LINTELS, name='lintel')
    if h_ < 2:   # window only: stone sill + one transom bar
        box(P(su, mz(0.06), mz(z0_ - 0.04)), S(sw_ + mz(0.16), mz(0.14), mz(0.08)), M_STONE, name='win_sill')
        box(P(su, -0.006, mz(z0_ + h_ * 0.68)), S(sw_, mz(0.08), t * 0.8), M_SAGE, name='sw_frame')
_l = bpy.data.lights.new('side_room2', 'POINT')
_l.energy, _l.shadow_soft_size, _l.color = SIDE_W, 0.04, SIDE_COL
_o = bpy.data.objects.new('side_room2', _l)
_o.location = (mx(5.3), my(4.6), mz(3.0))
sc.collection.objects.link(_o)
box((mx(5.6), my(3.0), mz(ZF + 0.5)), (mz(0.6), mz(0.6), mz(1.0)), M_GALW, name='plinth_in')   # a sculpture plinth seen through the slot
cyl((mx(5.6), my(3.0), mz(ZF + 1.25)), mz(0.18), mz(0.5), ART['terra'], seg=24, r2=mz(0.1), name='vase_in')

# ---------------------------------------------------------------- outside: neutral paving (copied recipe from diorama_travel.py)
NB, CELL = 46, 0.046
SX0, SX1 = DOORX - 0.65, DOORX + 0.65


def infield(i, j):
    if not (0 <= i < NB and 0 <= j < NB):
        return False
    x, y = ((i + 0.5 - NB / 2) * CELL - BX0) / MU, ((j + 0.5 - NB / 2) * CELL - BY0) / MU
    inr = lambda r: r[0] < x < r[1] and r[2] < y < r[3]
    return not (inr((HX0, HX1, HY0, HY1)) or inr((SX0, SX1, HY0 - 0.4, HY0)))


M_BRICK = mat('brick_work', rand=shades('#C1C1C0', 0.03), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9, fine=0.12,
              pores=0.3, pscale=40, bevel=0.004)   # Travel r5 paving: shared street neutral (228,215,203)
def warm_pool(m, cx, cy, r0, r1, tint):
    """r4: lamp light can only lighten L 225 paving (bleaches under AgX): warm the paving colour itself under the pool, soft falloff."""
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


POOL_TINT = (1.0, 0.8, 0.38, 1)
warm_pool(M_BRICK, mx(LPU), my(HY0 + LAMP_AIM + 0.1), mz(0.15), mz(0.75), POOL_TINT)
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


def rotate_group(objs, cx, cy, ang, k=1.0):
    rb = Matrix.Translation((mx(cx), my(cy), 0)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation((-mx(cx), -my(cy), 0))
    bpy.context.view_layer.update()
    for o in objs:
        if o.parent is None:
            o.matrix_world = rb @ o.matrix_world


# low planter strip at the building foot: front, under the brick pier, and along the shaded side wall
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


grouped('planterF', lambda: planter_strip(4.6, 6.25, HY0 - 0.5, HY0 - 0.05))
grouped('planterS', lambda: planter_strip(HX1 + 0.05, HX1 + 0.5, 1.15, 5.2))
GPX0, GPX1, GPD = 0.85, 1.65, 0.32   # r3: planter along the glass foot; stops at 1.65 m: further east the easel mast tips (3 tips, 32 px apart) would overlap it
grouped('planterG', lambda: planter_strip(GPX0, GPX1, HY0 - 0.05 - GPD, HY0 - 0.05, h=0.32))


def climber(u0, u1, z1, n):
    """Climber on the lit front brick: wavy stems from the planter, leaves flat on the wall (normal out of the face)."""
    yw = my(HY0)
    st = []
    for k in range(5):
        u = u0 + (u1 - u0) * (k + 0.5) / 5
        st.append([(Vector((mx(u + 0.08 * math.sin(z * 2.1 + k)), yw - mz(0.03), mz(z))), mz(0.018)) for z in [0.35 + i * (z1 - 0.35) / 10 for i in range(11)]])
    tube('climber_stem', st, M_TRUNK)
    xf = []
    for i in range(n):
        t = random.random() ** 0.8                       # denser low, thinning to the top
        z = 0.35 + t * (z1 - 0.35)
        half = (u1 - u0) / 2 * (1.0 - 0.55 * t) + 0.06
        u = (u0 + u1) / 2 + random.uniform(-half, half)
        d = Vector((random.uniform(-0.6, 0.6), 0, -1)).normalized()          # leaf hangs down-ish
        nrm = Vector((random.uniform(-0.35, 0.35), -1, random.uniform(-0.1, 0.5))).normalized()
        x_ = d.cross(nrm).normalized()
        nrm = x_.cross(d)
        M = Matrix((x_, d, nrm)).transposed().to_4x4()
        xf.append(Matrix.Translation((mx(u), yw - mz(random.uniform(0.03, 0.12)), mz(z))) @ M @ Matrix.Scale(random.uniform(1.1, 1.6), 4))
    merged('climber_leaves', LEAF[0], LEAF[1], xf, M_IVY)


def open_tree(cx, cy, z0, seed=7):
    """r4: open-branch tree (Studio r5 rule): forked trunk, visible branches, irregular leaf clusters along the twig ends."""
    rng = random.Random(seed)
    base = Vector((mx(cx), my(cy), mz(z0)))
    fork = base + Vector((0, 0, mz(2.3)))   # r5: higher crown, clear of the lantern wash (was 1.9)
    st, tips = [[(base, mz(0.09)), (base + Vector((0, 0, mz(1.0))), mz(0.075)), (fork, mz(0.065))]], []
    for k in range(4):
        a = R(-80) + k * R(37) + rng.uniform(-0.2, 0.2)   # r5: crown leans toward the camera, off the side door (r4 -35..115 leaned onto it)
        d = Vector((math.cos(a), math.sin(a), 0))
        p1 = fork + d * mz(rng.uniform(0.3, 0.5)) + Vector((0, 0, mz(rng.uniform(0.8, 1.2))))
        st.append([(fork, mz(0.05)), (p1, mz(0.035))])
        for j in range(3):
            b = a + rng.uniform(-0.6, 0.6)
            e = Vector((math.cos(b), math.sin(b), 0))
            p2 = p1 + e * mz(rng.uniform(0.25, 0.5)) + Vector((0, 0, mz(rng.uniform(0.3, 0.9))))
            st.append([(p1, mz(0.025)), (p2, mz(0.012))])
            tips.append((p1, p2))
    tube('tree_branch', st, M_TRUNK)
    xf = []
    for p1, p2 in tips:   # r5: 4-5 bigger uneven clumps per twig (r4 2-3 read as a wisp): ~65% cover, gaps still show branches
        for _ in range(rng.randint(5, 6)):
            c = p1.lerp(p2, rng.uniform(0.25, 1.2)) + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.6))) * mz(0.16)
            rr = mz(rng.uniform(0.16, 0.27))
            for _ in range(rng.randint(80, 130)):
                q = c + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.7))) * rr
                if max(abs(q.x), abs(q.y)) > 1.075 or (q.x < mx(HX1) + 0.01 and q.y > my(HY0) - 0.01):
                    continue   # shortcut: stray leaves past the plate edge or inside the wall are dropped, not regrown
                d = (q - c).normalized() if (q - c).length > 1e-6 else Vector((0, 0, 1))
                xf.append(Matrix.Translation(q) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Y') @ Matrix.Scale(rng.uniform(0.7, 1.05), 4))
    merged('tree_leaves', LEAF[0], LEAF[1], xf, M_LEAF)


TRX, TRY = HX1 + 0.9, HY0 + 0.05   # r5: in front of the shade face, clear of the corner line (r4 trunk sat on it);  r4: corner tree in a square planter, against the building (open paving stays street)
grouped('tree', lambda: (planter_strip(TRX - 0.4, TRX + 0.4, TRY - 0.4, TRY + 0.4, h=0.5), open_tree(TRX, TRY, 0.45)))

CLU0, CLU1, CLZ1 = 4.5, 5.2, 4.3
grouped('climber', lambda: climber(CLU0, CLU1, CLZ1, 1400))

# ---------------------------------------------------------------- theme shape: a giant oak easel with an abstract canvas (front-left plaza)
EX, EY, EA, ES = 6.1, -2.9, R(18), 1.15
# r4: painter in front of the canvas's right half (front-left hangs off the plate: y < -3.6), back 3/4 to the camera, facing it (heading 180 + 18)
_pl = (-0.2, -0.45)   # r5: 0.85 m camera-left, beside the canvas's left half (r4 (0.55, -0.65) hid the blue panel)
PAINTER = (EX + ES * (_pl[0] * math.cos(EA) - _pl[1] * math.sin(EA)), EY + ES * (_pl[0] * math.sin(EA) + _pl[1] * math.cos(EA)))   # r2: 0.46 m toward the camera, turned 30->18 deg to stay on the plate # r2: 0.45 m toward the camera (plate edge limits y), off the glass foot   # t6: 1.15x and 0.2 m forward, clear of the glass foot;   # t4: out of the far-left corner into the open front paving; was (0.3, -2.1)             # canvas faces (0.5, -0.87): toward the camera and the plaza
CW, CH, CZ0, LEAN = 1.9, 1.4, 1.0, math.atan2(0.35, 3.0)


def build_easel():
    up, nrm = Vector((0, math.sin(LEAN), math.cos(LEAN))), Vector((0, -math.cos(LEAN), math.sin(LEAN)))
    leg = mz(0.05)
    for sx_ in (-1, 1):
        tube('easel_leg', [[(Vector((mx(EX + sx_ * 0.78), my(EY - 0.36), 0.0)), leg), (Vector((mx(EX + sx_ * 0.42), my(EY), mz(3.0))), leg * 0.85)]], M_OAKE)
    tube('easel_leg', [[(Vector((mx(EX), my(EY + 1.0), 0.0)), leg), (Vector((mx(EX), my(EY + 0.04), mz(2.85))), leg * 0.85)]], M_OAKE)
    tube('easel_mast', [[(Vector((mx(EX), my(EY - 0.3), mz(0.4))), leg * 0.8), (Vector((mx(EX), my(EY - 0.02), mz(2.95))), leg * 0.8)]], M_OAKE)
    ty = EY - 0.36 + 0.36 * CZ0 / 3.0
    box((mx(EX), my(ty - 0.1), mz(CZ0 - 0.04)), (mz(CW + 0.3), mz(0.22), mz(0.07)), M_OAKE, name='easel_tray')
    cc = Vector((mx(EX), my(ty - 0.12), mz(CZ0))) + up * mz(CH / 2)
    box(cc, (mz(CW), mz(0.07), mz(CH)), M_CANV, rot=(-LEAN, 0, 0), name='canvas')
    box(cc + up * mz(CH / 2 + 0.03) - nrm * mz(0.01), (mz(0.3), mz(0.12), mz(0.08)), M_OAKE, rot=(-LEAN, 0, 0), name='easel_clamp')
    f = lambda u, v, o=0.04: cc + Vector((mz(u), 0, 0)) + up * mz(v) + nrm * mz(o)
    for u0, u1, v0, v1, k in ((-0.86, 0.04, -0.62, 0.62, 'sage'), (0.1, 0.86, 0.04, 0.62, 'butter'), (0.1, 0.86, -0.62, -0.02, 'blue')):
        box(f((u0 + u1) / 2, (v0 + v1) / 2), (mz(u1 - u0), mz(0.012), mz(v1 - v0)), PAINT[k], rot=(-LEAN, 0, 0), name='paint')
    cyl(f(-0.3, 0.12, 0.055), mz(0.34), mz(0.012), PAINT['terra'], seg=40, rot=(R(90) - LEAN, 0, 0), name='paint_disc')


grouped('easel', build_easel)
rotate_group(GROUPS['easel'], EX, EY, EA, ES)

# backless bench facing the easel (copied from Travel r5, sage legs)
BNX, BNY = 7.66, -1.14   # r2: beside the easel # r2: beside the easel # r2: beside the easel # t5: was hidden behind the easel at (3.5, -1.45)


def build_bench():
    for k in range(3):
        box((mx(BNX), my(BNY - 0.155 + k * 0.155), mz(0.43)), (mz(1.5), mz(0.13), mz(0.04)), M_TRIMW, name='bench_slat')
    for sx_ in (-0.62, 0.62):
        box((mx(BNX + sx_), my(BNY), mz(0.205)), (mz(0.05), mz(0.44), mz(0.41)), M_SAGE, name='bench_leg')


grouped('bench', build_bench)
rotate_group(GROUPS['bench'], BNX, BNY, EA)

# two visitors: one photographs the easel, one looks into the gallery glass
PC, PD = PAINTER, (1.45, 0.1)   # r3: painter front-left of the canvas (was 4.15, -3.05, side-on)
_r = random.getstate()
PC_HEAD = 198   # r3: 3/4 turned to the canvas face (was 107)
grouped('personC', lambda: make_person('C', (mx(PC[0]), my(PC[1]), GND), PC_HEAD, TOWN_SCALE))
grouped('personD', lambda: make_person('D', (mx(PD[0]), my(PD[1]), GND), 160, TOWN_SCALE))
random.setstate(_r)

X1, Y0, DOORU = mx(HX1), my(HY0), mx(DOORX)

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
cd.shift_y = SHY + 0.012   # Work: equal top/bottom margins (lower roofline than Travel)
cam = bpy.data.objects.new('cam', cd)
tgt = Vector((0, 0, 0.5))
cam.location = tgt + VIEW * 14
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
# ---- end of copy

# ---------------------------------------------------------------- name sign + map pin (after the camera: the pin faces it)
# Sign on the sunlit brick band over the glazed wall: warm theme ('cream' = butter ring) on the clay; pin 'teal' (sage family).
SIGN_UNDER = GZ1 + 0.65
SG = 1.12
import signpill
signpill.CAP_M = 0.38 * 1.15   # 'My Work' fits the facade limit at 1.15 (1.25 needed 3.25 m vs 3.08)
SIGNU = (GW0 + GW1) / 2
SIGN = make_sign('My Work', (mx(SIGNU), my(HY0), 0.0), 0, TOWN_SCALE * SG, mount='fascia', theme='cream', badge=False,   # no dot: 'My Work' fits at Travel's cap
                 door_top=SIGN_UNDER / SG - 0.30, facade_w=(HX1 - HX0) / SG, roof_z=EH / SG)
PINX, PINY = HX0 + 1.5 * TD, (HY0 + HY1) / 2
PIN = make_pin((mx(PINX), my(PINY), mz(TOPZ + SLT + PIN_LIFT)), cm.theme('teal'), TOWN_SCALE, hover=0.75, blob=False)
for _n in bpy.data.objects[PIN['halo']].data.materials[0].node_tree.nodes:   # Travel r2: warm, faint halo
    if _n.type == 'EMISSION':
        _n.inputs['Color'].default_value = lin('#78543C')
    if _n.type == 'MATH':
        _n.inputs[1].default_value = 0.36 * 0.09 / 0.12
link_pins(sc)
_sw, _sc = SIGN['size_m'][0], SIGN['center_m']
print('SIGN fits %s need %.2f limit %.2f | pill %.2f x %.2f m | underside %.2f top %.2f | glass head %.2f | wall top %.2f' % (
    SIGN['fits'], SIGN['need_m'], SIGN['limit_m'], _sw, SIGN['size_m'][1], _sc - SIGN['size_m'][1] / 2, _sc + SIGN['size_m'][1] / 2, GZ1, EH))

cm.finish(sc, 'my_work')  # city mode: save the place and quit (no-op otherwise)

# ---------------------------------------------------------------- self-check + sample polygons
bpy.context.view_layer.update()
_solid = [o for o in sc.objects if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render and o.name != 'floor'
          and not o.name.startswith(('glint', 'cutter')) and not o.get('pin_part')]
off = [(o.name, round(max(max(abs((o.matrix_world @ Vector(c)).x), abs((o.matrix_world @ Vector(c)).y)) for c in o.bound_box), 3)) for o in _solid]
off = [t for t in off if t[1] > 1.1005]
assert not off, "parts hang off the plate: %s" % off[:6]
_ppm = RES / OSC * MU * math.cos(EL)


def _px(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [v.x * RES, (1 - v.y) * RES]


def _q(side, u0, u1, z0, z1, n=0.0):
    P = side[0]
    f = mx if side is FRONT else my
    return [_px(P(f(u), n, mz(z))) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]


def _g(x0, x1, y0, y1, z):
    return [_px((mx(x), my(y), z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def _gbox(obs):
    dg, P = bpy.context.evaluated_depsgraph_get(), []
    for o in obs:
        if o.type == 'MESH':
            P += [_px(o.matrix_world @ v.co) for v in o.evaluated_get(dg).data.vertices]
        elif o.type in ('CURVE', 'FONT'):
            P += [_px(o.matrix_world @ Vector(c)) for c in o.bound_box]
    return [min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)]


_bb = []
for o in sc.objects:
    if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render and o.name != 'floor' and not o.name.startswith(('glint', 'cutter')):
        for c in o.bound_box:
            _bb.append(_px(o.matrix_world @ Vector(c)))
_xs, _ys = [p[0] for p in _bb], [p[1] for p in _bb]
print('FRAME bbox x %.0f..%.0f y %.0f..%.0f of %d' % (min(_xs), max(_xs), min(_ys), max(_ys), RES))
GROUPS['sign'] = {o for o in sc.objects if o.name.startswith('signpill') or (o.parent and o.parent.name.startswith('signpill'))}
GROUPS['pin'] = {o for o in sc.objects if o.get('pin_part')}
GROUPS['building'] = set(SHELLS) | {o for o in sc.objects if o.name.startswith(('tooth', 'roof_slab', 'seam', 'nl_'))}
px = {'wallF': _q(FRONT, 5.3, 6.25, 2.7, 3.9), 'wallS': _q(SIDE, 1.3, 2.3, 0.9, 3.6), 'wallS2': _q(SIDE, 3.6, 5.1, 2.0, 4.4),
      'glassF': _q(FRONT, 1.0, 3.3, 2.65, 3.25, mz(0.02)), 'glassFlow': _q(FRONT, 1.0, 3.3, 0.4, 2.4, mz(0.02)),
      'sidewin': _q(SIDE, SWY0 + 0.1, SWY1 - 0.1, ZF + 0.7, ZF + 2.5, mz(0.02)),
      'northlight': _q(SIDE, HY0 + 0.4, HY1 - 0.4, EH + 0.3, TOPZ - 0.25, mz(0.02)),
      'sign': _q(FRONT, SIGNU - _sw / 2, SIGNU + _sw / 2, _sc - 0.35, _sc + 0.35, mz(0.22)),
      'paving': _g(6.8, 8.6, -2.6, -1.2, GND), 'paving2': _g(-1.0, 0.6, 0.2, 2.5, GND), 'frame_bbox': [min(_xs), min(_ys), max(_xs), max(_ys)],
      'pin_tip': _px((mx(PINX), my(PINY), mz(TOPZ + SLT + PIN_LIFT + 0.75 * 0.0))), 'ppm': RES / OSC * MU,
      'building': [_px(p) for p in ((mx(HX0), my(HY0), 0), (mx(HX1), my(HY0), 0), (mx(HX1), my(HY1), 0), (mx(HX1), my(HY1), mz(TOPZ)),
                                    (mx(HX0), my(HY1), mz(EH)), (mx(HX0), my(HY0), mz(EH)))],
      'corner_front_left': [_px((mx(HX0), my(HY0), 0)), _px((mx(HX0), my(HY0), mz(EH)))],
      'corner_front_right': [_px((mx(HX1), my(HY0), 0)), _px((mx(HX1), my(HY0), mz(TOPZ)))]}
px['props'] = {k: _gbox(v) for k, v in GROUPS.items() if v}
px['plate'] = [_px((x_, y_, GND)) for x_, y_ in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1))]
print('PROPS', {k: [round(c) for c in v] for k, v in px['props'].items()})
def _pts(obs):   # r2: projected vertices of a group, curves included (column-by-column clearance checks)
    dg, P = bpy.context.evaluated_depsgraph_get(), []
    for o in obs:
        if o.type in ('MESH', 'CURVE'):
            me = o.evaluated_get(dg).to_mesh()
            P += [_px(o.matrix_world @ v.co) for v in me.vertices]
    return P


px['easel_pts'], px['bench_pts'] = _pts(GROUPS['easel']), _pts(GROUPS['bench'])
_xa, _xb = HX0 + TD, HX0 + 2 * TD
_rz = lambda x: mz(EH + (x - _xa) / TD * TT) + mz(SLT) / math.cos(SA)
px['roof'] = [_px((mx(x), my(y), _rz(x))) for x, y in ((_xa + 0.5, HY0 + 0.6), (_xb - 0.5, HY0 + 0.6), (_xb - 0.5, HY1 - 0.6), (_xa + 0.5, HY1 - 0.6))]
_yw = my(PY) - mz(0.075)
px['works'] = {k: _px((mx(u), _yw, mz(z))) for k, u, z in (('w1_blue', 1.25, 1.75), ('w1_butter', 1.25, 1.2), ('w2_sage', 2.0, 1.05),
               ('w2_blue', 2.42, 1.05), ('w2_terra', 2.23, 1.3), ('w3_butter', 2.9, 1.5), ('w3_blue', 3.1, 1.5))}
px['backdrop'] = {k: _px((mx(u), my(PY), mz(z))) for k, u, z in (('b12', 1.65, 1.4), ('b23', 2.66, 1.4), ('b_top', 2.15, 2.4))}
px['glass_mid'] = _q(FRONT, 1.8, 2.5, ZF + 0.1, ZF + 0.55 * (GZ1 - ZF), mz(0.02))   # r3: lower 55% of the middle pane
px['glass_low'] = _q(FRONT, GW0 + 0.1, 3.4, ZF + 0.1, ZF + 0.55 * (GZ1 - ZF), mz(0.02))
px['lamp_pool'] = _g(5.15, 5.65, HY0 + LAMP_AIM - 0.25, HY0 + LAMP_AIM + 0.15, GND)
px['wallF2'], px['wallS3'] = _q(FRONT, 0.6, 4.2, 4.25, 4.8), _q(SIDE, 3.4, 4.05, 0.8, 3.6)   # r4: brick clear of the corner tree
px['lamp_body'] = _q(FRONT, LPU - 0.07, LPU + 0.07, LPZ - 0.1, LPZ + 0.22, mz(0.2))   # r4 lantern checks
px['lamp_wash'] = _q(FRONT, LPU + 0.2, LPU + 0.55, LPZ - 0.35, LPZ + 0.35)
px['lamp_wref'] = _q(FRONT, 6.0, 6.3, 0.6, 1.2)
px['lamp_wash_wide'] = _q(FRONT, LPU + 0.2, LPU + 0.8, LPZ - 0.6, LPZ + 0.6)   # r5: wider wash check
px['glass_up'] = _q(FRONT, GW0 + 0.1, 3.4, 2.65, GZ1 - 0.08, mz(0.02))
px['pave_ref'] = _g(2.0, 2.6, HY0 - 1.6, HY0 - 1.1, GND)
px['pave_ref2'] = _g(6.9, 7.5, HY0 - 1.6, HY0 - 1.1, GND)
px['roofs'] = []
for _i in range(NT):
    _a, _b = HX0 + _i * TD, HX0 + (_i + 1) * TD
    _z = lambda x: mz(EH + (x - _a) / TD * TT) + mz(SLT) / math.cos(SA)
    px['roofs'].append([_px((mx(x), my(y), _z(x))) for x, y in ((_a + 0.15, HY0 + 0.1), (_b - 0.15, HY0 + 0.1), (_b - 0.15, HY1 - 0.1), (_a + 0.15, HY1 - 0.1))])
_dg = bpy.context.evaluated_depsgraph_get()
px['easel_objs'], px['bench_objs'], px['planterG_objs'] = [[[_px(o.matrix_world @ v.co) for v in o.evaluated_get(_dg).to_mesh().vertices] for o in GROUPS[g] if o.type in ('MESH', 'CURVE')] for g in ('easel', 'bench', 'planterG')]
px['glass_foot'] = [_px(FRONT[0](mx(GW0), 0, mz(ZF))), _px(FRONT[0](mx(GW1), 0, mz(ZF)))]
_hull = lambda pre: [_pts([o]) for o in sc.objects if o.name.startswith(pre) and o.type in ('MESH', 'CURVE')]   # r5 mask helpers
px['occ_nl'], px['seams'] = _hull('nl_') + _hull('glass'), _hull('seam')
px['blue_pts'] = _pts([o for o in GROUPS['easel'] if o.name.startswith('paint') and o.active_material == PAINT['blue']])
px['painter_pts'] = _pts(GROUPS['personC'])
px['trunk_axis'] = [_px((mx(TRX), my(TRY), mz(z))) for z in (0.5, 1.0, 1.5, 2.0)]
px['trunk_r_px'] = mz(0.08) * RES / OSC
px['leaf_pts'] = _pts([o for o in sc.objects if o.name.startswith('tree_leaves')])[::7]
px['win2'] = _q(SIDE, SW2[0], SW2[1], WIN_Z0, WIN_Z0 + WIN_H, mz(0.02))
px['door2'] = _q(SIDE, SWY0, SWY1, ZF + 0.3, ZF + 2.9, mz(0.02))
json.dump(px, open(OUT + '.json', 'w'))
if SAMPLES == 0:
    print('CHECK ONLY: no render')
    sys.exit(0)
if MODE.startswith('b:'):
    _b = [float(v) for v in MODE[2:].split(',')]
    sc.render.use_border, sc.render.use_crop_to_border = True, False
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = _b[0], _b[2], 1 - _b[3], 1 - _b[1]
if MODE == 'detail':   # front close-up: same camera, tighter ortho on the gallery front
    cd.ortho_scale, cd.shift_x, cd.shift_y = 1.75, -0.086, -0.126
bpy.ops.render.render(write_still=True)
