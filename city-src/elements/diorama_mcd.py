# Isometric diorama: McDonald's restaurant (personal, non-commercial portfolio piece) on its own base plate.
# Run: blender -b -P diorama_mcd.py -- <abs out.png> <samples> [size]     (samples 0 = geometry checks only, no render)
# Also writes <out>.json with pixel positions of named sample points and polygons (for measuring).
# Blocks marked "copied unchanged" are verbatim from diorama_shop.py (rig, grade, camera, backdrop, lights, plate, glass
# + glow, people, paving, planters, lantern, table/chairs, tree, lettering). New here: shell, flat roof + units, cladding,
# canopy, golden arches, interior fit-out, scooter, pick-up sign, family + balloon.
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

# ================================================================ McDONALD'S (new)
X0, X1, Y0, Y1 = -0.95, 0.65, -0.20, 0.95   # 1.6 x 1.15 outer walls; front = -Y (sunlit), visible side = +X (shade)
H, DECK, TH, G = 0.90, 0.86, 0.05, 0.04     # parapet top, roof deck, wall thickness, interior floor top
GZ0, GZ1, CEIL = 0.04, 0.60, 0.68           # glazing bottom / top, ceiling
GND = 0.008                                 # top of the brick paving
YO = Y0 + 0.15                              # interior is laid out like the shop's, whose front wall stood at -0.15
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

# ---------------------------------------------------------------- shell (white body; cladding is applied on top)
walls = box((ICX, ICY, DECK / 2), (X1 - X0, Y1 - Y0, DECK), M_PLASTER, name='walls')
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

GZC, GZH = (GZ0 + GZ1) / 2, GZ1 - GZ0
FU0, FU1, SU0, SU1 = -0.70, 0.59, -0.10 + YO, 0.55 + YO   # glazed spans: front (x), side (y); same as the shop
window(FRONT, (FU0 + FU1) / 2, GZC, FU1 - FU0, GZH, nv=4)
window(SIDE, (SU0 + SU1) / 2, GZC, SU1 - SU0, GZH, nv=2)
PW = (FU1 - FU0) / 5                                    # front pane width
DOORU = FU0 + 2.5 * PW                                  # entrance = third pane
P, S = FRONT
box(P(DOORU, -0.02, 0.50), S(PW, 0.02, 0.012), M_FRAME)
box(P(DOORU, -0.02, 0.27), S(0.012, 0.02, 0.46), M_FRAME)
for s in (-1, 1):
    box(P(DOORU + s * 0.022, -0.004, 0.23), S(0.006, 0.012, 0.09), M_STEEL, name='handle')
glint(FRONT, FU0 + 3.5 * PW, GZC, PW, GZH)
glint(SIDE, SU0 + 2.5 * (SU1 - SU0) / 3, GZC, (SU1 - SU0) / 3, GZH)
glint(FRONT, FU0 + 1.5 * PW, GZC, PW, GZH, bw=0.045)
glint(SIDE, SU0 + 0.5 * (SU1 - SU0) / 3, GZC, (SU1 - SU0) / 3, GZH, bw=0.045)

# floor
# ---- copied unchanged from diorama_shop.py, lines 692-695
box((ICX, ICY, 0.015), (IX1 - IX0 - 0.012, IY1 - IY0 - 0.012, 0.03), M_PLINTH, name='subfloor')
for i in range(14):
    w = (IY1 - IY0 - 0.012) / 14
    box((ICX, IY0 + 0.006 + (i + 0.5) * w, 0.035), (IX1 - IX0 - 0.012, w - 0.003, 0.01), M_FLOORW, name='board')
# ---- end of copy

# ---------------------------------------------------------------- flat roof: pale deck, parapet coping, units
CP, CT_ = 0.012, 0.062                                   # coping: proud of the wall, thickness
CZ0 = 0.82
for sy in (-1, 1):
    box((ICX, ICY + sy * ((Y1 - Y0) / 2 + CP - CT_ / 2), (CZ0 + H) / 2), (X1 - X0 + 2 * CP, CT_, H - CZ0), M_PANEL, name='coping')
for sx in (-1, 1):
    box((ICX + sx * ((X1 - X0) / 2 + CP - CT_ / 2), ICY, (CZ0 + H) / 2), (CT_, Y1 - Y0 + 2 * CP - 2 * CT_, H - CZ0), M_PANEL, name='coping')
DX0, DX1, DY0, DY1, DZ = X0 + 0.05, X1 - 0.05, Y0 + 0.05, Y1 - 0.05, DECK + 0.018  # r3: deck 0.01 higher: narrower parapet shadow strip (roof under L100)
box(((DX0 + DX1) / 2, (DY0 + DY1) / 2, DZ - 0.004), (DX1 - DX0, DY1 - DY0, 0.008), M_ROOFP, name='roofdeck')
x = DX0 + 0.21
while x < DX1 - 0.1:                                     # membrane seams, uneven pitch
    box((x, (DY0 + DY1) / 2, DZ + 0.001), (0.006, DY1 - DY0, 0.003), M_SEAM, name='seam')
    x += random.uniform(0.24, 0.31)
box(((DX0 + DX1) / 2, DY0 + 0.47, DZ + 0.001), (DX1 - DX0, 0.006, 0.003), M_SEAM, name='seam')


def ac_unit(x, y, w, d, h):
    box((x, y, DZ + 0.012), (w - 0.03, d - 0.03, 0.024), M_FAN, name='unit_feet')
    bevel_mod(box((x, y, DZ + 0.024 + h / 2), (w, d, h), M_UNIT, name='unit'), 0.006, 2)
    cyl((x, y, DZ + 0.024 + h + 0.003), min(w, d) * 0.36, 0.006, M_FAN, seg=24, name='unit_fan')
    cyl((x, y, DZ + 0.024 + h + 0.007), min(w, d) * 0.12, 0.004, M_UNIT, seg=12, name='unit_hub')
    for i in range(4):
        box((x - w / 2 - 0.001, y - d / 2 + (i + 1) * d / 5, DZ + 0.024 + h / 2), (0.004, 0.012, h * 0.6), M_FAN, name='unit_louvre')


ac_unit(-0.60, 0.66, 0.24, 0.16, 0.07)   # r3: the roof carries 3 kinds of things only (user_03): one AC, the skylight, two planters
# r2: one real skylight (faint warm glow) and two long planter boxes, as on user_03's roof
SKX, SKY_, SKW, SKD = -0.45, 0.14, 0.30, 0.22
box((SKX, SKY_, DZ + 0.014), (SKW, SKD, 0.028), M_FAN, name='skylight_kerb')
box((SKX, SKY_, DZ + 0.030), (SKW - 0.03, SKD - 0.03, 0.006), M_SKY, name='skylight')
box((SKX, SKY_, DZ + 0.032), (0.008, SKD - 0.02, 0.006), M_FAN, name='skylight_bar')


def roof_planter(cx, cy, w, d, h=0.06):
    t = 0.012
    for s in (-1, 1):
        box((cx, cy + s * (d / 2 - t / 2), DZ + h / 2), (w, t, h), M_UNIT, name='roofplanter')
        box((cx + s * (w / 2 - t / 2), cy, DZ + h / 2), (t, d - 2 * t, h), M_UNIT, name='roofplanter')
    box((cx, cy, DZ + h - 0.012), (w - 2 * t, d - 2 * t, 0.006), M_GRAVB, name='roofplanter_soil')  # r3: pale gravel mulch (dark soil was a third of the roof's under-L100 pixels)
    # r4: bushy broad-leaf plants (user_03), not spiky rosettes: two leaf sizes on uneven clumps, each leaf tilted
    # about 25 degrees up from flat, plus leaves hanging about 0.02 over the long rims
    rg, lng, xf = random.Random(int(cx * 100)), max(w, d), ([], [])
    P_ = (lambda o_, a_, z_: Vector((cx + o_, cy + a_, z_))) if w >= d else (lambda o_, a_, z_: Vector((cx + a_, cy + o_, z_)))

    def leaf(base, az, el):
        dr = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
        q = dr.to_track_quat('Y', 'Z').to_matrix().to_4x4()
        xf[rg.random() < 0.45].append(Matrix.Translation(base) @ q @ Matrix.Rotation(rg.uniform(-0.4, 0.4), 4, 'Y')
                                      @ Matrix.Scale(rg.uniform(0.85, 1.15), 4))

    o = -lng / 2 + 0.03
    while o < lng / 2 - 0.02:
        hgt = rg.uniform(0.04, 0.10)
        a0 = rg.uniform(-0.012, 0.012)
        for _ in range(int(RLEAF_N * hgt / 0.07)):
            leaf(P_(o + rg.uniform(-0.02, 0.02), a0 + rg.uniform(-0.02, 0.02), DZ + h - 0.008 + rg.uniform(0.0, hgt)),
                 rg.uniform(0, 6.283), R(25) + rg.gauss(0, R(10)))
        o += rg.uniform(0.04, 0.075)
    for k in range(int(lng / 0.04)):
        sg = rg.choice((-1, 1))
        b = P_(-lng / 2 + 0.02 + k * 0.04 + rg.uniform(-0.01, 0.01), sg * (min(w, d) / 2 - 0.012), DZ + h + 0.004)
        out = P_(0, sg, 0) - P_(0, 0, 0)
        leaf(b, math.atan2(out.y, out.x) + rg.uniform(-0.5, 0.5), -R(20) + rg.gauss(0, R(6)))
    merged('roofleaves', RLEAF[0], RLEAF[1], xf[0], M_RLEAF)
    merged('roofleaves_small', RLEAF_S[0], RLEAF_S[1], xf[1], M_RLEAF)


RLEAF, RLEAF_S, RLEAF_N = card(0.036, 0.022, 0.30, 0.3), card(0.022, 0.014, 0.30, 0.3), 46
RLEAF_HEX = '#537D5B'  # r5: value x0.75 (t1 at x0.88: p90 G 164; t2 at x0.81: 158) (lime tips over L150 were 17%), was #6FA775  # t1: #75AF7E rendered (79,110,53); half the gap  # r4: was #B4DDA6 (rendered 107,133,59 with lime tips); target rendered about (70,105,45)
M_RLEAF = mat('roof_leaf', rand=shades(RLEAF_HEX, 0.07), rough=0.65, bevel=0.0, island=True, hue=0.01, transl=0.3)


_rs = random.getstate()                   # new greenery must not shift the random sequence of the kept props
roof_planter(0.38, 0.82, 0.42, 0.11)      # along the back parapet
roof_planter(0.53, 0.30, 0.11, 0.42)      # r3: along the right parapet (was the left: its shadow fell on the deck; user_03 has back + right)


def roof_strand(y):
    """r5: a strand from the right planter over the parapet, hanging 0.07-0.09 down the shaded +X face."""
    rg = random.Random(int(y * 1000))
    xo = X1 + CP
    pts = [Vector((0.575, y, DZ + 0.058)), Vector((0.625, y + 0.004, H + 0.020)), Vector((xo + 0.008, y + 0.008, H + 0.004)),
           Vector((xo + 0.013, y + 0.010, H - 0.035)), Vector((xo + 0.015, y + 0.012, H - 0.07 - rg.uniform(0, 0.02)))]
    tube('roofstrand', [[(p, 0.003) for p in pts]], M_RLEAF)
    xf = []
    for a_, b_ in zip(pts, pts[1:]):
        for t in (0.15, 0.5, 0.85):
            az = rg.uniform(-1.3, 1.3)
            q = Vector((0.8 * math.cos(az), 0.8 * math.sin(az), -0.6)).to_track_quat('Y', 'Z').to_matrix().to_4x4()
            xf.append(Matrix.Translation(a_.lerp(b_, t)) @ q @ Matrix.Rotation(rg.uniform(-0.4, 0.4), 4, 'Y') @ Matrix.Scale(rg.uniform(0.8, 1.1), 4))
    merged('roofleaves_strand', RLEAF_S[0], RLEAF_S[1], xf, M_RLEAF)


for _y in (0.16, 0.30, 0.46):
    roof_strand(_y)
random.setstate(_rs)


# ---------------------------------------------------------------- cladding: wood slats, charcoal band, red canopy
def slats(side, u0, u1, z0, z1, mc=M_CLAD, mf=M_FASC):
    """Vertical slats 6 mm proud of a darker backing (deeper slats close up from this camera: shop t1)."""
    P, S = side
    box(P((u0 + u1) / 2, 0.004, (z0 + z1) / 2), S(u1 - u0, 0.008, z1 - z0), mf, name='slatback')
    u = u0 + 0.012
    while u < u1 - 0.008:
        box(P(u, 0.011, (z0 + z1) / 2), S(0.015, 0.006, z1 - z0), mc, name='slat')
        u += 0.03


BZ0, BZ1 = 0.66, CZ0                                     # charcoal band under the coping
WF0, WF1 = X0 - 0.004, FU0 - 0.03                        # front wood panel: left of the glazing, ground to coping
slats(FRONT, WF0, WF1, 0.012, CZ0)
WS0, WS1 = SU1 + 0.04, 0.80                              # side wood panel: between the glazing and the sign pier
slats(SIDE, WS0, WS1, 0.012, BZ0, M_CLADS, M_FASCS)
BX0, BX1 = WF1, X1 + 0.012
box(FRONT[0]((BX0 + BX1) / 2, 0.006, (BZ0 + BZ1) / 2), (BX1 - BX0, 0.012, BZ1 - BZ0), M_CHAR, name='band')
box(SIDE[0]((Y0 + Y1) / 2, 0.006, (BZ0 + BZ1) / 2), (0.012, Y1 - Y0, BZ1 - BZ0), M_CHARS, name='band_side')
CNP, CNZ, CNT = 0.09, 0.632, 0.035                       # canopy projection, mid height, thickness
CNX0, CNX1, CNY1 = FU0 - 0.03, X1 + CNP, SU1 + 0.03
bevel_mod(box(((CNX0 + CNX1) / 2, Y0 - CNP / 2, CNZ), (CNX1 - CNX0, CNP, CNT), M_RED, name='canopy'), 0.005, 2)
bevel_mod(box((X1 + CNP / 2, (Y0 + CNY1) / 2, CNZ), (CNP, CNY1 - Y0, CNT), M_RED, name='canopy'), 0.005, 2)

# ---- copied unchanged from diorama_shop.py, lines 719-729
def lettering(body, loc, size, rot):
    cu = bpy.data.curves.new('sign', 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = body, size, 0.008, 'CENTER', 'CENTER'
    f = 'C:/Windows/Fonts/arialbd.ttf'  # system font if present, else Blender's built-in
    if os.path.exists(f):
        cu.font = bpy.data.fonts.load(f)
    cu.materials.append(M_LETTER)
    ob = bpy.data.objects.new('sign', cu)
    ob.location, ob.rotation_euler = loc, rot
    sc.collection.objects.link(ob)
    return ob
# ---- end of copy

LX = (BX0 + BX1) / 2
_s = lettering("McDonald's", (LX, Y0 - 0.018, (BZ0 + BZ1) / 2 - 0.004), 0.23, (R(90), 0, 0))
bpy.context.view_layer.update()
assert _s.dimensions.x < BX1 - BX0 - 0.08, "lettering wider than its band: %.3f" % _s.dimensions.x
print('LETTERS width %.3f on band %.3f, cap %.3f on %.2f' % (_s.dimensions.x, BX1 - BX0, _s.dimensions.y, BZ1 - BZ0))


# ---------------------------------------------------------------- golden arches (built here: two parabolic arches)
# r2 rebuild: the inner contour of each arch is a tall, narrow, pointed arch; the outer contour is that curve offset
# outward by the stroke, so the outside is round. Legs lean: the two inner legs meet at the valley and share the centre.
ARCH_P, ARCH_AR, ARCH_T, ARCH_FOOT, ARCH_VALLEY = 0.8, 1.12, 0.14, 0.6, 0.35   # shape power; M width / height; stroke / height; foot / shoulder stroke; valley / height


def arches(loc, hgt, depth=None, rotz=0.0, name='arches', m=None):
    """The 'M': two identical tall round arches, the left one the exact mirror of the right, joined by a boolean union,
    edges rounded by a bevel. Stroke ARCH_T h at the shoulders, ARCH_FOOT of that at the four feet (one baseline);
    depth 0.35 of the stroke; centre valley at ARCH_VALLEY h. Local frame: x across, z up, front = -y."""
    t0 = ARCH_T * hgt
    tf = ARCH_FOOT * t0
    depth = depth or 0.35 * t0
    Hi, n = hgt - t0, 120
    cx = (ARCH_AR * hgt / 2 - 0.15 * tf) / 2             # arch centre; the inner feet overlap by 0.3 of a foot
    A = ARCH_AR * hgt / 2 - tf - cx                      # inner-contour half width at the feet

    def outline(sp):
        P_ = []
        for i in range(n + 1):
            th = math.pi * i / n                         # outer foot -> crown -> inner foot
            c, k = math.cos(th), max(math.sin(th), 0.0) ** ARCH_P
            P_.append((cx + (1 if c >= 0 else -1) * ((A - sp) * abs(c) + sp * (1 - k)), Hi * k, math.sin(th)))
        out, inn, mid = [], [], []
        for i, (x, z, sn) in enumerate(P_):
            (xa, za, _), (xb, zb, _) = P_[max(i - 1, 0)], P_[min(i + 1, n)]
            ln = math.hypot(xb - xa, zb - za)
            nx, nz, t = (zb - za) / ln, -(xb - xa) / ln, t0 * (1 - (1 - ARCH_FOOT) * (1 - sn) ** 1.5)
            e = i in (0, n)                              # feet are cut flat on the baseline
            out.append((x + nx * t, 0.0 if e else max(z + nz * t, 0.0)))
            inn.append((x, z))
            mid.append((x + nx * t / 2, z + nz * t / 2))
        valley = next((out[i][1] for i in range(n // 2, n + 1) if out[i][0] <= 0), 0.0)
        return out, inn, mid, valley

    lo, hi = 0.0, A * 0.8
    for _ in range(30):                                  # more lean = lower valley
        sp = (lo + hi) / 2
        lo, hi = (sp, hi) if outline(sp)[3] > ARCH_VALLEY * hgt else (lo, sp)
    out, inn, mid, valley = outline(sp)
    print('ARCH %s h %.3f w %.3f stroke %.4f foot %.4f depth %.4f valley %.2f h lean %.3f' % (
        name, max(z for x, z in out), 2 * max(x for x, z in out), t0, tf, depth, valley / hgt, sp / hgt))
    obs_ = []
    for sg in (1, -1):
        V = [(sg * x, y, z) for y in (0, depth) for x, z in out + inn]
        k = n + 1
        F = []
        for i in range(n):
            F += [(i, i + 1, k + i + 1, k + i), (2 * k + i, 2 * k + i + 1, 3 * k + i + 1, 3 * k + i),
                  (i, i + 1, 2 * k + i + 1, 2 * k + i), (k + i, k + i + 1, 3 * k + i + 1, 3 * k + i)]
        F += [(0, k, 3 * k, 2 * k), (n, k + n, 3 * k + n, 2 * k + n)]
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in V]
        for f in F:
            bm.faces.new([vs[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        obs_.append(finish(name if sg == 1 else name + '_mirror', bm, m or M_GOLD, loc, (0, 0, rotz)))
        if M_GOLDF:
            obs_[-1].data.materials.append(M_GOLDF)
            for p_ in obs_[-1].data.polygons:
                if p_.normal.y < -0.9:
                    p_.material_index = 1
    a_, b_ = obs_
    assert all(abs(p.co.x + q.co.x) < 1e-9 and p.co.z == q.co.z for p, q in zip(a_.data.vertices, b_.data.vertices)), "M not symmetric"
    b_.hide_render = True
    md = a_.modifiers.new('union', 'BOOLEAN')
    md.object, md.operation, md.solver = b_, 'UNION', 'EXACT'
    bevel_mod(a_, min(0.016 * hgt, depth * 0.33), 3)
    # front-face mid-stroke points (local), for measuring the rendered colour
    return [(sg * mid[i][0], mid[i][1]) for sg in (1, -1) for i in (8, 24, 42, 60, 78, 96, 112)]


# r2: no pier. The M stands on the front parapet (roof edge, as on user_03) at its right, down-sun end, so most of its
# shadow leaves the roof (the sun never rotates). M height = 0.45 of the 0.90 wall.
QY0 = 0.805                                              # (kept: the copeS measuring polygon ends 0.12 before it)
MH = 0.45 * H
HX, MZ0, MD = X1 - 0.03 - ARCH_AR * MH / 2 - 0.25, H, 0.35 * ARCH_T * MH  # r3: 0.25 left, right leg off the corner
MY = Y0 - CP + CT_ / 2 - MD / 2                          # centred on the front coping
MPTS = arches((HX, MY, MZ0), MH)
# small M on the shaded charcoal band, proud of it; r2: 1.3x (fills the band height)
SMH, SMY = 0.125 * 1.3, 0.66
SPTS = arches((X1 + 0.02, SMY, (BZ0 + BZ1) / 2 - SMH / 2), SMH, rotz=R(90), name='arches_small', m=M_GOLDS)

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


# ---------------------------------------------------------------- interior (all within ~0.3 of the two glazed walls)
CX = -0.445                                                             # order counter runs back from the front glass
box((CX, 0.155 + YO, G + 0.07), (0.10, 0.45, 0.14), M_WOOD, name='counter')
box((CX + 0.052, 0.155 + YO, G + 0.075), (0.004, 0.45, 0.07), M_PANEL, name='counter_front')
box((CX, 0.155 + YO, G + 0.147), (0.12, 0.47, 0.014), M_WHITE, name='counter_top')
CT = G + 0.154
for ty_ in (0.0 + YO, 0.27 + YO):                                       # tills
    box((CX, ty_, CT + 0.02), (0.035, 0.05, 0.04), M_DARK, name='till')
    obs('till', (CX, ty_, CT + 0.02), (0.035, 0.05, 0.04))
box((CX, 0.14 + YO, CT + 0.004), (0.07, 0.10, 0.008), M_KRAFT, name='tray')
for dy in (-0.025, 0.02):
    cyl((CX - 0.01, 0.14 + YO + dy, CT + 0.021), 0.009, 0.026, M_WHITE, seg=10, r2=0.011, name='cup')
box((CX + 0.012, 0.15 + YO, CT + 0.018), (0.014, 0.022, 0.02), M_RED, name='fries')
BBX = -0.67                                                             # back bar with blank menu boards
box((BBX, 0.155 + YO, G + 0.26), (0.03, 0.50, 0.52), M_WOOD, name='backbar')
box((BBX + 0.045, 0.155 + YO, G + 0.07), (0.06, 0.50, 0.14), M_WOOD)
box((BBX + 0.045, 0.33 + YO, G + 0.18), (0.05, 0.12, 0.08), M_STEEL, name='drinks')
for yy in (-0.03 + YO, 0.09 + YO, 0.21 + YO):
    box((BBX + 0.017, yy, G + 0.30), (0.006, 0.108, 0.128), M_DARK)
    box((BBX + 0.021, yy, G + 0.293), (0.006, 0.094, 0.10), M_MENU, name='menu')
    box((BBX + 0.021, yy, G + 0.352), (0.006, 0.094, 0.014), M_RED, name='menu_head')
KX, KIOSK = -0.22, (-0.04 + YO, 0.08 + YO)                              # self-order kiosks, screens face the door
for ky in KIOSK:
    box((KX, ky, G + 0.004), (0.05, 0.085, 0.008), M_FRAME, name='kiosk_base')
    box((KX, ky, G + 0.158), (0.035, 0.075, 0.30), M_WHITE, name='kiosk')
    box((KX + 0.019, ky, G + 0.20), (0.003, 0.06, 0.16), M_MENU, name='kiosk_screen')
    box((KX + 0.019, ky, G + 0.293), (0.003, 0.06, 0.014), M_RED, name='kiosk_head')
    obs('kiosk', (KX, ky, G + 0.154), (0.041, 0.075, 0.308))
TA, BT = (0.22, 0.05 + YO), (0.50, 0.22)                                # table by the front glass; booth by the side glass
table(TA[0], TA[1], G, 0.14, 0.14, 0.13)
table(BT[0], BT[1], G, 0.14, 0.14, 0.13)
for tx_, ty_ in (TA, BT):
    cyl((tx_ + 0.02, ty_ - 0.02, G + 0.15), 0.008, 0.024, M_WHITE, seg=10, r2=0.01, name='cup')
    box((tx_ - 0.025, ty_ + 0.015, G + 0.147), (0.014, 0.02, 0.02), M_RED, name='fries')
chair(0.10, TA[1], G, -1)
chair(0.34, TA[1], G, 1)
BSEAT = (BT[1] + 0.12, BT[1] - 0.12)                                    # red booth benches facing each other across the table
for by_, sg in zip(BSEAT, (1, -1)):
    box((BT[0], by_, G + 0.0405), (0.16, 0.075, 0.081), M_BOOTH, name='booth_seat')
    box((BT[0], by_ + sg * 0.040, G + 0.11), (0.16, 0.012, 0.22), M_BOOTH, name='booth_back')
    obs('booth_seat', (BT[0], by_, G + 0.0405), (0.16, 0.075, 0.081))
    obs('booth_back', (BT[0], by_ + sg * 0.040, G + 0.11), (0.16, 0.012, 0.22))
obs('booth_table', (BT[0], BT[1], G + 0.13), (0.14, 0.14, 0.014))
# r2: the deep counter pendant (CX, 0.24 + YO) moved to the right bay
PENDS = ((0.22, 0.10), (0.50, -0.02), BT, (CX, 0.02 + YO), (0.50, 0.44), (-0.12, 0.08))  # r4: (0.36, 0.30) moved to the side glass (right bay mean was 13 under the others)  # r3: none on a head from the camera (checked below); two by the side glass
M_PENDR = emit('pendant_right', lin('#FFB45E'), 6.3)  # r5: the three by the side glass -10% (right bay clipped 0.49%)
for lx, ly in PENDS:
    cyl((lx, ly, 0.385), 0.035, 0.05, M_PENDR if lx > 0.45 else M_PEND, r2=0.014, seg=16)
    cyl((lx, ly, (0.41 + CEIL) / 2), 0.003, CEIL - 0.41, M_FRAME, seg=6)


def cap(x, y, z0, ang):
    """Crew cap visor (the dome is the figure's 'hair' ball in the uniform colour)."""
    ball((x + 0.027 * math.cos(ang), y + 0.027 * math.sin(ang), z0 + 0.345), (0.017, 0.022, 0.004), CLOTH['crew'], (0, 0, ang))


# r3: the queueing customer (hidden behind the kiosks and canopy from the camera) now stands at the glass as 'queue2'
obs('glassF', (ICX, Y0 + 0.022, GZC), (FU1 - FU0, 0.004, GZH))
obs('glassS', (X1 - 0.022, (SU0 + SU1) / 2, GZC), (0.004, SU1 - SU0, GZH))
obs('counter', (CX, 0.155 + YO, G + 0.077), (0.12, 0.47, 0.154))
obs('backbar', (BBX + 0.03, 0.155 + YO, G + 0.07), (0.09, 0.50, 0.14))
# r5: six people.py figures behind the glass; dark hair, coloured tops, skin value x0.8
fig('crew', 'A', -0.55, 0.02 + YO, G, 90, inside=True, pose='stand', arms=('hang', 'hang'), prop=None, beard=False,
    skin='#CBA385', hair_col='#17130F', top_col='#8A6C74', tee_col='#8A6C74', legs_col='#3A3D45')
fig('wait1', 'C', -0.33, -0.09, G, 20, inside=True, skin='#EBAD87', top_col='#2F6E8A')
fig('wait2', 'D', -0.125, -0.09, G, 45, inside=True, hair='short', hair_col='#17130F', beard=False, skin='#C39270',
    top_col='#6A86B0', legs_col='#4A4038')
fig('leave', 'B', 0.0, -0.07, G, 10, inside=True, skin='#C48C6B', top_col='#5F8A8A', stripe_col='#2A4646', legs_col='#3A3D45')
fig('inside1', 'F', 0.106, TA[1], G, 90, inside=True, seat_h=0.081, skin='#EBAD87', top_col='#7A8A6E', stripe_col='#465240',
    legs_col='#34364E')
fig('booth1', 'F', BT[0], BSEAT[0] - 0.006, G, 0, inside=True, seat_h=0.081, fem=False, hair='short', bun=False,
    hair_col='#33221A', skin='#CBA385', top_col='#3F64A0', stripe_col='#1E2F55', legs_col='#5E4636')
for cx_, f_ in ((0.10, -1), (0.34, 1)):
    obs('chair_in_back', (cx_ + f_ * 0.034, TA[1], G + 0.125), (0.01, 0.075, 0.1))
    obs('chair_in_seat', (cx_, TA[1], G + 0.075), (0.075, 0.075, 0.012))
obs('table_in_top', (TA[0], TA[1], G + 0.13), (0.14, 0.14, 0.014))
for sx in (-1, 1):
    for sy in (-1, 1):
        obs('table_in_leg', (TA[0] + sx * 0.055, TA[1] + sy * 0.055, G + 0.065), (0.014, 0.014, 0.13))
ROOM_K = 0.235  # shop's room lamps, moved with the front wall
room_light((-0.25, 0.20 + YO, 0.57), ROOM_W * ROOM_K)
room_light((0.54, 0.17, 0.50), ROOM_W * 0.60)  # r4: +15% and moved to the side glass, was (0.43, 0.13, 0.57) (t1: pendant move alone left the right bay 11-13 under; t2: +15% watts alone, still 12 under)  # r3: +15% (right bay brighter)  # r2: was 0.22 (t2 at 0.29: side pane S1 p90 191; t3 at 0.36: 199); holds the side panes' p90 after the shade-fill cut
room_light((-0.55, 0.12 + YO, 0.57), ROOM_W * 0.20)

# ---------------------------------------------------------------- outside
NB, CELL = 46, 0.046
TRX, TRY = -0.82, -0.74   # street tree pit; further in than the shop's so the crown stays over the plate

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

PX1 = FU0
# ramp along the facade up to the door landing, with a rail
# ---- copied unchanged from diorama_shop.py, lines 984-998
LDX0, LDX1, RPX0, RPY0, RPY1 = DOORU - 0.16, DOORU + 0.16, PX1 + 0.04, Y0 - 0.21, Y0
bevel_mod(box(((LDX0 + LDX1) / 2, (RPY0 + RPY1) / 2, G / 2), (LDX1 - LDX0, RPY1 - RPY0, G), M_STEP, name='landing'), 0.004, 2)
bm = bmesh.new()
for y in (RPY0, RPY1 - 0.03):
    for x, z in ((RPX0, 0), (LDX0, 0), (LDX0, G), (RPX0, 0.004)):
        bm.verts.new((x, y, z))
bmesh.ops.convex_hull(bm, input=bm.verts)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
finish('ramp', bm, M_STEP)
RH = 0.12
rz = lambda x: G * min(1, max(0, (x - RPX0) / (LDX0 - RPX0)))
rail = [[(Vector((x, RPY0 + 0.012, rz(x) + hh)), 0.006) for x in (RPX0 + 0.02, LDX0, LDX0 + 0.10)] for hh in (RH, RH * 0.5)]
for x in (RPX0 + 0.02, (RPX0 + LDX0) / 2, LDX0, LDX0 + 0.10):
    rail.append([(Vector((x, RPY0 + 0.012, rz(x))), 0.006), (Vector((x, RPY0 + 0.012, rz(x) + RH)), 0.006)])
tube('rail', rail, M_STEEL)
# ---- end of copy

# ---- copied unchanged from diorama_shop.py, lines 1003-1019
M_PARA = glow(mat('parasol', lin('#7658DC'), 0.5, bevel=0.004), (0.10, 0.03, 1.0, 1), 0.45)  # t1: (0.26, 0.10, 1.0) at 0.15 gave 188,169,228; t2: (0.12, 0.04, 1.0) at 0.22 gave 187,169,231


def cafe_table(x, y, parasol=False):
    cyl((x, y, GND + 0.004), 0.04, 0.008, M_FRAME, seg=20)
    cyl((x, y, GND + 0.07), 0.006, 0.14, M_FRAME, seg=8)
    cyl((x, y, GND + 0.142), 0.075, 0.01, M_WOODO, seg=28)
    chair(x - 0.125, y, GND, -1)
    chair(x + 0.125, y, GND, 1)
    obs('table_top', (x, y, GND + 0.142), (0.15, 0.15, 0.01))
    obs('table_pole', (x, y, GND + 0.07), (0.012, 0.012, 0.14))
    obs('table_base', (x, y, GND + 0.004), (0.057, 0.057, 0.008))   # square inside the round base (feet tuck beside it)
    for sg in (-1, 1):
        obs('chair_back', (x + sg * 0.159, y, GND + 0.125), (0.01, 0.075, 0.1))
    if parasol:  # the one purple accent (door material from the house: renders near #B9A8F0 in sun)
        cyl((x, y, GND + 0.31), 0.008, 0.34, M_FRAME, seg=10, name='parasol_pole')  # r3: thicker pole with a finial
        cyl((x, y, GND + 0.478), 0.011, 0.03, M_FRAME, seg=10, r2=0.004, name='parasol_finial')
        bm = bmesh.new()                              # r3: smooth canopy (was a 16-facet cone) with 8 thin ribs
        bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.22, radius2=0.012, depth=0.075)
        finish('parasol', bm, M_PARA, (x, y, GND + 0.425), smooth=10 ** 6)
        tube('parasol_ribs', [[(Vector((x + r_ * math.cos(i * math.pi / 4), y + r_ * math.sin(i * math.pi / 4), GND + z_)), 0.0045)
                               for r_, z_ in ((0.012, 0.466), (0.224, 0.3895))] for i in range(8)], M_WOODD)
# ---- end of copy

# the brief wants purple once, as a small accent: the balloon carries it (shop parasol recipe), the parasol goes cream
PARA_HEX = '#A59E8F'  # t2: #C4BCAA rendered L224;  # t1: #D8D0BE rendered L231 (parapet 229); target L205, half the gap
M_PARA = mat('parasol_cream', lin(PARA_HEX), 0.6, bevel=0.0)
PAR, T2 = (-0.28, -0.74), (-0.66, -0.96)  # r5: T2 to the empty front-left paving (was (0.34, -0.81))  # r4: T2 0.14 right (spacing grid)
_wd, M_WOODD = M_WOODD, mat('wood_dark_out', lin('#5B4639'), 0.45, bump=0.2, bscale=40, drift=0.12, dscale=7, wood=True, bevel=0.003)  # r4: outdoor chairs, saturation x0.8
cafe_table(*PAR, parasol=True)
cafe_table(*T2)
M_WOODD = _wd
# r4 spacing: every outdoor figure on explicit coordinates (checked below: 0.25 apart, at most 4 per 0.75 square).
# The parasol-table sitter now strolls along the front-left pavement with a cup; one person sits at T2 (right chair).
# r5: nine people.py figures on explicit coordinates (checked below: 0.40 apart, 3 per 0.75 square, 0.107 = 0.5 m off the rim)
fig('pairL', 'F', PAR[0] - 0.119, PAR[1], GND, 90, grp='pair', seat_h=0.081)
fig('pairR', 'F', PAR[0] + 0.119, PAR[1], GND, -70, grp='pair', seat_h=0.081, fem=False, hair='short', bun=False,
    hair_col='#33221A', skin='#B58163', top_col='#9E7A72', stripe_col='#644A44', legs_col='#385C9E',
    arms=('table', 'cup'), prop='cup', head_yaw=0, head_pitch=0)
fig('solo', 'F', T2[0] - 0.119, T2[1], GND, 90, seat_h=0.081, hair='bob', bun=False, hair_col='#3A251B', skin='#BC8A6C',
    top_col='#6B8663', stripe_col='#3C4E38', legs_col='#34364E')
for tx_, ty_ in ((PAR[0] + 0.02, PAR[1] - 0.03), (T2[0] + 0.02, T2[1] + 0.03)):
    cyl((tx_, ty_, GND + 0.158), 0.008, 0.022, M_WHITE, seg=12, r2=0.01, name='cup')
    box((tx_ + 0.03, ty_ + 0.02, GND + 0.157), (0.014, 0.02, 0.02), M_RED, name='fries')


# family toward the door, 0.26+ clear of it; the child holds the one purple accent (balloon, below the glass line: y < -0.52)
fig('mum', 'B', 0.204, -0.57, GND, -122, grp='family', top_col='#667D9D', stripe_col='#2A3550', legs_col='#5E4636')
fig('child', 'E', 0.40, -0.66, GND, 30, grp='family')
fig('dad', 'D', 0.60, -0.50, GND, -10, grp='family', hair='short', hair_col='#2A2420')
fig('coffee', 'A', 0.80, 0.46, GND, 0, top_col='#51709A', tee_col='#D9CDB2', legs_col='#5E4636', beard=False, skin='#8C6146')
obs('rail', ((RPX0 + 0.02 + LDX0 + 0.10) / 2, RPY0 + 0.012, G + RH / 2), (LDX0 + 0.08 - RPX0, 0.012, G + RH))
obs('pot', (LDX1 + 0.06, Y0 - 0.09, 0.08), (0.09, 0.09, 0.16))
obs('parasol_pole', (PAR[0], PAR[1], GND + 0.30), (0.012, 0.012, 0.32))
M_PLBOXS = mat('planter_box_shade', lin('#A6A9AD'), 0.7, bump=0.3, bscale=200, drift=0.06, dscale=12, bevel=0.005)  # r5: the right box sits in warm shade (rendered sat 41): cooler base of the same concrete
_terra, M_TERRA = M_TERRA, M_PLBOXS
planter(0.93, 0.50, 0.10, 0.34, 0.09, GND)
M_TERRA = M_PLBOX
planter(0.34, -0.95, 0.44, 0.10, 0.085, GND)  # r3: off the plate edge
M_TERRA = mat('pot_concrete', lin('#98A2AE'), 0.7, bump=0.3, bscale=200, drift=0.06, dscale=12, bevel=0.005)  # t1: greige rendered sat 59 in the warm door spill, t2: #A6A9AD 44
pot(LDX1 + 0.06, Y0 - 0.09, 0.04, 0.06, 1300)  # r5: concrete, was terracotta
M_TERRA = _terra
LANT = ((0.74, -0.05), (-0.60, -0.50))
for _lx, _ly in LANT:
    lantern(_lx, _ly, GND)
    obs('lantern', (_lx, _ly, GND + 0.057), (0.068, 0.068, 0.113))
# bin
BIN = (0.60, -0.70)  # r4: beside the bench (was (0.76, -0.30), in the bag-walker's way)
cyl((BIN[0], BIN[1], GND + 0.065), 0.045, 0.13, M_CHARS, seg=24)
cyl((BIN[0], BIN[1], GND + 0.136), 0.048, 0.012, M_FRAME, seg=24)
cyl((BIN[0], BIN[1], GND + 0.144), 0.022, 0.004, M_PLINTH, seg=16)
# bench (shop's); r2: one person sits on it (below)
bx, by = 0.84, -0.72  # r3: 0.08 clear of the plate edge
for i in range(3):
    box((bx, by - 0.035 + i * 0.035, 0.09), (0.34, 0.03, 0.012), M_WOODO)
for s in (-1, 1):
    box((bx + s * 0.14, by, 0.047), (0.02, 0.09, 0.076), M_WOODD)
    box((bx + s * 0.14, by + 0.048, 0.13), (0.016, 0.012, 0.10), M_WOODD)
for zz in (0.13, 0.165):
    box((bx, by + 0.056, zz), (0.34, 0.01, 0.026), M_WOODO)
# delivery scooter on the right-hand paving, nose to +y
SCX, SCY = 0.90, 0.08
for dy in (-0.085, 0.085):
    cyl((SCX, SCY + dy, GND + 0.036), 0.036, 0.022, M_FRAME, seg=24, rot=(0, R(90), 0), name='scooter_wheel')
    cyl((SCX, SCY + dy, GND + 0.036), 0.014, 0.026, M_STEEL, seg=12, rot=(0, R(90), 0), name='scooter_hub')
box((SCX, SCY, GND + 0.05), (0.04, 0.12, 0.014), M_FRAME, name='scooter_deck')
bevel_mod(box((SCX, SCY - 0.06, GND + 0.082), (0.05, 0.10, 0.055), M_RED, name='scooter_body'), 0.008, 2)
bevel_mod(box((SCX, SCY - 0.05, GND + 0.116), (0.044, 0.085, 0.014), M_FRAME, name='scooter_seat'), 0.004, 2)
bevel_mod(box((SCX, SCY + 0.062, GND + 0.095), (0.05, 0.014, 0.10), M_RED, rot=(R(12), 0, 0), name='scooter_shield'), 0.005, 2)
box((SCX, SCY + 0.07, GND + 0.158), (0.10, 0.008, 0.008), M_FRAME, name='scooter_bar')
cyl((SCX, SCY + 0.066, GND + 0.172), 0.012, 0.012, M_WHITE, seg=12, rot=(R(90), 0, 0), name='scooter_lamp')
bevel_mod(box((SCX, SCY - 0.105, GND + 0.165), (0.075, 0.075, 0.075), M_PANEL, name='scooter_box'), 0.005, 2)
box((SCX, SCY - 0.105, GND + 0.206), (0.078, 0.078, 0.008), M_RED, name='scooter_box_lid')
obs('scooter', (SCX, SCY - 0.01, GND + 0.105), (0.10, 0.27, 0.21))
obs('bin', (BIN[0], BIN[1], GND + 0.07), (0.096, 0.096, 0.15))
obs('bench_seat', (bx, by, 0.09), (0.34, 0.10, 0.012))
obs('bench_back', (bx, by + 0.056, 0.1475), (0.34, 0.01, 0.061))

# ---- r2: life on the right half. Positions are chosen in camera space (s = (x + y) / sqrt 2) so that nothing new
# stands in front of the bin, lantern, scooter, planters or glazing.
BENT = (0.012, 0.052, 0.176)                      # free hand of a walker: forearm bent about 30-40 degrees forward
WB, WA = (-0.86, -0.30), (0.78, 0.52)  # r4: the man in blue walks to the ramp on the left (no bag: he is arriving)  # r3: walker_bag onto the sunlit right-hand pavement, 0.25 from 'bag'
fig('menu_man', 'A', 0.95, 0.84, GND, -55, pose='stand', arms=('hang', 'hang'), prop=None, top_col='#96606A', tee_col='#C9BDA2', legs_col='#3A3D45')
fig('bench_sit', 'F', bx + 0.115, by - 0.012, GND, 0, seat_h=0.088, fem=False, hair='short', bun=False, beard=True,
    hair_col='#17130F', skin='#8C6146', top_col='#A8946A', stripe_col='#5E5030', legs_col='#385C9E')
BOLL = ((1.0, -0.20), (1.0, -0.56))  # r4: spread (were -0.30 / -0.52) so the bag-walker passes 0.15 clear
for bx_, by_ in BOLL:
    cyl((bx_, by_, GND + 0.05), 0.016, 0.10, M_BOLL, seg=20, name='bollard')
    cyl((bx_, by_, GND + 0.082), 0.0168, 0.012, M_TILEY, seg=20, name='bollard_band')
    cyl((bx_, by_, GND + 0.103), 0.016, 0.006, M_BOLL, seg=20, r2=0.010, name='bollard_cap')
    obs('bollard', (bx_, by_, GND + 0.053), (0.032, 0.032, 0.106))
# r3 menu stand: red header + 3 coloured food tiles on a cream panel, 0.05 clear of the wall; and (instead of the arrow
# sign) a small wall-mounted menu poster on the white end of the right wall, as on user_03
M_BUN = mat('tile_bun', lin('#B5713A'), 0.6, bevel=0.0)


def flat(name, pts, x, m):
    """Flat n-gon on a +x face; pts = [(y, z), ...]."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y_, z_) for y_, z_ in pts], [], [tuple(range(len(pts)))])
    me.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new(name, me))


M_MTILE = glow(mat('menu_tile', lin('#F2E8D8'), 0.6, bevel=0.0), lin('#FFE2B8'), 0.3)
M_MBUN = glow(mat('menu_bun', lin('#C48A45'), 0.6, bevel=0.0), lin('#C48A45'), 0.3)
M_MGRN = glow(mat('menu_green', lin('#4E8A3A'), 0.6, bevel=0.0), lin('#4E8A3A'), 0.3)
M_MRED = glow(mat('menu_red', lin(RED_HEX), 0.5, bevel=0.0), lin('#C8201A'), 0.3)
M_MPAT = mat('menu_patty', lin('#3E2618'), 0.6, bevel=0.0)


def menu_face(x, y, z0, w, h):
    """r5 menu graphics on a +x face: dark body, red header (top 20%), 2 x 2 pale tiles (each 35% of the board width)
    each with a burger icon: tan bun arc, green line, dark patty bar, tan base. Emission 0.3: reads in shade."""
    box((x, y, z0 + h * 0.40), (0.004, w, h * 0.80), M_DARK, name='menu_panel')
    box((x + 0.001, y, z0 + h * 0.90), (0.005, w, h * 0.20), M_MRED, name='menu_header')
    tw, th = w * 0.35, h * 0.33
    rc = lambda cy_, cz_, ww_, hh_: [(cy_ - ww_ / 2, cz_ - hh_ / 2), (cy_ + ww_ / 2, cz_ - hh_ / 2), (cy_ + ww_ / 2, cz_ + hh_ / 2), (cy_ - ww_ / 2, cz_ + hh_ / 2)]
    for i in range(2):
        for sg in (-1, 1):
            cy_, cz_ = y + sg * w * 0.22, z0 + h * (0.21 + 0.38 * i)
            flat('menu_tile', rc(cy_, cz_, tw, th), x + 0.0025, M_MTILE)
            flat('menu_bun', [(cy_ + tw * 0.38 * math.cos(k * math.pi / 10), cz_ + th * 0.06 + th * 0.30 * math.sin(k * math.pi / 10))
                              for k in range(11)], x + 0.0032, M_MBUN)
            flat('menu_green', rc(cy_, cz_ + th * 0.005, tw * 0.86, th * 0.07), x + 0.0032, M_MGRN)
            flat('menu_patty', rc(cy_, cz_ - th * 0.10, tw * 0.80, th * 0.13), x + 0.0032, M_MPAT)
            flat('menu_bun', rc(cy_, cz_ - th * 0.25, tw * 0.74, th * 0.11), x + 0.0032, M_MBUN)


MPX, MPY = 0.74, 0.70
box((MPX, MPY, GND + 0.145), (0.014, 0.13, 0.20), M_WHITE, name='poster_board')  # r4: white frame
menu_face(MPX + 0.008, MPY, GND + 0.055, 0.11, 0.185)
for s in (-1, 1):
    box((MPX, MPY + s * 0.05, GND + 0.0225), (0.05, 0.012, 0.045), M_FRAME, name='poster_foot')
WPY, WPZ = 0.875, 0.26
box((X1 + 0.004, WPY, WPZ + 0.09), (0.008, 0.115, 0.195), M_WHITE, name='wall_poster')  # r4: white frame
menu_face(X1 + 0.009, WPY, WPZ, 0.10, 0.18)
obs('poster', (MPX, MPY, GND + 0.12), (0.05, 0.13, 0.25))

# ---- copied unchanged from diorama_shop.py, lines 1072-1108
box((TRX, TRY, 0.004), (0.25, 0.25, 0.008), M_GRAVB, name='gravel_bed')
for s in (-1, 1):
    box((TRX, TRY + s * 0.122, 0.007), (0.26, 0.016, 0.014), M_STEP)
    box((TRX + s * 0.122, TRY, 0.007), (0.016, 0.228, 0.014), M_STEP)
PEB = ico_mesh('pebble', M_PEB, 1)
for _ in range(320):
    s = random.uniform(0.007, 0.012)
    inst(PEB, (TRX + random.uniform(-0.105, 0.105), TRY + random.uniform(-0.105, 0.105), 0.008 + s * 0.3),
         (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3)), (s, s * random.uniform(0.7, 1.1), s * 0.6), 'pebble')
TB = Vector((TRX, TRY, 0.008))
_before = set(sc.objects)
# r4: as tall as the eave; trunk 0.14 wide at the base with ONE gentle bend; 7 uneven clumps overlapping in one canopy
TRH, CSP = 0.62, 1.05
tpt = lambda t: TB + Vector((0.05 * math.sin(math.pi * t) + 0.02 * t, -0.025 * t, TRH * t))
trunk = [(tpt(i / 10), 0.026 - 0.008 * (i / 10) + 0.044 * math.exp(-9 * i / 10)) for i in range(11)]
TT, FK = trunk[-1][0], tpt(0.6)
limbs = [trunk]
CR0 = 0.15
# (offset from the trunk top, relative size, squash)
CROWN = (((0.01, 0.00, 0.20), 1.10, 0.80), ((0.13, 0.04, 0.10), 0.95, 0.75), ((-0.14, 0.06, 0.13), 0.80, 0.80),
         ((0.02, -0.15, 0.08), 1.00, 0.75), ((-0.11, -0.10, 0.22), 0.60, 0.85), ((0.10, 0.12, 0.25), 0.50, 0.85),
         ((-0.04, 0.16, 0.05), 0.70, 0.75),
         ((0.16, -0.12, 0.03), 0.62, 0.80), ((-0.15, -0.03, 0.27), 0.52, 0.85))  # r5: two small clumps break the outline
CROWN = tuple((o, k * CR0, sq) for o, k, sq in CROWN)
for i, (o, r, sq) in enumerate(CROWN):
    c = TT + Vector(o) * CSP
    if i == 0:
        limbs.append([(TT, 0.014), (c - Vector((0, 0, 0.05)), 0.007)])
    else:
        st = FK if i < 4 else TT.lerp(FK, 0.4)
        mid = st.lerp(c, 0.55) + Vector((random.uniform(-0.015, 0.015), random.uniform(-0.015, 0.015), -0.02))
        limbs.append([(st, 0.015 if i < 4 else 0.009), (mid, 0.011 if i < 4 else 0.006), (c, 0.004)])
    plant(c - Vector((0, 0, r * 0.35 * sq)), r, int(1700 * (r / 0.095) ** 2), squash=sq, m=M_TREE)
tube('tree_wood', limbs, M_TRUNK)
for ob in set(sc.objects) - _before:
    ob.name = 'tree_' + ob.name
CROWN_TOP = TT.z + max(o[2] * CSP + r * sq for o, r, sq in CROWN)
# ---- end of copy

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
SHADE_K = 0.45  # r2: this fill was made for the shop's dark green; it flattened white walls (lit/shaded 1.09, want 1.3)
SHADE_COL = (1.0, 1.0, 1.0)  # r4: neutral, was (0.80, 0.90, 1.0): shadow sat -0.8 pt only, green wall L51 -> 55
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


cm.finish(sc, 'mcdonalds', pin_xy=((X0 + X1) / 2, (Y0 + Y1) / 2))  # city mode: save the place and quit (no-op otherwise)

# ---------------------------------------------------------------- self-check + sample points
bpy.context.view_layer.update()
_solid = [o for o in sc.objects if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render
          and o.name != 'floor' and not o.name.startswith('glint')]
low = [o.name for o in _solid if o.type == 'MESH' and o.name not in ('plinth', 'plate') and not o.name.startswith('pebble')
       and min((o.matrix_world @ Vector(c)).z for c in o.bound_box) < -0.001]
assert not low, "parts sunk below the plate top: %s" % low[:5]
off = [(o.name, round(max(max(abs((o.matrix_world @ Vector(c)).x), abs((o.matrix_world @ Vector(c)).y)) for c in o.bound_box), 3))
       for o in _solid]
off = [t for t in off if t[1] > 1.1005]
print('PLATE worst extent %.3f (limit 1.100)' % max(max(abs((o.matrix_world @ Vector(c)).x), abs((o.matrix_world @ Vector(c)).y))
                                                    for o in _solid if o.name != 'plate' for c in o.bound_box))
assert not off, "parts hang off the plate: %s" % off[:6]
_e = sorted(((round(max(max(abs((o.matrix_world @ Vector(c)).x), abs((o.matrix_world @ Vector(c)).y)) for c in o.bound_box), 3), o.name)
             for o in _solid if not o.name.startswith(('tree_', 'brick', 'joints', 'plate', 'plinth'))), reverse=True)
print('EDGE (limit 1.020, tree and paving excluded) worst:', _e[:4])
_sv = lambda p: Vector(((p[0] + p[1]) / 2 ** 0.5, 0.406 * (p[1] - p[0]) + 0.819 * p[2]))   # camera-plane coords
for nm, f_ in FIG.items():
    if nm[0] != '_' and f_['inside']:
        hd = (f_['p'].x, f_['p'].y, f_['top'] - 0.035)
        print('PENDANT-HEAD %-8s %.3f (want > 0.075) | to glazing %.2f' % (nm, min((_sv(hd) - _sv((lx, ly, 0.385))).length for lx, ly in PENDS),
                                                                        min(f_['p'].y - Y0, X1 - f_['p'].x)))
# plan footprints (x0, x1, y0, y1) of everything standing on the paving: no two may overlap
FEET = {'building': (X0, X1, Y0, Y1), 'landing': (LDX0, LDX1, RPY0, RPY1), 'ramp': (RPX0, LDX0, RPY0, RPY1 - 0.03),
        'pot': (LDX1 + 0.01, LDX1 + 0.11, Y0 - 0.14, Y0 - 0.04), 'tableP': (PAR[0] - 0.2, PAR[0] + 0.2, PAR[1] - 0.08, PAR[1] + 0.08),
        'table2': (T2[0] - 0.2, T2[0] + 0.2, T2[1] - 0.08, T2[1] + 0.08), 'planterR': (0.88, 0.98, 0.33, 0.67),
        'planterF': (0.12, 0.56, -1.0, -0.90), 'bench': (bx - 0.17, bx + 0.17, by - 0.05, by + 0.062),
        'bin': (BIN[0] - 0.05, BIN[0] + 0.05, BIN[1] - 0.05, BIN[1] + 0.05),
        'scooter': (SCX - 0.05, SCX + 0.05, SCY - 0.145, SCY + 0.125), 'lanternR': (0.706, 0.774, -0.084, -0.016),
        'lanternL': (-0.634, -0.566, -0.534, -0.466), 'treepit': (TRX - 0.13, TRX + 0.13, TRY - 0.13, TRY + 0.13)}
FEET['poster'] = (MPX - 0.025, MPX + 0.025, MPY - 0.065, MPY + 0.065)
for i, (bx_, by_) in enumerate(BOLL):
    FEET['bollard%d' % i] = (bx_ - 0.016, bx_ + 0.016, by_ - 0.016, by_ + 0.016)
_out = {nm: f_ for nm, f_ in FIG.items() if nm[0] != '_' and not f_['inside']}
for nm, f_ in _out.items():
    if not f_['sit']:  # standing figures: 0.10 square (seated ones sit inside their table / bench footprint)
        FEET[nm] = (f_['p'].x - 0.05, f_['p'].x + 0.05, f_['p'].y - 0.05, f_['p'].y + 0.05)
_k = sorted(FEET)
clash = [(a_, b_) for i, a_ in enumerate(_k) for b_ in _k[i + 1:]
         if FEET[a_][0] < FEET[b_][1] and FEET[b_][0] < FEET[a_][1] and FEET[a_][2] < FEET[b_][3] and FEET[b_][2] < FEET[a_][3]]
assert not clash, "footprints overlap: %s" % clash
print('CROWN_TOP %.3f parapet %.3f' % (CROWN_TOP, H))
print('PERSON %.3f vs door %.2f (door / adult %.2f)' % (PH, 0.50 - G, (0.50 - G) / PH))
# ray-cast the camera grid: share of the image that is plain roof deck; no tree / sign part in front of glazing or letters
dg = bpy.context.evaluated_depsgraph_get()
cr, cu_, n_, roofpx, treeglass = cam.matrix_world.col[0].xyz, cam.matrix_world.col[1].xyz, 160, 0, 0
for i in range(n_):
    for j in range(n_):
        o = cam.location + cr * ((i + 0.5) / n_ - 0.5) * 3.5 + cu_ * ((j + 0.5) / n_ - 0.5) * 3.5
        hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, -VIEW)
        if hit and ob.name.split('.')[0] == 'roofdeck':
            roofpx += 1
        if hit and ob.name.startswith(('tree_', 'arches', 'pier')):
            for _ in range(40):
                hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, loc - VIEW * 0.002, -VIEW)
                if not hit:
                    break
                if ob.name.startswith(('glass', 'sign')):
                    treeglass += 1
                    break
ROOF_SHARE = 100 * roofpx / n_ ** 2
# r2: share of the roof deck whose view of the sun centre is blocked by the M, and by anything
_sd = (Vector((12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65)) - Vector((0, 0, 0.4))).normalized()
_m = _a = 0
for i in range(80):
    for j in range(56):
        p_ = Vector((DX0 + (i + 0.5) * (DX1 - DX0) / 80, DY0 + (j + 0.5) * (DY1 - DY0) / 56, DZ + 0.002))
        hit, loc, _n, _i, ob, _mm = sc.ray_cast(dg, p_, _sd)
        _a += hit
        _m += bool(hit and ob.name.startswith('arches'))
print('ROOF_SHADOW M %.1f%%  all %.1f%%' % (100 * _m / 4480, 100 * _a / 4480))
print('PEOPLE inside %d outside %d' % (len(FIG) - 1 - len(_out), len(_out)))
# r5 spacing (floor points; members of one group, pair or family, are exempt from the pairwise rule only)
_nm = list(_out)
_pairs = sorted(((_out[a_]['p'].xy - _out[b_]['p'].xy).length, a_, b_) for i, a_ in enumerate(_nm) for b_ in _nm[i + 1:]
                if _out[a_]['grp'] != _out[b_]['grp'])
_dens = max((sum(1 for q in _out.values() if x_ - 1e-6 <= q['p'].x <= x_ + 0.75 and y_ - 1e-6 <= q['p'].y <= y_ + 0.75), round(x_, 2), round(y_, 2))
            for x_ in [q['p'].x for q in _out.values()] for y_ in [q['p'].y for q in _out.values()])
_rim = min((1.1 - max(abs(q['p'].x), abs(q['p'].y)), nm) for nm, q in _out.items())
print('SPACING pairwise min %.3f (%s-%s), next %.3f | max per 0.75 square %d at %s | rim min %.3f (%s)' % (
    _pairs[0] + (_pairs[1][0], _dens[0], _dens[1:]) + _rim))
assert _pairs[0][0] >= 0.40 and _dens[0] <= 3 and len(_out) == 9 and _rim[0] >= 0.107, "spacing grid broken"
print('MENU-MAN clear of the stand %.3f (want >= 0.085) | mum to door plane %.3f (want >= 0.21) | balloon %s' % (
    (_out['menu_man']['p'].xy - Vector((MPX + 0.012, MPY))).length - 0.05, Y0 - _out['mum']['p'].y - 0.05, tuple(round(v, 3) for v in FIG['_balloon'])))
assert FIG['_balloon'].y < -0.52, "balloon would sit over the glass from the camera"


def _sbox(lo, hi):
    c_ = [_sv((x_, y_, z_)) for x_ in (lo[0], hi[0]) for y_ in (lo[1], hi[1]) for z_ in (lo[2], hi[2])]
    return min(c.x for c in c_), max(c.x for c in c_), min(c.y for c in c_), max(c.y for c in c_)


_props = {on + '%d' % i: _sbox(lo, hi) for i, (on, lo, hi) in enumerate(OBS) if on in ('lantern', 'bin', 'scooter')}
_props['stand'] = _sbox((MPX - 0.01, MPY - 0.065, GND), (MPX + 0.012, MPY + 0.065, GND + 0.245))
_props['wall_menu'] = _sbox((X1, WPY - 0.058, WPZ - 0.01), (X1 + 0.012, WPY + 0.058, WPZ + 0.19))
_props['door_mullion'] = _sbox((DOORU - 0.006, Y0 - 0.03, 0.04), (DOORU + 0.006, Y0 - 0.01, 0.50))
_ov = []
for nm, f_ in _out.items():
    fb = _sbox((f_['p'].x - 0.045, f_['p'].y - 0.045, f_['p'].z), (f_['p'].x + 0.045, f_['p'].y + 0.045, f_['top']))
    _ov += [(nm, k) for k, pb in _props.items() if fb[0] < pb[1] and pb[0] < fb[1] and fb[2] < pb[3] and pb[2] < fb[3]]
print('SCREEN overlap figure x lantern/bin/scooter/menus/door mullion:', _ov or 'none')
print('ROOF_PLAIN_SHARE %.2f%%  TREE_OR_SIGN_OVER_GLASS %d' % (ROOF_SHARE, treeglass))
assert treeglass == 0, "tree or sign covers glazing or lettering from the camera"


def _px(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [v.x * RES, (1 - v.y) * RES]


def _poly(ps):
    return [_px(p) for p in ps]


F_, S_ = FRONT[0], SIDE[0]
px = {'_roof_share': ROOF_SHARE, '_m_over_wall': MH / H,
      'wall_h': [_px((X1, Y0, 0)), _px((X1, Y0, H))], 'm_h': [_px((HX, MY, MZ0)), _px((HX, MY, MZ0 + MH))],
      'floor_top': _px((-2.4, 2.4, FLOOR_Z)), 'floor_bottom': _px((0.6, -1.8, FLOOR_Z)), 'floor_lit': _px((-0.26, -1.86, FLOOR_Z)),
      'shadow_a': _px((1.0, 1.3, FLOOR_Z)), 'shadow_b': _px((1.1, 1.25, FLOOR_Z)),
      'balloon': _px(tuple(FIG['_balloon'])), 'balloon_r': 0.03 * RES / 3.5,
      'copeF': _poly([F_(u, CP, z) for u, z in ((X0, CZ0 + 0.01), (X1, CZ0 + 0.01), (X1, H - 0.01), (X0, H - 0.01))]),
      'copeS': _poly([S_(u, CP, z) for u, z in ((Y0, CZ0 + 0.01), (QY0 - 0.12, CZ0 + 0.01), (QY0 - 0.12, H - 0.01), (Y0, H - 0.01))]),
      'woodF': _poly([F_(u, 0.014, z) for u, z in ((WF0 + 0.01, 0.25), (WF1 - 0.01, 0.25), (WF1 - 0.01, CZ0 - 0.02), (WF0 + 0.01, CZ0 - 0.02))]),
      'woodS': _poly([S_(u, 0.014, z) for u, z in ((WS0 + 0.01, 0.10), (WS1 - 0.03, 0.10), (WS1 - 0.03, BZ0 - 0.06), (WS0 + 0.01, BZ0 - 0.06))]),
      'bandF': _poly([F_(u, 0.012, z) for u, z in ((BX0 + 0.01, BZ0 + 0.01), (BX1 - 0.02, BZ0 + 0.01), (BX1 - 0.02, BZ1 - 0.01), (BX0 + 0.01, BZ1 - 0.01))]),
      'bandS': _poly([S_(u, 0.012, z) for u, z in ((Y0 + 0.02, BZ0 + 0.045), (SMY - 0.10, BZ0 + 0.045), (SMY - 0.10, BZ1 - 0.01), (Y0 + 0.02, BZ1 - 0.01))]),
      'canopy_top': _poly([(CNX0 + 0.01, Y0 - CNP + 0.01, CNZ + CNT / 2), (X1 - 0.02, Y0 - CNP + 0.01, CNZ + CNT / 2),
                           (X1 - 0.02, Y0 - 0.03, CNZ + CNT / 2), (CNX0 + 0.01, Y0 - 0.03, CNZ + CNT / 2)]),
      'canopy_face': _poly([(CNX0 + 0.01, Y0 - CNP, CNZ - CNT / 2 + 0.006), (X1, Y0 - CNP, CNZ - CNT / 2 + 0.006),
                            (X1, Y0 - CNP, CNZ + CNT / 2 - 0.006), (CNX0 + 0.01, Y0 - CNP, CNZ + CNT / 2 - 0.006)]),
      'roofpoly': _poly([(DX0, DY0, DZ), (DX1, DY0, DZ), (DX1, DY1, DZ), (DX0, DY1, DZ)]),
      'Mbig': _poly([(HX + sx * ARCH_AR * MH / 2, MY, MZ0 + z) for sx, z in ((-1, 0), (1, 0), (1, MH), (-1, MH))]),
      'Mbig_pts': _poly([(HX + x, MY, MZ0 + z) for x, z in MPTS]),
      'Msmall_pts': _poly([(X1 + 0.02, SMY + x, (BZ0 + BZ1) / 2 - SMH / 2 + z) for x, z in SPTS]),
      'letters': _poly([(LX + sx * _s.dimensions.x / 2, Y0 - 0.026, (BZ0 + BZ1) / 2 + sz * 0.055) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]),
      'streaks': [_poly([tuple(v) for v in q]) for q in STREAKS]}
for i in range(5):
    px['paneF%d' % i] = _poly([(FU0 + (i + a_) * PW, Y0, z_) for a_, z_ in ((0, GZ0), (1, GZ0), (1, GZ1), (0, GZ1))])
for i in range(3):
    px['paneS%d' % i] = _poly([(X1, SU0 + (i + a_) * (SU1 - SU0) / 3, z_) for a_, z_ in ((0, GZ0), (1, GZ0), (1, GZ1), (0, GZ1))])
px['parasol'] = _px((PAR[0] + 0.03, PAR[1] - 0.11, GND + 0.428))
px['rplant'] = [_poly([(x_ + sx * w_ / 2, y_ + sy * d_ / 2, DZ + 0.06) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for x_, y_, w_, d_ in ((0.38, 0.82, 0.42, 0.11), (0.53, 0.30, 0.11, 0.42))]
px['planterF'] = _poly([(0.34 + sx * 0.21, -1.0, GND + z_) for sx, z_ in ((-1, 0.01), (1, 0.01), (1, 0.075), (-1, 0.075))])
px['bench'] = _px((bx - 0.10, by, 0.097))
px['figs'] = {nm: [_px((f_['p'].x, f_['p'].y, f_['p'].z)), _px((f_['p'].x, f_['p'].y, f_['top'])), f_['inside'], f_['sit']] for nm, f_ in FIG.items() if nm[0] != '_'}  # feet, head top
json.dump(px, open(OUT + '.json', 'w'))
if SAMPLES == 0:
    print('CHECK ONLY: no render')
    sys.exit(0)
if MODE == 'msign':  # r3: the roof M alone in frame, same camera angle and light (yellow tuning)
    cd.ortho_scale = MH * 1.6
    cam.location = Vector((HX, MY, MZ0 + MH / 2)) + VIEW * 14
if MODE == 'emblem':  # head-on view of the roof M alone (shape check)
    for o in sc.objects:
        if o.type in ('MESH', 'CURVE', 'FONT') and o.name != 'arches':
            o.hide_render = True
    cd.ortho_scale = MH * 1.5
    cam.location = (HX, -6, MZ0 + MH / 2)
    cam.rotation_euler = (R(90), 0, 0)

bpy.ops.render.render(write_still=True)
