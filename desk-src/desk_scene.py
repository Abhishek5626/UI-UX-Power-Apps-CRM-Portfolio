# The whole desk as a Blender scene, lit and rendered in Cycles on the GPU. Layout, sizes and artwork are the live page's own
# (desk-src/tex/*.png are the page's canvases; public/studio/desk/tex are the scanned CC0 paper and leather maps).
# Run: blender -b -P desk_scene.py -- <out.png> [samples] [width]
import bpy, sys, math, os
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; SAMPLES = int(argv[1]) if len(argv) > 1 else 128; W = int(argv[2]) if len(argv) > 2 else 1600
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex'); SCAN = os.path.join(HERE, '..', 'public', 'studio', 'desk', 'tex'); GLB = os.path.join(HERE, '..', 'public', 'studio', 'desk', 'gameboy.glb')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def hx(h): return tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4))
def img(path, data=False):
    i = bpy.data.images.load(path, check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i
def pbr(name, col=None, image=None, alpha=False, rough=.6, scan=None, tile=1, nstr=.6, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    if col: b.inputs['Base Color'].default_value = (*hx(col), 1)
    if image:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(os.path.join(TEX, image)); t.extension = 'CLIP'; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if alpha: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if scan:  # scanned normal + roughness, tiled in object space
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (tile, tile, tile); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img(os.path.join(SCAN, scan + '_NormalGL.jpg'), True); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nstr
        r = nt.nodes.new('ShaderNodeTexImage'); r.image = img(os.path.join(SCAN, scan + '_Roughness.jpg'), True)
        nt.links.new(mp.outputs[0], n.inputs[0]); nt.links.new(mp.outputs[0], r.inputs[0]); nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal']); nt.links.new(r.outputs['Color'], b.inputs['Roughness'])
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m
def group(loc, rz=0, sc=1):
    e = bpy.data.objects.new('g', None); S.collection.objects.link(e); e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (sc, sc, sc); return e
def rrect(w, h, r, seg=8):
    pts = []
    for (cx, cy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1): a = math.radians(a0 + 90 * k / seg); pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts
def slab(w, h, r, thick, top, side, parent, loc=(0, 0, 0), rz=0, u=(0, 1), bevel=0):
    # rounded card: picture on the top face (UV from x,y), plain edge and underside
    p = rrect(w, h, r); n = len(p); V = [(x, y, thick) for x, y in p] + [(x, y, 0) for x, y in p]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new('slab'); me.from_pydata(V, [], F); me.materials.append(top); me.materials.append(side); uv = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        poly.material_index = 0 if poly.index == 0 else 1
        for li in poly.loop_indices: c = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (u[0] + (c.x / w + .5) * (u[1] - u[0]), c.y / h + .5)
    o = bpy.data.objects.new('slab', me); S.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = (0, 0, rz); return o
def sheet(x0, x1, y0, y1, zf, uvf, mat_, parent, nx=40, ny=8, dz=0):
    V = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0) for j in range(ny + 1) for i in range(nx + 1)]; V = [(x, y, zf(x, y) + dz) for x, y, _ in V]
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new('sheet'); me.from_pydata(V, [], F); me.materials.append(mat_); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: c = me.vertices[l.vertex_index].co; uv.data[l.index].uv = uvf(c.x, c.y)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('sheet', me); S.collection.objects.link(o); o.parent = parent; return o

# ---- desk surface
bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(pbr('desk', 'ece8f8', rough=.62))

# ---- name: raised letters lying on the desk
font = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
def word(s, width, depth, mat_, y):
    bpy.ops.object.text_add(location=(0, y, 0)); t = bpy.context.object; t.data.body = s; t.data.font = font; t.data.shear = .28; t.data.extrude = 1; t.data.bevel_depth = .012; t.data.bevel_resolution = 3; t.data.align_x = 'CENTER'; t.data.space_character = 1.12; t.data.materials.append(mat_)
    bpy.context.view_layer.update(); k = width / t.dimensions.x; t.scale = (k * 1.12, k, depth / 2); t.location.z = depth / 2; return t
word('ABHISHEK', 2.6, .09, pbr('white', 'fbfaff', rough=.32, **{'Coat Weight': .4}), .32); word('PRODUCT DESIGNER', 1.3, .05, pbr('purple', '7257e8', rough=.35), .1)

# ---- the A4 sheet (scanned paper), slightly wavy with one lifted corner
def paper_z(x, y): c = max(0, (x + .5) + (y / 1.414 + .5) - 1.55) / .45; return .004 + .004 * math.sin(x * 7) * math.sin(y * 5) + c * c * .11
g = group((1.002, -1.0, 0), -.1)
sheet(-.5, .5, -.707, .707, paper_z, lambda x, y: (x + .5, y / 1.414 + .5), pbr('paper', image='c0_1024x1448.png', scan='Paper001', tile=2, nstr=.9, rough=.9, **{'Sheen Weight': .25}), g, 40, 56)

# ---- skill cards: coated card with a thin rainbow film
g = group((-1.002, -.55, 0), .05); edge = pbr('cardedge', 'f4f2f8', rough=.5)
CARDS = [(-.503, 0, .06), (-.168, 0, -.075), (.168, 0, .057), (.503, 0, .024), (-.503, -.455, .052), (-.168, -.455, .012), (.168, -.455, .091), (.503, -.455, .079)]
for i, (x, y, r) in enumerate(CARDS):
    face = pbr('card%d' % i, image='c%d_600x838.png' % (1 if i == 0 else i + 2), rough=.22, **{'Coat Weight': .6, 'Coat Roughness': .12, 'Thin Film Thickness': 420, 'Thin Film IOR': 1.4})
    slab(.3, .419, .016, .003, face, edge, g, (x, y, .002 + i * .0004), r)

# ---- boarding pass: main piece and torn stub, thermal card stock
g = group((-.35, -2.42, .004), .07, .88); passm = pbr('pass', image='c11_2000x800.png', scan='Paper001', tile=3, nstr=.5, rough=.78); pedge = pbr('passedge', 'f3f1ea', rough=.8)
slab(.8, .44, .014, .0025, passm, pedge, g, (-.15, 0, 0), 0, (0, .8 / 1.1)); slab(.3, .44, .014, .0025, passm, pedge, g, (.4 + .012, 0, 0), .02, (.8 / 1.1, 1))

# ---- passport, open: leatherette covers, page blocks, stamps
g = group((-.78, -1.68, 0), -.09, .525); PW, PH = .8, 1.14; CW = PW + .015
def pageZ(x, y=0): return .02 + .03 * math.sin(math.pi * min(1, abs(x) / PW) ** .6)
leather = pbr('leather', '151b3d', scan='Leather026', tile=5, nstr=1.0, rough=.5)
for sx in (-1, 1): slab(CW, PH + .03, .03, .014, leather, leather, g, (sx * CW / 2, 0, 0))
block = pbr('pageblock', 'ebe7dc', rough=.9)
nt = block.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 900; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .002
nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
for sx, pg in ((-1, 'c12_560x800.png'), (1, 'c19_560x800.png')):
    x0, x1 = (0, PW) if sx > 0 else (-PW, 0)
    top = sheet(x0, x1, -PH / 2, PH / 2, pageZ, (lambda x, y, x0=x0: ((x - x0) / PW, y / PH + .5)), pbr('page%d' % sx, image=pg, alpha=True, scan='Paper001', tile=3, nstr=.7, rough=.92), g, 28, 4)
    so = sheet(x0 + .004, x1 - .004, -PH / 2 + .006, PH / 2 - .006, pageZ, lambda x, y: (0, 0), block, g, 28, 2, -.0015).modifiers.new('s', 'SOLIDIFY'); so.thickness = .016; so.offset = -1
STAMPS = [('L', -.57, .36), ('L', -.42, .02), ('L', -.24, -.3), ('R', .4, -.02), ('R', .57, .3), ('L', -.25, .33), ('L', -.58, -.33), ('R', .25, .36), ('R', .24, -.34), ('R', .57, -.33)]
FILES = {0: 13, 1: 14, 2: 15, 5: 16, 6: 17, 3: 20, 4: 21, 7: 22, 8: 23, 9: 24}
for i, (side, x, y) in enumerate(STAMPS):
    m = pbr('stamp%d' % i, image='c%d_840x840.png' % FILES[i], alpha=True, rough=1.0, **{'Specular IOR Level': .05})
    sheet(x - .28, x + .28, y - .28, y + .28, pageZ, (lambda X, Y, x=x, y=y: ((X - x) / .56 + .5, (Y - y) / .56 + .5)), m, g, 16, 2, .0006 + i * .00005)

# ---- Game Boy (the baked model) with its lit screen
g = group((1.353, -2.3, 0), .16, .857); bpy.ops.import_scene.gltf(filepath=GLB)
for o in bpy.context.selected_objects:
    if o.parent is None: o.parent = g
scr = pbr('screen', rough=.2); nt = scr.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(os.path.join(TEX, 'c10_160x144.png')); t.interpolation = 'Closest'; b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .8
sheet(-.155, .155, .2 - .1395, .2 + .1395, lambda x, y: .1752, lambda x, y: ((x + .155) / .31, (y - .2 + .1395) / .279), scr, g, 1, 1)

# ---- light: one big soft window from the upper left, a low fill, a pale lilac room
def area(loc, size, watts, col=(1, 1, 1)):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object; L.data.size = size; L.data.energy = watts; L.data.color = col; L.rotation_euler = (Vector((0, -1.2, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return L
area((-3.6, 1.8, 4.6), 2.6, 520, (1, .95, .88)); area((5, -4, 3), 6, 60, (.88, .9, 1))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*hx('efeafc'), 1); bg.inputs[1].default_value = .42
bpy.ops.object.camera_add(location=(0, -5.6, 4.6)); cam = bpy.context.object; S.camera = cam; cam.data.lens = 48; tgt = Vector((.1, -1.15, 0)); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (tgt - cam.location).length; cam.data.dof.aperture_fstop = 4
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.render.resolution_x = W; S.render.resolution_y = int(W * .625); S.render.filepath = OUT; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'
print('devices', [(d.name, d.use) for d in pr.devices]); bpy.ops.render.render(write_still=True)
