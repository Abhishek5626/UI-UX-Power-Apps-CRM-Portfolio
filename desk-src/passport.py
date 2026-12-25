# Passport for the live desk page: covers and page blocks modelled in Blender, colour x soft shading, leather relief and
# roughness baked to textures on the GPU, exported Z-up so the nodes drop straight into the page's book group.
# Coordinates are the page's book-local ones, book open: spine on x=0, right half x>0, left half x<0.
# Run: blender -b -P passport.py -- <out.glb>
import bpy, bmesh, sys, math, os
argv = sys.argv[sys.argv.index('--') + 1:]; GLB = argv[0]
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex'); SCAN = os.path.join(HERE, '..', 'public', 'studio', 'desk', 'tex')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def hx(h): return tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4))
PW, PH = .8, 1.14; CW = PW + .015; CH = PH + .03
def pageZ(x): return .02 + .03 * math.sin(math.pi * min(1, abs(x) / PW) ** .6)
def outline(w, h, r_out, r_in, side, seg=10):  # rounded on the outer side, nearly square at the spine; side=+1 right half
    pts = []
    for (cx, cy, r, a0) in ((w - r_out, h / 2 - r_out, r_out, 0), (r_in, h / 2 - r_in, r_in, 90), (r_in, -h / 2 + r_in, r_in, 180), (w - r_out, -h / 2 + r_out, r_out, 270)):
        for k in range(seg + 1): a = math.radians(a0 + 90 * k / seg); pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts if side > 0 else [(-x, y) for x, y in reversed(pts)]
def prism(name, pts, z0, z1):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, z0)) for x, y in pts]); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, z1 - z0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
def apply_mods(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target='MESH')
    try: bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    except Exception: pass

# ---- leatherette: near-black navy, lighter where edges wear, scanned grain for relief and sheen
lm = bpy.data.materials.new('leather'); lm.use_nodes = True; nt = lm.node_tree; b = nt.nodes['Principled BSDF']
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.6, 2.6, 2.6); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
def scan(name): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(SCAN, name)); t.image.colorspace_settings.name = 'Non-Color'; nt.links.new(mp.outputs[0], t.inputs[0]); return t
n = scan('Leather026_NormalGL.jpg'); r = scan('Leather026_Roughness.jpg'); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 3.0; nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .3; rr.inputs['To Max'].default_value = .62; nt.links.new(r.outputs['Color'], rr.inputs['Value']); nt.links.new(rr.outputs[0], b.inputs['Roughness'])
geo = nt.nodes.new('ShaderNodeNewGeometry'); wr = nt.nodes.new('ShaderNodeValToRGB'); wr.color_ramp.elements[0].position = .52; wr.color_ramp.elements[1].position = .62; noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 9
mixn = nt.nodes.new('ShaderNodeMath'); mixn.operation = 'MULTIPLY'; nt.links.new(geo.outputs['Pointiness'], wr.inputs[0]); nt.links.new(wr.outputs[0], mixn.inputs[0]); nt.links.new(noise.outputs[0], mixn.inputs[1])
col = nt.nodes.new('ShaderNodeMix'); col.data_type = 'RGBA'; col.inputs['A'].default_value = (*hx('0f1430'), 1); col.inputs['B'].default_value = (*hx('2a3162'), 1); nt.links.new(mixn.outputs[0], col.inputs['Factor']); nt.links.new(col.outputs['Result'], b.inputs['Base Color'])
# ---- pages
def page_mats(side, file):
    top = bpy.data.materials.new('pagetop'); top.use_nodes = True; nt = top.node_tree; b = nt.nodes['Principled BSDF']; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'src'
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, file)); t.extension = 'EXTEND'; nt.links.new(uv.outputs[0], t.inputs[0])
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.inputs['A'].default_value = (*hx('e3ddd0'), 1); nt.links.new(t.outputs['Alpha'], m.inputs['Factor']); nt.links.new(t.outputs['Color'], m.inputs['B']); nt.links.new(m.outputs['Result'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92
    edge = bpy.data.materials.new('pageedge'); edge.use_nodes = True; nt = edge.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 700
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*hx('c9c2ae'), 1); cr.color_ramp.elements[1].color = (*hx('f1ecdf'), 1); nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9
    return top, edge
OBJ = {}
for side, name in ((1, 'R'), (-1, 'L')):
    c = prism('cover' + name, outline(CW, CH, .036, .004, side), 0, .014); bv = c.modifiers.new('b', 'BEVEL'); bv.width = .004; bv.segments = 3; bv.limit_method = 'ANGLE'; c.data.materials.append(lm); apply_mods(c); OBJ['cover' + name] = c
    # page block: a curved sheet given thickness, trimmed to rounded outer corners
    nx = 40; xs = [side * PW * i / nx for i in range(nx + 1)]; V = [(x, y, pageZ(x)) for y in (-PH / 2 - .01, PH / 2 + .01) for x in xs] + [(x, y, .012) for y in (-PH / 2 - .01, PH / 2 + .01) for x in xs]; N = nx + 1
    F = [(i, i + 1, N + i + 1, N + i) for i in range(nx)] + [(2 * N + i, 3 * N + i, 3 * N + i + 1, 2 * N + i + 1) for i in range(nx)] + [(i, 2 * N + i, 2 * N + i + 1, i + 1) for i in range(nx)] + [(N + i, N + i + 1, 3 * N + i + 1, 3 * N + i) for i in range(nx)] + [(0, N, 3 * N, 2 * N), (nx, 2 * N + nx, 3 * N + nx, N + nx)]
    me = bpy.data.meshes.new('page' + name); me.from_pydata(V, [], F); p = bpy.data.objects.new('page' + name, me); S.collection.objects.link(p); bpy.context.view_layer.objects.active = p; p.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    cut = prism('cut', outline(PW, PH, .043, .0005, side), -.1, .2); bo = p.modifiers.new('cut', 'BOOLEAN'); bo.operation = 'INTERSECT'; bo.object = cut; bo.solver = 'EXACT'; apply_mods(p); bpy.data.objects.remove(cut)
    top, edge = page_mats(side, 'c12_560x800.png' if side < 0 else 'c19_560x800.png'); p.data.materials.clear(); p.data.materials.append(edge); p.data.materials.append(top); uv = p.data.uv_layers.new(name='src'); x0 = 0 if side > 0 else -PW
    for poly in p.data.polygons:
        poly.material_index = 1 if poly.normal.z > .5 else 0
        for li in poly.loop_indices: co = p.data.vertices[p.data.loops[li].vertex_index].co; uv.data[li].uv = ((co.x - x0) / PW, co.y / PH + .5)
    OBJ['page' + name] = p

# ---- bake on the GPU under an even white sky: colour x soft shading (gutter, under-page, edges), plus leather relief and roughness
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 128; S.render.bake.margin = 8
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -.0005)); floor = bpy.context.object
def bake(o, size, kinds):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bk = o.data.uv_layers.new(name='bake'); o.data.uv_layers.active = bk; bk.active_render = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
    out = {}
    for kind in kinds:
        im = bpy.data.images.new(o.name + '_' + kind, size, size); out[kind] = im
        if kind != 'DIFFUSE': im.colorspace_settings.name = 'Non-Color'
        for m in o.data.materials: nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = im; m.node_tree.nodes.active = nd
        if kind == 'DIFFUSE': bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'} if o.name.startswith('cover') else {'DIRECT', 'INDIRECT', 'COLOR'})  # a cover shows both faces as the book opens, so no baked shadow on it
        else: bpy.ops.object.bake(type=kind)
    fm = bpy.data.materials.new(o.name); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .9
    def tex(kind): t = nt.nodes.new('ShaderNodeTexImage'); t.image = out[kind]; return t
    nt.links.new(tex('DIFFUSE').outputs['Color'], b.inputs['Base Color'])
    if 'NORMAL' in out: nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('NORMAL').outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if 'ROUGHNESS' in out: nt.links.new(tex('ROUGHNESS').outputs['Color'], b.inputs['Roughness'])
    o.data.materials.clear(); o.data.materials.append(fm)
    for l in list(o.data.uv_layers):
        if l.name != 'bake': o.data.uv_layers.remove(l)
    print('baked', o.name, kinds)
FINAL = [(OBJ['coverR'], 1024, ('DIFFUSE', 'NORMAL', 'ROUGHNESS')), (OBJ['coverL'], 1024, ('DIFFUSE', 'NORMAL', 'ROUGHNESS')), (OBJ['pageR'], 2048, ('DIFFUSE',)), (OBJ['pageL'], 2048, ('DIFFUSE',))]
for o, size, kinds in FINAL: bake(o, size, kinds)
bpy.data.objects.remove(floor); bpy.ops.object.select_all(action='DESELECT')
for o in OBJ.values(): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_yup=False, export_image_format='JPEG', export_jpeg_quality=88)
print('exported', os.path.getsize(GLB) // 1024, 'KB')
