# Isometric diorama: single-storey coffee shop (personal portfolio piece) on its own base plate.
# Run: blender -b -P diorama_shop.py -- <abs out.png> <samples> [size]
# Also writes <out>.json with pixel positions of named sample points (for measuring).
# Render setup, grade, camera, backdrop, lights, plate, glass + glow rig, lanterns, bench, planters and the mat()
# recipe are copied unchanged from diorama_house.py. New here: shell, roof, sign, interior, people, paving, props.
import sys, os, math

EMB_PNG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shop_emblem.png')
if len(sys.argv) > 1 and sys.argv[1] == 'emblem':
    # r4: python diorama_shop.py emblem  (system Python + PIL, no Blender) draws shop_emblem.png and exits.
    # Bold filled shapes only, unit-disc coords (y up); the left half is the mirrored right half.
    from PIL import Image, ImageDraw, ImageOps
    S, GRN, WHT = 4096, (0, 94, 61), (244, 241, 234)  # #005E3D: renders in the #00704A family in sun
    im = Image.new('RGB', (S, S), GRN)
    dr = ImageDraw.Draw(im)
    px_ = lambda p: (S / 2 + p[0] * S / 2, S / 2 - p[1] * S / 2)
    pol = lambda rt, a: (rt * math.cos(math.radians(a)), rt * math.sin(math.radians(a)))

    def poly(pts, c=WHT):
        dr.polygon([px_(p) for p in pts], fill=c)

    def ell(cx, cy, rx, ry, c=WHT):
        dr.ellipse([px_((cx - rx, cy + ry)), px_((cx + rx, cy - ry))], fill=c)

    ell(0, 0, 0.96, 0.96)                                             # thin white ring near the rim
    ell(0, 0, 0.905, 0.905, GRN)
    # tail: from the bottom of the torso out and up the side (not concentric with the ring), tapering, ending at
    # 2 o'clock in a forked fin whose outer tip touches the ring
    B = ((0.10, -0.74), (0.50, -0.74), (0.80, -0.30), (0.70, 0.22))
    bz = lambda t: tuple(sum(k * p[i] for k, p in zip(((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3), B)) for i in (0, 1))
    out, inn = [], []
    for i in range(41):
        t = i / 40
        (x0, y0), (x1, y1) = bz(max(0, t - 0.01)), bz(min(1, t + 0.01))
        d = math.hypot(x1 - x0, y1 - y0)
        nx, ny, hw = (y1 - y0) / d, -(x1 - x0) / d, 0.085 - 0.03 * t
        x, y = bz(t)
        out.append((x + nx * hw, y + ny * hw))
        inn.append((x - nx * hw, y - ny * hw))
    poly(out + [pol(0.915, 31), (0.67, 0.34), (0.52, 0.56)] + inn[::-1])
    poly([(0, -0.17), (0.15, -0.17), (0.11, -0.56), (0.14, -0.80), (0, -0.80)])   # torso, splits into the tails
    # hair mass: 0.36 wide at its widest (0.18 of the diameter), three bold scallops = wavy outer edge, to chest level
    poly([(0.245, 0.30), (0.47, 0.30), (0.47, -0.27), (0.33, -0.45), (0.245, -0.32)])
    for cx, cy, r in ((0.37, 0.26, 0.125), (0.455, 0.20, 0.15), (0.47, -0.02, 0.135), (0.43, -0.22, 0.13)):
        ell(cx, cy, r, r)
    ell(0, 0.12, 0.18, 0.24)                                          # plain oval face
    ell(0.075, 0.17, 0.036, 0.024, GRN)                               # eye
    poly([(0, 0.02), (0.014, 0.02), (0.014, 0.12), (0, 0.12)], GRN)   # short nose line, no smile
    poly([(0, 0.44), (0.27, 0.44), (0.35, 0.69), (0.16, 0.57), (0, 0.70)])        # three-point crown
    poly([(0.10 if i % 2 == 0 else 0.042) * math.sin(i * 0.6283) + 0, 0.735 + (0.10 if i % 2 == 0 else 0.042) * math.cos(i * 0.6283)]
         for i in range(10))                                          # five-point star
    im.paste(ImageOps.mirror(im.crop((S // 2, 0, S, S))), (0, 0))
    im = im.resize((1024, 1024), Image.LANCZOS)
    assert im.tobytes() == ImageOps.mirror(im).tobytes(), "emblem not mirror-symmetric"
    im.save(EMB_PNG)
    if len(sys.argv) > 2:  # preview sheet: 95 px, the same enlarged 4x, and the full drawing at 380
        s95 = im.resize((95, 95), Image.LANCZOS)
        sh = Image.new('RGB', (95 + 380 + 380 + 40, 400), (150, 150, 150))
        sh.paste(s95, (10, 150)); sh.paste(s95.resize((380, 380), Image.NEAREST), (115, 10)); sh.paste(im.resize((380, 380), Image.LANCZOS), (505, 10))
        sh.save(sys.argv[2])
    sys.exit()

import bpy, bmesh, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import citymode as cm  # city mode: -- --city <abs out.blend> (citymode.py)
from mathutils import Vector, Matrix, Euler, noise
from bpy_extras.object_utils import world_to_camera_view

random.seed(7)
R = math.radians
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [size]"
OUT, SAMPLES, RES = a[0], int(a[1]) if len(a) > 1 else 64, int(a[2]) if len(a) > 2 else 1200
MODE = a[3] if len(a) > 3 else ''  # 'emblem' = head-on view of the main sign only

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


# ================================================================ SHOP (new)
X0, X1, Y0, Y1 = -0.95, 0.65, -0.15, 0.95  # outer walls; front = -Y (sunlit), visible side = +X (shade)
H0, H1, TH, G = 0.95, 0.82, 0.05, 0.04     # wall top at X0 / X1 (mono-pitch), wall thickness, interior floor top
GZ0, GZ1, CEIL = 0.04, 0.60, 0.68          # glazing bottom / top, ceiling
TAN = (H0 - H1) / (X1 - X0)
ANG = math.atan(TAN)
GND = 0.008                                # top of the brick paving


def zr(x):
    """Wall top = roof underside at x."""
    return H0 - (x - X0) * TAN


# r2: wood saturation x1.4 at the same luma; roof base bluer than the #6F8478 target because the warm sun yellows it
# r5: deep brand green (was #3F6660, rendered sage L125 in sun). The shaded +X wall gets its own lighter base
# so it holds L45+ without more fill light.
CLAD_HEX, FASC_HEX, ROOF_HEX, GREEN_HEX, GREENS_HEX = '#9E6A42', '#836144', '#58727A', '#1A4544', '#356152'  # t1: #23483A rendered olive (hue 97) under the warm sun, so the lit base is bluer at the same luma
M_GREEN = mat('green_panel', lin(GREEN_HEX), 0.5, bump=0.2, bscale=200, drift=0.06, dscale=6, fine=0.06, fscale=120, rvar=0.06)
M_GREENS = mat('green_panel_shade', lin(GREENS_HEX), 0.5, bump=0.2, bscale=200, drift=0.06, dscale=6, fine=0.06, fscale=120, rvar=0.06)
M_ROOFG = mat('roof_green', lin(ROOF_HEX), 0.45, drift=0.04, dscale=5, rvar=0.06, bevel=0.003)  # r2: greyed, +/-4% value
# generated coords stretch the noise along a board's long axis: that is the grain
M_CLAD = mat('clad', rand=shades(CLAD_HEX, 0.07), rough=0.55, bump=0.2, bscale=40, drift=0.3, dscale=4, fine=0.16,
             fscale=14, wood=True, bevel=0.004)
M_FASC = mat('fascia', lin(FASC_HEX), rough=0.55, bump=0.2, bscale=40, drift=0.3, dscale=4, fine=0.16, fscale=14, wood=True,
             bevel=0.004)  # darker board so the white lettering reads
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


def FR(y0):  # wall-space helpers: u along the wall, n outward from the face, z up
    return (lambda u, n, z: (u, y0 - n, z), lambda du, dn, dz: (du, dn, dz))


def SD(x1):
    return (lambda u, n, z: (x1 + n, u, z), lambda du, dn, dz: (dn, du, dz))


FRONT, SIDE = FR(Y0), SD(X1)

# ---------------------------------------------------------------- shell
bm = bmesh.new()
for x, h in ((X0, H0), (X1, H1)):
    for y in (Y0, Y1):
        bm.verts.new((x, y, 0))
        bm.verts.new((x, y, h))
bmesh.ops.convex_hull(bm, input=bm.verts)
bmesh.ops.dissolve_limit(bm, angle_limit=R(1), verts=bm.verts, edges=bm.edges)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
walls = finish('walls', bm, M_GREEN)
walls.data.materials.append(M_GREENS)
for _p in walls.data.polygons:
    if _p.normal.x > 0.5:
        _p.material_index = 1
ICX, ICY = (X0 + X1) / 2, (Y0 + Y1) / 2
IX0, IX1, IY0, IY1 = X0 + TH, X1 - TH, Y0 + TH, Y1 - TH
cut(walls, (ICX, ICY, (CEIL - 0.05) / 2), (IX1 - IX0, IY1 - IY0, CEIL + 0.05))
# warm-painted inner skin (4 mm), ceiling included, so the lit room reads golden through the glass
liner = box((ICX, ICY, CEIL / 2), (IX1 - IX0 - 0.002, IY1 - IY0 - 0.002, CEIL - 0.004), M_INT, name='liner')
cut(liner, (ICX, ICY, (CEIL - 0.056) / 2), (IX1 - IX0 - 0.01, IY1 - IY0 - 0.01, CEIL + 0.044))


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


GZC, GZH = (GZ0 + GZ1) / 2, GZ1 - GZ0
FU0, FU1, SU0, SU1 = -0.70, 0.59, -0.10, 0.55          # glazed spans: front (x), side (y)
window(FRONT, (FU0 + FU1) / 2, GZC, FU1 - FU0, GZH, nv=4)
window(SIDE, (SU0 + SU1) / 2, GZC, SU1 - SU0, GZH, nv=2)
bevel_mod(walls, 0.006, 3)
PW = (FU1 - FU0) / 5                                    # front pane width
DOORU = FU0 + 2.5 * PW                                  # entrance = third pane
P, S = FRONT
box(P(DOORU, -0.02, 0.50), S(PW, 0.02, 0.012), M_FRAME)
box(P(DOORU, -0.02, 0.27), S(0.012, 0.02, 0.46), M_FRAME)
for s in (-1, 1):
    box(P(DOORU + s * 0.022, -0.004, 0.23), S(0.006, 0.012, 0.09), M_STEEL, name='handle')
glint(FRONT, FU0 + 3.5 * PW, GZC, PW, GZH)
glint(SIDE, SU0 + 2.5 * (SU1 - SU0) / 3, GZC, (SU1 - SU0) / 3, GZH)
glint(FRONT, FU0 + 1.5 * PW, GZC, PW, GZH, bw=0.045)  # r5: second, thinner streak per glazed side
glint(SIDE, SU0 + 0.5 * (SU1 - SU0) / 3, GZC, (SU1 - SU0) / 3, GZH, bw=0.045)

# floor
box((ICX, ICY, 0.015), (IX1 - IX0 - 0.012, IY1 - IY0 - 0.012, 0.03), M_PLINTH, name='subfloor')
for i in range(14):
    w = (IY1 - IY0 - 0.012) / 14
    box((ICX, IY0 + 0.006 + (i + 0.5) * w, 0.035), (IX1 - IX0 - 0.012, w - 0.003, 0.01), M_FLOORW, name='board')

# ---------------------------------------------------------------- roof: wood slab (its edges are the fascia) + green sheet
RX0, RX1, RY0, RY1 = X0 - 0.06, X1 + 0.08, Y0 - 0.09, Y1 + 0.03  # r2: shorter overhang (roof share)
RXC, RYC = (RX0 + RX1) / 2, (RY0 + RY1) / 2
RL = (RX1 - RX0) / math.cos(ANG)
RN = Vector((math.sin(ANG), 0, math.cos(ANG)))
RC = Vector((RXC, RYC, zr(RXC)))


def roof_part(off, size, m, dy=0.0, name='roof'):
    return box(RC + RN * off + Vector((0, dy, 0)), size, m, rot=(0, ANG, 0), name=name)


roof_part(-0.025, (RL, RY1 - RY0, 0.14), M_FASC, name='fascia')  # spans zr-0.095 .. zr+0.045
INSET = 0.045  # the slab top shows as a wood rim around the sheet
roof_part(0.051, (RL - 2 * INSET, RY1 - RY0 - 2 * INSET, 0.012), M_ROOFG, name='sheet')
y, SEAMY = RY0 + INSET + 0.02, []
while y < RY1 - INSET:  # standing ribs run down the slope, 0.03 high
    SEAMY.append(y + random.uniform(-0.004, 0.004))
    roof_part(0.072, (RL - 2 * INSET, 0.012, 0.03), M_ROOFG, dy=SEAMY[-1] - RYC, name='seam')
    y += 0.16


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


# dark green band over the front fascia, from the pylon to the roof end: white letters never sit on wood or glass
BX0, BX1, BANDH = -0.70, RX1 + 0.004, 0.16
LX = (BX0 + BX1) / 2
box((LX, RY0 - 0.006, zr(LX) + 0.045 - BANDH / 2), ((BX1 - BX0) / math.cos(ANG), 0.012, BANDH), M_BAND, rot=(0, ANG, 0), name='band')
_s = lettering('STARBUCKS COFFEE', (LX + 0.01, RY0 - 0.018, zr(LX + 0.01) + 0.045 - BANDH / 2), 0.16, (R(90), ANG, 0))
bpy.context.view_layer.update()
assert _s.dimensions.x < BX1 - BX0 - 0.08, "lettering wider than its band: %.3f" % _s.dimensions.x
print('LETTERS width %.3f on band %.3f, cap %.3f on %.2f' % (_s.dimensions.x, BX1 - BX0, _s.dimensions.y, BANDH))


# ---------------------------------------------------------------- sign pylon + emblem
def planks(x0, x1, y0, y1, z0, z1, n):
    w = (x1 - x0) / n
    for i in range(n):
        box((x0 + (i + 0.5) * w, (y0 + y1) / 2, (z0 + z1) / 2), (w - 0.004, y1 - y0, z1 - z0), M_CLAD, name='plank')


# r4: the emblem is a flat image drawn by this file (python diorama_shop.py emblem), mapped by explicit UVs (r5b, see emblem())
M_EMBI = mat('emblem_img', lin('#00704A'), 0.6, bevel=0.0)
_nt = M_EMBI.node_tree
_b = next(n for n in _nt.nodes if n.type == 'BSDF_PRINCIPLED')
_tx = _nt.nodes.new('ShaderNodeTexImage')
_tx.image, _tx.extension = bpy.data.images.load(EMB_PNG), 'EXTEND'
_nt.links.new(_nt.nodes.new('ShaderNodeTexCoord').outputs['UV'], _tx.inputs['Vector'])
for _k in ('Base Color', 'Emission Color'):
    _nt.links.new(_tx.outputs['Color'], _b.inputs[_k])
_b.inputs['Emission Strength'].default_value = 0.3


def emblem(side, u, z, r):
    """Round sign disc carrying the emblem image, 8 mm proud of the face."""
    P, _ = side
    # r5b: axes built from the face itself: local z = outward normal, y = world Z, x = right as seen from OUTSIDE
    n = (Vector(P(0, 1, 0)) - Vector(P(0, 0, 0))).normalized()
    up = Vector((0, 0, 1))
    right = up.cross(n)
    rot = Matrix((right, up, n)).transposed().to_euler()
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=1, radius2=1, depth=1)
    uv = bm.loops.layers.uv.new('emb')  # image u = local x (right), v = local y (up); unit disc -> full image
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (0.5 + 0.5 * l.vert.co.x, 0.5 + 0.5 * l.vert.co.y)
    ob = finish('emblem', bm, M_EMBI, P(u, 0.003, z), rot)
    ob.scale = (r, r, 0.01)
    c = Vector(P(u, 0.008, z))  # outer face centre, right tip, top tip: written to the json for the upright check
    EMBS.append([tuple(c), tuple(c + right * r), tuple(c + up * r)])


EMBS = []
# r5: a real pylon at the down-sun (back right) roof corner: 0.13 square pier THROUGH the roof corner, slatted head
# 0.60 x 0.68 starting 0.12 above the roof, top at 2.05x the wall height. The head is a slab (0.17 deep) flush with
# the pier front, so the pier stays visible under it; a head deep enough for a full disc on its +X end would be a
# 0.6 cube that hides the pier from this camera. The +X end carries a small disc of the same emblem.
PX1 = FU0  # the ramp starts from this line
QX0, QX1, QY0, QY1 = X1 - 0.055, X1 + 0.075, 0.805, 0.935
assert all(abs(y_ - (QY0 + QY1) / 2) > (QY1 - QY0) / 2 + 0.012 for y_ in SEAMY), "a roof rib runs into the pylon"
HX, SBZ0, SBZ1, EMR = (QX0 + QX1) / 2, 1.00, 1.68, 0.25
SBX0, SBX1, HY0, HY1, EMZ = HX - 0.30, HX + 0.30, QY0 - 0.02, QY1 + 0.02, 1.34
planks(QX0, QX1, QY0, QY1, 0, SBZ0 + 0.01, 2)
planks(SBX0, SBX1, HY0, HY1, SBZ0, SBZ1, 10)
SIGNF = FR(HY0)
emblem(SIGNF, HX, EMZ, EMR)
emblem(SD(SBX1), (HY0 + HY1) / 2, EMZ, 0.068)
emblem(SIDE, 0.68, 0.36, 0.106)

# r5: wood back below the fascia; nothing here rises above the fascia underside, so nothing shadows the roof
FPX0, FPX1 = X0 - 0.02, X0 + 0.10                       # corner pier, 0.12 wide, ends under the fascia
planks(FPX0, FPX1, Y0 - 0.03, Y0 + 0.01, 0, zr(FPX1) - 0.10, 2)
for i in range(5):                                      # slatted screen on the blank panel beside the glazing
    _x = FPX1 + 0.015 + i * 0.03
    # 6 mm proud: from this 45 degree camera deeper slats close the gaps and the screen reads as solid wood (t1)
    box((_x, Y0 - 0.003, (zr(_x) - 0.10) / 2), (0.015, 0.006, zr(_x) - 0.10), M_CLAD, name='slat')
P, S = FRONT                                            # door surround, 0.03 thick
for s in (-1, 1):
    box(P(DOORU + s * PW / 2, 0.005, (G + GZ1) / 2), S(0.03, 0.05, GZ1 - G), M_CLAD, name='surround')
box(P(DOORU, 0.005, GZ1 + 0.015), S(PW + 0.03, 0.05, 0.03), M_CLAD, name='surround')

# ---------------------------------------------------------------- interior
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


# Seen from this camera a point d behind the glass shows at glass height z + d: everything worth seeing sits
# within ~0.3 of the two glazed walls.
CX = -0.445                                                             # counter runs back from the front glass
box((CX, 0.155, G + 0.07), (0.10, 0.45, 0.14), M_WOOD, name='counter')
box((CX, 0.155, G + 0.147), (0.12, 0.47, 0.014), M_WHITE, name='counter_top')
CT = G + 0.154
box((CX, 0.0, CT + 0.0325), (0.08, 0.10, 0.065), M_STEEL, name='espresso')
box((CX + 0.035, 0.0, CT + 0.045), (0.012, 0.08, 0.03), M_DARK)
box((CX, 0.0, CT + 0.069), (0.085, 0.105, 0.008), M_DARK)
for dy in (-0.025, 0.0, 0.025):
    cyl((CX - 0.01, dy, CT + 0.081), 0.009, 0.016, M_WHITE, seg=10)
box((CX, 0.25, CT + 0.035), (0.085, 0.20, 0.07), M_GLASS, name='pastry_case')
for zz in (0.004, 0.036):
    box((CX, 0.25, CT + zz), (0.075, 0.19, 0.004), M_WHITE)
    for i in range(5):
        ball((CX + random.uniform(-0.015, 0.015), 0.17 + i * 0.04, CT + zz + 0.012), (0.014, 0.016, 0.009), M_PASTRY)
BBX = -0.67                                                             # back bar with blank menu boards
box((BBX, 0.155, G + 0.26), (0.03, 0.50, 0.52), M_WOOD, name='backbar')
box((BBX + 0.045, 0.155, G + 0.07), (0.06, 0.50, 0.14), M_WOOD)
for yy in (-0.03, 0.09, 0.21):
    box((BBX + 0.017, yy, G + 0.30), (0.006, 0.108, 0.128), M_WOOD)
    box((BBX + 0.021, yy, G + 0.30), (0.006, 0.094, 0.114), M_DARK, name='menu')
TABLES = ((0.22, 0.05), (0.46, 0.25), (0.42, 0.56))
for tx_, ty_ in TABLES:
    table(tx_, ty_, G, 0.14, 0.14, 0.13)
    cyl((tx_ + 0.02, ty_ - 0.02, G + 0.147), 0.008, 0.018, M_WHITE, seg=10)   # cup
chair(0.10, 0.05, G, -1)
chair(0.34, 0.05, G, 1)
chair(0.345, 0.25, G, -1)
chair(0.30, 0.56, G, -1)
chair(0.54, 0.56, G, 1)
# r5: the pendant of the back table (0.46, 0.25) hangs by the front glass instead, where pane 5 shows it
for lx, ly in (TABLES[0], (0.42, -0.02), TABLES[2], (CX, 0.02), (CX, 0.24)):  # pendant lamps
    cyl((lx, ly, 0.385), 0.035, 0.05, M_PEND, r2=0.014, seg=16)
    cyl((lx, ly, (0.41 + CEIL) / 2), 0.003, CEIL - 0.41, M_FRAME, seg=6)
# both stand within 0.2 of the front glass so the camera sees them whole (head top shows below the glazing top)
person('barista', -0.55, 0.02, G, 'cream', 'grey', 'skin2', 'hair1', apron=True,
       hands=[(0.046, -0.03, 0.19), (0.046, 0.03, 0.19)])               # behind the counter, at the machine
person('customer', -0.325, 0.06, G, 'blue', 'khaki', 'skin4', 'hair3', ang=R(180), long_hair=True,
       hands=[(0.062, -0.03, 0.166), (0.045, 0.045, 0.195)], cup=2)     # at the counter: one hand on the top, the other bent, holding a cup
obs('glassF', (ICX, Y0 + 0.022, GZC), (FU1 - FU0, 0.004, GZH))
obs('glassS', (X1 - 0.022, (SU0 + SU1) / 2, GZC), (0.004, SU1 - SU0, GZH))
obs('counter', (CX, 0.155, G + 0.077), (0.12, 0.47, 0.154))
obs('espresso', (CX, 0.0, CT + 0.037), (0.085, 0.105, 0.073))
obs('backbar', (BBX + 0.03, 0.155, G + 0.07), (0.09, 0.50, 0.14))
# r3: two seated customers at the table 0.2 behind the front glass
person('inside1', 0.106, 0.05, G, 'blue', 'khaki', 'skin1', 'hair2', pose='sit', seat=0.0855)
person('inside2', 0.334, 0.05, G, 'sage', 'grey', 'skin3', 'hair1', pose='sit', ang=R(180), long_hair=True, seat=0.0855)
for cx_, f_ in ((0.10, -1), (0.34, 1)):
    obs('chair_in_back', (cx_ + f_ * 0.034, 0.05, G + 0.125), (0.01, 0.075, 0.1))
    obs('chair_in_seat', (cx_, 0.05, G + 0.075), (0.075, 0.075, 0.012))
obs('table_in_top', (0.22, 0.05, G + 0.13), (0.14, 0.14, 0.014))
for sx in (-1, 1):
    for sy in (-1, 1):
        obs('table_in_leg', (0.22 + sx * 0.055, 0.05 + sy * 0.055, G + 0.065), (0.014, 0.014, 0.13))
obs('cup_in', (0.24, 0.03, G + 0.147), (0.016, 0.016, 0.018))
ROOM_K = 0.235  # r3: t1 at -20% left four panes under p90 210, so -10% (was 0.26); 0.34 clipped the red channel on the floor by the glass
room_light((-0.25, 0.20, 0.57), ROOM_W * ROOM_K)
room_light((0.43, 0.18, 0.57), ROOM_W * 0.22)  # r5: 0.12 nearer the front glass, same watts (pane 5 mean 114 -> 130; t2 at y 0.14, z 0.50 gave 132 and cost the side panes 14 of p90)
# was room_light((0.44, 0.30, 0.57), ROOM_W * 0.22)  # r3: was (0.32, 0.30) at ROOM_K; the front pane before it clipped 28-31%, side panes read dim
room_light((-0.55, 0.12, 0.57), ROOM_W * 0.20)  # r3: was 0.14; this pane read p90 164  # the counter end read dark

# ---------------------------------------------------------------- outside
# herringbone brick paving over the plate (single-cell half bricks fill the edges)
NB, CELL = 46, 0.046
TRX, TRY = -0.84, -0.86                                                  # street tree pit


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

# ramp along the facade up to the door landing, with a rail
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


# r4: parasol in its own purple without self-glow (rendered target #B7ABE6 at value -8%; t2 with glow 0.3 gave #A79CF0)
# r5: #7054D2 without glow rendered dark (#927CC4 mean, lit side #AE99DA): lighter base and a faint self-glow
M_PARA = glow(mat('parasol', lin('#7658DC'), 0.5, bevel=0.004), (0.10, 0.03, 1.0, 1), 0.45)  # t1: (0.26, 0.10, 1.0) at 0.15 gave 188,169,228; t2: (0.12, 0.04, 1.0) at 0.22 gave 187,169,231


def cafe_table(x, y, parasol=False):
    cyl((x, y, GND + 0.004), 0.04, 0.008, M_FRAME, seg=20)
    cyl((x, y, GND + 0.07), 0.006, 0.14, M_FRAME, seg=8)
    cyl((x, y, GND + 0.142), 0.075, 0.01, M_WOOD, seg=28)
    chair(x - 0.125, y, GND, -1)
    chair(x + 0.125, y, GND, 1)
    obs('table_top', (x, y, GND + 0.142), (0.15, 0.15, 0.01))
    obs('table_pole', (x, y, GND + 0.07), (0.012, 0.012, 0.14))
    obs('table_base', (x, y, GND + 0.004), (0.057, 0.057, 0.008))   # square inside the round base (feet tuck beside it)
    for sg in (-1, 1):
        obs('chair_back', (x + sg * 0.159, y, GND + 0.125), (0.01, 0.075, 0.1))
    if parasol:  # the one purple accent (door material from the house: renders near #B9A8F0 in sun)
        cyl((x, y, GND + 0.30), 0.006, 0.32, M_FRAME, seg=8)
        cyl((x, y, GND + 0.425), 0.22, 0.075, M_PARA, seg=16, r2=0.012, name='parasol')


PAR = (-0.28, -0.74)
cafe_table(*PAR, parasol=True)
cafe_table(0.20, -0.80)
T2 = (0.20, -0.80)
person('seated1', PAR[0] + 0.119, PAR[1], GND, 'sage', 'khaki', 'skin1', 'hair2', pose='sit', ang=R(180))  # +x chair: clear of the parasol from the camera
person('seated2', T2[0] - 0.119, T2[1], GND, 'blush', 'denim', 'skin3', 'hair1', pose='sit', long_hair=True)
for tx_, ty_ in ((PAR[0] + 0.02, PAR[1] - 0.03), (T2[0] - 0.02, T2[1] + 0.03)):
    cyl((tx_, ty_, GND + 0.158), 0.008, 0.022, M_WHITE, seg=12, r2=0.01, name='cup')
# walking to the door with a cup; placed so the figure does not line up with the ramp rail from the camera
person('walker', 0.16, -0.52, GND, 'white', 'denim', 'skin2', 'hair4', pose='walk', ang=R(139), cup=True)
obs('rail', ((RPX0 + 0.02 + LDX0 + 0.10) / 2, RPY0 + 0.012, G + RH / 2), (LDX0 + 0.08 - RPX0, 0.012, G + RH))
obs('pot', (LDX1 + 0.06, Y0 - 0.09, 0.08), (0.09, 0.09, 0.16))
obs('aboard', (0.44, -0.46, GND + 0.085), (0.07, 0.10, 0.17))
obs('pylon', ((QX0 + QX1) / 2, (QY0 + QY1) / 2, 0.5), (QX1 - QX0, QY1 - QY0, 1.0))
obs('parasol_pole', (PAR[0], PAR[1], GND + 0.30), (0.012, 0.012, 0.32))
planter(0.93, 0.36, 0.10, 0.34, 0.09, GND)
planter(0.34, -1.0, 0.44, 0.10, 0.085, GND)
pot(LDX1 + 0.06, Y0 - 0.09, 0.04, 0.06, 1300)
lantern(0.74, -0.05, GND)
lantern(-0.60, -0.50, GND)
# bin
cyl((0.80, -0.30, GND + 0.065), 0.045, 0.13, M_GREEN, seg=24)
cyl((0.80, -0.30, GND + 0.136), 0.048, 0.012, M_FRAME, seg=24)
cyl((0.80, -0.30, GND + 0.144), 0.022, 0.004, M_PLINTH, seg=16)
# sandwich board (blank)
sbx, sby = 0.44, -0.46
for s in (-1, 1):
    box((sbx + s * 0.022, sby, GND + 0.08), (0.008, 0.10, 0.165), M_WOOD, rot=(0, s * R(-14), 0), name='aboard')
box((sbx + 0.029, sby, GND + 0.085), (0.004, 0.08, 0.115), M_DARK, rot=(0, R(-14), 0), name='aboard_panel')
# bench (house bench, moved)
bx, by = 0.86, -0.72
for i in range(3):
    box((bx, by - 0.035 + i * 0.035, 0.09), (0.34, 0.03, 0.012), M_WOOD)
for s in (-1, 1):
    box((bx + s * 0.14, by, 0.047), (0.02, 0.09, 0.076), M_WOODD)
    box((bx + s * 0.14, by + 0.048, 0.13), (0.016, 0.012, 0.10), M_WOODD)
for zz in (0.13, 0.165):
    box((bx, by + 0.056, zz), (0.34, 0.01, 0.026), M_WOOD)
# r3: one more person outside, seated on the bench (seat top 0.096)
person('bench', bx + 0.07, by, GND, 'white', 'khaki', 'skin4', 'hair3', pose='sit', ang=R(-90), seat=0.0925)
obs('bench_seat', (bx, by, 0.09), (0.34, 0.10, 0.012))
obs('bench_back', (bx, by + 0.056, 0.1475), (0.34, 0.01, 0.061))
for s in (-1, 1):
    obs('bench_leg', (bx + s * 0.14, by, 0.047), (0.02, 0.09, 0.076))
# r4: two walkers on the right-hand paving, light clothes; neither stands between the shade fill and the green wall
# (t1: one at y 0.74 dropped the wall from L51 to L37) and neither covers glazing from the camera
person('walkerA', 0.95, 0.70, GND, 'cream', 'grey', 'skin1', 'hair1', pose='walk', ang=R(-90))
person('walkerB', 0.97, -0.14, GND, 'white', 'blue', 'skin3', 'hair2', pose='walk', ang=R(90), long_hair=True)

# street tree in a gravel pit: small, crown below the roofline; from the camera it projects left of the building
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

# ---------------------------------------------------------------- light + world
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
SHADE_COL = (1.0, 1.0, 1.0)  # r4: neutral, was (0.80, 0.90, 1.0): shadow sat -0.8 pt only, green wall L51 -> 55
SHADE_W = 620.0  # t1: 1500 -> green wall L93, shaded wood 138, p5 87 (flat); t2: 480 -> 50 / 89 / 65; t3: 560 -> 54 / 93 / 66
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


cm.finish(sc, 'starbucks', pin_xy=((X0 + X1) / 2, (Y0 + Y1) / 2))  # city mode: save the place and quit (no-op otherwise)

# ---------------------------------------------------------------- self-check + sample points
bpy.context.view_layer.update()
low = [o.name for o in sc.objects if o.type == 'MESH' and o.name not in ('floor', 'plinth', 'plate') and not o.hide_render
       and not o.name.startswith('pebble')
       and min((o.matrix_world @ Vector(c)).z for c in o.bound_box) < -0.001]
assert not low, "parts sunk below the plate top: %s" % low[:5]
print('CROWN_TOP %.3f eave %.3f' % (CROWN_TOP, zr(X0)))
assert zr(X0) - 0.03 < CROWN_TOP < zr(X0) + 0.12, "tree crown should top out at the eave line or slightly above"
print('PERSON %.3f vs door %.2f (ratio %.2f, 1.7 m / 2.15 m = 0.79)' % (PH, 0.50 - G, PH / (0.50 - G)))
for nm, sph in PEOPLE.items():  # numeric clearance of every body sphere against every obstacle box
    best = min(((Vector([max(lo[i] - p[i], 0, p[i] - hi[i]) for i in range(3)]).length - r, on)
                for p, r in sph for on, lo, hi in OBS), key=lambda t: t[0])
    top = max(p.z + r for p, r in sph)
    print('CLEAR %-9s min %.3f to %s, top z %.3f' % (nm, best[0], best[1], top))
    assert best[0] > -0.0005, "%s intersects %s" % (nm, best[1])
# ray-cast the camera grid: share of the image taken by the roof sheet, and no tree part in front of glazing
dg = bpy.context.evaluated_depsgraph_get()
cr, cu_, n_, roofpx, treeglass = cam.matrix_world.col[0].xyz, cam.matrix_world.col[1].xyz, 160, 0, 0
for i in range(n_):
    for j in range(n_):
        o = cam.location + cr * ((i + 0.5) / n_ - 0.5) * 3.5 + cu_ * ((j + 0.5) / n_ - 0.5) * 3.5
        hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, -VIEW)
        if hit and ob.name.split('.')[0] in ('sheet', 'seam'):
            roofpx += 1
        if hit and ob.name.startswith(('tree_', 'plank', 'emblem')):
            for _ in range(40):
                hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, loc - VIEW * 0.002, -VIEW)
                if not hit:
                    break
                if ob.name.startswith(('glass', 'sign')):
                    treeglass += 1
                    break
ROOF_SHARE = 100 * roofpx / n_ ** 2
print('ROOF_SHARE %.2f%%  TREE_OVER_GLASS %d' % (ROOF_SHARE, treeglass))
assert treeglass == 0, "tree or pylon covers glazing or lettering from the camera"
# r3: share of the roof sheet that loses more than half of the (18 degree wide) sun disc
SUNV = (Vector((12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65)) - Vector((0, 0, 0.4))).normalized()
_t1 = SUNV.orthogonal().normalized()
_t2 = SUNV.cross(_t1)
SDIRS = [SUNV] + [(SUNV + math.tan(R(6)) * (math.cos(k * 0.785) * _t1 + math.sin(k * 0.785) * _t2)).normalized() for k in range(8)]
RU, rs_n, rs_dark = Vector((math.cos(ANG), 0, -math.sin(ANG))), 0, 0
for i in range(40):
    for j in range(28):
        p = RC + RN * 0.06 + RU * ((i + 0.5) / 40 - 0.5) * (RL - 2 * INSET) + Vector((0, ((j + 0.5) / 28 - 0.5) * (RY1 - RY0 - 2 * INSET), 0))
        blocked = 0
        for d in SDIRS:
            o = p
            for _ in range(6):
                hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o + d * 0.002, d)
                if not hit or ob.name.split('.')[0] not in ('sheet', 'seam', 'fascia'):
                    break
                o = loc
            blocked += bool(hit)
        rs_n += 1
        rs_dark += blocked > 4
print('ROOF_SHADOW_GEOM %.2f%% of %d roof points' % (100 * rs_dark / rs_n, rs_n))
pts = {
    'wood_lit': (SBX1 - 0.02, HY0, SBZ1 - 0.02), 'wood_shade': (SBX1, (HY0 + HY1) / 2, SBZ0 + 0.12), 'band_lit': (0.68, RY0 - 0.012, zr(0.68) - 0.035),
    'fascia_shade': (RX1, 0.40, zr(RX1) - 0.025), 'green_lit': (-0.50, Y0, 0.655), 'green_shade': (X1, 0.75, 0.20),
    'roof': (0.0, 0.345, zr(0.0) + 0.058), 'roof2': (0.3, 0.025, zr(0.3) + 0.058), 'parasol': (PAR[0], PAR[1] - 0.11, GND + 0.425),
    'parasol2': (PAR[0] + 0.11, PAR[1], GND + 0.425), 'brick_lit': (0.72, -0.98, GND), 'brick2': (-0.1, -0.98, GND),
    'emb_c': (HX, HY0 - 0.01, EMZ), 'wood_head': (SBX0 + 0.02, HY0, SBZ0 + 0.02), 'wood_post': (QX1, (QY0 + QY1) / 2, 0.5), 'band_c': (LX, RY0 - 0.012, zr(LX) - 0.035),
    'leaf': tuple(TT + Vector((0.03, -0.13, 0.12))), 'leaf2': tuple(TT + Vector((0.13, 0.0, 0.14))),
    'trunk': tuple(tpt(0.5) + Vector((0.012, -0.012, 0))), 'wood_side': ((X1 + QX1) / 2, QY0, 0.5), 'int_floor': (0.33, -0.03, G),
    'floor_lit': (-0.26, -1.86, FLOOR_Z), 'floor_right': (2.2, -0.2, FLOOR_Z), 'floor_top': (-2.4, 2.4, FLOOR_Z),
    'floor_bottom': (0.6, -1.8, FLOOR_Z), 'shadow_a': (1.0, 1.3, FLOOR_Z), 'shadow_b': (1.1, 1.25, FLOOR_Z),
    'contact_shade': (1.14, 0.3, FLOOR_Z), 'contact_lit': (-0.3, -1.14, FLOOR_Z),
    'green_lit2': (0.45, Y0, 0.655), 'green_shade2': (X1, 0.25, 0.65), 'wood_pier': (X0 + 0.04, Y0 - 0.05, 0.45),
    'fascia_lit': (-0.83, RY0, zr(-0.83) - 0.025),
}
for i in range(5):
    pts['glassF%d' % i] = (FU0 + (i + 0.5) * PW, Y0, 0.22)
for i in range(3):
    pts['glassS%d' % i] = (X1, SU0 + (i + 0.5) * (SU1 - SU0) / 3, 0.22)
px = {}
for k, p in pts.items():
    v = world_to_camera_view(sc, cam, Vector(p))
    px[k] = [round(v.x * RES), round((1 - v.y) * RES)]
px['_roof_share'] = ROOF_SHARE
def _poly(ps):
    return [[world_to_camera_view(sc, cam, Vector(p)).x * RES, (1 - world_to_camera_view(sc, cam, Vector(p)).y) * RES] for p in ps]
for i in range(5):
    px['paneF%d' % i] = _poly([(FU0 + (i + a_) * PW, Y0, z_) for a_, z_ in ((0, GZ0), (1, GZ0), (1, GZ1), (0, GZ1))])
for i in range(3):
    px['paneS%d' % i] = _poly([(X1, SU0 + (i + a_) * (SU1 - SU0) / 3, z_) for a_, z_ in ((0, GZ0), (1, GZ0), (1, GZ1), (0, GZ1))])
px['roofpoly'] = _poly([tuple(RC + RN * 0.06 + RU * su * (RL / 2 - INSET) + Vector((0, sv * ((RY1 - RY0) / 2 - INSET), 0)))
                        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
px['signpoly'] = _poly([(x_, HY0, z_) for x_, z_ in ((SBX0, SBZ0), (SBX1, SBZ0), (SBX1, SBZ1), (SBX0, SBZ1))])
px['signside'] = _poly([(SBX1, y_, z_) for y_, z_ in ((HY0, SBZ0), (HY1, SBZ0), (HY1, SBZ1), (HY0, SBZ1))])
px['signtop'] = _poly([(x_, y_, SBZ1) for x_, y_ in ((SBX0, HY0), (SBX1, HY0), (SBX1, HY1), (SBX0, HY1))])
px['pierF'] = _poly([(x_, QY0, z_) for x_, z_ in ((QX0, 0.7), (QX1, 0.7), (QX1, SBZ0), (QX0, SBZ0))])
px['pierS'] = _poly([(QX1, y_, z_) for y_, z_ in ((QY0, 0.7), (QY1, 0.7), (QY1, SBZ0), (QY0, SBZ0))])
px['disc'] = _poly([(HX + EMR * math.cos(k_ * 0.19635), HY0, EMZ + EMR * math.sin(k_ * 0.19635)) for k_ in range(32)])
px['wallF'] = _poly([(X0, Y0, 0), (X1, Y0, 0), (X1, Y0, zr(X1) - 0.05), (X0, Y0, zr(X0) - 0.05)])  # includes the lettering band as seen
px['wallS'] = _poly([(X1, Y0, 0), (X1, QY1, 0), (X1, QY1, zr(X1) - 0.17), (X1, Y0, zr(X1) - 0.17)])
px['wallH'] = [RES * (zr(X1) - 0.095) / 3.5 * math.cos(EL)]  # visible wall: ground to the fascia underside
px['streaks'] = [_poly([tuple(v) for v in q]) for q in STREAKS]
px['parapoly'] = _poly([(PAR[0] + 0.2 * math.cos(R(a_)), PAR[1] + 0.2 * math.sin(R(a_)), GND + 0.39) for a_ in (-100, -60)] + [(PAR[0], PAR[1], GND + 0.45)])
px['leafpoly'] = _poly([tuple(TT + Vector((dx_, dx_, dz_))) for dx_, dz_ in ((-0.11, 0.06), (0.11, 0.06), (0.11, 0.24), (-0.11, 0.24))])
px['emb'] = [_poly(e) for e in EMBS]
json.dump(px, open(OUT + '.json', 'w'))
if MODE == 'emblem':  # head-on view of the main sign, to judge the silhouette
    cd.ortho_scale = 2.3 * EMR
    cam.location = (HX, HY0 - 3, EMZ)
    cam.rotation_euler = (R(90), 0, 0)

bpy.ops.render.render(write_still=True)
