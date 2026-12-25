# Torn notepad sheets and sticky notes for the desk. Needs desk-src/tex/sheet0..2.png and note0..5.png (drawn in the page, saved as PNG).
# Run: blender -b -P notes.py -- <preview.png>
import bpy, bmesh, sys, math, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex'); SCAN = os.path.join(HERE, '..', 'public', 'studio', 'desk', 'tex'); PNG = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
hx = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)); m = lambda v: v / 210
def paper(name, png):   # the printed face x scanned paper fibre, with the scan's relief; the punched holes come from the picture's alpha
    M = bpy.data.materials.new(name); M.use_nodes = True; nt = M.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(TEX, png)); im.extension = 'EXTEND'
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.8, 4.8, 4.8); L(tc.outputs['Object'], mp.inputs[0])
    pc = nt.nodes.new('ShaderNodeTexImage'); pc.image = bpy.data.images.load(os.path.join(SCAN, 'Paper001_Color.jpg')); L(mp.outputs[0], pc.inputs[0])
    pn = nt.nodes.new('ShaderNodeTexImage'); pn.image = bpy.data.images.load(os.path.join(SCAN, 'Paper001_NormalGL.jpg')); pn.image.colorspace_settings.name = 'Non-Color'; L(mp.outputs[0], pn.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = .16; L(im.outputs['Color'], mx.inputs['A']); L(pc.outputs['Color'], mx.inputs['B']); L(mx.outputs['Result'], b.inputs['Base Color'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .4; L(pn.outputs['Color'], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    L(im.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .7; return M
def sheet(name, w, h, M, loc, rot, fz, nx=40, ny=40):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('uv'); V = [[bm.verts.new(((i / nx - .5) * w, (j / ny - .5) * h, fz(i / nx, j / ny))) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
            for l, (a, c) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uvl].uv = (a / nx, c / ny)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(M); o.location = loc; o.rotation_euler = (0, 0, rot)
    for p in me.polygons: p.use_smooth = True
    return o   # a single skin: at 0.1 mm a solid sheet only adds a false rounded rim

# notepad: charcoal under orange under white, each turned differently; the sheets are not quite flat
SW, SHT = m(148), m(158)
for i, (png, x, y, rot, amp) in enumerate((('sheet2.png', -.5, -.07, -.17, .0015), ('sheet1.png', -.66, .06, .2, .0015), ('sheet0.png', -.56, 0, 0, .0012))):
    sheet('pad%d' % i, SW, SHT, paper('pad%d' % i, png), (x, y, .001 + i * .0032), rot, lambda u, v, a=amp, k=i: a * (math.sin(u * 3.1 + k) * .5 + .5) * (1 - v) + a * .4 * math.sin(v * 5 + k * 2) * u + (.04 * (max(0, u - .55) / .45) ** 2 * (max(0, .45 - v) / .45) ** 2 if k == 2 else 0))
# sticky notes: the glued strip along the top lies flat, the rest lifts and the free corners curl up
NW = m(76); k = 0
for row in range(2):
    for col in range(3):
        lift = (.035, .055, .028, .045, .065, .032)[k]; tw = (.5, -.3, .2, -.6, .4, 0)[k]
        sheet('note%d' % k, NW, NW, paper('note%d' % k, 'note%d.png' % k), (.18 + col * .41 + (row * .05), .23 - row * .43, .0008), (-.05, .04, -.02, .03, -.06, .02)[k],
              lambda u, v, a=lift, t=tw: a * 1.3 * max(0, .8 - v) ** 1.6 * (1 + t * (u - .5) * 2) + .0004, 30, 30); k += 1

bpy.ops.mesh.primitive_plane_add(size=30); fl = bpy.context.object; fm = bpy.data.materials.new('floor'); fm.use_nodes = True; fb = fm.node_tree.nodes['Principled BSDF']; fb.inputs['Base Color'].default_value = (*hx('d8d2ec'), 1); fb.inputs['Roughness'].default_value = .9; fl.data.materials.append(fm)
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 160; S.cycles.use_denoising = True; S.render.resolution_x = 1600; S.render.resolution_y = 1000; S.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*hx('efeafc'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .4
bpy.ops.object.light_add(type='SUN', location=(-3.2, 2.0, 3.6)); l = bpy.context.object; l.data.energy = 2.3; l.data.angle = .07; l.data.color = (1, .96, .9); l.rotation_euler = (Vector((0, 0, 0)) - l.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(location=(.12, -2.5, 2.7)); cam = bpy.context.object; S.camera = cam; cam.data.lens = 50; cam.rotation_euler = (Vector((.12, .0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(-1.6, 1.2, 1.4)); l2 = bpy.context.object; l2.data.energy = 60; l2.data.size = 2; l2.rotation_euler = (Vector((0, 0, 0)) - l2.location).to_track_quat('-Z', 'Y').to_euler()   # near soft light: gives the desk and faces a falloff
S.render.filepath = PNG; bpy.ops.render.render(write_still=True); print('rendered')
# for the page: plain picture materials (the page lights them itself), holes cut by alpha
if len(sys.argv) > sys.argv.index('--') + 2:
    for o in S.objects: o.select_set(o.type == 'MESH' and o.name != fl.name)
    for M in bpy.data.materials:
        if M.name == 'floor': continue
        nt = M.node_tree; b = nt.nodes['Principled BSDF']; im = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image.name.startswith(('note', 'sheet'))][0]
        for k in ('Base Color', 'Normal'):
            for ln in list(b.inputs[k].links): nt.links.remove(ln)
        nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    bpy.ops.export_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 2], use_selection=True, export_yup=False, export_format='GLB', export_apply=True); print('glb done')
