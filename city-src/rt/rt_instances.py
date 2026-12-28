# Option B: the city's COLLECTION INSTANCES (streetlife/density/blocks _inst: people, lamps, benches, pits, cars, scooters,
# cycles, signals, stalls, carts, boats, instanced trees) -> rt/assets/instances.glb (one mesh per template + look, at the
# origin) + instances.json (per template: the instance matrices, metres, Blender Z-up; leaf points for its crowns).
# rt_export.py's build() only takes real meshes, so every instance was missing from the page until this pass.
#   blender -b --factory-startup -P rt/rt_instances.py        (CPU; runs city.py's build like rt_export full, ~12 min)
import bpy, bmesh, os, sys, json, math, random, time
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rt_export as X

OUT = os.path.join(HERE, 'assets')
CAP = {'TPL_p_': 1400, 'TPL_dog': 1400, 'TPL_lamp': 900}   # tris per template by name prefix (100 people, 54 lamps on screen); default X.MAX_TRIS * 2
LEAF_PER_M2 = 5.0             # leaf-card points per m2 of source leaf area, clamped per template
LEAF_MIN, LEAF_MAX = 24, 420


def leaf_points(me, rng):
    """Area-weighted points on the leaf faces: [x, y, z, nx, ny, nz, r, g, b] (metres, template space, linear colour)."""
    me.calc_loop_triangles()
    col = me.color_attributes[0].data if me.color_attributes else None
    tri = [(t, t.area) for t in me.loop_triangles]
    area = sum(a for _, a in tri)
    if not tri or area <= 0:
        return []
    n = int(min(LEAF_MAX, max(LEAF_MIN, area * LEAF_PER_M2)))
    acc, s = [], 0.0
    for t, a in tri:
        s += a; acc.append(s)
    out = []
    for _ in range(n):
        u = rng.random() * s
        lo, hi = 0, len(acc) - 1
        while lo < hi:
            m = (lo + hi) // 2
            if acc[m] < u: lo = m + 1
            else: hi = m
        t = tri[lo][0]
        a, b = rng.random(), rng.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        v = [me.vertices[i].co for i in t.vertices]
        p = v[0] + (v[1] - v[0]) * a + (v[2] - v[0]) * b
        c = col[t.loops[0]].color if col else (0.2, 0.35, 0.12, 1)
        nn = t.normal
        out.append([round(p.x, 3), round(p.y, 3), round(p.z, 3), round(nn.x, 2), round(nn.y, 2), round(nn.z, 2), round(c[0], 3), round(c[1], 3), round(c[2], 3)])
    return out


def main():
    t0 = time.time()
    X.city_scene()
    dg = bpy.context.evaluated_depsgraph_get()
    S = Matrix.Scale(X.MU, 4); Si = S.inverted()
    tpl, mats, seen = {}, {}, {}
    for inst in dg.object_instances:
        if not inst.is_instance:
            continue
        io = (inst.parent or inst.instance_object).original   # top-level instancer: nested instances (brows, branches inside a person/tree) ride on it
        key = io.instance_collection.name if io.instance_collection else io.name
        ob = inst.object.original
        mw = io.matrix_world.copy()
        if io.name not in seen:
            seen[io.name] = key
            mats.setdefault(key, []).append(Si @ mw @ S)
        if key not in tpl:
            tpl[key] = {'first': io.name, 'parts': []}
        if tpl[key]['first'] == io.name:
            tpl[key]['parts'].append((ob, Si @ mw.inverted() @ inst.matrix_world, inst.matrix_world.determinant() < 0))   # scene-unit verts -> template metres
    print('INST templates %d instancers %d %.0fs' % (len(tpl), len(seen), time.time() - t0), flush=True)
    col = bpy.data.collections.new('rt_inst'); bpy.context.scene.collection.children.link(col)
    rng = random.Random(7)
    rep, js = {}, {}
    for key, t in tpl.items():
        cap = next((v for p, v in CAP.items() if key.startswith(p)), X.MAX_TRIS * 2)
        by_look, leaf = {}, []
        for ob, local, flip in t['parts']:
            if ob.type not in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'META'):
                continue
            k = X.kind_of(ob)
            if k is None:
                continue
            try:
                me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
            except RuntimeError:
                continue
            me.transform(local)
            if flip:
                me.flip_normals()
            if not me.polygons:
                bpy.data.meshes.remove(me); continue
            mts = [s.material for s in ob.material_slots]
            if k == 'leaf':   # crowns: leaf-card points for the page, plus a small dark core so the crown has body
                X.paint(me, mts, 0.5, 'leaf')
                leaf += leaf_points(me, rng)
                core = X.leaf_blob(me, 0.9); bpy.data.meshes.remove(me); me = core
                X.paint(me, mts, 0.5, 'leaf')
                looks = {'leaf': list(range(len(me.polygons)))}
            else:
                looks = X.paint(me, mts, 0.5, {'water': 'water'}.get(k))
            for look, polys in looks.items():
                part = me if len(looks) == 1 else X.split_by(me, polys)
                by_look.setdefault(look, []).append(part)
            if len(looks) > 1:
                bpy.data.meshes.remove(me)
        tot = 0
        for look, parts in by_look.items():
            obs = []
            for p in parts:
                o = bpy.data.objects.new('x', p); col.objects.link(o); obs.append(o)
            with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs, object=obs[0]):
                bpy.ops.object.join()
            j = obs[0]; j.name = 'inst|%s|%s' % (look, key)
            if look == 'solid' and X.tris(j.data) > cap * 1.3:   # decimate a copy: removing a mesh in use deletes its object
                old = j.data; j.data = X.decimate(old.copy(), cap); bpy.data.meshes.remove(old)
            mt = bpy.data.materials.get('rt_' + look) or bpy.data.materials.new('rt_' + look)
            j.data.materials.clear(); j.data.materials.append(mt)
            tot += X.tris(j.data)
        js[key] = {'m': [[round(v, 4) for r in m.transposed() for v in r] for m in mats[key]], 'leaf': leaf}   # column-major, as three Matrix4.fromArray
        rep[key] = {'n': len(mats[key]), 'tris': tot, 'looks': sorted(by_look), 'leaf_pts': len(leaf)}
        print('INST %s %s' % (key, json.dumps(rep[key])), flush=True)
    for o in bpy.context.scene.objects:
        o.select_set(False)
    nbytes = X.export(col, os.path.join(OUT, 'instances.glb'))
    json.dump(js, open(os.path.join(OUT, 'instances.json'), 'w'), separators=(',', ':'))
    json.dump(rep, open(os.path.join(OUT, 'instances_report.json'), 'w'), indent=1)
    print('INST DONE glb %d bytes, %d templates, %d instances, %.0fs' % (nbytes, len(rep), sum(r['n'] for r in rep.values()), time.time() - t0), flush=True)


main()
