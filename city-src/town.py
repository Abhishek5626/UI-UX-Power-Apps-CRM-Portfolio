# Miniature town that fills the whole frame (layout after learnwithzero.com's map: dense blocks, coast, one landmark per section with a pin).
# Look after "Little Creations": flock trees, earthy plaster and terracotta, soft sun, slight tilt-shift.
# Run: blender -b -P town.py -- <out.png> [samples] [width]
import bpy, sys, math, random
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'town.png'; SAMPLES = int(argv[1]) if len(argv) > 1 else 64; W = int(argv[2]) if len(argv) > 2 else 1400
random.seed(5); R = random.random
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def hx(h): return tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4))
def mat(name, col, rough=.8, emit=None, strength=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*hx(col), 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*hx(emit), 1); b.inputs['Emission Strength'].default_value = strength
    return m
M = dict(plaster=mat('plaster', 'efe8d8'), cream=mat('cream', 'e2d6bf'), grey=mat('grey', 'd2cabd'), roof=mat('roof', 'b4553a'), roof2=mat('roof2', '94503a'), wood=mat('wood', '7b5a3a'),
         dark=mat('dark', '3d3a3c', .4), grass=mat('grass', '7d8a40'), sand=mat('sand', 'e0cda0'), pave=mat('pave', 'd9d2c2'), road=mat('road', '9b958c'), line=mat('line', 'f3efe4'),
         purple=mat('purple', '7257e8', .5), lilac=mat('lilac', 'b3a3f5', .5), leaf=mat('leaf', '4a5626'), blossom=mat('blossom', 'c99aa0'), white=mat('white', 'fbf8f1', .5),
         glow=mat('glow', 'ffd49a', .4, 'ffbf70', 2.0), skin=mat('skin', 'e2ad88'), hair=mat('hair', '2c2420'), water=mat('water', '5f9aa6', .08), ink=mat('ink', '2a2533'))
def box(size, loc, m, bevel=.04, rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rz)); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def cyl(r, h, loc, m, verts=24, r2=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, location=loc, vertices=verts); o = bpy.context.object; o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def ball(r, loc, m, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20, ring_count=10); o = bpy.context.object; o.scale = sc; o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def gable(w, d, h, loc, m, rz=0, over=.12):
    a, b = w / 2 + over, d / 2 + over; v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, h), (a, 0, h)]
    me = bpy.data.meshes.new('roof'); me.from_pydata(v, [], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]); o = bpy.data.objects.new('roof', me); S.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, rz); me.materials.append(M[m]); return o
# batched plain boxes (windows, road marks): one mesh per material instead of thousands of objects
BATCH = {}
def bb(size, loc, m):
    V, F = BATCH.setdefault(m, ([], [])); n = len(V); a, b, c = size[0] / 2, size[1] / 2, size[2] / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): V.append((loc[0] + sx * a, loc[1] + sy * b, loc[2] + sz * c))
    F.extend([(n, n + 1, n + 3, n + 2), (n + 4, n + 6, n + 7, n + 5), (n, n + 4, n + 5, n + 1), (n + 2, n + 3, n + 7, n + 6), (n, n + 2, n + 6, n + 4), (n + 1, n + 5, n + 7, n + 3)])
def windows(cx, cy, w, d, h, z0=.1, lit=.18):
    f = 0
    while z0 + .45 + f * .62 + .3 < z0 + h:
        z = z0 + .45 + f * .62; n = max(1, int(w / .55)); k = max(1, int(d / .55))
        for i in range(n): bb((.3, .04, .34), (cx + (i - (n - 1) / 2) * (w / n), cy - d / 2 - .012, z), 'glow' if R() < lit else 'dark')
        for i in range(k): bb((.04, .3, .34), (cx + w / 2 + .012, cy + (i - (k - 1) / 2) * (d / k), z), 'glow' if R() < lit else 'dark')
        f += 1
# flock foliage
FV, FF, FC = [], [], []
GREENS = ['66732f', '75803a', '56652c', '848b44', '48572a', '8f9450']; PINK = ['e8c1c4', 'd9a8ae', 'f1d6d6']
def chunk(p, size, col):
    rot = Euler((R() * 6.28, R() * 6.28, R() * 6.28)).to_matrix(); n = len(FV)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): FV.append(tuple(Vector(p) + rot @ Vector((sx, sy, sz)) * size * .5))
    FF.extend([(n, n + 1, n + 3, n + 2), (n + 4, n + 6, n + 7, n + 5), (n, n + 4, n + 5, n + 1), (n + 2, n + 3, n + 7, n + 6), (n, n + 2, n + 6, n + 4), (n + 1, n + 5, n + 7, n + 3)]); FC.extend([col] * 6)
def clump(c, r, pal, dens=.3, size=.085):
    ball(r * .82, c, 'leaf' if pal is GREENS else 'blossom')
    for _ in range(int(9000 * r * r * dens)):
        d = Vector((R() - .5, R() - .5, R() - .5)).normalized() * r * (.74 + R() * .32); col = hx(random.choice(pal)); k = .75 + .5 * (d.z / r * .5 + .5)
        chunk((c[0] + d.x, c[1] + d.y, c[2] + d.z), size * (.6 + R() * .8), tuple(v * k for v in col))
def tree(x, y, s=1, pal=GREENS, z0=.1):
    h = (.7 + R() * .4) * s; cyl(.06 * s, h, (x, y, z0 + h / 2), 'wood', 8, .035 * s); z = z0 + h
    for k in range(random.choice((2, 3, 3))):
        r = (.5 - k * .07) * (.8 + R() * .4) * s; clump((x + (R() - .5) * .4 * s, y + (R() - .5) * .4 * s, z), r, pal); z += r * (.7 + R() * .4)
def person(x, y, shirt, s=1, z0=.1, full=False):
    if full:
        for lx in (-.055, .055): cyl(.04 * s, .34 * s, (x + lx * s, y, z0 + .17 * s), 'dark', 10)
    cyl(.12 * s, .4 * s, (x, y, z0 + .52 * s), shirt, 12, .09 * s); ball(.115 * s, (x, y, z0 + .84 * s), 'skin'); ball(.12 * s, (x, y + .02 * s, z0 + .88 * s), 'hair', (1, 1, .75))

# ---- camera first (the pins face it)
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 50; tgt = Vector((0, 1.5, 0)); cam.location = Vector((31, -35, 36))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (tgt - cam.location).length; cam.data.dof.aperture_fstop = .32
CZ = cam.rotation_euler.to_matrix() @ Vector((0, 0, 1))
def pin(label, x, y, ztop):
    z = ztop + 1.7; w = len(label) * .37 + .9; cyl(.035, 1.2, (x, y, ztop + .6), 'white', 8); ball(.14, (x, y, ztop + .05), 'purple')
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=cam.rotation_euler); o = bpy.context.object; o.scale = (w, 1.0, .08); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(M['white'])
    b = o.modifiers.new('b', 'BEVEL'); b.width = .035; b.segments = 3
    bpy.ops.object.text_add(location=Vector((x, y, z)) + CZ * .06, rotation=cam.rotation_euler); t = bpy.context.object; t.data.body = label; t.data.size = .52; t.data.extrude = .01; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.materials.append(M['ink'])

# ---- ground, roads, coast
P, B = 7.4, 6.0; G = range(-4, 5)
def coast(i, j): return j - i >= 3
box((400, 400, .1), (0, 0, -.05), 'road', 0)
for k in range(-5, 5):
    c = (k + .5) * P
    for t in range(-26, 27):
        if abs((t * 1.5) % P - P / 2) > .9: bb((.7, .09, .01), (t * 1.5, c, .006), 'line'); bb((.09, .7, .01), (c, t * 1.5, .006), 'line')
box((160, 9, .08), (-10.4, 10.4, .04), 'sand', 0, math.radians(45)); box((160, 60, .1), (-34, 34, .08), 'water', 0, math.radians(45))
for k in range(9): a = -22 + k * 5.5; cyl(.5, .05, (-12.6 + a * .707, 12.6 + a * .707, .1), ('purple', 'white', 'roof')[k % 3], 12, .02)  # parasols on the beach

# ---- landmarks: one per section
def studio(x, y):
    box((3.4, 3.4, 4.2), (x, y, 2.2), 'plaster'); windows(x, y, 3.4, 3.4, 4.2, .1, .3); box((2.4, 2.4, 1.6), (x - .2, y + .2, 5.1), 'plaster'); windows(x - .2, y + .2, 2.4, 2.4, 1.6, 4.3, .4)
    box((2.7, 2.7, .14), (x - .2, y + .2, 5.97), 'purple', .05); box((3.8, .8, .12), (x, y - 2.0, 1.2), 'purple', .04); cyl(.04, 1.4, (x - .2, y + .2, 6.7), 'wood', 6); return 6.2
def work(x, y):
    box((4.6, 3.0, 1.7), (x, y, .95), 'plaster'); bb((3.6, .05, 1.0), (x, y - 1.52, .75), 'glow'); bb((.05, 2.2, 1.0), (x + 2.32, y, .75), 'glow')
    o = cyl(1.55, 4.7, (x, y, 1.8), 'purple', 40); o.rotation_euler = (0, math.radians(90), 0); o.scale = (.55, 1, 1); return 2.75
def services(x, y):
    for k, (cl, h) in enumerate((('purple', 1.9), ('cream', 2.5), ('roof', 1.6))):
        px = x - 1.6 + k * 1.6; box((1.5, 2.4, h), (px, y, .1 + h / 2), 'plaster'); box((1.5, .7, .1), (px, y - 1.5, 1.05), cl, .03); bb((1.0, .05, .6), (px, y - 1.22, .55), 'glow'); box((1.56, 2.46, .1), (px, y, h + .12), cl, .03)
    bb((.05, 1.8, .5), (x + 2.37, y, .7), 'dark'); return 2.7
def how(x, y):
    box((4.2, 3.0, 1.6), (x, y, .9), 'cream'); windows(x, y, 4.2, 3.0, 1.2, .1, .25)
    for k in range(3): gable(1.3, 3.0, .7, (x - 1.4 + k * 1.4, y, 1.7), 'roof2', math.radians(90), .04)
    cyl(.28, 2.2, (x + 1.5, y + .9, 2.4), 'purple', 20, .22); cyl(.3, .12, (x + 1.5, y + .9, 3.5), 'white', 20); return 3.6
def pricing(x, y):
    cyl(1.3, 2.2, (x, y, 1.2), 'plaster', 40); cyl(1.75, .16, (x, y, 1.25), 'purple', 40); cyl(1.5, 1.2, (x, y, 2.9), 'purple', 40, .05)
    for a in range(8): bb((.3, .05, .5), (x + math.sin(a * .785) * 0, y - 1.31, .7), 'glow') if a == 0 else None
    bb((.05, .5, .5), (x + 1.31, y, .7), 'glow'); return 3.5
def about(x, y):
    box((B, B, .1), (x, y, .06), 'grass', .08); box((2.2, 1.8, 1.3), (x + .3, y + .5, .75), 'plaster'); gable(2.2, 1.8, .9, (x + .3, y + .5, 1.4), 'roof'); cyl(.14, .7, (x + .9, y + .8, 2.1), 'grey', 10)
    bb((.34, .05, .6), (x - .1, y - .41, .42), 'wood'); bb((.4, .05, .36), (x + .8, y - .41, .8), 'glow'); bb((.05, .4, .36), (x + 1.41, y + .5, .8), 'glow')
    for k in range(14): bb((.05, .05, .32), (x - 2.6 + k * .4, y - 2.5, .26), 'wood')
    bb((5.3, .04, .05), (x, y - 2.5, .34), 'wood')
    for (tx, ty) in [(-2, 1.8), (-1.9, -.4), (2.3, 2.1), (2.2, -1.2)]: tree(x + tx, y + ty, 1.0, PINK if R() < .5 else GREENS)
    return 2.4
def kind(x, y):
    cyl(1.7, 1.3, (x, y + .4, .75), 'plaster', 48); cyl(2.0, .14, (x, y + .4, 1.45), 'lilac', 48); cyl(1.0, .5, (x, y + .4, 1.75), 'plaster', 32); cyl(1.15, .1, (x, y + .4, 2.04), 'lilac', 32)
    for k in range(5): px, py = x - 2 + k * 1.0, y - 2.1 + (k % 2) * .5; cyl(.03, .7, (px, py, .45), 'wood', 6); cyl(.42, .22, (px, py, .85), ('purple', 'white')[k % 2], 12, .02); cyl(.2, .04, (px, py, .42), 'wood', 10)
    return 2.2
def contact(x, y):
    box((3.6, 2.6, 2.0), (x, y + .4, 1.1), 'cream'); windows(x, y + .4, 3.6, 2.6, 2.0, .1, .2); gable(3.6, 2.6, .8, (x, y + .4, 2.1), 'roof2', 0, .2)
    for k in range(4): cyl(.11, 1.6, (x - 1.2 + k * .8, y - 1.25, .9), 'white', 12)
    box((3.4, .6, .14), (x, y - 1.2, 1.77), 'white', .03); box((.42, .36, .9), (x + 2.2, y - 2.0, .57), 'purple', .09); return 3.0
LAND = {(0, 0): (studio, 'ONE-MAN DESIGN AGENCY'), (-1, 1): (work, 'WORK'), (1, -1): (services, 'MY SERVICES'), (-1, -1): (how, 'HOW I WORK'), (1, 1): (pricing, 'PRICING'), (-2, -1): (about, 'ABOUT ME'), (0, 1): (kind, 'KIND WORDS'), (2, 0): (contact, 'CONTACT')}

# ---- every block: a landmark, a park, or four ordinary buildings; street trees round the edge
for i in G:
    for j in G:
        if coast(i, j): continue
        x, y = i * P, j * P
        if (i, j) in LAND:
            fn, label = LAND[(i, j)]
            if fn is not about: box((B, B, .1), (x, y, .05), 'pave', .08)
            pin(label, x, y, fn(x, y))
        elif R() < .13:
            box((B, B, .1), (x, y, .06), 'grass', .08); cyl(1.0, .02, (x + .6, y - .4, .12), 'water', 24)
            for _ in range(9): tree(x + (R() - .5) * 5, y + (R() - .5) * 5, .8 + R() * .5, PINK if R() < .2 else GREENS)
            continue
        else:
            box((B, B, .1), (x, y, .05), 'pave', .08)
            for (lx, ly) in ((-1.45, -1.45), (1.45, -1.45), (-1.45, 1.45), (1.45, 1.45)):
                if R() < .1: tree(x + lx, y + ly, 1.1); continue
                w, d, h = 1.9 + R() * .7, 1.9 + R() * .7, random.choice((1.3, 1.3, 1.9, 1.9, 2.5, 3.1)); m = random.choice(('plaster', 'plaster', 'cream', 'grey')); cx, cy = x + lx, y + ly
                box((w, d, h), (cx, cy, .1 + h / 2), m); windows(cx, cy, w, d, h)
                if h < 2 and R() < .65: gable(w, d, .55 + R() * .3, (cx, cy, .1 + h), random.choice(('roof', 'roof2')), random.choice((0, math.radians(90))) if abs(w - d) < .15 else 0)
                else:
                    box((w + .08, d + .08, .12), (cx, cy, .1 + h + .04), m, .03)
                    if R() < .5: box((.6, .5, .35), (cx + (R() - .5) * .8, cy + (R() - .5) * .8, .1 + h + .25), 'grey', .03)
        for (tx, ty) in ((-2.75, -2.75), (2.75, -2.75), (-2.75, 2.75), (2.75, 2.75), (0, -2.8), (2.8, 0)):
            if R() < .7: tree(x + tx, y + ty, .65 + R() * .2, PINK if R() < .08 else GREENS)

# ---- life: the main character outside the studio, passers-by, cars
person(1.0, -2.55, 'purple', 1.5, .1, True); cyl(.5, .02, (1.0, -2.55, .112), 'purple', 32); cyl(.4, .022, (1.0, -2.55, .113), 'white', 32)
for _ in range(60):
    i, j = random.choice(G), random.choice(G)
    if not coast(i, j): person(i * P + (R() - .5) * 5.4, j * P + random.choice((-2.8, 2.8)), random.choice(('white', 'cream', 'roof', 'lilac')), .8)
for _ in range(16):
    k = random.choice(range(-4, 4)); c = (k + .5) * P; t = (R() - .5) * 50; col = random.choice(('purple', 'white', 'cream', 'roof2'))
    if R() < .5: box((1.1, .55, .4), (t, c + .3, .26), col, .1); box((.55, .5, .28), (t - .1, c + .3, .55), col, .08)
    else: box((.55, 1.1, .4), (c + .3, t, .26), col, .1); box((.5, .55, .28), (c + .3, t - .1, .55), col, .08)

for m, (V, F) in BATCH.items():
    me = bpy.data.meshes.new('batch_' + m); me.from_pydata(V, [], F); o = bpy.data.objects.new('batch_' + m, me); S.collection.objects.link(o); me.materials.append(M[m])
me = bpy.data.meshes.new('flock'); me.from_pydata(FV, [], FF); fo = bpy.data.objects.new('flock', me); S.collection.objects.link(fo); ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'FACE'); ca.data.foreach_set('color', [v for c in FC for v in (*c, 1)])
fm = bpy.data.materials.new('flock'); fm.use_nodes = True; nt = fm.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'c'; nt.links.new(at.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(fm)
print('flock chunks', len(FC) // 6, 'objects', len(bpy.data.objects))

bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.data.energy = 3.8; sun.data.angle = math.radians(5); sun.data.color = (1, .93, .82); sun.rotation_euler = (math.radians(55), 0, math.radians(-62))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.9, .9, .93, 1); bg.inputs[1].default_value = .75
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type != 'CPU'
    S.cycles.device = 'GPU'
except Exception as ex: print('GPU off:', ex)
S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.render.resolution_x = W; S.render.resolution_y = int(W * .68); S.render.filepath = OUT; S.view_settings.view_transform = 'AgX'
bpy.ops.render.render(write_still=True)
