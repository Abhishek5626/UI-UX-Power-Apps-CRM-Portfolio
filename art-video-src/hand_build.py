# A stylised hand built from scratch: a skeleton of tapered tubes plus palm pads, fused and smoothed, with nails and a real chained finger rig.
# Blender space: fingers +Z, palm faces -Y, thumb on +X (a right hand seen from the palm).
import bpy, sys, math
from mathutils import Vector, Matrix
dst = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
def rotz(v, deg): return Matrix.Rotation(math.radians(deg), 3, 'Y') @ v   # splay in the palm plane
F = {  # knuckle position, splay degrees, segment lengths, radius scale
 'index':  (Vector(( .0270, 0, .094)),  5, (.041, .025, .021), 1.00),
 'middle': (Vector(( .0075, 0, .100)),  1, (.046, .029, .022), 1.03),
 'ring':   (Vector((-.0115, 0, .095)), -4, (.042, .027, .021), .97),
 'pinky':  (Vector((-.0285, 0, .083)), -10, (.032, .019, .018), .84),
}
R = (.0098, .0088, .0078, .0064)  # knuckle, middle joint, last joint, tip
chains = {}
for k, (kn, sp, L, s) in F.items():
    d = rotz(Vector((0, 0, 1)), sp); p = [kn]
    for l in L: p.append(p[-1] + d * l)
    chains[k] = (p, [r * s for r in R])
thumb = [Vector((.020, -.006, .018)), Vector((.041, -.013, .043)), Vector((.054, -.018, .068)), Vector((.060, -.021, .089))]
TR = (.0125, .0104, .0089, .0071)
# 1 tubes
verts, edges, radii = [], [], []
def tube(pts, rs):
    b = len(verts)
    for p, r in zip(pts, rs): verts.append(p); radii.append(r)
    for i in range(len(pts) - 1): edges.append((b + i, b + i + 1))
for k, (p, rs) in chains.items():
    tube([Vector((p[0].x * .45, 0, .012)), p[0]], [.0125, rs[0] * 1.12])     # metacarpal
    q, rr = [p[0]], [rs[0] * 1.06]                                           # finger with a slight swell at each joint
    for i in range(3):
        m = (p[i] + p[i + 1]) / 2; q += [m, p[i + 1]]; rr += [(rs[i] + rs[i + 1]) / 2 * .93, rs[i + 1] * (1.04 if i < 2 else 1)]
    tube(q, rr)
tube(thumb, TR)
solids = []
def ball(p, r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=p); solids.append(bpy.context.object)
for (i, j) in edges:   # each bone of the sketch becomes a tapered solid with a ball at both ends
    a_, b_ = verts[i], verts[j]; d = b_ - a_
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=radii[i], radius2=radii[j], depth=d.length, location=(a_ + b_) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); solids.append(bpy.context.object)
for p_, r_ in zip(verts, radii): ball(p_, r_)
ob = solids[0]; ob.name = 'hand'
# 2 palm, pads, wrist and forearm as soft solids
def blob(loc, scale, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = scale; return o
parts = [blob((-.001, .0005, .056), (.0400, .0125, .0500)),            # palm slab
         blob((.0215, -.0075, .042), (.0185, .0125, .0300), (0, math.radians(-24), 0)),   # thumb pad
         blob((-.0235, -.0040, .040), (.0130, .0110, .0300)),          # outer pad
         blob((0, .0005, .004), (.0290, .0150, .0220))]                # wrist
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.0390, radius2=.0275, depth=.36, location=(0, .001, -.18)); arm = bpy.context.object; arm.scale = (1, .70, 1); parts.append(arm)
bpy.ops.object.select_all(action='DESELECT')
for o in parts + solids: o.select_set(True)
bpy.context.view_layer.objects.active = ob; bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
# 3 fuse into one skin and soften
import bmesh
bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
rm = ob.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .0011; rm.use_smooth_shade = True; bpy.ops.object.modifier_apply(modifier='rm')
print('REMESH VERTS', len(ob.data.vertices), 'ZMAX', round(max(v.co.z for v in ob.data.vertices),3))
sm = ob.modifiers.new('sm', 'SMOOTH'); sm.factor = .6; sm.iterations = 14; bpy.ops.object.modifier_apply(modifier='sm')
dc = ob.modifiers.new('dc', 'DECIMATE'); dc.ratio = min(1, 42000 / max(1, len(ob.data.vertices))); bpy.ops.object.modifier_apply(modifier='dc')
for p in ob.data.polygons: p.use_smooth = True
skin = bpy.data.materials.new('skin'); ob.data.materials.append(skin)
print('HAND VERTS', len(ob.data.vertices))
# 4 nails: small glossy shields on the back of each fingertip
nails = []
ends = {k: (c[0][2], c[0][3], c[1][3]) for k, c in chains.items()}; ends['thumb'] = (thumb[2], thumb[3], TR[3])
for k, (a, b, r) in ends.items():
    d = (b - a).normalized(); back = Vector((0, 1, 0)) if k != 'thumb' else Vector((.55, .8, 0)).normalized()
    o = blob(b - d * (r * 1.25) + back * (r * .80), (r * .70, r * .22, r * 1.15)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler() if k == 'thumb' else (0, math.radians(F[k][1]), 0)
    o.name = 'nail-' + k; nails.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in nails: o.select_set(True)
bpy.context.view_layer.objects.active = nails[0]
groups = {}
for o in nails: groups[o.name] = len(o.data.vertices)
order = [o.name for o in nails]
bpy.ops.object.join(); nail = bpy.context.object; nail.name = 'nails'
for p in nail.data.polygons: p.use_smooth = True
nm = bpy.data.materials.new('nail'); nail.data.materials.append(nm)
# 5 the rig: real chains this time
ad = bpy.data.armatures.new('rig'); ao = bpy.data.objects.new('rig', ad); bpy.context.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
def bone(n, h, t, parent=None):
    b = ad.edit_bones.new(n); b.head = h; b.tail = t; b.parent = parent; b.align_roll(Vector((0, -1, 0))); return b
root = bone('arm', Vector((0, 0, -.36)), Vector((0, 0, -.005)))
wr = bone('wrist', Vector((0, 0, -.005)), Vector((0, 0, .03)), root)
N = ('phalanx-proximal', 'phalanx-intermediate', 'phalanx-distal')
for k, (p, rs) in chains.items():
    par = bone(k + '-finger-metacarpal', Vector((p[0].x * .45, 0, .012)), p[0], wr)
    for i in range(3): par = bone(k + '-finger-' + N[i], p[i], p[i + 1], par)
par = wr
for i, n in enumerate(('thumb-metacarpal', 'thumb-phalanx-proximal', 'thumb-phalanx-distal')): par = bone(n, thumb[i], thumb[i + 1], par)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('WEIGHTED', sum(1 for v in ob.data.vertices if v.groups), 'of', len(ob.data.vertices))
# nails follow their last finger bone rigidly
i0 = 0
for n in order:
    g = nail.vertex_groups.new(name=('thumb-phalanx-distal' if 'thumb' in n else n[5:] + '-finger-phalanx-distal'))
    g.add(list(range(i0, i0 + groups[n])), 1.0, 'REPLACE'); i0 += groups[n]
nail.parent = ao; m = nail.modifiers.new('arm', 'ARMATURE'); m.object = ao
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_skins=True, export_animations=False, export_yup=True)
print('DONE')
