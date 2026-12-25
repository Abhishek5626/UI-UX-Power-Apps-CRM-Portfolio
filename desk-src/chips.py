# Skill chips for the desk: thick glossy tokens (scallop, hexagon, coin, cushion) with the tool's mark raised on both faces.
# Run: blender -b -P chips.py -- <out.glb> <preview.png>     Needs desk-src/tex/logo0..7.png (white mark on black).
import bpy, bmesh, sys, math, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex'); GLB, PNG = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
hx = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
R, T, N = .1, .054, 144   # 42 mm across, 11 mm thick at desk scale (1 unit = 210 mm)
#        name       shape      body      mark      metal
CHIPS = [('Claude',  'hex',     'f4a062', 'd9482b', 0), ('Figma',  'scallop', 'cdb0f5', '7b42e2', 0), ('GitHub', 'coin',    'd9dae0', '70748a', 1), ('ChatGPT', 'cushion', 'f7d262', 'c88a10', 0),
         ('Vercel',  'scallop', 'f5b9ca', 'e25580', 0), ('React',  'coin',    'acd6f6', '2f86d8', 0), ('Blender', 'hex',    'aee4c8', '2f9d6b', 0), ('Three.js', 'cushion', 'bdbaf2', '5b50d2', 0)]

def radius(kind, a):
    if kind == 'scallop': return R * (.92 + .08 * abs(math.cos(5 * a)) ** .9)
    if kind == 'hex': return min(R * .9 / math.cos((a % (math.pi / 3)) - math.pi / 6), R * .995)
    if kind == 'cushion': return R * .84 / (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** .25
    return R

def chip(i, name, kind, body, mark, metal):
    pts = [(radius(kind, 2 * math.pi * j / N) * math.cos(2 * math.pi * j / N), radius(kind, 2 * math.pi * j / N) * math.sin(2 * math.pi * j / N)) for j in range(N)]
    bm = bmesh.new(); rings = [[bm.verts.new((x * s, y * s, z)) for x, y in pts] for s, z in ((.76, T / 2 - .004), (.82, T / 2), (1, T / 2), (1, -T / 2), (.82, -T / 2), (.76, -T / 2 + .004))]  # sunk face inside a raised rim, both sides
    for ring, z in ((rings[0], T / 2 - .004), (rings[-1], -T / 2 + .004)):  # a fan from the centre: one big many-sided face creases on the scalloped shape
        c = bm.verts.new((0, 0, z))
        for j in range(N): bm.faces.new((c, ring[j], ring[(j + 1) % N]))
    for a, b in zip(rings, rings[1:]):
        for j in range(N): bm.faces.new((a[j], a[(j + 1) % N], b[(j + 1) % N], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('chip%d' % i); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('chip%d' % i, me); S.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = .011; bv.segments = 5; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(50); bpy.ops.object.modifier_apply(modifier='b'); bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    uv = me.uv_layers.new(name='src')
    for p in me.polygons:
        for li in p.loop_indices: co = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = ((co.x if p.normal.z > 0 else -co.x) / (1.42 * R) + .5, co.y / (1.42 * R) + .5)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    un = nt.nodes.new('ShaderNodeUVMap'); un.uv_map = 'src'; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(os.path.join(TEX, 'logo%d.png' % i)); tx.image.colorspace_settings.name = 'Non-Color'; tx.extension = 'CLIP'; L(un.outputs[0], tx.inputs[0])
    g = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], sp.inputs[0]); ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(sp.outputs['Z'], ab.inputs[0])
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .9; L(ab.outputs[0], gt.inputs[0]); F = nt.nodes.new('ShaderNodeMath'); F.operation = 'MULTIPLY'; L(tx.outputs['Color'], F.inputs[0]); L(gt.outputs[0], F.inputs[1])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (*hx(body), 1); mx.inputs['B'].default_value = (*hx(mark), 1); L(F.outputs[0], mx.inputs['Factor']); L(mx.outputs['Result'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = .004; L(F.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = .2; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = .6; b.inputs['Coat Roughness'].default_value = .08
    me.materials.append(m); return o

OBJ = [chip(i, *c) for i, c in enumerate(CHIPS)]
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 96; S.cycles.use_denoising = True; S.render.bake.margin = 8
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']

# ---- preview: standing in a row on a dark ground, like the reference picture
YAW = [.5, -.45, 1.35, -.2, .55, -.6, .3, -.4]; ORDER = [1, 0, 2, 3, 4, 5, 6, 7]
for slot, i in enumerate(ORDER): OBJ[i].location = ((slot - 3.5) * .168, 0, R); OBJ[i].rotation_euler = (math.pi / 2, 0, YAW[slot])
bg.inputs[0].default_value = (*hx('141018'), 1); bg.inputs[1].default_value = 1
bpy.ops.mesh.primitive_plane_add(size=20); fl = bpy.context.object; fm = bpy.data.materials.new('floor'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*hx('141018'), 1); fl.data.materials.append(fm)
for loc, e, sz in (((-1.2, -2.2, 2.2), 34, 2.4), ((1.6, -1.6, 1.2), 10, 2), ((0, 1.5, 1.6), 16, 3)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = e; l.data.size = sz; l.rotation_euler = (Vector((0, 0, R)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); l.name = 'pv'
bpy.ops.object.camera_add(location=(0, -3.2, .22)); cam = bpy.context.object; S.camera = cam; cam.data.lens = 85; cam.rotation_euler = (Vector((0, 0, R)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
S.render.resolution_x = 1400; S.render.resolution_y = 520; S.render.filepath = PNG; S.view_settings.view_transform = 'Standard'; bpy.ops.render.render(write_still=True); print('preview done')
for o in [o for o in S.objects if o.name.startswith('pv')] + [fl, cam]: bpy.data.objects.remove(o)

# ---- bake: each chip alone under an even white sky (colour x soft self-shadow in the rim), plus the raised mark as a normal map
bg.inputs[0].default_value = (1, 1, 1, 1); S.cycles.use_denoising = False; S.cycles.samples = 128
for i, o in enumerate(OBJ): o.location = (i * 1.0, 0, 0); o.rotation_euler = (0, 0, 0)
def bake(o, size):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bk = o.data.uv_layers.new(name='bake'); o.data.uv_layers.active = bk; bk.active_render = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.008); bpy.ops.object.mode_set(mode='OBJECT')
    out = {}; old = o.data.materials[0]; metal = old.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value; old.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0  # a metal has no diffuse colour to bake
    for kind in ('DIFFUSE', 'NORMAL'):
        im = bpy.data.images.new(o.name + '_' + kind, size, size); out[kind] = im
        if kind != 'DIFFUSE': im.colorspace_settings.name = 'Non-Color'
        nd = old.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = im; old.node_tree.nodes.active = nd
        bpy.ops.object.bake(type=kind, pass_filter={'DIRECT', 'INDIRECT', 'COLOR'}) if kind == 'DIFFUSE' else bpy.ops.object.bake(type=kind)
    fmt = bpy.data.materials.new(o.name); fmt.use_nodes = True; nt = fmt.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .2; b.inputs['Metallic'].default_value = metal
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = out['DIFFUSE']; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = out['NORMAL']; nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t2.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    o.data.materials.clear(); o.data.materials.append(fmt)
    for l in list(o.data.uv_layers):
        if l.name != 'bake': o.data.uv_layers.remove(l)
    print('baked', o.name, flush=True)
for o in OBJ: bake(o, 1024)
bpy.ops.object.select_all(action='DESELECT')
for o in OBJ: o.location = (0, 0, 0); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_yup=False, export_image_format='JPEG', export_jpeg_quality=90); print('exported', os.path.getsize(GLB) // 1024, 'KB')
