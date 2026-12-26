# First-draft miniature city: each portfolio section is a building; clean clay shapes, lavender accents, warm windows.
# Run: blender -b -P city.py -- <out.png> [samples] [width]
import bpy, sys, math, random
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'city.png'; SAMPLES = int(argv[1]) if len(argv) > 1 else 48; W = int(argv[2]) if len(argv) > 2 else 1280
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def mat(name, col, rough=.55, emit=None, strength=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength
    return m
def hx(h): return tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4))
M = dict(white=mat('white', hx('e4e2ea')), ground=mat('ground', hx('d3d1dc')), road=mat('road', hx('a9a7b6')), line=mat('line', hx('ffffff')),
         purple=mat('purple', hx('7a5cf5'), .4), lilac=mat('lilac', hx('b9a8ff'), .45), dark=mat('dark', hx('3a3550')), tree=mat('tree', hx('c9bff2'), .7),
         glow=mat('glow', hx('ffd9a0'), .3, hx('ffb45a'), 3.2), skin=mat('skin', hx('e9b48f')), hair=mat('hair', hx('2a2233')), sign=mat('sign', hx('ffffff'), .4))

def box(name, size, loc, m, bevel=.04, rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rot)); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 4
    o.data.materials.append(M[m] if isinstance(m, str) else m); bpy.ops.object.shade_smooth(); return o
def cyl(name, r, h, loc, m, verts=32, bevel=.02):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=verts); o = bpy.context.object; o.name = name
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def ball(name, r, loc, m, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16); o = bpy.context.object; o.name = name; o.scale = sc
    o.data.materials.append(M[m]); bpy.ops.object.shade_smooth(); return o
def text(s, loc, size, m, rot=(math.radians(90), 0, 0), extrude=.02, align='CENTER'):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.object; o.data.body = s; o.data.size = size; o.data.extrude = extrude
    o.data.align_x = align; o.data.align_y = 'CENTER'; o.data.materials.append(M[m]); return o
def tree(x, y, s=1):
    cyl('trunk', .05 * s, .5 * s, (x, y, .25 * s), 'white', 12, 0)
    ball('crown', .32 * s, (x, y, .62 * s), 'tree', (1, 1, 1.1)); ball('crown2', .22 * s, (x + .16 * s, y + .05, .5 * s), 'tree')
def windows(x, y, z0, w, floors, cols, face='front', depth=0, lit=()):
    # rows of recessed windows on the front (-y) or side (+x) face
    for f in range(floors):
        for c in range(cols):
            u = (c - (cols - 1) / 2) * (w / cols)
            m = 'glow' if (f, c) in lit else 'dark'
            if face == 'front': box('win', (w / cols * .62, .04, .34), (x + u, y - depth - .005, z0 + f * .62), m, .008)
            else: box('win', (.04, w / cols * .62, .34), (x + depth + .005, y + u, z0 + f * .62), m, .008)
def sign(label, x, y, z, w=None, size=.2):
    w = w or (len(label) * size * .62 + .3)
    box('signboard', (w, .07, size * 1.9), (x, y, z), 'purple', .03); text(label, (x, y - .045, z), size, 'sign')

# ---- ground: one plate, a cross of roads, pavements
box('ground', (90, 90, .4), (0, 0, -.2), 'ground', 0)
box('roadX', (90, 2.2, .02), (0, 0, .011), 'road', 0); box('roadY', (2.2, 90, .016), (0, 0, .008), 'road', 0)
for i in range(-30, 31):
    if abs(i) > 1:
        box('dash', (.5, .06, .004), (i * 1.0, 0, .024), 'line', 0); box('dash', (.06, .5, .004), (0, i * 1.0, .024), 'line', 0)
for sx in (-1, 1):
    for k in range(5):  # zebra crossings on the four arms
        box('zebra', (.16, .9, .004), (sx * 1.55, -.72 + k * .36 - .0, .024), 'line', 0, 0) if False else None
        box('zebra', (.5, .14, .004), (sx * 1.6, -.8 + k * .4, .024), 'line', 0); box('zebra', (.14, .5, .004), (-.8 + k * .4, sx * 1.6, .024), 'line', 0)
for sx in (-1, 1):
    for sy in (-1, 1):  # four raised blocks with rounded kerbs
        box('block', (11.2, 11.2, .12), (sx * 6.9, sy * 6.9, .06), 'white', .12)

# ---- the buildings: one per section of the portfolio
# 1. Studio HQ ("One-man design agency") - back left, the tallest
x, y = -4.6, 4.8
box('hq', (3.4, 3.0, 3.2), (x, y, 1.72), 'white', .06); box('hq_top', (2.4, 2.0, .7), (x - .3, y + .3, 3.67), 'white', .05); box('hq_awn', (3.6, .5, .1), (x, y - 1.7, 1.2), 'purple', .03)
windows(x, y, 1.85, 3.0, 3, 5, 'front', 1.5, {(0, 1), (1, 3), (2, 0)}); windows(x, y, 1.85, 2.6, 3, 4, 'side', 1.7, {(1, 1)})
box('hq_door', (.7, .05, .95), (x, y - 1.505, .6), 'glow', .01); sign('ONE-MAN DESIGN AGENCY', x, y - 1.56, 3.05, 3.2, .17)
# 2. Services - a row of three little shops, front left
x, y = -5.2, -4.4
for k, (lab, col) in enumerate((('UI / UX', 'purple'), ('AI', 'lilac'), ('MOTION', 'purple'))):
    px = x - 1.5 + k * 1.5
    box('shop', (1.4, 1.8, 1.5 + (k % 2) * .3), (px, y, .87 + (k % 2) * .15), 'white', .05); box('shop_awn', (1.4, .55, .08), (px, y - 1.1, 1.05), col, .03)
    box('shop_win', (.9, .05, .6), (px, y - .905, .6), 'glow', .01); text(lab, (px, y - .93, 1.32 + (k % 2) * .3), .15, 'dark')
sign('MY SERVICES', x, y - .95, 2.25, 2.3, .2)
# 3. Work / projects - a gallery with a big glowing front, back right
x, y = 4.8, 4.6
box('gal', (4.0, 2.8, 2.0), (x, y, 1.12), 'white', .06); box('gal_roof', (4.3, 3.1, .16), (x, y, 2.2), 'lilac', .05)
box('gal_glass', (3.2, .05, 1.2), (x, y - 1.405, .85), 'glow', .01)
for k in range(3): box('frame', (.7, .04, .7), (x - 1.1 + k * 1.1, y - 1.44, .9), ('purple', 'white', 'lilac')[k], .02)
sign('WORK', x, y - 1.46, 1.85, 1.2, .22)
# 4. How I work - a workshop with a saw-tooth roof and a chimney, front right
x, y = 6.6, -6.0
box('ws', (3.2, 2.6, 1.6), (x, y, .92), 'white', .05)
box('ws_roof', (3.4, 2.8, .14), (x, y, 1.79), 'lilac', .05)
for k in range(3): box('sky', (.7, 1.6, .22), (x - 1.0 + k * 1.0, y + .1, 1.95), 'white', .04)
cyl('chim', .22, 1.6, (x + 1.2, y + .8, 2.4), 'purple', 32); windows(x, y, .95, 2.8, 1, 4, 'front', 1.3, {(0, 2)}); sign('HOW I WORK', x, y - 1.36, 1.5, 2.0, .18)
# 5. Pricing - a ticket kiosk by the crossing
x, y = 2.3, -2.3
box('kiosk', (1.1, 1.1, 1.2), (x, y, .72), 'white', .05); box('kiosk_roof', (1.4, 1.4, .12), (x, y, 1.4), 'purple', .05); box('kiosk_win', (.7, .05, .45), (x, y - .555, .85), 'glow', .01); text('PRICING', (x, y - .72, 1.4), .15, 'sign')
# 6. About me - a small house with a pitched roof
x, y = -2.4, 2.5
box('house', (1.5, 1.4, 1.0), (x, y, .62), 'white', .05)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.25, depth=.75, location=(x, y, 1.5), rotation=(0, 0, math.radians(45))); o = bpy.context.object; o.data.materials.append(M['lilac']); bpy.ops.object.shade_flat()
box('house_door', (.34, .05, .6), (x - .35, y - .705, .42), 'purple', .01); box('house_win', (.4, .05, .36), (x + .3, y - .705, .68), 'glow', .01); text('ABOUT ME', (x, y - .74, 1.02), .12, 'dark')
# 7. Kind words - a round cafe / kiosk; 8. Contact - a post box and a phone-booth-like stand
cyl('cafe', .8, 1.0, (2.6, 2.6, .62), 'white', 48, .04); cyl('cafe_roof', 1.0, .12, (2.6, 2.6, 1.2), 'lilac', 48, .04); text('KIND WORDS', (2.6, 1.72, 1.2), .12, 'dark')
box('post', (.42, .36, .9), (-2.2, -2.2, .57), 'purple', .08); box('post_slot', (.26, .03, .05), (-2.2, -2.385, .78), 'dark', .005); text('CONTACT', (-2.2, -2.39, .5), .07, 'sign')

# ---- life: trees, lamps, a van, a few people, and the main character at the crossing
for (tx, ty, ts) in [(-8.5, 2.2, 1.2), (-7.6, 8.5, 1), (-1.8, 6.5, 1.1), (1.8, 7.8, 1), (8.6, 1.9, 1.2), (9, 8.4, 1), (-9, -1.9, 1), (-8.6, -8, 1.2), (-1.9, -7.4, 1), (2, -8.4, 1.1), (9, -2, 1), (8.8, -8.6, 1.2), (-1.9, 9.6, .9), (7.4, -1.9, .9)]: tree(tx, ty, ts)
for (lx, ly) in [(-1.5, -1.5), (1.5, 1.5), (-1.5, 1.5), (1.5, -1.5)]:
    cyl('lamp', .03, 1.3, (lx, ly, .77), 'dark', 12, 0); ball('bulb', .09, (lx, ly, 1.45), 'glow')
box('van', (.8, 1.7, .8), (.55, -6.5, .5), 'purple', .1); box('van_cab', (.74, .5, .4), (.55, -5.55, .42), 'lilac', .08)
for wx in (-.38, .38):
    for wy in (-7.0, -5.9): o = cyl('wheel', .16, .1, (.55 + wx, wy, .17), 'dark', 24, .02); o.rotation_euler = (0, math.radians(90), 0)
def person(x, y, shirt, s=1, main=False):
    for lx in (-.07, .07): cyl('leg', .05 * s, .42 * s, (x + lx * s, y, .33 * s), 'dark', 12, 0)
    o = cyl('body', .15 * s, .42 * s, (x, y, .74 * s), shirt, 24, .06); ball('head', .14 * s, (x, y, 1.1 * s), 'skin'); ball('hair', .145 * s, (x, y + .02 * s, 1.14 * s), 'hair', (1, 1, .8))
    if main:  # the main character: bigger, purple hoodie, with a marker ring under him
        cyl('ring', .42, .02, (x, y, .135), 'purple', 48, 0); cyl('ring_in', .34, .022, (x, y, .135), 'white', 48, 0)
for (px, py, sh) in [(-3.6, 2.9, 'white'), (-5.9, -5.9, 'lilac'), (4.0, 2.9, 'white'), (6.3, -6.2, 'white'), (3.3, -3.1, 'lilac'), (-6.6, 2.8, 'white'), (3.9, 2.1, 'lilac')]: person(px, py, sh, .8)
person(-1.9, -1.75, 'purple', 1.25, True); text('ME', (-1.9, -1.75, 2.0), .22, 'purple', (math.radians(55), 0, math.radians(45)))

# ---- camera (true isometric), light and render
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 19.5
d = Vector((1, -1, .82)).normalized() * 40; cam.location = d; cam.rotation_euler = (Vector((0, 0, .6)) - d).to_track_quat('-Z', 'Y').to_euler()
# every sign faces the front (-y); turn the text a touch toward the camera is not needed in iso
bpy.ops.object.light_add(type='SUN', location=(0, 0, 20)); sun = bpy.context.object; sun.data.energy = 2.3; sun.data.angle = math.radians(14); sun.rotation_euler = (math.radians(52), 0, math.radians(-28))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.86, .85, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
S.render.resolution_x = W; S.render.resolution_y = int(W * .75); S.render.filepath = OUT; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'
bpy.ops.render.render(write_still=True)
