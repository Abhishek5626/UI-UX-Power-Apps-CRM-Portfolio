# Miniature-diorama village (after the "Little Creations" look: a tiny island on a plain backdrop, flock trees, earthy colours, tilt-shift blur).
# One small building per portfolio section. Run: blender -b -P village.py -- <out.png> [samples] [width]
import bpy, sys, math, random
from mathutils import Vector, Matrix, Euler
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'village.png'; SAMPLES = int(argv[1]) if len(argv) > 1 else 48; W = int(argv[2]) if len(argv) > 2 else 1000
random.seed(11); R = random.random
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def hx(h): return tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4))
def mat(name, col, rough=.8, emit=None, strength=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*hx(col), 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*hx(emit), 1); b.inputs['Emission Strength'].default_value = strength
    return m
M = dict(plaster=mat('plaster', 'efe8d8'), roof=mat('roof', 'b4553a'), roof2=mat('roof2', '8f4a35'), wood=mat('wood', '7b5a3a'), dark=mat('dark', '3d342c'),
         grass=mat('grass', '8a9448'), sand=mat('sand', 'd8c394'), stone=mat('stone', 'b9b2a2'), back=mat('back', 'e4e0d5', .95), purple=mat('purple', '7257e8', .6),
         leaf=mat('leaf', '4a5626'), blossom=mat('blossom', 'c99aa0'), cloth=mat('cloth', 'e9dfc8'), glow=mat('glow', 'ffd49a', .4, 'ffbf70', 2.2), skin=mat('skin', 'e2ad88'), hair=mat('hair', '2c2420'), white=mat('white', 'f6f2e8'), water=mat('water', '6f8f96', .15))
for k in ('roof', 'roof2'):
    nt = M[k].node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 11; br.inputs['Mortar Size'].default_value = .012
    c = nt.nodes['Principled BSDF'].inputs['Base Color'].default_value; br.inputs['Color1'].default_value = c; br.inputs['Color2'].default_value = (c[0] * .78, c[1] * .8, c[2] * .8, 1); br.inputs['Mortar'].default_value = (c[0] * .45, c[1] * .45, c[2] * .45, 1)
    nt.links.new(tc.outputs['Object'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
K = 2.0; OFF = (0, 0)
def at(x, y):
    global OFF; OFF = (x * (K - 1), y * (K - 1))
def shf(loc): return (loc[0] + OFF[0], loc[1] + OFF[1], loc[2])
def box(size, loc, m, bevel=.03, rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=shf(loc), rotation=(0, 0, rz)); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def cyl(r, h, loc, m, verts=24, r2=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, location=shf(loc), vertices=verts); o = bpy.context.object; o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def ball(r, loc, m, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=shf(loc), segments=32, ring_count=16); o = bpy.context.object; o.scale = sc; o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def gable(w, d, h, loc, m, rz=0, over=.12):
    # pitched roof: ridge runs along x
    a, b = w / 2 + over, d / 2 + over; v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, h), (a, 0, h)]
    me = bpy.data.meshes.new('roof'); me.from_pydata(v, [], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]); o = bpy.data.objects.new('roof', me); S.collection.objects.link(o)
    o.location = shf(loc); o.rotation_euler = (0, 0, rz); me.materials.append(M[m]); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .06; return o
def text(s, loc, size, m, rz=0):
    bpy.ops.object.text_add(location=shf(loc), rotation=(math.radians(90), 0, rz)); o = bpy.context.object; o.data.body = s; o.data.size = size; o.data.extrude = .012; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.materials.append(M[m]); return o
def house(x, y, w, d, h, roof='roof', rz=0, roof_h=None, door=True, wins=2, lit=False):
    box((w, d, h), (x, y, h / 2 + .05), 'plaster', .035, rz); gable(w, d, roof_h or w * .42, (x, y, h + .05), roof, rz)
    c, s = math.cos(rz), math.sin(rz); f = lambda u, v: (x + u * c - (-d / 2 - .012) * s * 0 + (-(v)) * -s * 0 + (-( -d / 2 - .012)) * s, y + u * s - (d / 2 + .012) * c)  # point on the front face
    if door: box((.26, .04, .5), (*f(-w * .22, 0), .3), 'wood', .01, rz)
    for k in range(wins): box((.2, .04, .28), (*f(w * (.08 + k * .26), 0), h * .58), 'glow' if lit and k == 0 else 'dark', .008, rz)
def sign(label, x, y, rz=0, size=.13):
    w = len(label) * size * .62 + .22; cyl(.025, .7, (x, y, .4), 'wood', 8); box((w, .05, size * 2), (x, y, .82), 'purple', .015, rz)
    c, s = math.cos(rz), math.sin(rz); text(label, (x + .03 * s, y - .03 * c, .82), size, 'white', rz)

# ---- flock: thousands of tiny chunks in one mesh, coloured per chunk (model-railway foliage)
FV, FF, FC = [], [], []
def chunk(p, size, col):
    rot = Euler((R() * 6.28, R() * 6.28, R() * 6.28)).to_matrix(); n = len(FV); p = shf(p)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): FV.append(tuple(Vector(p) + rot @ Vector((sx, sy, sz)) * size * .5))
    FF.extend([(n, n + 1, n + 3, n + 2), (n + 4, n + 6, n + 7, n + 5), (n, n + 4, n + 5, n + 1), (n + 2, n + 3, n + 7, n + 6), (n, n + 2, n + 6, n + 4), (n + 1, n + 5, n + 7, n + 3)]); FC.extend([col] * 6)
GREENS = ['66732f', '75803a', '56652c', '848b44', '48572a', '8f9450']; GOLD = ['c9a24a', 'd8b65c', 'b88f3c']; PINK = ['e8c1c4', 'd9a8ae', 'f1d6d6']
def blob(c, r, n, size, pal, squash=1.0):
    for _ in range(n):
        d = Vector((R() - .5, R() - .5, R() - .5)).normalized() * r * (.72 + R() * .34); col = hx(random.choice(pal)); k = .75 + .5 * (d.z / r * .5 + .5)  # darker underneath
        chunk((c[0] + d.x, c[1] + d.y, c[2] + d.z * squash), size * (.6 + R() * .8), tuple(v * k for v in col))
def clump(c, r, pal, squash=1.0, size=.05, dens=1):
    ball(r * .8, c, 'leaf' if pal is GREENS else 'blossom', (1, 1, squash)); blob(c, r, int(9000 * r * r * dens), size, pal, squash)
def tree(x, y, s=1, pal=GREENS):
    at(x, y); far = math.hypot(x, y) > 7; h = .9 + R() * .5
    cyl(.07 * s, h * s, (x, y, h * s / 2), 'wood', 10, .04 * s); z = h
    for k in range(random.choice((3, 4, 4, 5))):
        r = (.52 - k * .06) * (.8 + R() * .4); clump((x + (R() - .5) * .5 * s, y + (R() - .5) * .5 * s, z * s), r * s, pal, .85 + R() * .3, .085 if far else .05, .35 if far else 1); z += r * (.7 + R() * .5)
def bush(x, y, s=1, pal=GREENS): at(x, y); clump((x, y, .2 * s), .28 * s, pal, .7, .045)

# ---- backdrop and the island (overlapping flat mounds give an irregular, hand-made edge)
box((600, 600, .1), (0, 0, -.06), 'grass', 0)
nt = M['grass'].node_tree; bs = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .35; n1.inputs['Detail'].default_value = 6
ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements; e[0].position = .32; e[0].color = (*hx('5f6d2e'), 1); e[1].position = .72; e[1].color = (*hx('9a9a50'), 1)
n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 26; n2.inputs['Detail'].default_value = 8; bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .9; bump.inputs['Distance'].default_value = .08
nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(tc.outputs['Object'], n2.inputs['Vector']); nt.links.new(n1.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bs.inputs['Base Color']); nt.links.new(n2.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs[0], bs.inputs['Normal'])
PLACES = [(-.2, 3.0), (-3.0, -.1), (3.2, 1.6), (3.0, -2.2), (-1.2, -2.6), (-3.2, 2.6), (1.4, -.2), (-.9, -.55)]
SZ = [0.0]
def sz(): SZ[0] += .004; return SZ[0]
for (px, py) in PLACES:
    ex, ey = px * K, py * K; L = math.hypot(ex, ey + .4); box((L, .55, .02), (ex / 2, (ey - .4) / 2, sz()), 'sand', 0, math.atan2(ey + .4, ex))
for (ang, L) in [(.35, 80), (2.6, 80), (-1.9, 80)]: box((L, .7, .02), (math.cos(ang) * (L / 2 + 6), math.sin(ang) * (L / 2 + 6), sz()), 'sand', 0, ang)
for (px, py) in PLACES: cyl(1.3, .02, (px * K, py * K - 1.2, sz()), 'sand', 40)
cyl(2.0, .02, (0, -.4, sz()), 'sand', 56)
def onpath(x, y):
    if math.hypot(x, y + .4) < 2.0: return True
    return any(math.hypot(x - px * K, y - py * K + 1.2) < 1.3 for (px, py) in PLACES)
n = 0
while n < 150000:  # fine flock, densest round the village
    x, y = random.gauss(-2, 13), random.gauss(4, 13)
    if onpath(x, y): continue
    chunk((x, y, .0 + R() * .02), .03 + R() * .03, tuple(v * (.8 + R() * .4) for v in hx(random.choice(GREENS)))); n += 1

# ---- the village: one building per section, round a little square
at(-0.2, 3.0)
house(-.2, 3.0, 2.0, 1.5, 1.7, 'roof', 0, .8, True, 2, True); box((1.0, .9, 1.0), (1.2, 3.1, .55), 'plaster', .03); gable(1.0, .9, .45, (1.2, 3.1, 1.05), 'roof2'); sign('ONE-MAN DESIGN AGENCY', -.2, 2.0, 0, .1)   # studio
at(-3.0, -0.1)
for k, cl in enumerate(('purple', 'cloth', 'roof')):                                                                                                                                             # services: three market stalls
    px = -3.9 + k * .95; py = .2 - k * .35
    for u in (-.33, .33): cyl(.025, .8, (px + u, py - .3, .45), 'wood', 8); cyl(.025, .95, (px + u, py + .3, .52), 'wood', 8)
    o = box((.86, .8, .05), (px, py, .95), cl, .01); o.rotation_euler = (math.radians(-12), 0, 0); box((.8, .5, .32), (px, py + .05, .26), 'wood', .02)
sign('MY SERVICES', -3.0, -.95, 0, .11)
at(3.2, 1.6)
house(3.2, 1.6, 2.1, 1.4, 1.2, 'roof2', -.35, .6, False, 0); c, s = math.cos(-.35), math.sin(-.35); box((1.3, .04, .7), (3.2 + (-.71) * -s * -1 - .0, 1.6 - .71 * c, .6), 'glow', .01, -.35); sign('WORK', 2.5, .55, -.35, .13)   # gallery
at(3.0, -2.2)
house(3.0, -2.2, 1.6, 1.3, 1.0, 'roof', .3, .55, True, 1); cyl(.14, .9, (3.5, -1.9, 1.5), 'stone', 16, .11); sign('HOW I WORK', 2.2, -3.1, .3, .1)                                                # workshop
at(-1.2, -2.6)
box((.6, .6, .8), (-1.2, -2.6, .45), 'plaster', .03); gable(.6, .6, .3, (-1.2, -2.6, .85), 'purple'); box((.34, .04, .26), (-1.2, -2.91, .55), 'glow', .008); sign('PRICING', -1.95, -3.0, 0, .1)   # kiosk
at(-3.2, 2.6)
house(-3.2, 2.6, 1.3, 1.1, .9, 'roof', .4, .5, True, 1, True); sign('ABOUT ME', -3.7, 1.55, .4, .1)                                                                                               # cottage
at(1.4, -0.2)
for a in range(6): cyl(.03, .8, (1.4 + math.cos(a * 1.047) * .5, -.2 + math.sin(a * 1.047) * .5, .45), 'wood', 8)                                                                                # gazebo: kind words
cyl(.68, .4, (1.4, -.2, 1.05), 'roof2', 24, .04); cyl(.56, .08, (1.4, -.2, .09), 'stone', 24); sign('KIND WORDS', 1.5, -1.05, 0, .09)
at(-0.9, -0.55)
box((.2, .17, .42), (-.9, -.55, .28), 'purple', .04); cyl(.05, .1, (-.9, -.55, .1), 'dark', 8)                                                                                                   # post box: contact

# ---- trees, bushes, a pond, fences, wheat
for (tx, ty, ts) in [(-4.6, 3.6, 1.35), (-2.0, 4.4, 1.1), (1.9, 4.6, 1.5), (4.6, 3.0, 1.1), (5.2, -.4, 1.3), (4.4, -3.4, 1.0), (.9, -4.6, 1.2), (-3.0, -3.6, 1.4), (-5.3, -.6, 1.1), (-1.5, 1.4, .8)]: tree(tx, ty, ts)
for _ in range(150): a, rr = R() * 6.28, 5.0 + R() * R() * 26; tree(math.cos(a) * rr, math.sin(a) * rr, .9 + R() * .6, PINK if R() < .12 else GREENS)
tree(-4.9, 1.4, 1.0, PINK); tree(2.6, 3.4, .85, PINK)
for _ in range(120): a, rr = R() * 6.28, 2.4 + R() * 9; bush(math.cos(a) * rr, math.sin(a) * rr * .9, .6 + R() * .8)
at(-0.4, -4.3)
o = ball(1.0, (-.4, -4.3, .03), 'water', (1.3, .7, .03))
at(4.9, -1.6)
for k in range(-6, 7):
    for j in range(5): px, py = 4.9 + j * .16 - .3, -1.6 + k * .11; blob((px, py, .22), .07, 14, .035, GOLD, 2.6)
for k in range(9): cyl(.02, .3, (4.35, -2.4 + k * .2, .2), 'wood', 6)

# ---- people: the main character in a purple hoodie on the square, and a few villagers
def person(x, y, shirt, s=1, rz=0):
    at(x, y)
    for lx in (-.055, .055): cyl(.04 * s, .34 * s, (x + lx * s, y, .22 * s), 'dark', 10)
    cyl(.12 * s, .36 * s, (x, y, .56 * s), shirt, 16, .09 * s); ball(.115 * s, (x, y, .86 * s), 'skin'); ball(.12 * s, (x, y + .02 * s, .9 * s), 'hair', (1, 1, .75))
    for ax in (-.15, .15): o = cyl(.035 * s, .3 * s, (x + ax * s, y, .56 * s), shirt, 10); o.rotation_euler = (0, math.radians(8 if ax > 0 else -8), 0)
person(-.1, -.4, 'purple', 1.15)
for (px, py, sh) in [(-3.4, -.6, 'cloth'), (2.6, .2, 'white'), (.5, 1.9, 'roof'), (2.4, -2.6, 'cloth'), (-2.6, 2.0, 'white')]: person(px, py, sh, .82)

me = bpy.data.meshes.new('flock'); me.from_pydata(FV, [], FF); fo = bpy.data.objects.new('flock', me); S.collection.objects.link(fo)
ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'FACE') if hasattr(me, 'color_attributes') else None
for i, c in enumerate(FC): ca.data[i].color = (*c, 1)
fm = bpy.data.materials.new('flock'); fm.use_nodes = True; nt = fm.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'c'; nt.links.new(at.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(fm)

# ---- long lens, low angle, shallow focus (the miniature feel); warm low sun
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 70; tgt = Vector((0, .6, .5)); cam.location = Vector((26, -32, 24))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (tgt - cam.location).length; cam.data.dof.aperture_fstop = .2
bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.data.energy = 3.8; sun.data.angle = math.radians(5); sun.data.color = (1, .93, .82); sun.rotation_euler = (math.radians(58), 0, math.radians(-62))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.9, .9, .93, 1); bg.inputs[1].default_value = .75
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type != 'CPU'
    S.cycles.device = 'GPU'
except Exception as ex: print('GPU off:', ex); S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
S.render.resolution_x = W; S.render.resolution_y = int(W * .72); S.render.filepath = OUT; S.view_settings.view_transform = 'AgX'
bpy.ops.render.render(write_still=True)
