# Option B (real-time city) asset export: city_blends/*.blend -> rt/assets/<key>.glb (Draco, metres, glTF Y-up).
#   blender -b --factory-startup -P rt/rt_export.py -- ground|my_studio|...|places|all|full   (full = through city.py's build)
# Every mesh is evaluated (modifiers, booleans, curves), moved to world metres, its material's colour estimated from the
# node tree and written as a per-corner colour; then everything is joined per (look, 40 m tile) so the page draws a few
# hundred meshes, not 6000. Looks: solid (lit), glow (unlit), glass (see-through), leaf (lit + sway), water, pin_<key>.
# Heavy kit parts are thinned: tree leaves -> voxel blob + decimate, grass blades dropped, flags/kerbs/edging planar-dissolved.
import bpy, bmesh, sys, os, math, json, time, zlib
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.dirname(HERE)
sys.path.insert(0, CITY)
import types
if 'PIL' not in sys.modules:   # layout_plan draws a plan image with PIL; Blender's python has none (as city.py)
    _s = types.ModuleType('PIL'); _s.Image = _s.ImageDraw = types.SimpleNamespace()
    _s.ImageFont = types.SimpleNamespace(truetype=lambda *a, **k: None); sys.modules['PIL'] = _s
import layout_plan as L

TOWN_SCALE, ADULT_M = 0.37, 1.75          # elements/ground.py
MU = TOWN_SCALE / ADULT_M                 # scene units per metre
PAVE_Z = 0.04 + 0.12 - 0.015              # ground.py PAVE_Z (KERB_H 0.12) in metres
TILE = 40.0
BUDGET = {'ground': 650_000, 'place': 95_000}   # solid tris per exported group   # tris per exported group (phone-first: ~1.6 M for the whole city)
MAX_TRIS = 2500                           # per source object after evaluation (a person, a car, a shopfront)
OUT = os.environ.get('RT_OUT') or os.path.join(HERE, 'assets')   # RT_OUT=rt/assets/src keeps rt_bake.py's source apart
BLEND = {'My Studio': 'my_studio', 'Starbucks': 'starbucks', 'Nike': 'nike', 'My Work': 'my_work', "McDonald's": 'mcdonalds',
         'Travel': 'travel', 'Say Hello': 'say_hello'}
POS = {BLEND[n]: c for n, c, f, k, s in L.PLACES if n in BLEND}
DROP = ('gk_blade', 'pin.halo', 'shadow_catch')          # grass blades: lawn colour carries it; halos: the page draws pins
THIN = {'gk_flag': 3, 'blk_edging': 3, 'gk_kerb': 3, 'gk_brick': 3, 'gk_gutter': 3, 'sea_wall': 3}   # planar-dissolve degrees
LEAF = ('leaves', 'tree_leaves', 'tree_blossom', 'blk_shrub', 'hedge', 'canopy')


# ---------------------------------------------------------------- material -> (linear rgb, look, emission)
def _rgb(v):
    return tuple(v[:3]) if hasattr(v, '__len__') and len(v) >= 3 else (float(v),) * 3


def _mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def colour(sock, pick, depth=0):
    """Estimated linear colour flowing into a socket. pick in [0,1): the object's random, for per-object ramps."""
    if depth > 12:
        return (0.5, 0.5, 0.5)
    if not sock.is_linked:
        return _rgb(sock.default_value)
    n = sock.links[0].from_node
    t = n.type
    if t == 'RGB':
        return _rgb(n.outputs[0].default_value)
    if t == 'VALTORGB':
        els = n.color_ramp.elements
        src = n.inputs['Fac']
        per_obj = src.is_linked and _feeds_random(src.links[0].from_node)
        if per_obj or not src.is_linked:
            f = pick if per_obj else src.default_value
            return _rgb(n.color_ramp.evaluate(f))
        return tuple(sum(e.color[i] for e in els) / len(els) for i in range(3))
    if t in ('HUE_SAT',):
        c = colour(n.inputs['Color'], pick, depth + 1)
        return tuple(x * n.inputs['Value'].default_value for x in c)
    if t in ('MIX', 'MIX_RGB'):
        cols = [s for s in n.inputs if s.type == 'RGBA']
        fac = n.inputs[0]
        f = 0.5 if fac.is_linked else float(fac.default_value if not hasattr(fac.default_value, '__len__') else 0.5)
        if len(cols) >= 2:
            a, b = colour(cols[0], pick, depth + 1), colour(cols[1], pick, depth + 1)
            bt = getattr(n, 'blend_type', 'MIX')   # r3: a MULTIPLY tint (street_mats ROAD_TINT) was read as the tint itself -> road ~8x too bright
            if cols[1].is_linked and cols[1].links[0].from_node.type != 'TEX_BRICK':   # measured r3: blending by a linked (texture/ramp) operand darkened walls 2x and lit lawns 1.6x vs Cycles; keep the plain mix there
                bt = 'MIX'
            if bt == 'MULTIPLY':
                b = tuple(x * y for x, y in zip(a, b))
            elif bt == 'ADD':
                b = tuple(x + y for x, y in zip(a, b))
            elif bt == 'SUBTRACT':
                b = tuple(max(0.0, x - y) for x, y in zip(a, b))
            elif bt == 'DARKEN':
                b = tuple(min(x, y) for x, y in zip(a, b))
            elif bt == 'LIGHTEN':
                b = tuple(max(x, y) for x, y in zip(a, b))
            elif bt == 'SCREEN':
                b = tuple(1 - (1 - x) * (1 - y) for x, y in zip(a, b))
            return _mix(a, b, f)
    if t == 'TEX_BRICK':   # r4: fillers._courses multiplies tile/brick courses into the base; following Color1 read every roof as 0.94 grey (roof gain 0.18-0.35)
        i = n.inputs
        mo, w, h = i['Mortar Size'].default_value, max(1e-6, i['Brick Width'].default_value), max(1e-6, i['Row Height'].default_value)
        m = min(1.0, 1 - max(0.0, 1 - mo / w) * max(0.0, 1 - mo / h))   # mortar share of the area
        c1, c2, cm = (_rgb(i[k].default_value) if not i[k].is_linked else colour(i[k], pick, depth + 1) for k in ('Color1', 'Color2', 'Mortar'))
        return tuple((a + b) / 2 * (1 - m) + c * m for a, b, c in zip(c1, c2, cm))
    if t == 'TEX_IMAGE' and n.image and n.image.pixels:
        px = n.image.pixels[:]
        k = max(1, len(px) // 4 // 4096)
        s = [sum(px[i * 4 + c] for i in range(0, len(px) // 4, k)) for c in range(3)]
        cnt = len(range(0, len(px) // 4, k))
        return tuple(x / cnt for x in s)
    for s in n.inputs:   # anything else (bright/contrast, gamma, curves, groups): follow the first colour input
        if s.type == 'RGBA':
            return colour(s, pick, depth + 1)
    return (0.5, 0.5, 0.5)


def _feeds_random(n, depth=0):
    if n.type == 'OBJECT_INFO' or (n.type == 'NEW_GEOMETRY'):
        return True
    if depth > 6:
        return False
    return any(_feeds_random(s.links[0].from_node, depth + 1) for s in n.inputs if s.is_linked)


def shader_of(m, pick):
    """(rgb, look, emission rgb) of a material."""
    if not m or not m.use_nodes:
        c = _rgb(m.diffuse_color) if m else (0.6, 0.6, 0.6)
        return c, 'solid', None
    out = next((n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None) or \
        next((n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if not out or not out.inputs['Surface'].is_linked:
        return (0.6, 0.6, 0.6), 'solid', None
    return _bsdf(out.inputs['Surface'].links[0].from_node, pick, m.name)


def _bsdf(n, pick, name, depth=0):
    t = n.type
    if t == 'BSDF_PRINCIPLED':
        c = colour(n.inputs['Base Color'], pick)
        es = n.inputs['Emission Strength'].default_value
        ec = colour(n.inputs['Emission Color'], pick)
        tr = n.inputs['Transmission Weight'].default_value
        a = n.inputs['Alpha'].default_value
        if es > 0.05 and max(ec) > 0.02:
            return c, 'glow', tuple(min(1.0, x * es) for x in ec)
        if tr > 0.5 or a < 0.6:
            return c, 'glass', None
        return c, 'solid', None
    if t == 'EMISSION':
        ec = colour(n.inputs['Color'], pick)
        return ec, 'glow', tuple(min(1.0, x * n.inputs['Strength'].default_value) for x in ec)
    if t in ('BSDF_GLASS', 'BSDF_TRANSPARENT', 'BSDF_REFRACTION'):
        return colour(n.inputs['Color'], pick), 'glass', None
    if t in ('BSDF_DIFFUSE', 'BSDF_TRANSLUCENT', 'SUBSURFACE_SCATTERING', 'BSDF_SHEEN', 'BSDF_GLOSSY', 'BSDF_METALLIC'):
        return colour(n.inputs['Color'] if 'Color' in n.inputs else n.inputs['Base Color'], pick), 'solid', None
    if t in ('MIX_SHADER', 'ADD_SHADER') and depth < 6:
        sh = [s.links[0].from_node for s in n.inputs if s.type == 'SHADER' and s.is_linked]
        res = [_bsdf(s, pick, name, depth + 1) for s in sh]
        res = [r for r in res if r] or [((0.6,) * 3, 'solid', None)]
        main = next((r for r in res if r[1] == 'solid'), res[0])   # a lit surface wins over its translucent/emission mix-in
        glow = next((r for r in res if r[1] == 'glow'), None)
        if glow and main[1] != 'glow':
            return main[0], 'glow', tuple(x * 0.5 for x in glow[2])
        return main
    if t == 'GROUP':
        for s in n.inputs:
            if s.type == 'RGBA':
                return colour(s, pick), 'solid', None
    return (0.6, 0.6, 0.6), 'solid', None


# ---------------------------------------------------------------- per object
def kind_of(o):
    nm = o.name.lower()
    if any(nm.startswith(d) for d in DROP):
        return None
    if o.get('pin_part') or nm.startswith('pin'):
        return 'pin'
    if nm.startswith(('sea', 'water', 'pool_water')) and 'wall' not in nm:
        return 'water'
    if any(k in nm for k in LEAF):
        return 'leaf'
    return 'mesh'


def leaf_blob(me, cell=0.7):
    """A canopy as soft clumps: leaf vertices binned in cell-metre cubes, one low icosphere per busy cell (radius ~0.8 cell).
    Voxel remesh of open leaf cards came out near-empty (studio 265k tris -> 48), so the clumps are built, not remeshed."""
    bins = {}
    for v in me.vertices:
        k = (math.floor(v.co.x / cell), math.floor(v.co.y / cell), math.floor(v.co.z / cell))
        b = bins.setdefault(k, [0, Vector()]); b[0] += 1; b[1] += v.co
    need = max(3, len(me.vertices) // max(1, len(bins)) // 3)
    bm = bmesh.new()
    for n, s in bins.values():
        if n < need:
            continue
        c = s / n
        r = cell * (0.62 + 0.25 * ((zlib.crc32(repr(c).encode()) % 100) / 100))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(c), calc_uvs=False)
    if not bm.verts:   # a tiny bush: one clump at its centre
        c = sum((v.co for v in me.vertices), Vector()) / max(1, len(me.vertices))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=cell * 0.6, matrix=Matrix.Translation(c), calc_uvs=False)
    for f in bm.faces:
        f.smooth = True
    out = bpy.data.meshes.new(me.name + '_blob'); bm.to_mesh(out); bm.free()
    out.materials.append(me.materials[0] if me.materials else None)
    return out


def decimate(me, target):
    """Collapse-decimate a world mesh to about target tris (people at walking size come in at 400k)."""
    n = tris(me)
    if n <= target * 1.3:
        return me
    ob = bpy.data.objects.new('rt_tmp', me); bpy.context.scene.collection.objects.link(ob)
    d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = max(target / n, 0.004); d.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return out


def world_mesh(o, dg, extra=()):
    e = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=False, depsgraph=dg)
    me.transform(Matrix.Scale(1 / MU, 4) @ o.matrix_world)
    if o.matrix_world.determinant() < 0:
        me.flip_normals()
    return me


def paint(me, mats, pick, look_force=None):
    """Per-corner colour from each face's material; returns {look: [poly indices]}."""
    info = [shader_of(m, pick) for m in (mats or [None])]
    col = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
    looks = {}
    data = [0.0] * (len(me.loops) * 4)
    z = [v.co.z for v in me.vertices]
    for p in me.polygons:
        c, look, em = info[min(p.material_index, len(info) - 1)]
        look = look_force or look
        if look == 'glow':
            c = tuple(max(a, b) for a, b in zip(c, em or c))
        looks.setdefault(look, []).append(p.index)
        vert = abs(p.normal.z) < 0.5
        for li in p.loop_indices:
            k = 1.0
            if vert and look == 'solid':   # cheap contact AO: walls darken toward their foot over the first 0.8 m
                h = z[me.loops[li].vertex_index] - PAVE_Z
                k = 0.78 + 0.22 * min(1.0, max(0.0, h / 0.8))
            data[li * 4:li * 4 + 4] = (c[0] * k, c[1] * k, c[2] * k, 1.0)
    col.data.foreach_set('color', data)
    return looks


def split_by(me, polys):
    """A copy of me with only these polygons."""
    bm = bmesh.new(); bm.from_mesh(me)
    keep = set(polys)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES')
    out = bpy.data.meshes.new(me.name + '_part'); bm.to_mesh(out); bm.free()
    return out


def thin(me, deg):
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(deg), verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'})
    bm.to_mesh(me); bm.free()


def drop_unseen(me):
    """Faces the 28-70 deg camera never sees on paving: bottoms, and sides under 7 cm (rt_bake.py thin() uses the same rule)."""
    bm = bmesh.new(); bm.from_mesh(me)
    kill = [f for f in bm.faces if f.normal.z < -0.9 or (abs(f.normal.z) < 0.3 and max(v.co.z for v in f.verts) - min(v.co.z for v in f.verts) < 0.07)]
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()


def tris(me):
    me.calc_loop_triangles(); return len(me.loop_triangles)


def build(key, objs, col_name):
    """Process objects into joined bucket objects in a fresh collection; returns stats."""
    t0 = time.time()
    dg = bpy.context.evaluated_depsgraph_get()
    buckets = {}
    n_in = n_drop = 0
    bases = {}
    for o in objs:
        if o.type not in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'META') or o.hide_render or not o.visible_get():
            continue
        k = kind_of(o)
        if k is None:
            n_drop += 1; continue
        try:
            me = world_mesh(o, dg)
        except RuntimeError:
            continue
        if not me.polygons:
            bpy.data.meshes.remove(me); continue
        n_in += 1
        base = o.name.split('.')[0].rstrip('0123456789_')
        flat = base in THIN
        if flat:   # paving kit: dissolve + drop unseen bottoms/sides, never collapse-decimate (that tilted flags into sawtooth)
            thin(me, THIN[base]); drop_unseen(me)
        if k == 'leaf':
            old = me; me = leaf_blob(old, 0.7 if tris(old) > 3000 else 0.35); bpy.data.meshes.remove(old)
        elif k != 'pin' and not flat:
            me = decimate(me, MAX_TRIS)
        pick = (zlib.crc32(o.name.encode()) % 1000) / 1000
        mats = [s.material for s in o.material_slots]
        force = {'leaf': 'leaf', 'water': 'water'}.get(k)
        looks = paint(me, mats, pick, force)
        if k == 'pin':
            looks = {'pin_' + key: list(range(len(me.polygons)))}
        c = me.polygons[0].center if len(me.polygons) else Vector()
        bb = [sum(v.co[i] for v in me.vertices) / len(me.vertices) for i in range(2)]
        tile = (math.floor(bb[0] / TILE), math.floor(bb[1] / TILE))
        nb = tris(me); bases[base] = bases.get(base, 0) + nb
        for look, polys in looks.items():
            part = me if len(looks) == 1 else split_by(me, polys)
            buckets.setdefault((look, tile, flat and look == 'solid'), []).append(part)
        if len(looks) > 1:
            bpy.data.meshes.remove(me)
    col = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(col)
    stats = {}
    for (look, tile, flat), parts in buckets.items():
        obs = []
        for p in parts:
            ob = bpy.data.objects.new('x', p); col.objects.link(ob); obs.append(ob)
        with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs, object=obs[0]):
            bpy.ops.object.join()
        j = obs[0]
        j.name = '%s|%s|%d_%d%s' % (key, look, tile[0], tile[1], '|flat' if flat else '')
        mt = bpy.data.materials.get('rt_' + look) or bpy.data.materials.new('rt_' + look)
        j.data.materials.clear(); j.data.materials.append(mt)
    joined = list(col.objects)
    total = sum(tris(o.data) for o in joined if '|solid|' in o.name and not o.name.endswith('|flat'))   # leaves are already clumps; glow/glass/pins stay
    budget = BUDGET.get(key, BUDGET['place'])
    if total > budget:   # the whole group over budget: collapse every joined mesh by the same ratio (pins keep their shape)
        k = budget / total
        for j in joined:
            if '|solid|' in j.name and not j.name.endswith('|flat'):
                if tris(j.data) > 400:
                    mt, old = j.data.materials[0], j.data
                    j.data = decimate(old.copy(), int(tris(old) * k))
                    bpy.data.meshes.remove(old)
                    if not j.data.materials:
                        j.data.materials.append(mt)
    for j in joined:
        look = j.name.split('|')[1]
        st = stats.setdefault(look, [0, 0]); st[0] += 1; st[1] += tris(j.data)
    top = sorted(bases.items(), key=lambda t: -t[1])[:8]
    return col, {'top': [(k, v) for k, v in top], 'objects_in': n_in, 'dropped': n_drop, 'looks': stats, 'secs': round(time.time() - t0)}


def export(col, path):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in col.objects:
        o.select_set(True)
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_apply=False, export_texcoords=False,
              export_normals=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
              export_draco_position_quantization=14, export_draco_normal_quantization=8,
              export_draco_color_quantization=8, export_yup=True)
    props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    if 'export_vertex_color' in props:
        kw['export_vertex_color'] = 'ACTIVE'
    if 'export_all_vertex_colors' in props:
        kw['export_all_vertex_colors'] = False
    bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in props})
    return os.path.getsize(path)


def city_scene():
    """--full: run city.py's own build (samples 0 = no render: tints, plot edging, filler houses, street life all in), then
    split the scene into the 7 place collections + everything else as 'ground'."""
    import tempfile
    cp = os.path.join(CITY, 'city.py')
    sys.argv = [sys.argv[0], '--', os.path.join(tempfile.gettempdir(), 'rt_city_probe.png'), '0', 'overview', '--places']
    exec(compile(open(cp, encoding='utf-8').read(), cp, 'exec'), {'__name__': '__main__', '__file__': cp})
    groups = {k: set(bpy.data.collections[k].all_objects) for k in BLEND.values() if k in bpy.data.collections}
    taken = set().union(*groups.values())
    groups['ground'] = {o for o in bpy.context.scene.objects if o not in taken}
    return groups


def run(key, objs=None):
    if objs is None:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if key == 'ground':
            with bpy.data.libraries.load(os.path.join(CITY, 'city_blends', 'ground.blend'), link=False) as (src, dst):
                dst.collections = ['city_ground']
            c = dst.collections[0]
            bpy.context.scene.collection.children.link(c)
            objs = list(c.all_objects)
        else:
            with bpy.data.libraries.load(os.path.join(CITY, 'city_blends', key + '.blend'), link=False) as (src, dst):
                dst.collections = [key]
            c = dst.collections[0]
            bpy.context.scene.collection.children.link(c)
            root = next(o for o in c.objects if o.parent is None and o.type == 'EMPTY')
            cx, cy = POS[key]
            root.location = (cx * MU, cy * MU, PAVE_Z * MU)   # as city.py: no rotation, every place faces -Y
            objs = list(c.all_objects)
        bpy.context.view_layer.update()
    col, st = build(key, objs, 'rt_' + key)
    path = os.path.join(OUT, key + '.glb')
    st['bytes'] = export(col, path)
    st['tris'] = sum(v[1] for v in st['looks'].values())
    st['meshes'] = sum(v[0] for v in st['looks'].values())
    print('RT %s %s' % (key, json.dumps(st)), flush=True)
    for o in list(col.objects):   # free the joined copies before the next group (full mode keeps one scene)
        bpy.data.meshes.remove(o.data)
    bpy.data.collections.remove(col)
    return st


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'all'
    os.makedirs(OUT, exist_ok=True)
    manifest_p = os.path.join(OUT, 'manifest.json')
    man = json.load(open(manifest_p)) if os.path.exists(manifest_p) else {}
    if arg == 'full':
        groups = city_scene()
        for k, obs in groups.items():
            man[k] = run(k, [o for o in obs if o.name in bpy.data.objects]); man[k]['full'] = True
            json.dump(man, open(manifest_p, 'w'), indent=1)
    else:
        keys = {'all': ['ground'] + list(BLEND.values()), 'places': list(BLEND.values())}.get(arg, arg.split(','))
        for k in keys:
            man[k] = run(k)
            json.dump(man, open(manifest_p, 'w'), indent=1)
