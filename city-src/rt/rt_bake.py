# Option B bake pass: rt/assets/src/*.glb (rt_export.py output, kept as the source) -> rt/assets/*.glb, in minutes, no city rebuild.
#   blender -b --factory-startup -P rt/rt_bake.py            (CPU only; ~5 min for the whole city)
# 1 thin: faces nobody sees from the 28-70 deg camera (slab/flag bottoms under 1 m, flag sides under 7 cm near the ground),
#   welded 1 mm, smooth by angle (35 deg) so the exporter stops splitting every corner; leaf clumps collapse-decimated.
# 2 colour: per region (road, pavement, lawn, sand, roof, wall, sea) a linear rgb gain measured against the Cycles stills
#   (rt/measure.js -> rt/assets/colour_fix.json; regions use the same rules there and here).
# 3 AO: per vertex, 12 hemisphere rays (2.5 m) against the whole city (all places + ground + canopies) -> corner colours,
#   in 1/12 plateaus (1.0 above 0.94): smooth per-vertex values cost Draco ~1.5 MB on the ground.
# 4 props: small loose parts (people, pots, bins, signs: < 1.6 m across, under 2.6 m) go to '<key>|prop|<tile>' meshes the
#   page culls by distance. Then Draco export per group, as rt_export.
import bpy, bmesh, os, sys, json, math, time
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, 'assets', 'src'), os.path.join(HERE, 'assets')
KEYS = ['ground', 'my_studio', 'nike', 'starbucks', 'my_work', 'mcdonalds', 'travel', 'say_hello']
KEYS += [k for k in ('home', 'how_i_work', 'arcade', 'mimis_poha') if os.path.exists(os.path.join(SRC, k + '.glb'))]   # places r1, once exported
FIX = json.load(open(os.path.join(OUT, 'colour_fix.json'))) if os.path.exists(os.path.join(OUT, 'colour_fix.json')) else {}
AO_N, AO_D, AO_K = 12, 2.5, 0.6
LEAF_RATIO = 0.6
FLAT_RATIO = 0.3   # paving kit ('|flat' meshes from rt_export.py): 610k tris of tile tops city-wide
TILE = 40.0


def region(look, c, n, col):
    """Same rules as measure.js classify(): c face centre (m, z up), n normal, col linear rgb."""
    if look == 'water':
        return 'sea'
    if look != 'solid':
        return None
    if n.z > 0.85:
        if c.z > 2.5:
            return 'roof'
        if c.z > 0.5:
            return None
        if 70 <= c.y <= 76.5 and c.z < 0.3:
            return 'sand'
        if c.z < 0.06:   # road top measured at 0.02-0.03 m, paving at 0.09-0.12 m in the export
            return 'road'
        if col[1] > col[0] * 1.08 and col[1] > col[2] * 1.08:
            return 'lawn'
        return 'pavement'
    if abs(n.z) < 0.3 and c.z > 0.6:
        return 'wall'
    return None


def hemi(n):
    """AO_N cosine-ish directions around n (fixed golden spiral: same pattern everywhere, no noise)."""
    t = n.orthogonal().normalized(); b = n.cross(t)
    out = []
    for i in range(AO_N):
        u = (i + 0.5) / AO_N; r = math.sqrt(u); a = i * 2.39996
        out.append((t * (r * math.cos(a)) + b * (r * math.sin(a)) + n * math.sqrt(max(0.0, 1 - u))).normalized())
    return out


def load(key):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, key + '.glb'), loglevel=50)
    obs = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in obs:   # world metres in the mesh, identity node (the exporter then writes plain nodes)
        o.data.transform(o.matrix_world); o.matrix_world.identity(); o['rt_key'] = key
    return obs


def look_of(o):
    return o.name.split('|')[1] if '|' in o.name else 'solid'


def thin(o):
    me = o.data
    flat = o.name.split('|')[3:4] == ['flat'] or '|flat' in o.name
    if 'custom_normal' in me.attributes:
        me.attributes.remove(me.attributes['custom_normal'])
    bm = bmesh.new(); bm.from_mesh(me)
    kill = []
    for f in bm.faces:
        zs = [v.co.z for v in f.verts]; top, h = max(zs), max(zs) - min(zs)
        if (f.normal.z < -0.9 and top < 1.0) or (abs(f.normal.z) < 0.3 and h < 0.07 and top < 0.3) or \
                (flat and 0.3 <= abs(f.normal.z) < 0.95 and h < 0.03):   # paving bevel rims: invisible at 28-70 deg
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.015 if flat else 0.001)   # paving: close the joint gaps so flags connect
    for f in bm.faces:
        f.smooth = True
    lim = math.radians(35)
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(math.pi) < lim
    bm.to_mesh(me); bm.free()
    if flat:   # z x1000 makes any tilt cost the quadric a lot: collapse then only merges within the paving plane (no sawtooth)
        me.transform(Matrix.Scale(1000, 4, (0, 0, 1))); decimate(o, FLAT_RATIO); o.data.transform(Matrix.Scale(0.001, 4, (0, 0, 1)))


def decimate(o, ratio):
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier='d')


def colour_pass(o, bvh):
    """Region gain, then AO (solid and props), into the corner colours."""
    look = look_of(o)
    me = o.data
    col = me.color_attributes.get('Color') or (me.color_attributes[0] if me.color_attributes else None)
    if col is None:
        return {}
    data = [0.0] * (len(me.loops) * 4); col.data.foreach_get('color', data)
    ao = {}
    if look in ('solid', 'prop') and bvh:
        me.calc_normals_split() if hasattr(me, 'calc_normals_split') else None
        vn = [v.normal for v in me.vertices]
        for v in me.vertices:
            n = vn[v.index]
            if n.length < 0.5:
                ao[v.index] = 1.0; continue
            p = v.co + n * 0.03
            occ, cnt = 0.0, 0
            for d in hemi(n):
                if d.z < -0.05:   # rays into the ground: the ground bounces light back, so it does not count as sky blocked
                    continue
                cnt += 1
                hit = bvh.ray_cast(p, d, AO_D)
                if hit[0] is not None:
                    occ += 1.0 - hit[3] / AO_D * 0.6
            a = 1.0 - AO_K * occ / max(1, cnt)
            ao[v.index] = 1.0 if a > 0.94 else round(a * 12) / 12   # plateaus: smooth per-vertex AO cost +2.6 MB of Draco colour on the ground
    counts = {}
    for p in me.polygons:
        c = p.center; n = p.normal
        li0 = p.loop_indices[0]
        rg = region('solid' if look == 'prop' else look, c, n, data[li0 * 4:li0 * 4 + 3])
        g = FIX.get(rg, (1, 1, 1)) if rg else (1, 1, 1)
        if rg:
            counts[rg] = counts.get(rg, 0) + 1
        flat_big = n.z > 0.85 and p.area > 2.0   # r4: per-vertex AO across a big lawn/court quad shades it as two triangles
        for li in p.loop_indices:
            k = 1.0
            if ao and not flat_big:   # leaves: no baked shade (per-corner shade on the clumps cost ~1 MB; the sun + normals shade them)
                k = ao[me.loops[li].vertex_index]
            for ch in range(3):
                data[li * 4 + ch] = min(1.0, data[li * 4 + ch] * g[ch] * k)
    col.data.foreach_set('color', data)
    return counts


def split_props(o):
    """Small loose parts -> a new '<key>|prop|<tile>' object; returns it or None."""
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    seen, small = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        part, stack = [], [f]; seen.add(f.index)
        while stack:
            g = stack.pop(); part.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        vs = {v for g in part for v in g.verts}
        xs = [v.co.x for v in vs]; ys = [v.co.y for v in vs]; zs = [v.co.z for v in vs]
        if math.hypot(max(xs) - min(xs), max(ys) - min(ys)) < 1.6 and max(zs) < 2.6 and max(zs) - min(zs) > 0.2:
            small.append(part)
    if not small:
        bm.free(); return None
    keep = {g.index for part in small for g in part}
    bp = bm.copy()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in keep], context='FACES')
    bm.to_mesh(me); bm.free()
    bp.faces.ensure_lookup_table()
    bmesh.ops.delete(bp, geom=[f for f in bp.faces if f.index not in keep], context='FACES')
    pm = bpy.data.meshes.new(o.data.name + '_prop'); bp.to_mesh(pm); bp.free()
    pm.materials.append(o.data.materials[0] if o.data.materials else None)
    k, _, tile = o.name.split('|')[:3]
    po = bpy.data.objects.new('%s|prop|%s' % (k, tile.split('.')[0]), pm)
    for c in o.users_collection:
        c.objects.link(po)
    po['rt_key'] = o['rt_key']
    return po


START, NEAR = (4.0, 14.0), 95.0   # web/config.js heroStart; tiles whose centre is past NEAR m stream later


def far_tile(o):
    try:
        i, j = (int(v) for v in o.name.split('|')[2].split('.')[0].split('_'))
    except (IndexError, ValueError):
        return False
    return math.hypot((i + 0.5) * TILE - START[0], (j + 0.5) * TILE - START[1]) > NEAR


def tris(me):
    me.calc_loop_triangles(); return len(me.loop_triangles)


def export(obs, path):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_apply=False, export_texcoords=False,
              export_normals=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=10,
              export_draco_position_quantization=14, export_draco_normal_quantization=7,
              export_draco_color_quantization=8, export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in props})
    return os.path.getsize(path)


if __name__ == '__main__':
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = {k: load(k) for k in KEYS}
    rep = {}
    for k, obs in groups.items():
        before = sum(tris(o.data) for o in obs)
        for o in obs:
            lk = look_of(o)
            if lk == 'solid':
                thin(o)
            elif lk == 'leaf' and tris(o.data) > 200:
                decimate(o, LEAF_RATIO)
        rep[k] = {'tris_before': before}
    # AO occluders: every solid + leaf mesh of the whole city
    V, F = [], []
    for obs in groups.values():
        for o in obs:
            if look_of(o) in ('solid', 'leaf'):
                b = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(V, F, epsilon=0.0); del V, F
    print('BAKE bvh %.0fs' % (time.time() - t0), flush=True)
    for k, obs in groups.items():
        props = [p for p in (split_props(o) for o in list(obs) if look_of(o) == 'solid') if p]
        obs += props
        reg = {}
        for o in obs:
            for r, n in colour_pass(o, bvh).items():
                reg[r] = reg.get(r, 0) + n
        parts = {k: obs}
        if k == 'ground':   # first load = the tiles near the hero's start; the rest streams after the places as ground_far
            far = [o for o in obs if far_tile(o)]
            parts = {'ground': [o for o in obs if o not in far], 'ground_far': far}
        for pk, po in parts.items():
            rep[pk] = dict(rep[k], bytes=export(po, os.path.join(OUT, pk + '.glb')), tris=sum(tris(o.data) for o in po),
                           meshes=len(po), props=sum(look_of(o) == 'prop' for o in po), regions=reg)
            print('BAKE %s %s %.0fs' % (pk, json.dumps(rep[pk]), time.time() - t0), flush=True)
    rep['fix'] = FIX
    json.dump(rep, open(os.path.join(OUT, 'bake_report.json'), 'w'), indent=1)
