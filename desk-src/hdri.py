# Studio lighting for the desk, made in Blender: a warm key softbox, a cool fill, a rim strip and a top light in a dim lilac room,
# rendered as a 360-degree picture the page uses as its only light.   Run: blender -b -P hdri.py -- <out.hdr>
import bpy, sys, math
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.20, .19, .25, 1); bg.inputs[1].default_value = 1
def box(d, dist, sx, sy, strength, col):
    d = Vector(d).normalized(); bpy.ops.mesh.primitive_plane_add(size=1, location=d * dist); o = bpy.context.object; o.scale = (sx, sy, 1); o.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
    m = bpy.data.materials.new('e'); m.use_nodes = True; nt = m.node_tree; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength; nt.links.new(e.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0]); o.data.materials.append(m)
box((-.6, .5, .75), 4, 3.2, 3.2, 26, (1, .95, .88))     # key: high, back left
box((.8, -.3, .35), 4, 4.5, 3, 2.2, (.85, .9, 1))       # fill: low, front right
box((0, 1, .22), 4.5, 6, .7, 18, (1, 1, 1))             # rim strip behind
box((.15, -.2, 1), 4, 2.4, 2.4, 6, (1, .98, .95))       # top
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -1.2)); f = bpy.context.object; fm = bpy.data.materials.new('f'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.62, .58, .78, 1); f.data.materials.append(fm)   # the lilac desk, so light bounces back up in its colour
bpy.ops.object.camera_add(location=(0, 0, 0), rotation=(math.pi / 2, 0, 0)); cam = bpy.context.object; S.camera = cam; cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 128; S.cycles.use_denoising = True; S.render.resolution_x = 1024; S.render.resolution_y = 512; S.render.image_settings.file_format = 'HDR'; S.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('hdr done')
