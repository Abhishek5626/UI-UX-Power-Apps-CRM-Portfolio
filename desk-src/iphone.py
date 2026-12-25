# Own iPhone-Pro-style phone for the desk, real size: 146.6 x 70.6 x 8.25 mm (1 unit = 210 mm).
# Run: blender -b -P iphone.py -- <prefix>   -> <prefix>_a.png (front), <prefix>_b.png (back). Needs tex/phone0.png (the screen, drawn in the page).
import bpy, bmesh, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); PRE = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
m = lambda v: v / 210
def mat(name, col, metal=0, rough=.5, **kw):
    M = bpy.data.materials.new(name); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    for k, v in kw.items(): b.inputs[k].default_value = v
    return M
def rr(name, w, h, r, z0, z1, M, bev=0, cx=0, cy=0, seg=20):   # rounded-rectangle slab, UV = its own bounding box
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('uv'); pts = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((qx * (w / 2 - r) + r * math.cos(a), qy * (h / 2 - r) + r * math.sin(a)))
    f = bm.faces.new([bm.verts.new((x, y, z0)) for x, y in pts]); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ex['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for fc in bm.faces:
        for l in fc.loops: l[uvl].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(M); o.location = (cx, cy, 0)
    if bev: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bev; bv.segments = 5; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(40)
    for p in me.polygons: p.use_smooth = True
    return o
def cyl(name, r, z0, z1, M, cx, cy, bev=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=z1 - z0, location=(cx, cy, (z0 + z1) / 2)); o = bpy.context.object; o.name = name; o.data.materials.append(M)
    if bev: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bev; bv.segments = 4; bv.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth(); return o
W, H, T = m(70.6), m(146.6), m(8.25)
# brushed titanium band: metal with a very fine stretched grain
ti = mat('titanium', (.52, .50, .46), 1, .34); nt = ti.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4, 4, 900)
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .06
nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0]); nt.links.new(nz.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
rr('band', W, H, m(11.5), -T / 2 + m(.5), T / 2 - m(.5), ti, bev=m(1.1))
# front: black glass to the edge, lit screen inside a 1.5 mm border, pill cut-out
rr('glass', W - m(1.6), H - m(1.6), m(10.7), T / 2 - m(.6), T / 2, mat('glass', (.004, .004, .005), 0, .04, **{'Coat Weight': 1}), bev=m(.35))
scr = mat('screen', (0, 0, 0), 0, .05); nt = scr.node_tree; b = nt.nodes['Principled BSDF']; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 'tex', 'phone0.png'))
nt.links.new(im.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0; b.inputs['Coat Weight'].default_value = 1
SW, SH = W - m(6.0), H - m(6.0); rr('screen', SW, SH, m(8.7), T / 2, T / 2 + m(.03), scr)
rr('island', m(20.5), m(6.1), m(3.05), T / 2 + m(.03), T / 2 + m(.05), mat('island', (.002, .002, .002), 0, .08), cy=SH / 2 - m(7.6))
cyl('frontlens', m(1.5), T / 2 + m(.05), T / 2 + m(.06), mat('flens', (.01, .012, .03), 0, .02, **{'Coat Weight': 1}), m(6.2), SH / 2 - m(7.6))
# back: frosted glass in the titanium tone, raised camera plateau with three lenses, flash and sensor
frost = mat('back', (.5, .47, .41), 0, .38, **{'Coat Weight': .3, 'Coat Roughness': .1})
rr('backglass', W - m(1.6), H - m(1.6), m(10.7), -T / 2, -T / 2 + m(.6), frost, bev=m(.35))
PX, PY = -(W / 2 - m(22.5)), H / 2 - m(23.5)   # back seen from behind: plateau top-left, so -x here mirrors correctly once flipped
PX = W / 2 - m(22.5)
rr('plateau', m(38.5), m(40), m(10.5), -T / 2 - m(1.4), -T / 2 + m(.1), frost, bev=m(1.2), cx=PX, cy=PY)
ring = mat('ring', (.5, .48, .44), 1, .22); lensg = mat('lens', (.003, .004, .008), 0, .02, **{'Coat Weight': 1}); inner = mat('inner', (.02, .025, .05), .6, .15)
for lx, ly in ((9.2, 9.6), (9.2, -9.6), (-8.6, 0)):
    cx, cy = PX + m(lx), PY + m(ly)
    cyl('ring', m(8.0), -T / 2 - m(3.1), -T / 2 - m(1.3), ring, cx, cy, bev=m(.45)); cyl('lens', m(6.7), -T / 2 - m(3.16), -T / 2 - m(3.0), lensg, cx, cy, bev=m(.1))
    cyl('iris', m(3.3), -T / 2 - m(3.2), -T / 2 - m(3.15), inner, cx, cy); cyl('pupil', m(1.5), -T / 2 - m(3.24), -T / 2 - m(3.19), mat('pupil', (0, 0, 0), 0, .03), cx, cy)
cyl('flash', m(3.1), -T / 2 - m(1.55), -T / 2 - m(1.35), mat('flash', (.95, .9, .75), 0, .3), PX - m(9.4), PY + m(11.4), bev=m(.15))
cyl('lidar', m(2.6), -T / 2 - m(1.5), -T / 2 - m(1.35), mat('lidar', (.01, .01, .012), 0, .1), PX - m(9.4), PY - m(11.4))
cyl('mic', m(.55), -T / 2 - m(1.45), -T / 2 - m(1.35), mat('mic', (.02, .02, .02), 0, .5), PX + m(0.3), PY - m(16.5))
# side buttons (as seen from the front): action + volume on the left, power on the right, camera control lower right
def btn(name, x, y, ln, wd=2.9): rr(name, m(1.0), m(ln), m(.45), -m(wd / 2), m(wd / 2), ti, bev=m(.25), cx=x, cy=y)
L, Rr = -W / 2 + m(.1), W / 2 - m(.1)
btn('action', L, H / 2 - m(31), 6.2); btn('volup', L, H / 2 - m(45.5), 10.2); btn('voldn', L, H / 2 - m(58.5), 10.2); btn('power', Rr, H / 2 - m(50), 15.5); btn('camctl', Rr, -H / 2 + m(48), 13.5)
dk = mat('port', (.01, .01, .01), .5, .4)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -H / 2 + m(.2), 0)); u = bpy.context.object; u.scale = (m(8.4), m(3), m(2.7)); bpy.ops.object.transform_apply(scale=True); u.data.materials.append(dk); bv = u.modifiers.new('b', 'BEVEL'); bv.width = m(1.3); bv.segments = 6
for i in range(5):
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=m(.6), depth=m(1), location=(sx * m(11 + i * 2.6), -H / 2 + m(.2), 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(dk)
ph = bpy.data.objects.new('phone', None); S.collection.objects.link(ph)
for o in list(S.objects):
    if o is not ph: o.parent = ph
bpy.context.view_layer.update()
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -T / 2 - m(3.3))); fl = bpy.context.object; fl.data.materials.append(mat('floor', (.66, .62, .82), 0, .85))
if len(sys.argv) > sys.argv.index('--') + 2:   # for the page
    for M in bpy.data.materials:
        b = M.node_tree.nodes['Principled BSDF']
        for ln in list(b.inputs['Normal'].links): M.node_tree.links.remove(ln)
    for o in S.objects: o.select_set(o.type == 'MESH')
    bpy.ops.export_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 2], use_selection=True, export_yup=False, export_format='GLB', export_apply=True, export_image_format='JPEG'); print('glb done'); sys.exit(0)
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 200; S.cycles.use_denoising = True; S.render.resolution_x = 1500; S.render.resolution_y = 1100; S.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(HERE, '..', 'public', 'studio', 'desk', 'studio.hdr')); nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .2
bpy.ops.object.light_add(type='AREA', location=(-.9, .5, 1.3)); l = bpy.context.object; l.data.energy = 16; l.data.size = 2.5; l.rotation_euler = (Vector((0, 0, 0)) - l.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 80
def shot(tag, loc):
    cam.location = loc; cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = PRE + tag + '.png'; bpy.ops.render.render(write_still=True)
ph.rotation_euler = (0, 0, .35); shot('_a', (.3, -1.45, 1.3))
ph.rotation_euler = (0, math.pi, -.35); fl.location.z = -T / 2 - m(.08); shot('_b', (.3, -1.45, 1.3))
bpy.ops.wm.save_as_mainfile(filepath=PRE + '.blend'); print('phone done')
