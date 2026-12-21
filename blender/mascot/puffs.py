"""Stylised 3D steam for Glint's temper: soft round puffs (metaball clusters) that rise, swell, curl and shrink away,
in his velvet shading. Procedural, so the loop is exact. 48 frames, 192x320, transparent.
Run: blender -b --factory-startup -P puffs.py -- <outdir> [test]
"""
import bpy, os, sys, math, random

args = sys.argv[sys.argv.index('--') + 1:]
OUT = args[0]
TEST = len(args) > 1
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
N = 48  # loop length in frames

# Soft, matte-velvet steam: lilac-white with a little subsurface glow and sheen.
mat = bpy.data.materials.new('steam'); mat.use_nodes = True
b = mat.node_tree.nodes['Principled BSDF']
# Pastel by height: lilac at the base of each puff, pink-white on top (his own colours).
nt = mat.node_tree
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -0.6; mp.inputs['From Max'].default_value = 0.9
nt.links.new(tc.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mp.inputs['Value']); nt.links.new(mp.outputs['Result'], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (0.62, 0.56, 0.98, 1)
ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (1.0, 0.72, 0.9, 1)
mid = ramp.color_ramp.elements.new(0.5); mid.color = (0.96, 0.93, 1.0, 1)
nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = 0.7
b.inputs['Subsurface Weight'].default_value = 0.35
b.inputs['Subsurface Radius'].default_value = (0.6, 0.5, 0.8)
b.inputs['Sheen Weight'].default_value = 0.6
b.inputs['Sheen Tint'].default_value = (1, 0.86, 0.97, 1)
b.inputs['Coat Weight'].default_value = 0.0


# Three streams from the top of his head; each emits one puff per loop, phases staggered.
random.seed(7)
# Each puff is its own metaball object (distinct base names, so puffs don't melt into each other), built as a
# cauliflower: a ring of lobes around a raised crown, so the silhouette is bumpy like a cloud, not a blob.
def cloud():
    lobes = [(0, 0, 0.18, 1.0)]
    for i in range(6):
        a = i / 6 * math.tau + random.uniform(-0.2, 0.2)
        lobes.append((math.cos(a) * 0.32, math.sin(a) * 0.12, random.uniform(-0.06, 0.08), random.uniform(0.62, 0.8)))
    for i in range(3):
        a = i / 3 * math.tau + 0.5
        lobes.append((math.cos(a) * 0.16, math.sin(a) * 0.08, 0.36, random.uniform(0.5, 0.62)))
    return lobes
LANES = [-0.3, 0.18, -0.08, 0.34]  # where each puff leaves his head
PUFF, elems = [], []
for i, x in enumerate(LANES):
    mb = bpy.data.metaballs.new(f'puff{i}'); mb.resolution = 0.03; mb.render_resolution = 0.018; mb.threshold = 0.6
    o = bpy.data.objects.new(chr(65 + i) + 'puff', mb); sc.collection.objects.link(o); o.data.materials.append(mat)
    lobes = cloud()
    PUFF.append((x, i / len(LANES), lobes, o)); elems.append([mb.elements.new() for _ in lobes])

def place(t):
    """t in [0,1): the loop's time."""
    for (x, ph, lobes, o), els in zip(PUFF, elems):
        u = (t + ph) % 1  # this puff's own life, 0 born .. 1 gone
        ease = 1 - (1 - u) ** 1.6  # quick out of his head, slowing as it climbs
        sway = math.sin(u * math.pi * 1.4 + x * 7) * 0.2 * u  # a lazy curl
        grow = math.sin(min(1, u * 1.08) * math.pi) ** 0.7  # swell, then shrink away to nothing
        k = (0.16 + 0.36 * u) * grow
        o.location = (x + sway, 0, 0.1 + ease * 2.7)
        o.rotation_euler = (0, u * 0.6 * (1 if x > 0 else -1), 0)
        for (dx, dy, dz, s), e in zip(lobes, els):
            e.co = (dx * k * 2.4, dy * k * 2.4, dz * k * 2.4)
            e.radius = max(0.001, s * k)

sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
for d in prefs.devices: d.use = True
sc.cycles.device = 'GPU'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 192, 320
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'  # AgX greyed his pastels
sc.view_settings.exposure = -1.3  # Standard blew them out to white
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.95, 0.93, 1, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.1
def sun(name, e, rot, col=(1, 1, 1)):
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN')); sc.collection.objects.link(o)
    o.data.energy = e; o.rotation_euler = rot; o.data.color = col; o.data.angle = 0.6
sun('key', 3.4, (0.8, -0.5, 0.4))
sun('rim', 3.5, (-2.2, 0.4, 0), (1, 0.9, 0.97))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 3.4
cam.location = (0, -8, 1.55); cam.rotation_euler = (math.pi / 2, 0, 0)
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
frames = [0, 12, 24, 36] if TEST else range(N)
for f in frames:
    place(f / N)
    sc.render.filepath = os.path.join(OUT, f'p{f:03d}.png')
    bpy.ops.render.render(write_still=True)
print('RENDERED', flush=True)
