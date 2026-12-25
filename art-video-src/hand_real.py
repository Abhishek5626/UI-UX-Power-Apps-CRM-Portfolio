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
J = {}; IDX = {}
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
    J[name] = [mcp, pip, dip, tip]; IDX[name] = idx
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
IDX['thumb'] = idx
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
# detail: sculpt veins, tendons, palm lines, joint creases, knuckle wrinkles and nails on a dense copy, then bake them to a normal map
bpy.context.view_layer.objects.active = hand; hand.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(island_margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
ss = hand.modifiers.new('ss', 'SUBSURF'); ss.levels = 4; ss.render_levels = 4
hm = bpy.data.meshes.new_from_object(hand.evaluated_get(bpy.context.evaluated_depsgraph_get())); hi = bpy.data.objects.new('hi', hm); sc.collection.objects.link(hi)
ss.levels = 2; ss.render_levels = 2
nv = len(hm.vertices); Q = np.empty(nv * 3); hm.vertices.foreach_get('co', Q); Q = Q.reshape(-1, 3)
NR = np.empty(nv * 3); hm.vertex_normals.foreach_get('vector', NR); NR = NR.reshape(-1, 3)
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dline(pts):   # distance to a polyline, measured across the hand (x, z)
    d = np.full(nv, 9.); X = Q[:, [0, 2]]
    for a, b in zip(pts[:-1], pts[1:]):
        a = np.array(a); b = np.array(b); ab = b - a; t = np.clip(((X - a) @ ab) / (ab @ ab), 0, 1)
        d = np.minimum(d, np.linalg.norm(X - (a + t[:, None] * ab), axis=1))
    return d
back = sst(.15, .5, NR[:, 1]); palm = sst(.15, .5, -NR[:, 1]); h = np.zeros(nv); vm = np.zeros(nv); cm = np.zeros(nv); nm = np.zeros(nv)
for pts, amp, w in (([(-.012, -.05), (-.016, 0), (-.010, .04), (-.020, .072), (-.019, .090)], .0011, .0019),
                    ([(.008, -.03), (.012, .02), (.004, .05), (.002, .084)], .0010, .0018),
                    ([(-.010, .04), (.000, .060), (.022, .082)], .0008, .0016),
                    ([(.012, -.24), (.006, -.12), (.008, -.03)], .0010, .0022),
                    ([(-.014, -.22), (-.010, -.11), (-.012, -.05)], .0008, .0020)):
    g = back * np.exp(-(dline(pts) / w) ** 2); h += amp * g; vm += g   # veins
for f in ('index', 'middle', 'ring', 'pinky'):
    m = J[f][0]; h += back * .0009 * np.exp(-(dline([(m.x * .35, .005), (m.x, m.z - .004)]) / .0035) ** 2)   # tendons
    h += back * .0009 * np.exp(-(np.linalg.norm(Q - np.array(m) - np.array([0, .004, 0]), axis=1) / .007) ** 2)  # knuckle
for pts in ([(-.036, .074), (-.012, .082), (.010, .088), (.024, .096)], [(.036, .072), (.012, .066), (-.010, .058), (-.028, .046)], [(.032, .074), (.016, .058), (.007, .034), (.004, .008)]):
    g = palm * np.exp(-(dline(pts) / .0011) ** 2); h -= .0007 * g; cm += g   # palm lines
for wz in (.002, -.003): h -= palm * .0005 * np.exp(-((Q[:, 2] - wz) / .0010) ** 2)   # wrist creases
FL = {f: Vector((0, -1, 0)) for f in ('index', 'middle', 'ring', 'pinky')}; FL['thumb'] = Vector((-.75, -.65, 0)).normalized()
for f, p in J.items():
    fl = np.array(FL[f]); fx = sst(.15, .5, NR @ fl); bk = sst(.15, .5, -(NR @ fl))
    cr = [(np.array(p[1]), (p[2] - p[0]).normalized(), 2), (np.array(p[2]), (p[3] - p[1]).normalized(), 1)]
    a0 = (p[1] - p[0]).normalized()
    if f != 'thumb': cr.append((np.array(p[0] + a0 * .020), a0, 0))
    for c, a, kind in cr:
        a = np.array(a); rel = Q - c; sd = rel @ a; near = 1 - sst(.011, .016, np.linalg.norm(rel - sd[:, None] * a, axis=1))
        g = near * fx * (np.exp(-(sd / .0011) ** 2) + (kind == 2) * .7 * np.exp(-((sd - .003) / .0011) ** 2)); h -= .0007 * g; cm += g   # creases where it folds
        if kind: h += near * bk * .0003 * np.cos(sd / .0009) * np.exp(-(sd / .0035) ** 2)                                   # wrinkles over the joint
    a = (p[3] - p[2]).normalized(); b = (-FL[f]) - a * ((-FL[f]) @ a); b.normalize(); sd_ = a.cross(b); k = 1.2 if f == 'thumb' else (.85 if f == 'pinky' else 1)
    rel = Q - np.array(p[3]); e = ((rel @ np.array(a) + .0085 * k) / (.0065 * k)) ** 2 + ((rel @ np.array(sd_)) / (.0055 * k)) ** 2
    nb = sst(.2, .6, NR @ np.array(b)) * (np.linalg.norm(rel, axis=1) < .03)
    h += nb * (.0004 * (1 - sst(.75, 1.0, e)) - .0006 * np.exp(-((e - 1.05) / .18) ** 2))                                   # nail plate and its groove
    nm += nb * (1 - sst(.75, 1.0, e))
print('DETAIL range', round(float(h.min()), 5), round(float(h.max()), 5), 'verts', nv)
hm.vertices.foreach_set('co', (Q + NR * h[:, None]).ravel()); hm.polygons.foreach_set('use_smooth', [True] * len(hm.polygons)); hm.update()
img = bpy.data.images.new('nrm', 2048, 2048, alpha=False); img.colorspace_settings.name = 'Non-Color'
mat = me.materials[0]; mat.use_nodes = True; tn = mat.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img; mat.node_tree.nodes.active = tn
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
bk_ = sc.render.bake; bk_.use_selected_to_active = True; bk_.cage_extrusion = .004; bk_.max_ray_distance = .008; bk_.margin = 8
bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); hand.select_set(True); bpy.context.view_layer.objects.active = hand
bpy.ops.object.bake(type='NORMAL')
img.filepath_raw = dst.replace('.glb', '-n.png'); img.file_format = 'PNG'; img.save(); print('BAKED')
# colour mask from the same sculpt: red = nails, green = veins, blue = creases
ca = hm.color_attributes.new('mk', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.stack([np.clip(nm, 0, 1), np.clip(vm, 0, 1), np.clip(cm, 0, 1), np.ones(nv)], 1).ravel())
m2 = bpy.data.materials.new('mk'); m2.use_nodes = True; nt = m2.node_tree; nt.nodes.clear()
at_ = nt.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'mk'; em = nt.nodes.new('ShaderNodeEmission'); mo = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(at_.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], mo.inputs['Surface']); hm.materials.clear(); hm.materials.append(m2)
img2 = bpy.data.images.new('msk', 1024, 1024, alpha=False); img2.colorspace_settings.name = 'Non-Color'; tn.image = img2
bpy.ops.object.bake(type='EMIT')
img2.filepath_raw = dst.replace('.glb', '-m.png'); img2.file_format = 'PNG'; img2.save(); print('MASK BAKED')
bpy.data.objects.remove(hi); hand.modifiers.remove(ss)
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
    a = (p[1] - p[0]).normalized(); fl = (p[3] - p[1]) - a * ((p[3] - p[1]) @ a)   # each finger folds in the plane it already curls in
    if fl.length < .003 or fl.y > 0: fl = Vector((0, -1, 0))
    for i in range(3): par = bone(f + '-finger-' + N[i], p[i], p[i + 1], par, fl.normalized())
p = J['thumb']; par = wr; troll = Vector((-.75, -.65, 0))   # the thumb folds across the palm, not straight forward
for i, nm in enumerate(('thumb-metacarpal', 'thumb-phalanx-proximal', 'thumb-phalanx-distal')): par = bone(nm, p[i], p[i + 1], par, troll)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT'); hand.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
# a finger's bones may only move that finger: no pulling on its neighbours
own = {int(v): f for f, c in IDX.items() for v in c}
for f in IDX:
    names = ['thumb-phalanx-proximal', 'thumb-phalanx-distal'] if f == 'thumb' else [f + '-finger-' + x for x in N]
    for nm in names: hand.vertex_groups[nm].remove([v for v, g in own.items() if g != f])
    last = hand.vertex_groups[names[-1]]
    for v, g in own.items():
        if g == f and not me.vertices[v].groups: last.add([v], 1.0, 'REPLACE')
bpy.ops.object.select_all(action='DESELECT'); hand.select_set(True); bpy.context.view_layer.objects.active = hand
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
bpy.ops.object.select_all(action='DESELECT'); hand.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
print('WEIGHTED', sum(1 for v in me.vertices if v.groups), 'of', len(me.vertices))
ss = hand.modifiers.new('ss', 'SUBSURF'); ss.levels = 2; ss.render_levels = 2
bpy.ops.object.select_all(action='DESELECT'); hand.select_set(True); bpy.context.view_layer.objects.active = hand
bpy.ops.object.modifier_move_to_index(modifier='ss', index=0)
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_skins=True, export_animations=False, export_yup=True, export_apply=True, export_materials='NONE')
print('DONE')
