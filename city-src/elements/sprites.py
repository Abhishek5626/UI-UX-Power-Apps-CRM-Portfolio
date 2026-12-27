# SPRITES: hero walk + scooter sheets for the web page, rendered at the city's camera (ortho, az -45, el 35) and sun.
# Run: blender -b -P elements/sprites.py -- <abs out dir> [samples 24] [size 128]
# Writes hero_walk_<dir>.png (4 frames) and hero_scooter_<dir>.png (3 frames): one row of square frames, transparent.
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import people as pp
from people import TOWN_SCALE, lin
from hero import make_hero
R = math.radians
a = sys.argv[sys.argv.index('--') + 1:]
OUT, SAMPLES, SIZE = a[0], int(a[1]) if len(a) > 1 else 24, int(a[2]) if len(a) > 2 else 128
MU = TOWN_SCALE / 1.75
HEAD = {'s': 45, 'se': 90, 'e': 135, 'ne': 180, 'n': 225, 'nw': 270, 'w': 315, 'sw': 0}   # heading_deg per screen direction

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
for d in prefs.devices: d.use = d.type != 'CPU'
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = 'GPU', SAMPLES, True
sc.view_settings.view_transform = 'AgX'
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = SIZE
sc.render.image_settings.file_format, sc.render.image_settings.color_mode = 'PNG', 'RGBA'

# city sky + sun (city.py values)
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = lin('#D8DADF'); bg.inputs['Strength'].default_value = 0.13
def sun(name, loc, energy, color, angle, k=0):
    l = bpy.data.lights.new(name, 'SUN'); l.energy, l.color, l.angle = energy, color, angle
    if k:
        l.color = (1, 1, 1); l.use_temperature, l.temperature = True, k
    ob = bpy.data.objects.new(name, l); ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(ob)
az = R(-137)
sun('SUN', (12.35 * math.cos(az), 12.35 * math.sin(az), 9.65), 7.3, (1, .8, .6), R(18), 4300)
sun('FILL', (1.5, -1.5, 7.5), 1.3 * 1.045, (1, .89, .75), R(60))

# camera: same angle as city.py; frame sized so the hero fills ~70% of the height
EL, AZ = R(35), R(-45)
VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))
HU = 1.03 * TOWN_SCALE * 1.02   # hero height in scene units
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = HU * math.cos(EL) / 0.70
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = Vector((0, 0, HU * 0.47)); cam.location = tgt + VIEW * 50
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()

def mat(hexc, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(hexc); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(hexc); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m

def scooter():
    """Classic step-through scooter in metres (nose toward -Y), cream body with sage legshield, round headlamp."""
    root = bpy.data.objects.new('scooter', None); sc.collection.objects.link(root); root.scale = (MU,) * 3
    def part(kind, loc, scl, m, rot=(0, 0, 0)):
        getattr(bpy.ops.mesh, f'primitive_{kind}_add')(**({'radius': 1} if kind == 'uv_sphere' else {'size': 1} if kind == 'cube' else {'radius': 1, 'depth': 1}))
        o = bpy.context.object; o.location, o.scale, o.rotation_euler = loc, scl, rot; o.parent = root
        o.data.materials.append(m)
        if kind != 'cube': bpy.ops.object.shade_smooth()
        return o
    cream, sage, dark, chrome, seat = mat('#E8E2D8', .4), mat('#8FA58B', .4), mat('#2C2825', .7), mat('#B9B6B0', .25, 1), mat('#4A3F38', .6)
    for y in (-0.55, 0.5):   # wheels
        part('cylinder', (0, y, 0.17), (0.17, 0.17, 0.07), dark, (0, R(90), 0)); part('cylinder', (0, y, 0.17), (0.08, 0.08, 0.075), chrome, (0, R(90), 0))
    part('cube', (0, 0.0, 0.2), (0.22, 0.55, 0.035), sage)                 # floorboard
    part('cube', (0, -0.42, 0.55), (0.2, 0.05, 0.36), sage, (R(-12), 0, 0))     # leg shield
    part('cube', (0, 0.42, 0.42), (0.2, 0.42, 0.2), cream)                 # rear engine cowl
    part('cube', (0, 0.42, 0.66), (0.18, 0.3, 0.05), seat)                 # seat
    part('cube', (0, -0.5, 0.36), (0.12, 0.12, 0.2), cream)                # front fender mount
    part('cylinder', (0, -0.46, 0.78), (0.025, 0.025, 0.66), chrome, (R(-12), 0, 0))   # steering column
    part('cube', (0, -0.43, 1.1), (0.4, 0.04, 0.04), chrome)              # handlebar
    part('uv_sphere', (0, -0.52, 1.0), (0.1, 0.07, 0.1), cream)            # headlamp housing
    part('uv_sphere', (0, -0.59, 1.0), (0.065, 0.03, 0.065), mat('#FFF3C9', .2))
    return root

def render(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)

import numpy as np
def pack(files, out):
    ims = [bpy.data.images.load(f) for f in files]
    px = np.concatenate([np.array(i.pixels[:], dtype=np.float32).reshape(SIZE, SIZE, 4) for i in ims], axis=1)
    o = bpy.data.images.new('p', SIZE * len(ims), SIZE, alpha=True); o.pixels = px.ravel().tolist(); o.filepath_raw = out; o.file_format = 'PNG'; o.save()

os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, '_t'); os.makedirs(TMP, exist_ok=True)
walk, stand = make_hero((0, 0, 0), 0, TOWN_SCALE, 'walk'), make_hero((0, 0, 0), 0, TOWN_SCALE, 'stand')
def vis(o, on):
    o.hide_render = not on
    for c in o.children_recursive: c.hide_render = not on or c.name.startswith('hero.ring')   # the figure's base ring
sco = scooter(); rider = make_hero((0, 0.02, 0.2 * MU * 1.0), 0, TOWN_SCALE, 'stand')
# frames: walk = step, passing (stand, bob), mirrored step, passing; scooter = 3 bobs
WALK = [(walk, 1, 0), (stand, 1, 0.004), (walk, -1, 0), (stand, 1, 0.004)]
for d, h in HEAD.items():
    for name, seq in (('walk', WALK), ('scooter', [(None, 1, z) for z in (0, 0.006, 0.0)])):
        files = []
        for i, (fig, mx, z) in enumerate(seq):
            for o in (walk, stand, rider, sco): vis(o, False)
            if name == 'walk':
                vis(fig, True); fig.rotation_euler = (0, 0, R(h)); fig.scale.x = abs(fig.scale.x) * mx; fig.location.z = z
            else:
                vis(sco, True); vis(rider, True)
                for o in (sco, rider): o.rotation_euler = (0, 0, R(h)); o.location.z = z * 1 if o is sco else z + 0.2 * MU
                sco.location.z = z
            f = os.path.join(TMP, f'{name}_{d}_{i}.png'); render(f); files.append(f)
        pack(files, os.path.join(OUT, f'hero_{name}_{d}.png'))
print('done')
