"""
His temper smoke, simulated (Mantaflow) and rendered as a see-through flipbook for the site (user, 20 Dec: the
CSS wisps looked cheap). A small puffing source at the bottom; the smoke rises, curls and thins out.
Run: blender -b --factory-startup -t 4 -P smoke.py -- <outdir>
"""
import bpy, os, sys

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FR = 172  # 90 frames of warm-up, then the 72 the flipbook loops
sc.frame_start, sc.frame_end = 1, FR

# The source: a small sphere that puffs (its smoke rate pulses), with a little turbulence.
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(0, 0, 0.3))
src = bpy.context.object
bpy.ops.object.quick_smoke()
dom = next(o for o in sc.objects if o.name.startswith('Smoke Domain'))
dom.scale = (1.7, 1.7, 2.7); dom.location = (0, 0, 2.4)
ds = dom.modifiers['Fluid'].domain_settings
ds.resolution_max = 128
ds.use_noise = True; ds.noise_scale = 2
ds.alpha = 0.4; ds.beta = 3.0  # light, hot smoke: it climbs fast in separate puffs  # density sinks less, heat lifts more
ds.vorticity = 0.9  # curls
ds.use_dissolve_smoke = True; ds.dissolve_speed = 24; ds.use_dissolve_smoke_log = True
ds.cache_frame_start, ds.cache_frame_end = 1, FR
ds.cache_directory = os.path.join(OUT, 'cache')
ds.cache_type = 'ALL'
fs = src.modifiers['Fluid'].flow_settings
fs.smoke_color = (0.32, 0.3, 0.34)
fs.temperature = 3.2
fs.density = 1.0
fs.use_initial_velocity = True; fs.velocity_normal = 1.4
fs.surface_distance = 0.6
for f, d in [(f, 1.0 if (f // 6) % 2 == 0 else 0.0) for f in range(1, FR + 1, 6)]:  # on/off: one puff after another
    fs.density = d; fs.keyframe_insert('density', frame=f)
src.hide_render = True
# A turbulence field, so it curls and billows instead of rising as a column.
bpy.ops.object.effector_add(type='TURBULENCE', location=(0, 0, 1.6))
tb = bpy.context.object; tb.field.strength = 1.2; tb.field.size = 0.9; tb.field.flow = 0.2
with bpy.context.temp_override(object=dom, active_object=dom, selected_objects=[dom]):
    bpy.ops.fluid.bake_all()
print('BAKED', flush=True)

# Smoke shading: soft grey, lit from the top left, faintly warm in the core.
m = dom.active_material
pv = m.node_tree.nodes['Principled Volume']
pv.inputs['Color'].default_value = (0.93, 0.9, 0.97, 1)  # soft lilac-white steam, not grey
pv.inputs['Density'].default_value = 3.0

sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
for d in prefs.devices: d.use = True
sc.cycles.device = 'GPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 192, 320
sc.render.film_transparent = True
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
key = bpy.data.objects.new('key', bpy.data.lights.new('key', 'SUN')); sc.collection.objects.link(key)
key.data.energy = 3.2; key.rotation_euler = (0.7, -0.6, 0.3)
rim = bpy.data.objects.new('rim', bpy.data.lights.new('rim', 'SUN')); sc.collection.objects.link(rim)
rim.data.energy = 6; rim.data.color = (1, 0.92, 0.96); rim.rotation_euler = (-2.3, 0.3, 0)  # from behind: a soft glow through the thin edges
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 5.6
cam.location = (0, -8, 2.5); cam.rotation_euler = (1.5708, 0, 0)
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
for f in range(92, 92 + 80, 2):  # 40 frames from the settled stretch (the last 8 blend into the first)
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, f'f{f:03d}.png')
    bpy.ops.render.render(write_still=True)
print('RENDERED', flush=True)
