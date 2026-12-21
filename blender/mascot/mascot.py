"""
Glint in Blender: the flower head (8 soft lobes, as the site's head), glossy eyes, a smile; 4 premium skins to pick from.
Run: blender -b --factory-startup -t 4 -P mascot.py -- <outdir>
"""
import bpy, math, os, sys

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# Render: Cycles on the GPU (OptiX), denoised.
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
prefs.get_devices()
for d in prefs.devices: d.use = True
sc.cycles.device = 'GPU'
sc.cycles.samples = 96
sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 640
sc.render.film_transparent = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

# Studio light (Blender's own HDRI) plus a soft key and a rim.
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
env = w.node_tree.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(os.path.join(os.path.dirname(bpy.app.binary_path), f'{bpy.app.version[0]}.{bpy.app.version[1]}', 'datafiles', 'studiolights', 'world', 'studio.exr'))
w.node_tree.links.new(env.outputs['Color'], w.node_tree.nodes['Background'].inputs['Color'])
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.55
def area(name, loc, energy, size, colour=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = colour
    o = bpy.data.objects.new(name, l); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (0, 0, 0)
    c = o.constraints.new('TRACK_TO'); c.target = head; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

# The head: a sphere, its front silhouette pushed into 8 soft lobes, a little flatter front to back.
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1)
head = bpy.context.object; head.name = 'head'
for v in head.data.vertices:
    x, y, z = v.co
    a = math.atan2(z, x)
    f = 0.88 + 0.12 * abs(math.cos(4 * a)) ** 0.7
    v.co = (x * f, y * 0.82, z * f)
for p in head.data.polygons: p.use_smooth = True
head.modifiers.new('s', 'SUBSURF').levels = 1

def add(obj, name, mat):
    obj.name = name; obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = True
    return obj

def principled(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m

ink = principled('ink', **{'Base Color': (0.01, 0.01, 0.015, 1), 'Roughness': 0.08, 'Coat Weight': 1.0})
white = principled('glint', **{'Base Color': (1, 1, 1, 1), 'Emission Color': (1, 1, 1, 1), 'Emission Strength': 4})
# Eyes: glossy black ovals, each with a catch-light, set into the face.
for sx in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.13, location=(sx * 0.3, -0.74, 0.08))
    e = add(bpy.context.object, f'eye{sx}', ink); e.scale = (0.85, 0.5, 1.15)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.04, location=(sx * 0.3 + 0.035, -0.81, 0.15))
    add(bpy.context.object, f'glint{sx}', white)
# Smile: a small arc of a torus.
bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.022, major_segments=64, minor_segments=16, location=(0, -0.77, -0.16), rotation=(math.pi / 2, 0, 0))
sm = add(bpy.context.object, 'smile', ink)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for v in sm.data.vertices: v.select = v.co.y > -0.02  # local y after rotation = world z: keep the lower half
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')

area('key', (-2.6, -3.2, 2.8), 150, 3.0, (1, 0.97, 0.95))
area('rim', (2.8, 1.8, 1.6), 220, 2.0, (0.85, 0.9, 1))
area('fill', (2.2, -3.0, -1.0), 30, 4.0, (1, 0.92, 0.97))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0.35, -6.2, 0.55); cam.data.lens = 85
c = cam.constraints.new('TRACK_TO'); c.target = head; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

def skin(name, stops, **kw):
    """Pastel gradient across the head (pink top-left to lilac to mint bottom-right) into a Principled BSDF."""
    m = principled(name, **kw)
    n, l = m.node_tree.nodes, m.node_tree.links
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.radians(-40), 0)
    gr = n.new('ShaderNodeTexGradient'); ramp = n.new('ShaderNodeValToRGB')
    mp.inputs['Location'].default_value = (0.5, 0, 0); mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
    l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], gr.inputs['Vector']); l.new(gr.outputs['Fac'], ramp.inputs['Fac'])
    cr = ramp.color_ramp; cr.elements[0].position, cr.elements[0].color = stops[0]; cr.elements[1].position, cr.elements[1].color = stops[-1]
    for pos, col in stops[1:-1]:
        e = cr.elements.new(pos); e.color = col
    b = n['Principled BSDF']; l.new(ramp.outputs['Color'], b.inputs['Base Color'])
    if 'Subsurface Weight' in kw: l.new(ramp.outputs['Color'], b.inputs['Subsurface Radius'])
    return m

P = [(0.0, (1.0, 0.36, 0.62, 1)), (0.5, (0.55, 0.42, 1.0, 1)), (1.0, (0.36, 0.84, 0.7, 1))]
SKINS = {
    'A': ('Soft-touch gummy (subsurface, satin coat)', skin('A', P, **{'Roughness': 0.42, 'Subsurface Weight': 0.6, 'Subsurface Scale': 0.25, 'Coat Weight': 0.5, 'Coat Roughness': 0.25})),
    'B': ('Candy glass (see-through, rainbow film)', skin('B', P, **{'Roughness': 0.05, 'Transmission Weight': 0.35, 'IOR': 1.45, 'Thin Film Thickness': 380, 'Thin Film IOR': 1.4, 'Coat Weight': 1.0})),
    'C': ('Velvet flock (matte, soft sheen)', skin('C', P, **{'Roughness': 0.9, 'Sheen Weight': 1.0, 'Sheen Roughness': 0.35, 'Sheen Tint': (1, 0.9, 1, 1)})),
    'D': ('Aurora pearl (pearly, shifting colour)', skin('D', P, **{'Metallic': 0.35, 'Roughness': 0.22, 'Thin Film Thickness': 520, 'Thin Film IOR': 1.45, 'Coat Weight': 1.0, 'Coat Roughness': 0.05})),
}
ONLY = sys.argv[sys.argv.index('--') + 2:] if len(sys.argv) > sys.argv.index('--') + 2 else None
for key, (label, mat) in ([] if '--export' in sys.argv else SKINS.items()):
    if ONLY and key not in ONLY: continue
    head.data.materials.clear(); head.data.materials.append(mat)
    sc.render.filepath = os.path.join(OUT, f'mascot-{key}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', key, label, flush=True)

# EXPORT: the head alone (eyes, mouth and outfits stay live on the site, so they can move), Draco, for three.js.
if '--export' in sys.argv:
    for o in list(sc.objects):
        if o.type == 'MESH' and o is not head: bpy.data.objects.remove(o)
    head.modifiers['s'].levels = 2
    bpy.ops.object.select_all(action='DESELECT'); head.select_set(True); bpy.context.view_layer.objects.active = head
    bpy.ops.object.modifier_apply(modifier='s')
    dst = sys.argv[sys.argv.index('--export') + 1]
    os.makedirs(dst, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(dst, 'head.glb'), use_selection=True, export_materials='NONE', export_texcoords=False,
                              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=8, export_draco_position_quantization=14, export_draco_normal_quantization=10)
    print('EXPORTED', flush=True)
