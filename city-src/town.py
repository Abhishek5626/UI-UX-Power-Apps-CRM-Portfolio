# Miniature town that fills the whole frame (layout after learnwithzero.com's map: dense blocks, coast, one landmark per section with a pin).
# Look after "Little Creations": flock trees, earthy plaster and terracotta, soft sun, slight tilt-shift.
# Run: blender -b -P town.py -- <out.png> [samples] [width]
import bpy, sys, math, random
from mathutils import Vector, Euler, Quaternion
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
C = dict(plaster='f4ecdc', cream='ecdcc0', blush='efd9cc', grey='d9cfc0', roof='dba98c', roof2='a8b597', roof3='ead9b8', wood='8a6a48', woodl='e6c9a0', gold='d8b46a', grass='9aaa62', sand='ecd9ae',
         pave='f1e6cd', road='cbb999', line='fbf6ea', tarmac='7d7770', leaf='4a5626', blossom='c99aa0', skin='e2ad88', hair='2c2420', ink='2a2533', yellow='f2c44e', poha='f3cf4a', red='d9544a', sky='8dbbd8', pink='eea5b5', sage='a8b597', peach='e9b99c')
M = {k: mat(k, v) for k, v in C.items()}
M.update(purple=mat('purple', 'b9a8f0', .5), lilac=mat('lilac', 'dcd3f8', .5), white=mat('white', 'fbf8f1', .5), glow=mat('glow', 'ffd49a', .4, 'ffbf70', 2.0), glass=mat('glass', 'f0d6a2', .15, 'ffcf8a', .5), water=mat('water', '8fc3c9', .12))
def box(size, loc, m, bevel=.04, rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rz)); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def cyl(r, h, loc, m, verts=24, r2=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, location=loc, vertices=verts); o = bpy.context.object; o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def ball(r, loc, m, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20, ring_count=10); o = bpy.context.object; o.scale = sc; o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def gable(w, d, h, loc, m, rz=0, over=.12, k=1):
    a, b = w / 2 + over, d / 2 + over; v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a * k, 0, h), (a * k, 0, h)]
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
def windows(cx, cy, w, d, h, z0=.1, lit=.35):
    f = 0
    while .45 + f * .62 + .3 < h:
        z = z0 + .45 + f * .62; n = max(1, int(w / .55)); k = max(1, int(d / .55))
        for i in range(n): px = cx + (i - (n - 1) / 2) * (w / n); bb((.38, .03, .42), (px, cy - d / 2 - .008, z), 'white'); bb((.3, .03, .34), (px, cy - d / 2 - .022, z), 'glow' if R() < lit else 'glass')
        for i in range(k): py = cy + (i - (k - 1) / 2) * (d / k); bb((.03, .38, .42), (cx + w / 2 + .008, py, z), 'white'); bb((.03, .3, .34), (cx + w / 2 + .022, py, z), 'glow' if R() < lit else 'glass')
        f += 1
def grp(objs, loc, rot=(0, 0, 0)):  # build a prop round the origin, then place and turn it as one
    e = bpy.data.objects.new('g', None); S.collection.objects.link(e)
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = rot; return e
def tri(pts, m):
    me = bpy.data.meshes.new('tri'); me.from_pydata(pts, [], [tuple(range(len(pts)))]); o = bpy.data.objects.new('tri', me); S.collection.objects.link(o); me.materials.append(M[m]); return o
def rx(o, a=math.pi / 2): o.rotation_euler = (a, 0, 0); return o
ROOFS = ('roof', 'roof', 'roof2', 'roof2', 'roof3')
def house(cx, cy, low=False):  # six ordinary variants
    v = random.choice((0, 2) if low else (0, 0, 1, 1, 2, 3, 4, 5)); wm = random.choice(('plaster', 'plaster', 'cream', 'blush')); rm = random.choice(ROOFS); w, d = 1.9 + R() * .6, 1.9 + R() * .6
    if v == 0:  # gabled cottage
        h = 1.2 + R() * .6; box((w, d, h), (cx, cy, .1 + h / 2), wm); windows(cx, cy, w, d, h); rh = .6 + R() * .35
        if R() < .5: gable(w, d, rh, (cx, cy, .1 + h), rm)
        else: gable(d, w, rh, (cx, cy, .1 + h), rm, math.pi / 2)
        if R() < .4: box((.26, .26, .7), (cx + .4, cy + .3, .1 + h + .45), 'blush', .02)
    elif v == 1:  # flat-roofed apartment block
        h = random.choice((2.5, 3.1, 3.7)); box((w, d, h), (cx, cy, .1 + h / 2), wm); windows(cx, cy, w, d, h); box((w + .1, d + .1, .14), (cx, cy, .1 + h + .05), rm, .03)
        if R() < .6: box((.6, .5, .35), (cx + (R() - .5) * .8, cy + (R() - .5) * .8, .1 + h + .28), wm, .03)
    elif v == 2:  # hip or pyramid roof
        h = 1.5 + R() * .7; box((w, d, h), (cx, cy, .1 + h / 2), wm); windows(cx, cy, w, d, h); gable(w, d, .7 + R() * .3, (cx, cy, .1 + h), rm, 0, .14, random.choice((0, .45)))
    elif v == 3:  # L-shape: tall wing plus low side wing
        h, w2 = 1.9, w * .62; ax = cx - (w - w2) / 2; box((w2, d, h), (ax, cy, .1 + h / 2), wm); windows(ax, cy, w2, d, h); gable(d, w2, .7, (ax, cy, .1 + h), rm, math.pi / 2)
        h2, w3, d3 = 1.25, w - w2, d * .6; bx, by = cx + w / 2 - w3 / 2, cy - (d - d3) / 2; box((w3, d3, h2), (bx, by, .1 + h2 / 2), wm); windows(bx, by, w3, d3, h2); gable(w3, d3, .5, (bx, by, .1 + h2), rm, 0, .08)
    elif v == 4:  # tall narrow townhouse
        w, d, h = 1.5, 2.0, 3.1 + R() * .8; box((w, d, h), (cx, cy, .1 + h / 2), wm); windows(cx, cy, w, d, h); gable(d, w, 1.0, (cx, cy, .1 + h), rm, math.pi / 2, .08); box((.24, .24, .8), (cx + .3, cy + .5, .1 + h + .6), 'blush', .02)
    else:  # round tower house
        r, h = .95, 1.8 + R() * .9; cyl(r, h, (cx, cy, .1 + h / 2), wm, 28); cyl(r + .18, 1.1, (cx, cy, .1 + h + .55), rm, 28, 0); z = .65
        while z + .4 < h: bb((.3, .04, .34), (cx, cy - r - .01, z), 'glow'); bb((.04, .3, .34), (cx + r + .01, cy, z), 'glass'); z += .62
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
        for lx in (-.055, .055): cyl(.04 * s, .34 * s, (x + lx * s, y, z0 + .17 * s), 'ink', 10)
    cyl(.12 * s, .4 * s, (x, y, z0 + .52 * s), shirt, 12, .09 * s); ball(.115 * s, (x, y, z0 + .84 * s), 'skin'); ball(.12 * s, (x, y + .02 * s, z0 + .88 * s), 'hair', (1, 1, .75))

# ---- camera first (the pins face it)
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 50; tgt = Vector((0, 1.5, 0)); cam.location = Vector((31, -35, 36))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (tgt - cam.location).length; cam.data.dof.aperture_fstop = .17
CM = cam.rotation_euler.to_matrix(); CX = CM @ Vector((1, 0, 0)); CZ = CM @ Vector((0, 0, 1)); FACE = math.radians(40.3)  # FACE: turn a prop's -Y side to the camera
def Pt(x, y, a, b): return (x + a * .762 + b * .647, y + a * .647 - b * .762)  # a = screen-right, b = toward camera
def pin(label, x, y, ztop, dot, k=1.3):  # white pill, dark text, colour dot
    tw = len(label) * .36 * k; w = tw + 1.6 * k; c = Vector((x, y, ztop + .7 + .5 * k)); cyl(.04, .7, (x, y, ztop + .35), 'white', 8); ps = []
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=cam.rotation_euler); o = bpy.context.object; o.scale = (w - k, k, .08); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(M['white']); ps.append(o)
    for s_ in (-1, 1): bpy.ops.mesh.primitive_cylinder_add(radius=k / 2, depth=.08, vertices=40, location=c + CX * s_ * (w - k) / 2, rotation=cam.rotation_euler); o = bpy.context.object; o.data.materials.append(M['white']); bpy.ops.object.shade_smooth(); ps.append(o)
    bpy.ops.mesh.primitive_cylinder_add(radius=.19 * k, depth=.04, vertices=24, location=c + CX * (-w / 2 + .55 * k) + CZ * .05, rotation=cam.rotation_euler); o = bpy.context.object; o.data.materials.append(M[dot]); ps.append(o)
    bpy.ops.object.text_add(location=c + CX * .3 * k + CZ * .06, rotation=cam.rotation_euler); t = bpy.context.object; t.data.body = label; t.data.size = .52 * k; t.data.extrude = .01; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.materials.append(M['ink']); ps.append(t)
    for o in ps: o.visible_shadow = False

# ---- ground, roads, coast (sea kept to a thin top band, with a pier, lighthouse and boats)
P, B = 7.4, 6.0; G = range(-4, 5)
def coast(i, j): return j - i >= 4
box((400, 400, .1), (0, 0, -.05), 'road', 0)
for k in range(-5, 5):
    c = (k + .5) * P
    for t in range(-26, 27):
        if abs((t * 1.5) % P - P / 2) > .9: bb((.7, .09, .01), (t * 1.5, c, .006), 'line'); bb((.09, .7, .01), (c, t * 1.5, .006), 'line')
box((160, 9, .08), (-16, 16, .04), 'sand', 0, math.radians(45)); box((160, 60, .1), (-40.2, 40.2, .08), 'water', 0, math.radians(45))
for k in range(11): a = -27 + k * 5.5; cyl(.5, .05, (-15.6 + a * .707, 15.6 + a * .707, .1), ('peach', 'white', 'sage')[k % 3], 12, .02)  # parasols on the beach
box((1.3, 9, .12), (-28.8, 14.6, .4), 'wood', .03, math.radians(45))
for k in range(5): cyl(.09, .5, (-25.9 - k * 1.45, 11.7 + k * 1.45, .2), 'wood', 8)
lx, ly = -14.5, 22.5; cyl(1.3, .3, (lx, ly, .2), 'grey', 20, 1.0); cyl(.62, 2.8, (lx, ly, 1.7), 'white', 24, .42); cyl(.56, .55, (lx, ly, 1.5), 'red', 24, .51); cyl(.62, .1, (lx, ly, 3.15), 'ink', 24); cyl(.34, .45, (lx, ly, 3.42), 'glow', 12); cyl(.48, .45, (lx, ly, 3.87), 'red', 24, 0)
for (sx, sy) in ((-25, 19), (-17, 28), (-9, 33)): box((1.3, .55, .3), (sx, sy, .25), 'white', .1, .6); cyl(.03, 1.2, (sx, sy, .9), 'wood', 6); tri([(sx, sy, 1.5), (sx, sy, .5), (sx + .6, sy + .4, .5)], 'white')

# ---- landmarks: one giant icon prop each; every function returns (dx, dy, top) for its sign
def studio(x, y):  # tower with a giant pencil leaning on the roof
    box((3.4, 3.4, 3.4), (x, y, 1.8), 'plaster'); windows(x, y, 3.4, 3.4, 3.4, .1, .55); box((3.6, 3.6, .14), (x, y, 3.57), 'purple', .05)
    box((2.4, 2.4, 1.3), (x - .3, y + .3, 4.29), 'plaster'); windows(x - .3, y + .3, 2.4, 2.4, 1.3, 3.64, .7); box((2.6, 2.6, .14), (x - .3, y + .3, 5.0), 'purple', .05); box((3.8, .8, .12), (x, y - 2.0, 1.2), 'purple', .04)
    for s_ in (-1.7, 1.7): cyl(.05, 1.1, (x + s_, y - 2.3, .65), 'white', 8)
    p = [cyl(.4, .35, (0, 0, .175), 'pink', 10), cyl(.43, .25, (0, 0, .475), 'grey', 10), cyl(.4, 2.2, (0, 0, 1.7), 'yellow', 10), cyl(.4, .65, (0, 0, 3.12), 'woodl', 10, .13), cyl(.13, .22, (0, 0, 3.55), 'ink', 10, 0)]
    grp(p, (x - .7, y + .1, 5.07), Quaternion((.647, -.762, 0), math.radians(-24)).to_euler()); return (1.5, 1.3, 8.0)
def work(x, y):  # gallery: framed pictures on the walls, one giant canvas on the roof
    box((4.8, 2.8, 2.0), (x, y + .6, 1.1), 'white'); box((5.0, 3.0, .16), (x, y + .6, 2.18), 'purple', .05)
    for k, c in enumerate(('peach', 'sage', 'sky')): px = x - 1.5 + k * 1.5; box((1.2, .1, 1.4), (px, y - .83, 1.1), 'gold', .02); box((.95, .1, 1.15), (px, y - .87, 1.1), c, 0); ball(.25, (px + .1, y - .9, 1.2), ('yellow', 'white', 'peach')[k], (1, .3, 1))
    box((.1, 1.4, 1.4), (x + 2.43, y + .6, 1.1), 'gold', .02); box((.1, 1.15, 1.15), (x + 2.47, y + .6, 1.1), 'pink', 0)
    f = [box((3.4, .18, 2.5), (0, 0, 1.45), 'gold', .04), box((2.9, .1, 2.0), (0, -.08, 1.45), 'white', 0), box((1.3, .08, 1.0), (-.6, -.12, 1.15), 'peach', 0), rx(cyl(.6, .08, (.55, -.13, 1.7), 'purple', 32)), rx(cyl(.3, .08, (-.75, -.15, 2.0), 'yellow', 24)), box((1.1, .08, .3), (.7, -.12, .75), 'sage', 0)]
    f += [cyl(.06, .3, (s_, 0, .1), 'wood', 8) for s_ in (-1.2, 1.2)]; grp(f, (x - .3, y + .9, 2.26), (math.radians(-6), 0, FACE)); return (-2.6, -1.0, 4.6)
def how(x, y):  # workshop: drafting board of sticky notes and a giant ruler
    box((4.2, 2.6, 1.7), (x - .3, y + 1.2, .95), 'cream'); windows(x - .3, y + 1.2, 4.2, 2.6, 1.7, .1, .5)
    for k in range(3): gable(2.6, 1.4, .6, (x - 1.7 + k * 1.4, y + 1.2, 1.8), 'roof2', math.pi / 2, .03)
    b = [box((3.8, .16, 2.9), (0, 0, 2.45), 'white', .04), box((4.0, .2, .14), (0, 0, .95), 'wood', .02), box((2.7, .05, .07), (0, -.1, 3.1), 'ink', 0), box((2.7, .05, .07), (0, -.1, 1.9), 'ink', 0)] + [cyl(.07, 1.0, (s_, .05, .5), 'wood', 8) for s_ in (-1.5, 1.5)]
    for k, c in enumerate(('yellow', 'pink', 'purple', 'sage', 'peach', 'sky')): b.append(box((.8, .08, .8), (-1.2 + (k % 3) * 1.2, -.12, 3.1 - (k // 3) * 1.2), c, .02))
    bx, by = Pt(x, y, .5, 1.5); grp(b, (bx, by, .1), (math.radians(-10), 0, FACE))
    r = [box((.75, .12, 4.6), (0, 0, 2.3), 'yellow', .03)] + [box((.36 if k % 2 == 0 else .2, .04, .05), (.37 - (.18 if k % 2 == 0 else .1), -.07, .3 + k * .4), 'ink', 0) for k in range(11)]
    rx_, ry = Pt(x, y, -2.3, 1.2); grp(r, (rx_, ry, .1), (0, math.radians(7), FACE)); return (.4, -.4, 4.5)
def travel(x, y):  # two blocks: runway, plane lifting off, control tower, five pennants for five countries
    cy = y - P / 2; box((B, B + P, .1), (x, cy, .06), 'grass', .08); box((2.3, 12.6, .04), (x - 1.2, cy, .13), 'tarmac', .02)
    for k in range(-4, 5): bb((.12, .6, .01), (x - 1.2, cy + k * 1.1, .156), 'line')
    for e in (-1, 1):
        for k in range(4): bb((.25, .8, .01), (x - 1.8 + k * .4, cy + e * 5.6, .156), 'line')
    p = [rx(cyl(.55, 3.6, (0, 0, 0), 'white', 20)), ball(.55, (0, -1.8, 0), 'white', (1, 1.6, 1)), rx(cyl(.55, 1.5, (0, 2.55, .13), 'white', 20, .14), -math.pi / 2), ball(.3, (0, -2.0, .22), 'ink', (.9, 1.2, .5)),
         box((5.4, 1.1, .12), (0, -.1, -.15), 'white', .05), box((.12, .9, 1.2), (0, 2.75, .8), 'purple', .05), box((2.0, .6, .1), (0, 2.85, .3), 'white', .04), box((.9, 1.1, .13), (-2.3, -.1, -.15), 'purple', .05), box((.9, 1.1, .13), (2.3, -.1, -.15), 'purple', .05)]
    p += [rx(cyl(.22, .8, (s_, -.4, -.42), 'purple', 12)) for s_ in (-1.3, 1.3)]; grp(p, (x - 1.2, cy - 2.2, 2.5), (math.radians(-13), 0, 0))
    tx, ty = x + 1.7, cy + .3; cyl(.5, 3.4, (tx, ty, 1.8), 'plaster', 16, .4); cyl(.72, .75, (tx, ty, 3.87), 'glow', 8, .98); cyl(1.08, .14, (tx, ty, 4.3), 'purple', 8); cyl(.03, .7, (tx, ty, 4.7), 'ink', 6); ball(.09, (tx, ty, 5.05), 'red')
    box((1.8, 3.0, 1.1), (x + 1.9, cy + 3.6, .65), 'plaster'); box((2.0, 3.2, .12), (x + 1.9, cy + 3.6, 1.26), 'purple', .04); bb((1.3, .05, .5), (x + 1.9, cy + 2.08, .7), 'glow'); bb((.05, 2.4, .5), (x + 2.82, cy + 3.6, .7), 'glow')
    for k in range(5): fy = cy - 1.8 - k * .9; cyl(.03, 1.3, (x + 1.5, fy, .75), 'white', 6); bb((.04, .5, .32), (x + 1.5, fy - .27, 1.22), ('red', 'yellow', 'sky', 'sage', 'pink')[k])
    return (1.7, -P / 2 + .3, 5.0)
def about(x, y):  # HOME stays the cottage
    box((B, B, .1), (x, y, .06), 'grass', .08); box((2.6, 2.1, 1.5), (x + .3, y + .5, .85), 'plaster'); gable(2.6, 2.1, 1.0, (x + .3, y + .5, 1.6), 'roof'); cyl(.16, .8, (x + 1.0, y + .9, 2.3), 'blush', 10)
    bb((.4, .05, .7), (x - .2, y - .56, .47), 'wood'); bb((.45, .05, .4), (x + .9, y - .56, .9), 'glow'); bb((.05, .45, .4), (x + 1.61, y + .5, .9), 'glow')
    for k in range(14): bb((.05, .05, .32), (x - 2.6 + k * .4, y - 2.5, .26), 'wood')
    bb((5.3, .04, .05), (x, y - 2.5, .34), 'wood')
    for (tx, ty) in [(-2, 1.8), (-1.9, -.4), (2.3, 2.1), (2.2, -1.2)]: tree(x + tx, y + ty, 1.0, PINK if R() < .5 else GREENS)
    return (.3, .5, 2.7)
def poha(x, y):  # striped stall carrying a giant steaming bowl of yellow poha
    for k in range(8): box((.47, 2.6, 1.1), (x - 1.61 + k * .46, y, .65), ('purple', 'white')[k % 2], .03)
    box((4.0, 2.9, .12), (x, y, 1.25), 'white', .04); cyl(.75, .22, (x, y, 1.42), 'white', 32); cyl(.9, 1.3, (x, y, 2.18), 'white', 48, 1.9); cyl(1.96, .1, (x, y, 2.85), 'white', 48); ball(1.82, (x, y, 2.85), 'poha', (1, 1, .44))
    for _ in range(46): a, rr = R() * 6.28, R() ** .5 * 1.5; ball(.06 + R() * .05, (x + math.cos(a) * rr, y + math.sin(a) * rr, 2.85 + .8 * (1 - (rr / 1.82) ** 2) ** .5), random.choice(('leaf', 'grass', 'red', 'wood', 'white')))
    for s_ in range(3):
        for k in range(12): ball(.13 - .005 * k, (x - .6 + s_ * .6 + .2 * math.sin(k * .6 + s_ * 2), y, 3.85 + k * .13), 'white')
    person(x + 2.4, y - 2.3, 'sage', 1.1, .1, True); return (0, 0, 5.4)
def arcade(x, y):  # generic arcade cabinet with a pixel heart, plus a giant joystick
    box((2.4, 2.0, 1.9), (x - .5, y + .3, 1.05), 'purple', .06); box((2.4, 1.0, .3), (x - .5, y - .9, 1.95), 'lilac', .05); box((2.4, 1.5, 2.0), (x - .5, y + .55, 3.0), 'purple', .06); box((2.0, .08, 1.5), (x - .5, y - .22, 3.0), 'ink', .02)
    for r, row in enumerate(('01010', '11111', '11111', '01110', '00100')):
        for c, ch in enumerate(row):
            if ch == '1': bb((.2, .04, .2), (x - .94 + c * .22, y - .28, 3.45 - r * .22), 'glow')
    box((2.6, 1.7, .7), (x - .5, y + .5, 4.35), 'yellow', .06); bb((2.2, .04, .4), (x - .5, y - .37, 4.35), 'glow'); cyl(.07, .5, (x - 1.0, y - .9, 2.35), 'ink', 8); ball(.2, (x - 1.0, y - .9, 2.65), 'red'); cyl(.14, .08, (x - .2, y - .9, 2.13), 'red', 12); cyl(.14, .08, (x + .2, y - .9, 2.13), 'yellow', 12)
    jx, jy = x + 1.9, y - 1.7; box((1.5, 1.5, .5), (jx, jy, .35), 'ink', .1); cyl(.5, .1, (jx, jy, .62), 'lilac', 24); cyl(.11, 1.5, (jx, jy, 1.35), 'white', 12); ball(.45, (jx, jy, 2.3), 'red'); return (-.5, .5, 4.7)
def hello(x, y):  # big envelope and a red postbox
    ex, ey = x - .5, y + .7; box((4.6, 1.1, .4), (ex, ey, .3), 'cream', .05, FACE)
    e = [box((4.4, .3, 3.0), (0, 0, 1.5), 'white', .06), tri([(-2.15, -.17, 2.95), (2.15, -.17, 2.95), (0, -.17, 1.35)], 'lilac'), ball(.3, (0, -.2, 1.5), 'red', (1, .3, 1))]; grp(e, (ex, ey, .5), (math.radians(-8), 0, FACE))
    px, py = Pt(x, y, 1.7, 2.0); cyl(.58, .16, (px, py, .18), 'ink', 24); cyl(.5, 2.1, (px, py, 1.3), 'red', 24); cyl(.57, .1, (px, py, 2.35), 'red', 24); ball(.5, (px, py, 2.38), 'red', (1, 1, .6)); box((.5, .06, .1), (px + .647 * .5, py - .762 * .5, 1.95), 'ink', 0, FACE)
    return (-2.4, -.9, 3.7)
def plaza(x, y):  # clear square in front of the studio: the main character with a floating marker
    cyl(2.6, .02, (x, y, .11), 'lilac', 48); cyl(2.3, .024, (x, y, .112), 'white', 48); px, py = x - .3, y + .3; person(px, py, 'yellow', 3.75, .12, True); cyl(0, .85, (px, py, 4.75), 'purple', 20, .45); ball(.2, (px, py, 5.45), 'purple')
    for s_ in (-1, 1): box((1.3, .4, .3), (x + s_ * 2.2, y - 2.4, .27), 'wood', .04)
LAND = {(0, 0): (studio, 'MY STUDIO', 'purple'), (1, -1): (plaza, None, None), (-1, 0): (work, 'MY WORK', 'peach'), (-1, -1): (travel, 'TRAVEL', 'sky'), (2, 1): (how, 'HOW I WORK', 'sage'), (1, 3): (arcade, 'ARCADE', 'pink'),
        (-3, 0): (about, 'HOME', 'roof'), (0, 2): (poha, "MIMI'S POHA", 'yellow'), (2, 0): (hello, 'SAY HELLO', 'red')}
SKIP = {(-1, -2)}  # second runway block
FRONT = {(i + 1, j - 1) for (i, j) in list(LAND) + list(SKIP)}  # the block between a landmark and the camera stays low

# ---- every block: a landmark, a park, or four ordinary buildings; street trees round the edge
for i in G:
    for j in G:
        if coast(i, j) or (i, j) in SKIP: continue
        x, y = i * P, j * P; low = (i, j) in FRONT
        if (i, j) in LAND:
            fn, label, dot = LAND[(i, j)]
            if fn not in (about, travel): box((B, B, .1), (x, y, .05), 'pave', .08)
            r = fn(x, y)
            if label: pin(label, x + r[0], y + r[1], r[2], dot)
            if fn in (travel, plaza): continue
        elif not low and R() < .22:
            box((B, B, .1), (x, y, .06), 'grass', .08); cyl(1.0, .02, (x + .6, y - .4, .12), 'water', 24)
            for _ in range(9): tree(x + (R() - .5) * 5, y + (R() - .5) * 5, .8 + R() * .5, PINK if R() < .2 else GREENS)
            continue
        else:
            g = R() < .3; box((B, B, .1), (x, y, .05), 'grass' if g else 'pave', .08)
            for (lx, ly) in ((-1.45, -1.45), (1.45, -1.45), (-1.45, 1.45), (1.45, 1.45)):
                if R() < (.3 if g else .12): tree(x + lx, y + ly, 1.1); continue
                house(x + lx, y + ly, low)
        for (tx, ty) in ((-2.75, -2.75), (2.75, -2.75), (-2.75, 2.75), (2.75, 2.75), (0, -2.8), (2.8, 0)):
            if R() < .7: tree(x + tx, y + ty, .65 + R() * .2, PINK if R() < .08 else GREENS)

# ---- life: passers-by and cars (kept off the sea, the runway and the landmark lots)
for _ in range(60):
    i, j = random.choice(G), random.choice(G)
    if not coast(i, j) and (i, j) not in LAND and (i, j) not in SKIP: person(i * P + (R() - .5) * 5.4, j * P + random.choice((-2.8, 2.8)), random.choice(('white', 'cream', 'roof', 'sage')), .8)
for _ in range(20):
    k = random.choice(range(-4, 4)); c = (k + .5) * P; t = (R() - .5) * 50; col = random.choice(('sage', 'white', 'cream', 'peach', 'yellow')); hz = R() < .5; px, py = (t, c + .3) if hz else (c + .3, t)
    if py - px > 24 or (abs(px + 7.4) < 3.8 and abs(py + 11.1) < 1.2): continue
    if hz: box((1.1, .55, .4), (px, py, .26), col, .1); box((.55, .5, .28), (px - .1, py, .55), col, .08)
    else: box((.55, 1.1, .4), (px, py, .26), col, .1); box((.5, .55, .28), (px, py - .1, .55), col, .08)

for m, (V, F) in BATCH.items():
    me = bpy.data.meshes.new('batch_' + m); me.from_pydata(V, [], F); o = bpy.data.objects.new('batch_' + m, me); S.collection.objects.link(o); me.materials.append(M[m])
me = bpy.data.meshes.new('flock'); me.from_pydata(FV, [], FF); fo = bpy.data.objects.new('flock', me); S.collection.objects.link(fo); ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'FACE'); ca.data.foreach_set('color', [v for c in FC for v in (*c, 1)])
fm = bpy.data.materials.new('flock'); fm.use_nodes = True; nt = fm.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'c'; nt.links.new(at.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(fm)
print('flock chunks', len(FC) // 6, 'objects', len(bpy.data.objects))

bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.data.energy = 3.6; sun.data.angle = math.radians(11); sun.data.color = (1, .87, .7); sun.rotation_euler = (math.radians(59), 0, math.radians(-62))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.96, .9, .84, 1); bg.inputs[1].default_value = .8
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type != 'CPU'
    S.cycles.device = 'GPU'
except Exception as ex: print('GPU off:', ex)
S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.render.resolution_x = W; S.render.resolution_y = int(W * .68); S.render.filepath = OUT; S.view_settings.view_transform = 'AgX'
bpy.ops.render.render(write_still=True)
