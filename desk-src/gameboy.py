# Handheld console for the desk page: modelled with real bevels, soft shading baked into one texture, exported as GLB.
# Units match the desk page's gb group (body .5 x .82, i.e. 90 x 148 mm at the group's scale; depth 32 mm). Origin = centre of the base.
# Run: blender -b -P gameboy.py -- <out.glb> <preview.png>
import bpy, bmesh, sys, math
argv = sys.argv[sys.argv.index('--') + 1:]; GLB, PNG = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def hx(h): return tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4))
MATS = {}
def mat(col, rough=.5):
    if col not in MATS:
        m = bpy.data.materials.new(col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*hx(col), 1); b.inputs['Roughness'].default_value = rough; MATS[col] = m
    return MATS[col]
def rrect(w, h, r, seg=12):  # radii: top-left, top-right, bottom-right, bottom-left
    pts = []
    for (cx, cy, rad, a0) in ((w / 2 - r[1], h / 2 - r[1], r[1], 0), (-w / 2 + r[0], h / 2 - r[0], r[0], 90), (-w / 2 + r[3], -h / 2 + r[3], r[3], 180), (w / 2 - r[2], -h / 2 + r[2], r[2], 270)):
        for k in range(seg + 1): a = math.radians(a0 + 90 * k / seg); pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    return pts
def plate(w, h, r, z0, thick, col, loc=(0, 0), bevel=.004, rot=0, pts=None):
    me = bpy.data.meshes.new('p'); bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for (x, y) in (pts or rrect(w, h, r))]; f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, thick)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('p', me); S.collection.objects.link(o); o.location = (loc[0], loc[1], z0); o.rotation_euler = (0, 0, math.radians(rot)); me.materials.append(mat(col))
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 4; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(50)
    return o
def circle(r, n=40): return [(math.cos(i * 6.2832 / n) * r, math.sin(i * 6.2832 / n) * r) for i in range(n)]
T = .17; BODY, WELL, DARK, BEZEL, MAG, RUB = 'cbc9c3', 'bdbbb4', '25252b', '5c5e6b', '9c1f5e', '8b8a92'
plate(.5, .82, (.028, .028, .1, .028), 0, T, BODY, bevel=.014)
plate(.5, .0035, (0, 0, 0, 0), T - .001, .0012, 'a9a7a0', (0, .372), 0)                                    # the seam near the top
plate(.43, .345, (.02, .02, .07, .02), T - .002, .005, BEZEL, (0, .2), .002)                                # screen bezel, bigger bottom-right corner like the body
plate(.314, .283, (.004,) * 4, T + .0031, .001, '1c1d22', (0, .2), 0); plate(.31, .279, (.002,) * 4, T + .0036, .0008, '8b9a35', (0, .2), 0)   # LCD (the live screen sits on top of this)
plate(.26, .004, (0, 0, 0, 0), T + .0031, .0006, '8b1d4f', (.03, .362), 0); plate(.26, .004, (0, 0, 0, 0), T + .0031, .0006, '2b2f7a', (.03, .354), 0)
plate(0, 0, 0, T + .003, .002, 'c5302c', (-.19, .23), .0008, pts=circle(.007, 20))                           # power light
plate(0, 0, 0, T - .001, .003, WELL, (-.13, -.14), .001, pts=circle(.082)); plate(.136, .046, (.006,) * 4, T, .016, DARK, (-.13, -.14), .005); plate(.046, .136, (.006,) * 4, T, .016, DARK, (-.13, -.14), .005)   # d-pad in its dish
plate(.2, .09, (.045,) * 4, T - .001, .003, WELL, (.1375, -.13), .001, -25)
for (x, y) in ((.19, -.108), (.085, -.157)): plate(0, 0, 0, T, .016, MAG, (x, y), .007, pts=circle(.036))
for x in (-.048, .048): plate(.074, .022, (.011,) * 4, T - .001, .003, WELL, (x, -.3), .001, -25); plate(.062, .014, (.007,) * 4, T, .007, RUB, (x, -.3), .003, -25)
for k in range(6):  # speaker slots, bottom right
    a = math.radians(-30); px, py = .13 + k * .021 * math.cos(a + 1.5708) * -1, -.335 + k * .021 * 0; plate(.085 - abs(k - 2.5) * .006, .007, (.0034,) * 4, T - .006, .0065, '3a3a40', (.105 + k * .0205, -.318 - k * .004), 0, -62)
for (txt, loc, size, col) in (('GAME BOY', (-.205, -.018), .03, '2b2f7a'), ('SELECT', (-.075, -.345), .012, '2b2f7a'), ('START', (.022, -.345), .012, '2b2f7a'), ('B', (.06, -.215), .016, '2b2f7a'), ('A', (.215, -.178), .016, '2b2f7a')):
    bpy.ops.object.text_add(location=(loc[0], loc[1], T)); t = bpy.context.object; t.data.body = txt; t.data.size = size; t.data.extrude = .0006; t.data.materials.append(mat(col)); t.rotation_euler = (0, 0, math.radians(-25) if size < .02 and len(txt) > 1 else 0)

# one mesh, modifiers applied
bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active = S.objects[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); gb = bpy.context.object; gb.name = 'gameboy'
try: bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
except Exception as ex: print('auto smooth off', ex)
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type != 'CPU'
    if 'cpu' not in argv: S.cycles.device = 'GPU'
except Exception as ex: print('GPU off:', ex)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1

# preview picture (for checking the model against the references)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0)); floor = bpy.context.object; floor.data.materials.append(mat('efecf6', .8))
bpy.ops.object.light_add(type='AREA', location=(.5, -.2, 1.2)); L = bpy.context.object; L.data.energy = 14; L.data.size = 1.2
from mathutils import Vector
bpy.ops.object.camera_add(location=(.7, -1.5, 1.7)); cam = bpy.context.object; S.camera = cam; cam.data.lens = 60; cam.rotation_euler = (Vector((0, 0, .06)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
S.cycles.samples = 64; S.cycles.use_denoising = True; S.render.resolution_x = 900; S.render.resolution_y = 1000; S.render.filepath = PNG; S.view_settings.view_transform = 'Standard'; w.node_tree.nodes['Background'].inputs[1].default_value = .5
bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(L); w.node_tree.nodes['Background'].inputs[1].default_value = 1

# bake colour x soft ambient shading into one texture (the floor stays so the base darkens where it meets the desk)
bpy.ops.object.select_all(action='DESELECT'); gb.select_set(True); bpy.context.view_layer.objects.active = gb
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
img = bpy.data.images.new('bake', 2048, 2048)
for m in gb.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
S.cycles.samples = 96; S.render.bake.margin = 6; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT', 'COLOR'})
bm_ = bpy.data.materials.new('gameboy'); bm_.use_nodes = True; n = bm_.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; b = bm_.node_tree.nodes['Principled BSDF']; bm_.node_tree.links.new(n.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .46
gb.data.materials.clear(); gb.data.materials.append(bm_); bpy.data.objects.remove(floor); bpy.data.objects.remove(cam)
bpy.ops.object.select_all(action='DESELECT'); gb.select_set(True)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_yup=True, export_image_format='JPEG', export_apply=True)
print('exported', GLB, len(gb.data.vertices), 'verts')
