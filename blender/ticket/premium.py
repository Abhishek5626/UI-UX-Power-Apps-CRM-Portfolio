"""
Golden ticket, premium pass (21 Dec): a thick die-cut gold card, the print embossed off the face like the Boccherini pin,
dark serif ink like the Adidas one, rendered straight-on in Cycles on transparent film so the site can tilt it in CSS.
The glow is added after, from the render's own alpha and highlights (post.py).
Run: blender -b -P premium.py -- <outdir> <variants e.g. ABC> <test|final>
Writes <v>-front.png and <v>-back.png. The stub's first line stays blank: the site stamps the visitor number there.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0]) if argv else os.path.join(os.path.dirname(__file__), 'renders', 'premium')
ONLY = argv[1] if len(argv) > 1 else 'ABC'
FINAL = len(argv) > 2 and argv[2] == 'final'
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = lambda f: bpy.data.fonts.load(os.path.join(HERE, 'fonts', f), check_existing=True)

W, H, T = 2.72, 4.28, float(os.environ.get('THICK', '0.09'))  # a solid slab of metal (user, 21 Dec: thick, not too thick)
STUB = -H / 2 + 0.92
PAD = 0.04  # film margin around the card, in card units

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 640 if FINAL else 64
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 6
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        prefs.compute_device_type = kind; prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices: d.use = d.type == kind
            sc.cycles.device = 'GPU'; print('GPU', kind, flush=True); break
except Exception as e:
    print('CPU', e)
px_w = int(os.environ.get('PXW', 900 if FINAL else 300))
sc.render.resolution_x = px_w
sc.render.resolution_y = round(px_w * 1.3)
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16' if FINAL else '8'
sc.view_settings.view_transform = os.environ.get('VT', 'Standard'); sc.view_settings.look = os.environ.get('LOOK', 'None')

# World: Blender's studio HDRI, dim, for the bevels' glints.
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear()
env = nt.nodes.new('ShaderNodeTexEnvironment')
bindir = os.path.dirname(bpy.app.binary_path)
env.image = bpy.data.images.load(next(p for p in (os.path.join(bindir, v, 'datafiles/studiolights/world/studio.exr') for v in os.listdir(bindir)) if os.path.exists(p)))
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = float(os.environ.get('WORLD', '0.3'))
nt.links.new(env.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], nt.nodes.new('ShaderNodeOutputWorld').inputs['Surface'])

def softbox(name, loc, rot, size, strength, color=(1, 0.95, 0.86), grad=None):
    """An emissive panel the gold mirrors, unseen by the camera. grad: (lo, hi) brightness across its local x+y."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1)
    m = bpy.data.materials.new(name); m.use_nodes = True; nn = m.node_tree.nodes; ll = m.node_tree.links
    nn.remove(nn['Principled BSDF']); e = nn.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*color, 1)
    tc = nn.new('ShaderNodeTexCoord'); g = nn.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
    ll.new(tc.outputs['Object'], g.inputs['Vector'])
    ramp = nn.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[1].position = 0.75
    ll.new(g.outputs['Fac'], ramp.inputs['Fac'])
    mul = nn.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = strength
    ll.new(ramp.outputs['Color'], mul.inputs[0])
    if grad:  # a diagonal falloff, so a flat mirror shows a sweep instead of a flat wash
        sep = nn.new('ShaderNodeSeparateXYZ'); ll.new(tc.outputs['Object'], sep.inputs['Vector'])
        add = nn.new('ShaderNodeMath'); add.operation = 'ADD'; ll.new(sep.outputs['X'], add.inputs[0]); ll.new(sep.outputs['Y'], add.inputs[1])
        mr = nn.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = grad
        ll.new(add.outputs['Value'], mr.inputs['Value'])
        m2 = nn.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; ll.new(mul.outputs['Value'], m2.inputs[0]); ll.new(mr.outputs['Result'], m2.inputs[1])
        ll.new(m2.outputs['Value'], e.inputs['Strength'])
    else:
        ll.new(mul.outputs['Value'], e.inputs['Strength'])
    ll.new(e.outputs['Emission'], nn['Material Output'].inputs['Surface'])
    o.data.materials.append(m); o.visible_camera = False; o.visible_shadow = False
    return o

BEHIND = float(os.environ.get('BEHIND', '0.9'))
# The card faces -Y (the camera). A flat mirror shows what's behind the camera, so the big panel sits there:
# warm and bright to the top-left, falling off to the bottom-right. Strips high left and low right catch the bevels.
def aim(o):
    c = o.constraints.new('TRACK_TO'); c.target = AIM; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    return o
AIM = bpy.data.objects.new('aim', None); sc.collection.objects.link(AIM)
# A product-shot studio for polished metal: a broad warm panel behind the camera, and long strips round the card,
# so the mirror face shows bright bands and dark gaps (that contrast is what reads as metal, not paper).
aim(softbox('behind', (0, -26, 2), (0, 0, 0), (16, 20), BEHIND, (1, 0.9, 0.78), grad=(1.6, 0.15)))
aim(softbox('strip-a', (-11, -18, 1), (0, 0, 0), (1.6, 18), 5, (1, 0.93, 0.82)))
aim(softbox('strip-b', (9, -20, -2), (0, 0, 0), (1.0, 18), 7, (1, 0.86, 0.68)))
aim(softbox('top', (0, -14, 12), (0, 0, 0), (14, 2.2), 8))
aim(softbox('top-left', (-6, -6, 7), (0, 0, 0), (8, 1.6), 14))
aim(softbox('right-strip', (8, -4, -1), (0, 0, 0), (1.4, 10), 6, (1, 0.86, 0.7)))
aim(softbox('under', (0, -8, -9), (0, 0, 0), (12, 3), 3, (1, 0.76, 0.55)))
aim(softbox('violet', (-8, -2, -3), (0, 0, 0), (1.2, 8), 2.5, (0.85, 0.72, 1)))  # a cool kiss on the left bevels

cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 100; cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 24
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -21, 0); cam.rotation_euler = (math.radians(90), 0, 0)

root = bpy.data.objects.new('ticket', None); sc.collection.objects.link(root)
root.rotation_euler = (math.radians(90), 0, 0)  # the card's +Z faces the camera (-Y), its +Y is up
# Posed like the High-Ticket ref (user, 21 Dec): turned and tipped, so its edge shows and the polish catches the room.
pose = bpy.data.objects.new('pose', None); sc.collection.objects.link(pose); root.parent = pose
pose.rotation_euler = [math.radians(float(a)) for a in os.environ.get('POSE', '10 -5 -20').split()]
# The face is a mirror: put a big warm panel exactly where it looks (the camera ray, reflected), bright at one end,
# so the polish shows one long sweep from light into shade, like the ref.
bpy.context.view_layer.update()
_n = (pose.matrix_world.to_3x3() @ root.matrix_basis.to_3x3() @ Vector((0, 0, 1))).normalized()
_v = Vector((0, 1, 0)); _r = _v - 2 * _v.dot(_n) * _n
aim(softbox('mirror', tuple(_r * 22), (0, 0, 0), (7, 9), float(os.environ.get('MIRROR', '0.6')), (1, 0.88, 0.72), grad=(1.5, 0.05)))
def link(o):
    sc.collection.objects.link(o); o.parent = root; return o

# ---------- the die-cut card: concave corners like a stage ticket, a notch each side at the stub, fine scallops
def outline():
    pts = []; cr = 0.2; nr = 0.13
    x0, x1, y0, y1 = -W / 2, W / 2, -H / 2, H / 2
    def arc(cx, cy, r, a0, a1, n=14):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    def scallops(p0, p1, r=0.026, pitch=0.15):  # tiny bites along an edge, the deckle of a pressed ticket
        (ax, ay), (bx, by) = p0, p1; L = math.hypot(bx - ax, by - ay); n = max(1, round(L / pitch))
        nx, ny = -(by - ay) / L, (bx - ax) / L  # inward (left) normal of a counter-clockwise outline
        out = []
        for i in range(n):
            for k in range(8):
                t = (i + k / 8) / n; s = math.sin(math.pi * k / 8) ** 2
                out.append((ax + (bx - ax) * t + nx * r * s, ay + (by - ay) * t + ny * r * s))
        return out
    # counter-clockwise from the bottom-right corner
    pts += arc(x1, y0, cr, 180, 90)[::1]
    pts += scallops((x1, y0 + cr), (x1, STUB - nr))
    pts += arc(x1, STUB, nr, 270, 90, 18)  # the stub notch, bitten in
    pts += scallops((x1, STUB + nr), (x1, y1 - cr))
    pts += arc(x1, y1, cr, 270, 180)
    pts += scallops((x1 - cr, y1), (x0 + cr, y1))
    pts += arc(x0, y1, cr, 0, -90)
    pts += scallops((x0, y1 - cr), (x0, STUB + nr))
    pts += arc(x0, STUB, nr, 90, -90, 18)
    pts += scallops((x0, STUB - nr), (x0, y0 + cr))
    pts += arc(x0, y0, cr, 90, 0)
    pts += scallops((x0 + cr, y0), (x1 - cr, y0))
    clean = [pts[0]]
    for p in pts[1:]:
        if (Vector(p) - Vector(clean[-1])).length > 2e-4: clean.append(p)
    if (Vector(clean[0]) - Vector(clean[-1])).length < 2e-4: clean.pop()
    return clean

def card_mesh():
    me = bpy.data.meshes.new('card'); bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in outline()])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z -= T
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('card', me))
    bev = o.modifiers.new('bevel', 'BEVEL'); bev.width = 0.026; bev.segments = 5; bev.limit_method = 'ANGLE'; bev.profile = 0.6
    o.modifiers.new('tri', 'TRIANGULATE')
    for p in me.polygons: p.use_smooth = True
    return o

# ---------- relief
def text(body, size, y, font, extrude=0.006, spacing=1.0, maxw=None, name='t', x=0.0, line=1.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.font = FONT(font); cu.extrude = extrude * 0.5; cu.bevel_depth = min(extrude, 0.007)  # deeper bevels spike at the sharp serifs (the C, 21 Dec); cu.bevel_resolution = 3
    cu.space_character = spacing; cu.space_line = line; cu.resolution_u = 8
    o = link(bpy.data.objects.new(name, cu)); o.location = (x, y, extrude + 0.0015)
    if maxw:
        bpy.context.view_layer.update()
        w = o.dimensions.x
        if w > maxw: o.scale = (maxw / w,) * 3
    return o

def rrect(w, h, r, depth, name, inverted=True):
    """The frame line, following the card's concave corners."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.bevel_depth = depth; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); pts = []
    for cx, cy, a0 in ((w / 2, -h / 2, 180), (w / 2, h / 2, 270), (-w / 2, h / 2, 0), (-w / 2, -h / 2, 90)):
        pts += [(cx + r * math.cos(math.radians(a0 - 90 * k / 10)), cy + r * math.sin(math.radians(a0 - 90 * k / 10))) for k in range(11)]
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts): p.co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    o = link(bpy.data.objects.new(name, cu)); o.location.z = depth + 0.001; return o

def flower(radius, y, depth, name='emblem'):
    """His head's 8-lobed flower as a domed pressed medallion, with a ring around it."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth * 0.4; cu.bevel_depth = depth * 0.6; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); n = 192; sp.points.add(n - 1)
    for i, p in enumerate(sp.points):
        a = 2 * math.pi * i / n; rr = radius * (1 - 0.13 * (1 - abs(math.cos(4 * a))) ** 1.4)
        p.co = (rr * math.cos(a), rr * math.sin(a), 0, 1)
    sp.use_cyclic_u = True
    o = link(bpy.data.objects.new(name, cu)); o.location = (0, y, depth + 0.001)
    ring = bpy.data.curves.new(name + '-ring', 'CURVE'); ring.dimensions = '2D'; ring.bevel_depth = 0.006; ring.bevel_resolution = 3
    sp = ring.splines.new('POLY'); sp.points.add(95)
    for i, p in enumerate(sp.points):
        a = 2 * math.pi * i / 96; p.co = ((radius + 0.09) * math.cos(a), (radius + 0.09) * math.sin(a), 0, 1)
    sp.use_cyclic_u = True
    r = link(bpy.data.objects.new(name + '-ring', ring)); r.location = (0, y, 0.007)
    return [o, r]

def smile(r, y, z, name='face'):
    """His face, pressed in ink on the medallion: two eyes and a smile (as the CSS emblem)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for ex in (-0.3, 0.3):
        bmesh.ops.create_circle(bm, cap_ends=True, radius=r * 0.1, segments=20, matrix=Matrix.Translation((ex * r, 0.12 * r, 0)) @ Matrix.Diagonal((1, 1.25, 1, 1)))
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = (0, y, z)
    cu = bpy.data.curves.new(name + '-smile', 'CURVE'); cu.dimensions = '2D'; cu.bevel_depth = r * 0.035; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(16)
    for i, p in enumerate(sp.points):
        a = math.radians(205 + 130 * i / 16); p.co = (r * 0.3 * math.cos(a), -0.05 * r + r * 0.3 * math.sin(a), 0, 1)
    sm = link(bpy.data.objects.new(name + '-smile', cu)); sm.location = (0, y, z)
    return [o, sm]

def star(x, y, r, depth=0.01, name='star'):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    c = bm.verts.new((0, 0, depth)); rim = []
    for i in range(16):
        a = math.pi / 2 + 2 * math.pi * i / 16; rr = r if i % 4 == 0 else (r * 0.42 if i % 2 == 0 else r * 0.22)
        rim.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), 0)))
    for i in range(16): bm.faces.new((c, rim[i], rim[(i + 1) % 16]))
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = (x, y, 0.0012); return o

def perforation():
    me = bpy.data.meshes.new('perf'); bm = bmesh.new(); n = 26
    for i in range(n):
        x = -W / 2 + 0.3 + (W - 0.6) * i / (n - 1)
        bmesh.ops.create_circle(bm, cap_ends=True, radius=0.017, segments=12, matrix=Matrix.Translation((x, STUB, 0.0009)))
    bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new('perf', me))

# ---------- materials
def gold(name, rough, crinkle=0.0, film=0.0, base=(1.0, 0.7, 0.3), patina=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = rough
    if film: b.inputs['Thin Film Thickness'].default_value = film; b.inputs['Thin Film IOR'].default_value = 1.4
    if crinkle:  # pressed foil: broad soft dents (voronoi) plus fine grain (noise)
        tc = n.new('ShaderNodeTexCoord')
        vo = n.new('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Scale'].default_value = 14; vo.inputs['Randomness'].default_value = 1
        no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 90; no.inputs['Detail'].default_value = 8
        l.new(tc.outputs['Object'], vo.inputs['Vector']); l.new(tc.outputs['Object'], no.inputs['Vector'])
        b1 = n.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = crinkle; b1.inputs['Distance'].default_value = 0.02
        b2 = n.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = crinkle * 0.35; b2.inputs['Distance'].default_value = 0.004
        l.new(vo.outputs['Distance'], b1.inputs['Height']); l.new(no.outputs['Fac'], b2.inputs['Height']); l.new(b1.outputs['Normal'], b2.inputs['Normal'])
        l.new(b2.outputs['Normal'], b.inputs['Normal'])
        mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.7; mr.inputs['To Max'].default_value = rough * 1.4
        l.new(no.outputs['Fac'], mr.inputs['Value']); l.new(mr.outputs['Result'], b.inputs['Roughness'])
    if patina:  # antique: the foil darkens in the crease round the relief, so the raised print reads (Boccherini pin)
        ao = n.new('ShaderNodeAmbientOcclusion'); ao.only_local = True; ao.inputs['Distance'].default_value = 0.08; ao.samples = 16
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        mx.inputs['A'].default_value = (0.32, 0.14, 0.03, 1); mx.inputs['B'].default_value = (*base, 1)
        pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5
        l.new(ao.outputs['AO'], pw.inputs[0]); l.new(pw.outputs['Value'], mx.inputs['Factor'])
        l.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m

def ink():
    m = bpy.data.materials.new('ink'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.018, 0.010, 0.005, 1); b.inputs['Roughness'].default_value = 0.42
    b.inputs['Specular IOR Level'].default_value = 0.35
    return m

FACE = gold('face', float(os.environ.get('ROUGH', '0.1')), base=(1.0, 0.62, 0.22), patina=True)  # polished metal (user: it read as paper)
RELIEF = gold('relief', 0.06, base=(1.0, 0.72, 0.32))
RELIEF_FILM = gold('relief-film', 0.1, film=330)  # a pink-violet sheen where the relief turns from the light
INK = ink()

def assign(objs, m):
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(m)

# ---------- build
card = card_mesh()
frame = [rrect(W - 0.34, H - 0.34, 0.2, 0.008, 'frame'), rrect(W - 0.48, H - 0.48, 0.14, 0.0035, 'frame2')]
perf = perforation()
ADMIT, TITLE1, TITLE2, SUB, STUB2 = 'ADMIT  ONE', 'GOLDEN', 'TICKET', 'For you, for making it this far.', 'GOOD  FOR  ONE  PERSONAL  REPLY'
front = dict(
    admit=text(ADMIT, 0.15, H / 2 - 0.52, 'PlayfairDisplay.ttf', extrude=0.004, spacing=1.5, name='admit'),
    stars=[star(-0.78, H / 2 - 0.52, 0.07), star(0.78, H / 2 - 0.52, 0.07)],
    emblem=flower(0.34, 0.92, 0.028),
    face=smile(0.34, 0.92, 0.0585),
    t1=text(TITLE1, 0.58, 0.08, 'PlayfairDisplay-800.ttf', extrude=0.012, spacing=1.04, maxw=W - 0.78, name='golden'),
    t2=text(TITLE2, 0.58, -0.5, 'PlayfairDisplay-800.ttf', extrude=0.012, spacing=1.04, maxw=W - 0.78, name='ticketword'),
    sub=text(SUB, 0.13, -0.92, 'PlayfairDisplay.ttf', extrude=0.003, maxw=W - 0.8, name='sub'),
    stub=text(STUB2, 0.085, STUB - 0.62, 'PlayfairDisplay.ttf', extrude=0.003, spacing=1.2, maxw=W - 0.7, name='stub2'),
)
back = dict(
    emblem=flower(0.2, H / 2 - 0.62, 0.02, name='emblem-b'),
    face=smile(0.2, H / 2 - 0.62, 0.0415, name='face-b'),
    note=text('Thank you for\nchecking out my work.', 0.2, 0.62, 'PlayfairDisplay.ttf', extrude=0.003, maxw=W - 0.7, name='note', line=1.1),
    body=text("I design and build websites,\ndashboards and SaaS apps,\nfrom the first Figma frame\nto shipped code. If you liked\nwhat you saw, let\u2019s connect.", 0.125, -0.32, 'PlayfairDisplay.ttf', extrude=0.002, maxw=W - 0.72, name='body', line=1.25),
    sign=text('Abhishek', 0.26, STUB - 0.44, 'PlayfairDisplay.ttf', extrude=0.003, name='sign'),
)
flat = lambda d: [o for v in d.values() for o in (v if isinstance(v, list) else [v])]

assign([card], FACE); assign(frame + [perf], RELIEF)
# What is embossed (gold) vs printed (ink), per finish.
VARIANTS = {
    'A': ('All embossed gold, like the Boccherini pin', set()),
    'B': ('Gold foil, dark serif ink, like the Adidas pin', {'admit', 'stars', 't1', 't2', 'sub', 'stub', 'note', 'body', 'sign'}),
    'C': ('Embossed title and emblem, ink small print', {'admit', 'sub', 'stub', 'note', 'body', 'sign'}),
}

def show(side):
    for o in flat(front): o.hide_render = side != 'front'
    for o in flat(back): o.hide_render = side != 'back'

# Where the site stamps the visitor number: the stub's blank first line, as four corners on the image (px, from top-left).
import json
from bpy_extras.object_utils import world_to_camera_view
bpy.context.view_layer.update()
SLOT = (-0.95, STUB - 0.46, 0.95, STUB - 0.2)  # x0, y0, x1, y1 on the card
def project(x, y):
    u = world_to_camera_view(sc, cam, root.matrix_world @ Vector((x, y, 0.002)))
    return [u.x * sc.render.resolution_x, (1 - u.y) * sc.render.resolution_y]
x0, y0, x1, y1 = SLOT
with open(os.path.join(OUT, 'slot.json'), 'w') as fh:
    json.dump({'size': [sc.render.resolution_x, sc.render.resolution_y], 'quad': [project(x0, y1), project(x1, y1), project(x1, y0), project(x0, y0)]}, fh)

for key in ONLY:
    label, inked = VARIANTS[key]
    for d in (front, back):
        for k, v in d.items():
            objs = v if isinstance(v, list) else [v]
            assign(objs, INK if k in inked or k == 'face' else RELIEF)
    for side in os.environ.get('SIDES', 'front back').split():
        show(side)
        sc.render.filepath = os.path.join(OUT, f'{key}-{side}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', key, side, label, flush=True)
