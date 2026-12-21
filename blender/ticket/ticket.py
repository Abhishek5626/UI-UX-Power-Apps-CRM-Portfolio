"""
Golden ticket, built for real (user, 20 Dec): a die-cut card with thickness, scalloped edges, a stub with a
perforation, foil lettering and frame raised off the face, lit by a studio HDRI. Quick low-res Eevee tests of
several finishes for the user to mark; the picked one gets baked for the site.
Run: blender -b -t 4 -P ticket.py -- <outdir> [variant letters]
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), 'renders')
ONLY = argv[1] if len(argv) > 1 else None
os.makedirs(OUT, exist_ok=True)
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts') + '/'
EXPORT = ONLY == 'export'

W, H, T = 2.72, 4.28, 0.022  # the site's 7:11 card
STUB = -H / 2 + 0.92  # the perforation line, from the bottom

# ---------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'  # real reflections of the cards; Eevee only mirrors what the camera sees
sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 4
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            prefs.compute_device_type = kind; prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices: d.use = d.type == kind
                sc.cycles.device = 'GPU'; print('GPU', kind, flush=True); break
        except Exception: pass
except Exception: pass
try:
    sc.eevee.use_raytracing = True
    sc.eevee.ray_tracing_options.resolution_scale = '1'
except Exception:
    pass
sc.eevee.taa_render_samples = 48
sc.render.resolution_x, sc.render.resolution_y = 720, 900
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

# World: the studio HDRI lights and reflects; the camera sees a dark warm stage, like the site's.
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear()
env = nt.nodes.new('ShaderNodeTexEnvironment')
studio = [p for p in [os.path.join(os.path.dirname(bpy.app.binary_path), v, 'datafiles/studiolights/world/studio.exr') for v in os.listdir(os.path.dirname(bpy.app.binary_path))] if os.path.exists(p)][0]
env.image = bpy.data.images.load(studio)
mapping = nt.nodes.new('ShaderNodeMapping'); coord = nt.nodes.new('ShaderNodeTexCoord')
mapping.inputs['Rotation'].default_value = (0, 0, math.radians(40))
nt.links.new(coord.outputs['Generated'], mapping.inputs['Vector']); nt.links.new(mapping.outputs['Vector'], env.inputs['Vector'])
bg_light = nt.nodes.new('ShaderNodeBackground'); bg_light.inputs['Strength'].default_value = 1.6
nt.links.new(env.outputs['Color'], bg_light.inputs['Color'])
bg_cam = nt.nodes.new('ShaderNodeBackground'); bg_cam.inputs['Color'].default_value = (0.012, 0.009, 0.007, 1)
lp = nt.nodes.new('ShaderNodeLightPath'); mix = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
nt.links.new(bg_light.outputs['Background'], mix.inputs[1]); nt.links.new(bg_cam.outputs['Background'], mix.inputs[2])
outn = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(mix.outputs['Shader'], outn.inputs['Surface'])

def light(name, kind, loc, rot, energy, size, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == 'AREA': d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(o)
light('key', 'AREA', (-3.2, -2.5, 5), (35, -30, -20), 420, 3.0, (1, 0.93, 0.82))
light('rim', 'AREA', (3.5, 3, 2.5), (-60, 45, 0), 260, 2.0, (1, 0.85, 0.65))
light('fill', 'AREA', (0, -6, 1), (85, 0, 0), 60, 6.0, (0.85, 0.88, 1))

# Reflection cards, as in product shots: big soft white panels the gold mirrors, unseen by the camera.
def card_light(name, loc, rot, size, strength, color=(1, 0.96, 0.9)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1)
    m = bpy.data.materials.new(name); m.use_nodes = True; nn = m.node_tree.nodes
    nn.remove(nn['Principled BSDF']); e = nn.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*color, 1); e.inputs['Strength'].default_value = strength
    # a soft falloff to the panel's edges, like a diffused softbox
    tc = nn.new('ShaderNodeTexCoord'); g = nn.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
    mp = nn.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (0, 0, 0)
    ll = m.node_tree.links; ll.new(tc.outputs['Object'], mp.inputs['Vector']); ll.new(mp.outputs['Vector'], g.inputs['Vector'])
    ramp = nn.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.6
    ll.new(g.outputs['Fac'], ramp.inputs['Fac']); mul = nn.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = strength
    ll.new(ramp.outputs['Color'], mul.inputs[0]); ll.new(mul.outputs['Value'], e.inputs['Strength'])
    ll.new(e.outputs['Emission'], nn['Material Output'].inputs['Surface'])
    o.data.materials.append(m); o.visible_camera = False; o.visible_shadow = False
card_light('soft-top', (-1.5, -7, 6.5), (55, 0, -12), (9, 5), 6)
card_light('strip-right', (6, -5, 0.5), (90, 0, 55), (1.6, 10), 9)
card_light('strip-left', (-6.5, -4, -1), (90, 0, -60), (1.2, 9), 4, (1, 0.9, 0.78))
card_light('floor-bounce', (0, -6, -6), (-40, 0, 0), (10, 5), 2.5, (1, 0.85, 0.65))

cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 100
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -15.5, 0.2); cam.rotation_euler = (math.radians(90.7), 0, 0)
cam_d.dof.use_dof = True; cam_d.dof.focus_distance = 15.5; cam_d.dof.aperture_fstop = 4

root = bpy.data.objects.new('ticket', None); sc.collection.objects.link(root)
root.rotation_euler = (math.radians(90 - 14), math.radians(-9), math.radians(16))  # stands up, tipped to the light

def link(o):
    sc.collection.objects.link(o); o.parent = root; return o

# ---------- the die-cut card: rounded corners, scallops down both long sides, deeper notches at the stub
def outline():
    pts = []
    r = 0.12  # corner radius
    sc_r, pitch = 0.055, 0.19
    def side(x, y0, y1, inward):  # scallops along a vertical edge from y0 to y1
        n = int(abs(y1 - y0) / pitch)
        step = (y1 - y0) / n
        out = []
        for i in range(n):
            ya = y0 + step * i
            for k in range(9):
                t = k / 8
                yy = ya + step * t
                notch = sc_r * math.sin(math.pi * t) if 0.15 < t < 0.85 else 0
                out.append((x + inward * (sc_r * math.sin(math.pi * min(1, max(0, (t - 0.15) / 0.7)))), yy))
        return out
    def wave(xa, xb, y):  # the deckled top and bottom: soft waves, slightly irregular, like the Adidas ticket
        n = 120
        return [(xa + (xb - xa) * k / n, y + (-1 if y > 0 else 1) * 0.012 * (1 - math.cos(2 * math.pi * k / n * 13 + 0.6 * math.sin(k * 0.37)))) for k in range(1, n)]
    def corner(cx, cy, a0):
        return [(cx + r * math.cos(math.radians(a0 + 90 * k / 6)), cy + r * math.sin(math.radians(a0 + 90 * k / 6))) for k in range(7)]
    x0, x1, y0, y1 = -W / 2, W / 2, -H / 2, H / 2
    pts += corner(x1 - r, y0 + r, -90)
    pts += side(x1, y0 + r, STUB - 0.09, -1)
    pts += [(x1 - 0.09 * math.sin(math.pi * k / 10), STUB - 0.09 + 0.18 * k / 10) for k in range(11)]  # the stub notch
    pts += side(x1, STUB + 0.09, y1 - r, -1)
    pts += corner(x1 - r, y1 - r, 0)
    pts += wave(x1 - r, x0 + r, y1)
    pts += corner(x0 + r, y1 - r, 90)
    pts += side(x0, y1 - r, STUB + 0.09, 1)
    pts += [(x0 + 0.09 * math.sin(math.pi * k / 10), STUB + 0.09 - 0.18 * k / 10) for k in range(11)]
    pts += side(x0, STUB - 0.09, y0 + r, 1)
    pts += corner(x0 + r, y0 + r, 180)
    pts += wave(x0 + r, x1 - r, y0)
    clean = [pts[0]]
    for p in pts[1:]:
        if (Vector(p) - Vector(clean[-1])).length > 1e-4: clean.append(p)
    return clean

def card_mesh():
    me = bpy.data.meshes.new('card'); bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in outline()]
    f = bm.faces.new(vs)
    bmesh.ops.triangle_fill(bm, edges=f.edges[:], use_beauty=True) if False else None
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z -= T
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('card', me))
    bev = o.modifiers.new('bevel', 'BEVEL'); bev.width = 0.006; bev.segments = 2 if EXPORT else 3; bev.limit_method = 'ANGLE'
    o.modifiers.new('tri', 'TRIANGULATE')
    return o

# ---------- raised foil: text, a double frame, the flower emblem, the perforation
def text(body, size, y, font, extrude=0.004, spacing=1.0, name='t'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.font = bpy.data.fonts.load(FONT_DIR + font, check_existing=True)
    cu.extrude = extrude; cu.bevel_depth = extrude * 0.6; cu.bevel_resolution = 1 if EXPORT else 2; cu.space_character = spacing
    if EXPORT: cu.resolution_u = 5
    o = link(bpy.data.objects.new(name, cu)); o.location = (0, y, extrude * 0.5 + 0.0015); return o

def rrect_curve(w, h, r, depth, name, z=0.002):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.bevel_depth = depth; cu.bevel_resolution = 1 if EXPORT else 3
    sp = cu.splines.new('POLY'); pts = []
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * k / 8)), cy + r * math.sin(math.radians(a0 + 90 * k / 8))) for k in range(9)]
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts): p.co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    o = link(bpy.data.objects.new(name, cu)); o.location.z = z; return o

def flower(radius, y, depth, name='emblem'):
    # Domed like his head (a puffy pressed medallion), so it catches the light instead of mirroring the dark.
    me = bpy.data.meshes.new(name); bm = bmesh.new(); n, rings = (96, 10) if EXPORT else (160, 14)
    top = bm.verts.new((0, 0, depth))
    edge = lambda a: radius * (0.86 + 0.14 * abs(math.cos(4 * a)) ** 0.6)
    grid = []
    for k in range(1, rings + 1):
        t = k / rings
        z = depth * math.sqrt(max(0.0, 1 - t ** 2.4))
        grid.append([bm.verts.new((edge(2 * math.pi * i / n) * t * math.cos(2 * math.pi * i / n), edge(2 * math.pi * i / n) * t * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
    for i in range(n): bm.faces.new((top, grid[0][i], grid[0][(i + 1) % n]))
    for k in range(rings - 1):
        for i in range(n): bm.faces.new((grid[k][i], grid[k + 1][i], grid[k + 1][(i + 1) % n], grid[k][(i + 1) % n]))
    bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); o.location = (0, y, 0.001); return o

def flower_flat(radius, y, depth, name='emblem'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth; cu.bevel_depth = depth * 0.8; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); n = 160
    sp.points.add(n - 1)
    for i, p in enumerate(sp.points):
        a = 2 * math.pi * i / n; rr = radius * (0.86 + 0.14 * abs(math.cos(4 * a)) ** 0.6)
        p.co = (rr * math.cos(a), rr * math.sin(a), 0, 1)
    sp.use_cyclic_u = True
    o = link(bpy.data.objects.new(name, cu)); o.location = (0, y, depth + 0.002); return o

def perforation():
    me = bpy.data.meshes.new('perf'); bm = bmesh.new()
    n = 30
    for i in range(n):
        x = -W / 2 + 0.2 + (W - 0.4) * i / (n - 1)
        bmesh.ops.create_circle(bm, cap_ends=True, radius=0.018, segments=10, matrix=__import__('mathutils').Matrix.Translation((x, STUB, 0.0008)))
    bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new('perf', me))

# ---------- materials
def principled(name, base, metallic=0.0, rough=0.5, aniso=0.0, coat=0.0, film=0.0, bump=None, bump_scale=8.0, bump_str=0.08):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Metallic'].default_value = metallic; b.inputs['Roughness'].default_value = rough
    if aniso: b.inputs['Anisotropic'].default_value = aniso
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.08
    if film and 'Thin Film Thickness' in b.inputs: b.inputs['Thin Film Thickness'].default_value = film; b.inputs['Thin Film IOR'].default_value = 1.45
    if bump:
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'], mp.inputs['Vector'])
        if bump == 'brushed': mp.inputs['Scale'].default_value = (bump_scale * 0.02, bump_scale * 4, 1)
        else: mp.inputs['Scale'].default_value = (bump_scale, bump_scale, bump_scale)
        if bump == 'hammered':
            tx = n.new('ShaderNodeTexVoronoi'); tx.feature = 'SMOOTH_F1'; out = tx.outputs['Distance']
        else:
            tx = n.new('ShaderNodeTexNoise'); tx.inputs['Detail'].default_value = 12; tx.inputs['Roughness'].default_value = 0.6; out = tx.outputs['Fac']
        l.new(mp.outputs['Vector'], tx.inputs['Vector'])
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump_str
        l.new(out, bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
        # a touch of roughness variation, so the gold isn't a flat mirror
        mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.75; mr.inputs['To Max'].default_value = rough * 1.3
        l.new(out, mr.inputs['Value']); l.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m

GOLD = (1.0, 0.72, 0.32)
VARIANTS = {
    'A': ('Polished gold', dict(face=principled('A', GOLD, 1, 0.16, bump='noise', bump_scale=40, bump_str=0.03)), 'same'),
    'B': ('Brushed gold', dict(face=principled('B', GOLD, 1, 0.28, aniso=0.85, bump='brushed', bump_scale=30, bump_str=0.05)), 'same'),
    'C': ('Champagne satin', dict(face=principled('C', (0.93, 0.78, 0.56), 1, 0.34, bump='noise', bump_scale=60, bump_str=0.02)), 'polish'),
    'D': ('Rose gold', dict(face=principled('D', (0.98, 0.62, 0.5), 1, 0.22, bump='noise', bump_scale=40, bump_str=0.03)), 'polish'),
    'E': ('Black card, gold foil', dict(face=principled('E', (0.0015, 0.0014, 0.0016), 0, 0.45, coat=0.5, bump='noise', bump_scale=90, bump_str=0.08)), 'gold'),
    'F': ('Cream paper, gold foil', dict(face=principled('F', (0.86, 0.8, 0.69), 0, 0.7, bump='noise', bump_scale=110, bump_str=0.18)), 'gold'),
    'G': ('Iridescent gold', dict(face=principled('G', GOLD, 1, 0.14, film=520, bump='noise', bump_scale=40, bump_str=0.03)), 'same'),
    'H': ('Hammered gold', dict(face=principled('H', GOLD, 1, 0.2, bump='hammered', bump_scale=9, bump_str=0.25)), 'polish'),
}
FOIL = principled('foil', GOLD, 1, 0.22, bump='noise', bump_scale=60, bump_str=0.02)
POLISH = principled('polish', (1.0, 0.8, 0.45), 1, 0.07)
SATIN = principled('satin', (1.0, 0.78, 0.42), 1, 0.3, bump='noise', bump_scale=120, bump_str=0.02)
INK = principled('ink', (0.35, 0.2, 0.05), 1, 0.4)

# ---------- build once, swap materials per variant
card = card_mesh()
raised = [
    rrect_curve(W - 0.36, H - 0.36, 0.1, 0.009, 'frame'),
    rrect_curve(W - 0.5, H - 0.5, 0.06, 0.004, 'frame2'),
    text('ADMIT  ONE', 0.17, H / 2 - 0.55, 'Inter-SemiBold.ttf', spacing=1.5, name='admit'),
    flower(0.4, 0.86, 0.09),
    text('Golden', 0.62, 0.1, 'InterDisplay-Bold.ttf', extrude=0.007, name='golden'),
    text('Ticket', 0.62, -0.43, 'InterDisplay-Bold.ttf', extrude=0.007, name='ticketword'),
    text('For you, for making it this far.', 0.15, -0.86, 'Inter-SemiBold.ttf', name='sub'),
    text('WITH  THANKS', 0.16, STUB - 0.33, 'Inter-SemiBold.ttf', spacing=1.4, name='stub1'),
    text('GOOD FOR ONE PERSONAL REPLY', 0.11, STUB - 0.58, 'Inter-Medium.ttf', spacing=1.2, name='stub2'),
]
perf = perforation()

def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m)

if EXPORT:
    # The site's copy: the card and its relief as two meshes (materials are set in three.js), the stub's first line
    # left blank for the live visitor number; then the light, captured all round from where the ticket stands.
    out_dir = argv[2]
    stub1 = next(o for o in raised if o.name == 'stub1'); raised = [o for o in raised if o is not stub1]; bpy.data.objects.remove(stub1)
    root.rotation_euler = (0, 0, 0)
    deps = bpy.context.evaluated_depsgraph_get()
    def baked(objs, name):
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        for o in objs:
            m = bpy.data.meshes.new_from_object(o.evaluated_get(deps))
            m.transform(o.matrix_basis); bm.from_mesh(m)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bm.to_mesh(me); bm.free()
        for f in me.polygons: f.use_smooth = False
        ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob
    # Since the Adidas-style rework the print is a texture, so only the die-cut card goes out.
    c = baked([card], 'card'); rel = em = c
    for o in (card, perf, *raised): o.hide_render = True
    bpy.ops.object.select_all(action='DESELECT')
    c.select_set(True)
    bpy.context.view_layer.objects.active = c
    bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, 'ticket.glb'), use_selection=True, export_format='GLB',
        export_materials='NONE', export_texcoords=False, export_yup=True, export_apply=True,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=8, export_draco_position_quantization=13, export_draco_normal_quantization=9)
    # The light: a 360 view from the ticket (HDRI plus the reflection cards), as the browser's environment.
    for o in sc.objects:
        if o.name.startswith(('soft-', 'strip-', 'floor-')): o.visible_camera = True
    mix.inputs['Fac'].default_value = 0; nt.links.remove(mix.inputs['Fac'].links[0])
    c.hide_render = True
    cam_d.type = 'PANO'; cam_d.panorama_type = 'EQUIRECTANGULAR'; cam_d.dof.use_dof = False
    cam.location = (0, 0, 0); cam.rotation_euler = (math.radians(90), 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 768, 384; sc.cycles.samples = 128
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'HDR'
    sc.render.filepath = os.path.join(out_dir, 'ticket-light.hdr')
    bpy.ops.render.render(write_still=True)
    print('EXPORTED', flush=True)
    raise SystemExit

def adidas_mat():
    # Gold foil with the print in dark ink (one mask), crinkled by a normal map; the same two textures as the site.
    m = bpy.data.materials.new('I'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    out = n['Material Output']; n.remove(n['Principled BSDF'])
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / W, 1 / H, 1); mp.inputs['Location'].default_value = (0.5, 0.5, 0)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    tex = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
    def img(name):
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(tex, name)); t.image.colorspace_settings.name = 'Non-Color'
        t.extension = 'CLIP'; l.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    prn = img('ticket-print-sample.png'); foil = img('ticket-foil.jpg')
    nm = n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.22; l.new(foil.outputs['Color'], nm.inputs['Color'])
    gold = n.new('ShaderNodeBsdfPrincipled'); gold.inputs['Base Color'].default_value = (0.95, 0.5, 0.12, 1); gold.inputs['Metallic'].default_value = 1; gold.inputs['Roughness'].default_value = 0.24
    l.new(nm.outputs['Normal'], gold.inputs['Normal'])
    inkb = n.new('ShaderNodeBsdfPrincipled'); inkb.inputs['Base Color'].default_value = (0.012, 0.007, 0.004, 1); inkb.inputs['Roughness'].default_value = 0.8; inkb.inputs['Specular IOR Level'].default_value = 0.15
    l.new(nm.outputs['Normal'], inkb.inputs['Normal'])
    mix = n.new('ShaderNodeMixShader'); l.new(prn.outputs['Color'], mix.inputs['Fac']); l.new(gold.outputs['BSDF'], mix.inputs[1]); l.new(inkb.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    return m
VARIANTS['I'] = ('Adidas-style foil + ink', dict(face=None), 'none')

for key, (label, mats, trim) in VARIANTS.items():
    if ONLY and key not in ONLY: continue
    if key == 'I':
        assign(card, adidas_mat())
        for o in (*raised, perf): o.hide_render = True
        sc.render.filepath = os.path.join(OUT, 'ticket-I.png'); bpy.ops.render.render(write_still=True); print('RENDERED I', flush=True); continue
    assign(card, mats['face'])
    trim_mat = {'same': SATIN, 'polish': SATIN, 'gold': FOIL}[trim]
    for o in raised: assign(o, trim_mat)
    assign(perf, INK if trim != 'gold' else mats['face'])
    sc.render.filepath = os.path.join(OUT, f'ticket-{key}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', key, label, flush=True)
