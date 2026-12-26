# Isometric diorama: Nike store (personal, non-commercial portfolio piece) on its own base plate. Target: ref/user_05.jpg.
# Run: blender -b -P diorama_nike.py -- <abs out.png> <samples> [size]     (samples 0 = geometry checks only, no render)
# Also writes <out>.json with pixel positions of named sample points and polygons (for measuring).
# COPY of diorama_mcd.py: the shared rig (render, grade, camera, backdrop, lights, plate, glass + glow, paving, people
# import) is unchanged. New here (blocks marked NIKE): shell, dark tray roof + swoosh, pilasters, awnings, wordmark,
# store interior, cone trees, box stack, branded boxes, bench, people.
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

# ================================================================ NIKE STORE (new; numbers measured on ref/user_05.jpg)
# user_05: W : D : H about 1 : 0.84 : 0.72, one tall storey, flat dark tray roof carrying a white swoosh, pale walls.
X0, X1, Y0, Y1 = -0.63, 0.65, -0.25, 1.00   # r2: 1.28 x 1.25 outer walls (long side -20%); front = -Y (sunlit), visible side = +X (shade)
ZK = 1.15                                   # r2: wall heights +15% (user_05: wall height / left width 0.88)
# r3: wall (ground to the cornice underside, skirting included) = 0.895 of the left face width on screen
# (0.819 z / 0.7071 W; r2 was 1.00 at z 1.104). Above it: two cornice steps (2 x 0.017), then a thin fascia (0.068).
WALLT = 0.989
DECK, TH, G = WALLT + 0.034, 0.05, 0.11     # top of the wall body (fascia underside), wall thickness, interior floor top
H = DECK + 0.068                            # roof rim top (fascia 0.6 of r2's)
GZ0, GZ1 = G, 0.643                         # glazing bottom / top (r3: head 0.10 of the wall lower: 0.75 -> 0.65 of WALLT)
CEIL = GZ1 + 0.092
GZS0 = G + 0.107                            # r2: side glazing starts above a 0.5 m stall riser
GND = 0.008                                 # top of the brick paving
YO = Y0 + 0.15
FRONT, SIDE = FR(Y0), SD(X1)
ICX, ICY = (X0 + X1) / 2, (Y0 + Y1) / 2
IX0, IX1, IY0, IY1 = X0 + TH, X1 - TH, Y0 + TH, Y1 - TH
# bases are stronger / bluer than the rendered targets (high-key light + AgX wash them out); tuned on the low tests
# t1: gold #FFBE00 rendered washed peach (255,219,182, clipped); red #B8322A (250,117,96); bands L109 lit / 81 shade
# t2: gold #AC9400 (234,194,121) sat 48%: AgX bleaches bright yellow, so darker again and no white specular;
# red #A03A34 (233,96,68) hue 10; lit band #25272B went brown (84,67,52) under the warm sun, so bluer
# t3: gold #967F00 (222,173,75) hue 40 sat 66%; red (229,98,83) sat 64%; lit band (80,66,56) still warm (red canopy bounce)
# r2: mid-dark saturated gold base + emission of the brand yellow (albedo alone washes to peach); red: green halved
GOLD_HEX, GOLDS_HEX, RED_HEX, CHAR_HEX, CHARS_HEX = '#968600', '#E6C200', '#8A1A1C', '#1A2733', '#585C63'  # r2: shaded charcoal lighter (#4A4E55 fell to L46 once the shade fill was cut)
GOLD_E = 0.09  # t3: 0.12 rendered (209,163,53), blue p90 73; t2: 0.2 rendered (214,170,64), blue p90 86; t1: 0.6 rendered (231,193,120): AgX lifts blue with brightness (swatches: 0 -> B 1, 0.3 -> B 80, 0.6 -> B 118)
# r3: AgX lifts blue with brightness whatever the source. M-alone: #C98A00 / #B07400 + #FFB000 or #FF9C00 at 0.4-0.8 all went
# peach (242-250, 179-197, 118-148). Flat swatches in the scene, no emission: #968600 (211,164,41), #A8A000 (222,188,92),
# #C0B400 (234,202,128); #A89000 + #FFD000 0.15 (230,184,102), 0.3 (235,193,119); negative-blue emission changed nothing.
# So: olive-yellow base (hue 54: the warm sun turns it to hue 43) and only a trace of emission for the side faces.
# t2 #A89C00 + #FFE000 0.2: M mean (223,189,93); t3 #A29400 + #FFD000 0.08: (213,172,68)
GOLD_HEX, GOLD_EHEX, GOLD_E = '#A89700', '#FFC800', 0.12
# r4 M-alone tests (256 px; auditor mask, mean / top-10% 'p90'; adopt only if p90 R 240+ and B under 95): v1 #B8A000 rough 0.25
# coat 0.3 -> (222,178,90) / (237,196,126); v2 emission-only front (1,0.70,0) at 0.9 -> (212,179,82) / (226,196,111); v3 at 1.4 ->
# (222,193,113) / (240,215,151). All fail on blue: the r3 recipe stays (VAR '' below).
GOLD_R = 0.35
if VAR == 'v1':  # r4 test: brighter base, glossier, thin clearcoat
    GOLD_HEX, GOLD_R = '#B8A000', 0.25
M_GOLD = glow(mat('gold', lin(GOLD_HEX), GOLD_R, bevel=0.003), lin(GOLD_EHEX), GOLD_E)
_gb = next(n for n in M_GOLD.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
_gb.inputs['Specular IOR Level'].default_value = 0.0
if VAR == 'v1':
    _gb.inputs['Coat Weight'].default_value = 0.3
M_GOLDF = None  # front-face material of both Ms (None = the body material)
if VAR in ('v2', 'v3'):  # r4 test: pure-emission front face with zero blue; sides as before
    M_GOLDF = glow(mat('gold_front', (0, 0, 0, 1), 0.5, bevel=0.0), (1.0, 0.70, 0.0, 1), 0.9 if VAR == 'v2' else 1.4)
GOLDS_E = 0.5  # t1: #D9A000 + #FFB000 at 0.9 rendered pale (239,188,120)
M_GOLDS = glow(mat('gold_shade', lin('#B09400'), 0.4, bevel=0.003), lin('#FFC800'), GOLDS_E)  # small M sits in shade; r3: same family as the roof M
M_TILEY = glow(mat('tile_yellow', lin(GOLDS_HEX), 0.4, bevel=0.003), lin(GOLDS_HEX), 0.5)  # r2's shade yellow, kept for bollard bands and menu tiles
M_RED = mat('red', lin(RED_HEX), 0.45, drift=0.04, dscale=6, bevel=0.004)
# t1: #A02A2C rendered (223,79,50) on the canopy but (210,30,0) on a bare swatch: the coral is the gloss mirroring the pale paving
next(n for n in M_RED.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = 0.32  # t2: 0.25 with #931A1C gave (209,46,13)
M_CHAR = mat('charcoal', lin(CHAR_HEX), 0.5, bump=0.2, bscale=200, drift=0.06, dscale=6, fine=0.06, fscale=120, rvar=0.06)
# the shaded +X band gets its own lighter base (shop lesson: dark colours on the shade side crush)
M_CHARS = mat('charcoal_shade', lin(CHARS_HEX), 0.5, bump=0.2, bscale=200, drift=0.06, dscale=6, fine=0.06, fscale=120, rvar=0.06)
M_PANEL = mat('panel', lin('#E3E1DD'), 0.6, drift=0.03, dscale=6, fine=0.05, fscale=120, rvar=0.05, bevel=0.004)
ROOFP_HEX, UNIT_HEX = '#777B81', '#8E9090'  # r3: deck value x1.06 (user_03 roof L177; lifts the M's soft shadow over L100)
#  # t2: neutral #747574 rendered L165 but warm (sat 23): bluer base  # r2: deck albedo x0.75 (was #ACADAB, rendered L203); t1: x0.75 (#979896) still rendered L197, grey swatches put L165 near albedo 0.175; units a little lighter than the deck
M_ROOFP = mat('roof_pale', lin(ROOFP_HEX), 0.8, bump=0.3, bscale=260, drift=0.05, dscale=5, fine=0.06, fscale=160, rvar=0.06, bevel=0.003)
M_SEAM = mat('roof_seam', lin('#7C7E7D'), 0.7, bevel=0.0)
M_UNIT = mat('unit', lin(UNIT_HEX), 0.5, drift=0.03, dscale=10, bevel=0.005)
M_SKY = glow(mat('skylight_glass', lin('#8F8676'), 0.25, bevel=0.002), (1.0, 0.62, 0.25, 1), 0.25)  # faint warm glow
M_BOLL = mat('bollard', lin('#3A3D42'), 0.5, bevel=0.003)
M_FAN = mat('fan', lin('#80858A'), 0.5, bevel=0.002)
M_KRAFT = mat('kraft', lin('#C9A26B'), 0.9, bevel=0.002)
M_MENU = glow(mat('menu_board', lin('#F2E8D8'), 0.6, bevel=0.0), lin('#FFE2B8'), 0.6)
M_BOOTH = mat('booth', lin('#C8924E'), 0.6, bevel=0.006)  # t1: red benches pulled the side-pane glow hue to 24
# t1: the shop's letter glow (1.5) clipped 20% of the bigger letters here
M_LETTER = glow(mat('letter_mcd', lin('#F4F1EA'), 0.4, bevel=0.0), lin('#F4F1EA'), 0.3)
M_BALLOON = glow(mat('balloon', lin('#8F72E4'), 0.5, bevel=0.0), (0.10, 0.03, 1.0, 1), 0.55)  # shop parasol recipe, lighter base (t1: 157,148,231; t2: 177,166,231)
M_EMB = M_RED                               # person() puts this on cup sleeves
CLOTH['crew'] = mat('cloth_crew', lin('#454A52'), 0.85, bevel=0.0)
# r3: calm tops (rendered saturation 60% max inside, 65% outside): sage, mustard, soft blue, terracotta; i = inside (amber light)
for _k, _h in (('sage2', '#86A87C'), ('mustard', '#C9A85E'), ('softblue', '#7F9CC4'), ('terra', '#C29C8E'),
               ('isage', '#7FA98A'), ('imustard', '#C4B088'), ('iblue', '#7C9CCB'), ('iterra', '#BE9488')):
    CLOTH[_k] = mat('cloth_' + _k, lin(_h), 0.85, bevel=0.0)
for _k, _h in (('skin1', '#E2B594'), ('skin2', '#B98562'), ('skin3', '#8C5C3E'), ('skin4', '#F0CBAE')):  # r4: interior skin, value x0.8
    CLOTH['i' + _k] = mat('cloth_i' + _k, tuple(x * 0.8 ** 2.2 for x in lin(_h)[:3]) + (1,), 0.85, bevel=0.0)

# ---- NIKE materials (bases darker than the rendered targets: high-key light + AgX lift them)
# t1: roof #4B4E53 rendered warm (129,112,96), swoosh #D8D5CE (235,222,210): bluer roof, lighter swoosh
CRATE_HEX = '#B4B0B2'  # r2: greige; r1 #A8998C rendered tan (168,131,99), user_05 (193,168,151)
SHOEW_HEX = '#DAD7D0'
ROOFD_HEX, RIM_HEX, SWOOSH_HEX, AWN_HEX = '#45515C', '#4A5764', '#F2F0EA', '#DAD7CF'  # r5: neutral warm greys (r4 '#262F37' -> (62,57,50), '#3A4C63' -> navy (97,103,108) / (31,39,49))  # t2: #3B444E -> (106,98,89), #E8E6E0 -> (238,227,217)
M_ROOFD = mat('roof_dark', lin(ROOFD_HEX), 0.9, bump=0.3, bscale=260, drift=0.05, dscale=5, fine=0.06, fscale=160, rvar=0.06, bevel=0.003)
M_RIM = mat('roof_rim', lin(RIM_HEX), 0.6, drift=0.03, dscale=6, fine=0.05, fscale=120, rvar=0.05, bevel=0.004)
RIMS_TINT = (2.2, 2.7, 2.5)  # r5: the coping's shaded (+X) faces, same grey lifted and cooled (as AWNS_TINT does for the awning): the plain grey fell to L 45 there, user_05 (70,92,100)
M_RIMS = mat('roof_rim_shade', tuple(c * k for c, k in zip(lin(RIM_HEX)[:3], RIMS_TINT)) + (1,), 0.6, drift=0.03, dscale=6, fine=0.05, fscale=120, rvar=0.05, bevel=0.004)
SWOOSH_HEX, SWOOSH_E = '#EEF1F6', 0.2  # r2: cooler base + faint cool glow (r1 rendered (229,218,207); user_05 (242,238,231), side only slightly darker)
M_SWOOSH = glow(mat('swoosh_white', lin(SWOOSH_HEX), 0.45, bevel=0.004), (0.9, 0.95, 1.0, 1), SWOOSH_E)
# Side faces: user_05's are DARK under a pale rounded roll-off (measured below the top edge: L 240 -> 190 -> 140 over 4 px, then 40-90),
# so they get a grey base and no glow. t1 white + 0.2 glow rendered (167,166,164); t2 white + 0.6 glow (188,188,186) and the
# auditor's mask then counts the sides as swoosh (tail thickness 0.12 instead of 0.08). For a pale side: SWSIDE_HEX = SWOOSH_HEX.
SWSIDE_HEX = '#707070'   # r5b: neutral grey (audit 5: a teal sampled in shadow is light, not paint)
# r4:   # r4: was #9DA1A8, which rendered L 54-87 against the darker roof (61)
M_SWSIDE = mat('swoosh_side', lin(SWSIDE_HEX), 0.6, bevel=0.004)
M_AWN = mat('awning', lin(AWN_HEX), 0.85, bump=0.3, bscale=400, bevel=0.0)
M_LSIDE = mat('letter_side', lin('#2A2E2C'), 0.5, bevel=0.0)
M_CRATE = mat('crate', rand=shades(CRATE_HEX, 0.05), rough=0.8, bump=0.3, bscale=200, bevel=0.004)
M_KBOX = mat('shoebox_kraft', lin('#8E6E58'), 0.8, bevel=0.003)
M_DBOX = mat('shoebox_dark', lin('#3A3D42'), 0.6, bevel=0.003)
M_MANN = mat('mannequin', lin('#D9D4CC'), 0.5, bevel=0.0)
SHOE_M = [mat('shoe_%d' % i, lin(h), 0.5, bevel=0.0) for i, h in enumerate(('#B8402E', '#D08A30', '#3E6FB8', '#2B2D2B', '#8FAE4A', '#E4E1DA'))]
JERSEY_M = [mat('jersey_%d' % i, lin(h), 0.8, bevel=0.0) for i, h in enumerate(('#B8402E', '#2F4F8F'))]
CONE_HEX = '#75798D'  # t4: #72798C (76,76,56) sat 27; t3: #737A84 (74,73,51) sat 32; t1: #819285 rendered (85,85,51) sat 40: bluer base against the warm sun; t2: #78868F (80,81,59) sat 26;  # r2: #567A5E at saturation x0.4, value x1.2 (r1 rendered (58,68,32) sat 53; user_05 (74,71,59))
# r2: the shaded (+X) wall gets its own plaster / trim bases (value SHADE_ALB, tint SHADE_TINT); 1.0 / white = same as the lit side
SHADE_ALB, SHADE_TINT = 1.0, (0.528, 0.650, 0.796)  # r5: half the gap to (123,134,143); r4 (0.56, 0.66, 0.79) -> (130,136,142)
# r4:  # t1: fill x0.84 + cool tint alone left the shade wall at (176,168,161); target (132,137,143)
WALL_HEX, TRIM_HEX = '#DCD0CB', '#D7CCC5'  # r5: lit wall half the gap to (235,216,202); r4 #E8E6E3 / #E3E1DD -> (241,230,221). Shade bases keep the r4 hexes.
M_PLASTER = mat('plaster_nike', lin(WALL_HEX), 0.85, bump=PL_BUMP, bscale=170, drift=0.025, dscale=5, fine=PL_FINE, fscale=170, rvar=0.06)
M_PANEL = mat('panel_nike', lin(TRIM_HEX), 0.6, drift=0.03, dscale=6, fine=0.05, fscale=120, rvar=0.05, bevel=0.004)
_sh = lambda h: tuple(c * SHADE_ALB * t for c, t in zip(lin(h)[:3], SHADE_TINT)) + (1,)
M_PLASTERS = mat('plaster_shade', _sh('#E8E6E3'), 0.85, bump=PL_BUMP, bscale=170, drift=0.025, dscale=5, fine=PL_FINE, fscale=170, rvar=0.06)
M_PANELS = mat('panel_shade', _sh('#E3E1DD'), 0.6, drift=0.03, dscale=6, fine=0.05, fscale=120, rvar=0.05, bevel=0.004)
M_CONE = mat('cone_leaf', rand=shades(CONE_HEX, 0.10), rough=0.65, bevel=0.0, island=True, hue=0.012, transl=0.4)

# ---------------------------------------------------------------- shell (pale body; trim is applied on top)
walls = box((ICX, ICY, DECK / 2), (X1 - X0, Y1 - Y0, DECK), M_PLASTER, name='walls')
walls.data.materials.append(M_PLASTERS)
for _p in walls.data.polygons:
    if _p.normal.x > 0.9:
        _p.material_index = 1
cut(walls, (ICX, ICY, (CEIL - 0.05) / 2), (IX1 - IX0, IY1 - IY0, CEIL + 0.05))
# warm-painted inner skin (4 mm), ceiling included, so the lit room reads golden through the glass
liner = box((ICX, ICY, CEIL / 2), (IX1 - IX0 - 0.002, IY1 - IY0 - 0.002, CEIL - 0.004), M_INT, name='liner')
cut(liner, (ICX, ICY, (CEIL - 0.056) / 2), (IX1 - IX0 - 0.01, IY1 - IY0 - 0.01, CEIL + 0.044))
# ---- copied unchanged from diorama_shop.py, lines 660-671
def window(side, u, z, w, h, nv=1):
    """House window() with dark metal frames, no sill, no horizontal bars."""
    P, S = side
    for t_ in (walls, liner):
        cut(t_, P(u, -TH / 2, z), S(w, 0.2, h))
    t = 0.016
    for s in (-1, 1):
        box(P(u + s * (w / 2 - t / 2), -0.02, z), S(t, 0.03, h), M_FRAME)
        box(P(u, -0.02, z + s * (h / 2 - t / 2)), S(w, 0.03, t), M_FRAME)
    for i in range(1, nv + 1):
        box(P(u - w / 2 + i * w / (nv + 1), -0.02, z), S(t * 0.7, 0.018, h), M_FRAME)
    box(P(u, -0.022, z), S(w, 0.004, h), M_GLASS, name='glass')
# ---- end of copy

W_, D_ = X1 - X0, Y1 - Y0
GZC, GZH = (GZ0 + GZ1) / 2, GZ1 - GZ0
GZSC, GZSH = (GZS0 + GZ1) / 2, GZ1 - GZS0
FU0, FU1, SU0, SU1 = X0 + 0.16, X1 - 0.16, Y0 + 0.14, Y0 + 1.09   # glazed spans: front 75% of the facade width, side 76% (user_05: 76%)
window(FRONT, (FU0 + FU1) / 2, GZC, FU1 - FU0, GZH, nv=4)
window(SIDE, (SU0 + SU1) / 2, GZSC, SU1 - SU0, GZSH, nv=2)
PW = (FU1 - FU0) / 5                                    # front pane width
DOORU = FU0 + 2.5 * PW                                  # entrance = third pane (user_05: door left of centre, under the awning)
P, S = FRONT
box(P(DOORU, -0.02, G + 0.46), S(PW, 0.02, 0.012), M_FRAME)
box(P(DOORU, -0.02, G + 0.23), S(0.012, 0.02, 0.46), M_FRAME)
for s in (-1, 1):
    box(P(DOORU + s * 0.022, -0.004, G + 0.19), S(0.006, 0.012, 0.09), M_STEEL, name='handle')
glint(FRONT, FU0 + 3.5 * PW, GZC, PW, GZH)
glint(SIDE, SU0 + 2.5 * (SU1 - SU0) / 3, GZSC, (SU1 - SU0) / 3, GZSH)
glint(FRONT, FU0 + 1.5 * PW, GZC, PW, GZH, bw=0.045)
glint(SIDE, SU0 + 0.5 * (SU1 - SU0) / 3, GZSC, (SU1 - SU0) / 3, GZSH, bw=0.045)

# floor (as the shop's)
box((ICX, ICY, (G - 0.01) / 2), (IX1 - IX0 - 0.012, IY1 - IY0 - 0.012, G - 0.01), M_PLINTH, name='subfloor')
for i in range(14):
    w = (IY1 - IY0 - 0.012) / 14
    box((ICX, IY0 + 0.006 + (i + 0.5) * w, G - 0.005), (IX1 - IX0 - 0.012, w - 0.003, 0.01), M_FLOORW, name='board')

# ---------------------------------------------------------------- trim: string course, cornice, pilasters, frieze panels
SC0, SC1, CN0 = GZ1 + 0.017, GZ1 + 0.052, WALLT                       # string course over the glazing; cornice from CN0 to the wall top


def ring(z0, z1, proud, m, name, ms=None):
    for sy in (-1, 1):
        box((ICX, ICY + sy * (D_ / 2 + proud / 2), (z0 + z1) / 2), (W_ + 2 * proud, proud, z1 - z0), m, name=name)
    for sx in (-1, 1):
        box((ICX + sx * (W_ / 2 + proud / 2), ICY, (z0 + z1) / 2), (proud, D_, z1 - z0), ms if ms and sx > 0 else m, name=name)


ring(SC0, SC1, 0.014, M_PANEL, 'stringcourse', M_PANELS)
M_CORN = mat('cornice', lin('#EFECE4'), 0.6, drift=0.03, dscale=6, bevel=0.004)
M_CORNS = mat('cornice_shade', _sh('#EFECE4'), 0.6, drift=0.03, dscale=6, bevel=0.004)
# r4: two white-cream 0.10 m steps under the fascia, each followed by a 0.04 m dark shadow band. NOT the briefed profile
# (steps proud 0.10 / 0.05 m, 0.02 m gaps): this camera looks down 35 deg, so a step under an overhang d loses 0.7 d of its
# face (the fascia overhangs 0.24 m and hid the upper step), a gap under a step is never seen, and the soft sun's cast
# shadows only dipped L 232 -> 222 / 215 on the 1200 px crop (user_05: 236, 194, 220, 190). So the bands are nearly
# flush (0.01 m back each) and the two dark lines are their own darker fillets.
MU = 0.363 / 1.75                                          # scene units per metre (adult = 1.75 m)
CSH, CB1, CB2 = 0.10 * MU, 0.009, 0.008
CNA0 = DECK - CSH
CNB1 = CNA0 - CB1 - CSH                                    # underside of the lower white step
CNB0 = CNB1 - CB2                                          # underside of the cornice
M_CSHD = mat('cornice_line', lin('#9A9892'), 0.7, bevel=0.002)
M_CSHDS = mat('cornice_line_shade', _sh('#9A9892'), 0.7, bevel=0.002)
ring(CNA0, DECK, 0.044, M_CORN, 'cornice', M_CORNS)
ring(CNA0 - CB1, CNA0, 0.042, M_CSHD, 'cornice_line', M_CSHDS)
ring(CNB1, CNA0 - CB1, 0.040, M_CORN, 'cornice', M_CORNS)
ring(CNB0, CNB1, 0.038, M_CSHD, 'cornice_line', M_CSHDS)
ring(0.0, GZ0 - 0.004, 0.012, M_CHARS, 'basecourse')      # user_05: dark base band under the walls


def pilaster(side, u, w=0.11, m=M_PANEL):
    P, S = side
    box(P(u, 0.010, SC0 / 2), S(w, 0.020, SC0), m, name='pilaster')
    box(P(u, 0.014, G / 2), S(w + 0.012, 0.028, G), M_CHARS, name='pilaster_base')


def panel(side, u0, u1, z0, z1, t=0.012, m=M_PANEL):
    """Raised frame of a frieze panel (user_05: panelled frieze above the openings)."""
    P, S = side
    for z in (z0, z1):
        box(P((u0 + u1) / 2, 0.004, z), S(u1 - u0 + t, 0.008, t), m, name='panelframe')
    for u in (u0, u1):
        box(P(u, 0.004, (z0 + z1) / 2), S(t, 0.008, z1 - z0), m, name='panelframe')


for u in (X0 + 0.055, X1 - 0.055):
    pilaster(FRONT, u)
for u in (Y0 + 0.055, Y1 - 0.055):
    pilaster(SIDE, u, m=M_PANELS)
FZ0, FZ1 = SC1 + 0.03, CNB0 - 0.012   # r4: panel tops 0.03 m lower, clear of the deeper cornice;  # r3: panels fill the frieze from the awnings to the cornice
PNF = ((X0 + 0.14, -0.275), (0.243, X1 - 0.14))            # front frieze panels, either side of the wordmark
for u0, u1 in PNF:
    panel(FRONT, u0, u1, FZ0, FZ1)
PNS = [(Y0 + 0.14 + i * (D_ - 0.28) / 3 + 0.02, Y0 + 0.14 + (i + 1) * (D_ - 0.28) / 3 - 0.02) for i in range(3)]
for u0, u1 in PNS:
    panel(SIDE, u0, u1, FZ0, FZ1, m=M_PANELS)

# ---------------------------------------------------------------- dark tray roof (user_05: charcoal slab with a raised rim, no units)
OV, RIMW = 0.05, 0.07                                    # overhang past the walls, rim width
DZ = H - 0.035                                           # deck top, 0.035 below the rim
box((ICX, ICY, (DECK + DZ) / 2), (W_ + 2 * OV - 0.02, D_ + 2 * OV - 0.02, DZ - DECK), M_ROOFD, name='roofdeck')
_rim = box((ICX, ICY, (DECK + H) / 2), (W_ + 2 * OV, D_ + 2 * OV, H - DECK), M_RIM, name='coping')   # r3: one ring, no corner seams
_rim.data.materials.append(M_RIMS)
for _p in _rim.data.polygons:
    if _p.normal.x > 0.9:
        _p.material_index = 1
bevel_mod(_rim, 0.006, 2)
cut(_rim, (ICX, ICY, (DECK + H) / 2), (W_ + 2 * OV - 2 * RIMW, D_ + 2 * OV - 2 * RIMW, H - DECK + 0.1))
DX0, DX1, DY0, DY1 = X0 - OV + RIMW, X1 + OV - RIMW, Y0 - OV + RIMW, Y1 + OV - RIMW

# ---------------------------------------------------------------- awnings (user_05: two white ribbed awnings, one per visible facade)
# Shallower than user_05's (0.11 out, valance bottom at 0.645) so the iso camera still sees heads 0.085 behind the glass
# (a ray to the camera rises 1 per 1 of depth: glass is hidden above z 0.535).
# r2: solid canopies, 6 round ribs, depth +40% (r1 0.11 / 0.16). Glass is hidden above (valance bottom - depth): heads inside may be cut.
AWP, AWZ1, AWZ0 = 0.154, SC1, SC1 - 0.055                 # side awning
AWPF, AWZ0F = 0.18, SC1 - 0.10                           # front awning (r3: 0.224 / 0.12 re-fitted x0.8 so the lowered awning still shows glass)
RIBP = 0.008                                             # r3: rib crest above the canopy
AWNS_TINT = (0.58, 1.0, 1.5)   # t1: the briefed (0.62, 0.80, 0.92) rendered (130,140,137)   # r4: cool shaded awning (user_05 (126,155,171))
M_AWNS = mat('awning_shade', tuple(c * t for c, t in zip(lin(AWN_HEX)[:3], AWNS_TINT)) + (1,), 0.85, bump=0.3, bscale=400, bevel=0.0)


def awning(side, u0, u1, nrib, AWP=AWP, AWZ0=AWZ0, M_AWN=M_AWN):
    P, S = side
    bm = bmesh.new()
    for u in (u0, u1):
        for n_, z in ((0.014, AWZ1), (AWP, AWZ0), (AWP, AWZ0 - 0.010), (0.014, AWZ1 - 0.010)):
            bm.verts.new(P(u, n_, z))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish('awning', bm, M_AWN)
    box(P((u0 + u1) / 2, AWP - 0.003, AWZ0 - 0.020), S(u1 - u0, 0.006, 0.026), M_AWN, name='awning_valance')
    # r3: nrib broad rounded ribs (half-ellipse arches, sharp valleys) running down the slope
    sn, sz = AWP - 0.014, AWZ0 - AWZ1
    ln = math.hypot(sn, sz)
    nn, nz, NS, wr = -sz / ln, sn / ln, 8, (u1 - u0) / nrib
    bm, bc = bmesh.new(), bmesh.new()
    for k in range(nrib):
        rows = []
        for n_, z in ((0.014, AWZ1), (AWP + 0.004, AWZ0 + 0.004 * sz / sn)):
            pts = []
            for j in range(NS + 1):
                t = j / NS
                o = 0.001 + RIBP * math.sqrt(max(0.0, 1 - (2 * t - 1) ** 2))
                pts.append(P(u0 + (k + t) * wr, n_ + o * nn, z + o * nz))
            rows.append(pts)
        r0, r1 = [bm.verts.new(p) for p in rows[0]], [bm.verts.new(p) for p in rows[1]]
        for j in range(NS):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
        bc.faces.new([bc.verts.new(p) for p in rows[1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish('awning_ribs', bm, M_AWN, smooth=10 ** 6)
    finish('awning_ribcap', bc, M_AWN)
    for u in (u0 + 0.004, u1 - 0.004):
        tube('awning_arm', [[(Vector(P(u, 0.014, AWZ0 - 0.03)), 0.004), (Vector(P(u, AWP - 0.006, AWZ0 - 0.004)), 0.004)]], M_STEEL)


AWF0, AWF1 = X0 + 0.19, X0 + 0.99                        # user_05: front awning spans 15% to 77% of the facade
AWS0, AWS1 = Y0 + 0.10, Y0 + 1.08                        # side awning 8% to 86%
awning(FRONT, AWF0, AWF1, 8, AWPF, AWZ0F)
awning(SIDE, AWS0, AWS1, 8, M_AWN=M_AWNS)


# ---------------------------------------------------------------- wordmark (system font, sheared; white faces, dark sides)
def wordmark(body, loc, cap, width):
    cu = bpy.data.curves.new('sign_src', 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.shear = body, 1.0, 0.01, 'CENTER', 'CENTER', 0.28
    for f in ('C:/Windows/Fonts/impact.ttf', 'C:/Windows/Fonts/arialbd.ttf'):
        if os.path.exists(f):
            cu.font = bpy.data.fonts.load(f)
            break
    ob = bpy.data.objects.new('sign_src', cu)
    sc.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    cx, cy, kx, ky = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, width / (max(xs) - min(xs)), cap / (max(ys) - min(ys))
    for v in me.vertices:
        v.co = ((v.co.x - cx) * kx, (v.co.y - cy) * ky, v.co.z)
    me.materials.append(M_LETTER)
    me.materials.append(M_LSIDE)
    for p in me.polygons:
        p.material_index = 0 if p.normal.z > 0.9 else 1
    so = bpy.data.objects.new('sign', me)
    so.location, so.rotation_euler = loc, (R(90), 0, 0)
    sc.collection.objects.link(so)
    return so


# user_05: letters about 0.34 of the facade wide and 0.175 of the wall high, centred at 48% of the facade, on the frieze
# r2: width 0.72 of r1 (0.306 of the facade; user_05 0.31), cap 0.135 (r1 0.17), base 0.011 (0.05 m) clear above the awning ribs, extrusion x0.5
LW, LCAP = 0.34 * 1.6 * 0.72 * 1.15 * 0.93, 0.135 * 1.15 * 0.93     # r3: x1.15; r4: x0.93
LX, LZ = X0 + 0.48 * W_, SC1 + RIBP + 0.03 + LCAP / 2   # r4: 0.14 m sliver of wall under the letters;   # base 0.07 m clear above the rib crests
_s = wordmark('NIKE', (LX, Y0 - 0.014, LZ), LCAP, LW)
print('LETTERS width %.3f / facade %.2f = %.3f, cap %.3f / wall %.2f = %.3f' % (LW, W_, LW / W_, LCAP, H, LCAP / H))


# ---------------------------------------------------------------- swoosh (our own drawing: four cubic Beziers)
def swoosh_pts(n=24):
    """Closed outline of the tick, width 1 (hook at x = 0, tail tip at x = 1), y up: a long tapered tail, a smooth
    belly, a pointed hook. Checked flat (not sheared) in the scratchpad before use."""
    T, B, Hk, Nn = (1.0, 0.36), (0.205, 0.0), (0.118, 0.275), (0.232, 0.118)
    segs = ((T, (0.70, 0.215), (0.37, 0.0), B),            # outer edge: long straight run, then the belly
            (B, (0.02, 0.0), (-0.05, 0.12), Hk),           # round the belly up to the pointed hook tip
            (Hk, (0.085, 0.20), (0.12, 0.118), Nn),        # inside of the hook
            (Nn, (0.36, 0.118), (0.66, 0.235), T))         # upper edge of the tail, tapering to the tip
    pts = []
    for p0, p1, p2, p3 in segs:
        for i in range(n):
            t = i / n
            pts.append(tuple((1 - t) ** 3 * a_ + 3 * (1 - t) ** 2 * t * b_ + 3 * (1 - t) * t * t * c_ + t ** 3 * d_
                             for a_, b_, c_, d_ in zip(p0, p1, p2, p3)))
    return pts


def swoosh_local(width, fat=1.0):
    pts = [(x * width, y * fat * width) for x, y in swoosh_pts()]
    cx, cy = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2, (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    return [(x - cx, y - cy) for x, y in pts]


def swoosh(name, loc, rot, width, thick, m, fat=1.0, bev=0.0, pts=None, seg=2, m_side=None, roll=0.0):
    """Flat swoosh slab in its local XY plane (centred on its bounding box), thickness along local +Z."""
    pts = pts or swoosh_local(width, fat)
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    n = len(pts)
    if roll:
        # r5: quarter-round top edge built by hand in the top material (the bevel modifier was clamped to about 1 px by the
        # thin tail and took the side material). Radius = roll, less where the shape is narrower than about 3 x roll.
        ccw = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0
        nn, rr = [], []
        for i, (x, y) in enumerate(pts):
            tx, ty = pts[(i + 1) % n][0] - pts[i - 1][0], pts[(i + 1) % n][1] - pts[i - 1][1]
            k = math.hypot(tx, ty) or 1.0
            nx, ny = (-ty / k, tx / k) if ccw else (ty / k, -tx / k)      # inward
            across = [math.hypot(q[0] - x, q[1] - y) for q in pts if (q[0] - x) * nx + (q[1] - y) * ny > 0.7 * math.hypot(q[0] - x, q[1] - y) > 0]
            nn.append((nx, ny))
            rr.append(min(roll, 0.3 * min(across)) if across else 0.0)
        rings = [[bm.verts.new((x + nx * r * (1 - math.cos(q)), y + ny * r * (1 - math.cos(q)), thick - r * (1 - math.sin(q))))
                  for (x, y), (nx, ny), r in zip(pts, nn, rr)] for q in (1.5708 * k / seg for k in range(seg + 1))]
        hi = rings[-1]
        for ra, rb_ in zip([lo] + rings, rings):
            for i in range(n):
                bm.faces.new((ra[i], ra[(i + 1) % n], rb_[(i + 1) % n], rb_[i])).material_index = 1 if (m_side and ra is lo) else 0
        caps = [bm.faces.new(hi), bm.faces.new(lo[::-1])]
    else:
        hi = [bm.verts.new((x, y, thick)) for x, y in pts]
        caps = [bm.faces.new(hi), bm.faces.new(lo[::-1])]
        for i in range(n):
            bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i])).material_index = 1 if m_side else 0
    bmesh.ops.triangulate(bm, faces=caps, ngon_method='EAR_CLIP')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(name, bm, m, loc, rot)
    if m_side:
        ob.data.materials.append(m_side)
    if bev:
        md = ob.modifiers.new('bev', 'BEVEL')
        md.width, md.segments, md.limit_method, md.angle_limit = bev, seg, 'ANGLE', R(50)
    if bev or roll:
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.data.set_sharp_from_angle(angle=R(35))  # round bevel and smooth outline, crisp where top meets side before the bevel
    return ob


# user_05: the swoosh lies flat on the roof, tail toward the back-right corner (belly-to-tip about 52 degrees from +x),
# screen width 0.56 of the roof's screen width, a fat tick (bounding box 0.42 high per width on screen), slab about 0.07 of the wall.
# fit.py (scratchpad): the true tick cannot reach user_05's 0.42 screen height / width (its hook is far longer than the real
# mark's); fat 1.6 on the roof plane reads as a near-true tick once the camera foreshortens it by 0.57.
# r2: the roof swoosh is TRACED from user_05 (scratchpad nike2/trace.py): the top face's outline, taken out of the picture's
# shear into the roof plane (so it is fat here: height / width 0.70; the camera foreshortens it to 0.37), two smoothed arcs of
# 96 segments meeting at the hook tip and the tail tip. Unit width, centred on its bounding box, tail along +x.
SW_REF = [(-0.3263, 0.3503), (-0.3273, 0.3366), (-0.3292, 0.3231), (-0.3319, 0.3096), (-0.3352, 0.2964), (-0.3389, 0.2831), (-0.3426, 0.2700), (-0.3464, 0.2568), (-0.3502, 0.2436), (-0.3538, 0.2304), (-0.3573, 0.2172), (-0.3606, 0.2039), (-0.3637, 0.1905), (-0.3667, 0.1772), (-0.3696, 0.1638), (-0.3723, 0.1504), (-0.3749, 0.1369), (-0.3774, 0.1234), (-0.3796, 0.1099), (-0.3817, 0.0964), (-0.3833, 0.0828), (-0.3844, 0.0691), (-0.3849, 0.0554), (-0.3848, 0.0417), (-0.3839, 0.0281), (-0.3822, 0.0145), (-0.3796, 0.0010), (-0.3759, -0.0122), (-0.3711, -0.0250), (-0.3650, -0.0372), (-0.3579, -0.0489), (-0.3498, -0.0600), (-0.3409, -0.0704), (-0.3311, -0.0800), (-0.3204, -0.0886), (-0.3089, -0.0960), (-0.2966, -0.1020), (-0.2837, -0.1064), (-0.2703, -0.1094), (-0.2567, -0.1112), (-0.2431, -0.1119), (-0.2294, -0.1118), (-0.2157, -0.1111), (-0.2020, -0.1098), (-0.1884, -0.1082), (-0.1749, -0.1062), (-0.1614, -0.1040), (-0.1479, -0.1016), (-0.1344, -0.0992), (-0.1209, -0.0966), (-0.1075, -0.0939), (-0.0941, -0.0910), (-0.0808, -0.0880), (-0.0674, -0.0849), (-0.0540, -0.0820), (-0.0406, -0.0791), (-0.0273, -0.0761), (-0.0140, -0.0728), (-0.0007, -0.0696), (0.0127, -0.0664), (0.0261, -0.0635), (0.0394, -0.0605), (0.0527, -0.0572), (0.0659, -0.0536), (0.0791, -0.0499), (0.0923, -0.0463), (0.1056, -0.0430), (0.1190, -0.0400), (0.1324, -0.0370), (0.1457, -0.0337), (0.1589, -0.0300), (0.1720, -0.0260), (0.1850, -0.0219), (0.1980, -0.0176), (0.2111, -0.0134), (0.2241, -0.0093), (0.2373, -0.0053), (0.2505, -0.0017), (0.2638, 0.0015), (0.2772, 0.0045), (0.2905, 0.0076), (0.3038, 0.0110), (0.3170, 0.0147), (0.3300, 0.0188), (0.3431, 0.0230), (0.3561, 0.0272), (0.3691, 0.0315), (0.3821, 0.0358), (0.3951, 0.0401), (0.4082, 0.0443), (0.4212, 0.0486), (0.4342, 0.0529), (0.4472, 0.0571), (0.4603, 0.0611), (0.4735, 0.0649), (0.4867, 0.0685), (0.5000, 0.0718), (0.4854, 0.0606), (0.4702, 0.0501), (0.4545, 0.0405), (0.4383, 0.0317), (0.4219, 0.0233), (0.4054, 0.0152), (0.3888, 0.0072), (0.3722, -0.0009), (0.3557, -0.0091), (0.3393, -0.0176), (0.3230, -0.0261), (0.3067, -0.0346), (0.2903, -0.0432), (0.2740, -0.0516), (0.2576, -0.0600), (0.2411, -0.0683), (0.2247, -0.0767), (0.2083, -0.0850), (0.1919, -0.0935), (0.1756, -0.1020), (0.1593, -0.1106), (0.1430, -0.1192), (0.1266, -0.1278), (0.1103, -0.1364), (0.0941, -0.1450), (0.0779, -0.1537), (0.0617, -0.1625), (0.0455, -0.1714), (0.0293, -0.1802), (0.0131, -0.1889), (-0.0032, -0.1976), (-0.0195, -0.2062), (-0.0358, -0.2147), (-0.0522, -0.2231), (-0.0686, -0.2315), (-0.0850, -0.2400), (-0.1013, -0.2486), (-0.1175, -0.2574), (-0.1336, -0.2664), (-0.1497, -0.2753), (-0.1659, -0.2840), (-0.1823, -0.2925), (-0.1988, -0.3006), (-0.2155, -0.3084), (-0.2325, -0.3156), (-0.2496, -0.3224), (-0.2669, -0.3287), (-0.2844, -0.3346), (-0.3019, -0.3401), (-0.3197, -0.3449), (-0.3378, -0.3486), (-0.3561, -0.3503), (-0.3745, -0.3495), (-0.3926, -0.3459), (-0.4097, -0.3393), (-0.4256, -0.3300), (-0.4399, -0.3184), (-0.4523, -0.3048), (-0.4630, -0.2898), (-0.4719, -0.2737), (-0.4794, -0.2568), (-0.4854, -0.2394), (-0.4901, -0.2216), (-0.4938, -0.2036), (-0.4966, -0.1853), (-0.4985, -0.1670), (-0.4996, -0.1486), (-0.5000, -0.1302), (-0.4996, -0.1118), (-0.4986, -0.0934), (-0.4969, -0.0750), (-0.4945, -0.0568), (-0.4914, -0.0386), (-0.4875, -0.0206), (-0.4829, -0.0027), (-0.4778, 0.0150), (-0.4722, 0.0325), (-0.4663, 0.0500), (-0.4600, 0.0673), (-0.4535, 0.0845), (-0.4468, 0.1017), (-0.4398, 0.1187), (-0.4326, 0.1357), (-0.4252, 0.1526), (-0.4176, 0.1694), (-0.4098, 0.1861), (-0.4019, 0.2027), (-0.3938, 0.2193), (-0.3857, 0.2358), (-0.3775, 0.2523), (-0.3692, 0.2688), (-0.3608, 0.2852), (-0.3523, 0.3015), (-0.3437, 0.3178), (-0.3350, 0.3341)]
SW_K = 1.0   # r4: NOT the briefed x2.5. Measured on user_05: dark side band 17 px under a 304 px wide top = 0.056 of the width;
# ours at x1.0 is 23 px / 403 = 0.057, at x2.25 it was 52 px = 0.129 (a monolith). The reference's 'side / top 0.24' on the
# auditor's mask is its pale rounded roll-off (4 px: L 223, 197, 201, 174) over a side much darker than the roof (42 vs 110):
# so a wider bevel and a darker side instead.   # r4: extrusion
SW_ROT, SW_W, SW_T, SW_C = 0.5186, 1.0321 * 1.03, 0.07 * 0.75 * 1.6 * SW_K, (0.549, 0.524)   # rotation, width (x1.03: screen width / roof 0.56), relief x0.75, centre as roof fractions
_cx, _cy = X0 - OV + (SW_C[0] + 0.018) * (W_ + 2 * OV), Y0 - OV + SW_C[1] * (D_ + 2 * OV)
SWV = [(_cx + (x * math.cos(SW_ROT) - y * math.sin(SW_ROT)) * SW_W, _cy + (x * math.sin(SW_ROT) + y * math.cos(SW_ROT)) * SW_W) for x, y in SW_REF]
assert all(DX0 + 0.03 < x < DX1 - 0.03 and DY0 + 0.03 < y < DY1 - 0.03 for x, y in SWV), "swoosh leaves the roof deck"
# sunk 0.01 into the deck so the bevelled bottom edge leaves no gap; flat top, 0.04 m round bevel in 4 segments
swoosh('swoosh', (_cx, _cy, DZ - 0.01), (0, 0, SW_ROT), SW_W, SW_T + 0.01, M_SWOOSH, roll=0.011 * SW_W, seg=4, m_side=M_SWSIDE, pts=[(x * SW_W, y * SW_W) for x, y in SW_REF])
_sx = [(x + y) / 2 ** 0.5 for x, y in SWV]
_sy = [0.406 * (y - x) for x, y in SWV]
print('SWOOSH width %.2f | screen width / roof width %.3f (user_05 0.56) | screen h/w %.3f (0.39)' % (
    SW_W, (max(_sx) - min(_sx)) / ((W_ + D_ + 4 * OV) / 2 ** 0.5), (max(_sy) - min(_sy)) / (max(_sx) - min(_sx))))
# ---- copied unchanged from diorama_shop.py, lines 811-889
_balls = {}


def ball(loc, scale, m, rot=(0, 0, 0)):
    if m.name not in _balls:
        _balls[m.name] = ico_mesh('ball', m, 3)
    return inst(_balls[m.name], loc, rot, scale, name='ball')


PH = 0.363          # standing height: 1.7 m where the 0.46 door is about 2.15 m
PEOPLE, OBS = {}, []  # name -> [(centre, radius)] body spheres; obstacles as (name, lo, hi) boxes


def obs(name, c, sz):
    c = Vector(c)
    OBS.append((name, c - Vector(sz) / 2, c + Vector(sz) / 2))


def person(name, x, y, z0, top, pants, skin, hair, pose='stand', ang=0.0, apron=False, cup=False, hands=None, long_hair=False, seat=0.081):
    """Rounded figure: head, neck, torso, two arms, two legs. Local frame = (forward, left, up) from the feet.
    pose: stand | walk | sit (z0 = floor; the hips rest on a 0.081 chair seat). hands = [(f, l, u), (f, l, u)]."""
    C = CLOTH
    fw, lf, O = Vector((math.cos(ang), math.sin(ang), 0)), Vector((-math.sin(ang), math.cos(ang), 0)), Vector((x, y, z0))
    W = lambda f_, l_, u_: O + fw * f_ + lf * l_ + Vector((0, 0, u_))
    sph, tubes = [], {}

    def B(p, sc_, m):
        ball(p, sc_, C[m], (0, 0, ang))
        r_ = min(sc_)  # an ellipsoid is checked as spheres of its smallest radius spread along its longer axes
        sph.append((Vector(p), r_))
        for ax, e in zip((fw, lf, Vector((0, 0, 1))), sc_):
            if e > r_:
                sph.extend([(Vector(p) + ax * (e - r_), r_), (Vector(p) - ax * (e - r_), r_)])

    def T(pts, m):
        tubes.setdefault(m, []).append(pts)
        for (p0, r0), (p1, r1) in zip(pts, pts[1:]):
            for i in range(5):
                sph.append((p0.lerp(p1, i / 4), r0 + (r1 - r0) * i / 4))

    sit = pose == 'sit'
    ds = seat - 0.081
    hip = 0.101 + ds if sit else 0.168
    dz = hip - 0.168
    for k in (-1, 1):
        if sit:
            knee, ank = W(0.072, k * 0.022, 0.098 + ds), W(0.050, k * 0.022, 0.014)
        elif pose == 'walk':
            knee, ank = W(k * 0.022, k * 0.02, 0.088), W(k * 0.045, k * 0.02, 0.014)
        else:
            knee, ank = W(0, k * 0.021, 0.086), W(0, k * 0.021, 0.014)
        T([(W(0, k * 0.02, hip), 0.017), (knee, 0.014), (ank, 0.011)], pants)
        B(knee, (0.014,) * 3, pants)
        B(ank + fw * 0.009 - Vector((0, 0, 0.005)), (0.019, 0.011, 0.009), 'shoe')
    B(W(0, 0, hip + 0.004), (0.029, 0.04, 0.028), pants)
    B(W(0, 0, 0.232 + dz), (0.03, 0.042, 0.072), top)
    if apron:
        B(W(0.008, 0, 0.215 + dz), (0.028, 0.037, 0.068), 'apron')
    hands = hands or ([(0.05, -0.035, 0.228), (-0.03, 0.05, 0.165)] if pose == 'walk' else
                      [(0.068, -0.03, 0.158), (0.068, 0.03, 0.158)] if sit else [(0.0, -0.052, 0.165), (0.0, 0.052, 0.165)])
    for k, h in zip((-1, 1), hands):
        sh, hd = W(0, k * 0.046, 0.283 + dz), W(*h)
        el = sh.lerp(hd, 0.5) + fw * -0.012 + lf * (k * 0.008) - Vector((0, 0, 0.022))
        B(sh, (0.0135,) * 3, top)
        T([(sh, 0.012), (el, 0.0105), (hd, 0.009)], top)
        B(hd, (0.0105,) * 3, skin)
    T([(W(0, 0, 0.292 + dz), 0.011), (W(0, 0, 0.318 + dz), 0.010)], skin)
    B(W(0, 0, 0.336 + dz), (0.027,) * 3, skin)
    B(W(-0.005, 0, 0.343 + dz), (0.0285, 0.0285, 0.024), hair)
    if long_hair:
        B(W(-0.014, 0, 0.322 + dz), (0.02, 0.026, 0.03), hair)
    if cup:  # cup=2: in the second (left) hand
        hc = hands[1 if cup == 2 else 0]
        c = W(hc[0] + 0.004, hc[1], hc[2] + 0.016)
        cyl(c, 0.0085, 0.026, M_WHITE, seg=12, r2=0.0105, name='cup')
        cyl(c - Vector((0, 0, 0.002)), 0.0098, 0.009, M_EMB, seg=12, name='cup_sleeve')
    for m, sp in tubes.items():
        tube('limbs', sp, C[m])
    PEOPLE[name] = sph
# ---- end of copy

# ---- r5: every figure comes from people.py (the peg person()/child() above are no longer called)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import make_person, SPECS as PSPECS, shade as pshade
FIG = {}  # name -> dict(p = floor point, top = head top z, inside, grp, sit)


def fig(name, spec, x, y, z0, heading, grp=None, inside=False, **over):
    """people.py figure at adult height PH (the old pegs' height). heading 0 faces -Y; +45 faces the camera.
    inside = skin value x0.8 (warm lamps bleach faces)."""
    s = dict(PSPECS[spec], **over)
    s['name'] = name
    if inside:
        s['skin'] = pshade(s['skin'], 0.8)
    _r = random.getstate()  # figures must not shift the random sequence of the kept props
    root = make_person(s, (x, y, z0), heading, PH)
    random.setstate(_r)
    bpy.context.view_layer.update()
    for ob in root.children:
        if ob.name.split('.')[1] == 'balloon':
            ob.data.materials[0] = M_BALLOON  # the one purple accent keeps its tuned recipe
            FIG['_balloon'] = sum((ob.matrix_world @ Vector(c) for c in ob.bound_box), Vector()) / 8
    zt = max((ob.matrix_world @ Vector(c)).z for ob in root.children if ob.type == 'MESH'
             and ob.name.split('.')[1] in ('head', 'hair', 'cap') for c in ob.bound_box)
    FIG[name] = dict(p=Vector((x, y, z0)), top=zt, inside=inside, grp=grp or name, sit=s['pose'] == 'sit')
    return root



# ---------------------------------------------------------------- NIKE interior (everything within ~0.3 of the two glazed walls)
# The camera sees a thing d behind a glass wall shifted d along that wall (and d up), so plan positions are offset by d.
# Front panes (x): 1 mannequins, 2 try-on bench, 3 door, 4 low shoe table, 5 browser in front of a shoe wall.
# Side panes (y): 1 counter, 2-3 shoe wall with the staff member in front of it.
def shoe(x, y, z, ang, m, s=1.0):
    """Small trainer: white sole + coloured wedge upper, toe toward local +x; 0.062 long (about 0.3 m)."""
    ln, wd = 0.062 * s, 0.024 * s
    box((x, y, z + 0.003 * s), (ln, wd, 0.006 * s), M_WHITE, rot=(0, 0, ang), name='shoe_sole')
    bm = bmesh.new()
    for lx, lz, k in ((-ln / 2, 0.006, 1.0), (ln / 2, 0.006, 1.0), (ln / 2, 0.014, 0.9), (-ln * 0.18, 0.034, 0.7), (-ln / 2, 0.034, 0.7)):
        for sy in (-1, 1):
            bm.verts.new((lx, sy * wd / 2 * k, lz * s))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish('shoe', bm, m, (x, y, z), (0, 0, ang))


SHOES = 0


def shoewall(side, u0, u1, zt=0.42, zs=(0.07, 0.18, 0.29), mb=M_PANEL):
    """Free-standing shoe wall: pale back board, three wood shelves, a row of coloured trainers on each (side view to the glass)."""
    global SHOES
    P, S = side
    du = Vector(P(1, 0, 0)) - Vector(P(0, 0, 0))
    ang = math.atan2(du.y, du.x)
    box(P((u0 + u1) / 2, -0.01, G + zt / 2), S(u1 - u0, 0.02, zt), mb, name='shoewall')
    for j, z in enumerate(tuple(G + z_ for z_ in zs)):
        box(P((u0 + u1) / 2, 0.03, z), S(u1 - u0, 0.06, 0.008), M_WOOD, name='shelf')
        u = u0 + 0.05 + 0.02 * (j % 2)
        while u < u1 - 0.035:
            p = P(u, 0.032, z + 0.004)
            pass  # r5: the small shelf shoes are gone (brief); board and shelves stay
            u += 0.088


SW2Y = 0.13
shoewall(FR(SW2Y), -0.06, 0.30)
# r5: ONE trainer per pane (front panes 2, 4, 5; pane 1 = mannequins, pane 3 = the door; all 3 side panes), 0.7 of its pane's
# width, side-on, near flank 0.15 m behind the glass, flank centre at mid-pane as the camera sees it, on a slim steel post with
# a greige plate. Profile in units of the shoe length: white upper with a low rounded toe box and a heel collar 2.4x the toe,
# dark collar opening on top at the rear, white sole band with one accent stripe, small dark tick on the flank.
# The sole band is 0.075 of the length (0.03 m would be under 2 px on shoes this size).   r4 had 2 wedge-like shoes per pane.
M_SHOEW = mat('shoe_white', lin(SHOEW_HEX), 0.5, bevel=0.0)
SHOE_ACC = [mat('shoe_acc_%d' % i, lin(h), 0.5, bevel=0.0) for i, h in enumerate(('#C8201A', '#B4C800', '#2456C0', '#E0701A'))]
SND, SNR = 0.024 + 0.15 * MU, 0.7                           # near flank behind the outer wall face; shoe length / pane width
SN_UP = [(-0.485, 0.07), (-0.50, 0.20), (-0.495, 0.33), (-0.47, 0.395), (-0.43, 0.40), (-0.39, 0.37), (-0.30, 0.335), (-0.18, 0.335),
         (-0.11, 0.375), (-0.06, 0.37), (0.06, 0.30), (0.20, 0.215), (0.32, 0.175), (0.40, 0.165), (0.455, 0.145), (0.49, 0.11), (0.50, 0.07)]
SN_SOLE = [(-0.50, 0.012), (-0.485, 0.0), (0.47, 0.0), (0.505, 0.02), (0.51, 0.075), (-0.50, 0.075)]
SN_STRIPE = [(-0.47, 0.024), (0.47, 0.024), (0.47, 0.052), (-0.47, 0.052)]
SN_COLLAR = [(-0.38, 0.28), (-0.13, 0.28), (-0.13, 0.35), (-0.38, 0.35)]
assert max(y for x, y in SN_UP if x < -0.3) > 2 * max(y for x, y in SN_UP if x > 0.3), "heel must stand clearly above the toe"
SNEAK = []


def sneaker(side, u, z, acc, ln, flip=1):
    """Trainer seen side-on through the glass: profile prisms (reusing swoosh()); ln = length, sole underside at z."""
    P, S = side
    du = Vector(P(1, 0, 0)) - Vector(P(0, 0, 0))
    rot = (R(90), 0, math.atan2(du.y, du.x))                # local x along the wall, y up, z out toward the glass
    wd = 0.26 * ln
    pr = lambda pts: [(flip * x_ * ln, y_ * ln) for x_, y_ in pts]
    cyl(P(u, -(SND + wd / 2), (G + z) / 2), 0.003, z - G, M_STEEL, seg=8, name='shoestand_post')
    box(P(u, -(SND + wd / 2), z - 0.002), S(ln * 0.5, wd * 0.8, 0.004), M_PLBOX, name='shoestand_plate')
    swoosh('sneaker', P(u, -(SND + wd), z), rot, 0, wd, M_SHOEW, bev=0.004, pts=pr(SN_UP))
    swoosh('sneaker_sole', P(u, -(SND + wd + 0.001), z), rot, 0, wd + 0.002, M_WHITE, bev=0.002, pts=pr(SN_SOLE))
    swoosh('sneaker_stripe', P(u, -(SND + wd + 0.002), z), rot, 0, wd + 0.004, acc, pts=pr(SN_STRIPE))
    swoosh('sneaker_collar', P(u, -(SND + 0.85 * wd), z), rot, 0, 0.7 * wd, M_LSIDE, pts=pr(SN_COLLAR))
    swoosh('sneaker_mark', P(u - flip * 0.04 * ln, -SND, z + 0.20 * ln), rot, ln * 0.36, 0.0012, M_LSIDE)
    SNEAK.append(P(u, -SND + 0.003, z + 0.20 * ln))


_sw = (SU1 - SU0) / 3
SNLF, SNLS = SNR * PW, SNR * _sw
_sn = 0
for i, fl in ((1, 1), (3, -1), (4, 1)):
    sneaker(FRONT, FU0 + (i + 0.5) * PW - (SND + 0.13 * SNLF), G + 0.055, SHOE_ACC[_sn % 4], SNLF, fl)
    _sn += 1
for i, fl in ((0, 1), (1, -1), (2, 1)):                     # the stall riser hides anything below about G + 0.107 - depth
    sneaker(SIDE, SU0 + (i + 0.5) * _sw + (SND + 0.13 * SNLS), G + 0.14, SHOE_ACC[_sn % 4], SNLS, fl)
    _sn += 1
MANNP = []


def mannequin(x, y, z0, m, s=0.8, pole=0.02):
    """Torso form on a steel stand. r4: short stand, scale 0.8, so head and torso show below the awning."""
    cyl((x, y, z0 + 0.004), 0.035 * s, 0.008, M_STEEL, seg=20, name='mannequin_base')
    cyl((x, y, z0 + 0.008 + pole / 2), 0.005, pole, M_STEEL, seg=8, name='mannequin_pole')
    zb = z0 + 0.008 + pole
    cyl((x, y, zb + 0.055 * s), 0.032 * s, 0.11 * s, m, seg=20, r2=0.044 * s, name='mannequin_torso')
    ball((x, y, zb + 0.110 * s), (0.050 * s, 0.030 * s, 0.020 * s), m)
    cyl((x, y, zb + 0.135 * s), 0.011 * s, 0.03 * s, M_MANN, seg=10, name='mannequin_neck')
    ball((x, y, zb + 0.168 * s), (0.021 * s, 0.023 * s, 0.027 * s), M_MANN)
    MANNP.extend([('head', (x, y, zb + 0.168 * s)), ('torso', (x, y, zb + 0.055 * s))])


MD = 0.062                                                                # front pane 1, 0.3 m behind the outer face
_mu = FU0 + 0.5 * PW - MD
box((_mu, Y0 + MD, G + 0.006), (0.17, 0.07, 0.012), M_PLBOX, name='mannequin_plinth')
MANN = ((_mu - 0.04, Y0 + MD - 0.004), (_mu + 0.04, Y0 + MD + 0.004))
for (mx_, my_), m_ in zip(MANN, JERSEY_M):
    mannequin(mx_, my_, G + 0.012, m_)
# counter with a till (behind the side racks)
CNX, CNY = 0.40, 0.14
box((CNX, CNY, G + 0.07), (0.10, 0.24, 0.14), M_WOOD, name='counter')
box((CNX, CNY, G + 0.147), (0.12, 0.26, 0.014), M_PLBOX, name='counter_top')
box((CNX, CNY + 0.05, G + 0.174), (0.035, 0.05, 0.04), M_DARK, name='till')
box((CNX, CNY - 0.06, G + 0.166), (0.06, 0.035, 0.024), M_KBOX, name='shoebox_counter')
PZ = G + 0.50                                                             # store pendants hang above head height
PENDS = ((-0.42, 0.04), (-0.22, 0.05), (0.17, 0.03), (0.36, 0.04), (0.52, 0.12), (0.52, 0.36), (0.52, 0.76))
# r2: glass emission -15% and a pinker, less yellow glow (user_05 hue 19-24; r1 28-30): lamps toward #FFD9B0
GLOW_K, ROOM_COL = 0.85, (1.0, 0.61, 0.47)  # t1: (1.0, 0.694, 0.434) gave hue 25-26; t2: (1.0, 0.645, 0.455) 23-25
LEFT_K = 1.018   # r5: 1.04 read 10.0% left at 1200 px once the shelf shoes went (target 8)
# r4: 1.04: left-face emitters. NOT the briefed x0.9: with the right lamps cut (RFITR 1.45 -> 0.835, the rack that masked the clipping is gone) the left clip fell to 1.2% at 0.87; 1200 px: 0.8 -> 0.2%, 0.87 -> 1.2%, 1.2 -> 19.2% (target 7-8%)
M_PENDN = emit('pendant_nike', lin('#FFA87C'), 7.0 * GLOW_K * LEFT_K)
RIGHT_K = 0.75   # r3: right-face emitters
M_PENDR = emit('pendant_right', lin('#FFA87C'), 6.3 * GLOW_K * RIGHT_K)
for lx, ly in PENDS:
    cyl((lx, ly, PZ), 0.035, 0.05, M_PENDR if lx > 0.45 else M_PENDN, r2=0.014, seg=16)
    cyl((lx, ly, (PZ + 0.025 + CEIL) / 2), 0.003, CEIL - PZ - 0.025, M_FRAME, seg=6)
# two people.py figures 0.085 behind the glass, near the displays (heads may be cut by the deeper awnings); skin value x0.8
FDI = 0.085
fig('in_browse', 'C', FU0 + 4.5 * PW - TH - FDI, Y0 + TH + FDI, G, 30, inside=True, skin='#EBAD87', top_col='#2F6E8A')
ROOM_K = (0.20, 0.32, 0.35, 0.20)  # t4: (0.20, 0.36, 0.40, 0.20) clipped red on the side face (4.6%; user_05 1.5%), p90 203 (193)
RZ1, RZ2, RFIT, RFITR = CEIL - 0.09, CEIL - 0.14, 0.80, 0.832   # r5 at 1200 px: 0.835 2.6% right (wide shoes), 0.86 5.1% (r4 3.1% at 0.835);   # final 1 at 0.84 / 1.45 (1200 px): 13.7% / 3.1% (r2 on the same mask 8.1% / 10.1%; 600 px tests read low); t3 0.88 / 1.3: 13.1% / 1.2% (targets about 7% / 3-5%); t1 0.8 / 0.8: R>=250 left 2.7%, right 0%; t2 1.0 / 1.0: 17.8% / 0.3%   # r3: lamps re-hung under the lower ceiling; RFIT holds the floor light (closer lamps)
room_light((-0.05, 0.05, RZ1), ROOM_W * GLOW_K * ROOM_K[0] * RFIT * LEFT_K)
room_light((0.52, 0.10, RZ2), ROOM_W * GLOW_K * ROOM_K[1] * RFITR * RIGHT_K)
room_light((0.52, 0.58, RZ2), ROOM_W * GLOW_K * ROOM_K[2] * RFITR * RIGHT_K)
room_light((-0.36, -0.03, RZ1), ROOM_W * GLOW_K * ROOM_K[3] * RFIT * LEFT_K)

# ---------------------------------------------------------------- outside
NB, CELL = 46, 0.046
TRX, TRY = 9.0, 9.0   # no street-tree pit here (user_05 has none): the pit test below never fires
# ---- copied unchanged from diorama_shop.py, lines 960-981
def infield(i, j):
    if not (0 <= i < NB and 0 <= j < NB):
        return False
    x, y = (i + 0.5 - NB / 2) * CELL, (j + 0.5 - NB / 2) * CELL
    return not (X0 < x < X1 and Y0 < y < Y1) and not (abs(x - TRX) < 0.13 and abs(y - TRY) < 0.13)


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
# ---- end of copy

# ---- NIKE outside props, counted on user_05: 2 cone trees, 1 box stack (about 9 boxes), 1 bench, 4 branded boxes / bags,
# steps at the door. No planters, lanterns, bins, bollards, bikes or signs there, so none here.
# r2: stoop of 5 shallow steps, 1.6 m (0.34) wide, up to the raised door sill (risers G / 5, treads 0.042)
STW, STT, STN = 0.34 * 1.6, 0.05, 5   # r3: width x1.6, treads 0.042 -> 0.05
STEP_HEX = '#A6A39B'  # t2: #AAA398 rendered (214,184,159);  # t1: #B5A492 rendered (220,184,157); target (205,183,165)
M_STEP = mat('stepstone3', lin(STEP_HEX), 0.75, bump=0.4, bscale=140, drift=0.06, dscale=9)
M_STEPR = mat('stepriser', tuple(c * 0.55 for c in lin(STEP_HEX)[:3]) + (1,), 0.8, bump=0.4, bscale=140)
LDX0, LDX1, RPY0, RPY1 = DOORU - STW / 2, DOORU + STW / 2, Y0 - 0.05 - (STN - 1) * STT, Y0
bevel_mod(box((DOORU, Y0 - 0.025, G / 2), (STW, 0.05, G), M_STEP, name='landing'), 0.004, 2)
for k in range(1, STN):
    hk = G * (STN - k) / STN
    bevel_mod(box((DOORU, Y0 - 0.05 - (k - 0.5) * STT, hk / 2), (STW, STT, hk), M_STEP, name='step'), 0.004, 2)
for k in range(STN):  # r3: darker riser faces so all 5 risers read
    box((DOORU, Y0 - 0.05 - k * STT - 0.0008, G * (STN - k - 0.5) / STN - 0.002), (STW - 0.01, 0.002, G / STN - 0.006), M_STEPR, name='riser')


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
# user_05: 0.43 and 0.35 of the wall height (kept); r4 radii from the on-screen height / base 2.4 (rear) and 1.4 (front):
# screen height = 0.819 h + 0.406 r, base = 2 r
CONES = ((-0.975, -0.38, 0.50, 0.093), (-0.93, -0.74, 0.39, 0.104))  # r5: front radius 0.133 -> 0.104 (0.112 measured 1.43) (measured height / base 1.31 -> 1.5)
_before = set(sc.objects)
for i_, c_ in enumerate(CONES):
    cone_tree(*c_, (0.095, 0.085)[i_], 11 + i_)
for ob in set(sc.objects) - _before:
    ob.name = 'tree_' + ob.name

# r2: 10 boxes (user_05), moved 0.08 toward the steps so the front-left walker stands clear of it
BOXES = [(-0.70 + 0.11 * i, -0.46 - 0.11 * j, 0) for i in range(3) for j in range(2)] + [(-0.645, -0.57, 1), (-0.535, -0.57, 1), (-0.59, -0.46, 1), (-0.59, -0.535, 2)]
for x_, y_, k_ in BOXES:
    bevel_mod(box((x_, y_, GND + 0.05 + 0.10 * k_), (0.10, 0.10, 0.10), M_CRATE, rot=(0, 0, random.uniform(-0.07, 0.07)), name='stackbox'), 0.004, 2)


def brand_box(x, y, sz, m_box, m_mark):
    """Shoebox / bag with our swoosh on its top and on its sunlit -y face."""
    bevel_mod(box((x, y, GND + sz[2] / 2), sz, m_box, name='brandbox'), 0.004, 2)
    if sz[1] > 0.05:
        swoosh('mark', (x, y, GND + sz[2]), (0, 0, 0), sz[0] * 0.72, 0.0015, m_mark)
    swoosh('mark', (x, y - sz[1] / 2, GND + sz[2] / 2), (R(90), 0, 0), sz[0] * 0.72, 0.0015, m_mark)


BRAND = ((0.78, 0.80, (0.14, 0.10, 0.09), M_KBOX, M_LETTER), (0.93, 0.93, (0.12, 0.12, 0.10), M_DBOX, M_LETTER),
         (0.57, -0.40, (0.11, 0.09, 0.10), M_WHITE, M_LSIDE), (0.76, -0.36, (0.07, 0.035, 0.085), M_DBOX, M_LETTER))
for b_ in BRAND:
    brand_box(*b_)

# bench (the shop's, turned to run along the shaded facade; back to the wall, as on user_05)
bx, by = 0.90, 0.0
for i in range(3):
    box((bx - 0.035 + i * 0.035, by, 0.09), (0.03, 0.34, 0.012), M_WOODO)
for s in (-1, 1):
    box((bx, by + s * 0.14, 0.047), (0.09, 0.02, 0.076), M_WOODD)
    box((bx - 0.048, by + s * 0.14, 0.13), (0.012, 0.016, 0.10), M_WOODD)
for zz in (0.13, 0.165):
    box((bx - 0.056, by, zz), (0.01, 0.34, 0.026), M_WOODO)


# ---- people: six outside on explicit coordinates (checked below: 0.40 apart), all on sunlit paving, three mid-stride
def hand_point(root):
    """Centre of the lower hand of a people.py figure (world), or None."""
    pts = [ob.matrix_world @ v.co for ob in root.children if ob.type == 'MESH' and 'hand' in ob.name.split('.')[1] for v in ob.data.vertices]
    if not pts:
        return None
    c = sum(pts, Vector()) / len(pts)
    far = max(pts, key=lambda p: (p - c).length) - c
    grp = [[p for p in pts if (p - c).dot(far) > 0], [p for p in pts if (p - c).dot(far) <= 0]]
    g = min((g_ for g_ in grp if g_), key=lambda g_: sum(p.z for p in g_) / len(g_))
    return sum(g, Vector()) / len(g)


def shopping_bag(hp):
    """Kraft carrier bag with a white swoosh, hanging from a hand."""
    w, d, h = 0.052, 0.022, 0.062
    top = hp.z - 0.022
    box((hp.x, hp.y, top - h / 2), (w, d, h), M_KBOX, name='shopbag')
    tube('shopbag_handle', [[(Vector((hp.x - 0.013, hp.y, top)), 0.0025), (Vector((hp.x, hp.y, hp.z)), 0.0025),
                             (Vector((hp.x + 0.013, hp.y, top)), 0.0025)]], M_FRAME)
    swoosh('mark', (hp.x, hp.y - d / 2, top - h / 2), (R(90), 0, 0), 0.038, 0.0015, M_LETTER)


WALK = (0.66, -0.76)   # r5: front right, no tree near (left of the steps the 0.40 rule pins him 0-10 px from the front tree)
# r4: WALK = (-0.56, -0.89)   # r4: was (-0.64, -0.95); the briefed 0.8 m right breaks the 0.40 spacing to the kid / bag man
# r2: five outside on explicit coordinates: front-left walker clear of the stack, bag man 1.3 m out at the steps' foot,
# adult + child front-centre, sitter at the camera end of the bench turned to the camera side
fig('walkA', 'A', WALK[0], WALK[1], GND, 75, prop=None, arms=('swing_back', 'swing_fwd'), top_col='#6E5A96', tee_col='#D9CDB2', legs_col='#5E4636')
_bm = fig('bagman', 'A', -0.33, -0.56, GND, 30,   # r3: off the steps' line, left of the widened steps
          prop=None, arms=('swing_back', 'hang'), beard=False, hair_col='#17130F', skin='#C39270',
          top_col='#6B8663', tee_col='#E6E2D8', legs_col='#3A3D45')
_hp = hand_point(_bm)
print('BAG hand', None if _hp is None else tuple(round(v, 3) for v in _hp), sorted({o.name.split('.')[1] for o in _bm.children}))
shopping_bag(_hp if _hp is not None else Vector((DOORU + 0.06, -0.525, GND + 0.16)))
fig('kid', 'E', -0.14, -0.93, GND, 40, balloon=False, cap_col='#2F5F8F', top_col='#A07868')
fig('dad', 'D', 0.26, -0.86, GND, 30, top_col='#4A5F96')
fig('bench_sit', 'F', bx + 0.012, by - 0.115, GND, 65, seat_h=0.088, hair='bob', bun=False, hair_col='#3A251B', skin='#BC8A6C',
    top_col='#6E9CCB', stripe_col='#34507A', legs_col='#5E4636')

# ---- copied unchanged from diorama_shop.py, lines 1111-1168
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
cd.type, cd.ortho_scale, cd.clip_end = 'ORTHO', 3.5, 100
cam = bpy.data.objects.new('cam', cd)
tgt = Vector((0, 0, 0.5))
cam.location = tgt + VIEW * 14
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
# ---- end of copy


cm.finish(sc, 'nike', pin_xy=((X0 + X1) / 2, (Y0 + Y1) / 2))  # city mode: save the place and quit (no-op otherwise)

# ---------------------------------------------------------------- NIKE self-check + sample points
bpy.context.view_layer.update()
_solid = [o for o in sc.objects if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render
          and o.name != 'floor' and not o.name.startswith('glint')]
low = [o.name for o in _solid if o.type == 'MESH' and o.name not in ('plinth', 'plate') and not o.name.startswith('pebble')
       and min((o.matrix_world @ Vector(c)).z for c in o.bound_box) < -0.001]
assert not low, "parts sunk below the plate top: %s" % low[:5]
off = [(o.name, round(max(max(abs((o.matrix_world @ Vector(c)).x), abs((o.matrix_world @ Vector(c)).y)) for c in o.bound_box), 3))
       for o in _solid]
off = [t for t in off if t[1] > 1.1005]
assert not off, "parts hang off the plate: %s" % off[:6]
_sv = lambda p: Vector(((p[0] + p[1]) / 2 ** 0.5, 0.406 * (p[1] - p[0]) + 0.819 * p[2]))   # camera-plane coords
dg = bpy.context.evaluated_depsgraph_get()
_sd = (Vector((12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65)) - Vector((0, 0, 0.4))).normalized()
for nm, f_ in FIG.items():
    if nm[0] == '_':
        continue
    hd = Vector((f_['p'].x, f_['p'].y, f_['top'] - 0.035))
    # what stands between the head and the camera (glass and glints do not count)
    o_, blk_ = hd + VIEW * 0.07, None
    for _ in range(6):
        hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o_, VIEW)
        if not hit:
            break
        if not ob.name.startswith(('glass', 'glint', 'cutter')):
            blk_ = ob.name
            break
        o_ = loc + VIEW * 0.002
    sun = not sc.ray_cast(dg, hd + _sd * 0.09, _sd)[0]
    f_['sun'], f_['hidden'] = sun, blk_
    print('FIG %-10s %s head %s | sun %s%s' % (nm, 'in ' if f_['inside'] else 'out', 'HIDDEN by ' + blk_ if blk_ else 'clear', sun,
          ' | pendant %.3f (want > 0.075)' % min((_sv(hd) - _sv((lx, ly, PZ))).length for lx, ly in PENDS) if f_['inside'] else ''))
# plan footprints (x0, x1, y0, y1) of everything standing on the paving: no two may overlap
FEET = {'building': (X0, X1, Y0, Y1), 'landing': (LDX0, LDX1, RPY0, RPY1), 'bench': (bx - 0.062, bx + 0.05, by - 0.17, by + 0.17),
        'stack': (-0.76, -0.42, -0.63, -0.40)}
for i, (x_, y_, h_, r_) in enumerate(CONES):
    FEET['cone%d' % i] = (x_ - r_, x_ + r_, y_ - r_, y_ + r_)
for i, (x_, y_, sz_, _a, _b) in enumerate(BRAND):
    FEET['brand%d' % i] = (x_ - sz_[0] / 2, x_ + sz_[0] / 2, y_ - sz_[1] / 2, y_ + sz_[1] / 2)
_out = {nm: f_ for nm, f_ in FIG.items() if nm[0] != '_' and not f_['inside']}
_in = {nm: f_ for nm, f_ in FIG.items() if nm[0] != '_' and f_['inside']}
for nm, f_ in _out.items():
    if not f_['sit']:
        FEET[nm] = (f_['p'].x - 0.05, f_['p'].x + 0.05, f_['p'].y - 0.05, f_['p'].y + 0.05)
_k = sorted(FEET)
clash = [(a_, b_) for i, a_ in enumerate(_k) for b_ in _k[i + 1:]
         if FEET[a_][0] < FEET[b_][1] and FEET[b_][0] < FEET[a_][1] and FEET[a_][2] < FEET[b_][3] and FEET[b_][2] < FEET[a_][3]]
assert not clash, "footprints overlap: %s" % clash
_all = {nm: f_ for nm, f_ in FIG.items() if nm[0] != '_'}
_nm = list(_all)
_pairs = sorted(((_all[a_]['p'].xy - _all[b_]['p'].xy).length, a_, b_) for i, a_ in enumerate(_nm) for b_ in _nm[i + 1:])
_rim = min((1.1 - max(abs(q['p'].x), abs(q['p'].y)), nm) for nm, q in _out.items())
print('PEOPLE inside %d outside %d | pairwise min %.3f (%s-%s) | rim min %.3f (%s) | adult %.3f, door / adult %.2f' % (
    (len(_in), len(_out)) + _pairs[0] + _rim + (PH, 0.46 / PH)))
assert _pairs[0][0] >= 0.40 and len(_out) == 5 and len(_in) == 1 and _rim[0] >= 0.107, "people rules broken"
def _blocked(p):
    """What stands between p and the camera (glass does not count)."""
    o_ = Vector(p)
    for _ in range(6):
        hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o_, VIEW)
        if not hit:
            return None
        if not ob.name.startswith(('glass', 'glint', 'cutter')):
            return ob.name
        o_ = loc + VIEW * 0.002
    return None


print('SNEAKERS %d | hidden: %s | shoe / pane width front %.2f side %.2f | GV side %.3f front %.3f' % (len(SNEAK), [(i, _blocked(p)) for i, p in enumerate(SNEAK) if _blocked(p)], SNLF / PW, SNLS / _sw, AWZ0 - 0.05 - AWP, AWZ0F - 0.05 - AWPF))
print('MANNEQUIN', [(n_, _blocked(Vector(p) + VIEW * 0.03)) for n_, p in MANNP])
print('SWOOSH relief %.3f = %.2f m | TREES screen h/base %s' % (SW_T, SW_T / MU, [round((0.819 * h_ + 0.406 * r_) / (2 * r_), 2) for x_, y_, h_, r_ in CONES]))
print('SHOES %d | glazing share front %.2f side %.2f' % (SHOES, (FU1 - FU0) * GZH / (W_ * H), (SU1 - SU0) * GZH / (D_ * H)))


def _px(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [v.x * RES, (1 - v.y) * RES]


def _poly(ps):
    return [_px(p) for p in ps]


F_, S_ = FRONT[0], SIDE[0]
GV, GVF = AWZ0 - 0.03 - AWP - 0.02, AWZ0F - 0.03 - AWPF - 0.02                                                 # glass is visible up to here under the awnings
px = {'wall_h': [_px((X1, Y0, 0)), _px((X1, Y0, H))], 'wall_top': _px((X1, Y0, CNB0)), 'deck_top': _px((X1, Y0, DECK)), 'sc1': _px((X1, Y0, SC1)),
      'facade_w': [_px((X0, Y0, 0)), _px((X1, Y0, 0))], 'side_w': [_px((X1, Y0, 0)), _px((X1, Y1, 0))],
      'floor_top': _px((-2.4, 2.4, FLOOR_Z)), 'floor_bottom': _px((0.6, -1.8, FLOOR_Z)), 'floor_lit': _px((-0.26, -1.86, FLOOR_Z)),
      'shadow_a': _px((1.0, 1.3, FLOOR_Z)), 'shadow_b': _px((1.1, 1.25, FLOOR_Z)),
      'paving': _poly([(-0.30, -1.04, GND), (-0.12, -1.04, GND), (-0.12, -0.94, GND), (-0.30, -0.94, GND)]),
      'pavingS': _poly([(0.72, 0.30, GND), (0.84, 0.30, GND), (0.84, 0.62, GND), (0.72, 0.62, GND)]),
      'wallF': _poly([F_(u, 0.0, z) for u, z in ((PNF[1][0] + 0.02, FZ0 + 0.02), (PNF[1][1] - 0.02, FZ0 + 0.02), (PNF[1][1] - 0.02, FZ1 - 0.02), (PNF[1][0] + 0.02, FZ1 - 0.02))]),
      'wallS': _poly([S_(u, 0.0, z) for u, z in ((PNS[0][0] + 0.02, FZ0 + 0.02), (PNS[0][1] - 0.02, FZ0 + 0.02), (PNS[0][1] - 0.02, FZ1 - 0.02), (PNS[0][0] + 0.02, FZ1 - 0.02))]),
      'awnF': _poly([F_(u, n_, AWZ1 + (AWZ0F - AWZ1) * (n_ - 0.014) / (AWPF - 0.014)) for u, n_ in ((AWF0 + 0.02, 0.03), (AWF1 - 0.02, 0.03), (AWF1 - 0.02, AWPF - 0.02), (AWF0 + 0.02, AWPF - 0.02))]),
      'awnS': _poly([S_(u, n_, AWZ1 + (AWZ0 - AWZ1) * (n_ - 0.014) / (AWP - 0.014)) for u, n_ in ((AWS0 + 0.02, 0.03), (AWS1 - 0.02, 0.03), (AWS1 - 0.02, AWP - 0.02), (AWS0 + 0.02, AWP - 0.02))]),
      'roofpoly': _poly([(DX0, DY0, DZ), (DX1, DY0, DZ), (DX1, DY1, DZ), (DX0, DY1, DZ)]),
      'roofout': _poly([(X0 - OV, Y0 - OV, H), (X1 + OV, Y0 - OV, H), (X1 + OV, Y1 + OV, H), (X0 - OV, Y1 + OV, H)]),
      'swoosh': _poly([(x_, y_, DZ + SW_T) for x_, y_ in SWV]),
      'letters': _poly([(LX + sx * LW / 2, Y0 - 0.024, LZ + sz * LCAP / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]),
      'cones': [_poly([(x_ + sx * r_ * 0.3, y_ - r_ * 0.5, GND + h_ * z_) for sx, z_ in ((-1, 0.25), (1, 0.25), (1, 0.6), (-1, 0.6))]) for x_, y_, h_, r_ in CONES],
      'streaks': [_poly([tuple(v) for v in q]) for q in STREAKS],
      'faceF': _poly([(X0, Y0, 0), (X1, Y0, 0), (X1, Y0, DECK), (X0, Y0, DECK)]), 'faceS': _poly([(X1, Y0, 0), (X1, Y1, 0), (X1, Y1, DECK), (X1, Y0, DECK)]),
      'stack': _poly([(x_, y_, z_) for x_ in (-0.76, -0.42) for y_ in (-0.63, -0.40) for z_ in (GND, 0.31)]),
      'treebox': _poly([(x_ + sx * r_, y_ + sy * r_, z_) for x_, y_, h_, r_ in CONES for sx in (-1, 1) for sy in (-1, 1) for z_ in (GND + 0.05, GND + h_)]),
      'steps': _poly([(LDX0 + 0.03, RPY0 + 0.01, G / 2), (LDX1 - 0.03, RPY0 + 0.01, G / 2), (LDX1 - 0.03, RPY1 - 0.06, G), (LDX0 + 0.03, RPY1 - 0.06, G)])}
for i in range(5):
    px['paneF%d' % i] = _poly([(FU0 + (i + a_) * PW + (0.014 if a_ == 0 else -0.014), Y0, z_) for a_, z_ in ((0, GZ0 + 0.02), (1, GZ0 + 0.02), (1, GVF), (0, GVF))])
for i in range(3):
    _w = (SU1 - SU0) / 3
    px['paneS%d' % i] = _poly([(X1, SU0 + (i + a_) * _w + (0.014 if a_ == 0 else -0.014), z_) for a_, z_ in ((0, GZS0 + 0.02), (1, GZS0 + 0.02), (1, GV), (0, GV))])
px['fasciaF'] = _poly([(x_, Y0 - OV, z_) for x_, z_ in ((X0 + 0.1, DECK + 0.012), (X1 - 0.1, DECK + 0.012), (X1 - 0.1, H - 0.012), (X0 + 0.1, H - 0.012))])
px['fasciaS'] = _poly([(X1 + OV, y_, z_) for y_, z_ in ((Y0 + 0.1, DECK + 0.012), (Y1 - 0.1, DECK + 0.012), (Y1 - 0.1, H - 0.012), (Y0 + 0.1, H - 0.012))])
px['cornA'] = [_px((0.45, Y0 - OV, H + 0.02)), _px((0.45, Y0, CNB0 - 0.06))]
px['cornB'] = [_px((-0.50, Y0 - OV, H + 0.02)), _px((-0.50, Y0, CNB0 - 0.06))]
px['treeax'] = [[_px((x_, y_, GND + 0.3 * h_)), 0.7 * r_ * RES / 3.5] for x_, y_, h_, r_ in CONES]
px['sneak'] = [_px(p) for p in SNEAK]
px['figs'] = {nm: [_px((f_['p'].x, f_['p'].y, f_['p'].z)), _px((f_['p'].x, f_['p'].y, f_['top'])), f_['inside'], f_['sit'], f_['sun'], f_['hidden']] for nm, f_ in _all.items()}
json.dump(px, open(OUT + '.json', 'w'))
if SAMPLES == 0:
    print('CHECK ONLY: no render')
    sys.exit(0)
if MODE.startswith('b:'):  # r4 calibration crop: b:x0,y0,x1,y1 as image fractions (y from the top); same camera, same size
    _b = [float(v) for v in MODE[2:].split(',')]
    sc.render.use_border, sc.render.use_crop_to_border = True, False
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = _b[0], _b[2], 1 - _b[3], 1 - _b[1]
if MODE == 'front':  # r3 debug view only (the shared camera is untouched without it): zoom on the front
    cd.ortho_scale = 1.5
    cam.location = Vector((0.15, -0.35, 0.38)) + VIEW * 14
if MODE == 'sign':  # top-down view of the roof swoosh alone (shape check, not sheared)
    cd.ortho_scale = 2.2
    cam.location = (ICX, ICY, 8)
    cam.rotation_euler = (0, 0, 0)

bpy.ops.render.render(write_still=True)
