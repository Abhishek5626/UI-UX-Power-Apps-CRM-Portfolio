# Living things for the island, the reference way: one mesh, one PaletteMaterial, COLOR_0 = flat albedo x baked AO,
# rigid-skinned toy parts, baked clips. Writes island/chars/raw/<name>.glb (shrink.sh then meshopt+quantizes into
# island/assets/chars/), island/chars/raw/report.json (clips, sizes, walk foot check) and contact sheets.
#   blender -b --factory-startup -P island/chars/chars.py -- [sheet_dir]
# Conventions: metres, Blender Z-up / forward -Y  ->  glTF Y-up / forward +Z. Origin on the ground under the asset.
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'raw')
FPS, BASE = 60, 30   # scene/sample rate; clip lengths are written in 30 fps frames
R = math.radians
X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def pitch(d):   # world rotation about X: a down-pointing bone swings FORWARD (-Y) for d > 0; an up-pointing one leans BACK
    return Quaternion(X_, -R(d))


def yaw(d):
    return Quaternion(Z_, R(d))


def rollq(d):   # about world Y: a down-pointing bone swings toward -X (the character's right) for d > 0
    return Quaternion(Y_, R(d))


# ---------------------------------------------------------------- toy primitives -> one mesh
class Asset:
    def __init__(s, name):
        s.name, s.V, s.F, s.FC, s.FS, s.VB = name, [], [], [], [], []
        s.FM, s.mats, s.mi = [], ['PaletteMaterial'], 0      # per-face material slot; mat(name) switches (names with 'Glow' emit)

    def mat(s, name='PaletteMaterial', emit=None):
        if name not in s.mats:
            s.mats.append(name); s.emit = dict(getattr(s, 'emit', {}), **{name: emit})
        s.mi = s.mats.index(name)

    def _add(s, bm, M, col, bone, smooth):
        bm.verts.index_update(); o = len(s.V)
        for v in bm.verts:
            s.V.append(tuple(M @ v.co)); s.VB.append(bone)
        for f in bm.faces:
            s.F.append([o + v.index for v in f.verts]); s.FC.append(lin(col)); s.FS.append(smooth); s.FM.append(s.mi)
        bm.free()

    def ball(s, c, r, col, bone, rot=None, u=16, v=10):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1)
        r = (r, r, r) if isinstance(r, (int, float)) else r
        M = Matrix.Translation(c) @ (rot or Quaternion()).to_matrix().to_4x4() @ Matrix.Diagonal((*r, 1))
        s._add(bm, M, col, bone, True)

    def cap(s, p0, p1, r, col, bone, u=12, r1=None):
        """Capsule p0 -> p1 (r at p0, r1 at p1)."""
        p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length; r1 = r1 or r
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=8, radius=1)
        for v in bm.verts:
            top = v.co.z > 1e-4
            k = r1 if top else r
            v.co = Vector((v.co.x * k, v.co.y * k, v.co.z * k + (L if top else 0)))
        q = Z_.rotation_difference((p1 - p0).normalized())
        s._add(bm, Matrix.Translation(p0) @ q.to_matrix().to_4x4(), col, bone, True)

    def box(s, c, size, col, bone, bev=0.02, rot=None, seg=2):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bev > 0:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(size) * 0.45), segments=seg, affect='EDGES', profile=0.5)
        M = Matrix.Translation(c) @ (rot or Quaternion()).to_matrix().to_4x4()
        s._add(bm, M, col, bone, False)

    def cyl(s, c, r, depth, col, bone, axis=X_, seg=18, bev=0.0, r2=None):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r2 if r2 is not None else r, depth=depth)
        if bev > 0:
            ring = [e for e in bm.edges if any(len(f.verts) > 4 for f in e.link_faces)]
            bmesh.ops.bevel(bm, geom=ring, offset=bev, segments=2, affect='EDGES', profile=0.5)
        q = Z_.rotation_difference(Vector(axis).normalized())
        s._add(bm, Matrix.Translation(c) @ q.to_matrix().to_4x4(), col, bone, False)

    def cone(s, base, tip, r, col, bone, seg=10):
        base, tip = Vector(base), Vector(tip); L = (tip - base).length
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=0.0, depth=L)
        q = Z_.rotation_difference((tip - base).normalized())
        s._add(bm, Matrix.Translation((base + tip) / 2) @ q.to_matrix().to_4x4(), col, bone, False)

    def build(s, rig, ao_dist):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.V, [], s.F); me.update()
        me.polygons.foreach_set('use_smooth', s.FS)
        ob = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(ob)
        alb = me.color_attributes.new('alb', 'FLOAT_COLOR', 'CORNER')
        cols = np.zeros((len(me.loops), 4), np.float32); cols[:, 3] = 1
        for p in me.polygons:
            cols[p.loop_start:p.loop_start + p.loop_total, :3] = s.FC[p.index]
        alb.data.foreach_set('color', cols.ravel())
        for b in set(s.VB):
            g = ob.vertex_groups.new(name=b)
            g.add([i for i, vb in enumerate(s.VB) if vb == b], 1.0, 'REPLACE')
        me.polygons.foreach_set('material_index', s.FM)
        for name in s.mats:
            m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
            m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
            if not any(n.type == 'VERTEX_COLOR' for n in nt.nodes):
                ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Color'
                nt.links.new(ca.outputs['Color'], bs.inputs['Base Color'])
            bs.inputs['Roughness'].default_value = 0.9; bs.inputs['Metallic'].default_value = 0.0
            e = getattr(s, 'emit', {}).get(name)
            if e:      # glTF emissiveFactor: lamp lit by day too (DRL look)
                bs.inputs['Emission Color'].default_value = (*lin(e[0]), 1); bs.inputs['Emission Strength'].default_value = e[1]
            me.materials.append(m)
        # AO bake into vertex colour (this asset alone), COLOR_0 = albedo x (0.32 + 0.68 AO)
        sc = bpy.context.scene
        others = [o for o in sc.collection.objects if o.type == 'MESH' and o is not ob]
        for o in others:
            sc.collection.objects.unlink(o)          # bake this asset alone (hide_render was not enough)
        for o in sc.objects:
            o.select_set(o is ob)
        bpy.context.view_layer.objects.active = ob
        bpy.context.scene.world.light_settings.distance = ao_dist
        ao = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ao
        bpy.ops.object.bake(type='AO', target='VERTEX_COLORS', use_clear=True)
        a = np.empty(len(me.loops) * 4, np.float32); ao.data.foreach_get('color', a); a = a.reshape(-1, 4)[:, :1]
        out = cols.copy(); out[:, :3] *= 0.32 + 0.68 * a
        ao.data.foreach_set('color', out.ravel())
        me.color_attributes.remove(me.color_attributes['alb'])
        i = me.color_attributes.find('Color')
        me.color_attributes.active_color_index = i; me.color_attributes.render_color_index = i   # exporter writes COLOR_0 from render index
        for o in others:
            sc.collection.objects.link(o)
        if rig:
            ob.parent = rig.ob; md = ob.modifiers.new('rig', 'ARMATURE'); md.object = rig.ob
        return ob


# ---------------------------------------------------------------- rig with world-delta posing
class Rig:
    def __init__(s, name, bones):
        """bones: (name, parent, head, tail). Poses are given as WORLD rotation deltas per bone (missing = parent's)."""
        ad = bpy.data.armatures.new(name)
        s.ob = bpy.data.objects.new(name, ad); bpy.context.scene.collection.objects.link(s.ob)
        for o in bpy.context.scene.objects:
            o.select_set(False)
        bpy.context.view_layer.objects.active = s.ob
        bpy.ops.object.mode_set(mode='EDIT')
        for n, par, h, t in bones:
            eb = ad.edit_bones.new(n); eb.head, eb.tail = Vector(h), Vector(t)
            if par:
                eb.parent = ad.edit_bones[par]
        bpy.ops.object.mode_set(mode='OBJECT')
        s.order = [b[0] for b in bones]; s.parent = {b[0]: b[1] for b in bones}
        s.head = {n: Vector(ad.bones[n].head_local) for n in s.order}
        s.tail = {n: Vector(ad.bones[n].tail_local) for n in s.order}
        s.Rq = {n: ad.bones[n].matrix_local.to_quaternion() for n in s.order}
        for pb in s.ob.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        s.acts = []

    def fk(s, D, off):
        P, Q = {}, {}
        for n in s.order:
            p = s.parent[n]
            Q[n] = D.get(n, Q[p] if p else Quaternion())
            P[n] = s.head[n] + off if p is None else P[p] + Q[p] @ (s.head[n] - s.head[p])
        return P, Q

    def key(s, D, off, f, S, prev):
        P, Q = s.fk(D, off)
        for n in s.order:
            p = s.parent[n]
            L = s.Rq[n].inverted() @ (Q[p] if p else Quaternion()).inverted() @ Q[n] @ s.Rq[n]
            if n in prev and L.dot(prev[n]) < 0:
                L.negate()
            prev[n] = L
            pb = s.ob.pose.bones[n]
            pb.rotation_quaternion = L; pb.keyframe_insert('rotation_quaternion', frame=f)
            if p is None:
                pb.location = s.Rq[n].inverted() @ off; pb.keyframe_insert('location', frame=f)
            if S is not None and n in S:
                pb.scale = S[n]; pb.keyframe_insert('scale', frame=f)

    def action(s, clip, frames, fn, step=2):
        """fn(u in [0,1]) -> (D, off[, S]); frames in 30 fps units; keys every `step` 60 fps frames
        (step 1 for gaits: planted feet stay exact between keys). Loops: fn(1) == fn(0)."""
        ad = s.ob.animation_data or s.ob.animation_data_create()
        act = bpy.data.actions.new(s.ob.name + '_' + clip); ad.action = act; prev = {}
        n = frames * FPS // BASE; frames = n
        for f in list(range(0, n, step)) + [n]:
            r = fn(f / n)
            s.key(r[0], r[1], f, r[2] if len(r) > 2 else None, prev)
        act.use_fake_user = True
        s.acts.append((clip, act, frames))
        return act

    def stash(s):
        ad = s.ob.animation_data; ad.action = None
        for clip, act, _ in s.acts:
            tr = ad.nla_tracks.new(); tr.name = clip; tr.strips.new(clip, 0, act)


def ik2(P, T, a, b, bend):
    """Planar 2-bone IK in the sagittal (s = -y, z) plane. Returns the two bones' forward-swing angles (deg from straight
    down). bend +1: middle joint ahead (knee), -1: behind (elbow, dog hock)."""
    ps, pz, ts, tz = -P.y, P.z, -T.y, T.z
    d = max(1e-6, min(math.hypot(ts - ps, tz - pz), (a + b) * 0.9995))
    phi = math.atan2(ts - ps, pz - tz)
    al = math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d))))
    be = math.acos(max(-1, min(1, (b * b + d * d - a * a) / (2 * b * d))))
    return math.degrees(phi + bend * al), math.degrees(phi - bend * be)


def herm(p0, p1, m, w):
    return p0 * (2 * w ** 3 - 3 * w ** 2 + 1) + m * (w ** 3 - 2 * w ** 2 + w) + p1 * (-2 * w ** 3 + 3 * w ** 2) + m * (w ** 3 - w ** 2)


def gait_foot(u, beta, D, v, T, lift, s0=0.0):
    """In-place foot: stance (u < beta) slides back at exactly v; swing returns on a Hermite that leaves and lands at v.
    Returns (s forward of the hip, lift z, phase w in swing or -1)."""
    if u < beta:
        return s0 + D / 2 - v * T * u, 0.0, -1
    w = (u - beta) / (1 - beta)
    s_ = herm(s0 - D / 2, s0 + D / 2, -v * T * (1 - beta), w)
    return s_, lift * math.sin(math.pi * w) ** 0.8, w


# ================================================================ HERO (adult Indian man, ~1.75 m, smooth flat-colour look)
SKIN, HAIR, SHIRT, SHIRT_D = '#B07650', '#171413', '#EEF1F3', '#CDD5DC'
TROUS, BELT, SHOE, SOLE, ACC = '#24272E', '#4A3226', '#F3F1EC', '#C9C2B6', '#C9583E'
HX, ANK, KNEE, HIP = 0.095, 0.085, 0.50, 0.93           # leg x, joint heights (thigh 0.43, shin 0.415)
SHX, SHZ, ELZ, HDZ = 0.19, 1.43, 1.15, 0.86             # shoulder x/z, elbow z, hand centre z (upper 0.28, fore+hand 0.29)
HEADC, HEADR = 1.625, 0.102


def hero_mesh():
    A = Asset('hero')
    for sg, s_ in ((1, 'L'), (-1, 'R')):
        x = sg * HX
        # loose straight trousers (wide hem), sneakers with sole, toe cap and a side stripe
        A.cap((x, 0, HIP + 0.03), (x, 0.005, KNEE), 0.082, TROUS, 'thigh_' + s_, r1=0.066, u=16)
        A.cap((x, 0.005, KNEE), (x, 0.01, ANK + 0.075), 0.066, TROUS, 'shin_' + s_, r1=0.068, u=16)
        A.cyl((x, 0.01, ANK + 0.03), 0.045, 0.07, SKIN, 'shin_' + s_, axis=Z_, seg=12)             # ankle
        A.ball((x, -0.045, ANK - 0.03), (0.055, 0.13, 0.055), SHOE, 'foot_' + s_, u=18, v=10)
        A.ball((x, -0.11, ANK - 0.045), (0.05, 0.065, 0.04), '#E4E0D8', 'foot_' + s_, u=12, v=8)      # toe cap
        A.box((x, -0.045, 0.016), (0.115, 0.27, 0.032), SOLE, 'foot_' + s_, bev=0.014, seg=3)
        A.ball((x + sg * 0.05, -0.03, ANK - 0.03), (0.008, 0.06, 0.016), ACC, 'foot_' + s_, u=8, v=6)  # side stripe
        # arm: short sleeve, skin forearm, hand with thumb
        sx = sg * SHX
        A.ball((sx - sg * 0.01, 0, SHZ - 0.015), (0.062, 0.065, 0.06), SHIRT, 'upper_arm_' + s_, u=16, v=10)
        A.cap((sx, 0, SHZ - 0.02), (sx + sg * 0.008, 0, SHZ - 0.17), 0.058, SHIRT, 'upper_arm_' + s_, r1=0.052, u=14)
        A.cap((sx + sg * 0.008, 0, SHZ - 0.15), (sx + sg * 0.01, 0, ELZ), 0.042, SKIN, 'upper_arm_' + s_, r1=0.037, u=12)
        A.cap((sx + sg * 0.01, 0, ELZ), (sx + sg * 0.012, 0, HDZ + 0.06), 0.036, SKIN, 'lower_arm_' + s_, r1=0.028, u=12)
        A.ball((sx + sg * 0.012, -0.004, HDZ), (0.026, 0.04, 0.06), SKIN, 'lower_arm_' + s_, u=12, v=10)
        A.ball((sx + sg * 0.004, -0.03, HDZ + 0.02), (0.012, 0.012, 0.03), SKIN, 'lower_arm_' + s_, u=8, v=6)
    # watch on the left wrist: black strap + steel case
    A.cyl((SHX + 0.012, 0, HDZ + 0.085), 0.033, 0.022, '#1C1C1E', 'lower_arm_L', axis=Z_, seg=14)
    A.cyl((SHX + 0.035, -0.002, HDZ + 0.085), 0.016, 0.01, '#B8BCC2', 'lower_arm_L', axis=X_, seg=12)
    # trousers seat, belt with buckle, shirt (smooth tapered torso, untucked hem), collar, placket
    A.ball((0, 0.01, HIP + 0.05), (0.165, 0.11, 0.11), TROUS, 'hips', u=18, v=12)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=1, radius2=1, depth=0.032)
    A._add(bm, Matrix.Translation((0, 0.008, HIP + 0.115)) @ Matrix.Diagonal((0.162, 0.108, 1, 1)), BELT, 'hips', True)
    A.box((0, -0.105, HIP + 0.115), (0.045, 0.012, 0.03), '#B9A27A', 'hips', bev=0.004)
    n0 = len(A.V)
    A.cap((0, 0, HIP + 0.10), (0, 0, SHZ - 0.07), 0.165, SHIRT, 'spine', r1=0.18, u=20)   # torso, flattened front-to-back
    A.V[n0:] = [(x, 0.01 + (y - 0.01) * 0.64, z) for x, y, z in A.V[n0:]]
    A.ball((0, 0, SHZ - 0.05), (0.2, 0.115, 0.09), SHIRT, 'spine', u=20, v=10)            # shoulders
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=1, radius2=1, depth=0.04)
    A._add(bm, Matrix.Translation((0, 0, HIP + 0.135)) @ Matrix.Diagonal((0.168, 0.112, 1, 1)), SHIRT_D, 'spine', True)  # hem
    A.box((0, -0.112, 1.25), (0.024, 0.01, 0.26), SHIRT_D, 'spine', bev=0.004)
    for z in (1.15, 1.23, 1.31, 1.39):
        A.cyl((0, -0.118, z), 0.007, 0.005, '#9AA6B2', 'spine', axis=Y_, seg=8)
    for sg in (1, -1):
        A.box((sg * 0.04, -0.07, SHZ + 0.015), (0.07, 0.055, 0.022), SHIRT, 'spine', bev=0.009,
              rot=Quaternion(Y_, sg * R(-16)) @ Quaternion(X_, R(-28)))
    A.cap((0, 0.012, SHZ - 0.04), (0, 0.012, HEADC - 0.06), 0.046, SKIN, 'head', u=14)                  # neck
    # head: slightly long oval, short dark hair with volume swept up at the front, ears, small face marks
    A.ball((0, 0, HEADC), (HEADR * 0.92, HEADR * 1.0, HEADR * 1.12), SKIN, 'head', u=22, v=16)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1)
    dead = [f for f in bm.faces if all(v.co.z < 0.18 + 0.32 * max(0, -v.co.y) - 0.55 * max(0, v.co.y) for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    A._add(bm, Matrix.Translation((0, 0.008, HEADC + 0.006)) @ Matrix.Diagonal((HEADR * 0.99, HEADR * 1.07, HEADR * 1.18, 1)), HAIR, 'head', True)
    A.ball((0.012, -0.04, HEADC + 0.1), (0.078, 0.07, 0.04), HAIR, 'head', u=16, v=10, rot=Quaternion(X_, R(-14)) @ Quaternion(Y_, R(-6)))  # volume
    A.ball((0.03, -0.075, HEADC + 0.075), (0.05, 0.035, 0.03), HAIR, 'head', u=12, v=8, rot=Quaternion(Y_, R(-20)))             # swept front
    for sg in (1, -1):
        A.ball((sg * HEADR * 0.9, 0.008, HEADC - 0.005), (0.014, 0.022, 0.03), SKIN, 'head', u=10, v=8)
        A.ball((sg * 0.034, -HEADR * 0.93, HEADC + 0.012), (0.01, 0.006, 0.012), '#16110F', 'head', u=8, v=6)
        A.box((sg * 0.036, -HEADR * 0.93, HEADC + 0.04), (0.03, 0.008, 0.007), HAIR, 'head', bev=0.003, rot=Quaternion(Y_, sg * R(-8)))
    A.ball((0, -HEADR * 0.97, HEADC - 0.02), (0.009, 0.011, 0.016), '#A06A47', 'head', u=10, v=8)
    return A


def hero_rig():
    bones = [('hips', None, (0, 0, HIP), (0, 0, HIP + 0.12)), ('spine', 'hips', (0, 0, HIP + 0.12), (0, 0, SHZ + 0.03)),
             ('head', 'spine', (0, 0, SHZ + 0.03), (0, 0, HEADC + 0.12))]
    for sg, s_ in ((1, 'L'), (-1, 'R')):
        bones += [('thigh_' + s_, 'hips', (sg * HX, 0, HIP), (sg * HX, 0, KNEE)),
                  ('shin_' + s_, 'thigh_' + s_, (sg * HX, 0, KNEE), (sg * HX, 0, ANK)),
                  ('foot_' + s_, 'shin_' + s_, (sg * HX, 0, ANK), (sg * HX, -0.15, ANK)),
                  ('upper_arm_' + s_, 'spine', (sg * SHX, 0, SHZ), (sg * SHX, 0, ELZ)),
                  ('lower_arm_' + s_, 'upper_arm_' + s_, (sg * SHX, 0, ELZ), (sg * SHX, 0, HDZ))]
    return Rig('hero_rig', bones)


class Hero:
    LA, LB = HIP - KNEE, KNEE - ANK
    UA, FA = SHZ - ELZ, ELZ - HDZ

    def __init__(s, rig):
        s.r = rig

    def legs(s, D, off, targets):
        """targets {side: (ankle Vector, foot pitch deg)}; hips only translate."""
        for s_, (A, fp) in targets.items():
            P, _ = s.r.fk(D, off)
            a1, a2 = ik2(P['thigh_' + s_], A, s.LA, s.LB, +1)
            D['thigh_' + s_], D['shin_' + s_], D['foot_' + s_] = pitch(a1), pitch(a2), pitch(fp)

    def arm_ik(s, D, off, s_, T, extra=None):
        P, _ = s.r.fk(D, off)
        a1, a2 = ik2(P['upper_arm_' + s_], T, s.UA, s.FA, -1)
        D['upper_arm_' + s_] = (extra or Quaternion()) @ pitch(a1)
        D['lower_arm_' + s_] = (extra or Quaternion()) @ pitch(a2)

    def arm_swing(s, D, s_, up, bend, out=5):
        sp = D.get('spine', Quaternion())
        o = rollq(out if s_ == 'R' else -out)
        D['upper_arm_' + s_] = sp @ o @ pitch(up)
        D['lower_arm_' + s_] = sp @ o @ pitch(up + bend)

    def hip_fit(s, D, hz, ank, reach=0.985):
        for _ in range(3):
            off = Vector((0, 0, hz - HIP)); worst = 0.0
            P, _ = s.r.fk(D, off)
            for s_, (A, _fp) in ank.items():
                J = P['thigh_' + s_]; d = A - J; L = reach * (s.LA + s.LB)
                if d.length > L:
                    worst = min(worst, A.z + math.sqrt(max(L * L - d.x ** 2 - d.y ** 2, 0)) - J.z)
            hz += worst
        return Vector((0, 0, hz - HIP))

    def gait(s, frames, v, beta, lift, hz0, bob, arm, elbow, lean, toe=18):
        T = frames / BASE; D_ = v * beta * T

        def pose(u):
            ank = {}
            for s_, ph in (('L', 0.0), ('R', 0.5)):
                uu = (u + ph) % 1.0
                sf, lz, w = gait_foot(uu, beta, D_, v, T, lift, 0.03)
                fp = 0.0 if w < 0 else toe * math.sin(math.pi * w) - 8 * math.sin(2 * math.pi * w)
                ank[s_] = (Vector((HX if s_ == 'L' else -HX, -sf, ANK + lz)), fp)
            tw = math.cos(2 * math.pi * u)
            sp = pitch(-lean) @ yaw(5 * tw) @ Quaternion(Y_, R(1.5 * math.cos(4 * math.pi * u)))
            D = {'spine': sp}
            D['head'] = sp @ pitch(lean * 0.8) @ yaw(-4 * tw)
            off = s.hip_fit(D, hz0 + bob * math.cos(4 * math.pi * (u - beta / 2 - 0.25)), ank)
            s.legs(D, off, ank)
            for s_, sg in (('R', 1), ('L', -1)):
                k = sg * math.cos(2 * math.pi * (u - 0.03))
                s.arm_swing(D, s_, arm * k, elbow + elbow * 0.5 * max(0, k))
            return D, off
        return pose, T

    def rest_ank(s, wide=0.0):
        return {'L': (Vector((HX + wide, 0, ANK)), 0.0), 'R': (Vector((-HX - wide, 0.02, ANK)), 0.0)}

    def idle(s):
        def pose(u):
            a = 2 * math.pi * u; br = math.sin(2 * a)
            D = {'spine': pitch(-1 + 0.8 * br) @ Quaternion(Y_, R(1.2 * math.sin(a)))}
            D['head'] = D['spine'] @ yaw(10 * math.sin(a + 0.7)) @ pitch(1.5 * br)
            off = Vector((0.018 * math.sin(a), 0, -0.02 - 0.006 * abs(math.sin(a))))
            s.legs(D, off, s.rest_ank(0.02))
            s.arm_swing(D, 'R', 2 * math.sin(a + 1), 10); s.arm_swing(D, 'L', -2 * math.sin(a + 1), 10)
            return D, off
        return pose

    def wave(s):
        def pose(u):
            up = ss(0.0, 0.2, u) * (1 - ss(0.82, 1.0, u))
            D = {'spine': Quaternion(Y_, R(-3 * up)) @ pitch(-1)}
            D['head'] = D['spine'] @ yaw(-8 * up) @ Quaternion(Y_, R(5 * up))
            off = Vector((0, 0, -0.02))
            s.legs(D, off, s.rest_ank(0.02))
            wig = math.sin(2 * math.pi * 3 * ss(0.15, 0.85, u))
            D['upper_arm_R'] = D['spine'] @ rollq(5 + 130 * up) @ pitch(15 * up)
            D['lower_arm_R'] = D['spine'] @ rollq(5 + (130 - 40 - 22 * wig) * up) @ pitch(25 * up)
            s.arm_swing(D, 'L', -2, 10)
            return D, off
        return pose

    def sit(s, seat_z=0.45):
        """Seated on a bench/ledge: seat top at seat_z, the seat front edge at the origin, feet on the ground."""
        hipz = seat_z + 0.06

        def pose(u):
            a = 2 * math.pi * u; br = math.sin(2 * a)
            off = Vector((0, 0.16, hipz - HIP))
            D = {'spine': pitch(4 + 0.8 * br)}
            D['head'] = D['spine'] @ yaw(12 * math.sin(a)) @ pitch(-4)
            tap = 4 * max(0, math.sin(6 * a)) * ss(0.4, 0.5, u) * (1 - ss(0.7, 0.8, u))
            ank = {'L': (Vector((HX + 0.03, -0.30, ANK)), 0.0), 'R': (Vector((-HX - 0.03, -0.26, ANK + 0.004 * tap)), -tap)}
            s.legs(D, off, ank)
            P, _ = s.r.fk(D, off)
            for s_ in 'LR':
                s.arm_ik(D, off, s_, P['shin_' + s_] + Vector((0, 0.13, 0.06)))
            return D, off
        return pose

    def pet(s, at=0.55, hz=0.80):
        """Lean in and pat a head (top ~hz m high, `at` m in front of the hero)."""
        def pose(u):
            a = 2 * math.pi * u
            dn = ss(0, 0.15, u) * (1 - ss(0.85, 1, u))
            D = {'spine': pitch(-32 * dn)}
            D['head'] = D['spine'] @ pitch(18 * dn) @ yaw(4 * math.sin(a))
            ank = {'L': (Vector((HX, -0.10 * dn, ANK)), 0.0), 'R': (Vector((-HX, 0.10 * dn, ANK)), 0.0)}
            off = s.hip_fit(D, HIP - 0.02 - 0.16 * dn, ank); off.y += 0.05 * dn
            s.legs(D, off, ank)
            pat = 0.04 * max(0, math.sin(2 * math.pi * 4 * ss(0.15, 0.85, u))) * dn
            P, _ = s.r.fk(D, off)
            rest_hand = P['upper_arm_R'] + Vector((0, 0, -(s.UA + s.FA) * 0.97))
            s.arm_ik(D, off, 'R', rest_hand.lerp(Vector((-SHX + 0.02, -at, hz + pat)), dn))
            s.arm_swing(D, 'L', -8 * dn, 40 * dn, out=8)
            return D, off
        return pose

    def _air(s, D, tuck, arms):
        for s_, sg in (('R', 1), ('L', -1)):
            D['upper_arm_' + s_] = D['spine'] @ rollq(sg * (8 + 22 * arms)) @ pitch(-10 + 40 * arms)
            D['lower_arm_' + s_] = D['spine'] @ rollq(sg * (8 + 22 * arms)) @ pitch(10 + 55 * arms)

    def jump_up(s):
        """One-shot take-off in place (page physics lifts the body): crouch, extend, leave on toes; ends in the fall pose."""
        def pose(u):
            c = 0.13 * ss(0, 0.45, u) * (1 - ss(0.45, 0.8, u))
            ext = ss(0.55, 0.85, u)
            D = {'spine': pitch(-14 * c / 0.13 + 4 * ext)}
            D['head'] = D['spine'] @ pitch(8 * c / 0.13)
            tuck = ss(0.8, 1.0, u)
            ank = {s_: (Vector((sg * HX, -0.04 * tuck, ANK + 0.03 * ext + 0.22 * tuck)), -25 * ext + 10 * tuck) for s_, sg in (('L', 1), ('R', -1))}
            off = Vector((0, 0, -0.02 - c + 0.05 * ext))
            s.legs(D, off, ank)
            s._air(D, tuck, ss(0.5, 0.9, u) - 0.6 * c / 0.13)
            return D, off
        return pose

    def fall(s):
        """Airborne loop: knees up, arms out, slight paddle."""
        def pose(u):
            a = 2 * math.pi * u
            D = {'spine': pitch(4 + 2 * math.sin(a))}
            D['head'] = D['spine'] @ pitch(-4)
            ank = {s_: (Vector((sg * HX, -0.04 + 0.02 * sg * math.sin(a), ANK + 0.22)), 10.0) for s_, sg in (('L', 1), ('R', -1))}
            off = Vector((0, 0, 0.03))
            s.legs(D, off, ank)
            s._air(D, 1.0, 1.0 + 0.1 * math.sin(a))
            return D, off
        return pose

    def land(s):
        """One-shot impact: feet hit from the fall pose, deep knee bend, back to idle stance."""
        def pose(u):
            hit = ss(0, 0.12, u)
            c = 0.16 * ss(0.05, 0.25, u) * (1 - ss(0.35, 1.0, u))
            D = {'spine': pitch(-16 * c / 0.16 + 4 * (1 - hit))}
            D['head'] = D['spine'] @ pitch(10 * c / 0.16)
            lift = 0.22 * (1 - hit)
            ank = {s_: (Vector((sg * (HX + 0.02 * hit), -0.04 * (1 - hit), ANK + lift)), 10 * (1 - hit)) for s_, sg in (('L', 1), ('R', -1))}
            off = Vector((0, 0, 0.03 * (1 - hit) - c - 0.02 * hit))
            s.legs(D, off, ank)
            s._air(D, 1 - hit, (1 - hit) * 1.0 - 0.3 * c / 0.16)
            return D, off
        return pose

    def ride(s, L, lean=0.0):
        """On scooter.glb (same origin): hip on the seat, feet on the floorboard, hands on the grips.
        lean (deg, + = to the hero's left) tilts the whole rider about the seat for turns."""
        def pose(u):
            a = 2 * math.pi * u
            tilt = Quaternion(Y_, R(-lean))
            off = Vector((0, -L['hip_s'], L['hip_z'] - HIP + 0.004 * math.sin(a)))
            D = {'hips': tilt, 'spine': tilt @ pitch(-L['lean'] - 0.8 * math.sin(a)) @ Quaternion(Y_, R(0.8 * math.sin(a)))}
            D['head'] = D['spine'] @ pitch(L['lean'] - 4) @ Quaternion(Y_, R(lean * 0.6)) @ yaw(5 * math.sin(a + 0.6))
            ank = {s_: (Vector((sg * HX, -L['foot_s'], L['deck_z'] + ANK)), 0.0) for s_, sg in (('L', 1), ('R', -1))}
            for s_, (A, fp) in ank.items():      # legs: plain planar IK from the (tilted) hip joints
                P, _ = s.r.fk(D, off)
                a1, a2 = ik2(P['thigh_' + s_], A, s.LA, s.LB, +1)
                D['thigh_' + s_], D['shin_' + s_], D['foot_' + s_] = tilt @ pitch(a1), tilt @ pitch(a2), pitch(fp)
            for s_, sg in (('L', 1), ('R', -1)):
                s.arm_ik(D, off, s_, Vector((sg * SHX, -L['grip_s'], L['grip_z'])))
            return D, off
        return pose


# ================================================================ SCOOTER (toy Activa-like), ride layout shared with the hero
RIDE_T = dict(hip_s=-0.10, hip_z=0.565, lean=14, foot_s=0.17, deck_z=0.17, grip_s=0.30, grip_z=0.76)   # modelled at toy units
SC_K = 1.45      # scooter node scale -> real Activa size for the 1.75 m hero
RIDE = {k: (v if k == 'lean' else round(v * SC_K, 4)) for k, v in RIDE_T.items()}
SC_R = 0.13      # wheel radius (toy units; x SC_K in the glb)
KS = dict(scooter=SC_K, auto=1.15, dog=1.35, pigeon=1.3, myna=1.3, crow=1.3, cat=1.3)   # armature node scale per asset


def scooter():
    """Red Activa/Vespa-style: curved apron + leg shield, rounded rear cowl, seamed seat + grab rail, chrome trims, glowing lamps.
    Fixed for the rider IK (Hero.tsx GRIP_*, chars2.py SEAT_TOP): grips x +-0.25 / y -0.30 / z 0.76, seat top 0.54, deck 0.17, wheels."""
    A = Asset('scooter'); RED, RED_D, CREAM, DARK, GREY, TYRE = '#C8463A', '#A33A31', '#EFE6D6', '#2B2A2C', '#9A9A9E', '#252427'
    CHR, RIM, AMB, T = '#D3D6DB', '#4A4B50', '#F09A2A', RIDE_T
    yF, yR = -0.52, 0.42

    def rod(p0, p1, r, col, bone, seg=6):
        p0, p1 = Vector(p0), Vector(p1); A.cyl((p0 + p1) / 2, r, (p1 - p0).length, col, bone, axis=p1 - p0, seg=seg)

    def arc(c, r0, r1, w, a0, a1, col, bone, n=10):      # fender shell around a wheel: angles from the top, + = forward (-Y)
        bm = bmesh.new(); V = []
        for i in range(n + 1):
            t = R(a0 + (a1 - a0) * i / n)
            V.append([bm.verts.new((x, c[1] - r * math.sin(t), c[2] + r * math.cos(t))) for x in (-w / 2, w / 2) for r in (r0, r1)])
        for i in range(n):
            q, k = V[i], V[i + 1]
            for f in ((q[1], k[1], k[3], q[3]), (q[2], k[2], k[0], q[0]), (q[0], k[0], k[1], q[1]), (q[3], k[3], k[2], q[2])):
                bm.faces.new(f)
        bm.faces.new((V[0][0], V[0][1], V[0][3], V[0][2])); bm.faces.new((V[n][2], V[n][3], V[n][1], V[n][0]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); A._add(bm, Matrix(), col, bone, False)

    for y, b in ((yF, 'wheel_F'), (yR, 'wheel_R')):
        A.cyl((0, y, SC_R), SC_R, 0.085, TYRE, b, axis=X_, seg=18, bev=0.02)
        for x in (-0.022, 0.022):                                                    # tread rings
            A.cyl((x, y, SC_R), SC_R + 0.0015, 0.007, '#3D3C40', b, axis=X_, seg=18)
        A.cyl((0, y, SC_R), 0.078, 0.089, RIM, b, axis=X_, seg=14)                   # alloy rim
        for a in (0, 60, 120):                                                       # 6 alloy spokes: shows the spin
            A.box((0, y, SC_R), (0.093, 0.014, 0.15), '#A9ADB3', b, bev=0, rot=Quaternion(X_, R(a)))
        A.cyl((0, y, SC_R), 0.028, 0.098, CHR, b, axis=X_, seg=8)                    # hub
    # rear body: rounded cowl over the rear wheel, side skirts, tail
    A.ball((0, 0.24, 0.37), (0.19, 0.33, 0.15), RED, 'body', u=16, v=10)
    A.box((0, 0.20, 0.285), (0.34, 0.50, 0.13), RED, 'body', bev=0.05, seg=2)
    A.ball((0, 0.50, 0.40), (0.13, 0.085, 0.085), RED, 'body', u=12, v=8)
    for sg in (1, -1):
        rod((sg * 0.186, -0.02, 0.33), (sg * 0.172, 0.50, 0.37), 0.006, CHR, 'body')   # chrome side trim
        rod((sg * 0.152, -0.39, 0.168), (sg * 0.152, 0.02, 0.168), 0.006, CHR, 'body')  # floorboard edge trim
    A.box((0, 0.38, 0.25), (0.12, 0.2, 0.08), DARK, 'body', bev=0.02)                 # engine
    rod((-0.12, 0.26, 0.19), (-0.12, 0.52, 0.23), 0.026, '#8B8D92', 'body', seg=10)  # exhaust
    A.cyl((-0.12, 0.535, 0.232), 0.016, 0.03, DARK, 'body', axis=(0, 1, 0.15), seg=8)
    # seat with piping seam, chrome grab rail
    A.box((0, 0.12, T['hip_z'] - 0.06), (0.30, 0.48, 0.07), DARK, 'body', bev=0.03, seg=2)
    A.box((0, 0.12, T['hip_z'] - 0.077), (0.306, 0.486, 0.008), '#57545A', 'body', bev=0)
    for sg in (1, -1):
        rod((sg * 0.135, 0.30, 0.49), (sg * 0.125, 0.47, 0.50), 0.011, CHR, 'body')
    rod((0.125, 0.47, 0.50), (-0.125, 0.47, 0.50), 0.011, CHR, 'body')
    # tail: glowing lamp, amber indicators, number plate
    A.mat('TailGlow', ('#E0301E', 0.7)); A.box((0, 0.578, 0.425), (0.16, 0.03, 0.05), '#E23A2E', 'body', bev=0.012)
    A.mat('IndicatorGlow', ('#F09A2A', 0.35))
    for sg in (1, -1):
        A.ball((sg * 0.105, 0.565, 0.40), (0.022, 0.016, 0.016), AMB, 'body', u=6, v=4)
    A.mat(); A.box((0, 0.582, 0.335), (0.14, 0.01, 0.07), '#ECE6D2', 'body', bev=0)
    # floorboard + ribbed rubber mat
    A.box((0, -0.18, T['deck_z'] - 0.03), (0.30, 0.42, 0.06), DARK, 'body', bev=0.02)
    for i in range(6):
        A.box((0, -0.355 + i * 0.066, T['deck_z'] + 0.0015), (0.24, 0.02, 0.006), '#47464A', 'body', bev=0)
    # leg shield (inner) + curved front apron, chrome badge strip
    tilt = Quaternion(X_, R(-12))
    A.box((0, -0.385, 0.44), (0.40, 0.06, 0.54), '#3A393D', 'body', bev=0.03, seg=2, rot=tilt)
    A.ball((0, -0.43, 0.43), (0.21, 0.075, 0.30), RED, 'body', rot=tilt, u=16, v=10)
    A.box((0, -0.488, 0.47), (0.05, 0.02, 0.17), CHR, 'body', bev=0.008, rot=tilt)
    A.box((0, -0.49, 0.30), (0.09, 0.02, 0.05), '#26252A', 'body', bev=0.01, rot=tilt)   # horn grille
    # front: mudguard shell, fork, column
    arc((0, yF, SC_R), SC_R + 0.012, SC_R + 0.032, 0.11, -40, 75, RED, 'steer')
    A.cap((0, yF, SC_R), (0, -0.44, 0.24), 0.02, GREY, 'steer')                    # fork
    A.cap((0, -0.44, 0.24), (0, -0.37, T['grip_z']), 0.03, GREY, 'steer')           # column
    # handlebar cowl with headlight, speedo, indicators
    A.ball((0, -0.36, T['grip_z'] + 0.03), (0.13, 0.09, 0.06), RED, 'steer', u=14, v=8)
    A.cyl((0, -0.437, T['grip_z'] + 0.03), 0.064, 0.02, CHR, 'steer', axis=(0, 1, 0), seg=14)
    A.mat('HeadlightGlow', ('#FFF1D2', 0.9))
    A.ball((0, -0.448, T['grip_z'] + 0.03), (0.055, 0.022, 0.04), '#FFF6E2', 'steer', u=12, v=6)
    A.mat('IndicatorGlow')
    for sg in (1, -1):
        A.ball((sg * 0.125, -0.41, T['grip_z'] + 0.03), (0.024, 0.018, 0.016), AMB, 'steer', u=6, v=4)
    A.mat(); A.cyl((0, -0.32, T['grip_z'] + 0.087), 0.032, 0.012, '#1C1C1F', 'steer', axis=Z_, seg=12)   # speedo
    # handlebar: bar, grips (same place), bar ends, levers, chrome mirrors
    A.cyl((0, -T['grip_s'], T['grip_z']), 0.018, 0.56, DARK, 'steer', axis=X_, seg=10)
    for sg in (1, -1):
        A.cyl((sg * 0.25, -T['grip_s'], T['grip_z']), 0.026, 0.08, '#151515', 'steer', axis=X_, seg=10)
        A.cyl((sg * 0.295, -T['grip_s'], T['grip_z']), 0.02, 0.012, CHR, 'steer', axis=X_, seg=8)
        rod((sg * 0.19, -0.33, T['grip_z'] + 0.012), (sg * 0.28, -0.35, T['grip_z'] + 0.004), 0.006, CHR, 'steer')
        rod((sg * 0.18, -0.34, T['grip_z'] + 0.03), (sg * 0.22, -0.33, T['grip_z'] + 0.16), 0.008, CHR, 'steer')
        A.ball((sg * 0.225, -0.335, T['grip_z'] + 0.17), (0.034, 0.012, 0.024), CHR, 'steer', u=10, v=6)
        A.ball((sg * 0.225, -0.322, T['grip_z'] + 0.17), (0.029, 0.004, 0.019), '#5E6A75', 'steer', u=8, v=4)   # mirror glass
    rig = Rig('scooter_rig', [('body', None, (0, 0, 0.30), (0, 0.3, 0.30)),
                              ('steer', 'body', (0, -0.44, 0.24), (0, -0.37, RIDE_T['grip_z'])),
                              ('wheel_F', 'steer', (0, yF, SC_R), (0, yF, SC_R + 0.1)),
                              ('wheel_R', 'body', (0, yR, SC_R), (0, yR, SC_R + 0.1))])
    return A, rig


def wheels_spin(rig, names, body_bob=0.0, shudder=0.0):
    def pose(u):
        q = Quaternion(X_, -2 * math.pi * u)       # rolling forward (-Y): top of the wheel moves forward
        D = {'body': Quaternion(X_, R(0.3 * shudder * math.sin(2 * math.pi * 6 * u)))}
        for n in names:
            D[n] = q
        if 'steer' in rig.order:
            D['steer'] = D['body']
        return D, Vector((0, 0, body_bob * math.sin(2 * math.pi * 2 * u) + shudder * 0.004 * math.sin(2 * math.pi * 8 * u)))
    return pose


def auto():
    A = Asset('auto'); BLK, YEL, YEL_D, GREY, GLASS, SEAT, TYRE = '#26262A', '#F2C233', '#D9A621', '#9C9A96', '#BFD8DC', '#5B3A2C', '#202023'
    r = 0.19; yF, yR, xR = -0.78, 0.55, 0.50
    for (x, y), b in (((0, yF), 'wheel_F'), ((xR, yR), 'wheel_RL'), ((-xR, yR), 'wheel_RR')):
        A.cyl((x, y, r), r, 0.13, TYRE, b, axis=X_, seg=20, bev=0.03)
        A.cyl((x, y, r), 0.1, 0.14, GREY, b, axis=X_, seg=12)
        A.box((x, y, r), (0.145, 0.03, 0.15), '#7A7874', b, bev=0.005)
    A.box((0, 0.35, 0.52), (1.12, 0.95, 0.52), BLK, 'body', bev=0.10, seg=3)       # rear tub
    A.box((0, -0.45, 0.48), (0.62, 0.75, 0.42), BLK, 'body', bev=0.12, seg=3)      # driver cabin floor + nose
    A.box((0, -0.80, 0.62), (0.50, 0.14, 0.50), BLK, 'body', bev=0.08, seg=3, rot=Quaternion(X_, R(-10)))   # nose
    A.box((0, yF, r + 0.2), (0.2, 0.32, 0.07), BLK, 'body', bev=0.03)              # front mudguard
    A.ball((0, -0.89, 0.72), (0.07, 0.03, 0.06), '#F6EFD8', 'body', u=12, v=8)      # headlight
    A.box((0, -0.84, 1.10), (0.88, 0.05, 0.42), GLASS, 'body', bev=0.02, rot=Quaternion(X_, R(-14)))  # windscreen
    A.box((0, -0.86, 0.885), (0.92, 0.07, 0.05), BLK, 'body', bev=0.02)
    for sg in (1, -1):
        A.cap((sg * 0.47, -0.82, 0.72), (sg * 0.47, -0.72, 1.36), 0.025, GREY, 'body', u=8)
        A.cap((sg * 0.55, 0.80, 0.70), (sg * 0.55, 0.80, 1.36), 0.025, GREY, 'body', u=8)
        A.box((sg * 0.56, 0.35, 0.62), (0.02, 0.9, 0.06), YEL, 'body', bev=0.008)    # side stripe
    A.box((0, 0.02, 1.42), (1.18, 1.75, 0.10), YEL, 'body', bev=0.05, seg=3)        # canopy roof
    A.box((0, 0.82, 1.07), (1.14, 0.12, 0.66), YEL_D, 'body', bev=0.05, seg=3)      # canopy back
    A.box((0, 0.84, 1.10), (0.5, 0.03, 0.18), '#3A3A3E', 'body', bev=0.01)          # back window
    A.box((0, 0.42, 0.84), (1.0, 0.55, 0.10), SEAT, 'body', bev=0.04, seg=3)        # passenger bench
    A.box((0, 0.66, 1.06), (1.0, 0.12, 0.36), SEAT, 'body', bev=0.04, seg=3)
    A.box((0, -0.30, 0.86), (0.36, 0.30, 0.08), SEAT, 'body', bev=0.03)             # driver seat
    A.cyl((0, -0.68, 1.00), 0.02, 0.7, '#151515', 'body', axis=X_, seg=8)           # handlebar
    A.box((0, 0.88, 0.45), (0.6, 0.04, 0.09), '#D8D2C4', 'body', bev=0.01)          # number plate
    for sg in (1, -1):
        A.box((sg * 0.42, 0.85, 0.6), (0.1, 0.03, 0.06), '#E0603A', 'body', bev=0.01)
    rig = Rig('auto_rig', [('body', None, (0, 0, 0.5), (0, 0.4, 0.5)),
                           ('wheel_F', 'body', (0, yF, r), (0, yF, r + 0.1)),
                           ('wheel_RL', 'body', (xR, yR, r), (xR, yR, r + 0.1)),
                           ('wheel_RR', 'body', (-xR, yR, r), (-xR, yR, r + 0.1))])
    return A, rig, r


# ================================================================ DOG (indie street dog)
DJ, DPAW, DUP, DLO = 0.30, 0.035, 0.13, 0.135        # leg joint z, paw centre z, bone lengths
DLEGS = {'fl_L': (0.06, -0.13), 'fl_R': (-0.06, -0.13), 'hl_L': (0.062, 0.14), 'hl_R': (-0.062, 0.14)}


def dog():
    A = Asset('dog'); FAWN, FAWN_D, CRM, INK = '#C98B4F', '#B07440', '#EFD9B4', '#2A211C'
    A.ball((0, 0, 0.31), (0.10, 0.21, 0.10), FAWN, 'body', u=18, v=12)
    A.ball((0, -0.03, 0.27), (0.075, 0.16, 0.06), CRM, 'body')                     # belly
    A.ball((0, -0.15, 0.33), (0.085, 0.08, 0.09), FAWN, 'body')                     # chest
    A.ball((0, -0.20, 0.31), (0.05, 0.04, 0.07), CRM, 'body')                       # chest blaze
    A.cap((0, -0.15, 0.35), (0, -0.23, 0.44), 0.06, FAWN, 'neck', r1=0.055)
    A.ball((0, -0.25, 0.46), (0.085, 0.09, 0.08), FAWN, 'head', u=18, v=12)
    A.ball((0, -0.33, 0.44), (0.045, 0.065, 0.04), CRM, 'head')
    A.ball((0, -0.395, 0.455), (0.019, 0.016, 0.015), INK, 'head', u=10, v=8)
    A.box((0, -0.36, 0.418), (0.03, 0.03, 0.006), '#7A4A3A', 'head', bev=0.002)
    for sg in (1, -1):
        A.ball((sg * 0.04, -0.318, 0.49), (0.014, 0.01, 0.016), INK, 'head', u=10, v=8)
        A.ball((sg * 0.036, -0.326, 0.495), (0.004, 0.003, 0.004), '#FFFFFF', 'head', u=6, v=4)
        A.cone((sg * 0.05, -0.23, 0.51), (sg * 0.07, -0.235, 0.59), 0.032, FAWN_D, 'head')
    for n, (x, y) in DLEGS.items():
        up, lo = n + '_up', n + '_lo'
        A.cap((x, y, DJ + 0.02), (x, y, DJ - DUP), 0.046 if n[0] == 'h' else 0.04, FAWN, up, r1=0.035)
        A.cap((x, y, DJ - DUP), (x, y, DPAW), 0.032, FAWN, lo, r1=0.028)
        A.ball((x, y - 0.012, DPAW - 0.004), (0.03, 0.038, 0.026), CRM, lo, u=10, v=8)
    A.cap((0, 0.19, 0.35), (0, 0.24, 0.44), 0.024, FAWN, 'tail1', r1=0.022)
    A.cap((0, 0.24, 0.44), (0, 0.22, 0.51), 0.022, FAWN, 'tail2', r1=0.02)
    A.cap((0, 0.22, 0.51), (0, 0.16, 0.53), 0.02, CRM, 'tail3', r1=0.016)
    bones = [('body', None, (0, 0.05, 0.31), (0, -0.12, 0.31)), ('neck', 'body', (0, -0.15, 0.35), (0, -0.23, 0.44)),
             ('head', 'neck', (0, -0.23, 0.44), (0, -0.36, 0.46)),
             ('tail1', 'body', (0, 0.19, 0.35), (0, 0.24, 0.44)), ('tail2', 'tail1', (0, 0.24, 0.44), (0, 0.22, 0.51)),
             ('tail3', 'tail2', (0, 0.22, 0.51), (0, 0.16, 0.53))]
    for n, (x, y) in DLEGS.items():
        bones += [(n + '_up', 'body', (x, y, DJ), (x, y, DJ - DUP)), (n + '_lo', n + '_up', (x, y, DJ - DUP), (x, y, DPAW))]
    return A, Rig('dog_rig', bones)


class Dog:
    def __init__(s, rig):
        s.r = rig

    def legs(s, D, off, T):
        P, _ = s.r.fk(D, off)
        for n, tgt in T.items():
            a1, a2 = ik2(P[n + '_up'], tgt, DUP, DLO, +1 if n[0] == 'f' else -1)
            D[n + '_up'], D[n + '_lo'] = pitch(a1), pitch(a2)

    def rest(s):
        return {n: Vector((x, y, DPAW)) for n, (x, y) in DLEGS.items()}

    def tail(s, D, sw, up=0.0):
        b = D.get('body', Quaternion())
        D['tail1'] = b @ yaw(sw) @ pitch(-up); D['tail2'] = b @ yaw(sw * 1.5) @ pitch(-up); D['tail3'] = b @ yaw(sw * 2)

    def walk(s, frames, v, beta=0.6, lift=0.045):
        T = frames / BASE; D_ = v * beta * T
        ph = {'hl_L': 0.0, 'fl_L': 0.25, 'hl_R': 0.5, 'fl_R': 0.75}

        def pose(u):
            tg = {}
            for n, (x, y) in DLEGS.items():
                sf, lz, w = gait_foot((u + 1 - ph[n]) % 1.0, beta, D_, v, T, lift)
                tg[n] = Vector((x, y - sf, DPAW + lz))
            D = {'body': Quaternion()}      # no body yaw: it would swing the planted paws sideways
            hz = -0.03 + 0.005 * math.cos(4 * math.pi * u)      # legs stay bent (reach < 0.96): no clamp, paws exact
            for _ in range(3):
                off = Vector((0, 0, hz)); P, _ = s.r.fk(D, off); worst = 0.0
                for n, t in tg.items():
                    J = P[n + '_up']; d = t - J; L = 0.985 * (DUP + DLO)
                    if d.length > L:
                        worst = min(worst, t.z + math.sqrt(max(L * L - d.x ** 2 - d.y ** 2, 0)) - J.z)
                hz += worst
            off = Vector((0, 0, hz))
            D['neck'] = D['body'] @ pitch(-3 * math.cos(4 * math.pi * u)); D['head'] = D['neck'] @ yaw(-2 * math.sin(2 * math.pi * u))
            s.legs(D, off, tg); s.tail(D, 12 * math.sin(2 * math.pi * u))
            return D, off
        return pose, T

    def idle(s):
        def pose(u):
            a = 2 * math.pi * u; br = math.sin(3 * a)
            D = {'body': pitch(0.8 * br)}
            D['neck'] = D['body'] @ yaw(14 * math.sin(a)) @ pitch(3 * math.sin(2 * a))
            D['head'] = D['neck'] @ Quaternion(Y_, R(6 * math.sin(a + 1)))
            off = Vector((0, 0, -0.006 + 0.002 * br))
            s.legs(D, off, s.rest()); s.tail(D, 10 * math.sin(2 * a), 0)
            return D, off
        return pose

    def wag(s, n=5):
        def pose(u):
            D = {'body': yaw(2 * math.sin(2 * math.pi * n * u))}
            D['neck'] = D['body'] @ pitch(-4); D['head'] = D['neck'] @ Quaternion(Y_, R(4 * math.sin(2 * math.pi * u)))
            off = Vector((0, 0, -0.008))
            s.legs(D, off, s.rest()); s.tail(D, 32 * math.sin(2 * math.pi * n * u), 6)
            return D, off
        return pose

    def sit(s):
        """Sitting: chest up, hind legs folded under, tail on the ground, head looking around."""
        def pose(u):
            a = 2 * math.pi * u; br = math.sin(3 * a)
            D = {'body': pitch(28 + 0.6 * br)}
            D['neck'] = D['body'] @ pitch(-22) @ yaw(16 * math.sin(a))
            D['head'] = D['neck'] @ pitch(-6) @ Quaternion(Y_, R(8 * math.sin(a + 1.3)))
            off = Vector((0, 0, -0.10))
            tg = {n: Vector((x, (-0.12 if n[0] == 'f' else 0.06), DPAW)) for n, (x, y) in DLEGS.items()}
            s.legs(D, off, tg)
            b = D['body']; sw = 8 * math.sin(2 * a)
            D['tail1'] = b @ pitch(-75) @ yaw(sw); D['tail2'] = b @ pitch(-95) @ yaw(sw * 1.5); D['tail3'] = b @ pitch(-100) @ yaw(sw * 2)
            return D, off
        return pose

    def happy(s):
        """Being petted: head pushes up into the hand, eyes to the hero, whole-body wiggle, fast wag, little front hops."""
        def pose(u):
            a = 2 * math.pi * u
            hop = 0.02 * max(0, math.sin(4 * a))
            D = {'body': yaw(5 * math.sin(8 * a)) @ pitch(3 + 2 * math.sin(4 * a))}
            D['neck'] = D['body'] @ pitch(-14 - 4 * math.sin(4 * a)); D['head'] = D['neck'] @ Quaternion(Y_, R(14 * math.sin(a))) @ pitch(-8)
            off = Vector((0, 0, -0.01 + hop * 0.3))
            tg = s.rest()
            for n in ('fl_L', 'fl_R'):
                tg[n] = tg[n] + Vector((0, 0, hop * (1 if n == 'fl_L' else 0.6)))
            s.legs(D, off, tg); s.tail(D, 40 * math.sin(2 * math.pi * 8 * u), 10)
            return D, off
        return pose


# ================================================================ BIRDS (pigeon, myna, crow)
BIRDS = {
    'pigeon': dict(L=1.0, body='#8E95A3', head='#6F7685', neck='#5E8C7C', wing='#A7ADB8', bar='#4E5260', tail='#565B68', beak='#3A3638', leg='#D0706A'),
    'myna':   dict(L=0.85, body='#6B4A33', head='#1F1B19', neck='#1F1B19', wing='#5A3D2A', bar='#F4F1EA', tail='#2A2320', beak='#F2B632', leg='#E3B23C', eye='#F2B632'),
    'crow':   dict(L=1.15, body='#2A2A2E', head='#1C1C20', neck='#6E6E74', wing='#232327', bar='#2E2E34', tail='#1C1C20', beak='#1A1A1C', leg='#2A2A2C'),
}


def bird(kind):
    p = BIRDS[kind]; k = p['L']; A = Asset(kind)
    v = lambda x, y, z: (x * k, y * k, z * k)
    A.ball(v(0, 0.01, 0.13), (0.065 * k, 0.11 * k, 0.07 * k), p['body'], 'body', rot=Quaternion(X_, R(-12)))
    A.ball(v(0, -0.06, 0.15), (0.055 * k, 0.05 * k, 0.06 * k), p['neck'], 'body')
    A.ball(v(0, -0.085, 0.205), 0.045 * k, p['head'], 'head')
    A.cone(v(0, -0.115, 0.205), v(0, -0.16 if kind != 'crow' else -0.175, 0.198), 0.014 * k * (1.4 if kind == 'crow' else 1), p['beak'], 'head', seg=8)
    for sg in (1, -1):
        if 'eye' in p:
            A.ball(v(sg * 0.03, -0.105, 0.215), 0.012 * k, p['eye'], 'head', u=8, v=6)
        A.ball(v(sg * 0.033, -0.108, 0.217), 0.008 * k, '#0E0E10', 'head', u=8, v=6)
        A.cap(v(sg * 0.02, 0.0, 0.08), v(sg * 0.022, -0.005, 0.012), 0.006 * k, p['leg'], 'body', u=6)
        A.box(v(sg * 0.022, -0.015, 0.006), (0.016 * k, 0.04 * k, 0.008 * k), p['leg'], 'body', bev=0.002)
        w = 'wing_' + ('L' if sg > 0 else 'R')
        A.ball(v(sg * 0.062, 0.05, 0.145), (0.012 * k, 0.085 * k, 0.045 * k), p['wing'], w, rot=Quaternion(X_, R(-8)))
        A.ball(v(sg * 0.066, 0.10, 0.14), (0.008 * k, 0.03 * k, 0.03 * k), p['bar'], w, u=8, v=6)
    A.box(v(0, 0.135, 0.12), (0.06 * k, 0.09 * k, 0.012 * k), p['tail'], 'tail', bev=0.004, rot=Quaternion(X_, R(16)))
    bones = [('body', None, v(0, 0, 0.12), v(0, -0.08, 0.12)), ('head', 'body', v(0, -0.06, 0.17), v(0, -0.09, 0.24)),
             ('wing_L', 'body', v(0.06, -0.03, 0.15), v(0.06, 0.12, 0.15)), ('wing_R', 'body', v(-0.06, -0.03, 0.15), v(-0.06, 0.12, 0.15)),
             ('tail', 'body', v(0, 0.09, 0.13), v(0, 0.18, 0.11))]
    return A, Rig(kind + '_rig', bones), k


class Bird:
    def __init__(s, rig, k):
        s.r, s.k = rig, k

    def wings(s, D, spread, flap):
        b = D['body']
        D['wing_L'] = b @ Quaternion(Y_, R(-flap)) @ yaw(-spread)
        D['wing_R'] = b @ Quaternion(Y_, R(flap)) @ yaw(spread)

    def peck(s):
        def pose(u):
            pk = sum(max(0, math.sin(math.pi * (u - c) / 0.08)) * (abs(u - c) < 0.08) for c in (0.35, 0.47, 0.75))
            look = 30 * math.sin(2 * math.pi * u) * (1 - ss(0.25, 0.3, u) + ss(0.55, 0.6, u)) * (1 - ss(0.68, 0.72, u))
            D = {'body': pitch(-28 * pk)}
            D['head'] = D['body'] @ pitch(-25 * pk) @ yaw(look)
            D['tail'] = D['body'] @ pitch(10 * pk)
            s.wings(D, 0, 0)
            return D, Vector((0, 0, -0.01 * pk * s.k))
        return pose

    def takeoff(s, up=0.6, fwd=0.5):
        def pose(u):
            cr = ss(0, 0.15, u) * (1 - ss(0.15, 0.25, u))
            t = ss(0.2, 1.0, u)
            fl = math.sin(2 * math.pi * 3.5 * max(0, u - 0.12))
            sp = 88 * ss(0.08, 0.22, u)
            D = {'body': pitch(-10 * cr + 18 * ss(0.2, 0.5, u) * (1 - 0.5 * ss(0.6, 1, u)))}
            D['head'] = D['body'] @ pitch(-10 * ss(0.2, 0.5, u)); D['tail'] = D['body'] @ pitch(-12 * ss(0.2, 0.5, u))
            s.wings(D, sp, 55 * fl * ss(0.1, 0.25, u))
            return D, Vector((0, -fwd * t * t, -0.012 * cr * s.k + up * (t ** 1.4)))
        return pose

    def fly(s):
        def pose(u):
            fl = math.sin(2 * math.pi * u)
            D = {'body': pitch(8 - 3 * fl)}
            D['head'] = D['body'] @ pitch(-8); D['tail'] = D['body'] @ pitch(-6)
            s.wings(D, 88, 55 * fl)
            return D, Vector((0, 0, 0.012 * s.k * math.cos(2 * math.pi * u)))
        return pose


# ================================================================ CAT asleep on a wall
def cat():
    A = Asset('cat'); GIN, GIN_D, CRM, PINK, INK = '#E08A3C', '#B8652A', '#F3DDBB', '#E39A94', '#3A2A22'
    A.ball((0, 0.02, 0.085), (0.13, 0.19, 0.088), GIN, 'belly', u=18, v=12)
    for y in (-0.07, 0.0, 0.07, 0.13):           # tabby bands: thin slices of the body shell, slightly proud
        f = math.sqrt(max(0.05, 1 - ((y - 0.02) / 0.19) ** 2)) + 0.012
        A.ball((0, y, 0.085), (0.131 * f, 0.018, 0.089 * f), GIN_D, 'belly', u=18, v=6)
    A.ball((0.035, -0.13, 0.05), (0.06, 0.06, 0.045), CRM, 'body')                  # front paws tucked
    A.ball((-0.03, -0.17, 0.035), (0.045, 0.05, 0.03), CRM, 'body')
    A.ball((0.02, -0.19, 0.095), (0.085, 0.075, 0.07), GIN, 'head', u=18, v=12)
    A.ball((0.02, -0.25, 0.08), (0.04, 0.03, 0.028), CRM, 'head')                   # muzzle
    A.ball((0.02, -0.272, 0.09), (0.009, 0.006, 0.007), PINK, 'head', u=8, v=6)
    for sg in (1, -1):
        A.box((0.02 + sg * 0.033, -0.255, 0.112), (0.03, 0.006, 0.005), INK, 'head', bev=0.002, rot=Quaternion(Y_, sg * R(-12)))  # shut eyes
        e = 'ear_' + ('L' if sg > 0 else 'R')
        A.cone((0.02 + sg * 0.045, -0.18, 0.145), (0.02 + sg * 0.06, -0.19, 0.205), 0.03, GIN, e, seg=8)
        A.cone((0.02 + sg * 0.045, -0.188, 0.148), (0.02 + sg * 0.056, -0.196, 0.19), 0.017, PINK, e, seg=8)
    A.cap((-0.1, 0.13, 0.04), (-0.13, -0.02, 0.03), 0.028, GIN, 'tail1', r1=0.026)
    A.cap((-0.13, -0.02, 0.03), (-0.07, -0.16, 0.025), 0.026, GIN, 'tail2', r1=0.022)
    A.ball((-0.07, -0.16, 0.025), 0.024, GIN_D, 'tail2', u=10, v=8)
    bones = [('body', None, (0, 0.0, 0.08), (0, -0.1, 0.08)), ('belly', 'body', (0, 0.12, 0.085), (0, -0.08, 0.085)),
             ('head', 'body', (0.02, -0.14, 0.08), (0.02, -0.26, 0.09)),
             ('ear_L', 'head', (0.065, -0.18, 0.145), (0.08, -0.19, 0.205)), ('ear_R', 'head', (-0.025, -0.18, 0.145), (-0.04, -0.19, 0.205)),
             ('tail1', 'body', (-0.1, 0.13, 0.04), (-0.13, -0.02, 0.03)), ('tail2', 'tail1', (-0.13, -0.02, 0.03), (-0.07, -0.16, 0.025))]
    return A, Rig('cat_rig', bones)


def cat_sleep():
    def pose(u):
        br = 0.5 - 0.5 * math.cos(2 * math.pi * 2 * u)      # two breaths per loop
        D = {'head': pitch(2.5 * br)}
        return D, Vector(), {'belly': Vector((1 + 0.05 * br, 1, 1 + 0.07 * br))}
    return pose


def cat_twitch():
    def pose(u):
        br = 0.5 - 0.5 * math.cos(2 * math.pi * u)
        e = math.sin(math.pi * ss(0.15, 0.3, u)) * 1.0
        D = {'head': pitch(2.5 * br) @ yaw(4 * math.sin(math.pi * ss(0.5, 0.9, u)))}
        D['ear_L'] = D['head'] @ Quaternion(Y_, R(-25 * e))
        t = math.sin(2 * math.pi * 2 * ss(0.4, 0.95, u))
        D['tail1'] = yaw(3 * t); D['tail2'] = yaw(18 * t)
        return D, Vector(), {'belly': Vector((1 + 0.05 * br, 1, 1 + 0.07 * br))}
    return pose


# ================================================================ export, checks, sheets
def export(objs, path):
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_texcoords=False, export_normals=True,
              export_materials='EXPORT', export_cameras=False, export_lights=False, export_yup=True, export_apply=False,
              export_animations=True, export_animation_mode='NLA_TRACKS', export_skins=True, export_all_influences=False,
              export_force_sampling=False, export_optimize_animation_size=True, export_anim_single_armature=True,
              export_draco_mesh_compression_enable=False, export_def_bones=False, export_frame_range=False,
              export_anim_slide_to_zero=True, export_vertex_color='ACTIVE')
    props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in props})


def play(rig, clip):
    ad = rig.ob.animation_data
    for t in ad.nla_tracks:
        t.mute = True
    act = next(a for c, a, _ in rig.acts if c == clip)
    ad.action = act
    try:
        if ad.action_slot is None and len(act.slots):
            ad.action_slot = act.slots[0]
    except AttributeError:
        pass
    return next(f for c, _, f in rig.acts if c == clip)


def foot_check(rig, clip, v, feet, sole):
    """Evaluated armature: horizontal world speed of each sole point while planted (z < 1 cm, neighbours too)."""
    frames = play(rig, clip); sc = bpy.context.scene
    P = {b: [] for b in feet}
    for f in range(frames):
        sc.frame_set(f)
        for b in feet:
            pb = rig.ob.pose.bones[b]
            P[b].append(np.array(pb.matrix @ (rig.ob.data.bones[b].matrix_local.inverted() @ sole[b])))
    dt, fwd = 1.0 / FPS, np.array((0, -1, 0)); out = {}; allv = []
    for b in feet:
        A = np.array(P[b]); n = len(A)
        Vv = (np.roll(A, -1, 0) - np.roll(A, 1, 0)) / (2 * dt) + v * fwd
        c = A[:, 2] < 0.01; cc = c & np.roll(c, 1) & np.roll(c, -1)
        sp = np.linalg.norm(Vv[cc][:, :2], axis=1)
        out[b] = dict(planted_frames=int(cc.sum()), of=n, max_mps=round(float(sp.max()) if len(sp) else -1, 4),
                      mean_mps=round(float(sp.mean()) if len(sp) else -1, 4), lift_max_m=round(float(A[:, 2].max()), 3))
        allv += sp.tolist()
    out['max_mps'] = round(max(allv), 4) if allv else -1
    out['pass'] = bool(allv) and max(allv) < 0.02
    return out


def glb_summary(path):
    import struct
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n])
    anims = {a['name']: round(max(j['accessors'][s['input']]['max'][0] for s in a['samplers']), 3) for a in j.get('animations', [])}
    tri = sum(j['accessors'][p['indices']]['count'] // 3 for m in j['meshes'] for p in m['primitives'])
    return dict(raw_bytes=len(b), tris=tri, clips=anims, meshes=len(j['meshes']), materials=[m['name'] for m in j.get('materials', [])],
                joints=len(j['skins'][0]['joints']) if j.get('skins') else 0, attrs=sorted(j['meshes'][0]['primitives'][0]['attributes']))


def bbox(ob):
    P = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])
    return dict(min=[round(float(x), 3) for x in P.min(0)], max=[round(float(x), 3) for x in P.max(0)])


def sheet(name, shots, path, px=260, cols=6):
    """shots: (objects to show, [(rig, clip, u)], eye, look, ortho scale)."""
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'
    try:
        sh.color_type = 'VERTEX'
    except TypeError:
        sh.color_type = 'ATTRIBUTE'
    sh.show_shadows = True; sh.show_cavity = False
    sc.render.resolution_x = sc.render.resolution_y = px; sc.render.image_settings.file_format = 'PNG'
    cam = sc.camera
    tiles = []
    for i, (show, poses, eye, look, scale) in enumerate(shots):
        for o in sc.objects:
            if o.type == 'MESH' and o.name != 'ground':
                o.hide_render = o not in show
        for rig, clip, u in poses:
            fr = play(rig, clip); sc.frame_set(int(round(u * fr)))
        cam.location = Vector(eye); cam.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = scale
        f = os.path.join(RAW, '_tile_%s_%02d.png' % (name, i)); sc.render.filepath = f
        bpy.ops.render.render(write_still=True); tiles.append(f)
    rows = (len(tiles) + cols - 1) // cols
    big = np.ones((rows * px, cols * px, 4), np.float32)
    for i, f in enumerate(tiles):
        im = bpy.data.images.load(f); a = np.array(im.pixels[:], np.float32).reshape(px, px, 4); bpy.data.images.remove(im)
        r_, c_ = divmod(i, cols); big[(rows - 1 - r_) * px:(rows - r_) * px, c_ * px:(c_ + 1) * px] = a
        os.remove(f)
    im = bpy.data.images.new('sheet_' + name, cols * px, rows * px, alpha=False)
    im.pixels = big.ravel().tolist(); im.filepath_raw = path; im.file_format = 'JPEG'; im.save()
    print('SHEET', path)


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    sheet_dir = args[0] if args else None
    os.makedirs(RAW, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene; sc.render.fps = FPS; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    rep, made = {}, {}

    def finish(name, rig, ob, extra):
        rig.ob.scale = (KS.get(name, 1.0),) * 3
        rig.stash(); p = os.path.join(RAW, name + '.glb'); export([rig.ob, ob], p)
        bpy.context.view_layer.update()
        rep[name] = dict(glb_summary(p), node_scale=KS.get(name, 1.0), bbox=bbox(ob), clip_frames={c: f for c, _, f in rig.acts}, **extra)
        assert rep[name]['attrs'].count('COLOR_0') == 1 and 'COLOR_1' not in rep[name]['attrs'], rep[name]['attrs']
        made[name] = (rig, ob); print('MADE', name, json.dumps(rep[name]['clips']), rep[name]['tris'])

    # scooter first (the hero's ride pose sits on it)
    A, rig = scooter(); ob = A.build(rig, 0.25)
    rig.action('drive', 30, wheels_spin(rig, ['wheel_F', 'wheel_R']))
    finish('scooter', rig, ob, dict(wheel_radius_m=SC_R, metres_per_drive_loop=round(2 * math.pi * SC_R, 4), ride_layout=RIDE))
    if os.environ.get('ONLY') == 'scooter':      # rebuild the scooter alone (raw hero/dog come from chars2.py)
        print('REPORT', json.dumps({k: (v['tris'], v['raw_bytes'], v['bbox'], v['materials']) for k, v in rep.items()})); return

    A, rig, wr = auto(); ob = A.build(rig, 0.4)
    rig.action('drive', 30, wheels_spin(rig, ['wheel_F', 'wheel_RL', 'wheel_RR'], body_bob=0.006))
    rig.action('idle', 30, wheels_spin(rig, [], shudder=1.0))
    # idle must not spin wheels: wheels_spin with [] leaves them at the body's rotation
    finish('auto', rig, ob, dict(wheel_radius_m=wr, metres_per_drive_loop=round(2 * math.pi * wr, 4)))

    A = hero_mesh(); rig = hero_rig(); ob = A.build(rig, 0.25); H = Hero(rig)
    WALK_F, RUN_F, WALK_V, RUN_V = 18, 18, 1.9, 4.2
    wp, _ = H.gait(WALK_F, WALK_V, 0.50, 0.09, ANK + 0.765, 0.008, 22, 14, 2)   # hip low enough that no stance frame clamps
    rp, _ = H.gait(RUN_F, RUN_V, 0.30, 0.20, ANK + 0.76, 0.035, 45, 75, 10, toe=30)
    rig.action('idle', 120, H.idle()); rig.action('walk', WALK_F, wp, 1); rig.action('run', RUN_F, rp, 1)
    rig.action('ride', 60, H.ride(RIDE)); rig.action('ride_lean_L', 30, H.ride(RIDE, 12)); rig.action('ride_lean_R', 30, H.ride(RIDE, -12))
    rig.action('sit', 120, H.sit()); rig.action('wave', 66, H.wave()); rig.action('pet', 72, H.pet())
    rig.action('jump_up', 9, H.jump_up()); rig.action('fall', 24, H.fall()); rig.action('land', 15, H.land())
    finish('hero', rig, ob, dict(walk_v_mps=WALK_V, run_v_mps=RUN_V, height_m=bbox(ob)['max'][2], seat_z_for_sit=0.45))
    sole = {b: rig.ob.data.bones[b].head_local + Vector((0, -0.045, -ANK)) for b in ('foot_L', 'foot_R')}
    rep['hero']['walk_foot_check'] = foot_check(rig, 'walk', WALK_V, ['foot_L', 'foot_R'], sole)
    rep['hero']['run_foot_check'] = foot_check(rig, 'run', RUN_V, ['foot_L', 'foot_R'], sole)

    A, rig = dog(); ob = A.build(rig, 0.12); Dg = Dog(rig)
    DOG_F, DOG_V = 13, 0.7
    dw, _ = Dg.walk(DOG_F, DOG_V)
    rig.action('idle', 120, Dg.idle()); rig.action('walk', DOG_F, dw, 1); rig.action('wag', 30, Dg.wag(4)); rig.action('happy', 60, Dg.happy()); rig.action('sit', 120, Dg.sit())
    finish('dog', rig, ob, dict(walk_v_mps=round(DOG_V * KS['dog'], 3), walk_v_unscaled_mps=DOG_V))
    paws = [n + '_lo' for n in DLEGS]
    rep['dog']['walk_foot_check'] = foot_check(rig, 'walk', DOG_V, paws, {b: rig.ob.data.bones[b].tail_local + Vector((0, 0, -DPAW)) for b in paws})

    for kind in BIRDS:
        A, rig, k = bird(kind); ob = A.build(rig, 0.06); B = Bird(rig, k)
        rig.action('idle_peck', 60, B.peck()); rig.action('takeoff', 21, B.takeoff()); rig.action('fly', 9, B.fly())
        finish(kind, rig, ob, dict(takeoff_end_offset_m=dict(up=0.6, forward=0.5)))

    A, rig = cat(); ob = A.build(rig, 0.1)
    rig.action('sleep', 96, cat_sleep()); rig.action('twitch', 60, cat_twitch())
    finish('cat', rig, ob, {})

    json.dump(rep, open(os.path.join(RAW, 'report.json'), 'w'), indent=1)
    print('REPORT', json.dumps({k: (v['tris'], v['raw_bytes']) for k, v in rep.items()}))
    print('FOOT', json.dumps(rep['hero']['walk_foot_check']), json.dumps(rep['hero']['run_foot_check']['max_mps']), json.dumps(rep['dog']['walk_foot_check']['max_mps']))

    if sheet_dir:
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
        cam.data.type = 'ORTHO'; cam.data.clip_end = 100
        gp = bpy.data.meshes.new('ground'); gp.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)])
        g = bpy.data.objects.new('ground', gp); sc.collection.objects.link(g)
        gm = bpy.data.materials.new('g'); gm.diffuse_color = (0.8, 0.74, 0.64, 1); gp.materials.append(gm)
        hr, ho = made['hero']; sr, so = made['scooter']
        side, tq = ((6, 0, 1.0), (0, 0, 0.9)), ((-3.6, -4.4, 2.8), (0, 0, 0.85))
        S = []
        for i, ang in enumerate((0, 90, 180, 270)):
            e = Vector((0, -6, 2.0)); e.rotate(Quaternion(Z_, R(ang)))
            S.append(([ho], [(hr, 'idle', 0)], tuple(e), (0, 0, 0.9), 2.1))
        S.append(([ho], [(hr, 'idle', 0)], (-1.2, -4.0, 2.0), (0, 0, 1.55), 0.55))
        for u in (0, 0.25, 0.5, 0.75):
            S.append(([ho], [(hr, 'walk', u)], *side, 2.1))
        for u in (0, 0.33, 0.66):
            S.append(([ho], [(hr, 'run', u)], *side, 2.1))
        for clip, u in (('wave', 0.45), ('sit', 0.2), ('jump_up', 0.45), ('fall', 0.3), ('land', 0.25)):
            S.append(([ho], [(hr, clip, u)], *tq, 2.3))
        S.append(([ho, so], [(hr, 'ride', 0), (sr, 'drive', 0)], *tq, 2.8))
        S.append(([ho, so], [(hr, 'ride', 0), (sr, 'drive', 0)], (6, 0, 1.0), (0, 0, 0.8), 2.8))
        S.append(([ho, so], [(sr, 'drive', 0), (hr, 'ride_lean_L', 0)], (0, -6, 1.2), (0, 0, 0.8), 2.8))
        dr, do = made['dog']
        S.append(([ho, do], [(dr, 'happy', 0.6), (hr, 'pet', 0.5)], (-5.0, -1.4, 2.2), (0, -0.4, 0.6), 2.6))
        S.append(([do], [(dr, 'sit', 0.1)], (-2.4, -3.9, 1.5), (0, -0.89, 0.4), 1.4))
        dr.ob.location = (0, -0.89, 0); dr.ob.rotation_euler = (0, 0, math.pi)     # dog faces the hero, head under the hand
        sheet('hero', S, os.path.join(sheet_dir, 'chars_hero.jpg'))
        dr.ob.location = (0, 0, 0); dr.ob.rotation_euler = (0, 0, 0)
        dside = ((3, 0, 0.35), (0, 0, 0.3))
        S = [([do], [(dr, 'idle', 0)], (-1.6, -2.2, 1.2), (0, -0.05, 0.3), 1.25), ([do], [(dr, 'idle', 0)], (1.8, 1.8, 1.0), (0, 0, 0.3), 1.25),
             ([do], [(dr, 'idle', 0)], (-0.4, -2.5, 0.6), (0, -0.2, 0.56), 0.72)]
        S += [([do], [(dr, 'walk', u)], *dside, 1.25) for u in (0, 0.25, 0.5, 0.75)]
        S += [([do], [(dr, c, u)], (-1.2, 2.2, 1.2), (0, 0, 0.32), 1.25) for c, u in (('wag', 0.12), ('wag', 0.37))]
        S += [([do], [(dr, 'happy', u)], (-2.0, -1.6, 1.0), (0, -0.05, 0.32), 1.25) for u in (0.12, 0.3, 0.62)]
        sheet('dog', S, os.path.join(sheet_dir, 'chars_dog.jpg'))
        S = []
        for kind in BIRDS:
            br_, bo = made[kind]
            S += [([bo], [(br_, 'idle_peck', 0)], (-0.8, -0.9, 0.66), (0, 0, 0.13), 0.56), ([bo], [(br_, 'idle_peck', 0.47)], (1.0, 0, 0.25), (0, 0, 0.12), 0.56),
                  ([bo], [(br_, 'takeoff', 0.66)], (-1.2, -1.2, 1.0), (0, -0.1, 0.25), 1.25), ([bo], [(br_, 'fly', 0.0)], (-1.0, -1.0, 1.4), (0, 0, 0.12), 0.66),
                  ([bo], [(br_, 'fly', 0.66)], (-1.0, -1.0, 1.4), (0, 0, 0.12), 0.66), ([bo], [(br_, 'fly', 0.25)], (0, -2, 0.15), (0, 0, 0.13), 0.66)]
        sheet('birds', S, os.path.join(sheet_dir, 'chars_birds.jpg'))
        cr, co = made['cat']; ar, ao = made['auto']
        S = [([co], [(cr, 'sleep', 0)], (-0.9, -0.9, 0.7), (0, -0.02, 0.07), 0.72), ([co], [(cr, 'sleep', 0.25)], (0.9, -0.6, 0.6), (0, -0.02, 0.07), 0.72),
             ([co], [(cr, 'twitch', 0.22)], (-0.3, -1.2, 0.72), (0, -0.1, 0.08), 0.72), ([co], [(cr, 'sleep', 0)], (0, 0, 2), (0, 0, 0), 0.72),
             ([so], [(sr, 'drive', 0)], (-2.4, -2.4, 1.7), (0, 0, 0.72), 2.4), ([so], [(sr, 'drive', 0.25)], (3, 0, 0.66), (0, 0, 0.72), 2.4),
             ([ao], [(ar, 'idle', 0)], (-4, -4.2, 3), (0, 0, 0.7), 3.5), ([ao], [(ar, 'drive', 0)], (4.5, 2.5, 2.2), (0, 0, 0.7), 3.5),
             ([ao], [(ar, 'drive', 0.25)], (5, 0, 0.8), (0, 0, 0.7), 3.5), ([ao, ho], [(ar, 'idle', 0), (hr, 'idle', 0)], (-5, -4, 2.6), (0, 0, 0.7), 3.9)]
        ho.location.x = 1.6
        sheet('cat_vehicles', S, os.path.join(sheet_dir, 'chars_cat_vehicles.jpg'))
        ho.location.x = 0


main()
