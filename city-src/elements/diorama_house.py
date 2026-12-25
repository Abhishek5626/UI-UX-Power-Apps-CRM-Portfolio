# Isometric diorama: one small two-storey house on its own base plate.
# Run: blender -b -P diorama_house.py -- <abs out.png> <samples> [size]
# Also writes <out>.json with pixel positions of named sample points (for measuring).
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler, noise
from bpy_extras.object_utils import world_to_camera_view

random.seed(7)
R = math.radians
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [size]"
OUT, SAMPLES, RES = a[0], int(a[1]) if len(a) > 1 else 64, int(a[2]) if len(a) > 2 else 1200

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
M_GLINT = emit('glint', (1, 1, 1, 1), 4.0)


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

# ---------------------------------------------------------------- house shell
X0, X1, Y0, Y1 = -0.95, 0.25, -0.05, 0.95  # outer walls; front = -Y, visible side = +X
WH, RIDGE, TH = 1.10, 1.50, 0.05
YC = (Y0 + Y1) / 2
bm = bmesh.new()  # walls + gable in one prism, so the real bevel leaves no seam at the eave line
for x in (X0, X1):
    for y, z in ((Y0, 0), (Y1, 0), (Y0, WH), (Y1, WH), (YC, RIDGE)):
        bm.verts.new((x, y, z))
bmesh.ops.convex_hull(bm, input=bm.verts)
bmesh.ops.dissolve_limit(bm, angle_limit=R(1), verts=bm.verts, edges=bm.edges)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
walls = finish('walls', bm, M_PLASTER)
cut(walls, ((X0 + X1) / 2, YC, WH / 2 - 0.05), (X1 - X0 - 2 * TH, Y1 - Y0 - 2 * TH, WH - 0.01))
# warm-painted inner skin (4 mm) so the lit rooms read golden, not cream, through the glass
liner = box(((X0 + X1) / 2, YC, WH / 2 - 0.03), (X1 - X0 - 2 * TH - 0.002, Y1 - Y0 - 2 * TH - 0.002, WH - 0.062), M_INT, name='liner')
cut(liner, ((X0 + X1) / 2, YC, WH / 2 - 0.05), (X1 - X0 - 2 * TH - 0.01, Y1 - Y0 - 2 * TH - 0.01, WH - 0.01))
# wall-space helpers: u along the wall, n outward from the outer face, z up
FRONT = (lambda u, n, z: (u, Y0 - n, z), lambda du, dn, dz: (du, dn, dz))
SIDE = (lambda u, n, z: (X1 + n, u, z), lambda du, dn, dz: (dn, du, dz))


def window(side, u, z, w, h, nv=1, nh=1, sill=True):
    P, S = side
    for t_ in (walls, liner):
        cut(t_, P(u, -TH / 2, z), S(w, 0.2, h))
    t = 0.016
    for s in (-1, 1):
        box(P(u + s * (w / 2 - t / 2), -0.02, z), S(t, 0.03, h), M_WOODD)
        box(P(u, -0.02, z + s * (h / 2 - t / 2)), S(w, 0.03, t), M_WOODD)
    for i in range(1, nv + 1):
        box(P(u - w / 2 + i * w / (nv + 1), -0.02, z), S(t * 0.7, 0.018, h), M_WOODD)
    for i in range(1, nh + 1):
        box(P(u, -0.02, z - h / 2 + i * h / (nh + 1)), S(w, 0.018, t * 0.7), M_WOODD)
    box(P(u, -0.022, z), S(w, 0.004, h), M_GLASS, name='glass')
    if sill:
        bevel_mod(box(P(u, 0.012, z - h / 2 - 0.009), S(w + 0.05, 0.034, 0.018), M_STONE), 0.004, 2)


def shutters(side, u, z, w, h):
    P, S = side
    sw = 0.085
    for s in (-1, 1):
        uu = u + s * (w / 2 + sw / 2 + 0.008)
        box(P(uu, 0.006, z), S(sw, 0.012, h), M_DOOR)
        for i in range(7):  # louvre slats
            box(P(uu, 0.014, z - h / 2 + (i + 0.5) * h / 7), S(sw - 0.016, 0.008, h / 7 * 0.6), M_DOOR,
                rot=(R(-25), 0, 0) if side is FRONT else (0, 0, 0))


window(FRONT, -0.15, 0.27, 0.50, 0.34, nv=2, nh=0)       # large ground-floor window
window(FRONT, -0.65, 0.82, 0.22, 0.26)                   # upper, shuttered
window(FRONT, -0.10, 0.82, 0.22, 0.26)                   # upper, shuttered
shutters(FRONT, -0.65, 0.82, 0.22, 0.26)
shutters(FRONT, -0.10, 0.82, 0.22, 0.26)
window(SIDE, 0.45, 0.245, 0.52, 0.41, nv=2, nh=0, sill=False)  # glass doors onto the deck
window(SIDE, 0.20, 0.82, 0.20, 0.26)
window(SIDE, 0.70, 0.82, 0.20, 0.26)



def curtain(side, u, z, w, h, left):
    """Pleated linen panel just inside the window, covering ~40% of it."""
    P, S = side
    cw, k = w * 0.42, 9
    u0 = u - w / 2 if left else u + w / 2 - cw
    vs = []
    for i in range(k + 1):
        nn = -TH - 0.012 + (0.006 if i % 2 else -0.006)
        vs += [P(u0 + cw * i / k, nn, z - h / 2), P(u0 + cw * i / k, nn, z + h / 2)]
    merged('curtain', [Vector(v) for v in vs], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k)],
           [Matrix()], M_CURT)


def glint(side, u, z, w, h):
    """Diagonal highlight on a big pane. An iso camera looking down makes glass mirror the ground, so a softbox
    in the sky can never show: this card sits on the mirrored view ray and is seen by glossy rays only."""
    P, S = side
    nrm = Vector(P(0, 1, 0)) - Vector(P(0, 0, 0))
    off = (2 * nrm.dot(VIEW) * nrm - VIEW) * 0.03
    z0, z1, bw = z - h / 2 + 0.05, z + h / 2 - 0.015, 0.075
    q = [Vector(P(u - 0.34 * w, 0, z0)), Vector(P(u - 0.34 * w + bw, 0, z0)),
         Vector(P(u + 0.02 * w + bw, 0, z1)), Vector(P(u + 0.02 * w, 0, z1))]
    ob = merged('glint', [v + off for v in q], [(0, 1, 2, 3)], [Matrix()], M_GLINT)
    ob.visible_camera = ob.visible_diffuse = ob.visible_transmission = ob.visible_shadow = False
    ob.visible_volume_scatter = False


curtain(FRONT, -0.65, 0.82, 0.22, 0.26, True)
curtain(FRONT, -0.10, 0.82, 0.22, 0.26, False)
curtain(SIDE, 0.20, 0.82, 0.20, 0.26, True)
curtain(SIDE, 0.70, 0.82, 0.20, 0.26, False)
glint(FRONT, -0.15, 0.27, 0.50, 0.34)
glint(SIDE, 0.45, 0.245, 0.52, 0.41)

# front door
DU = -0.70
P, S = FRONT
for t_ in (walls, liner):
    cut(t_, P(DU, -TH / 2, 0.2), S(0.20, 0.2, 0.42))
box(P(DU, -0.03, 0.2125), S(0.20, 0.02, 0.395), M_DOOR, name='door')
box(P(DU, -0.045, 0.2125), S(0.20, 0.008, 0.395), M_WOODD, name='door_back')  # keeps the door's violet glow out of the room
for zz in (0.115, 0.30):
    box(P(DU, -0.018, zz), S(0.13, 0.008, 0.15), M_DOOR, name='door_panel')
for s in (-1, 1):
    box(P(DU + s * 0.111, -0.004, 0.215), S(0.022, 0.024, 0.43), M_STONE)
box(P(DU, -0.004, 0.441), S(0.244, 0.024, 0.022), M_STONE)
inst(ico_mesh('knob', M_BRASS, 2), P(DU + 0.075, -0.014, 0.2), scale=(0.009,) * 3)
bevel_mod(box(P(DU, 0.07, 0.0125), S(0.34, 0.14, 0.025), M_STEP, name='step'), 0.004, 2)
box(P(DU, 0.075, 0.028), S(0.17, 0.085, 0.006), M_MAT, name='doormat')

# roof (gable is part of the walls prism)
bevel_mod(walls, 0.006, 3)  # after every cut: real soft corners and window reveals


def tile_mesh(r=0.027, ln=0.15, n=8):
    bm = bmesh.new()
    lo = [bm.verts.new((r * math.cos(math.pi * i / n), -ln / 2, r * math.sin(math.pi * i / n))) for i in range(n + 1)]
    hi = [bm.verts.new((0.82 * v.co.x, ln / 2, 0.82 * v.co.z)) for v in lo]
    for i in range(n):
        bm.faces.new((lo[i], hi[i], hi[i + 1], lo[i + 1]))
    bm.faces.new(lo)
    bm.faces.new(hi)
    bm.faces.new((lo[0], lo[n], hi[n], hi[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish('tile', bm, M_TILE, smooth=n)
    me = ob.data
    bpy.data.objects.remove(ob)
    return me


TILE = tile_mesh()


def tiled_slope(x0, x1, top_y, top_z, ang, length, sign, rows):
    """Slab + rows of barrel tiles. sign -1 = runs down toward -Y (front), +1 = toward +Y."""
    n = Vector((0, sign * math.sin(ang), math.cos(ang)))
    d = Vector((0, sign * math.cos(ang), -math.sin(ang)))
    top = Vector(((x0 + x1) / 2, top_y, top_z))
    box(top + d * length / 2 + n * 0.012, (x1 - x0, length, 0.024), M_ROOFB, rot=(-sign * ang, 0, 0), name='roof_slab')
    cols, rl = round((x1 - x0) / 0.06), length / rows
    for r in range(rows):
        for c in range(cols):
            p = Vector((x0 + (c + 0.5) * (x1 - x0) / cols, top_y, top_z)) + d * (r + 0.5) * rl + n * 0.026
            inst(TILE, p, (-sign * (ang - R(4)) + random.uniform(-0.012, 0.012), 0, random.uniform(-0.02, 0.02)),
                 (1, (rl + 0.03) / 0.15, 1), 'tile')


ANG = math.atan2(RIDGE - WH, YC - Y0)
OVER = 0.08
SLEN = (YC - Y0 + OVER) / math.cos(ANG)
for sg in (-1, 1):
    tiled_slope(X0 - 0.07, X1 + 0.07, YC, RIDGE, ANG, SLEN, sg, 6)
k = 0
x = X0 - 0.07 + 0.06
while x < X1 + 0.07:  # ridge caps
    inst(TILE, (x, YC, RIDGE + 0.04), (R(3), 0, R(90)), (1.35, 0.9, 1.35), 'ridge')
    x += 0.118
# chimney (through the back slope, near the ridge)
bevel_mod(box((-0.55, YC + 0.14, 1.50), (0.15, 0.15, 0.36), M_PLASTER, name='chimney'), 0.006, 3)
bevel_mod(box((-0.55, YC + 0.14, 1.69), (0.19, 0.19, 0.03), M_STONE), 0.004, 2)
cyl((-0.55, YC + 0.14, 1.735), 0.035, 0.06, M_TERRA, r2=0.03)
# awning over the door
AW = R(24)
tiled_slope(DU - 0.19, DU + 0.19, Y0, 0.60, AW, 0.23, -1, 2)
for s in (-1, 1):
    box((DU + s * 0.17, Y0 - 0.10, 0.50), (0.02, 0.20, 0.02), M_WOODD, rot=(AW, 0, 0))
    box((DU + s * 0.17, Y0 - 0.006, 0.46), (0.02, 0.012, 0.12), M_WOODD)

# ---------------------------------------------------------------- interior
IX0, IX1, IY0, IY1 = X0 + TH, X1 - TH, Y0 + TH, Y1 - TH
ICX, ICY = (IX0 + IX1) / 2, (IY0 + IY1) / 2
G, U = 0.016, 0.576  # floor tops, ground / upper
for i in range(10):  # floorboards, both storeys
    w = (IY1 - IY0) / 10
    box((ICX, IY0 + (i + 0.5) * w, G / 2), (IX1 - IX0, w - 0.003, G), M_FLOORW)
    box((ICX, IY0 + (i + 0.5) * w, U - 0.008), (IX1 - IX0, w - 0.003, G), M_FLOORW)
box((ICX, ICY, 0.545), (IX1 - IX0, IY1 - IY0, 0.045), M_PLASTER, name='slab')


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


def shelf(cx, yb, z0, w, h, rows):
    d = 0.07
    cy = yb - d / 2
    for s in (-1, 1):
        box((cx + s * w / 2, cy, z0 + h / 2), (0.012, d, h), M_WOOD)
    for i in range(rows + 1):
        zz = z0 + 0.006 + i * (h - 0.012) / rows
        box((cx, cy, zz), (w, d, 0.012), M_WOOD)
        if i < rows:
            x = cx - w / 2 + 0.014
            while x < cx + w / 2 - 0.03:
                bw, bh = random.uniform(0.012, 0.022), random.uniform(0.6, 0.85) * (h / rows - 0.02)
                box((x + bw / 2, cy, zz + 0.006 + bh / 2), (bw, d * 0.7, bh), M_BOOK, name='book')
                x += bw + 0.002


def floor_lamp(cx, cy, z0):
    cyl((cx, cy, z0 + 0.005), 0.03, 0.01, M_BRASS)
    cyl((cx, cy, z0 + 0.14), 0.004, 0.27, M_BRASS, seg=8)
    cyl((cx, cy, z0 + 0.30), 0.045, 0.07, M_SHADE, r2=0.03)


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
ROOM_W, ROOM_COL = 44.0, (1.0, 0.92, 0.18)
GROUND_K = 0.38  # r5: big sliders were clipping
# ground floor: dining set by the front window, sofa + rug by the glass doors, shelf and lamp on the back wall
table(-0.15, 0.22, G, 0.28, 0.16, 0.13)
chair(-0.36, 0.22, G, -1)
chair(0.06, 0.22, G, 1)
box((-0.15, 0.22, G + 0.16), (0.03, 0.03, 0.03), M_TERRA)  # bowl on the table
box((-0.20, 0.60, G + 0.003), (0.50, 0.30, 0.006), M_RUG)
box((-0.20, 0.82, G + 0.05), (0.42, 0.14, 0.07), M_SOFA)
box((-0.20, 0.875, G + 0.11), (0.42, 0.04, 0.12), M_SOFA)
for s in (-1, 1):
    box((-0.20 + s * 0.20, 0.82, G + 0.08), (0.04, 0.14, 0.10), M_SOFA)
shelf(-0.68, IY1, G, 0.30, 0.38, 4)
floor_lamp(0.10, 0.80, G)
room_light((-0.33, 0.50, 0.44), ROOM_W * GROUND_K)  # r5: nudged so side and front big panes get equal light
# upper floor: bed, shelf, pendant
box((-0.30, 0.72, U + 0.04), (0.34, 0.26, 0.05), M_WOOD)
box((-0.30, 0.71, U + 0.08), (0.32, 0.24, 0.04), M_BED)
box((-0.30, 0.86, U + 0.10), (0.34, 0.02, 0.16), M_WOOD)
box((-0.30, 0.80, U + 0.11), (0.14, 0.07, 0.03), M_SHUT)
shelf(-0.70, IY1, U, 0.22, 0.30, 3)
table(0.05, 0.30, U, 0.16, 0.12, 0.11)
cyl((-0.30, 0.40, 1.01), 0.05, 0.05, M_SHADE, r2=0.02)
cyl((-0.30, 0.40, 1.045), 0.003, 0.03, M_BRASS, seg=6)
room_light((-0.30, 0.40, 0.93), ROOM_W * 0.75)
room_light((-0.05, 0.70, 0.92), ROOM_W * 0.6)  # the upper room behind the right-hand side window was dark
shelf(-0.30, 0.24, U, 0.24, 0.13, 1)                       # low bookcase, seen through the front upper window
floor_lamp(-0.73, 0.07, U)                                  # corner lamp behind the left upper window
cyl((0.08, 0.30, U + 0.132), 0.012, 0.03, M_BRASS)          # table lamp by the side windows
cyl((0.08, 0.30, U + 0.167), 0.028, 0.04, M_SHADE, r2=0.018)

# ---------------------------------------------------------------- outside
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


LAWN_T = 0.014
lawn = box((-0.41, -0.57, LAWN_T / 2), (1.24, 0.92, LAWN_T), M_LAWN, name='lawn')
bevel_mod(lawn, 0.006, 2)
# stepping-stone path from the door step to the plate edge
for i, (px, py) in enumerate(((-0.70, -0.30), (-0.66, -0.46), (-0.71, -0.62), (-0.65, -0.78), (-0.69, -0.94))):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.075, radius2=0.075, depth=0.016)
    for v in bm.verts:  # displaced outline: no two stones alike
        k = 1 + 0.10 * noise.noise(Vector((v.co.x * 14, v.co.y * 14, i * 7.3)))
        v.co.x, v.co.y = v.co.x * k, v.co.y * k
    st = finish('stone', bm, M_STEP, (px, py, LAWN_T + 0.007))
    st.scale = (random.uniform(0.95, 1.25), random.uniform(0.75, 0.95), 1)
    st.rotation_euler = (0, 0, random.uniform(0, 3.1))
    bevel_mod(st, 0.005, 3)
planter(-0.15, -0.115, 0.50, 0.10, 0.085)           # under the big front window
planter(-0.88, -0.115, 0.11, 0.10, 0.11)            # left of the door
lantern(-0.50, -0.52, LAWN_T)
# grass blades over the flocked lawn (kept off the stones and lantern)
bm = bmesh.new()
v = [bm.verts.new(q) for q in ((-0.002, 0, 0), (0.002, 0, 0), (0, 0.002, 0.02))]
bm.faces.new(v)
ob = finish('blade', bm, mat('blade', rand=shades(LAWN_HEX, 0.10, 4), rough=0.7, bevel=0.0))
BLADE = ob.data
bpy.data.objects.remove(ob)
MBX, MBY = -0.47, -0.93  # mailbox
STONES = ((-0.70, -0.30), (-0.66, -0.46), (-0.71, -0.62), (-0.65, -0.78), (-0.69, -0.94), (-0.50, -0.52), (-0.70, -0.15),
          (MBX, MBY), (-0.90, -0.86), (-0.80, -0.95))
for _ in range(6000):
    gx, gy = random.uniform(-1.02, 0.20), random.uniform(-1.02, -0.18)
    if min((gx - sx) ** 2 + (gy - sy) ** 2 for sx, sy in STONES) > 0.105 ** 2:
        inst(BLADE, (gx, gy, LAWN_T - 0.001), (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(0, 6.28)),
             (1, 1, random.uniform(0.5, 1.0)), 'blade')

# gravel court + deck on the visible side
GX0, GX1, GY0, GY1 = 0.27, 1.02, 0.0, 1.02
box(((GX0 + GX1) / 2, (GY0 + GY1) / 2, 0.004), (GX1 - GX0, GY1 - GY0, 0.008), M_GRAVB, name='gravel_bed')
PEB = ico_mesh('pebble', M_PEB, 1)
for _ in range(2600):
    s = random.uniform(0.007, 0.013)
    inst(PEB, (random.uniform(GX0 + 0.01, GX1 - 0.01), random.uniform(GY0 + 0.01, GY1 - 0.01), 0.008 + s * 0.3),
         (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3)), (s, s * random.uniform(0.7, 1.1), s * 0.6),
         'pebble')
for i in range(7):  # deck planks
    w = 0.66 / 7
    box((0.445, 0.12 + (i + 0.5) * w, 0.022), (0.37, w - 0.005, 0.03), M_DECK, name='plank')
# bench on the paved front-right corner, facing the camera side
bx, by = 0.80, -0.52
for i in range(3):
    box((bx, by - 0.035 + i * 0.035, 0.09), (0.34, 0.03, 0.012), M_WOOD)
for s in (-1, 1):
    box((bx + s * 0.14, by, 0.047), (0.02, 0.09, 0.076), M_WOODD)
    box((bx + s * 0.14, by + 0.048, 0.13), (0.016, 0.012, 0.10), M_WOODD)
for zz in (0.13, 0.165):
    box((bx, by + 0.056, zz), (0.34, 0.01, 0.026), M_WOOD)
lantern(0.72, 0.10, 0.008)
planter(0.93, 0.36, 0.10, 0.34, 0.09)
box((0.645, -0.55, 0.0015), (0.75, 0.94, 0.003), M_JOINT, name='joints')  # dark joints under the pavers
for i in range(3):  # pavers on the stone corner
    for j in range(4):
        bevel_mod(box((0.27 + (i + 0.5) * 0.25, -1.02 + (j + 0.5) * 0.235, 0.004), (0.242, 0.227, 0.008), M_PAVER,
                      name='paver'), 0.003, 2)
# potted topiary on the bare stone corner
tx, ty = 0.42, -0.84
cyl((tx, ty, 0.05), 0.07, 0.10, M_TERRA, r2=0.085, seg=20)
cyl((tx, ty, 0.098), 0.066, 0.006, M_SOIL, seg=20)
cyl((tx, ty, 0.21), 0.011, 0.24, M_WOODD, seg=8)
plant((tx, ty, 0.30), 0.14, 5000, m=M_TOPI)


# hero tree: blossom tree in the gravel court, one wide soft canopy that reaches over the roof edge; no petal or limb
# may cover glazing from the camera
GLZ = ((0.19, 0.71, 0.04, 0.45), (0.10, 0.30, 0.69, 0.95), (0.60, 0.80, 0.69, 0.95))  # +X wall glass: y0, y1, z0, z1


def clear(p, m):
    """True if p is outside the house and does not project onto +X wall glass (grown by m) along the view ray."""
    if p.x <= 0.36:
        return False
    yw, zw = p.y + p.x - 0.25, p.z - 0.991 * (p.x - 0.25)
    return not any(y0 - m < yw < y1 + m and z0 - m < zw < z1 + m for y0, y1, z0, z1 in GLZ)


def hero_tree(bx, by, NP=520000):
    rng = random.Random(11)
    B = Vector((bx, by, 0.008))
    trunk = []
    for i in range(12):  # gentle S, about 2 degrees of lean, flared at the foot
        t = i / 11
        trunk.append((B + Vector((0.03 * math.sin(t * 2.6) - 0.03 * t, 0.025 * math.sin(t * 3.3 + 0.5) - 0.012 + 0.03 * t, 0.62 * t)),
                      0.034 + 0.016 * (1 - t) + 0.05 * math.exp(-9 * t)))
    sp = [trunk]
    for k in range(5):  # flared roots running into the gravel
        an = k * 1.257 + rng.uniform(-0.3, 0.3)
        c, sn = 1.3 * math.cos(an), 1.3 * math.sin(an)
        sp.append([(B + Vector((0, 0, 0.07)), 0.045), (B + Vector((0.04 * c, 0.04 * sn, 0.035)), 0.028),
                   (B + Vector((0.075 * c, 0.075 * sn, 0.008)), 0.015), (B + Vector((0.1 * c, 0.1 * sn, -0.004)), 0.006)])
    F = trunk[-1][0]
    F2 = F + Vector((-0.02, 0.02, 0.38))

    def limb(p0, p1, r0, r1, sag):
        pts = []
        for i in range(8):
            t = i / 7
            j = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.014 * math.sin(math.pi * t)
            p = p0.lerp(p1, t) + Vector((0, 0, sag * math.sin(math.pi * t))) + j
            if not clear(p, 0.04):  # stop before the limb would cross a window; the canopy hides the end
                break
            pts.append((p, r0 + (r1 - r0) * t))
        return pts

    sp.append(limb(F, F2, 0.034, 0.016, 0.0))
    # 10 overlapping clusters (world centre, radius): one umbrella canopy, lifted where it passes the upper windows
    K = [((0.72, 0.60, 1.12), 0.27), ((1.01, 0.89, 0.98), 0.26), ((0.56, 0.88, 1.12), 0.24), ((0.96, 0.50, 0.92), 0.23),
         ((0.50, 0.36, 1.28), 0.22), ((0.43, 0.08, 1.30), 0.19), ((0.90, 0.36, 0.98), 0.22), ((0.86, 0.76, 1.20), 0.22),
         ((0.78, 0.94, 0.98), 0.19), ((0.76, 0.72, 1.06), 0.20)]
    K = [(Vector(c), r) for c, r in K]
    sr2 = sum(r * r for _, r in K)
    xf, sx, sy = [], [], []
    for c, r in K:
        main = limb(F.lerp(F2, min(1, max(0, (c.z - 0.9) / 0.3))), c - Vector((0, 0, r * 0.2)), 0.022, 0.008, 0.04)
        if len(main) > 1:
            sp.append(main)
        for i in range(8):
            an, k = rng.uniform(0, 6.28), r * rng.uniform(0.2, 0.8) * (i > 0)  # first pad fills the centre
            o = Vector((k * math.cos(an), k * math.sin(an), rng.uniform(-0.3, 0.35) * r))
            bc, br = c + o, r * rng.uniform(0.5, 0.75)
            if len(main) > 1:  # twig ends inside the pad: no bare spikes
                tw = limb(main[min(len(main) - 1, rng.randint(3, 6))][0], bc + o.normalized() * br * 0.55, 0.007, 0.0028, 0.02)
                if len(tw) > 1:
                    sp.append(tw)
            for _ in range(int(NP * r * r / sr2 / 8)):
                q = Vector((rng.gauss(0, br * 0.45), rng.gauss(0, br * 0.45), rng.gauss(0, br * 0.22)))
                p = bc + q
                # ragged margin round the glass so the cut edge is not a straight line; noise carves a few gaps
                if (q.length < br * 1.15 and p.x < 1.19 and p.y < 1.19 and noise.noise(p * 4) > -0.5
                        and clear(p, 0.05 + 0.05 * abs(noise.noise(p * 7)))):
                    xf.append(Matrix.Translation(p) @ rand_rot(rng) @ Matrix.Scale(rng.uniform(0.42, 0.62), 4))  # 2-3 px
                    sx.append(242.5 * (p.x + p.y))
                    sy.append(343 * (0.406 * (p.y - p.x) + 0.819 * p.z))
    sx.sort()
    sy.sort()
    n = len(sx)
    print('CROWN petals %d  width px@1200 (p0.5-p99.5) %.0f  height %.0f  top-to-base %.0f' % (
        n, sx[int(n * .995)] - sx[int(n * .005)], sy[int(n * .995)] - sy[int(n * .005)],
        sy[int(n * .995)] - 343 * 0.406 * (by - bx)))
    tube('tree_wood', sp, M_BARK)
    merged('blossom', PETAL[0], PETAL[1], xf, M_BLOSSOM)
    xf = []
    while len(xf) < 160:  # a few fallen petals on the gravel
        x, y = bx + rng.gauss(-0.05, 0.16), by + rng.gauss(-0.05, 0.14)
        if GX0 + 0.02 < x < GX1 - 0.02 and GY0 + 0.3 < y < 1.0:
            xf.append(Matrix.Translation((x, y, 0.019)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(0.7, 4))
    merged('petals', PETAL[0], PETAL[1], xf, M_BLOSSOM)
    return [c for c, _ in K], trunk[6][0]


TREE_C, TRUNK_P = hero_tree(0.74, 0.58)


def rock(x, y, s, seed):
    rr = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    o = Vector((seed * 3.1, 0, 0))
    for v in bm.verts:
        v.co *= 1 + 0.28 * noise.noise(v.co * 1.3 + o) + 0.09 * noise.noise(v.co * 4 + o)
    sx, sy, sz = s * rr.uniform(0.9, 1.3), s * rr.uniform(0.7, 1.0), s * rr.uniform(0.55, 0.8)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    lo = min(v.co.z for v in bm.verts)
    finish('rock', bm, M_ROCK, (x, y, -lo), (0, 0, rr.uniform(0, 6.28)), smooth=10 ** 6)


for i, (x, y, sz) in enumerate(((0.50, -0.60, 0.055), (0.56, -0.68, 0.032), (0.46, -0.68, 0.022),   # by the tree bed
                                (-0.90, -0.86, 0.065), (-0.80, -0.95, 0.036))):                     # lawn corner
    rock(x, y, sz, i + 1)


def pot(x, y, r, h, n, flowers=0):
    cyl((x, y, h / 2), r * 0.8, h, M_TERRA, r2=r, seg=24)
    cyl((x, y, h + 0.004), r * 1.08, 0.008, M_TERRA, seg=24)
    cyl((x, y, h + 0.006), r * 0.92, 0.006, M_SOIL, seg=24)
    plant((x, y, h), r * 1.15, n, flowers=flowers)


pot(0.37, -0.17, 0.045, 0.07, 1300)
pot(0.48, -0.15, 0.034, 0.05, 1200, flowers=70)   # lavender blooms, echoing the door
pot(0.41, -0.29, 0.052, 0.06, 1500, flowers=40)
pot(0.93, -0.84, 0.05, 0.07, 1500)              # two pots by the bench on the paved corner
pot(0.80, -0.90, 0.036, 0.05, 1200, flowers=50)

# watering can beside the pots
wx, wy = 0.50, -0.37
cyl((wx, wy, 0.008 + 0.035), 0.034, 0.07, M_CAN, seg=24, r2=0.03)
tube('can_parts', [
    [(Vector((wx - 0.025, wy - 0.01, 0.03)), 0.008), (Vector((wx - 0.07, wy - 0.03, 0.075)), 0.006),
     (Vector((wx - 0.085, wy - 0.037, 0.09)), 0.011)],                                             # spout + rose
    [(Vector((wx + 0.02, wy + 0.01, 0.075)), 0.004), (Vector((wx + 0.055, wy + 0.025, 0.085)), 0.004),
     (Vector((wx + 0.065, wy + 0.03, 0.05)), 0.004), (Vector((wx + 0.03, wy + 0.014, 0.022)), 0.004)],  # handle
], M_CAN)

# mailbox by the end of the path (plain: no number, no text)
box((MBX, MBY, LAWN_T + 0.10), (0.022, 0.022, 0.20), M_WOODD, name='mail_post')
bevel_mod(box((MBX, MBY, LAWN_T + 0.222), (0.07, 0.12, 0.045), M_MAIL, name='mailbox'), 0.004, 2)
cyl((MBX, MBY, LAWN_T + 0.244), 0.035, 0.12, M_MAIL, seg=24, rot=(R(90), 0, 0), name='mailbox_top')
box((MBX + 0.038, MBY - 0.02, LAWN_T + 0.262), (0.004, 0.034, 0.02), M_DOOR, name='mail_flag')
box((MBX + 0.038, MBY - 0.004, LAWN_T + 0.245), (0.004, 0.006, 0.05), M_DOOR, name='mail_flag')


# wall vine up the near corner of the front wall, spreading under the eave
def vine():
    rng = random.Random(5)
    stems, xf = [], []
    for k in range(6):
        u, z, pts = rng.uniform(0.15, 0.23), 0.0, []
        while z < 1.07:
            top = z > 0.97
            u += rng.uniform(-0.05, 0.012) if top else rng.uniform(-0.012, 0.012)
            u = min(0.243, max(-0.30 if top else 0.128, u))
            z += rng.uniform(0.002, 0.008) if top else rng.uniform(0.012, 0.024)
            pts.append((Vector((u, Y0 - 0.004, z)), 0.0028))
            for _ in range(12):
                d = Vector((rng.uniform(-0.8, 0.8), -0.55, rng.uniform(-0.9, -0.3))).normalized()
                p = Vector((u + rng.uniform(-0.02, 0.02), Y0 - 0.005 - rng.uniform(0, 0.012), z + rng.uniform(-0.012, 0.012)))
                p.x = min(0.246, p.x)
                p.z = max(0.04, p.z)  # drooping leaf tips stay above the plate
                xf.append(Matrix.Translation(p) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4()
                          @ Matrix.Rotation(rng.uniform(-0.6, 0.6), 4, 'Y') @ Matrix.Scale(rng.uniform(0.4, 0.75), 4))
            if top and u <= -0.29:
                break
        stems.append(pts)
    tube('vine_stems', stems, M_WOODD)
    merged('vine', LEAF[0], LEAF[1], xf, M_IVY)


vine()

# ---------------------------------------------------------------- light + world
WORLD, SUN, FILL, SPILL = 0.13, 7.3, 1.3, 1.0
DECK_K = 0.1  # r5: deck by the slider was bleached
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
light('SUN', (1.5, -1.5, 7.5), FILL, (1.0, 0.94, 0.86), R(60))  # warm-neutral: keeps the shadow on the cool backdrop from going blue
# warm spill just outside the glass doors (deck and gravel); the front one stays faint, it browned the lawn
# low and aimed down by the sill, so the pool is strongest within ~0.12 of the glass and fades across the deck
light('AREA', (X1 + 0.04, 0.45, 0.30), SPILL * DECK_K, (1.0, 0.55, 0.25), 0.3, target=(0.36, 0.45, 0.0), k=3000, spread=R(110))
light('AREA', (-0.15, Y0 - 0.05, 0.46), SPILL * 0.6, (1.0, 0.55, 0.25), 0.3, target=(-0.15, Y0 - 0.14, 0.0), k=3000, spread=R(110))

# ---------------------------------------------------------------- camera (orthographic, isometric-style)
cd = bpy.data.cameras.new('cam')
cd.type, cd.ortho_scale, cd.clip_end = 'ORTHO', 3.5, 100
cam = bpy.data.objects.new('cam', cd)
tgt = Vector((0, 0, 0.5))
cam.location = tgt + VIEW * 14
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(cam)
sc.camera = cam

# ---------------------------------------------------------------- self-check + sample points
bpy.context.view_layer.update()
low = [o.name for o in sc.objects if o.type == 'MESH' and o.name not in ('floor', 'plinth', 'plate') and not o.hide_render
       and not o.name.startswith('pebble')  # pebbles are bedded into the gravel slab on purpose
       and min((o.matrix_world @ Vector(c)).z for c in o.bound_box) < -0.001]
assert not low, "parts sunk below the plate top: %s" % low[:5]
pts = {
    'wall_lit': (-0.38, Y0, 0.56), 'wall_shade': (X1, 0.86, 0.22), 'win_front_big': (-0.15, Y0, 0.30),
    'win_side_big': (X1, 0.45, 0.27), 'win_up_front': (-0.595, Y0, 0.885), 'win_up_front2': (-0.155, Y0, 0.885),
    'door': (DU, Y0 + 0.014, 0.115), 'shutter': (-0.4895, Y0 - 0.02, 0.82), 'roof': (-0.35, YC - 0.25, RIDGE - 0.2),
    'deck_spill': (0.45, 0.45, 0.037), 'lawn_spill': (-0.15, -0.30, LAWN_T), 'lawn_far': (-0.25, -0.45, LAWN_T),
    'paver': (0.52, -0.9, 0.008), 'plate': (0.0, -1.065, 0), 'floor_lit': (-0.26, -1.86, FLOOR_Z),
    'floor_left': (-1.9, -0.3, FLOOR_Z), 'floor_top': (-2.4, 2.4, FLOOR_Z), 'floor_bottom': (0.6, -1.8, FLOOR_Z),
    'floor_right': (2.2, -0.2, FLOOR_Z), 'shadow_a': (1.0, 1.3, FLOOR_Z), 'shadow_b': (1.1, 1.25, FLOOR_Z),
    'contact_shade': (1.14, 0.3, FLOOR_Z), 'contact_lit': (-0.3, -1.14, FLOOR_Z), 'blossom': tuple(TREE_C[0]), 'trunk': tuple(TRUNK_P),
    'blossom2': tuple(TREE_C[1]), 'wall_shade2': (X1, 0.45, 0.57), 'gravel_near': (0.66, 0.52, 0.02),
    'gravel_far': (0.60, 0.88, 0.02), 'grass2': (-0.1, -0.8, LAWN_T), 'topiary': (tx, ty, 0.38),
    'wall_lit3': (-0.05, Y0, 0.565), 'win_front_glow': (-0.30, Y0, 0.34), 'win_side_glow': (X1, 0.26, 0.30), 'gravel_sun': (0.85, 0.07, 0.02),
    'win_up_side2': (X1, 0.655, 0.83), 'deck_near': (0.31, 0.45, 0.037), 'deck_far': (0.58, 0.45, 0.037),
    'hedge': (-0.15, -0.17, 0.13), 'ivy': (0.19, Y0 - 0.012, 0.60), 'win_front_mid': (-0.15, Y0, 0.27), 'win_side_mid': (X1, 0.45, 0.245),
    'pen0': (1.633, 0.693, FLOOR_Z), 'pen1': (1.19, 1.168, FLOOR_Z),  # across the house shadow edge, lit -> shade
}
px = {}
for k, p in pts.items():
    v = world_to_camera_view(sc, cam, Vector(p))
    px[k] = [round(v.x * RES), round((1 - v.y) * RES)]
json.dump(px, open(OUT + '.json', 'w'))

bpy.ops.render.render(write_still=True)
