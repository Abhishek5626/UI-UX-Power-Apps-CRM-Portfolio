# Isometric diorama: TRAVEL, the client's own travel landmark (a gabled travel-agency cottage) on its own base plate. Style: ref/user_10.
# Run: blender -b -P diorama_travel.py -- <abs out.png> <samples> [size] [b:x0,y0,x1,y1]     (samples 0 = geometry checks only, no render)
# Also writes <out>.json with pixel polygons of named surfaces (for measuring).
# COPY of diorama_studio.py's shared rig (render, camera, backdrop, sun, fills, world, plate, plinth, glass, paving recipe, helpers),
# copied verbatim below; diorama_studio.py itself is untouched. New here (block TRAVEL): the cottage, its props, sign, pin, one person.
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

# ================================================================ TRAVEL (new): a gabled travel-agency cottage in the style of ref/user_10
# Own massing (steep 42 deg tiled gable roof, dormer, chimney, plane weathervane), own palette (sand plaster, teal-blue tiles,
# deep teal joinery, teal/cream striped awning, mustard accents), travel story: globe in the left shop window, split-flap
# departures board in the right one, suitcases by the door, postcard rack, palm + striped deck chair on the lawn, a traveller.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import make_person, TOWN_SCALE
from signpill import make_sign
from pin import make_pin, link_pins
from ground import make_grass
import ground
MU = TOWN_SCALE / 1.75                      # scene units per metre
BX0, BY0 = -0.80, -0.30                     # same anchor as My Studio: front-left of the footprint on the plate
mx, my, mz = (lambda v: BX0 + v * MU), (lambda v: BY0 + v * MU), (lambda v: v * MU)
HX0, HX1, HY0, HY1, EH = 0.4, 6.4, 1.0, 5.4, 5.25     # cottage box 6.0 x 4.4 m; r2: eaves 4.6 -> 4.95 m (sign clears the awning, roof share down)
PITCH = R(38)                                        # r2: was 42; ridge stays ~6.7 m
RY = (HY0 + HY1) / 2
RH = EH + (RY - HY0) * math.tan(PITCH)               # ridge 6.67 m
OV, OVG, SLT = 0.30, 0.30, 0.12                      # eave overhang, gable overhang, roof slab thickness (m)
TH, G, GND = mz(0.2), mz(0.17), 0.008
ZF = 0.17
DOORX, DOORW, DOORH = 3.4, 0.95, 2.1
WINL, WINR, WZ0, WZ1 = (0.95, 2.45), (4.35, 5.85), 0.55, 2.30   # shop windows (m along the front), sill and head
AWZ, AWD = 2.65, 0.35                                # awning top at the wall, depth
FRONT, SIDE = FR(my(HY0)), SD(mx(HX1))
ROOM = (0.6, 6.2, 1.2, 5.2, 3.1)

SHADE_TINT = (0.86, 1.0, 1.12)                       # My Studio's shade-side tint
_sh = lambda h: tuple(c * t for c, t in zip(lin(h)[:3], SHADE_TINT)) + (1,)
SAND_HEX = '#E3CB98'                                 # target lit (236,210,172): sand; t1 #E8CFAE rendered (242,219,200) hue 27 (peach)
M_SAND = mat('plaster_sand', lin(SAND_HEX), 0.85, bump=0.08, bscale=170, drift=0.03, dscale=5, fine=0.03, fscale=170, rvar=0.06)
M_SANDS = mat('plaster_sand_shade', tuple(c * t for c, t in zip(lin(SAND_HEX)[:3], (0.92, 1.09, 1.72))) + (1,), 0.85, bump=0.12, bscale=170, drift=0.03, dscale=5, fine=0.05, fscale=170, rvar=0.06)
TILE_T = '#2A5A70'                                   # teal-blue slate tiles, target lit (100,140,155); t1 #5F92A6 rendered (204,212,207) mint
M_TILE_T = mat('tile_teal', rand=shades(TILE_T, 0.07), rough=0.9, bump=0.3, bscale=200, drift=0.05, dscale=8, bevel=0.004)
M_ROOFU = mat('roof_under', lin('#4C7686'), 0.7)
M_RIDGE = mat('ridge', lin('#41697A'), 0.5, bevel=0.003)
M_TEAL = mat('teal_joinery', lin('#3A7A96'), 0.45, bevel=0.003)
M_TRIM = mat('trim_cream', lin('#F2EADB'), 0.5, bevel=0.003)
M_TRIMS = mat('trim_cream_shade', _sh('#F2EADB'), 0.5, bevel=0.003)
M_STRT, M_STRC = mat('awning_teal', lin('#3A86A0'), 0.9, bump=0.2, bscale=400, bevel=0.0, transl=0.1), mat('awning_cream', lin('#F3EAD7'), 0.9, bump=0.2, bscale=400, bevel=0.0, transl=0.1)
M_MUST = mat('mustard', lin('#D9A238'), 0.6, bevel=0.004)
M_LEATH = mat('leather', lin('#A06E47'), 0.55, bevel=0.004)
M_STRAP = mat('strap', lin('#4A3528'), 0.6, bevel=0.0)
M_CASET = mat('case_teal', lin('#5FA3A6'), 0.45, bevel=0.004)
M_IRON = mat('iron', lin('#2B2F31'), 0.4, bevel=0.002)
M_INTT = mat('interior_travel', lin('#F0DDA6'), 0.85, bump=0.3, bscale=200, bevel=0.0)   # My Studio's warm liner
M_FLOORT = mat('floor_travel', lin('#DCC38E'), 0.4, bump=0.15, bscale=30, drift=0.14, dscale=14, wood=True, bevel=0.002)
M_OAKT = mat('oak_travel', lin('#C4A672'), 0.5, bump=0.25, bscale=40, drift=0.16, dscale=7, wood=True, bevel=0.004)
M_BOARD = mat('board_dark', lin('#22272B'), 0.5, bevel=0.002)
M_BRICKC = mat('chimney_brick', rand=shades('#C9A98A', 0.06), rough=0.8, bump=0.4, bscale=140, drift=0.05, dscale=9, bevel=0.003)
M_POTT = mat('chimney_pot', lin('#B86F4C'), 0.7, bevel=0.003)


def emit_only(name, col, strength):
    m = emit(name, col, strength)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (0, 0, 0, 1), 1.0
    return m


M_FLAP = emit_only('flap_amber', (1.0, 0.62, 0.16, 1), 2.2)
M_FLAPW = emit_only('flap_white', (1.0, 0.95, 0.85, 1), 1.4)
M_GLOWW = emit_only('win_glow_travel', (1.0, 0.62, 0.22, 1), 1.1)


GLOBE_E = 0.9


def globe_mat(name='globe', sea='#0F6AD8', land='#D9B868', e=None, scale=2.2, sea_e=None):
    """Ocean blue with sand continents from a thresholded noise (our own abstract map)."""
    m = mat(name, lin(sea), 0.45, bevel=0.0)   # t3: #4F8DB6 washed to (166,169,130) by the room lamp
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    nz, ramp = N.new('ShaderNodeTexNoise'), N.new('ShaderNodeValToRGB')
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = scale, 3
    L.new(N.new('ShaderNodeTexCoord').outputs['Object'], nz.inputs['Vector'])
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = lin(sea)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.56, lin(land)
    L.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    if sea_e:   # r4: own emission colours (sea, land) so the lit glass cannot wash the ocean
        ramp2 = N.new('ShaderNodeValToRGB')
        ramp2.color_ramp.interpolation = 'CONSTANT'
        ramp2.color_ramp.elements[0].color = lin(sea_e[0])
        ramp2.color_ramp.elements[1].position, ramp2.color_ramp.elements[1].color = 0.56, lin(sea_e[1])
        L.new(nz.outputs['Fac'], ramp2.inputs['Fac'])
        L.new(ramp2.outputs['Color'], b.inputs['Emission Color'])
    else:
        L.new(ramp.outputs['Color'], b.inputs['Emission Color'])   # r1: an illuminated desk globe; unlit it read as a ghost behind the glass
    b.inputs['Emission Strength'].default_value = GLOBE_E if e is None else e
    return m


GLOBE_E = 1.4   # r2: deeper sea, dimmer (1.0 sat 0.32 L174): 0.9 washed it into the window glow (box sat 0.29)
WG_SEA, WG_LAND, WG_E = '#00A0E6', '#E9DDBE', 0.65   # r4: ocean (90,150,190) + cream land, 40 L under the glow (r3 '#0030E8' rendered hue 229)
M_GLOBE = globe_mat(sea=WG_SEA, land=WG_LAND, e=WG_E, scale=3.4, sea_e=(WG_SEA, WG_LAND))
_b = next(n for n in M_GLOBE.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')   # r3: dark base, colour from emission only: the warm room lamps washed it lavender
for _l in list(_b.inputs['Base Color'].links):
    M_GLOBE.node_tree.links.remove(_l)
_b.inputs['Base Color'].default_value = (0.01, 0.015, 0.03, 1)
_b.inputs['Specular IOR Level'].default_value = 0.0   # no glossy wash from the warm room


def shell(name, x0, x1, y0, y1, z0, z1, m, ms):
    ob = box((mx((x0 + x1) / 2), my((y0 + y1) / 2), mz((z0 + z1) / 2)), (mz(x1 - x0), mz(y1 - y0), mz(z1 - z0)), m, name=name)
    ob.data.materials.append(ms)
    for p in ob.data.polygons:
        if p.normal.x > 0.9:
            p.material_index = 1
    return ob


def prism(name, pts_yz, x0, x1, m, ms):
    """Extrude a YZ polygon (metres) along X; +X end face in the shade material."""
    bm = bmesh.new()
    a = [bm.verts.new((mx(x0), my(y), mz(z))) for y, z in pts_yz]
    b = [bm.verts.new((mx(x1), my(y), mz(z))) for y, z in pts_yz]
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    n = len(pts_yz)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(name, bm, m)
    ob.data.materials.append(ms)
    for p in ob.data.polygons:
        if p.normal.x > 0.9:
            p.material_index = 1
    return ob


def cutc(target, c, r, depth, rot):
    cb = cyl(c, r, depth, None, seg=32, name='cutter', rot=rot)
    cb.hide_render = True
    md = target.modifiers.new('cut', 'BOOLEAN')
    md.object, md.operation, md.solver = cb, 'DIFFERENCE', 'EXACT'


# ---------------------------------------------------------------- shell: box + gable attic, hollow shop room with warm liner
walls = shell('walls', HX0, HX1, HY0, HY1, 0, EH, M_SAND, M_SANDS)
attic = prism('attic', ((HY0, EH - 0.01), (HY1, EH - 0.01), (RY, RH - 0.02)), HX0, HX1, M_SAND, M_SANDS)
x0, x1, y0, y1, cz = ROOM
c, s = (mx((x0 + x1) / 2), my((y0 + y1) / 2)), (mz(x1 - x0), mz(y1 - y0))
liner = box(c + (mz(cz) / 2,), (s[0] - 0.002, s[1] - 0.002, mz(cz) - 0.004), M_INTT, name='liner')
cut(walls, c + ((mz(cz) - 0.05) / 2,), s + (mz(cz) + 0.05,))
cut(liner, c + ((mz(cz) - 0.056) / 2,), (s[0] - 0.01, s[1] - 0.01, mz(cz) + 0.044))
box(c + ((G - 0.01) / 2,), (s[0] - 0.012, s[1] - 0.012, G - 0.01), M_PLINTH, name='subfloor')
nb = round((y1 - y0) / 0.16)
for i in range(nb):
    w = (s[1] - 0.012) / nb
    box((c[0], my(y0) + 0.006 + (i + 0.5) * w, G - 0.005), (s[0] - 0.012, w - 0.003, 0.01), M_FLOORT, name='board')
SHELLS = [walls, liner]

# ---------------------------------------------------------------- roof: slabs, tile courses on the visible slope, ridge, barge boards
SL = (RY - (HY0 - OV)) / math.cos(PITCH)             # slope length eave edge -> ridge (m)
E0 = Vector((0, HY0 - OV, EH - OV * math.tan(PITCH)))   # front eave edge (x unused)
UP = Vector((0, math.cos(PITCH), math.sin(PITCH)))   # up the front slope
NF = Vector((0, -math.sin(PITCH), math.cos(PITCH)))  # front slope normal
RX0, RX1 = HX0 - OVG, HX1 + OVG
def _rp(v, x):
    return (mx(x), my(v.y), mz(v.z))
mid = E0 + UP * (SL / 2) + NF * (SLT / 2)
box(_rp(mid, (RX0 + RX1) / 2), (mz(RX1 - RX0), mz(SL), mz(SLT)), M_ROOFU, rot=(PITCH, 0, 0), name='roof_front')
E1 = Vector((0, HY1 + OV, E0.z))                     # back slope (hidden): plain slab
UPB, NB_ = Vector((0, -math.cos(PITCH), math.sin(PITCH))), Vector((0, math.sin(PITCH), math.cos(PITCH)))
midb = E1 + UPB * (SL / 2) + NB_ * (SLT / 2)
box(_rp(midb, (RX0 + RX1) / 2), (mz(RX1 - RX0), mz(SL), mz(SLT)), M_TILE_T, rot=(-PITCH, 0, 0), name='roof_back')
TW, TC = 0.30, 0.30                                   # tile width, course pitch (m)
DORMX0, DORMX1 = 2.75, 4.05                           # dormer (m along x); its tiles are skipped
DS0, DS1 = 0.0, 0.0
NCOURSE = int(SL / TC)
for k in range(NCOURSE):
    sv = (k + 0.5) * TC + 0.03
    off = 0.0 if k % 2 == 0 else TW / 2
    x_ = RX0 - off
    while x_ < RX1 - 0.01:
        xa, xb = max(x_, RX0), min(x_ + TW, RX1)
        p = E0 + UP * sv + NF * (SLT + 0.022)
        box(_rp(p, (xa + xb) / 2), (mz(xb - xa - 0.014), mz(TC + 0.05), mz(0.03)), M_TILE_T, rot=(PITCH - R(4), 0, 0), name='tile')
        x_ += TW
cyl((mx((RX0 + RX1) / 2), my(RY), mz(RH + SLT * 0.9)), mz(0.13), mz(RX1 - RX0 + 0.06), M_RIDGE, seg=20, rot=(0, R(90), 0), name='ridge')
for xb_, mt in ((RX0 - 0.03, M_TRIM), (RX1 + 0.03, M_TRIMS)):     # barge boards on both gables
    for e, u_, n_, sg in ((E0, UP, NF, 1), (E1, UPB, NB_, -1)):
        p = e + u_ * (SL / 2) + n_ * 0.02
        box(_rp(p, xb_), (mz(0.07), mz(SL + 0.08), mz(0.26)), mt, rot=(sg * PITCH, 0, 0), name='barge')
box(_rp(E0 + NF * 0.02 + Vector((0, 0, -0.06)), (RX0 + RX1) / 2), (mz(RX1 - RX0 + 0.1), mz(0.05), mz(0.18)), M_TRIM, name='fascia')
box(_rp(E0 + Vector((0, 0.03, 0.06)), (RX0 + RX1) / 2), (mz(RX1 - RX0), mz(0.06), mz(0.04)), M_TEAL, name='gutter')

# dormer: sand cheeks, cream front with a glowing two-pane window, own small tiled gable
DY0 = HY0 + 0.95
DZ0 = EH + (DY0 - HY0) * math.tan(PITCH) - 0.15
DZ1 = DZ0 + 1.0
DRH = DZ1 + 0.42
dorm = shell('dormer', DORMX0, DORMX1, DY0, RY - 0.2, DZ0 - 0.3, DZ1, M_SAND, M_SANDS)
_dg = bmesh.new()                                   # dormer gable volume: triangle (front) extruded back along +Y
_tri = ((DORMX0, DZ1 - 0.01), (DORMX1, DZ1 - 0.01), ((DORMX0 + DORMX1) / 2, DRH))
_a = [_dg.verts.new((mx(x), my(DY0), mz(z))) for x, z in _tri]
_b = [_dg.verts.new((mx(x), my(RY - 0.2), mz(z))) for x, z in _tri]
_dg.faces.new(_a)
_dg.faces.new(_b[::-1])
for i in range(3):
    _dg.faces.new((_a[i], _b[i], _b[(i + 1) % 3], _a[(i + 1) % 3]))
bmesh.ops.recalc_face_normals(_dg, faces=_dg.faces)
finish('dormer_gable', _dg, M_SAND)
DHW = (DORMX1 - DORMX0) / 2 + 0.12
DPA = math.atan2(DRH - DZ1, DHW)
DPL = math.hypot(DHW, DRH - DZ1)
for sgn in (-1, 1):
    cxp = (DORMX0 + DORMX1) / 2 + sgn * DHW / 2
    box((mx(cxp), my((DY0 - 0.15 + RY) / 2), mz((DZ1 + DRH) / 2 + 0.05)), (mz(DPL + 0.06), mz(RY - DY0 + 0.15), mz(0.08)), M_TILE_T, rot=(0, sgn * DPA, 0), name='dormer_roof')
    box((mx(cxp), my(DY0 - 0.17), mz((DZ1 + DRH) / 2 + 0.02)), (mz(DPL + 0.06), mz(0.04), mz(0.16)), M_TRIM, rot=(0, sgn * DPA, 0), name='dormer_barge')
DWX, DWZ, DWW, DWH = (DORMX0 + DORMX1) / 2, DZ0 + 0.55, 0.78, 0.62
cut(dorm, (mx(DWX), my(DY0), mz(DWZ)), (mz(DWW), mz(0.3), mz(DWH)))
box((mx(DWX), my(DY0 - 0.035), mz(DWZ)), (mz(DWW), 0.001, mz(DWH)), emit_only('dormer_glow', (1.0, 0.66, 0.28, 1), 1.6), name='dormer_glow')   # r2: just behind the glass; at +0.08 the roof slab hid it (glass read teal)
for s_ in (-1, 1):
    box((mx(DWX + s_ * (DWW / 2 - 0.03)), my(DY0 - 0.02), mz(DWZ)), (mz(0.06), mz(0.06), mz(DWH)), M_TEAL, name='dormer_frame')
    box((mx(DWX), my(DY0 - 0.02), mz(DWZ + s_ * (DWH / 2 - 0.03))), (mz(DWW), mz(0.06), mz(0.06)), M_TEAL, name='dormer_frame')
box((mx(DWX), my(DY0 - 0.02), mz(DWZ)), (mz(0.04), mz(0.05), mz(DWH)), M_TEAL, name='dormer_mullion')
box((mx(DWX), my(DY0 - 0.04), mz(DWZ)), (mz(DWW), 0.003, mz(DWH)), M_GLASS, name='glass')
box((mx(DWX), my(DY0 - 0.1), mz(DWZ - DWH / 2 - 0.04)), (mz(DWW + 0.16), mz(0.18), mz(0.06)), M_TRIM, name='dormer_sill')

# chimney on the right, a little in front of the ridge
CHX, CHY, CHW = 5.35, 2.75, 0.62
CHZ0 = EH + (CHY - CHW / 2 - HY0) * math.tan(PITCH) - 0.2
box((mx(CHX), my(CHY), mz((CHZ0 + RH + 0.75) / 2)), (mz(CHW), mz(CHW), mz(RH + 0.75 - CHZ0)), M_BRICKC, name='chimney')
box((mx(CHX), my(CHY), mz(RH + 0.79)), (mz(CHW + 0.12), mz(CHW + 0.12), mz(0.08)), M_TRIM, name='chimney_cap')
for dx_ in (-0.13, 0.13):
    cyl((mx(CHX + dx_), my(CHY), mz(RH + 0.95)), mz(0.075), mz(0.26), M_POTT, seg=20, r2=mz(0.06), name='chimney_pot')

# r3: the globe left the roof (it competed with the pin); the plane weathervane stands on the ridge again
VX = HX0 + 0.35
VZ0 = RH + SLT   # vane post foot on the ridge
cyl((mx(VX), my(RY), mz(VZ0 + 0.04)), mz(0.09), mz(0.08), M_IRON, seg=12, name='vane_foot')
cyl((mx(VX), my(RY), mz(VZ0 + 0.5)), mz(0.025), mz(1.0), M_IRON, seg=8, name='vane_post')
for rx_, ry_ in ((R(90), 0), (0, R(90))):
    cyl((mx(VX), my(RY), mz(VZ0 + 0.62)), mz(0.012), mz(0.5), M_IRON, seg=6, rot=(rx_, ry_, 0), name='vane_arm')
PZ = VZ0 + 1.08
PH = R(-30)                                          # plane heading: nose toward +X, a little toward the camera
_pq = lambda dx, dy, dz: (mx(VX) + mz(dx * math.cos(PH) - dy * math.sin(PH)), my(RY) + mz(dx * math.sin(PH) + dy * math.cos(PH)), mz(PZ + dz))
cyl(_pq(0, 0, 0), mz(0.065), mz(0.62), M_TRIM, seg=16, r2=mz(0.035), rot=(0, R(90), PH), name='vane_fuselage')
box(_pq(0.06, 0, 0), (mz(0.14), mz(0.78), mz(0.025)), M_TRIM, rot=(0, 0, PH), name='vane_wing')
box(_pq(-0.27, 0, 0.0), (mz(0.08), mz(0.3), mz(0.02)), M_TRIM, rot=(0, 0, PH), name='vane_tailplane')
box(_pq(-0.27, 0, 0.08), (mz(0.1), mz(0.02), mz(0.16)), M_MUST, rot=(0, 0, PH), name='vane_fin')
cyl(_pq(0.33, 0, 0), mz(0.02), mz(0.03), M_IRON, seg=8, rot=(0, R(90), PH), name='vane_spinner')
box(_pq(0.345, 0, 0), (mz(0.012), mz(0.26), mz(0.03)), M_IRON, rot=(0, 0, PH), name='vane_prop')

# ---------------------------------------------------------------- front: windows, door, awning, departures board, globe
def win(side, u0, u1, z0, z1, nv=0, nh=0):
    P, S = side
    u, z, w, h = mx((u0 + u1) / 2), mz((z0 + z1) / 2), mz(u1 - u0), mz(z1 - z0)
    if side is SIDE:
        u = my((u0 + u1) / 2)
    for t_ in SHELLS:
        cut(t_, P(u, -TH / 2, z), S(w, 0.12, h))
    t = mz(0.07)
    for s in (-1, 1):
        box(P(u + s * (w / 2 - t / 2), -0.006, z), S(t, mz(0.08), h), M_TEAL, name='win_frame')
        box(P(u, -0.006, z + s * (h / 2 - t / 2)), S(w, mz(0.08), t), M_TEAL, name='win_frame')
    for i in range(1, nv + 1):
        box(P(u - w / 2 + i * w / (nv + 1), -0.006, z), S(t * 0.6, mz(0.06), h), M_TEAL, name='win_mullion')
    for i in range(1, nh + 1):
        box(P(u, -0.006, z - h / 2 + i * h / (nh + 1)), S(w, mz(0.06), t * 0.6), M_TEAL, name='win_transom')
    box(P(u, -0.012, z), S(w, 0.003, h), M_GLASS, name='glass')
    box(P(u, mz(0.08), z - h / 2 - mz(0.04)), S(w + mz(0.16), mz(0.16), mz(0.07)), M_TRIM if side is FRONT else M_TRIMS, name='sill')
    return u, z, w, h


WL = win(FRONT, WINL[0], WINL[1], ZF + WZ0, ZF + WZ1, nv=0, nh=0)   # r1: no mullion, it split the globe
WR = win(FRONT, WINR[0], WINR[1], ZF + WZ0, ZF + WZ1, nv=1, nh=0)
glint(FRONT, WL[0] - WL[2] * 0.28, WL[1], WL[2] / 3, WL[3], bw=0.045)   # r3: streak moved off the globe
glint(FRONT, WR[0], WR[1], WR[2] / 3, WR[3], bw=0.045)
P, S = FRONT
for t_ in SHELLS:                                    # door opening
    cut(t_, P(mx(DOORX), -TH / 2, G + mz(DOORH / 2)), S(mz(DOORW), 0.12, mz(DOORH)))
for s in (-1, 1):
    box(P(mx(DOORX + s * (DOORW / 2 + 0.04)), mz(0.03), G + mz((DOORH + 0.08) / 2)), S(mz(0.08), mz(0.06), mz(DOORH + 0.08)), M_TRIM, name='door_frame')
box(P(mx(DOORX), mz(0.03), G + mz(DOORH + 0.04)), S(mz(DOORW + 0.16), mz(0.06), mz(0.08)), M_TRIM, name='door_frame')
M_DOORT = mat('door_teal', lin('#6EC2FA'), 0.45, bevel=0.003)   # r5: #66BEF4 drifted to (67,117,115) beside the warm r4 paving; target (76,125,127)   # r2: M_TEAL under the warm door spill rendered hue 155; #3F9CB4 gave 161, #4A8FE0 200
box(P(mx(DOORX), mz(-0.05), G + mz(DOORH / 2)), S(mz(DOORW), mz(0.06), mz(DOORH)), M_DOORT, name='door_leaf')
box(P(mx(DOORX), mz(-0.018), G + mz(1.45)), S(mz(0.56), mz(0.01), mz(0.9)), glow(mat('door_glass', lin('#E4D8C0'), 0.35, bevel=0.002), (1.0, 0.80, 0.52, 1), 0.14), name='door_glass')
for zz in (0.35, 0.75):                              # two raised panels under the glass
    box(P(mx(DOORX), mz(-0.015), G + mz(zz)), S(mz(0.6), mz(0.02), mz(0.3)), M_DOORT, name='door_panel')
cyl(P(mx(DOORX + 0.34), mz(-0.01), G + mz(1.0)), mz(0.04), mz(0.06), M_BRASS, seg=12, rot=(R(90), 0, 0), name='door_knob')
box((mx(DOORX), my(HY0 - 0.2), mz(0.085)), (mz(DOORW + 0.5), mz(0.4), mz(0.17)), M_STEP, name='door_step')

# striped awning over the whole shop front: 0.5 m deep, scalloped valance, iron arms
AWX0, AWX1 = 0.75, 6.05
NS = 18
AWA = math.atan2(0.2, AWD)                            # 0.2 m fall over 0.5 m
for i in range(NS):
    sw = (AWX1 - AWX0) / NS
    xc = AWX0 + (i + 0.5) * sw
    m_ = M_STRT if i % 2 == 0 else M_STRC
    box((mx(xc), my(HY0 - AWD / 2), mz(AWZ - 0.1)), (mz(sw), mz(math.hypot(AWD, 0.2)), mz(0.025)), m_, rot=(AWA, 0, 0), name='awning')
    box((mx(xc), my(HY0 - AWD), mz(AWZ - 0.2 - 0.08)), (mz(sw), mz(0.02), mz(0.16)), m_, name='valance')
    cyl((mx(xc), my(HY0 - AWD), mz(AWZ - 0.2 - 0.16)), mz(sw / 2), mz(0.02), m_, seg=20, rot=(R(90), 0, 0), name='scallop')
for xa in (AWX0 + 0.1, AWX1 - 0.1):
    tube('awning_arm', [[(Vector((mx(xa), my(HY0), mz(AWZ - 0.75))), mz(0.018)), (Vector((mx(xa), my(HY0 - AWD + 0.03), mz(AWZ - 0.22))), mz(0.018))]], M_IRON)

# departures board behind the right window: dark split-flap panel, header in white, 4 amber rows
BW, BH = 1.2, 0.66
BXc, BYc, BZc = (WINR[0] + WINR[1]) / 2, HY0 + 0.16, ZF + 1.28   # t2: higher/deeper sat behind the awning
box((mx(BXc), my(BYc), mz(BZc)), (mz(BW + 0.06), mz(0.04), mz(BH + 0.06)), M_TEAL, name='board_frame')
box((mx(BXc), my(BYc - 0.025), mz(BZc)), (mz(BW), mz(0.01), mz(BH)), M_BOARD, name='board')
for hx in (-0.3, 0.3):
    cyl((mx(BXc + hx), my(BYc), mz((BZc + BH / 2 + ROOM[4]) / 2)), mz(0.008), mz(ROOM[4] - BZc - BH / 2), M_IRON, seg=6, name='board_wire')
box((mx(BXc - 0.2), my(BYc - 0.032), mz(BZc + BH / 2 - 0.08)), (mz(0.62), mz(0.004), mz(0.06)), M_FLAPW, name='flap_head')
rng_b = random.Random(11)
for r_ in range(4):
    zr = BZc + BH / 2 - 0.2 - r_ * 0.125
    xs = BXc - BW / 2 + 0.08
    for k in range(9):
        if k in (3, 7):
            xs += 0.06
            continue
        fw = 0.085
        box((mx(xs + fw / 2), my(BYc - 0.032), mz(zr)), (mz(fw - 0.012), mz(0.004), mz(0.075)), M_FLAP if k < 7 or rng_b.random() < 0.5 else M_FLAPW, name='flap')
        xs += fw + 0.012
box((mx(BXc), my(BYc + 0.75), mz(ZF + 0.45)), (mz(1.5), mz(0.5), mz(0.9)), M_OAKT, name='counter')

# globe on a stand behind the left window
GLX, GLY, GLZ, GLR = (WINL[0] + WINL[1]) / 2, HY0 + 0.32, ZF + 0.96, 0.36   # r4: 0.12 lower + nearer the glass, clear of the lowered awning   # t2: was 0.6 deep at 1.38: top half behind the awning
_g = bmesh.new()
bmesh.ops.create_uvsphere(_g, u_segments=40, v_segments=24, radius=mz(GLR))
gob = finish('globe', _g, M_GLOBE, (mx(GLX), my(GLY), mz(GLZ)), (R(23.4), 0, R(30)), smooth=10 ** 6)
tube('globe_ring', [[(Vector((mx(GLX) + mz(GLR + 0.04) * math.cos(R(a_)) * math.cos(R(-45)), my(GLY) + mz(GLR + 0.04) * math.cos(R(a_)) * math.sin(R(-45)),
                             mz(GLZ) + mz(GLR + 0.04) * math.sin(R(a_)))), mz(0.026)) for a_ in range(-110, 111, 10)]], M_BRASS)   # r4: 0.012 did not read
cyl((mx(GLX), my(GLY), mz(GLZ - GLR - 0.25)), mz(0.045), mz(0.45), M_BRASS, seg=12, name='globe_stem')
cyl((mx(GLX), my(GLY), mz(ZF + 0.46)), mz(0.17), mz(0.05), M_BRASS, seg=24, name='globe_foot')
cyl((mx(GLX), my(GLY), mz(ZF + 0.22)), mz(0.22), mz(0.44), M_OAKT, seg=24, r2=mz(0.16), name='globe_plinth')

# ---------------------------------------------------------------- side (+X, shade): shuttered window + round gable window
SWY0, SWY1 = 2.6, 3.8
M_LOUV = mat('louvre_gap', lin('#0C1518'), 0.8, bevel=0.0)   # r2: dark slat gaps (building p1 was 27, want 18-22)
SW = win(SIDE, SWY0, SWY1, ZF + 0.8, ZF + 2.2, nv=1)
P, S = SIDE
for s in (-1, 1):                                    # open louvred shutters
    uc = my((SWY0 + SWY1) / 2) + s * (mz((SWY1 - SWY0) / 2) + mz(0.33))
    box(P(uc, mz(0.03), mz(ZF + 1.5)), S(mz(0.6), mz(0.04), mz(1.44)), M_TEAL, name='shutter')
    for k in range(9):
        box(P(uc, mz(0.055), mz(ZF + 0.92 + k * 0.145)), S(mz(0.52), mz(0.012), mz(0.035)), M_LOUV, name='louvre')
tube('oculus_ring', [[(Vector((mx(HX1) + 0.004, my(RY) + mz(0.38) * math.cos(R(a_)), mz(RH - 1.05) + mz(0.38) * math.sin(R(a_)))), mz(0.05)) for a_ in range(0, 361, 10)]], M_TRIMS)
cutc(attic, (mx(HX1), my(RY), mz(RH - 1.05)), mz(0.34), mz(0.3), (0, R(90), 0))
cyl((mx(HX1) - mz(0.08), my(RY), mz(RH - 1.05)), mz(0.35), 0.002, M_GLOWW, seg=40, rot=(0, R(90), 0), name='oculus_glow')
for rot_ in ((R(90), 0, 0), (0, 0, 0)):
    box((mx(HX1) + 0.006, my(RY), mz(RH - 1.05)), (mz(0.03), mz(0.7) if rot_[0] else mz(0.04), mz(0.04) if rot_[0] else mz(0.7)), M_TRIMS, name='oculus_cross')

# room lights (warm, low watts as in My Studio)
ROOM_COL = (1.0, 0.94, 0.36)
for lx, ly, lz, lw in ((1.7, 2.7, 2.7, 3.5), (5.1, 2.1, 2.7, 5.0), (3.4, 3.4, 2.8, 3.0), (5.7, 3.2, 2.6, 2.5)):
    room_light((mx(lx), my(ly), mz(lz)), lw)

# ---------------------------------------------------------------- outside: paving, lawn with palm + deck chair, props
LX0, LX1, LY0, LY1, KW = -0.9, 2.3, -3.45, -1.05, 0.08
NB, CELL = 46, 0.046


def infield(i, j):
    if not (0 <= i < NB and 0 <= j < NB):
        return False
    x, y = ((i + 0.5 - NB / 2) * CELL - BX0) / MU, ((j + 0.5 - NB / 2) * CELL - BY0) / MU
    inr = lambda r: r[0] < x < r[1] and r[2] < y < r[3]
    return not (inr((HX0, HX1, HY0, HY1)) or inr((LX0 - KW, LX1 + KW, LY0 - KW, LY1 + KW)) or inr((DOORX - DOORW / 2 - 0.25, DOORX + DOORW / 2 + 0.25, HY0 - 0.4, HY0)))


M_BRICK = mat('brick_travel', rand=shades('#C1C1C0', 0.03), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9, fine=0.12,
              pores=0.3, pscale=40, bevel=0.004)   # My Studio's paving recipe   # r5: neutral, target (224,210,197) sat 0.12 beside Studio (226,214,202); +-6 L (r4 #BEAC9B 0.07 read peach)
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
_pm = lambda v, o: v + o / MU
ground.GRASS_HEX, ground.SOIL_HEX = '#B4D4B0', '#A4C0A8'   # My Studio r5 lawn, +4 (its shade read 29 L dark)
make_grass([(_pm(x, BX0), _pm(y, BY0)) for x, y in ((LX0, LY0), (LX1, LY0), (LX1, LY1), (LX0, LY1))], height=0.05, margin=0.03)
for x0_, x1_, y0_, y1_ in ((LX0 - KW, LX1 + KW, LY0 - KW, LY0), (LX0 - KW, LX1 + KW, LY1, LY1 + KW), (LX0 - KW, LX0, LY0, LY1), (LX1, LX1 + KW, LY0, LY1)):
    box((mx((x0_ + x1_) / 2), my((y0_ + y1_) / 2), mz(0.035)), (mz(x1_ - x0_), mz(y1_ - y0_), mz(0.07)), M_TRIM, name='lawn_kerb')

# palm: leaning ringed trunk, 9 arching fronds of leaflets (own build)
PALM_FILL = 2.0
M_PALMT = mat('palm_trunk', lin('#9C8A74'), 0.9, bump=0.9, bscale=60, drift=0.2, dscale=20, bevel=0.0)
M_PALM = mat('palm_leaf', rand=shades('#437626', 0.10), rough=0.55, bevel=0.0, island=True, hue=0.012, transl=0.0)   # r3: was #74B266 at 0.45 (pale top, (46,78,7) underside)   # r2: #6FA070 at 0.45 matched the lawn
PALM = (-0.15, -2.55)
PTH = 3.3                                            # trunk height (m)
_tp = lambda t: Vector((mx(PALM[0] + 0.55 * t * t), my(PALM[1] + 0.2 * t * t), mz(0.05 + PTH * t)))
tube('palm_trunk', [[(_tp(k / 12), mz(0.16 - 0.07 * k / 12)) for k in range(13)]], M_PALMT)
for k in range(1, 12):
    cyl(tuple(_tp(k / 12)), mz(0.17 - 0.07 * k / 12), mz(0.05), M_PALMT, seg=14, name='palm_ring')
TOP = _tp(1.0)
V, F, VB, FB = [], [], [], []
prng = random.Random(5)
for fi in range(9):   # r3: each frond its own length, droop and twist; leaflets irregular, some missing or short
    a_ = fi * 2 * math.pi / 9 + prng.uniform(-0.25, 0.25)
    d = Vector((math.cos(a_), math.sin(a_), 0))
    sd = Vector((-d.y, d.x, 0))
    Lf = mz(1.5 * prng.uniform(0.8, 1.2))
    rise = 0.65 + prng.uniform(-0.17, 0.17)          # about +-10 deg at the base
    sag = 1.25 * prng.uniform(0.82, 1.18)
    tw = prng.uniform(-0.45, 0.45)                    # twist (rad) reached at the tip
    NSEG = 22
    spine = [TOP + d * Lf * (t - 0.12 * t * t) + Vector((0, 0, Lf * (rise * t - sag * t * t))) for t in (i / NSEG for i in range(NSEG + 1))]
    for i in range(1, NSEG + 1):
        t = i / NSEG
        p, q = spine[i - 1], spine[i]
        for s_ in (-1, 1):
            if prng.random() < 0.11:
                continue                              # torn / missing leaflet
            j = prng.uniform(-0.35, 0.35)
            p_ = p + (q - p) * j
            ll = (mz(0.5) * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.7 + mz(0.05)) * prng.uniform(0.7, 1.1)
            tip = p_ + sd * s_ * ll + (q - p).normalized() * ll * 0.55 + Vector((0, 0, -ll * 0.7 + s_ * ll * math.sin(tw * t)))
            VV, FF = (VB, FB) if t < 0.28 else (V, F)
            b0 = len(VV)
            VV += [tuple(p_), tuple(p_ + (q - p) * 0.55), tuple(tip + (q - p) * 0.2), tuple(tip)]
            FF.append((b0, b0 + 1, b0 + 2, b0 + 3))
    tube('palm_rib', [[(v, mz(0.025 * (1 - 0.6 * k / NSEG))) for k, v in enumerate(spine)]], M_PALMT)
M_PALMB = mat('palm_leaf_base', rand=shades('#62804E', 0.08), rough=0.6, bevel=0.0, island=True, hue=0.012, transl=0.0)   # r3: darker frond base
for nm_, VV, FF, mm in (('palm_fronds', V, F, M_PALM), ('palm_fronds_base', VB, FB, M_PALMB)):
    _me = bpy.data.meshes.new(nm_)
    _me.from_pydata(VV, [], FF)
    _me.materials.append(mm)
    _po = bpy.data.objects.new(nm_, _me)
    _po.modifiers.new('solid', 'SOLIDIFY').thickness = mz(0.02)
    sc.collection.objects.link(_po)
for _m in (M_PALM, M_PALMB):   # r3: faint cool self-fill: shaded fronds were (75,93,15) sat 0.84, want (82,108,58); barely moves the lit side
    _b = next(n for n in _m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    _b.inputs['Emission Color'].default_value, _b.inputs['Emission Strength'].default_value = (0.022, 0.03, 0.03, 1), PALM_FILL
    _b.inputs['Specular IOR Level'].default_value = 0.15   # r3: the glossy sky sheen bleached the lit tops
M_COCO = mat('coconut', lin('#86705A'), 0.6, bevel=0.0)
for k in range(3):                                   # r3: three coconuts tucked under the crown
    a_ = R(-45 + (k - 1) * 34)   # r4: on the camera side, out of the frond shadow (r3 hid them in the crown)
    _s = bmesh.new()
    bmesh.ops.create_uvsphere(_s, u_segments=14, v_segments=10, radius=mz(0.15))
    finish('coconut', _s, M_COCO, tuple(TOP + Vector((mz(0.31) * math.cos(a_), mz(0.31) * math.sin(a_), -mz(0.52 + 0.07 * (k == 1))))), smooth=10 ** 6)

# striped deck chair on the lawn, facing the camera side
DCX, DCY = 1.25, -2.05
DCA = R(-20)
_dc = lambda dx, dy, dz: (mx(DCX + dx * math.cos(DCA) - dy * math.sin(DCA)), my(DCY + dx * math.sin(DCA) + dy * math.cos(DCA)), mz(0.06 + dz))
CANA = R(52)                                         # canvas lean from vertical... back toward +y
for i in range(5):
    dx = -0.24 + i * 0.12
    box(_dc(dx, 0.12, 0.55), (mz(0.12), mz(0.04), mz(0.95)), M_STRT if i % 2 == 0 else M_STRC, rot=(-CANA, 0, DCA), name='chair_canvas')
for s_ in (-1, 1):
    tube('chair_frame', [[(Vector(_dc(s_ * 0.32, -0.3, 0.0)), mz(0.025)), (Vector(_dc(s_ * 0.32, 0.5, 0.9)), mz(0.025))],
                         [(Vector(_dc(s_ * 0.30, 0.55, 0.0)), mz(0.025)), (Vector(_dc(s_ * 0.30, -0.1, 0.55)), mz(0.025))]], M_OAKT)
tube('chair_bar', [[(Vector(_dc(-0.32, -0.25, 0.42)), mz(0.022)), (Vector(_dc(0.32, -0.25, 0.42)), mz(0.022))]], M_OAKT)

# suitcases stacked right of the door (tan leather, mustard, teal hat box), straps + handles
SCX, SCY = 4.12, HY0 - 0.42
def suitcase(cx, cy, z0, w, d, h, m, rot=0.0):
    bevel_mod(box((mx(cx), my(cy), mz(z0 + h / 2)), (mz(w), mz(d), mz(h)), m, rot=(0, 0, rot), name='suitcase'), mz(0.03), 3)
    for dx in (-w * 0.28, w * 0.28):
        ox, oy = dx * math.cos(rot), dx * math.sin(rot)
        box((mx(cx + ox), my(cy + oy), mz(z0 + h / 2)), (mz(0.05), mz(d + 0.015), mz(h + 0.015)), M_STRAP, rot=(0, 0, rot), name='strap')
    tube('handle', [[(Vector((mx(cx - 0.09 * math.cos(rot)), my(cy - 0.09 * math.sin(rot)), mz(z0 + h))), mz(0.015)),
                     (Vector((mx(cx - 0.06 * math.cos(rot)), my(cy - 0.06 * math.sin(rot)), mz(z0 + h + 0.06))), mz(0.015)),
                     (Vector((mx(cx + 0.06 * math.cos(rot)), my(cy + 0.06 * math.sin(rot)), mz(z0 + h + 0.06))), mz(0.015)),
                     (Vector((mx(cx + 0.09 * math.cos(rot)), my(cy + 0.09 * math.sin(rot)), mz(z0 + h))), mz(0.015))]], M_STRAP)


suitcase(SCX, SCY, 0.0, 0.72, 0.30, 0.50, M_LEATH, R(4))
suitcase(SCX + 0.02, SCY + 0.02, 0.50, 0.58, 0.26, 0.38, M_MUST, R(-6))
cyl((mx(SCX - 0.02), my(SCY + 0.02), mz(0.88 + 0.13)), mz(0.19), mz(0.26), M_CASET, seg=28, name='hatbox')
cyl((mx(SCX - 0.02), my(SCY + 0.02), mz(0.88 + 0.27)), mz(0.2), mz(0.03), M_TRIM, seg=28, name='hatbox_lid')

# postcard rack at the left corner: iron post, 3 tiers x 4 faces of cards
PRX, PRY = 0.05, HY0 - 0.55
cyl((mx(PRX), my(PRY), mz(0.8)), mz(0.025), mz(1.6), M_IRON, seg=8, name='rack_post')
cyl((mx(PRX), my(PRY), mz(0.02)), mz(0.2), mz(0.04), M_IRON, seg=16, name='rack_foot')
CARDS = [mat('card_%d' % i, lin(h), 0.7, bevel=0.0) for i, h in enumerate(('#7DB7DA', '#E8907A', '#E7C35A', '#8CCBB0', '#F3EAD7', '#B79AE0'))]
crng = random.Random(3)
for tier in range(3):
    zt = 0.55 + tier * 0.36
    for f_ in range(4):
        a_ = R(f_ * 90 + 15)
        nrm = Vector((math.cos(a_), math.sin(a_), 0))
        tg = Vector((-nrm.y, nrm.x, 0))
        for c_ in (-1, 0, 1):
            p = Vector((PRX, PRY, 0)) + nrm * 0.13 + tg * c_ * 0.13
            box((mx(p.x), my(p.y), mz(zt + 0.13)), (mz(0.11), mz(0.012), mz(0.16)), CARDS[crng.randrange(6)], rot=(R(-8), 0, a_ - R(90)), name='postcard')
        box((mx(PRX + 0.11 * math.cos(a_)), my(PRY + 0.11 * math.sin(a_)), mz(zt + 0.04)), (mz(0.42), mz(0.02), mz(0.015)), M_IRON, rot=(0, 0, a_ - R(90)), name='rack_shelf')

# terracotta pot with a round bay topiary left of the door
pot(mx(2.72), my(HY0 - 0.32), mz(0.2), mz(0.42), 1600)
plant((mx(2.72), my(HY0 - 0.32), mz(0.95)), mz(0.3), 1800)

# one traveller walking out with a rolling case (people.py 'B'), in the sun
PERS = (4.5, -2.1)   # r4: 0.4 m toward the door, room for the globe + bench plaza (r3 5.3, -1.8)
_r = random.getstate()
person = make_person('B', (mx(PERS[0]), my(PERS[1]), GND), 60, TOWN_SCALE)
random.setstate(_r)
RCX, RCY = PERS[0] + 0.55, PERS[1] + 0.05   # r3: camera side, clear of her legs (was behind her)
bevel_mod(box((mx(RCX), my(RCY), mz(0.06 + 0.3)), (mz(0.4), mz(0.24), mz(0.6)), M_CASET, rot=(R(-12), R(8), R(60)), name='roller'), mz(0.03), 3)
tube('roller_handle', [[(Vector((mx(RCX - 0.05), my(RCY), mz(0.64))), mz(0.012)), (Vector((mx(PERS[0] + 0.24), my(PERS[1] + 0.02), mz(0.84))), mz(0.012))]], M_IRON)

# fingerpost at the front-right corner: oak post, four blank arrow boards pointing different ways (teal, mustard, cream, coral)
FPX, FPY = 7.6, 4.4   # r5: far end of the side-wall paving, clear of the moved globe (pole x>=930)   # r4: to the side-wall corner, so the globe + bench plaza gets the open front-right paving (r3 6.65, -0.45)
_o_fp = set(sc.objects)
M_ARROW = mat('arrow_paint', lin('#2A2F33'), 0.6, bevel=0.0)
M_FPTEAL = mat('finger_teal', lin('#5C9DB8'), 0.55, bevel=0.003)   # r4: #3E8C8F rendered hue 162 in the warm sun; want (70,125,128) hue 182
FPZ = -0.3   # r4: boards 0.3 m lower, clear of the side-window sill
cyl((mx(FPX), my(FPY), mz(1.2 + FPZ / 2)), mz(0.06), mz(2.4 + FPZ), M_OAKT, seg=12, name='finger_post')
cyl((mx(FPX), my(FPY), mz(2.43 + FPZ)), mz(0.08), mz(0.06), M_TRIM, seg=12, name='finger_cap')
for k, (ang, zc, m_) in enumerate(((R(30), 2.15 + FPZ, M_FPTEAL), (R(55), 1.88 + FPZ, M_MUST), (R(10), 1.62 + FPZ, M_TRIM), (R(40), 1.36 + FPZ, mat('coral_arrow', lin('#D9826C'), 0.6, bevel=0.003)))):   # r3: faces turned to the camera
    d = Vector((math.cos(ang), math.sin(ang), 0))
    box((mx(FPX + d.x * 0.42), my(FPY + d.y * 0.42), mz(zc)), (mz(0.78), mz(0.04), mz(0.24)), m_, rot=(0, 0, ang), name='finger_board')
    box((mx(FPX + d.x * 0.45), my(FPY + d.y * 0.45), mz(zc)), (mz(0.44), mz(0.048), mz(0.03)), M_ARROW, rot=(0, 0, ang), name='finger_arrow')   # r2: painted shaft
    _t = bmesh.new()
    _tv = [_t.verts.new(v) for v in ((0, -mz(0.02), -mz(0.12)), (0, -mz(0.02), mz(0.12)), (mz(0.16), -mz(0.02), 0), (0, mz(0.02), -mz(0.12)), (0, mz(0.02), mz(0.12)), (mz(0.16), mz(0.02), 0))]
    for f_ in ((0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)):
        _t.faces.new([_tv[i] for i in f_])
    bmesh.ops.recalc_face_normals(_t, faces=_t.faces)
    finish('finger_tip', _t, m_, (mx(FPX + d.x * 0.81), my(FPY + d.y * 0.81), mz(zc)), (0, 0, ang))

# r2: front-right paving was empty (bright share 6.5% vs 11.1% left): a cream slat bench (mustard pushed it to 18%) and a luggage trolley with two cases
BNX, BNY, BNA = 8.1, -2.5, R(0)   # r3: moved clear of the fingerpost (was 7.35, -2.05)
BNX, BNY, BNA = 6.72, -1.85, R(155)   # r4: back from the lip, turned to face the globe (plaza)
_o_bn = set(sc.objects)
M_CORAL = mat('case_coral', lin('#D9765E'), 0.5, bevel=0.004)
for k in range(3):   # r5: backless 3-slat bench, reads from any side (r4 showed only its backrest)
    box((mx(BNX), my(BNY - 0.155 + k * 0.155), mz(0.43)), (mz(1.5), mz(0.13), mz(0.04)), M_TRIM, name='bench_slat')
for sx_ in (-0.62, 0.62):
    box((mx(BNX + sx_), my(BNY), mz(0.205)), (mz(0.05), mz(0.44), mz(0.41)), M_IRON, name='bench_leg')
suitcase(BNX - 0.35, BNY - 0.04, 0.45, 0.44, 0.24, 0.3, M_CORAL, R(-8))
_rb = Matrix.Translation((mx(BNX), my(BNY), 0)) @ Matrix.Rotation(BNA, 4, 'Z') @ Matrix.Translation((-mx(BNX), -my(BNY), 0))
bpy.context.view_layer.update()   # matrix_world is stale until an update
for _o in set(sc.objects) - _o_bn:
    _o.matrix_world = _rb @ _o.matrix_world
GROUPS = {'bench': set(sc.objects) - _o_bn, 'finger': _o_bn - _o_fp}

# r3 theme shape: a 1.6 m globe sculpture on its brass stand in the front-right paving (trolley removed)
GSX, GSY, GBR = 8.08, 1.25, 0.56
GBZ = 1.65 - GBR - 0.07
GK = 1.4   # r4: 1.4x (78 px -> ~110 at 1200) and out of the corner into the open front-right paving, on a cream step
GSX, GSY, GBR, GBZ = 7.52, -0.17 + 1.6, GBR * GK, GBZ * GK + 0.08   # r5: 1.6 m along the side wall (~80 px up-right), off the house's front corner line
_o_gs = set(sc.objects)
cyl((mx(GSX), my(GSY), mz(0.04)), mz(0.72), mz(0.08), M_TRIM, seg=40, name='sglobe_step')
cyl((mx(GSX), my(GSY), mz(0.08 + 0.14 * GK)), mz(0.36 * GK), mz(0.28 * GK), M_TRIM, seg=32, r2=mz(0.3 * GK), name='sglobe_plinth')
_fz = 0.08 + 0.28 * GK
cyl((mx(GSX), my(GSY), mz(_fz + 0.04 * GK)), mz(0.16 * GK), mz(0.08 * GK), M_BRASS, seg=24, name='sglobe_foot')
cyl((mx(GSX), my(GSY), mz((_fz + GBZ - GBR) / 2 + 0.03)), mz(0.045 * GK), mz(GBZ - GBR - _fz + 0.06), M_BRASS, seg=12, name='sglobe_stem')
_g = bmesh.new()
bmesh.ops.create_uvsphere(_g, u_segments=48, v_segments=28, radius=mz(GBR))
finish('sglobe', _g, globe_mat('globe_sculpt', '#2E7BC6', '#F1E4C2', 0.0, scale=2.2 / GK), (mx(GSX), my(GSY), mz(GBZ)), (R(23.4), 0, R(75)), smooth=10 ** 6)
tube('sglobe_ring', [[(Vector((mx(GSX) + mz(GBR + 0.07) * math.cos(R(a_)) * math.cos(R(0)), my(GSY) + mz(GBR + 0.07) * math.cos(R(a_)) * math.sin(R(0)),
                              mz(GBZ) + mz(GBR + 0.07) * math.sin(R(a_)))), mz(0.03 * GK)) for a_ in range(-120, 121, 8)]], M_BRASS)
GROUPS['globe'] = set(sc.objects) - _o_gs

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
cd.shift_y = SHY   # r3: equal top/bottom margins
cam = bpy.data.objects.new('cam', cd)
tgt = Vector((0, 0, 0.5))
cam.location = tgt + VIEW * 14
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
# ---- end of copy

# ---------------------------------------------------------------- name sign + map pin (after the camera: the pin faces it)
# Sign on the sunlit front band between the awning (3.0 m) and the eave shadow line: warm theme ('cream' = butter ring), pin 'butter'.
SIGN_UNDER = AWZ + 0.66   # r2: was +0.14, the pill sat on the scallops; the sign is now 1.12x
SG = 1.12   # r2: cap 0.38 -> 0.43 m so 'Travel' holds at town size
import signpill
signpill.CAP_M = 0.38 * 1.25   # r3: bigger letters in the same pill (cap 24 px -> ~30)
SIGN = make_sign('Travel', (mx(DOORX), my(HY0), 0.0), 0, TOWN_SCALE * SG, mount='fascia', theme='cream', badge=True,
                 door_top=SIGN_UNDER / SG - 0.30, facade_w=(HX1 - HX0) / SG, roof_z=EH / SG)
PIN = make_pin((mx(DOORX), my(RY), mz(RH + SLT + 0.63)), cm.theme('butter'), TOWN_SCALE, hover=0.75, blob=False)   # r2: 0.75 m higher in all (tip was 18-22 px over the ridge), the blob greyed the ridge
for _n in bpy.data.objects[PIN['halo']].data.materials[0].node_tree.nodes:   # r2: warm, faint halo (120,84,60) at 0.09 instead of (60,50,70) at 0.12
    if _n.type == 'EMISSION':
        _n.inputs['Color'].default_value = lin('#78543C')
    if _n.type == 'MATH':
        _n.inputs[1].default_value = 0.36 * 0.09 / 0.12
link_pins(sc)
_sw, _sc = SIGN['size_m'][0], SIGN['center_m']
VIS_TOP = E0.z - SLT - OV * math.tan(EL) / math.cos(R(45))   # wall height still seen under the eave from the camera
print('SIGN fits %s need %.2f limit %.2f | pill %.2f x %.2f m | underside %.2f top %.2f | awning top %.2f | eave hides wall above %.2f m: margin %.2f' % (
    SIGN['fits'], SIGN['need_m'], SIGN['limit_m'], _sw, SIGN['size_m'][1], _sc - SIGN['size_m'][1] / 2, _sc + SIGN['size_m'][1] / 2, AWZ, VIS_TOP,
    VIS_TOP - (_sc + SIGN['size_m'][1] / 2)))
print('PIN height %.2f m hover %.2f m | ridge %.2f m' % (PIN['height_m'], PIN['hover_m'], RH))

cm.finish(sc, 'travel')  # city mode: save the place and quit (no-op otherwise)

# ---------------------------------------------------------------- self-check + sample polygons
bpy.context.view_layer.update()
_solid = [o for o in sc.objects if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render and o.name != 'floor'
          and not o.name.startswith(('glint', 'cutter')) and not o.get('pin_part')]
off = [(o.name, round(max(max(abs((o.matrix_world @ Vector(c)).x), abs((o.matrix_world @ Vector(c)).y)) for c in o.bound_box), 3)) for o in _solid]
off = [t for t in off if t[1] > 1.1005 + (mz(0.2) if t[0].startswith('palm') else 0)]   # the palm crown may overhang 0.2 m (as My Studio's tree)
assert not off, "parts hang off the plate: %s" % off[:6]
_pz = [(o.matrix_world @ Vector(c)).z for o in person.children_recursive if o.type == 'MESH' for c in o.bound_box]
_ppm = RES / OSC * MU * math.cos(EL)
print('PERSON %.2f m = %.0f px | door %.2f m = %.0f px | ridge %.2f m | footprint %.1f x %.1f' % ((max(_pz) - GND) / MU, (max(_pz) - GND) / MU * _ppm, DOORH, DOORH * _ppm, RH, HX1 - HX0, HY1 - HY0))


def _px(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [v.x * RES, (1 - v.y) * RES]


def _q(side, u0, u1, z0, z1, n=0.0):
    P = side[0]
    f = mx if side is FRONT else my
    return [_px(P(f(u), n, mz(z))) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]


def _g(x0, x1, y0, y1, z):
    return [_px((mx(x), my(y), z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def _slope(x0, x1, s0, s1):
    return [_px(_rp(E0 + UP * s_ + NF * (SLT + 0.04), x_)) for x_, s_ in ((x0, s0), (x1, s0), (x1, s1), (x0, s1))]


# every visible object's screen bbox, to check nothing clips the frame
_bb = []
for o in sc.objects:
    if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render and o.name != 'floor' and not o.name.startswith(('glint', 'cutter')):
        for c in o.bound_box:
            _bb.append(_px(o.matrix_world @ Vector(c)))
_xs, _ys = [p[0] for p in _bb], [p[1] for p in _bb]
print('FRAME bbox x %.0f..%.0f y %.0f..%.0f of %d' % (min(_xs), max(_xs), min(_ys), max(_ys), RES))
px = {'wallF': _q(FRONT, 0.55, 1.2, 3.2, 3.7), 'wallF2': _q(FRONT, 5.9, 6.3, 0.9, 2.2), 'wallS': _q(SIDE, 4.2, 5.1, 2.6, 4.2), 'wallS2': _q(SIDE, 1.3, 2.3, 0.8, 2.4),
      'gable': _q(SIDE, 2.4, 4.0, 4.7, 5.0), 'roof': _slope(0.6, 2.4, 0.8, 2.6), 'roofR': _slope(4.2, 6.6, 0.6, 1.6),
      'awnT': _q(FRONT, 1.4, 1.65, 2.82, 2.9, mz(0.3)), 'door': _q(FRONT, DOORX - 0.4, DOORX - 0.32, ZF + 0.2, ZF + 1.8, mz(0.06)),
      'glassL': _q(FRONT, WINL[0] + 0.1, WINL[0] + 0.6, ZF + WZ0 + 0.1, ZF + WZ0 + 0.6, mz(0.02)), 'glassR': _q(FRONT, WINR[1] - 0.45, WINR[1] - 0.12, ZF + WZ0 + 0.1, ZF + WZ0 + 0.5, mz(0.02)),
      'board': [_px((mx(BXc + sx * BW / 2), my(BYc - 0.03), mz(BZc + sz * BH / 2))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
      'globe': [_px((mx(GLX), my(GLY), mz(GLZ))), GLR * MU * RES / OSC], 'sidewin': _q(SIDE, SWY0 + 0.1, SWY1 - 0.1, ZF + 0.9, ZF + 2.1, mz(0.02)),
      'oculus': [_px((mx(HX1), my(RY), mz(RH - 1.05))), 0.3 * MU * RES / OSC], 'dormer': [_px((mx(DWX), my(DY0 - 0.05), mz(DWZ))), 0.25 * MU * RES / OSC],
      'lawn': _g(-0.2, 0.9, -3.3, -2.8, mz(0.09)), 'paving': _g(6.6, 8.4, -2.6, -1.2, GND), 'paving2': _g(5.6, 6.6, -3.5, -2.9, GND), 'pavingS': _g(7.0, 8.4, 2.0, 4.5, GND),
      'palm': [_px(tuple(TOP)), 1.1 * MU * RES / OSC], 'person': _px((mx(PERS[0]), my(PERS[1]), mz(0.9))),
      'finger': _px((mx(FPX + 0.3), my(FPY), mz(1.88))), 'suitcase': _px((mx(SCX), my(SCY - 0.15), mz(0.25))), 'mustard': _px((mx(SCX), my(SCY - 0.13), mz(0.7))),
      'sign': _q(FRONT, DOORX - _sw / 2, DOORX + _sw / 2, _sc - 0.35, _sc + 0.35, mz(0.22)), 'ppm': RES / OSC * MU,
      'sglobe': [_px((mx(GSX), my(GSY), mz(GBZ))), GBR * MU * RES / OSC], 'frame_bbox': [min(_xs), min(_ys), max(_xs), max(_ys)], 'floor_lit': _px((-0.26, -1.86, FLOOR_Z)),
      'building': [_px(p) for p in ((mx(HX0), my(HY0), 0), (mx(HX1), my(HY0), 0), (mx(HX1), my(HY1), 0), (mx(HX1), my(HY1), mz(EH)), (mx(HX1), my(RY), mz(RH)),
                                    (mx(HX0), my(RY), mz(RH)), (mx(HX0), my(HY0), mz(EH)))]}
px['sign_info'] = dict(fits=SIGN['fits'], need=SIGN['need_m'], limit=SIGN['limit_m'], roof_clear=SIGN['roof_clear_m'], door_gap=SIGN['door_gap_m'])
GROUPS['person'] = set(person.children_recursive) | {o for o in sc.objects if o.name.startswith(('roller', 'roller_handle'))}
def _gbox(obs):
    dg, P = bpy.context.evaluated_depsgraph_get(), []
    for o in obs:
        if o.type == 'MESH':
            P += [_px(o.matrix_world @ v.co) for v in o.evaluated_get(dg).data.vertices]
        elif o.type in ('CURVE', 'FONT'):
            P += [_px(o.matrix_world @ Vector(c)) for c in o.bound_box]
    return [min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)]
px['props'] = {k: _gbox(v) for k, v in GROUPS.items()}
px['plate'] = [_px((x_, y_, GND)) for x_, y_ in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1))]
px['coco'] = [_px(o.matrix_world.translation) + [mz(0.12) * RES / OSC] for o in sc.objects if o.name.startswith('coconut')]
px['fp_boards'] = [_px(o.matrix_world.translation) for o in sc.objects if o.name.startswith('finger_board')]
print('PROPS', {k: [round(c) for c in v] for k, v in px['props'].items()})
json.dump(px, open(OUT + '.json', 'w'))
if SAMPLES == 0:   # check mode: every prop face in px, for silhouette gap checks
    _dg = bpy.context.evaluated_depsgraph_get()
    json.dump({k: [[_px(o.matrix_world @ me.vertices[i].co) for i in f.vertices] for o in v if o.type in ('MESH', 'CURVE')
                   for me in [o.evaluated_get(_dg).to_mesh()] for f in me.polygons] for k, v in GROUPS.items()}, open(OUT + '.faces.json', 'w'))
    print('CHECK ONLY: no render')
    sys.exit(0)
if MODE.startswith('b:'):
    _b = [float(v) for v in MODE[2:].split(',')]
    sc.render.use_border, sc.render.use_crop_to_border = True, False
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = _b[0], _b[2], 1 - _b[3], 1 - _b[1]

bpy.ops.render.render(write_still=True)
