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

# ---- gold foil: taken straight from the reference cover photo (gold reads as red well above blue, the cover does not)
import numpy as np
src = bpy.data.images.load(os.path.join(HERE, 'ref', 'cover.jpg')); sw, sh = src.size; px = np.array(src.pixels[:], dtype=np.float32).reshape(sh, sw, 4)
mk = np.clip(((px[..., 0] - px[..., 2]) - .10) / .14, 0, 1); mk[:, :int(sw * .04)] = 0; mk[:, int(sw * .96):] = 0
mask = bpy.data.images.new('foilmask', sw, sh); mask.pixels = np.stack([mk, mk, mk, np.ones_like(mk)], -1).ravel(); mask.filepath_raw = os.path.join(TEX, 'foilmask.png'); mask.file_format = 'PNG'; mask.save(); mask = bpy.data.images.load(os.path.join(TEX, 'foilmask.png')); mask.colorspace_settings.name = 'Non-Color'; print('foil coverage', round(float(mk.mean()), 4))
# ---- leatherette: charcoal with a blue cast, fine pebble grain, semi-gloss; the foil is pressed in and metallic
lm = bpy.data.materials.new('leather'); lm.use_nodes = True; nt = lm.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
tc = nt.nodes.new('ShaderNodeTexCoord'); uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'src'; mt = nt.nodes.new('ShaderNodeTexImage'); mt.image = mask; mt.extension = 'EXTEND'; L(uvn.outputs[0], mt.inputs[0])
geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(geo.outputs['True Normal'], sep.inputs[0]); down = nt.nodes.new('ShaderNodeMath'); down.operation = 'LESS_THAN'; down.inputs[1].default_value = -.5; L(sep.outputs['Z'], down.inputs[0])
F = nt.nodes.new('ShaderNodeMath'); F.operation = 'MULTIPLY'; L(mt.outputs['Color'], F.inputs[0]); L(down.outputs[0], F.inputs[1])   # foil only on the outside face of the front cover
vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.feature = 'F1'; vor.inputs['Scale'].default_value = 210; L(tc.outputs['Object'], vor.inputs['Vector'])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], nz.inputs['Vector'])
grain = nt.nodes.new('ShaderNodeMath'); grain.operation = 'ADD'; L(vor.outputs['Distance'], grain.inputs[0]); L(nz.outputs[0], grain.inputs[1])
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .0016; L(grain.outputs[0], bp.inputs['Height'])
bp2 = nt.nodes.new('ShaderNodeBump'); bp2.invert = True; bp2.inputs['Strength'].default_value = .6; bp2.inputs['Distance'].default_value = .002; L(F.outputs[0], bp2.inputs['Height']); L(bp.outputs[0], bp2.inputs['Normal']); L(bp2.outputs[0], b.inputs['Normal'])
wr = nt.nodes.new('ShaderNodeValToRGB'); wr.color_ramp.elements[0].position = .53; wr.color_ramp.elements[1].position = .64; L(geo.outputs['Pointiness'], wr.inputs[0])
col = nt.nodes.new('ShaderNodeMix'); col.data_type = 'RGBA'; col.inputs['A'].default_value = (*hx('1a1d25'), 1); col.inputs['B'].default_value = (*hx('3b3f4c'), 1); L(wr.outputs[0], col.inputs['Factor'])
gold = nt.nodes.new('ShaderNodeMix'); gold.data_type = 'RGBA'; gold.inputs['B'].default_value = (*hx('d2a94e'), 1); L(F.outputs[0], gold.inputs['Factor']); L(col.outputs['Result'], gold.inputs['A']); L(gold.outputs['Result'], b.inputs['Base Color'])
rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['From Max'].default_value = 1.2; rg.inputs['To Min'].default_value = .34; rg.inputs['To Max'].default_value = .56; L(grain.outputs[0], rg.inputs['Value'])
rm = nt.nodes.new('ShaderNodeMix'); rm.data_type = 'FLOAT'; rm.inputs['B'].default_value = .3; L(F.outputs[0], rm.inputs['Factor']); L(rg.outputs[0], rm.inputs['A']); L(rm.outputs['Result'], b.inputs['Roughness'])
METAL = {'leather': F.outputs[0]}
# ---- pages
def page_mats(side, file):
    top = bpy.data.materials.new('pagetop'); top.use_nodes = True; nt = top.node_tree; b = nt.nodes['Principled BSDF']; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'src'
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, file)); t.extension = 'EXTEND'; nt.links.new(uv.outputs[0], t.inputs[0])
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.inputs['A'].default_value = (*hx('e6ecf3'), 1); nt.links.new(t.outputs['Alpha'], m.inputs['Factor']); nt.links.new(t.outputs['Color'], m.inputs['B']); nt.links.new(m.outputs['Result'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92
    edge = bpy.data.materials.new('pageedge'); edge.use_nodes = True; nt = edge.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 700
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*hx('c3c8cf'), 1); cr.color_ramp.elements[1].color = (*hx('eef1f5'), 1); nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9
    return top, edge
OBJ = {}
for side, name in ((1, 'R'), (-1, 'L')):
    c = prism('cover' + name, outline(CW, CH, .036, .004, side), 0, .014); bv = c.modifiers.new('b', 'BEVEL'); bv.width = .004; bv.segments = 3; bv.limit_method = 'ANGLE'; c.data.materials.append(lm); apply_mods(c); OBJ['cover' + name] = c
    cu = c.data.uv_layers.new(name='src')  # the photo's layout on the outside face: spine on the left when the book is closed
    for l in c.data.loops: co = c.data.vertices[l.vertex_index].co; cu.data[l.index].uv = ((-co.x / CW, co.y / CH + .5) if side < 0 else (0, 0))
    # page block: a curved sheet given thickness, trimmed to rounded outer corners
    nx = 40; xs = [side * PW * i / nx for i in range(nx + 1)]; V = [(x, y, pageZ(x)) for y in (-PH / 2 - .01, PH / 2 + .01) for x in xs] + [(x, y, .012) for y in (-PH / 2 - .01, PH / 2 + .01) for x in xs]; N = nx + 1
    F = [(i, i + 1, N + i + 1, N + i) for i in range(nx)] + [(2 * N + i, 3 * N + i, 3 * N + i + 1, 2 * N + i + 1) for i in range(nx)] + [(i, 2 * N + i, 2 * N + i + 1, i + 1) for i in range(nx)] + [(N + i, N + i + 1, 3 * N + i + 1, 3 * N + i) for i in range(nx)] + [(0, N, 3 * N, 2 * N), (nx, 2 * N + nx, 3 * N + nx, N + nx)]
    me = bpy.data.meshes.new('page' + name); me.from_pydata(V, [], F); p = bpy.data.objects.new('page' + name, me); S.collection.objects.link(p); bpy.context.view_layer.objects.active = p; p.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    cut = prism('cut', outline(PW, PH, .043, .0005, side), -.1, .2); bo = p.modifiers.new('cut', 'BOOLEAN'); bo.operation = 'INTERSECT'; bo.object = cut; bo.solver = 'EXACT'; apply_mods(p); bpy.data.objects.remove(cut)
    top, edge = page_mats(side, 'pagel.png' if side < 0 else 'pager.png'); p.data.materials.clear(); p.data.materials.append(edge); p.data.materials.append(top); uv = p.data.uv_layers.new(name='src'); x0 = 0 if side > 0 else -PW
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
        elif kind == 'METAL':
            for m in o.data.materials:
                t = m.node_tree; e = t.nodes.new('ShaderNodeEmission'); out_ = [x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'][0]; t.links.new(METAL[m.name], e.inputs['Color']); t.links.new(e.outputs[0], out_.inputs['Surface'])
            bpy.ops.object.bake(type='EMIT')
        else: bpy.ops.object.bake(type=kind)
    fm = bpy.data.materials.new(o.name); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .9
    def tex(kind): t = nt.nodes.new('ShaderNodeTexImage'); t.image = out[kind]; return t
    nt.links.new(tex('DIFFUSE').outputs['Color'], b.inputs['Base Color'])
    if 'NORMAL' in out: nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('NORMAL').outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if 'ROUGHNESS' in out: nt.links.new(tex('ROUGHNESS').outputs['Color'], b.inputs['Roughness'])
    if 'METAL' in out: nt.links.new(tex('METAL').outputs['Color'], b.inputs['Metallic'])
    o.data.materials.clear(); o.data.materials.append(fm)
    for l in list(o.data.uv_layers):
        if l.name != 'bake': o.data.uv_layers.remove(l)
    print('baked', o.name, kinds)
FINAL = [(OBJ['coverR'], 1024, ('DIFFUSE', 'NORMAL', 'ROUGHNESS')), (OBJ['coverL'], 2048, ('DIFFUSE', 'NORMAL', 'ROUGHNESS', 'METAL')), (OBJ['pageR'], 2048, ('DIFFUSE',)), (OBJ['pageL'], 2048, ('DIFFUSE',))]
for o, size, kinds in FINAL: bake(o, size, kinds)
bpy.data.objects.remove(floor); bpy.ops.object.select_all(action='DESELECT')
for o in OBJ.values(): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_yup=False, export_image_format='JPEG', export_jpeg_quality=88)
print('exported', os.path.getsize(GLB) // 1024, 'KB')
