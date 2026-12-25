# Own desktop printer for the desk (after desk-src/ref/printer.jpg): white rounded slab 228 x 178 x 42 mm, recessed slot, a printed sheet running out over the front, black cable.
# Run: blender -b -P printer.py -- <prefix>  -> <prefix>_a.png (top-down, as the photo), <prefix>_b.png (three-quarter). Needs tex/price0.png (white card) and tex/price1.png (dark card).
import bpy, bmesh, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); PRE = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
m = lambda v: v / 210
def mat(name, col, metal=0, rough=.5, **kw):
    M = bpy.data.materials.new(name); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    for k, v in kw.items(): b.inputs[k].default_value = v
    return M
def rr(name, w, h, r, z0, z1, M, bev=0, cx=0, cy=0, seg=20):
    bm = bmesh.new(); pts = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((qx * (w / 2 - r) + r * math.cos(a), qy * (h / 2 - r) + r * math.sin(a)))
    f = bm.faces.new([bm.verts.new((x, y, z0)) for x, y in pts]); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ex['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(M); o.location = (cx, cy, 0)
    if bev: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bev; bv.segments = 6; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(40)
    for p in me.polygons: p.use_smooth = True
    return o
BW, BD, BH = m(228), m(178), m(42); SLW, SLD, SLY = m(160), m(73), m(31)
# moulded matt white plastic with a very fine texture
white = mat('shell', (.72, .72, .70), 0, .45); nt = white.node_tree; b = nt.nodes['Principled BSDF']; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .04
nt.links.new(nz.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
body = rr('body', BW, BD, m(19), 0, BH, white, bev=m(3.2))
lid = rr('lid', BW - m(9), BD - m(7), m(15.5), BH - m(.2), BH + m(.8), white, bev=m(.5))   # the raised top plate: its edge is the fine line inside the rim
for o in (body, lid):
    cut = rr('cut', SLW, SLD, m(5), BH - m(9), BH + m(5), white, cy=SLY); cut.display_type = 'WIRE'; cut.hide_render = True
    bo = o.modifiers.new('slot', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; o.modifiers.move(len(o.modifiers) - 1, 0)
dark = mat('inside', (.09, .09, .095), 0, .5)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, SLY, BH - m(8.8))); fl0 = bpy.context.object; fl0.scale = (SLW, SLD, 1); fl0.data.materials.append(mat('tray', (.58, .58, .57), 0, .5))
for sx in (-1, 1):   # four small black paper guides, and the thin feed gap in the back wall
    for sy in (m(26), m(-27)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * (SLW / 2 - m(2.6)), SLY + sy, BH - m(5.5))); g = bpy.context.object; g.scale = (m(5), m(12), m(6.5)); g.data.materials.append(dark)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, SLY + SLD / 2 - m(.4), BH - m(6.5))); gap = bpy.context.object; gap.scale = (SLW - m(14), m(1.2), m(1.8)); gap.data.materials.append(dark)
def paper(name, png, zf, w=m(148), ln=m(226), n=120):   # a sheet: u across, v along its length; zf(v) gives (y, z)
    M = bpy.data.materials.new(name); M.use_nodes = True; nt = M.node_tree; b = nt.nodes['Principled BSDF']; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 'tex', png)); nt.links.new(im.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62
    pn = nt.nodes.new('ShaderNodeTexImage'); pn.image = bpy.data.images.load(os.path.join(HERE, '..', 'public', 'studio', 'desk', 'tex', 'Paper001_NormalGL.jpg')); pn.image.colorspace_settings.name = 'Non-Color'
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (5, 5, 5); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .3
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], pn.inputs[0]); nt.links.new(pn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('uv'); V = [[bm.verts.new(((i / 8 - .5) * w, *zf(j / n))) for i in range(9)] for j in range(n + 1)]
    for j in range(n):
        for i in range(8):
            f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
            for l, (a, c) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uvl].uv = (a / 8, 1 - c / n)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(M)
    for p in me.polygons: p.use_smooth = True
    if o.data.polygons[0].normal.z < 0: o.data.flip_normals()
    sd = o.modifiers.new('s', 'SOLIDIFY'); sd.thickness = m(.12); sd.offset = -1
    return o
sm = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t)))
Y0 = SLY + SLD / 2 - m(3); YR = SLY - SLD / 2; YF = -BD / 2; TOP = BH + m(1.1)
def feed(v):   # out of the feed gap, up onto the top plate, over the front edge and down to the desk
    y = Y0 - v * m(226)
    if y > YR: z = BH - m(6.5) + (TOP - BH + m(6.5)) * sm((Y0 - y) / (Y0 - YR))
    elif y > YF + m(6): z = TOP
    else: z = m(.5) + (TOP - m(.5)) * (1 - sm((YF + m(6) - y) / m(62)))
    return y, z
paper('sheet', 'price0.png', feed)
p2 = paper('sheet2', 'price1.png', lambda v: (m(113) - v * m(226), m(.4) + m(1.2) * math.sin(v * 3.1) ** 2 * .3)); p2.location = (m(268), m(-55), 0); p2.rotation_euler = (0, 0, -.13)
# cable with a ribbed strain relief
rub = mat('rubber', (.003, .003, .003), 0, .7)
cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); pts = ((0, 89, 22), (0, 140, 6), (-22, 230, 2.4), (30, 340, 2.4), (115, 470, 2.4), (150, 660, 2.4)) if len(sys.argv) <= sys.argv.index('--') + 2 else ((0, 89, 22), (0, 135, 6), (-16, 200, 2.4), (22, 262, 2.4), (70, 300, 2.4))   # on the page the cable is short: it must not run across other objects; sp.bezier_points.add(len(pts) - 1)
for bp_, p in zip(sp.bezier_points, pts): bp_.co = (m(p[0]), m(p[1]), m(p[2])); bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
cu.bevel_depth = m(2.25); cu.bevel_resolution = 6; cab = bpy.data.objects.new('cable', cu); S.collection.objects.link(cab); cu.materials.append(rub)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=m(4.6), depth=m(16), location=(0, BD / 2 + m(7), m(22)), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(rub)
for i in range(5): bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=m(5.6), depth=m(1.4), location=(0, BD / 2 + m(2.5 + i * 2.8), m(22)), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(rub)
# desk: warm grey stone like the photo
fm = mat('desk', (.36, .33, .30), 0, .6); nt = fm.node_tree; b = nt.nodes['Principled BSDF']; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 8
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (.23, .205, .18, 1); mx.inputs['B'].default_value = (.30, .27, .235, 1); nt.links.new(nz.outputs[0], mx.inputs['Factor']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = .5; wv.inputs['Distortion'].default_value = 14; wv.inputs['Detail'].default_value = 6; wv.inputs['Detail Scale'].default_value = 1.4   # hairline veins
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .0; cr.color_ramp.elements[0].color = (1, 1, 1, 1); cr.color_ramp.elements[1].position = .035; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['B'].default_value = (.72, .7, .68, 1); nt.links.new(wv.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], m2.inputs['Factor']); nt.links.new(mx.outputs['Result'], m2.inputs['A']); nt.links.new(m2.outputs['Result'], b.inputs['Base Color'])
n3 = nt.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 260; bp3 = nt.nodes.new('ShaderNodeBump'); bp3.inputs['Strength'].default_value = .05; nt.links.new(n3.outputs[0], bp3.inputs['Height']); nt.links.new(bp3.outputs[0], b.inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(fm)
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 200; S.cycles.use_denoising = True; S.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .22
bpy.ops.object.light_add(type='AREA', location=(-1.6, 1.3, 3.0)); l = bpy.context.object; l.data.energy = 120; l.data.size = 3.0; l.rotation_euler = (Vector((0, 0, 0)) - l.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(1.3, -1.9, 1.3)); l2 = bpy.context.object; l2.data.energy = 26; l2.data.size = 3; l2.rotation_euler = (Vector((0, 0, 0)) - l2.location).to_track_quat('-Z', 'Y').to_euler()   # low front fill: keeps the paper's bend and the body's right side from going dirty
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 85
def shot(tag, loc, at, rx, ry):
    S.render.resolution_x = rx; S.render.resolution_y = ry; cam.location = loc; cam.rotation_euler = (Vector(at) - cam.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = PRE + tag + '.png'; bpy.ops.render.render(write_still=True)
if len(sys.argv) > sys.argv.index('--') + 2:   # for the page: plain materials (it lights them itself), cable as a mesh, no desk
    bpy.ops.object.select_all(action='DESELECT'); cab.select_set(True); bpy.context.view_layer.objects.active = cab; bpy.ops.object.convert(target='MESH')
    for M in bpy.data.materials:
        b = M.node_tree.nodes['Principled BSDF']
        for ln in list(b.inputs['Normal'].links): M.node_tree.links.remove(ln)
    for o in S.objects: o.select_set(o.type == 'MESH' and not o.name.startswith('cut') and not (o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'desk'))
    bpy.ops.export_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 2], use_selection=True, export_yup=False, export_format='GLB', export_apply=True, export_image_format='JPEG'); print('glb done'); sys.exit(0)
shot('_a', (0, m(-40), 5.3), (0, m(-40), 0), 1000, 1500)
shot('_b', (1.3, -2.6, 2.1), (m(60), m(-30), 0), 1500, 1050)
bpy.ops.wm.save_as_mainfile(filepath=PRE + '.blend'); print('printer done')
