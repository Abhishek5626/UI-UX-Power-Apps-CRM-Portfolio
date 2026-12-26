# Isometric diorama: MY STUDIO, the client's own landmark (a small design studio) on its own base plate. Quality bar: ref/user_10.jpg.
# Run: blender -b -P diorama_studio.py -- <abs out.png> <samples> [size] [b:x0,y0,x1,y1]     (samples 0 = geometry checks only, no render)
# Also writes <out>.json with pixel polygons of named surfaces (for measuring).
# COPY of diorama_nike.py: the shared rig (render, grade, camera, backdrop, sun, fill, world, plate, plinth, glass + glow, paving
# recipe, flocked tree) is unchanged, copied verbatim below. New here (block MY STUDIO): two-volume shell, timber cladding, studio
# window + interior, deck, lawn (ground.py), stones, planters, sign (signpill.py), pin (pin.py), one person (people.py).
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

# ================================================================ MY STUDIO (new; our own design in the style of ref/user_10 + user_08)
# Measured on the references before modelling (box means, scratchpad studio1/m.py):
#   user_10: white wall shade (154,156,152), front wall (199,191,183), lit top (231,223,214); deck (198,144,92) sat 53; canopy wood
#   (131,93,70); glass glow hue 37-42, near-clip 4% (dim pane) to 57% (lamp pane); gravel (198,172,151); pine (126,122,86).
#   user_08: wall shade (175,172,173), glass (164,137,112) hue 24-29, no clip.  user_05 (LESSONS): lit (235,216,202), shade (123,134,143).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import make_person, SPECS as PSPECS, TOWN_SCALE
from signpill import make_sign
from pin import make_pin, link_pins
from ground import make_grass
MU = TOWN_SCALE / 1.75                      # scene units per metre
BX0, BY0 = -0.80, -0.30                     # building corner (front-left of the footprint) on the plate
mx, my, mz = (lambda v: BX0 + v * MU), (lambda v: BY0 + v * MU), (lambda v: v * MU)   # building metres -> scene
# Two interlocking volumes, footprint 7.0 x 5.5 m. Front = -Y (sunlit), visible side = +X (shade).
WX0, WX1, WY0, WY1, WH = 0.0, 6.0, 0.6, 5.5, 4.2     # tall white volume (sign wall: 6.0 m wide)
CX0, CX1, CY0, CY1, CH = 4.0, 7.0, 0.0, 4.0, 3.2     # lower wood-clad volume, 0.6 m proud of the white front
TH, G, GND = mz(0.2), mz(0.17), 0.008                # wall thickness, interior floor / deck top, paving top
DOORX, DOORW, DOORH = 2.0, 0.9, 2.1                  # glass entrance door on the white front
GLZ = 2.5                                            # studio glazing: floor to 2.5 m
FRONT_W, FRONT_C, SIDE_C, SIDE_W = FR(my(WY0)), FR(my(CY0)), SD(mx(CX1)), SD(mx(WX1))
ROOMS = ((4.2, 6.8, 0.2, 3.8, 2.75), (0.2, 3.8, 0.8, 5.3, 3.7), (3.6, 5.8, 4.2, 5.3, 3.7))   # studio, lobby, back room (x0,x1,y0,y1,ceiling)

# t1: Nike's lit plaster #DCD0CB kept (rendered (238,222,211) there). Shade plaster: between user_05's cool and user_10's neutral.
# r2 PALETTE SPLIT (audit 1: everything sat in hue 22-28). Targets, rendered: wall lit (243,237,229) R-B < 15, shade (160,164,165),
# paving (226,214,200), wood (201,149,94) hue 30, glass (232,203,156) hue 34-40, coral accent, green, pink.
SHADE_TINT = (0.86, 1.0, 1.12)                       # r2: was (0.66, 0.74, 0.82), shade wall rendered (138,138,137)
_sh = lambda h: tuple(c * t for c, t in zip(lin(h)[:3], SHADE_TINT)) + (1,)
WALL_HEX = '#E9EEF9'                                 # r2: was #DCD0CB, rendered (239,221,210) R-B 29
M_WALL = mat('plaster_studio', lin(WALL_HEX), 0.85, bump=0.05, bscale=170, drift=0.02, dscale=5, fine=0.02, fscale=170, rvar=0.06)   # r2: smooth (speckle sd < 2)
M_WALLS = mat('plaster_studio_shade', _sh('#E8E6E3'), 0.85, bump=0.15, bscale=170, drift=0.025, dscale=5, fine=0.06, fscale=170, rvar=0.06)
M_CAP = mat('parapet_cap', lin(WALL_HEX), 0.7, drift=0.02, dscale=6, bevel=0.004)
BLOS_R5, BLOSC_R5 = '#F6DCE6', '#EED8DE'   # r5 target mid (225,190,180), hue 5-10
PAVT_HEX, CORAL_HEX, PARA_HEX, BLOS_HEX, BLOSC_HEX = '#BCC1C9', '#A76861', '#D3D6DB', BLOS_R5, BLOSC_R5   # r5: was '#F6E4F2', '#F0DCDD' (hue 356 lilac); t1: #A85642 door (228,130,95) sat 58, parasol sat 64; blossom #EFA9BB (231,146,139)
M_PAVT = mat('terrace_paver', rand=shades(PAVT_HEX, 0.025), rough=0.8, bump=0.3, bscale=260, drift=0.04, dscale=5, fine=0.05, fscale=160, bevel=0.003)
M_CORAL = mat('coral', lin(CORAL_HEX), 0.7, bevel=0.004)
M_PARA = mat('parasol', lin(PARA_HEX), 0.9, bump=0.2, bscale=400, bevel=0.0, transl=0.1)
M_FROST = mat('frosted', lin('#E9EEF0'), 0.35, bevel=0.002)
M_BLOS = mat('blossom_studio', rand=shades(BLOS_HEX, 0.07), rough=0.6, bevel=0.0, island=True, transl=0.65)   # r4 t3: 0.8 made the shade side darker (L123 vs 127)   # r3: was 0.5 (shade side L114, target 146)
M_BLOSC = mat('blossom_core', lin(BLOSC_HEX), 0.9, bump=0.5, bscale=120, bevel=0.0)
M_GROOVE = mat('clad_groove', lin('#96794F'), 0.8, bevel=0.0)   # c1 (1200 px): what shows in a groove is the slat's own shaded side, L 50 vs 160; slats now 5 mm proud, the groove colour carries the 25 L step   # t1: #7A5E44 + 0.012 proud gave grooves 79 L under the slats (target 25)
M_GROOVES = mat('clad_groove_shade', lin('#B4936E'), 0.8, bevel=0.0)
M_TAN = mat('saddle_tan', lin('#A9744A'), 0.6, bevel=0.003)
M_LSH = emit('desk_lamp', (1.0, 0.72, 0.36, 1), 9.0)
# ---- r3 materials: rail, pale oak, off-white bike, glowing blind, warm frosted door glass (value gradient bottom -> top)
M_RAIL = mat('bal_rail', lin('#8098B0'), 0.5, bevel=0.002)
M_OAK = mat('oak_pale', lin('#D8C2A4'), 0.5, bump=0.25, bscale=40, drift=0.1, dscale=7, wood=True, bevel=0.004)
M_BIKE = mat('bike_white', lin('#CDCDCC'), 0.5, bevel=0.003)
M_TYRE = mat('tyre_tan', lin('#A08C72'), 0.8, bevel=0.0)   # c2: saddle tan on the tyres rendered orange beside the coral door
M_BLIND = emit('blind_glow', (1.0, 0.58, 0.22, 1), 1.3)   # c2: (1.0,0.78,0.48) x 2.4 rendered (244,237,224)   # t1: 1.1 behind a 0.03 deep frame read L110 / black
M_BARKS = mat('bark_studio', lin('#7C7268'), 0.9, bump=0.9, bscale=70, drift=0.25, dscale=30, fine=0.1, fscale=200, bevel=0.0)
FROST_HEX, FROST_LO = '#E4D8C0', 0.60   # t1: #E6DACB / 0.72 gave top (243,226,212), bottom (236,217,201)
M_FROSTG = mat('frosted_warm', lin(FROST_HEX), 0.35, bevel=0.002)
_N, _L = M_FROSTG.node_tree.nodes, M_FROSTG.node_tree.links
_tc, _sx, _mr = _N.new('ShaderNodeTexCoord'), _N.new('ShaderNodeSeparateXYZ'), _N.new('ShaderNodeMapRange')
_L.new(_tc.outputs['Generated'], _sx.inputs['Vector'])
_L.new(_sx.outputs['Z'], _mr.inputs['Value'])
_mr.inputs['To Min'].default_value, _mr.inputs['To Max'].default_value = FROST_LO, 1.0
_L.new(_mr.outputs['Result'], next(n for n in _N if n.type == 'HUE_SAT').inputs['Value'])
M_FROSTG.node_tree.nodes  # (kept alive)


def bal_mat():
    """Balustrade glass: clear, faint green, a little reflection; ordinary transparent shadows (no dark band on the terrace)."""
    m = bpy.data.materials.new('balustrade_glass')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(next(n for n in N if n.type == 'BSDF_PRINCIPLED'))
    tr, gl, mx_ = N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeBsdfGlossy'), N.new('ShaderNodeMixShader')
    tr.inputs['Color'].default_value = (0.84, 0.93, 0.91, 1)
    gl.inputs['Roughness'].default_value = 0.03
    mx_.inputs['Fac'].default_value = 0.10
    L.new(tr.outputs['BSDF'], mx_.inputs[1])
    L.new(gl.outputs['BSDF'], mx_.inputs[2])
    L.new(mx_.outputs['Shader'], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    return m


M_BAL = bal_mat()
M_COP = mat('coping', lin('#EFECE4'), 0.6, drift=0.03, dscale=6, bevel=0.004)
M_COPS = mat('coping_shade', _sh('#EFECE4'), 0.6, drift=0.03, dscale=6, bevel=0.004)
ROOFT_HEX = '#A3A8AE'                                # t1: #9A9A98 rendered warm beige (210,195,179); user_10 roof (231,223,214) sat 7: lighter, bluer base
M_ROOFT = mat('roof_studio', lin(ROOFT_HEX), 0.8, bump=0.3, bscale=260, drift=0.05, dscale=5, fine=0.06, fscale=160, rvar=0.06, bevel=0.003)
# t1: Nike's lit cladding #9E897A rendered pale pink-tan (206,165,137) sat 33 and the deck #93796A (203,160,131) sat 35;
# user_10 deck (198,144,92) sat 53, canopy (131,93,70): half the gap. The shade cladding (143,101,71) already matches the canopy.
CLADL_HEX, CLADSH_HEX, DECK_HEX = '#93764E', '#C2A07C', '#79654A'   # r2: honey, less blue (was #9A7960 / #C29E83 / #8E6F58: rendered hue 24)
M_CLADL = mat('clad_studio', rand=shades(CLADL_HEX, 0.07), rough=0.55, bump=0.2, bscale=40, drift=0.3, dscale=4, fine=0.16, fscale=14, wood=True, bevel=0.004)
M_CLADS = mat('clad_studio_shade', rand=shades(CLADSH_HEX, 0.07), rough=0.55, bump=0.2, bscale=40, drift=0.3, dscale=4, fine=0.16, fscale=14, wood=True, bevel=0.004)
M_DECK = mat('deck_studio', lin(DECK_HEX), 0.5, bump=0.25, bscale=40, drift=0.08, dscale=7, wood=True, bevel=0.004)
M_FRAME = mat('frame_bronze', lin('#322B26'), 0.4, bevel=0.002)   # r2: was #51463E (building p1 27, target 18-22)
M_FLOORW = mat('floor_wood_studio', lin('#DCC38E'), 0.4, bump=0.15, bscale=30, drift=0.14, dscale=14, wood=True, bevel=0.002)   # t2: yellower floor (glass hue 28-35, target 34-40)
M_WOOD = mat('wood_studio', lin('#C4A672'), 0.5, bump=0.25, bscale=40, drift=0.16, dscale=7, wood=True, bevel=0.004)   # c1: desk yellower (bright glass hue 30-33)
INT_HEX = '#F0DDA6'
M_INT = mat('interior_studio', lin(INT_HEX), 0.85, bump=0.3, bscale=200, bevel=0.0)   # r2: was #EED2A6 (glass hue 26-28, target 34-40)
M_SKYL = glow(mat('skylight', lin('#8F8676'), 0.25, bevel=0.002), (1.0, 0.70, 0.36, 1), 0.3)
M_CHAIR = mat('chair_coral', lin('#C9604A'), 0.8, bump=0.3, bscale=400, bevel=0.006)
M_RUGP = mat('rug_blush', lin('#D9A9A0'), 0.95, bump=0.5, bscale=500)
M_CORK = mat('cork', lin('#B88E5C'), 0.9, bump=0.5, bscale=300, bevel=0.0)
STICKY = [mat('sticky_%d' % i, lin(h), 0.7, bevel=0.0) for i, h in enumerate(('#E8C040', '#E07A8C', '#5FB89A', '#8E7CE0', '#E0805A', '#5A9AD8'))]
def emit_only(name, col, strength):
    """Screen pixels: emission on a black, matt base (the room lamp washed emit() colours out to warm white)."""
    m = emit(name, col, strength)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (0, 0, 0, 1), 1.0
    return m


M_SCREEN = emit_only('screen', (0.10, 0.11, 0.16, 1), 0.6)   # r3: dark screen so three pastel blocks read at 300 px
UI_M = [emit_only('ui_%d' % i, c + (1,), 0.8) for i, c in enumerate(((0.15, 0.80, 0.50), (3.0, 0.75, 0.45), (1.5, 0.85, 0.06)))]   # r4: mint, coral, butter   # c4: 2.2 clipped to white


def shell(name, x0, x1, y0, y1, z0, z1, m, ms):
    """Box in building metres with the +X faces in the shade material."""
    ob = box((mx((x0 + x1) / 2), my((y0 + y1) / 2), mz((z0 + z1) / 2)), (mz(x1 - x0), mz(y1 - y0), mz(z1 - z0)), m, name=name)
    ob.data.materials.append(ms)
    for p in ob.data.polygons:
        if p.normal.x > 0.9:
            p.material_index = 1
    return ob


# ---------------------------------------------------------------- shells, parapets, roofs
wallsW = shell('wallsW', WX0, WX1, WY0, WY1, 0, WH - 0.2, M_WALL, M_WALLS)
wallsC = shell('wallsC', CX0, CX1, CY0, CY1, 0, CH - 0.1, M_GROOVE, M_GROOVES)   # r2: the backing shows only in the slat grooves
SHELLS = [wallsW, wallsC]
for x0, x1, y0, y1, cz in ROOMS:
    c, s = (mx((x0 + x1) / 2), my((y0 + y1) / 2)), (mz(x1 - x0), mz(y1 - y0))
    ln = box(c + (mz(cz) / 2,), (s[0] - 0.002, s[1] - 0.002, mz(cz) - 0.004), M_INT, name='liner')   # warm inner skin
    SHELLS.append(ln)
for x0, x1, y0, y1, cz in ROOMS:
    c, s = (mx((x0 + x1) / 2), my((y0 + y1) / 2)), (mz(x1 - x0), mz(y1 - y0))
    for t_ in SHELLS[:2]:
        cut(t_, c + ((mz(cz) - 0.05) / 2,), s + (mz(cz) + 0.05,))
    for t_ in SHELLS[2:]:
        cut(t_, c + ((mz(cz) - 0.056) / 2,), (s[0] - 0.01, s[1] - 0.01, mz(cz) + 0.044))
    box(c + ((G - 0.01) / 2,), (s[0] - 0.012, s[1] - 0.012, G - 0.01), M_PLINTH, name='subfloor')
    nb = round((y1 - y0) / 0.16)
    for i in range(nb):
        w = (s[1] - 0.012) / nb
        box((c[0], my(y0) + 0.006 + (i + 0.5) * w, G - 0.005), (s[0] - 0.012, w - 0.003, 0.01), M_FLOORW, name='board')
# parapets: white rim 0.2 m high on the tall volume (user_10), slim pale coping on the wood volume (the terrace edge)
_r = shell('parapetW', WX0, WX1, WY0, WY1, WH - 0.2, WH, M_WALL, M_WALLS)
cut(_r, (mx((WX0 + WX1) / 2), my((WY0 + WY1) / 2), mz(WH)), (mz(WX1 - WX0 - 0.4), mz(WY1 - WY0 - 0.4), mz(0.6)))
_roofW = box((mx((WX0 + WX1) / 2), my((WY0 + WY1) / 2), mz(WH - 0.2) + 0.002), (mz(WX1 - WX0 - 0.3), mz(WY1 - WY0 - 0.3), 0.004), M_ROOFT, name='roofW')
_r = shell('copingC', CX0 - 0.03, CX1 + 0.03, CY0 - 0.03, CY1 + 0.03, CH - 0.1, CH, M_COP, M_COPS)
cut(_r, (mx((CX0 + CX1) / 2), my((CY0 + CY1) / 2), mz(CH)), (mz(CX1 - CX0 - 0.3), mz(CY1 - CY0 - 0.3), mz(0.5)))
# ---- r2 ROOF TERRACE on the white volume (deck at RZ): pale pavers, white cap, glass balustrade on the two camera-facing edges,
# a real glass skylight over the lobby (2 x 2 pavers), one coral parasol with a table and two chairs. The planter comes with the others.
RZ = WH - 0.2
TNX, TNY = 9, 7
TDX, TDY = (WX1 - WX0 - 0.4) / TNX, (WY1 - WY0 - 0.4) / TNY
SKI, SKJ = (1, 2), (2, 3)                                  # paver cells the skylight takes
SKX, SKY, SKW = WX0 + 0.2 + TDX * 2, WY0 + 0.2 + TDY * 3, 1.0    # skylight centre (m), clear opening
for i in range(TNX):
    for j in range(TNY):
        if i in SKI and j in SKJ:
            continue
        box((mx(WX0 + 0.2 + (i + 0.5) * TDX), my(WY0 + 0.2 + (j + 0.5) * TDY), mz(RZ + 0.02)), (mz(TDX - 0.02), mz(TDY - 0.02), mz(0.03)), M_PAVT, name='paver')
for t_ in (SHELLS[0], SHELLS[3], _roofW):                 # white shell, lobby liner, roof membrane
    cut(t_, (mx(SKX), my(SKY), mz(RZ - 0.15)), (mz(SKW), mz(SKW), mz(0.6)))
for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):         # kerb above the deck + warm shaft lining through the roof slab
    box((mx(SKX + sx * (SKW / 2 + 0.06)), my(SKY + sy * (SKW / 2 + 0.06)), mz(RZ + 0.08)),
        (mz(0.12 if sx else SKW + 0.24), mz(0.12 if sy else SKW + 0.24), mz(0.16)), M_CAP, name='skylight_kerb')
    box((mx(SKX + sx * (SKW / 2 - 0.01)), my(SKY + sy * (SKW / 2 - 0.01)), mz(RZ - 0.14)),
        (mz(0.02 if sx else SKW), mz(0.02 if sy else SKW), mz(0.34)), M_INT, name='skylight_shaft')
box((mx(SKX), my(SKY), mz(RZ + 0.13)), (mz(SKW + 0.02), mz(SKW + 0.02), mz(0.015)), M_GLASS, name='skylight_glass')
for x0, x1, y0, y1 in ((WX0 - 0.03, WX1 + 0.03, WY0 - 0.03, WY0 + 0.23), (WX0 - 0.03, WX1 + 0.03, WY1 - 0.23, WY1 + 0.03),
                       (WX0 - 0.03, WX0 + 0.23, WY0 + 0.23, WY1 - 0.23), (WX1 - 0.23, WX1 + 0.03, WY0 + 0.23, WY1 - 0.23)):
    box((mx((x0 + x1) / 2), my((y0 + y1) / 2), mz(WH + 0.02)), (mz(x1 - x0), mz(y1 - y0), mz(0.04)), M_CAP, name='parapet_cap')
BALH = 0.75                                                # glass above the cap: 0.99 m above the terrace deck
box((mx((WX0 + WX1) / 2), my(WY0 + 0.10), mz(WH + 0.04 + BALH / 2)), (mz(WX1 - WX0 - 0.2), mz(0.02), mz(BALH)), M_BAL, name='balustrade')
box((mx(WX1 - 0.10), my((WY0 + WY1) / 2), mz(WH + 0.04 + BALH / 2)), (mz(0.02), mz(WY1 - WY0 - 0.2), mz(BALH)), M_BAL, name='balustrade')
box((mx((WX0 + WX1) / 2), my(WY0 + 0.10), mz(WH + 0.04 + BALH)), (mz(WX1 - WX0 - 0.16), mz(0.03), mz(0.03)), M_RAIL, name='bal_rail')
box((mx(WX1 - 0.10), my((WY0 + WY1) / 2), mz(WH + 0.04 + BALH)), (mz(0.03), mz(WY1 - WY0 - 0.16), mz(0.03)), M_RAIL, name='bal_rail')
for k in range(5):
    box((mx(WX0 + 0.12 + k * (WX1 - WX0 - 0.22) / 4), my(WY0 + 0.10), mz(WH + 0.04 + BALH / 2)), (mz(0.04), mz(0.04), mz(BALH)), M_STEEL, name='bal_post')
for k in range(1, 5):
    box((mx(WX1 - 0.10), my(WY0 + 0.10 + k * (WY1 - WY0 - 0.2) / 4), mz(WH + 0.04 + BALH / 2)), (mz(0.04), mz(0.04), mz(BALH)), M_STEEL, name='bal_post')
PARA = (4.8, 4.2, 1.0)                                     # parasol x, y, radius (m): back right, clear of the pin from the camera
cyl((mx(PARA[0]), my(PARA[1]), mz(RZ + 1.2)), mz(0.03), mz(2.4), M_STEEL, seg=8, name='parasol_pole')
cyl((mx(PARA[0]), my(PARA[1]), mz(RZ + 2.1 + 0.19)), mz(PARA[2]), mz(0.38), M_PARA, seg=8, r2=mz(0.05), name='parasol')
cyl((mx(PARA[0]), my(PARA[1]), mz(RZ + 2.1 + 0.02)), mz(PARA[2]) + 0.001, mz(0.045), M_CORAL, seg=8, name='parasol_trim')   # r3: cream parasol, thin coral edge
cyl((mx(PARA[0]), my(PARA[1]), mz(RZ + 0.72)), mz(0.36), mz(0.04), M_OAK, seg=24, name='terrace_table')
_wd, M_WOODD = M_WOODD, M_OAK                              # r3: chair() reads M_WOODD; pale oak for the terrace pair only
cyl((mx(PARA[0]), my(PARA[1]), mz(RZ + 0.05)), mz(0.22), mz(0.05), M_FRAME, seg=24, name='parasol_base')
chair(mx(PARA[0] - 0.75), my(PARA[1]), mz(RZ + 0.035), -1)
chair(mx(PARA[0] + 0.72), my(PARA[1]), mz(RZ + 0.035), 1)
M_WOODD = _wd
box((mx((CX0 + CX1) / 2), my((CY0 + CY1) / 2), mz(CH - 0.1) + 0.002), (mz(CX1 - CX0 - 0.2), mz(CY1 - CY0 - 0.2), 0.004), M_ROOFT, name='roofC')


def window(side, u0, u1, z0, z1, nv=0):
    """Opening (building metres along the wall, metres up) through every shell + dark frame + glass (Nike's window())."""
    P, S = side
    u, z, w, h = (u0 + u1) / 2, mz((z0 + z1) / 2), mz(u1 - u0), mz(z1 - z0)
    u = (mx(u) if side in (FRONT_W, FRONT_C) else my(u))
    for t_ in SHELLS:
        cut(t_, P(u, -TH / 2, z), S(w, 0.12, h))
    t = 0.016
    for s in (-1, 1):
        box(P(u + s * (w / 2 - t / 2), -0.02, z), S(t, 0.03, h), M_FRAME)
        box(P(u, -0.02, z + s * (h / 2 - t / 2)), S(w, 0.03, t), M_FRAME)
    for i in range(1, nv + 1):
        box(P(u - w / 2 + i * w / (nv + 1), -0.02, z), S(t * 0.7, 0.018, h), M_FRAME)
    box(P(u, -0.022, z), S(w, 0.004, h), M_GLASS, name='glass')
    return u, z, w, h


ZF = G / MU                                               # floor height in metres
SG = window(SIDE_C, 0.5, 3.6, ZF, ZF + GLZ, nv=3)         # the studio window: 3.1 m wide, floor to 2.5 m, shaded side (glow reads)
FG = window(FRONT_C, 4.45, 6.55, ZF, ZF + GLZ, nv=2)      # its sunlit return on the front
window(FRONT_W, 3.0, 3.45, ZF, ZF + DOORH)                # slim window beside the door
# r3: the back room window (window(SIDE_W, 4.35, 5.15, 0.9, 2.4)) showed only its black frame beside the bay: now a slim glowing pane
WINU = (2.2, 3.7, 3.28, 3.88)                             # r4: 1.5 x 0.6 m (r3: 0.8 x 0.4 m read as a sticker)

M_OAKS = mat('oak_frame_shade', lin('#C8A67C'), 0.55, bump=0.2, bscale=40, drift=0.1, dscale=7, wood=True, bevel=0.003)   # target (150,108,70) in shade


def blind_window(side, u0, u1, z0, z1, new):
    """Glowing pale blind behind the glass (r3). new = also a shallow recess + frame + glass in the solid white wall."""
    P, S = side
    u, z, w, h = my((u0 + u1) / 2), mz((z0 + z1) / 2), mz(u1 - u0), mz(z1 - z0)
    if new:                                               # slim frame, shallow recess: a 0.4 m pane is 24 px high at 1200
        cut(wallsW, P(u, -0.004, z), S(w, 0.012, h))
        t = 0.007
        for s in (-1, 1):
            box(P(u + s * (w / 2 - t / 2), -0.002, z), S(t, 0.012, h), M_OAKS)   # r5: edge oak, was black (51,32,5)
            box(P(u, -0.002, z + s * (h / 2 - t / 2)), S(w, 0.012, t), M_OAKS)
        box(P(u, -0.004, z), S(w, 0.002, h), M_GLASS, name='glass')
    box(P(u, -0.008 if new else -0.027, z), S(w - 0.004, 0.003, h - 0.004), M_BLIND, name='blind')


blind_window(SIDE_W, 4.35, 5.15, 0.9, 2.4, True)         # r3: the back room pane rendered p1 black
WIN_COL, WIN_LO, WIN_HI = (1.0, 0.62, 0.20, 1), 0.78, 1.5   # t1: (1.0,0.62,0.26) 0.95-1.45 gave (228,202,172), 7 L top to bottom
M_WING = emit_only('win_glow', WIN_COL, 1.0)        # glow gradient, darker at the sill
_N, _L = M_WING.node_tree.nodes, M_WING.node_tree.links
_tc, _sx, _mr = _N.new('ShaderNodeTexCoord'), _N.new('ShaderNodeSeparateXYZ'), _N.new('ShaderNodeMapRange')
_L.new(_tc.outputs['Generated'], _sx.inputs['Vector'])
_L.new(_sx.outputs['Z'], _mr.inputs['Value'])
_mr.inputs['To Min'].default_value, _mr.inputs['To Max'].default_value = WIN_LO, WIN_HI
_L.new(_mr.outputs['Result'], next(n for n in _N if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'])


def side_window(side, u0, u1, z0, z1):
    """r4: recessed 0.08 m, oak frame 0.05 m set 0.03 m back, one vertical mullion, glowing pane."""
    P, S = side
    u, z, w, h, d, t = my((u0 + u1) / 2), mz((z0 + z1) / 2), mz(u1 - u0), mz(z1 - z0), mz(0.08), mz(0.05)
    cut(wallsW, P(u, 0, z), S(w, 2 * d, h))
    for s_ in (-1, 1):
        box(P(u + s_ * (w / 2 - t / 2), -mz(0.055), z), S(t, mz(0.05), h), M_OAKS, name='win_frame')
        box(P(u, -mz(0.055), z + s_ * (h / 2 - t / 2)), S(w, mz(0.05), t), M_OAKS, name='win_frame')
    box(P(u, -mz(0.055), z), S(mz(0.04), mz(0.05), h), M_OAKS, name='win_mullion')
    box(P(u, -d + 0.0006, z), S(w, 0.001, h), M_WING, name='win_glow')


side_window(SIDE_W, *WINU)
# r2 entrance: coral frame + coral leaf 0.9 x 2.1 m with a frosted glass panel (was a plain glass pane the colour of the deck)
P, S = FRONT_W
for s in (-1, 1):
    box(P(mx(DOORX + s * (DOORW / 2 + 0.035)), mz(0.03), G + mz((DOORH + 0.07) / 2)), S(mz(0.07), mz(0.06), mz(DOORH + 0.07)), M_CORAL, name='door_frame')
box(P(mx(DOORX), mz(0.03), G + mz(DOORH + 0.035)), S(mz(DOORW), mz(0.06), mz(0.07)), M_CORAL, name='door_frame')
box(P(mx(DOORX), mz(0.015), G + mz(DOORH / 2)), S(mz(DOORW), mz(0.03), mz(DOORH)), M_CORAL, name='door_leaf')
box(P(mx(DOORX - 0.04), mz(0.032), G + mz(1.15)), S(mz(0.50), mz(0.01), mz(1.5)), glow(M_FROSTG, (1.0, 0.80, 0.52, 1), 0.12), name='door_glass')
box(P(mx(DOORX - 0.04), mz(0.036), G + mz(1.15)), S(mz(0.50), mz(0.012), mz(0.05)), M_CORAL, name='door_rail')   # r3: one mid rail
box(P(mx(DOORX + 0.34), mz(0.05), G + mz(1.05)), S(mz(0.035), mz(0.03), mz(0.5)), M_STEEL, name='handle')
# r2 canopy: 0.25 m deep, underside 0.26 m above the door head (r1: 0.34 m deep at the head hid the top 0.28 m of the door from the camera)
box(P(mx(DOORX), mz(0.125), G + mz(DOORH + 0.29)), S(mz(1.5), mz(0.25), mz(0.06)), M_FRAME, name='canopy')
glint(SIDE_C, SG[0] + SG[2] / 8, SG[1], SG[2] / 4, SG[3])
glint(FRONT_C, FG[0], FG[1], FG[2] / 3, FG[3], bw=0.045)


def clad(side, u0, u1, z0, z1, m):
    """Vertical timber slats at 0.18 m pitch (0.2 of a door width), 0.04 m grooves, 5 mm proud (r2: was 0.14 m, hairline gaps)."""
    P, S = side
    f = mx if side is FRONT_C else my
    n = max(1, round((u1 - u0) / 0.18))
    w = mz(u1 - u0) / n
    for i in range(n):
        box(P(f(u0) + (i + 0.5) * w, 0.0005, mz((z0 + z1) / 2)), S(w - mz(0.04), 0.001, mz(z1 - z0)), m, name='cladboard')


for sd, m_, zones in ((FRONT_C, M_CLADL, ((CX0, 4.45), (6.55, CX1))), (SIDE_C, M_CLADS, ((CY0, 0.5), (3.6, CY1)))):
    for u0, u1 in zones:
        clad(sd, u0, u1, 0.0, CH - 0.1, m_)
clad(FRONT_C, 4.45, 6.55, ZF + GLZ, CH - 0.1, M_CLADL)
clad(SIDE_C, 0.5, 3.6, ZF + GLZ, CH - 0.1, M_CLADS)

# ---------------------------------------------------------------- interior: the designer's setup (all within 1.3 m of the glass)
# A thing d behind a glass wall is seen d along the wall and d up. Side window: chair, desk + monitor (screen faces -Y), book shelf.
# Front window: pin-board on the west partition, plant, rug.
DKX, DKY, DKZ = 5.9, 2.5, 0.74
box((mx(DKX), my(DKY), G + mz(DKZ)), (mz(1.5), mz(0.7), mz(0.04)), M_WOOD, name='desk_top')
for sx in (-1, 1):
    box((mx(DKX + sx * 0.7), my(DKY), G + mz(DKZ / 2)), (mz(0.04), mz(0.62), mz(DKZ)), M_WHITE, name='desk_leg')
UIK = 1.0         # r4: was 1.6 * 1.3; the 1.75 m wide screen ran 1.2 m up behind the window head
_UIK_OLD = 1.6                                           # r2: monitor and its UI 1.6x (town size)
MNW, MNH = 0.78, 0.46                                    # r4: near the glass (seen 0.99 m up per m behind it): top 0.15 m under the head
MNX, MNY, MNZ = 6.30, 2.78, DKZ + 0.04 + 0.05 + MNH / 2   # monitor centre; screen faces -Y
cyl((mx(5.24), my(2.60), G + mz(DKZ + 0.03)), mz(0.08), mz(0.02), M_FRAME, seg=16, name='lamp_base')   # r2: desk lamp, warm shade
cyl((mx(5.24), my(2.60), G + mz(DKZ + 0.19)), mz(0.012), mz(0.32), M_FRAME, seg=8, name='lamp_stem')
cyl((mx(5.24), my(2.60), G + mz(DKZ + 0.41)), mz(0.13), mz(0.16), M_LSH, seg=16, r2=mz(0.075), name='lamp_shade')
box((mx(MNX), my(MNY), G + mz(MNZ)), (mz(MNW), mz(0.03), mz(MNH)), M_FRAME, name='monitor')
box((mx(MNX), my(MNY + 0.02), G + mz(DKZ + 0.09)), (mz(0.06), mz(0.03), mz(0.16)), M_STEEL, name='monitor_stand')
box((mx(MNX), my(MNY), G + mz(DKZ + 0.025)), (mz(0.24), mz(0.16), mz(0.01)), M_STEEL, name='monitor_foot')
box((mx(MNX), my(MNY - 0.017), G + mz(MNZ)), (mz(MNW - 0.035), mz(0.002), mz(MNH - 0.035)), M_SCREEN, name='screen')
box((mx(MNX - 0.05), my(DKY - 0.12), G + mz(DKZ + 0.03)), (mz(0.42), mz(0.14), mz(0.015)), M_WHITE, name='keyboard')


def rrect(cx, cz, w, h, r, m):
    """Rounded rectangle on the monitor screen (metres from the screen centre): our own abstract UI, no brand."""
    cx, cz, w, h, r = (v * UIK for v in (cx, cz, w, h, r))
    pts = []
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(5):
            a_ = R(a0 + k * 22.5)
            pts.append((mx(MNX + cx + sx * (w / 2 - r)) + mz(r) * math.cos(a_), my(MNY - 0.019), G + mz(MNZ + cz + sz * (h / 2 - r)) + mz(r) * math.sin(a_)))
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in pts])
    finish('ui', bm, m)


for _i in range(3):                                  # r4: three blocks 0.20 x 0.36 m: mint, coral, butter
    rrect(-0.24 + 0.24 * _i, 0.0, 0.20, 0.36, 0.04, UI_M[_i])
CHX, CHY = 6.0, 1.85                                # chair, back toward the front (the designer faces the screen)
cyl((mx(CHX), my(CHY), G + mz(0.02)), mz(0.26), mz(0.04), M_STEEL, seg=5, name='chair_base')
cyl((mx(CHX), my(CHY), G + mz(0.22)), mz(0.03), mz(0.40), M_STEEL, seg=8, name='chair_post')
bevel_mod(box((mx(CHX), my(CHY), G + mz(0.46)), (mz(0.48), mz(0.46), mz(0.09)), M_CHAIR, name='chair_seat'), 0.006, 3)
bevel_mod(box((mx(CHX), my(CHY - 0.24), G + mz(0.78)), (mz(0.46), mz(0.07), mz(0.50)), M_CHAIR, name='chair_back'), 0.006, 3)
SHX0, SHX1, SHY, SHH = 5.7, 6.7, 3.8, 1.45          # book shelf on the back wall (faces -Y)
box((mx((SHX0 + SHX1) / 2), my(SHY - 0.02), G + mz(SHH / 2)), (mz(SHX1 - SHX0), mz(0.03), mz(SHH)), M_WHITE, name='shelf_back')
for sx in (SHX0, SHX1):
    box((mx(sx), my(SHY - 0.15), G + mz(SHH / 2)), (mz(0.03), mz(0.30), mz(SHH)), M_WHITE, name='shelf_side')
for k in range(5):
    zs = 0.02 + k * (SHH - 0.04) / 4
    box((mx((SHX0 + SHX1) / 2), my(SHY - 0.15), G + mz(zs)), (mz(SHX1 - SHX0), mz(0.30), mz(0.03)), M_WHITE, name='shelf')
    if k < 4:
        x_ = SHX0 + 0.05
        while x_ < SHX1 - 0.10:
            bw_, bh_ = random.uniform(0.05, 0.09), random.uniform(0.20, 0.30)
            if random.random() < 0.82:
                box((mx(x_ + bw_ / 2), my(SHY - 0.17), G + mz(zs + 0.015 + bh_ / 2)), (mz(bw_ - 0.008), mz(0.20), mz(bh_)), M_BOOK, name='book')
            x_ += bw_
PBX, PBY0, PBY1, PBZ0, PBZ1 = 4.2, 0.25, 2.15, 0.7, 1.9   # moodboard on the west partition (faces +X); r2: 2x (was 0.95 x 0.6 m)
box((mx(PBX) + 0.003, my((PBY0 + PBY1) / 2), G + mz((PBZ0 + PBZ1) / 2)), (0.006, mz(PBY1 - PBY0), mz(PBZ1 - PBZ0)), M_CORK, name='pinboard')
_k = 0
for i in range(5):
    for j in range(3):
        if (i + j) % 4 == 3:
            continue
        box((mx(PBX) + 0.007, my(PBY0 + 0.24 + i * 0.36 + random.uniform(-0.04, 0.04)), G + mz(PBZ0 + 0.22 + j * 0.38 + random.uniform(-0.04, 0.04))),
            (0.002, mz(0.26), mz(0.26)), STICKY[_k % 6], rot=(random.uniform(-0.1, 0.1), 0, 0), name='sticky')
        _k += 1
box((mx(5.5), my(1.55), G + 0.002), (mz(1.9), mz(1.5), 0.004), M_RUGP, name='rug')
PLX, PLY = 5.55, 0.75                               # plant by the front glass
cyl((mx(PLX), my(PLY), G + mz(0.2)), mz(0.15), mz(0.4), M_WHITE, r2=mz(0.19), seg=24, name='plant_pot')
plant((mx(PLX), my(PLY), G + mz(0.4)), mz(0.36), 900)
ROOM_COL = (1.0, 0.94, 0.36)                        # r2: gold, was (1.0, 0.81, 0.45) (glass hue 26-28; target (232,203,156) hue 34-40)
ROOM_K = (1.0, 1.0, 1.0, 1.0, 1.0, 1.0)             # studio rear, studio front, lobby, back room, skylight shaft, desk lamp
LAMPS = ((5.6, 2.2, 2.45, 9.5), (5.4, 0.9, 2.45, 3.9), (2.2, 1.7, 3.2, 5.0), (4.9, 4.75, 3.0, 3.0), (SKX, SKY, RZ - 0.45, 1.0),
         (5.24, 2.60, G / MU + DKZ + 0.34, 0.4))   # x, y, z (m), watts
# c1 (1200 px crop, rear lamp 4.5 W): side panes near-clip 0.1 / 0 / 4.1 / 0 %, bright hue 23-29; front 0 %. Rear lamp to 6 W, lamp a little yellower.
for (lx, ly, lz, lw), k in zip(LAMPS, ROOM_K):
    room_light((mx(lx), my(ly), mz(lz)), lw * k)

# ---------------------------------------------------------------- outside: paving (shared recipe), deck, lawn, stones, planters, tree
# r3 GARDEN: L-shaped kerbed bed. Deep left part (GX0..XS: lawn 2.8 m deep = 2x the r2 lawn) holds the tree and the stepping
# stones; the right part runs to the deck's old front edge (bench and bay deck unchanged). The deck left of the bench is cut back
# to a 0.57 m landing in front of the door strip.
GX0, GX1, YF, XS, YA, YB, KW = 1.3, 8.7, -3.45, 3.32, -0.65, -1.78, 0.08
DK = (XS + KW, 7.5, -1.7, 0.0)                      # timber deck in front of the bay (building metres)
DKL = (1.3, XS + KW, YA + KW, 0.0)                  # door landing
DK2 = (1.5, CX0, 0.0, WY0)                          # r2: starts at the door frame (was 1.3): the bicycle stands on the paving left of it
NB, CELL = 46, 0.046


def infield(i, j):
    if not (0 <= i < NB and 0 <= j < NB):
        return False
    x, y = ((i + 0.5 - NB / 2) * CELL - BX0) / MU, ((j + 0.5 - NB / 2) * CELL - BY0) / MU
    inr = lambda r: r[0] < x < r[1] and r[2] < y < r[3]
    return not (inr((WX0, WX1, WY0, WY1)) or inr((CX0, CX1, CY0, CY1)) or inr(DK) or inr(DKL) or inr(DK2)
                or inr((GX0 - KW, XS + KW, YF - KW, YA + KW)) or inr((XS, GX1 + KW, YF - KW, YB + KW)))


BRICKS_HEX = '#B2B1B0'                              # r2: paving target (226,214,200); Nike's #B5A08C rendered (227,197,174) here
M_BRICK = mat('brick_studio', rand=shades(BRICKS_HEX, 0.07), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9, fine=0.12,
              pores=0.3, pscale=40, bevel=0.004)



# ---- copied unchanged from diorama_nike.py (brick paving loop)
box((0, 0, 0.0015), (NB * CELL + 0.006, NB * CELL + 0.006, 0.003), M_JOINT, name='joints')
for i in range(NB):
    for j in range(NB):
        if not infield(i, j):
            continue
        r = (i - j) % 4
        di, dj = {0: (1, 0), 1: (-1, 0), 2: (0, -1), 3: (0, 1)}[r]     # where this cell's partner is
        pair = infield(i + di, j + dj)
        if pair and r in (1, 3):
            continue                                                    # drawn by its partner
        ci, cj = (i + di / 2, j + dj / 2) if pair else (i, j)
        sx, sy = (2 if pair and di else 1), (2 if pair and dj else 1)
        h = 0.008 + random.uniform(-0.0015, 0.0)
        box(((ci + 0.5 - NB / 2) * CELL, (cj + 0.5 - NB / 2) * CELL, h / 2), (sx * CELL - 0.004, sy * CELL - 0.004, h),
            M_BRICK, rot=(0, 0, random.uniform(-0.012, 0.012)), name='brick')
# ---- copied unchanged from diorama_nike.py (flocked cone tree)
# r4: ONE flocked cone per tree (user_05): rounded tip, lumpy lathe body + short fibre spikes; colour set by measurement
FLOCK_HEX, FLOCK_E, FLOCK_N, FLOCK_L = '#3F4443', 1.9, 4000, 0.03 * MU   # t1: the briefed #706450 rendered orange (129,89,45) lit, (58,37,15) shade
FLOCK_TINT, FLOCK_FINE, FLOCK_EN = (1.0, 0.85, 0.68, 1), 0.15, 0.72   # glow tint (warm olive shade side), albedo noise, glow noise


def flock_mat(name, island):
    m = mat(name, None if island else lin(FLOCK_HEX), 0.95, bump=0.9, bscale=260, drift=0.12, dscale=25, fine=FLOCK_FINE, fscale=75,
            bevel=0.0, island=island, rand=shades(FLOCK_HEX, 0.22) if island else None)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    N, L = m.node_tree.nodes, m.node_tree.links          # textured self-glow lifts the shade side (user_05 lit / shade is only 1.35)
    mx = N.new('ShaderNodeMixRGB')
    mx.blend_type, mx.inputs['Fac'].default_value, mx.inputs['Color2'].default_value = 'MULTIPLY', 1.0, FLOCK_TINT
    L.new(next(n for n in N if n.type == 'HUE_SAT').outputs['Color'], mx.inputs['Color1'])
    L.new(mx.outputs['Color'], b.inputs['Emission Color'])
    nz, mr = N.new('ShaderNodeTexNoise'), N.new('ShaderNodeMapRange')
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 90, 3
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], nz.inputs['Vector'])
    for k, v in (('From Min', 0.36), ('From Max', 0.64), ('To Min', FLOCK_E * (1 - FLOCK_EN)), ('To Max', FLOCK_E * (1 + FLOCK_EN))):
        mr.inputs[k].default_value = v
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], b.inputs['Emission Strength'])
    return m


M_FLOCK, M_FLOCKF = flock_mat('flock', False), flock_mat('flock_fibre', True)
SPIKE = ([Vector((0.0022 * math.cos(k * 2.0944), 0.0022 * math.sin(k * 2.0944), -0.001)) for k in range(3)] + [Vector((0, 0, FLOCK_L))],
         [(0, 1, 3), (1, 2, 3), (2, 0, 3)])


def cone_tree(x, y, h, r, r_old, seed):
    cyl((x, y, GND + 0.02), 0.012, 0.04, M_TRUNK, seg=8, name='cone_trunk')
    for i in range(7):  # replay r2's random draws (the leaf clumps) so the kept props after the trees do not move
        rr = r_old * (1 - 0.85 * i / 6)
        for _ in range(int(1500 * (rr / 0.095) ** 2) + 60):
            random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1)
            random.uniform(0.7, 1.0), random.uniform(0.55, 1.0), random.uniform(0, 6.28)
    rng, z0, rho, NR, SEG = random.Random(seed), 0.03, 0.014, 70, 96
    al = math.atan2(r, h - z0)
    for _ in range(3):                                   # cone half-angle with a tangent ball of radius rho as the tip
        al = math.atan2(r, h - z0 - rho + rho / math.sin(al))
    zc, rt = h - rho, rho * math.cos(al)
    zt = zc + rho * math.sin(al)
    prof = [(0.0, z0), (r * 0.9, z0), (r, z0 + 0.008)]
    prof += [(r + (rt - r) * i / NR, z0 + 0.008 + (zt - z0 - 0.008) * i / NR) for i in range(1, NR + 1)]
    prof += [(rho * math.cos(q), zc + rho * math.sin(q)) for q in (al + (1.5708 - al) * j / 5 for j in range(1, 5))]
    prof.append((0.0, h))
    pt = lambda rad, th, z: Vector((x + rad * math.cos(th), y + rad * math.sin(th), GND + z))

    def surf(rad, th, z):                                # soft lumps: the flock is not an even skin
        p = pt(rad, th, z)
        return pt(rad + (FLOCK_D * noise.noise(p * 55) + FLOCK_D / 2 * noise.noise(p * 130)) * min(1.0, rad / 0.02), th, z)

    bm, rings = bmesh.new(), []
    for rad, z in prof:
        rings.append([bm.verts.new(pt(0, 0, z))] if rad == 0.0 else [bm.verts.new(surf(rad, 6.2832 * k / SEG, z)) for k in range(SEG)])
    for ra, rb_ in zip(rings, rings[1:]):
        for k in range(SEG):
            k2 = (k + 1) % SEG
            if len(ra) == 1:
                bm.faces.new((ra[0], rb_[k2], rb_[k]))
            elif len(rb_) == 1:
                bm.faces.new((ra[k], ra[k2], rb_[0]))
            else:
                bm.faces.new((ra[k], ra[k2], rb_[k2], rb_[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish('cone', bm, M_FLOCK, smooth=10 ** 6)
    segs = list(zip(prof[2:], prof[3:]))                 # fibres, spread by area
    wts = [(p0[0] + p1[0]) * math.hypot(p1[0] - p0[0], p1[1] - p0[1]) for p0, p1 in segs]
    xf = []
    for p0, p1 in rng.choices(segs, wts, k=FLOCK_N):
        t, th = rng.random(), rng.uniform(0, 6.2832)
        d = Vector((math.cos(th) * math.cos(al) + rng.gauss(0, 0.4), math.sin(th) * math.cos(al) + rng.gauss(0, 0.4),
                    math.sin(al) + rng.gauss(0, 0.4))).normalized()
        xf.append(Matrix.Translation(surf(p0[0] + (p1[0] - p0[0]) * t, th, p0[1] + (p1[1] - p0[1]) * t))
                  @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(rng.uniform(0.7, 1.4), 4))
    merged('cone_fibres', SPIKE[0], SPIKE[1], xf, M_FLOCKF)


FLOCK_D = 0.004

for x0, x1, y0, y1 in (DK, DKL, DK2):
    box((mx((x0 + x1) / 2), my((y0 + y1) / 2), (G - 0.008) / 2), (mz(x1 - x0) - 0.012, mz(y1 - y0) - (0.012 if y0 < 0 else 0.0), G - 0.008), M_WOODD, name='deck_frame')
    nb = round((y1 - y0) / 0.14)
    for i in range(nb):
        w = mz(y1 - y0) / nb
        box((mx((x0 + x1) / 2), my(y0) + (i + 0.5) * w, G - 0.005), (mz(x1 - x0), w - 0.003, 0.008), M_DECK, name='deckboard')
_pm = lambda v, o: v + o / MU                        # building metres -> plate metres (ground.py works in plate metres)
GRASS_R5, SOIL_R5 = '#B0D0B0', '#A0BCA8'           # r5 target median (146,160,100), shade (112,126,70)
import ground                                        # r2: lawn colour set through the kit's own constants (ground.py itself untouched)
ground.GRASS_HEX, ground.SOIL_HEX = GRASS_R5, SOIL_R5   # r5: was '#A0BFA0', '#7E988B' = median (120,134,72)   # target lit (132,152,98); the kit default renders (90,100,74)
BED0 = GX1 - 3.5                                     # r5: 3.5 m along the front, no inner kerb (r4: 2 m) of the garden is a gravel planting bed
_lawn = make_grass([(_pm(x, BX0), _pm(y, BY0)) for x, y in ((GX0, YF), (BED0, YF), (BED0, YB), (XS, YB), (XS, YA), (GX0, YA))], height=0.05, margin=0.03)
LAWN_A, LAWN_BAND = 0.033, 0.56                       # r4: mown stripes along the front, value +/- LAWN_A, soft edges
for _o in _lawn.children:
    for _mt in _o.data.materials:
        _N, _L = _mt.node_tree.nodes, _mt.node_tree.links
        _hs = next(n for n in _N if n.type == 'HUE_SAT')
        _src = _hs.inputs['Value'].links[0].from_socket
        _sx, _mr = _N.new('ShaderNodeSeparateXYZ'), _N.new('ShaderNodeMapRange')
        _L.new(_N.new('ShaderNodeNewGeometry').outputs['Position'], _sx.inputs['Vector'])
        _q = _sx.outputs['Y']
        for _op, _v in (('SUBTRACT', my(YF)), ('MULTIPLY', math.pi / mz(LAWN_BAND)), ('SINE', 0.0), ('MULTIPLY', None)):
            _m2 = _N.new('ShaderNodeMath')
            _m2.operation = _op
            if _v is None:
                for _k, _x in (('From Min', -0.4), ('From Max', 0.4), ('To Min', 1 - LAWN_A), ('To Max', 1 + LAWN_A)):
                    _mr.inputs[_k].default_value = _x
                _L.new(_q, _mr.inputs['Value'])
                _L.new(_src, _m2.inputs[0])
                _L.new(_mr.outputs['Result'], _m2.inputs[1])
            else:
                _L.new(_q, _m2.inputs[0])
                _m2.inputs[1].default_value = _v
            _q = _m2.outputs['Value']
        _L.new(_q, _hs.inputs['Value'])
GRAV_R5 = '#BCB9BC'                                  # r5 target (226,214,202); r4 '#9A9186' = (187,172,152)
M_GRAV = mat('bed_gravel', lin(GRAV_R5), 0.9, bump=1.0, bscale=300, fine=0.2, fscale=260, pores=0.4, pscale=120, bevel=0.0)
box((mx((BED0 + GX1) / 2), my((YF + YB) / 2), mz(0.03)), (mz(GX1 - BED0), mz(YB - YF), mz(0.06)), M_GRAV, name='bed')


def _kerb(x0, x1, y0, y1):
    box((mx((x0 + x1) / 2), my((y0 + y1) / 2), mz(0.035)), (mz(x1 - x0), mz(y1 - y0), mz(0.07)), M_COP, name='lawn_kerb')


for _k4 in ((GX0 - KW, GX1 + KW, YF - KW, YF), (GX0 - KW, GX0, YF, YA + KW), (GX0, XS + KW, YA, YA + KW), (XS, XS + KW, YB + KW, YA),
            (XS, GX1 + KW, YB, YB + KW), (GX1, GX1 + KW, YF, YB)):
    _kerb(*_k4)
SLABS = ((2.92, -3.15, 5), (2.82, -2.60, 2), (2.78, -2.05, 0), (2.82, -1.50, -2), (2.92, -0.95, -5))   # r4: x, y (m), turn (deg): 0.6 x 0.4 m, 0.15 m gaps
M_SLAB = mat('path_slab', lin('#B2B3B2'), 0.8, bump=0.4, bscale=140, drift=0.05, dscale=9, fine=0.08, pores=0.3, pscale=40, bevel=0.003)   # target (226,218,206)
for sx_, sy_, sr_ in SLABS:
    _pts = []
    for _sx, _sy, _a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for _k in range(6):
            _pts.append((mz(_sx * 0.19 + 0.11 * math.cos(R(_a0 + _k * 18))), mz(_sy * 0.09 + 0.11 * math.sin(R(_a0 + _k * 18))), 0.0))
    _bm = bmesh.new()
    _f = _bm.faces.new([_bm.verts.new(p) for p in _pts])
    _ex = bmesh.ops.extrude_face_region(_bm, geom=[_f])
    bmesh.ops.translate(_bm, vec=(0, 0, mz(0.12)), verts=[v for v in _ex['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(_bm, faces=_bm.faces)
    bevel_mod(finish('slab', _bm, M_SLAB, (mx(sx_), my(sy_), mz(0.01)), (0, 0, R(sr_))), 0.004, 3)
M_TERRA = M_PLBOX                                    # planter(): greige boxes (Nike r4), not salmon terracotta
LEAFS_HEX = '#9DC09A'                                # r2: bushes target (120,135,80); #69AE8C rendered (72,117,54) hue 102
M_LEAF = mat('leaf_studio', rand=shades(LEAFS_HEX, 0.08), rough=0.6, bevel=0.0, island=True, hue=0.012, transl=0.45)
# x, y, w, d, h, z0 (m): deck by the corner pier, bay roof (r2: 0.3 m east, 0.1 m shorter: clear of the sign), terrace (new).
# r2: the wall planter left of the door is gone (the bicycle leans there).
PLANTERS = ((7.22, -0.38, 0.42, 0.7, 0.45, G / MU), (6.1, 0.3, 1.4, 0.34, 0.3, CH - 0.1), (1.5, 1.0, 2.0, 0.4, 0.4, RZ + 0.03))
for x_, y_, w_, d_, h_, z_ in PLANTERS:
    planter(mx(x_), my(y_), mz(w_), mz(d_), mz(h_), mz(z_) if z_ else GND)
# ---- r4 cherry tree: 3.1 m tall (1.5 doors; r2 and r3 were 0.94 door), crown bottom 1.25 m, crown 2.3 m wide in 9 clusters,
# trunk 0.2 m at the base forking at 1.2 m, leaning 8 degrees toward the plate's left corner. Base 0.95 m in from the front edge.
TREE_M = (1.69, -2.83)
TREE = (mx(TREE_M[0]), my(TREE_M[1]))                # scene units
TRH, LEAN, LDIR, Z0T, SQ = 1.27, R(8), Vector((-0.944, -0.329, 0)), 0.03, 0.72
CRZ = 2.20                                           # crown centre (m)
D1, D2 = Vector((0.7071, 0.7071, 0)), Vector((0.7071, -0.7071, 0))   # crown axes: along the screen, toward the camera
BLOBS = ((-0.40, 0.05, 0.66, 0.32), (0.40, -0.05, 0.62, 0.30),                                        # r5: 13 puffs at 0.7x, 0.15 m gaps
         (-0.82, 0.0, 0.12, 0.30), (0.0, 0.10, 0.18, 0.34), (0.82, 0.0, 0.10, 0.30),
         (-0.40, 0.55, 0.05, 0.27), (0.42, 0.55, 0.12, 0.27), (-0.42, -0.58, 0.10, 0.27), (0.42, -0.58, 0.02, 0.27),
         (-0.50, 0.0, -0.46, 0.27), (0.50, 0.05, -0.50, 0.27), (0.0, -0.40, -0.76, 0.25), (0.95, -0.35, -0.40, 0.20))   # along D1, D2, dz, radius (m)
BCORE = ico_mesh('blossom_core', M_BLOSC, 2)
M_BUSH = mat('leaf_bush', rand=shades('#97B798', 0.08), rough=0.6, bevel=0.0, island=True, hue=0.012, transl=0.45)   # target (120,136,80)
TREE_C = None


def blossom_tree(bx, by):
    global TREE_C
    rng = random.Random(5)
    B = Vector((bx, by, 0.0))
    up = lambda t: B + LDIR * mz(TRH * math.tan(LEAN) * t) + Vector((mz(0.03) * math.sin(t * 5.0), mz(0.025) * math.sin(t * 3.3 + 0.5), mz(Z0T + TRH * t)))
    trunk = [(up(t), mz(0.095 - 0.03 * t + 0.005 * math.exp(-8 * t))) for t in (i / 9 for i in range(10))]   # r5: 0.2 m at the base
    F = trunk[-1][0]
    C = Vector((F.x, F.y, 0)) + LDIR * mz(0.04) + Vector((0, 0, mz(CRZ)))
    TREE_C = C
    sp, xf, ends = [trunk], [], []
    for k in range(3):                               # the three-way fork
        a_ = R(75 + 120 * k)
        e = F + Vector((mz(0.5) * math.cos(a_), mz(0.5) * math.sin(a_), mz(0.5 + 0.06 * k)))
        ends.append(e)
        sp.append([(F.lerp(e, t) + Vector((0, 0, mz(0.06) * math.sin(math.pi * t))), mz(0.062 - 0.024 * t)) for t in (0, 0.33, 0.66, 1)])
    for da, db, dz, r in BLOBS:
        c = C + (D1 * da + D2 * db) * MU + Vector((0, 0, mz(dz)))
        e = min(ends, key=lambda v: (v - c).length)
        sp.append([(e.lerp(c, t), mz(0.04 - 0.024 * t)) for t in (0, 0.5, 1)])   # r5: branches show in the gaps
        inst(BCORE, c, scale=(mz(r * 0.6), mz(r * 0.6), mz(r * 0.6 * SQ)), name='tree_core')
        for _ in range(int(2200 * (r / 0.42) ** 2)):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            p = c + Vector((d.x, d.y, d.z * SQ)) * mz(r) * rng.uniform(0.6, 1.06)
            xf.append(Matrix.Translation(p) @ rand_rot(rng) @ Matrix.Scale(rng.uniform(0.8, 1.3), 4))
    tube('tree_wood', sp, M_BARKS)
    merged('tree_blossom', PETAL[0], PETAL[1], xf, M_BLOS)
    fl = []                                          # a few fallen petals on the grass
    for _ in range(110):
        a_, d_ = rng.uniform(0, 6.283), 0.8 * rng.random() ** 0.5
        fx, fy = TREE_M[0] + 0.25 + d_ * math.cos(a_), TREE_M[1] + 0.25 + d_ * math.sin(a_)
        if GX0 + 0.06 < fx < XS - 0.06 and YF + 0.06 < fy < YA - 0.06:
            fl.append(Matrix.Translation((mx(fx), my(fy), mz(0.115))) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(mz(0.02) / 0.008, 4))   # r5: petals 0.04 m
    merged('fallen_petals', PETAL[0], PETAL[1], fl, M_BLOS)
    cm = ((C.x - BX0) / MU, (C.y - BY0) / MU)
    ex = lambda ax: [((cm[0] + (D1.x * b[0] + D2.x * b[1]), cm[1] + (D1.y * b[0] + D2.y * b[1]))[ax] + s_ * b[3] * 1.06) for b in BLOBS for s_ in (-1, 1)]
    ys_, da_ = ex(1), [b[0] + s_ * b[3] * 1.06 for b in BLOBS for s_ in (-1, 1)]
    zb, zt = CRZ + min(b[2] - b[3] * SQ * 1.06 for b in BLOBS), CRZ + max(b[2] + b[3] * SQ * 1.06 for b in BLOBS)
    print('TREE total %.2f m = %.0f px at 1200 | crown %.2f m wide on screen = %.0f px, z %.2f to %.2f m | centre (%.2f, %.2f) base (%.2f, %.2f) = %.2f m in from the front edge | '
          'crown past the front plate edge %.2f m | crown right edge x+y %.2f (bike starts about 0.4) | fork %.2f m, trunk dia %.2f -> %.2f m, petals %d, fallen %d' % (
              zt, zt * MU * 1200 / 3.5 * math.cos(EL), max(da_) - min(da_), (max(da_) - min(da_)) * MU * 1200 / 3.5, zb, zt, cm[0], cm[1], TREE_M[0], TREE_M[1],
              TREE_M[1] - (-1.1 - BY0) / MU, (-1.1 - BY0) / MU - min(ys_), cm[0] + cm[1] + max(da_) * 1.4142, Z0T + TRH, 0.2, 0.12, len(xf), len(fl)))


blossom_tree(*TREE)
# ---- r4 planting bed over the right 2 m (gravel): 3 grass tufts, 2 boulders, a cloud shrub at the end, a ground lantern
TUFTS = ((6.98, -2.25, 0.50), (7.08, -3.15, 0.40), (7.55, -2.02, 0.35), (5.75, -2.95, 0.42), (6.30, -2.10, 0.36))   # r5: +2 in the new left part      # x, y, height (m)
BOULDERS = ((7.32, -2.72, 0.45, 1.3), (7.66, -3.06, 0.30, 4.1), (6.08, -3.05, 0.32, 2.7))              # x, y, width (m), seed
SHRUB, LANT = (8.10, -2.50), (8.32, -3.24)
M_TUFT = mat('tuft', rand=shades('#A4C4A0', 0.08), rough=0.6, bevel=0.0, island=True, hue=0.012, transl=0.45)   # target (148,160,100)
M_BOULD = mat('boulder', lin('#B0AEAC'), 0.85, bump=0.5, bscale=90, drift=0.08, dscale=12, fine=0.06, bevel=0.0)   # target (214,204,192)
M_LANT4 = emit('lantern_studio', (1.0, 0.50, 0.10, 1), 1.0)                  # target (255,226,170)
BLADE = card(1.0, 0.09, 0.35, 0.3)
_rb = random.Random(21)
for tx_, ty_, th_ in TUFTS:
    _xf = []
    for _ in range(70):
        _az, _tl = _rb.uniform(0, 6.283), _rb.uniform(0.05, 0.55)
        _d = Vector((math.sin(_tl) * math.cos(_az), math.sin(_tl) * math.sin(_az), math.cos(_tl)))
        _p = Vector((mx(tx_) + mz(0.05) * _rb.gauss(0, 1), my(ty_) + mz(0.05) * _rb.gauss(0, 1), mz(0.055)))
        _xf.append(Matrix.Translation(_p) @ _d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(_rb.uniform(0, 6.28), 4, 'Y')
                   @ Matrix.Scale(mz(th_) * _rb.uniform(0.6, 1.0), 4))
    merged('tuft', BLADE[0], BLADE[1], _xf, M_TUFT)
for bx_, by_, bd_, bs_ in BOULDERS:
    _bm = bmesh.new()
    bmesh.ops.create_icosphere(_bm, subdivisions=3, radius=1.0)
    for _v in _bm.verts:
        _v.co *= 1 + 0.16 * noise.noise(_v.co * 1.3 + Vector((bs_, 0, 0)))
    _ob = finish('boulder', _bm, M_BOULD, (mx(bx_), my(by_), mz(0.06 + 0.25 * bd_)), (0, 0, bs_), smooth=10 ** 6)
    _ob.scale = (mz(bd_ / 2), mz(bd_ / 2 * 0.82), mz(bd_ * 0.36))
_r = random.getstate()                               # the shrub must not shift the kept props' random draws
for _dx, _dy, _br, _dz in ((0, 0, 0.34, 0.10), (-0.30, 0.12, 0.26, 0.0), (0.30, -0.10, 0.27, 0.0), (0.05, 0.32, 0.24, 0.0), (-0.08, -0.30, 0.25, 0.02), (0.12, 0.05, 0.26, 0.36)):
    plant((mx(SHRUB[0] + _dx), my(SHRUB[1] + _dy), mz(0.06 + _dz)), mz(_br), int(2600 * (_br / 0.34) ** 2), m=M_BUSH)
random.setstate(_r)
LANT_W = 1.0
_lz = lambda z0, z1: mz(0.06 + (z0 + z1) / 2)        # ground lantern, 0.35 m
box((mx(LANT[0]), my(LANT[1]), _lz(0, 0.04)), (mz(0.20), mz(0.20), mz(0.04)), M_WOODO, name='lantern_base')
box((mx(LANT[0]), my(LANT[1]), _lz(0.04, 0.26)), (mz(0.14), mz(0.14), mz(0.22)), M_LANT4, name='lantern_glow').visible_shadow = False   # r5: lets the pool light out
for _sx in (-1, 1):
    for _sy in (-1, 1):
        box((mx(LANT[0] + _sx * 0.075), my(LANT[1] + _sy * 0.075), _lz(0.04, 0.26)), (mz(0.025), mz(0.025), mz(0.22)), M_WOODO, name='lantern_post')
box((mx(LANT[0]), my(LANT[1]), _lz(0.26, 0.31)), (mz(0.24), mz(0.24), mz(0.05)), M_WOODO, name='lantern_cap')
box((mx(LANT[0]), my(LANT[1]), _lz(0.31, 0.35)), (mz(0.10), mz(0.10), mz(0.04)), M_WOODO, name='lantern_cap')
# ---- r2 life on the deck: one backless bench at the deck's front edge (clear of the glass), one bicycle leaning on the white wall
BNX, BNY = 4.2, -1.3
box((mx(BNX), my(BNY), G + mz(0.42)), (mz(1.5), mz(0.42), mz(0.06)), M_WOODO, name='bench_seat')
for s in (-1, 1):
    box((mx(BNX + s * 0.6), my(BNY), G + mz(0.195)), (mz(0.06), mz(0.36), mz(0.39)), M_FRAME, name='bench_leg')
BKX, BKY, BKL, WR = 0.02, WY0 - 0.30, R(12), 0.29    # bike: rear tyre start x (m), wheel line y, lean toward the wall, wheel radius


def _bk(s, h, o=0.0):
    """Bike plane (s along the wall, h up the leaning frame, o toward the wall) -> scene."""
    return Vector((mx(BKX + s), my(BKY + h * math.sin(BKL) + o * math.cos(BKL)), GND + mz(h * math.cos(BKL) - o * math.sin(BKL))))


_BB, _ST, _HT, _HB, _RH, _FH = (0.66, 0.29), (0.56, 0.78), (1.03, 0.84), (1.07, 0.62), (WR + 0.02, WR), (1.21, WR)
tube('bike_tyres', [[(_bk(hs + WR * math.cos(k * 0.2618), WR + WR * math.sin(k * 0.2618)), mz(0.024)) for k in range(25)] for hs in (_RH[0], _FH[0])], M_TYRE)
tube('bike_frame', [[(_bk(*p), mz(0.019)) for p in q] for q in ((_BB, _ST, (0.54, 0.88)), (_ST, _HT, (1.02, 0.96)), (_BB, _HB), (_BB, _RH), (_ST, _RH), (_HT, _HB, _FH))]
     + [[(_bk(1.02, 0.96, -0.22), mz(0.015)), (_bk(1.02, 0.96, 0.20), mz(0.015))]], M_BIKE)
box(_bk(0.52, 0.91), (mz(0.26), mz(0.12), mz(0.05)), M_TAN, rot=(-BKL, 0, 0), name='bike_saddle')
# ONE person: adult 'A' (coffee in hand) walking along the front toward the door, in the sun; facing +X = three-quarter to the camera
PERS = (-0.36, -3.18)                                # r5: trunk - 1.7 m along the screen (D1), was (-0.55, -0.2) behind the crown
_r = random.getstate()
person = make_person('A', (mx(PERS[0]), my(PERS[1]), GND), 90, TOWN_SCALE)
random.setstate(_r)

X1, Y0, DOORU = mx(CX1), my(WY0), mx(DOORX)          # anchors the shared light block uses (shade side, door wall, door)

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

_l = bpy.data.lights.new('lantern_pool', 'POINT')
_l.energy, _l.color, _l.shadow_soft_size = LANT_W, (1.0, 0.55, 0.25), mz(0.04)
_o = bpy.data.objects.new('lantern_pool', _l)
_o.location = (mx(LANT[0]), my(LANT[1]), _lz(0.10, 0.10))
sc.collection.objects.link(_o)   # r5: warm pool on the gravel, target (245,225,195) within 0.4 m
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
cd.type, cd.ortho_scale, cd.clip_end = 'ORTHO', 3.5, 100
cam = bpy.data.objects.new('cam', cd)
tgt = Vector((0, 0, 0.5))
cam.location = tgt + VIEW * 14
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
# ---- end of copy

# ---------------------------------------------------------------- name sign + map pin (after the camera: the pin faces it)
# door_top is given as the CANOPY top (door head 2.10 + 0.12 m): the pill sits 0.30 m above the canopy, not behind it.
# r2: the free wall beside the bay is 3.4 m at door level (the 3.41 m pill filled it and sat on the canopy), so the pill is on the
# UPPER BAND of the white front, which shows its full 6.0 m above the bay roof: centred on the wall (x 3.0 m), top 0.15 m under the
# parapet top. make_sign's own parameters only: origin on the ground, door_top = underside - 0.30 m.
SIGNX, SIGN_UNDER = DOORX + 0.06, WH - 0.15 - 0.70   # r4: 0.06 m right (0.12 would leave 0.15 m to the bay cap; the brief's floor is 0.2)  #   # r3: on the door axis, full size (was the wall centre: its ring ran into the bay cap)
CANOPY_TOP = G / MU + DOORH + 0.32
SIGN = make_sign('My Studio', (mx(SIGNX), my(WY0), 0.0), 0, TOWN_SCALE, mount='fascia', theme='coral', badge=True,
                 door_top=SIGN_UNDER - 0.30, facade_w=WX1 - WX0, roof_z=WH)
PINXY = ((WX0 + WX1) / 2, (WY0 + WY1) / 2)           # r2: over the centre of the white volume's roof
PIN = make_pin((mx(PINXY[0]), my(PINXY[1]), mz(WH)), 'coral', TOWN_SCALE, hover=0.5)
link_pins(sc)
_sw, _sc = SIGN['size_m'][0], SIGN['center_m']
print('SIGN fits %s need %.2f limit %.2f | pill %.2f x %.2f m = %.2f of the 6.0 m wall | underside %.2f m, canopy top %.2f m: clear %.2f | to parapet top %.2f | to bay roof %.2f | side clear L %.2f R %.2f m' % (
    SIGN['fits'], SIGN['need_m'], SIGN['limit_m'], _sw, SIGN['size_m'][1], _sw / (WX1 - WX0), _sc - SIGN['size_m'][1] / 2, CANOPY_TOP,
    _sc - SIGN['size_m'][1] / 2 - CANOPY_TOP, SIGN['roof_clear_m'], _sc - SIGN['size_m'][1] / 2 - CH, SIGNX - _sw / 2 - WX0, WX1 - SIGNX - _sw / 2))
print('PIN height %.2f m hover %.2f m' % (PIN['height_m'], PIN['hover_m']))

cm.finish(sc, 'my_studio')  # city mode: save the place and quit (no-op otherwise)

# ---------------------------------------------------------------- self-check + sample polygons
bpy.context.view_layer.update()
_solid = [o for o in sc.objects if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render and o.name != 'floor'
          and not o.name.startswith(('glint', 'cutter')) and not o.get('pin_part')]
off = [(o.name, round(max(max(abs((o.matrix_world @ Vector(c)).x), abs((o.matrix_world @ Vector(c)).y)) for c in o.bound_box), 3)) for o in _solid]
off = [t for t in off if t[1] > 1.1005 + (mz(0.2) if t[0] == 'tree_blossom' else 0)]   # r4: the crown may overhang the plate by 0.2 m (brief)
assert not off, "parts hang off the plate: %s" % off[:6]
dg = bpy.context.evaluated_depsgraph_get()
_sd = (Vector((12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65)) - Vector((0, 0, 0.4))).normalized()
_hd = Vector((mx(PERS[0]), my(PERS[1]), GND + TOWN_SCALE * 0.9))
_pz = [(o.matrix_world @ Vector(c)).z for o in person.children_recursive if o.type == 'MESH' for c in o.bound_box]
_pm_h, _ppm = (max(_pz) - GND) / MU, RES / 3.5 * MU * math.cos(EL)          # person height (m); vertical px per metre
print('PERSON in sun %s | door leaf %.2f m = %.0f px | adult %.2f m = %.0f px | door / adult %.2f | sizes m: white %.1f x %.1f x %.1f, wood %.1f x %.1f x %.1f, footprint 7.0 x 5.5' % (
    not sc.ray_cast(dg, _hd + _sd * 0.25, _sd)[0], DOORH, DOORH * _ppm, _pm_h, _pm_h * _ppm, DOORH / _pm_h, WX1 - WX0, WY1 - WY0, WH, CX1 - CX0, CY1 - CY0, CH))


def _px(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [v.x * RES, (1 - v.y) * RES]


def _q(side, u0, u1, z0, z1, n=0.0):
    """Wall patch: building metres along the wall and up -> pixel polygon."""
    P = side[0]
    f = mx if side in (FRONT_W, FRONT_C) else my
    return [_px(P(f(u), n, mz(z))) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]


def _g(x0, x1, y0, y1, z):
    return [_px((mx(x), my(y), z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


ZF = G / MU
_c = lambda p, r_m: [_px(p), r_m * MU * RES / 3.5]         # circle patch: centre, radius (m) -> px
px = {'skyl': _g(SKX - 0.4, SKX + 0.4, SKY - 0.4, SKY + 0.4, mz(RZ + 0.14)), 'wallF': _q(FRONT_W, 0.2, 1.0, 2.1, 2.9), 'wallS': _q(SIDE_W, 4.3, 5.3, 2.7, 3.7),
      'wallS2': _q(SIDE_W, 0.9, 2.2, 3.4, 3.9), 'cladF': _q(FRONT_C, 4.6, 6.4, ZF + GLZ + 0.1, CH - 0.2, 0.012), 'cladS': _q(SIDE_C, 0.7, 3.4, ZF + GLZ + 0.1, CH - 0.2, 0.012),
      'cladFp': _q(FRONT_C, 4.05, 4.4, 0.6, 2.4, 0.008), 'paver': _g(3.0, 5.4, 1.4, 2.8, mz(RZ + 0.035)), 'cap': _g(0.5, 3.5, 0.62, 0.78, mz(WH + 0.04)),
      'roofC': _g(4.3, 5.2, 0.6, 3.4, mz(CH - 0.1)),
      'deck': _g(1.6, 3.2, -0.5, -0.08, G), 'deck2': _g(5.2, 6.6, -1.5, -0.4, G), 'paving': _g(-1.2, 0.7, -1.6, -0.6, GND), 'pavingS': _g(7.7, 8.5, 1.0, 3.5, GND),
      'lawn': _g(3.5, 5.0, -3.3, -2.0, mz(0.09)), 'lawnA': _g(4.2, 5.1, -3.36, -2.98, mz(0.09)), 'lawnB': _g(4.2, 5.1, -2.80, -2.42, mz(0.09)), 'lawnC': _g(4.2, 5.1, -2.24, -1.9, mz(0.09)),
      'stone': _c((mx(SLABS[2][0]), my(SLABS[2][1]), mz(0.13)), 0.12), 'slab0': _c((mx(SLABS[0][0]), my(SLABS[0][1]), mz(0.13)), 0.12), 'bed': _g(6.9, 7.6, -3.4, -3.25, mz(0.06)),
      'boulder': _c((mx(BOULDERS[0][0]), my(BOULDERS[0][1]), mz(0.33)), 0.10), 'tuft': _c((mx(TUFTS[0][0]), my(TUFTS[0][1]), mz(0.3)), 0.10),
      'lantern': _c((mx(LANT[0]), my(LANT[1] - 0.071), mz(0.21)), 0.045),
      'winS': _q(SIDE_W, WINU[0] + 0.08, WINU[1] - 0.08, WINU[2] + 0.07, WINU[3] - 0.07, -mz(0.08)), 'winST': _q(SIDE_W, WINU[0] + 0.08, WINU[1] - 0.08, WINU[3] - 0.2, WINU[3] - 0.07, -mz(0.08)),
      'winSB': _q(SIDE_W, WINU[0] + 0.08, WINU[1] - 0.08, WINU[2] + 0.07, WINU[2] + 0.2, -mz(0.08)), 'winFr': _q(SIDE_W, WINU[0] + 0.1, WINU[1] - 0.1, WINU[2] + 0.005, WINU[2] + 0.045, -mz(0.03)),
      'treetop': _px((TREE_C.x, TREE_C.y, mz(3.1))), 'crownbot': _px((TREE_C.x, TREE_C.y, mz(1.25))), 'treeC': _px(tuple(TREE_C)), 'person': _px((mx(PERS[0]), my(PERS[1]), mz(0.9))),
      'bushA': _c((mx(SHRUB[0]) + mz(0.1), my(SHRUB[1]) - mz(0.1), mz(0.6)), 0.16),
      'winU': _q(SIDE_W, WINU[0] + 0.1, WINU[1] - 0.1, WINU[2] + 0.08, WINU[3] - 0.08), 'winB': _q(SIDE_W, 4.5, 5.0, 1.1, 2.2),
      'doorglassT': _q(FRONT_W, DOORX - 0.24, DOORX + 0.16, ZF + 1.55, ZF + 1.85, mz(0.037)), 'doorglassB': _q(FRONT_W, DOORX - 0.24, DOORX + 0.16, ZF + 0.45, ZF + 0.75, mz(0.037)),
      'table': _c((mx(PARA[0]), my(PARA[1]), mz(RZ + 0.75)), 0.2), 'stray': _c((1.455, -0.425, FLOOR_Z), 0.25), 'stray_ref': _c((1.455 + 0.3, -0.425 - 0.3, FLOOR_Z), 0.2),
      'trunk': _px((TREE[0] + LDIR.x * mz(0.08), TREE[1] + LDIR.y * mz(0.08), mz(0.6))), 'treebase': _px((TREE[0], TREE[1], mz(0.05))),
      'mon': [_px((mx(MNX + sx * MNW / 2), my(MNY - 0.02), G + mz(MNZ + sz * MNH / 2))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
      'sign_ends': [_px((mx(SIGNX - _sw / 2), my(WY0), mz(_sc))), _px((mx(SIGNX + _sw / 2), my(WY0), mz(_sc))), _px((mx(WX0), my(WY0), mz(_sc))), _px((mx(CX0 - 0.03), my(WY0), mz(CH)))],
      'rail': _g(1.0, 5.0, WY0 + 0.088, WY0 + 0.112, mz(WH + 0.04 + BALH + 0.016)), 'bike': _px(tuple(_bk(0.8, 0.81))),
      'ppm': RES / 3.5 * MU, 'lawnAll': [_px((mx(x), my(y), mz(0.09))) for x, y in ((GX0 + 0.1, YF + 0.1), (BED0 - 0.1, YF + 0.1), (BED0 - 0.1, YB - 0.1), (XS - 0.1, YB - 0.1), (XS - 0.1, YA - 0.1), (GX0 + 0.1, YA - 0.1))], 'pool': [_px((mx(LANT[0] + r_ * math.cos(R(a_))), my(LANT[1] + r_ * math.sin(R(a_))), mz(0.06))) for r_ in (0.2, 0.35) for a_ in range(60, 241, 30)],
      'winBe': [_q(SIDE_W, 4.35, 4.38, 1.0, 2.3, 0.0), _q(SIDE_W, 5.12, 5.15, 1.0, 2.3, 0.0)],
      'doorleaf': _q(FRONT_W, DOORX - DOORW / 2, DOORX + DOORW / 2, ZF, ZF + DOORH, mz(0.03)),
      'doorcoral': _q(FRONT_W, DOORX + 0.24, DOORX + 0.31, ZF + 0.2, ZF + 1.9, mz(0.03)),
      'doorglass': _q(FRONT_W, DOORX - 0.24, DOORX + 0.16, ZF + 0.5, ZF + 1.8, mz(0.037)),
      'parasol': _c((mx(PARA[0] - 0.3), my(PARA[1] - 0.3), mz(RZ + 2.3)), 0.3), 'bush': _c((mx(6.1), my(0.3), mz(CH + 0.35)), 0.13),
      'blossom': _c((TREE_C.x, TREE_C.y, mz(CRZ + 0.6)), 0.3),
      'screen': _px((mx(MNX), my(MNY - 0.02), G + mz(MNZ))),
      'floor_lit': _px((-0.26, -1.86, FLOOR_Z)), 'shadow_a': _px((1.0, 1.3, FLOOR_Z)), 'shadow_b': _px((1.1, 1.25, FLOOR_Z)),
      'tree': _c((TREE_C.x, TREE_C.y, mz(CRZ + 0.1)), 1.0),
      'sign': _q(FRONT_W, SIGNX - _sw / 2, SIGNX + _sw / 2, _sc - 0.35, _sc + 0.35, mz(0.22) / 1.0),
      'building': [_px(p) for p in ((mx(0), my(0.6), 0), (mx(4), my(0), 0), (mx(7), my(0), 0), (mx(7), my(4), 0), (mx(7), my(4), mz(CH)), (mx(6), my(5.5), mz(WH)),
                                    (mx(0), my(5.5), mz(WH)), (mx(0), my(0.6), mz(WH)))],
      'crop': [_px((mx(0.8), my(-0.3), 0)), _px((mx(7), my(4.0), mz(CH)))]}
for i in range(4):
    px['paneS%d' % i] = _q(SIDE_C, 0.5 + i * 0.775 + 0.08, 0.5 + (i + 1) * 0.775 - 0.08, ZF + 0.1, ZF + GLZ - 0.1, -0.1)
for i in range(3):
    px['paneF%d' % i] = _q(FRONT_C, 4.45 + i * 0.7 + 0.08, 4.45 + (i + 1) * 0.7 - 0.08, ZF + 0.1, ZF + GLZ - 0.1, -0.1)
px['streaks'] = [[_px(tuple(v)) for v in q] for q in STREAKS]
px['sign_info'] = dict(fits=SIGN['fits'], need=SIGN['need_m'], limit=SIGN['limit_m'], roof_clear=SIGN['roof_clear_m'], door_gap=SIGN['door_gap_m'])
json.dump(px, open(OUT + '.json', 'w'))
if SAMPLES == 0:
    print('CHECK ONLY: no render')
    sys.exit(0)
if MODE.startswith('b:'):  # calibration crop: b:x0,y0,x1,y1 as image fractions (y from the top); same camera, same size
    _b = [float(v) for v in MODE[2:].split(',')]
    sc.render.use_border, sc.render.use_crop_to_border = True, False
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = _b[0], _b[2], 1 - _b[3], 1 - _b[1]

bpy.ops.render.render(write_still=True)
