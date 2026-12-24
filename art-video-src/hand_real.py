# Realistic hand: Blender Studio "Human Base Meshes" hand (CC0), rigged here. Finds each finger on the mesh, puts joints on its centre line,
# grows a forearm, binds a full finger skeleton. Output space: fingers +Z, palm faces -Y, thumb +X, wrist at the origin, palm length .100.
# Run: blender -b --disable-autoexec human_base_meshes_bundle.blend --python hand_real.py -- out.glb
import bpy, bmesh, sys, math
import numpy as np
from mathutils import Vector, Matrix
dst = sys.argv[sys.argv.index('--') + 1]
src = bpy.data.objects['Hand  - Realistic']
sc = bpy.context.scene
ob = src.copy(); ob.data = src.data.copy(); sc.collection.objects.link(ob)
for m in ob.modifiers:
    if m.type == 'MULTIRES': m.levels = m.total_levels
me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
me.transform(Matrix.Rotation(math.pi, 4, 'X') @ ob.matrix_world)   # fingers up, palm to -Y
bpy.data.objects.remove(ob)
for o in list(sc.objects): sc.collection.objects.unlink(o) if o.name in sc.collection.objects else None
hand = bpy.data.objects.new('hand', me); sc.collection.objects.link(hand)
for c in list(sc.collection.children): sc.collection.children.unlink(c)
P = np.array([v.co[:] for v in me.vertices]); n = len(P)
adj = [[] for _ in range(n)]
for e in me.edges: a, b = e.vertices; adj[a].append(b); adj[b].append(a)
def comps(mask):
    seen = np.zeros(n, bool); out = []
    for i in np.nonzero(mask)[0]:
        if seen[i]: continue
        st = [i]; seen[i] = True; c = []
        while st:
            j = st.pop(); c.append(j)
            for k in adj[j]:
                if mask[k] and not seen[k]: seen[k] = True; st.append(k)
        if len(c) >= 4: out.append(np.array(c))
    return out
def comp_of(mask, i): return next(c for c in comps(mask) if i in c)
z = P[:, 2]; mm = .001
# fingertips: the last level, coming down, where four or more separate pieces stick up
best = None
for T in np.arange(z.max() - 5 * mm, z.max() - .12, -mm):
    cs = comps(z > T)
    if len(cs) >= 4: best = cs
    elif best is not None: break
if len(best) > 4: best = sorted(best, key=lambda c: -P[c, 0].mean())[1:5]   # drop the thumb (furthest to +X)
tips = sorted([c[np.argmax(z[c])] for c in best], key=lambda i: -P[i, 0])  # index, middle, ring, pinky
def line(idx, toward):
    Q = P[idx]; c = Q.mean(0); ax = np.linalg.svd(Q - c)[2][0]
    if ax @ toward < 0: ax = -ax
    s = (P - c) @ ax
    return c, ax, s
def slab(idx, s, at, w=3 * mm):
    k = idx[np.abs(s[idx] - at) < w]
    return P[k].mean(0) if len(k) else None
J = {}
for name, t in zip(('index', 'middle', 'ring', 'pinky'), tips):
    T = z[t] - 10 * mm
    while T > z.min():   # go down until this finger joins another one: that is its web
        c = comp_of(z > T, t)
        if any(o in c for o in tips if o != t): break
        T -= mm
    idx = comp_of(z > T + mm, t)
    c, ax, s = line(idx, np.array([0, 0, 1.]))
    smax = s[idx].max(); L = (smax - s[idx].min()) / .80   # the knuckle sits beyond the web
    top = slab(idx, s, smax - 4 * mm, 4 * mm); tip = top + ax * (smax - (top - c) @ ax)
    dip = slab(idx, s, smax - .25 * L); pip = slab(idx, s, smax - .545 * L)
    mcp = pip - ax * (.455 * L) + np.array([0, .003, 0])
    J[name] = [mcp, pip, dip, tip]
    print('FINGER', name, 'len', round(L, 4), 'verts', len(idx))
L0 = np.linalg.norm(J['middle'][3] - J['middle'][0])
zw = J['middle'][0][2] - L0
W = P[np.abs(z - zw) < 6 * mm].mean(0); W[2] = zw
k = .100 / L0
M = Matrix.Scale(k, 4) @ Matrix.Translation(Vector(-W)); me.transform(M)
for f in J: J[f] = [Vector((p - W) * k) for p in J[f]]
P = np.array([v.co[:] for v in me.vertices]); z = P[:, 2]
# thumb: same idea, sweeping out along its own direction
d = np.array([1, 0, .15]); d /= np.linalg.norm(d); s = P @ d; tt = int(np.argmax(s))
idx = comp_of(s > s[tt] - .040, tt)
c, ax, s = line(idx, d); smax = s[idx].max()
top = slab(idx, s, smax - 4 * mm, 4 * mm); ttip = top + ax * (smax - (top - c) @ ax)
tip_ = slab(idx, s, smax - .030, 4 * mm); tmcp = tip_ - ax * .036
J['thumb'] = [Vector((.022, -.006, .022)), Vector(tmcp), Vector(tip_), Vector(ttip)]
print('THUMB verts', len(idx), 'tip', [round(v, 3) for v in ttip])
for f in J: print('J', f, [[round(v, 3) for v in p] for p in J[f]])
# forearm: open the cut end and pull it down, a little wider
bm = bmesh.new(); bm.from_mesh(me)
zmin = min(v.co.z for v in bm.verts)
be = [e for e in bm.edges if e.is_boundary]
if not be:
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z < zmin + 3 * mm for v in f.verts)], context='FACES')
    be = [e for e in bm.edges if e.is_boundary]
print('BOUNDARY', len(be), 'ZMIN', round(zmin, 3))
cx = sum((v.co for e in be for v in e.verts), Vector()) / (2 * len(be))
for step in range(4):
    r = bmesh.ops.extrude_edge_only(bm, edges=be)
    nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    for v in nv: v.co.z = zmin - (.42 + zmin) * (step + 1) / 4 if False else v.co.z - (.42 + zmin) / 4; v.co.x = cx.x + (v.co.x - cx.x) * 1.045; v.co.y = cx.y + (v.co.y - cx.y) * 1.045
    be = [g for g in r['geom'] if isinstance(g, bmesh.types.BMEdge)]
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
me.materials.clear(); me.materials.append(bpy.data.materials.new('skin'))
# skeleton
ad = bpy.data.armatures.new('rig'); ao = bpy.data.objects.new('rig', ad); sc.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
def bone(nm, h, t, parent=None, roll=Vector((0, -1, 0))):
    b = ad.edit_bones.new(nm); b.head = h; b.tail = t; b.parent = parent; b.align_roll(roll); return b
root = bone('arm', Vector((0, 0, -.42)), Vector((0, 0, -.012)))
wr = bone('wrist', Vector((0, 0, -.012)), Vector((0, 0, .025)), root)
N = ('phalanx-proximal', 'phalanx-intermediate', 'phalanx-distal')
for f in ('index', 'middle', 'ring', 'pinky'):
    p = J[f]; par = bone(f + '-finger-metacarpal', Vector((p[0].x * .5, p[0].y, .02)), p[0], wr)
    for i in range(3): par = bone(f + '-finger-' + N[i], p[i], p[i + 1], par)
p = J['thumb']; par = wr; troll = Vector((-.75, -.65, 0))   # the thumb folds across the palm, not straight forward
for i, nm in enumerate(('thumb-metacarpal', 'thumb-phalanx-proximal', 'thumb-phalanx-distal')): par = bone(nm, p[i], p[i + 1], par, troll)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT'); hand.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('WEIGHTED', sum(1 for v in me.vertices if v.groups), 'of', len(me.vertices))
ss = hand.modifiers.new('ss', 'SUBSURF'); ss.levels = 2; ss.render_levels = 2
bpy.ops.object.select_all(action='DESELECT'); hand.select_set(True); bpy.context.view_layer.objects.active = hand
bpy.ops.object.modifier_move_to_index(modifier='ss', index=0)
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_skins=True, export_animations=False, export_yup=True, export_apply=True, export_materials='NONE')
print('DONE')
