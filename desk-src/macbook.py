# 14-inch laptop for the desk, built from the real measurements (312.6 x 221.2 x 15.5 mm), space-black aluminium.
# Run: blender -b -P macbook.py -- <preview_prefix>     Writes <prefix>_a.png (3/4 view) and <prefix>_b.png (from above).
import bpy, bmesh, sys, math, os
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
m = lambda v: v / 210   # mm to desk units (an A4 sheet is 1 wide)
hx = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
W, D, R, FOOT = m(312.6), m(221.2), m(11), m(.8); DECK = FOOT + m(11.2); LID = m(4.2)

def mat(name, col, rough, metal=0, bump=0, emit=None):
    M = bpy.data.materials.new(name); M.use_nodes = True; nt = M.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*hx(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if bump:   # bead-blasted anodised finish: a very fine even grain
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1400; nz.inputs['Detail'].default_value = 2; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .0004; nt.links.new(nz.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*hx(emit), 1); b.inputs['Emission Strength'].default_value = 1
    return M
ALU = mat('alu', '55575e', .34, 1, .1); KEY = mat('key', '0b0b0c', .5); WELL = mat('well', '050506', .7); GLASS = mat('glass', '020203', .04); PAD = mat('pad', '5b5d64', .26, 1); INK = mat('ink', 'e8e8ea', .6, 0, 0, 'd8d8da'); RUB = mat('rubber', '0a0a0b', .8)

def rr(name, w, d, r, z0, z1, M, x=0, y=0, bevel=0, seg=3, n=10):
    r = min(r, w / 2 - 1e-5, d / 2 - 1e-5); pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(n + 1): a = math.radians(a0 + 90 * k / n); pts.append((x + cx + r * math.cos(a), y + cy + r * math.sin(a)))
    bm = bmesh.new(); top = [bm.verts.new((px, py, z1)) for px, py in pts]; bot = [bm.verts.new((px, py, z0)) for px, py in pts]; bm.faces.new(top); bm.faces.new(bot[::-1])
    for j in range(len(pts)): bm.faces.new((top[j], bot[j], bot[(j + 1) % len(pts)], top[(j + 1) % len(pts)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(M)
    if bevel: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = seg; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(50)
    return o
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def cut(o, c):
    act(o); md = o.modifiers.new('c', 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; bpy.ops.object.modifier_move_to_index(modifier='c', index=0); bpy.ops.object.modifier_apply(modifier='c'); bpy.data.objects.remove(c)

# ---- base: one slab, a sunk keyboard well, a finger scoop at the front, four feet
base = rr('base', W, D, R, FOOT, DECK, ALU, bevel=m(1.6), seg=4)
KW, KD = m(276), m(114); KY = D / 2 - m(18) - KD / 2; WZ = DECK - m(.9)
cut(base, rr('c1', KW, KD, m(4), WZ, DECK + .01, ALU, y=KY)); cut(base, rr('c2', m(30), m(8), m(2.5), DECK - m(1.3), DECK + .01, ALU, y=-D / 2))
rr('wellfloor', KW, KD, m(4), WZ - .0005, WZ + .0001, WELL, y=KY)
PW, PD = m(130), m(81); rr('trackpad', PW, PD, m(3), DECK - .0004, DECK + .00025, PAD, y=-D / 2 + m(6.5) + PD / 2, bevel=.0002, seg=1)
for sx in (-1, 1):
    for sy in (-1, 1): bpy.ops.mesh.primitive_cylinder_add(radius=m(8), depth=FOOT * 2, vertices=48, location=(sx * (W / 2 - m(22)), sy * (D / 2 - m(20)), FOOT)); bpy.context.object.data.materials.append(RUB)
# speaker grilles: rows of tiny holes either side of the keys
GR = mat('grille', '3a3b40', .42, 1); nt = GR.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (210 / .9, 210 / .9, 1); nt.links.new(tc.outputs['Object'], mp.inputs[0])
fr = nt.nodes.new('ShaderNodeVectorMath'); fr.operation = 'FRACTION'; nt.links.new(mp.outputs[0], fr.inputs[0]); sb = nt.nodes.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = (.5, .5, 0); nt.links.new(fr.outputs[0], sb.inputs[0])
ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(sb.outputs[0], ln.inputs[0]); lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .3; nt.links.new(ln.outputs['Value'], lt.inputs[0])
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (*hx('3a3b40'), 1); mx.inputs['B'].default_value = (0, 0, 0, 1); nt.links.new(lt.outputs[0], mx.inputs['Factor']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
for sx in (-1, 1): rr('grille', m(11), KD - m(6), m(1), DECK - .0002, DECK + .00012, GR, x=sx * (KW / 2 + m(8.5)), y=KY)
# ports: three on the left, three on the right
for sx, ports in ((-1, ((62, 9, 2.6), (40, 9, 3.2), (24, 9, 3.2), (6, 4, 4))), (1, ((60, 15, 5), (36, 9, 3.2), (8, 25, 2.6)))):
    for back, pw, ph in ports: rr('port', m(.6), m(pw), m(min(pw, ph) / 2.01), FOOT + m(5.6) - m(ph) / 2, FOOT + m(5.6) + m(ph) / 2, WELL, x=sx * (W / 2 - m(.25)), y=D / 2 - m(back), n=2)

# ---- keys and their legends
U = (KW - m(5)) / 14.5; RP = (KD - m(5)) / 6; GAP = m(2.7); KT = DECK - m(.25); keys = []; texts = []
FONT = bpy.data.fonts.load('C:/Windows/Fonts/arial.ttf')
def legend(s, x, y, size):
    bpy.ops.object.text_add(location=(x, y, KT + .0003)); t = bpy.context.object; t.data.body = s; t.data.font = FONT; t.data.size = size; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; texts.append(t)
def key(label, x0, wu, row, half=0, small=False):
    w = wu * U - GAP; h = RP - GAP; yc = KY + KD / 2 - m(2.5) - (row + .5) * RP
    if half: h = (RP - GAP) / 2 - m(.4); yc += half * (h / 2 + m(.4))
    xc = -KW / 2 + m(2.5) + (x0 + wu / 2) * U; keys.append(rr('k', w, h, m(2.2), WZ, KT, KEY, x=xc, y=yc, bevel=m(.45), seg=2, n=4))
    if not label: return
    if '\n' in label: a, b2 = label.split('\n'); legend(a, xc, yc + h * .2, m(3.3)); legend(b2, xc, yc - h * .2, m(3.8))
    else: legend(label, xc, yc, m(2.6) if small or len(label) > 1 else m(5.6))
ROWS = [[('esc', 1.5)] + [('F%d' % i, 1) for i in range(1, 13)] + [('', 1)],
        [(a + '\n' + b2, 1) for a, b2 in zip('~!@#$%^&*()_+', '`1234567890-=')] + [('delete', 1.5)],
        [('tab', 1.5)] + [(c, 1) for c in 'QWERTYUIOP'] + [('{\n[', 1), ('}\n]', 1), ('|\n\\', 1)],
        [('caps lock', 1.75)] + [(c, 1) for c in 'ASDFGHJKL'] + [(':\n;', 1), ('"\n\'', 1), ('return', 1.75)],
        [('shift', 2.25)] + [(c, 1) for c in 'ZXCVBNM'] + [('<\n,', 1), ('>\n.', 1), ('?\n/', 1), ('shift', 2.25)],
        [('fn', 1), ('control', 1), ('option', 1), ('command', 1.25), ('', 5), ('command', 1.25), ('option', 1)]]
for r, row in enumerate(ROWS):
    x = 0
    for label, wu in row: key(label, x, wu, r, small=len(label.replace('\n', '')) > 2 or label.startswith('F')); x += wu
for label, x0, half in (('\u25c4', 11.5, -1), ('\u25b2', 12.5, 1), ('\u25bc', 12.5, -1), ('\u25ba', 13.5, -1)): key(label, x0, 1, 5, half, small=True)
bpy.ops.object.select_all(action='DESELECT')
for t in texts: t.select_set(True)
bpy.context.view_layer.objects.active = texts[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); bpy.context.object.name = 'legends'; bpy.context.object.data.materials.append(INK)
for k in keys: k.select_set(True)
bpy.context.view_layer.objects.active = keys[0]; bpy.ops.object.select_all(action='DESELECT')
for k in keys: k.select_set(True)
bpy.ops.object.join(); bpy.context.object.name = 'keys'

# ---- lid: built lying flat behind the base with the screen up, then swung up on the hinge to 110 degrees
PZ = DECK + m(.6); HY = D / 2 - m(1); hinge = bpy.data.objects.new('hinge', None); S.collection.objects.link(hinge); hinge.location = (0, HY, PZ); parts = []
parts.append(rr('lid', W, D, R, PZ - LID, PZ, ALU, y=HY + D / 2, bevel=m(1.2), seg=4))
parts.append(rr('glass', W - m(2.4), D - m(2.4), R - m(1.2), PZ - .0002, PZ + .0003, GLASS, y=HY + D / 2))
SW, SD = W - m(10), D - m(18); SY = HY + D / 2 + m(3.5)
SCR = bpy.data.materials.new('screen'); SCR.use_nodes = True; nt = SCR.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .05
im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'laptop0.png')); nt.links.new(im.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0
scr = rr('screen', SW, SD, m(5), PZ + .0008, PZ + .0012, SCR, y=SY); uv = scr.data.uv_layers.new(name='UVMap')
for lp in scr.data.loops: co = scr.data.vertices[lp.vertex_index].co; uv.data[lp.index].uv = ((co.x + SW / 2) / SW, (co.y - (SY - SD / 2)) / SD)
parts.append(scr); parts.append(rr('notch', m(30), m(7), m(2), PZ + .0013, PZ + .0016, GLASS, y=SY + SD / 2 - m(2.5)))
bpy.context.view_layer.update()
for p in parts: p.parent = hinge; p.matrix_parent_inverse = hinge.matrix_world.inverted()
hinge.rotation_euler = (math.radians(70), 0, 0)
bpy.ops.mesh.primitive_cylinder_add(radius=m(3.4), depth=W - m(60), vertices=48, location=(0, HY + m(.5), DECK - m(1.2)), rotation=(0, math.pi / 2, 0)); bpy.context.object.data.materials.append(WELL); bpy.context.object.name = 'hingebar'
for o in S.objects:
    if o.type == 'MESH' and o.name != 'legends': act(o); bpy.ops.object.shade_auto_smooth(angle=math.radians(40))

if len(sys.argv) > sys.argv.index('--') + 2:   # for the page
    for M in bpy.data.materials:
        b = M.node_tree.nodes['Principled BSDF']
        for ln in list(b.inputs['Normal'].links): M.node_tree.links.remove(ln)
    nt = GR.node_tree; b = nt.nodes['Principled BSDF']   # the dotted grille is procedural: the page gets a plain dark strip
    for ln in list(b.inputs['Base Color'].links): nt.links.remove(ln)
    b.inputs['Base Color'].default_value = (*hx('2a2b2f'), 1)
    for o in S.objects: o.select_set(o.type == 'MESH')
    bpy.ops.export_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 2], use_selection=True, export_yup=False, export_format='GLB', export_apply=True, export_image_format='JPEG'); print('glb done'); sys.exit(0)
# ---- preview
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 128; S.cycles.use_denoising = True; S.render.resolution_x = 1400; S.render.resolution_y = 940; S.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; env = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'studio', 'desk', 'studio.hdr')); w.node_tree.links.new(env.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .3
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(mat('floor', 'cccccc', .9))
bpy.ops.object.light_add(type='AREA', location=(-1.5, -1.2, 3)); l = bpy.context.object; l.data.energy = 70; l.data.size = 3; l.rotation_euler = (Vector((0, 0, 0)) - l.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 70
for tag, loc, aim in (('a', (2.6, -4.6, 2.6), (0, .2, .4)), ('b', (0, -2.2, 6.2), (0, .35, .3))):
    cam.location = loc; cam.rotation_euler = (Vector(aim) - cam.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = OUT + '_' + tag + '.png'; bpy.ops.render.render(write_still=True); print('rendered', tag, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '.blend'); print('saved')
