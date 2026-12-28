# Rigged, animated glTF of the hero, the dog and the scooter for the real-time city (rt/).
#   blender -b --factory-startup -P rt/rig_export.py -- hero|dog|scooter|all [sheet.png]
# Writes rt/assets/hero.glb (clips walk, idle, ride), dog.glb (walk, idle, wag), scooter.glb and rt/assets/rig_report.json.
# Conventions: metres, origin at the feet, Y-up, facing +Z in glTF (-Y in Blender), no Draco, one vertex-colour material.
# The ride clip and scooter.glb share one origin: put both at the same transform. Walk clips are in place: move the root at
# report[kind].walk.v_mps (scale the clip's timeScale by actual speed / v_mps) and the planted feet do not slide.
# Models come from elements/hero.py, animals.py, density.py (import only); the pose maths is analytic FK + 2-bone IK baked per frame.
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(CITY, 'elements'), HERE, CITY]
import rt_export as X          # shader_of: material colour estimate (same as the city export)
import people as pp
import hero as H
from hero import make_hero
from animals import make_animal
import density

OUT = os.path.join(HERE, 'assets')
REPORT = os.path.join(OUT, 'rig_report.json')
R = math.radians
Z, FWD = Vector((0, 0, 1)), Vector((0, -1, 0))
H_FPS, D_FPS = 30, 60


def qax(axis, deg):
    return Quaternion(Vector(axis).normalized(), R(deg))


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- mesh prep
def world_meshes(root, skip=()):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = {}
    for o in root.children:
        key = o.name.split('.', 1)[1]
        if o.type not in ('MESH', 'CURVE') or key in skip:
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        mat = (o.data.materials[0] if o.data.materials else None)
        out[key] = (me, mat)
    return out


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def cull_inside(me, ref, keep_attr=None, attr_min=0.4):
    """Delete faces of a shell that sit under another surface (hair shells sunk into the skull) or whose attr is faint."""
    bm = bmesh.new(); bm.from_mesh(ref); bvh = BVHTree.FromBMesh(bm); bm.free()
    bm = bmesh.new(); bm.from_mesh(me)
    lay = bm.verts.layers.float.get(keep_attr) if keep_attr else None
    inside = {}
    for v in bm.verts:
        co, n, i, d = bvh.find_nearest(v.co)
        inside[v] = co is not None and (v.co - co).dot(n) < -0.0005
    dead = [f for f in bm.faces if all(inside[v] for v in f.verts)
            or (lay is not None and sum(v[lay] for v in f.verts) / len(f.verts) < attr_min)]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free()


def decimate(me, target):
    n = tris(me)
    if n <= target:
        return me
    ob = bpy.data.objects.new('tmp_dec', me); bpy.context.scene.collection.objects.link(ob)
    d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = max(target / n, 0.002); d.use_collapse_triangulate = True
    bpy.context.view_layer.update()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return new


def paint(me, mat):
    c = X.shader_of(mat, 0.5)[0] if mat else (0.6, 0.6, 0.6)
    col = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
    col.data.foreach_set('color', [c[0], c[1], c[2], 1.0] * len(me.loops))
    return c


# ---------------------------------------------------------------- weights: inverse distance to the allowed bone segments
def seg_dist(P, a, b):
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def weigh(ob, segs, allowed, power=6, penalty=None, zpen=None):
    """segs: {bone: (head, tail)}; allowed: bone names for this part; penalty: {bone: distance factor};
    zpen: {bone: (z0, z1)}: that bone's distance x1 below z0 rising to x9 at z1 (keeps leg pull out of the belly)."""
    P = np.array([v.co for v in ob.data.vertices])
    names = list(allowed)
    zf = lambda b: 1 + 8 * np.clip((P[:, 2] - zpen[b][0]) / (zpen[b][1] - zpen[b][0]), 0, 1) if zpen and b in zpen else 1.0
    D = np.stack([seg_dist(P, np.array(segs[b][0]), np.array(segs[b][1])) * (penalty or {}).get(b, 1.0) * zf(b) for b in names], 1)
    W = 1.0 / (D + 0.004) ** power
    for b in names:
        ob.vertex_groups.new(name=b) if b not in ob.vertex_groups else None
    if len(names) == 1:
        ob.vertex_groups[names[0]].add(list(range(len(P))), 1.0, 'REPLACE')
        return
    top = np.argsort(-W, axis=1)[:, :2]
    for i in range(len(P)):
        j0, j1 = top[i]
        w0, w1 = W[i, j0], W[i, j1]
        s = w0 + w1
        ob.vertex_groups[names[j0]].add([i], w0 / s, 'REPLACE')
        if w1 / s > 0.01:
            ob.vertex_groups[names[j1]].add([i], w1 / s, 'REPLACE')


def build_mesh(name, parts, budgets, segs, allow_fn, cap):
    """parts {key: (mesh, mat)} -> one joined, painted, weighted object (total tris <= cap)."""
    want = {k: min(tris(me), budgets(k)) for k, (me, m) in parts.items()}
    k_ = min(1.0, cap * 0.985 / max(1, sum(want.values())))
    objs, info = [], {}
    for k, (me, mat) in parts.items():
        me = decimate(me, max(40, int(want[k] * k_)))
        info[k] = tris(me)
        c = paint(me, mat)
        ob = bpy.data.objects.new(name + '_' + k, me); bpy.context.scene.collection.objects.link(ob)
        allowed, pen, *zp = allow_fn(k)
        weigh(ob, segs, allowed, penalty=pen, zpen=zp[0] if zp else None)
        objs.append(ob)
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
        bpy.ops.object.join()
    ob = objs[0]; ob.name = ob.data.name = name
    m = bpy.data.materials.new(name + '_vc'); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'
    nt.links.new(ca.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    ob.data.materials.clear(); ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index', [0] * len(ob.data.polygons))
    ob.data.color_attributes.active_color = ob.data.color_attributes['Col']
    return ob, info


# ---------------------------------------------------------------- armature + baked FK
class Rig:
    def __init__(self, name, bones):
        """bones: list of (name, parent, head, tail, roll_axis)."""
        ad = bpy.data.armatures.new(name)
        self.ob = bpy.data.objects.new(name, ad); bpy.context.scene.collection.objects.link(self.ob)
        bpy.context.view_layer.objects.active = self.ob
        bpy.ops.object.mode_set(mode='EDIT')
        for n, par, h, t, ra in bones:
            eb = ad.edit_bones.new(n); eb.head, eb.tail = Vector(h), Vector(t); eb.align_roll(Vector(ra))
            if par:
                eb.parent = ad.edit_bones[par]
        bpy.ops.object.mode_set(mode='OBJECT')
        self.order = [b[0] for b in bones]
        self.parent = {b[0]: b[1] for b in bones}
        self.rest = {n: ad.bones[n].matrix_local.copy() for n in self.order}
        self.head = {n: Vector(ad.bones[n].head_local) for n in self.order}
        self.tail = {n: Vector(ad.bones[n].tail_local) for n in self.order}
        for pb in self.ob.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        self.prevq = {}

    def segs(self):
        return {n: (tuple(self.head[n]), tuple(self.tail[n])) for n in self.order}

    def skin(self, mesh_ob):
        mesh_ob.parent = self.ob
        md = mesh_ob.modifiers.new('rig', 'ARMATURE'); md.object = self.ob

    def fk(self, rot, root_off):
        """rot {bone: world delta Quaternion} (missing = parent's), root_off: root head offset -> {bone: armature-space pose}."""
        pose, dq = {}, {}
        for n in self.order:
            p = self.parent[n]
            q = rot.get(n, dq.get(p, Quaternion()))
            dq[n] = q
            if p is None:
                h = self.head[n] + root_off
            else:
                h = pose[p] @ (self.rest[p].inverted() @ self.head[n])
            pose[n] = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ self.rest[n].to_quaternion().to_matrix().to_4x4()
        return pose

    def joint(self, rot, root_off, n):     # posed head of bone n
        return self.fk(rot, root_off)[n].translation

    def key(self, pose, frame):
        for n in self.order:
            p = self.parent[n]
            b = self.rest[n].inverted() @ pose[n] if p is None else \
                (self.rest[p].inverted() @ self.rest[n]).inverted() @ pose[p].inverted() @ pose[n]
            loc, q, _ = b.decompose()
            if n in self.prevq and q.dot(self.prevq[n]) < 0:
                q.negate()
            self.prevq[n] = q
            pb = self.ob.pose.bones[n]
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=frame)
            if p is None:
                pb.location = loc
                pb.keyframe_insert('location', frame=frame)

    def action(self, name, frames, pose_fn):
        """pose_fn(u in [0,1)) -> (rot, root_off); keys frames 0..frames (last = first, for a seamless loop)."""
        ad = self.ob.animation_data or self.ob.animation_data_create()
        act = bpy.data.actions.new(name); ad.action = act; self.prevq = {}
        for f in range(frames + 1):
            rot, off = pose_fn((f % frames) / frames)
            self.key(self.fk(rot, off), f)
        act.use_fake_user = True
        return act

    def stash(self, acts):
        ad = self.ob.animation_data
        ad.action = None
        for a in acts:
            tr = ad.nla_tracks.new(); tr.name = a.name.split('.')[0]   # clip name (a second rig in the same run gets 'walk.001')
            st = tr.strips.new(a.name, 0, a)


def herm(p0, p1, m, w):
    """Cubic Hermite from p0 to p1 with the same end tangent m at both ends."""
    return p0 * (2 * w ** 3 - 3 * w ** 2 + 1) + m * (w ** 3 - 2 * w ** 2 + w) + p1 * (-2 * w ** 3 + 3 * w ** 2) + m * (w ** 3 - w ** 2)


def turn(rest_dir, new_dir, pre=Quaternion()):
    """World delta that turns a bone (already turned by pre) from its rest direction to new_dir."""
    return (pre @ rest_dir).rotation_difference(new_dir) @ pre


# ---------------------------------------------------------------- hero
def hero_points(root):
    """Joint positions from the same recipe hero.py / people.py use (body units -> world metres)."""
    M = root.matrix_world
    lean = lambda z: 0.03 * max(0.0, z - 0.5)
    tors = lambda z, l, f=0.0: pp.P(lean(z) + f, l, z)
    w = lambda p: M @ Vector(p)
    st = 0.069
    kz = 0.075 + (0.53 - 0.075) * 0.4945
    J = {}
    J['hipL'], J['hipR'] = w(tors(0.53, 0.056)), w(tors(0.53, -0.056))
    J['kneeL'], J['kneeR'] = w(pp.P(0.030, st - 0.003, kz)), w(pp.P(0.052, -st - 0.004, kz - 0.006))
    J['ankL'], J['ankR'] = w(pp.P(0.030, st + 0.001, 0.075)), w(pp.P(0.012, -st - 0.014, 0.075))
    for sg, s_ in ((1, 'L'), (-1, 'R')):
        S = tors(0.776, sg * H.SH_L)
        if s_ == 'L':   # pocket
            E, W = pp.ik(S, tors(0.548, sg * 0.100, 0.046), pp.UA, pp.FA, pp.P(-1, sg * 0.5, 0))
            hd = pp.P(-0.25, -sg * 0.5, -1).normalized()
        else:
            f, l, u = H.OFF['hang']
            E, W = pp.ik(S, S + pp.P(f, sg * l, u).normalized() * pp.REACH, pp.UA, pp.FA, pp.P(-1, 0, 0))
            hd = (W - E).normalized()
        J['sh' + s_], J['el' + s_], J['wr' + s_], J['hd' + s_] = w(S), w(E), w(W), w(W + hd * 0.10)
    J['pelvis'] = w(tors(0.53, 0)); J['spine'] = w(tors(0.62, 0)); J['chest'] = w(tors(0.70, 0))
    J['neck'] = w(tors(0.80, 0))
    MH = H.CHIN + H.HCB
    J['head'] = w(pp.P(lean(0.95), 0, MH - 0.06 * H.HS)); J['top'] = w(pp.P(lean(0.95), 0, H.HH))
    return J


def foot_points(parts, side, ank):
    """Heel and ball (on the ground) of a shoe sole, from its mesh."""
    me = parts['shoe%s_sole' % side][0]
    P = np.array([v.co for v in me.vertices])
    low = P[P[:, 2] < 0.012]
    a = np.array(ank)
    d = low[:, :2] - a[:2]
    ax = d[np.argmax(np.linalg.norm(d, axis=1))]          # toe: farthest sole point from the ankle in plan
    ax = ax / np.linalg.norm(ax)
    proj = d @ ax
    toe, heel = proj.max(), proj.min()
    ball = Vector((a[0] + ax[0] * (heel + 0.72 * (toe - heel)), a[1] + ax[1] * (heel + 0.72 * (toe - heel)), 0.0))
    hp = Vector((a[0] + ax[0] * heel, a[1] + ax[1] * heel, 0.0))
    return hp, ball, Vector((ax[0], ax[1], 0))


HERO_BUDGET = dict(head=2900, beard=1300, curls=1500, fade=700, scalp=700, fringe=300, eyes=420, brows=320, mouth=220, ears=320,
                   top=2300, tee=800, lapels=550, legs=1500, collar=200, hand_l=380, hand_r=380, shirt_cuffs=140, trouser_ends=150,
                   legskin=100, pocket_square=90, jbuttons=70, watch_case=50, watch_dial=40, watch_strap=50, neck_v=76)
HEADSET = ('head', 'beard', 'curls', 'fade', 'scalp', 'fringe', 'eyes', 'brows', 'mouth', 'ears')


def hero_allow(k):
    L, Rr = ('thigh_L', 'shin_L', 'foot_L'), ('thigh_R', 'shin_R', 'foot_R')
    if k in HEADSET:
        return ('head', 'neck'), {'neck': 1.6}
    if k in ('collar', 'neck_v'):
        return ('neck', 'chest'), None
    if k in ('tee', 'lapels', 'jbuttons', 'pocket_square'):
        return ('hips', 'spine', 'chest'), None
    if k == 'top':
        return ('hips', 'spine', 'chest', 'upper_arm_L', 'upper_arm_R', 'thigh_L', 'thigh_R'), {'thigh_L': 1.7, 'thigh_R': 1.7, 'upper_arm_L': 1.2, 'upper_arm_R': 1.2}
    if k == 'legs':
        return ('hips',) + L[:2] + Rr[:2], None
    if k in ('trouser_ends', 'legskin'):
        return L[1:] + Rr[1:], None
    if k.startswith('shoeL'):
        return L[1:], {'shin_L': 1.5}
    if k.startswith('shoeR'):
        return Rr[1:], {'shin_R': 1.5}
    if k == 'hand_l' or k.startswith('watch'):
        return ('hand_L', 'lower_arm_L'), {'lower_arm_L': 1.3}
    if k == 'hand_r':
        return ('hand_R', 'lower_arm_R'), {'lower_arm_R': 1.3}
    if k == 'shirt_cuffs':
        return ('lower_arm_L', 'lower_arm_R'), None
    return ('hips', 'spine', 'chest', 'upper_arm_L', 'lower_arm_L', 'upper_arm_R', 'lower_arm_R'), {'hips': 1.2}


class HeroAnim:
    def __init__(self, rig, J, feet):
        self.r, self.J, self.feet = rig, J, feet
        hd = rig.head
        self.la = (hd['shin_L'] - hd['thigh_L']).length, (rig.tail['shin_L'] - hd['shin_L']).length
        self.lr = (hd['shin_R'] - hd['thigh_R']).length, (rig.tail['shin_R'] - hd['shin_R']).length
        self.arm_len = (hd['lower_arm_R'] - hd['upper_arm_R']).length, (hd['hand_R'] - hd['lower_arm_R']).length
        d = lambda a, b: (rig.tail[a] - rig.head[a]).normalized() if b is None else (rig.head[b] - rig.head[a]).normalized()
        self.dir = {n: (rig.tail[n] - rig.head[n]).normalized() for n in rig.order}
        m = lambda v: Vector((-v.x, v.y, v.z))
        self.hang = {'upper_arm_R': self.dir['upper_arm_R'], 'lower_arm_R': self.dir['lower_arm_R'],
                     'upper_arm_L': m(self.dir['upper_arm_R']), 'lower_arm_L': m(self.dir['lower_arm_R'])}

    def leg(self, rot, off, s_, ankle, foot_q, pole):
        r = self.r
        J = r.joint(rot, off, 'thigh_' + s_)
        la, lb = self.la if s_ == 'L' else self.lr
        E, W = pp.ik(J, ankle, la, lb, pole)
        pre = rot['hips']
        rot['thigh_' + s_] = turn(self.dir['thigh_' + s_], (E - J).normalized(), pre)
        rot['shin_' + s_] = turn(self.dir['shin_' + s_], (W - E).normalized(), pre)
        rot['foot_' + s_] = foot_q
        return (ankle - W).length

    def arm(self, rot, off, s_, swing, bend, chest_q, side_out=0.0):
        """Hanging arm swung forward by swing deg about the chest's lateral axis, elbow bent forward by bend deg."""
        lat = chest_q @ Vector((1, 0, 0))
        u = qax(lat, -swing) @ qax(chest_q @ FWD, (1 if s_ == 'L' else -1) * side_out) @ (chest_q @ self.hang['upper_arm_' + s_])
        f = qax(lat, -swing - bend) @ (chest_q @ self.hang['lower_arm_' + s_])
        rot['upper_arm_' + s_] = turn(self.dir['upper_arm_' + s_], u, chest_q)
        rot['lower_arm_' + s_] = turn(self.dir['lower_arm_' + s_], f, chest_q)
        rot['hand_' + s_] = rot['lower_arm_' + s_]

    def arm_to(self, rot, off, s_, wrist, pole, chest_q, hand_dir=None):
        S = self.r.joint(rot, off, 'upper_arm_' + s_)
        E, W = pp.ik(S, wrist, self.arm_len[0], self.arm_len[1], pole)
        rot['upper_arm_' + s_] = turn(self.dir['upper_arm_' + s_], (E - S).normalized(), chest_q)
        rot['lower_arm_' + s_] = turn(self.dir['lower_arm_' + s_], (W - E).normalized(), chest_q)
        rot['hand_' + s_] = turn(self.dir['hand_' + s_], hand_dir, chest_q) if hand_dir else rot['lower_arm_' + s_]
        return (wrist - W).length

    # walk: phase u, left heel strike at u = 0; right at 0.5
    STANCE, H1, H2, TS, TO = 0.62, 0.12, 0.42, 16.0, -38.0

    def foot_track(self, s_, u, v, T):
        """(ankle target, foot quaternion, anchor point or None) for one foot in the in-place walk."""
        hp, ball, fdir, A = self.feet[s_]
        lat = 0.095 if s_ == 'L' else -0.095
        tdir = Vector((math.sin(R(7)) * (1 if s_ == 'L' else -1), -1, 0)).normalized()
        yaw = fdir.rotation_difference(tdir)
        side = tdir.cross(Z)
        heel_r, ball_r = yaw @ (hp - A), yaw @ (ball - A)        # foot-flat offsets from the ankle
        A0 = Vector((lat, 0, A.z))
        span = v * T * self.STANCE
        # foot-flat ankle forward position: centred over the stance, a little ahead of the hip
        fwd_at = lambda uu: 0.05 + span / 2 - v * T * uu           # forward coordinate of the planted foot (shifted by the flat offset)
        def pose_at(uu, th):        # th: toe-up degrees; returns ankle, quat with the anchored point on the ground
            q = qax(side, th) @ yaw
            if th >= 0:   # heel pivot (or flat)
                anchor = Vector((lat + heel_r.x, -(fwd_at(uu)) + heel_r.y, 0))
                return anchor - q @ (hp - A), q, anchor
            anchor = Vector((lat + ball_r.x, -(fwd_at(uu)) + ball_r.y, 0))
            return anchor - q @ (ball - A), q, anchor
        S, h1, h2 = self.STANCE, self.H1, self.H2
        if u < S:
            th = self.TS * (1 - ss(0, h1, u)) if u < h1 else (0.0 if u < h2 else self.TO * ss(h2, S, u))
            return pose_at(u, th)
        w = (u - S) / (1 - S)
        a0, q0, _ = pose_at(S, self.TO)
        a1, q1, _ = pose_at(0.0, self.TS)
        a = herm(a0, a1, Vector((0, v * T * (1 - S), 0)), w)     # leaves and lands at ground speed: no skid at toe-off / strike
        a.z += 0.085 * math.sin(math.pi * min(1.0, w * 1.15)) ** 0.7
        th = self.TO + (self.TS - self.TO) * ss(0.0, 0.85, w)
        th = th + 22 * math.sin(math.pi * ss(0, 0.6, w)) if w < 0.6 else th      # toes up early in the swing for clearance
        return a, qax(side, th) @ yaw, None

    def walk(self, frames, v):
        T = frames / H_FPS
        r = self.r
        hip0 = r.head['hips'].z

        def pose(u):
            c = math.cos(2 * math.pi * u)
            hy, cy = -5.0 * c, 5.0 * c
            hips_q = qax(Z, hy) @ qax(FWD, 2.5 * math.sin(2 * math.pi * (u - 0.31)))     # yaw with the forward leg, drop to the swing side
            sway = 0.016 * math.cos(2 * math.pi * (u - 0.31))
            rot = {'hips': hips_q}
            tr = {s_: self.foot_track(s_, (u if s_ == 'L' else (u + 0.5) % 1.0), v, T) for s_ in 'LR'}
            # hip height: nominal bob, lowered wherever a leg would over-reach
            hz = -0.035 + 0.012 * math.cos(4 * math.pi * (u - 0.31))
            for _ in range(3):
                off = Vector((sway, 0, hz))
                worst = 0.0
                for s_ in 'LR':
                    J = r.joint(rot, off, 'thigh_' + s_)
                    la, lb = self.la if s_ == 'L' else self.lr
                    d = tr[s_][0] - J
                    reach = 0.985 * (la + lb)
                    if d.length > reach:
                        dz = (tr[s_][0].z + math.sqrt(max(reach ** 2 - d.x ** 2 - d.y ** 2, 0))) - J.z
                        worst = min(worst, dz)
                hz += worst
            off = Vector((sway, 0, hz))
            spine_q = qax(Z, (hy + cy) / 2) @ qax(Vector((1, 0, 0)), 3)
            chest_q = qax(Z, cy) @ qax(Vector((1, 0, 0)), 4 + 1.0 * math.cos(4 * math.pi * u))
            rot['spine'], rot['chest'] = spine_q, chest_q
            rot['neck'] = qax(Z, -6) @ qax(Vector((1, 0, 0)), 1)
            rot['head'] = qax(Z, -H.HEAD_YAW + 2) @ qax(Vector((1, 0, 0)), -2 - 1.2 * math.cos(4 * math.pi * (u - 0.1)))
            pole = lambda s_: hips_q @ Vector((0, -1, 0.05))
            for s_ in 'LR':
                self.leg(rot, off, s_, tr[s_][0], tr[s_][1], pole(s_))
            for s_, ph in (('R', 0.0), ('L', 0.5)):
                k = math.cos(2 * math.pi * (u - ph - 0.04))
                self.arm(rot, off, s_, 19 * k, 14 + 14 * max(0.0, k), chest_q, side_out=4)
            return rot, off
        return pose

    def idle(self):
        r = self.r
        A = {s_: self.feet[s_][3] for s_ in 'LR'}

        def pose(u):
            a = 2 * math.pi * u
            sway = 0.014 * math.sin(a)                   # weight shift: one slow side-to-side over the loop
            breath = math.sin(2 * a)                     # two breaths per loop
            off = Vector((sway, 0, -0.004 - 0.004 * abs(math.sin(a))))
            hips_q = qax(FWD, 1.6 * math.sin(a)) @ qax(Z, 1.5 * math.sin(a))
            rot = {'hips': hips_q}
            rot['spine'] = qax(FWD, -1.0 * math.sin(a)) @ qax(Vector((1, 0, 0)), 0.6 * breath)
            rot['chest'] = qax(FWD, -1.6 * math.sin(a)) @ qax(Vector((1, 0, 0)), -1.2 * breath)
            rot['neck'] = rot['chest']
            rot['head'] = qax(Z, -7 * math.sin(a + 0.8) - 3) @ qax(FWD, 1.5 * math.sin(a)) @ qax(Vector((1, 0, 0)), 1.5 * breath)
            for s_ in 'LR':
                self.leg(rot, off, s_, A[s_], Quaternion(), hips_q @ Vector((0, -1, 0)))
            ch = rot['chest']
            rot['upper_arm_R'] = rot['lower_arm_R'] = rot['hand_R'] = qax(ch @ Vector((1, 0, 0)), -2.5 * math.sin(a + 1.2)) @ ch
            rot['upper_arm_L'] = rot['lower_arm_L'] = rot['hand_L'] = ch     # hand stays in the pocket
            return rot, off
        return pose

    def ride(self, sc):
        """Seated on the scooter (shared origin), hands on the grips, feet on the floorboard; gentle cruise sway."""
        r = self.r
        self.err = []
        hip_target = Vector((0, -sc['hip_fwd'], sc['hip_z']))

        def pose(u):
            a = 2 * math.pi * u
            breath = math.sin(a)
            hips_q = qax(Vector((1, 0, 0)), 14) @ qax(FWD, 0.8 * math.sin(a))
            off = hip_target - r.head['hips'] + Vector((0, 0, 0.004 * breath))
            rot = {'hips': hips_q}
            rot['spine'] = qax(Vector((1, 0, 0)), 26 + 0.8 * breath) @ qax(FWD, 0.6 * math.sin(a))
            rot['chest'] = qax(Vector((1, 0, 0)), 33 - 1.0 * breath) @ qax(FWD, 0.4 * math.sin(a))
            rot['neck'] = qax(Vector((1, 0, 0)), 14)
            rot['head'] = qax(Z, -H.HEAD_YAW + 4 * math.sin(a + 0.5)) @ qax(Vector((1, 0, 0)), -6)
            for s_, sg in (('L', 1), ('R', -1)):
                ank = Vector((sg * sc['foot_lat'], -sc['foot_fwd'], sc['deck_z'] + self.feet[s_][3].z))
                hp, ball, fdir, A = self.feet[s_]
                q = fdir.rotation_difference(Vector((sg * math.sin(R(10)), -1, 0)).normalized())
                self.err.append(self.leg(rot, off, s_, ank, q, Vector((sg * 0.35, -1, 0.9))))
            ch = rot['chest']
            for s_, sg in (('L', 1), ('R', -1)):
                grip = Vector((sg * sc['grip_lat'], -sc['grip_fwd'], sc['grip_z']))
                wrist = grip + Vector((0, 0.055, 0.03))
                self.err.append(self.arm_to(rot, off, s_, wrist, Vector((sg * 0.8, 0.3, -1.0)), ch, (grip - wrist + Vector((0, -0.02, -0.03))).normalized()))
            return rot, off
        return pose


def build_hero():
    root = make_hero((0, 0, 0), 0, 1.75, 'stand')
    parts = world_meshes(root, skip=('ring',))      # ring: the ground marker under the figure (the page draws its own)
    head_me = parts['head'][0]
    for k in ('fade', 'scalp', 'beard'):
        cull_inside(parts[k][0], head_me, 'dens' if k == 'beard' else None)
    J = hero_points(root)
    feet = {}
    for s_ in 'LR':
        A = J['ank' + s_]
        hp, ball, fdir = foot_points(parts, s_, A)
        feet[s_] = (hp, ball, fdir, A)
    fw = (0, -1, 0)
    bones = [('hips', None, J['pelvis'], J['spine'], fw), ('spine', 'hips', J['spine'], J['chest'], fw),
             ('chest', 'spine', J['chest'], J['neck'], fw), ('neck', 'chest', J['neck'], J['head'], fw),
             ('head', 'neck', J['head'], J['top'], fw)]
    for s_ in 'LR':
        bones += [('upper_arm_' + s_, 'chest', J['sh' + s_], J['el' + s_], fw), ('lower_arm_' + s_, 'upper_arm_' + s_, J['el' + s_], J['wr' + s_], fw),
                  ('hand_' + s_, 'lower_arm_' + s_, J['wr' + s_], J['hd' + s_], fw),
                  ('thigh_' + s_, 'hips', J['hip' + s_], J['knee' + s_], fw), ('shin_' + s_, 'thigh_' + s_, J['knee' + s_], J['ank' + s_], fw),
                  ('foot_' + s_, 'shin_' + s_, J['ank' + s_], feet[s_][1], (0, 0, 1))]
    rig = Rig('hero_rig', bones)
    mesh, info = build_mesh('hero', parts, lambda k: HERO_BUDGET.get(k, 200), rig.segs(), hero_allow, 15000)
    rig.skin(mesh)
    for o in list(root.children_recursive) + [root]:
        bpy.data.objects.remove(o)
    return rig, mesh, feet, info


def scooter_geo():
    """density.scooter in metres, nose turned from +X to -Y (glTF +Z); returns (object, ride sizes)."""
    before = set(bpy.data.objects)
    density.scooter(1.0, '#8FA58B')
    obs = [o for o in bpy.data.objects if o not in before]
    for o in obs:
        paint(o.data, o.data.materials[0] if o.data.materials else None)
    with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs):
        bpy.ops.object.join()
    ob = obs[0]; ob.name = ob.data.name = 'scooter'
    ob.data.transform(Matrix.Rotation(R(-90), 4, 'Z'))
    m = bpy.data.materials.new('scooter_vc'); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'
    nt.links.new(ca.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.55
    ob.data.materials.clear(); ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index', [0] * len(ob.data.polygons))
    # sizes read off density.scooter's boxes (nose +X there = forward here): seat top 0.72 (x -0.72..-0.22), floorboard top 0.26
    # (x -0.45..0.5, |y| <= 0.2), handlebar x 0.56..0.62, z 1.08..1.13, |y| <= 0.33
    sc = dict(hip_fwd=-0.12, hip_z=0.72 + 0.095, deck_z=0.26, foot_fwd=0.22, foot_lat=0.12, grip_fwd=0.59, grip_z=1.105, grip_lat=0.29)
    return ob, sc


# ---------------------------------------------------------------- dog
def dog_points(root):
    s = root.scale.x
    M = root.matrix_world
    w = lambda f, l, u: M @ Vector((l, -f, u))
    fx = lambda sg: 0.03 * sg
    J = {}
    J['hips'], J['spine'], J['chest'] = w(-0.15, 0, 0.405), w(-0.01, 0, 0.395), w(0.14, 0, 0.42)
    J['neck_t'], J['head_t'] = w(0.29, 0, 0.60), w(0.45, 0, 0.67)
    J['tail0'], J['tail1'], J['tail2'] = w(-0.23, 0, 0.46), w(-0.37, 0, 0.57), w(-0.40, 0, 0.74)
    for sg, s_ in ((1, 'L'), (-1, 'R')):
        J['fs' + s_], J['fe' + s_], J['fp' + s_] = w(0.14 + fx(sg), sg * 0.07, 0.31), w(0.152 + fx(sg), sg * 0.07, 0.17), w(0.173 + fx(sg), sg * 0.07, 0.0)
        J['hs' + s_], J['hk' + s_], J['hp' + s_] = w(-0.165 - fx(sg), sg * 0.072, 0.31), w(-0.15 - fx(sg), sg * 0.072, 0.21), w(-0.177 - fx(sg), sg * 0.072, 0.0)
    return J


DOG_BUDGET = dict(body=4200, paws=560, ears=560, tail=420, muzzle=480, bandana=240, collar=200, eye_white=110, eye_pupil=110,
                  eye_glint=60, nose=130, tongue=60, mouth=90, brows=90)
LEGS_D = [p + '_' + s_ for p in ('front_upper', 'front_lower', 'hind_upper', 'hind_lower') for s_ in 'LR']


def dog_allow(k):
    if k in ('ears', 'eye_white', 'eye_pupil', 'eye_glint', 'muzzle', 'nose', 'tongue', 'mouth', 'brows'):
        return ('head',), None
    if k in ('bandana', 'collar'):
        return ('neck', 'chest', 'head'), {'head': 1.5}
    if k == 'tail':
        return ('tail_1', 'tail_2', 'hips'), {'hips': 1.6}
    if k == 'paws':
        return tuple(n for n in LEGS_D if 'lower' in n), None
    return ('hips', 'chest', 'neck', 'head', 'tail_1') + tuple(LEGS_D), dict({'tail_1': 1.4, 'neck': 1.05}, **{n: 1.2 for n in LEGS_D if 'upper' in n}), \
        {n: (0.36, 0.46) for n in LEGS_D}     # belly underside ~0.40 m; legs top out at 0.44 m (size 1.42)


class DogAnim:
    def __init__(self, rig, J):
        self.r, self.J = rig, J
        self.dir = {n: (rig.tail[n] - rig.head[n]).normalized() for n in rig.order}
        self.len = {n: (rig.tail[n] - rig.head[n]).length for n in rig.order}
        self.paw = {n: Vector(rig.tail[n.replace('upper', 'lower')]) for n in rig.order if 'upper' in n}

    def leg(self, rot, off, up, target, pole, parent_q):
        lo = up.replace('upper', 'lower')
        J = self.r.joint(rot, off, up)
        E, W = pp.ik(J, target, self.len[up], self.len[lo], pole)
        rot[up] = turn(self.dir[up], (E - J).normalized(), parent_q)
        rot[lo] = turn(self.dir[lo], (W - E).normalized(), parent_q)
        return (target - W).length

    STANCE = 0.56

    def paw_track(self, up, u, v, T):
        rest = self.paw[up]
        centre = 0.0
        S = self.STANCE
        span = v * T * S
        front = up.startswith('front')
        base_f = (-(rest.y)) - (0.03 if up.endswith('L') else -0.03) * self.r.ob['size'] * (1 if front else -1)
        f_at = lambda uu: base_f + span / 2 - v * T * uu
        if u < S:
            return Vector((rest.x, -f_at(u), 0.0)), True
        w = (u - S) / (1 - S)
        a0, a1 = f_at(S), f_at(0.0)
        m = -v * T * (1 - S)
        f = (2 * w ** 3 - 3 * w ** 2 + 1) * a0 + (w ** 3 - 2 * w ** 2 + w) * m + (-2 * w ** 3 + 3 * w ** 2) * a1 + (w ** 3 - w ** 2) * m
        return Vector((rest.x, -f, 0.075 * math.sin(math.pi * w) ** 0.5)), False

    def walk(self, frames, v):
        T = frames / D_FPS
        r = self.r
        X1 = Vector((1, 0, 0))
        phase = {'front_upper_L': 0.0, 'hind_upper_R': 0.0, 'front_upper_R': 0.5, 'hind_upper_L': 0.5}

        def pose(u):
            a = 2 * math.pi * u
            rot = {}
            tr = {up: self.paw_track(up, (u + ph) % 1.0, v, T) for up, ph in phase.items()}
            hz = -0.012 + 0.008 * math.cos(2 * a + 1.0)
            roll = 2.0 * math.sin(a)
            hips_q = qax(FWD, roll) @ qax(Z, 2.5 * math.sin(a))
            for _ in range(3):
                rot = {'hips': hips_q, 'spine': qax(FWD, -roll) @ qax(Z, -2.0 * math.sin(a)), 'chest': qax(FWD, -roll) @ qax(Z, -2.0 * math.sin(a))}
                off = Vector((0, 0, hz)); worst = 0.0
                for up in phase:
                    J = r.joint(rot, off, up)
                    reach = 0.985 * (self.len[up] + self.len[up.replace('upper', 'lower')])
                    d = tr[up][0] - J
                    if d.length > reach:
                        worst = min(worst, tr[up][0].z + math.sqrt(max(reach ** 2 - d.x ** 2 - d.y ** 2, 0)) - J.z)
                hz += worst
            off = Vector((0, 0, hz))
            rot['neck'] = qax(X1, -2 * math.cos(2 * a)) @ rot['chest']
            rot['head'] = qax(X1, 2.5 * math.cos(2 * a + 0.6)) @ qax(Z, -2.0 * math.sin(a))
            rot['tail_1'] = self.tail_swing(8 * math.sin(a + 1.0), hips_q, 'tail_1')
            rot['tail_2'] = self.tail_swing(12 * math.sin(a + 0.2), rot['tail_1'], 'tail_2')
            for up in phase:
                front = up.startswith('front')
                pole = (rot['chest'] if front else hips_q) @ Vector((0, 1 if front else -1, 0))
                self.leg(rot, off, up, tr[up][0], pole, rot['chest'] if front else hips_q)
            return rot, off
        return pose

    def tail_swing(self, deg, parent_q, n):
        d = parent_q @ self.dir[n]
        axis = Vector((1, 0, 0)).cross(d)
        return qax(axis if axis.length > 1e-6 else Z, deg) @ parent_q

    def still_legs(self, rot, off):
        for up in self.paw:
            front = up.startswith('front')
            pq = rot.get('chest', rot['hips']) if front else rot['hips']
            self.leg(rot, off, up, self.paw[up], pq @ Vector((0, 1 if front else -1, 0)), pq)

    def idle(self):
        X1 = Vector((1, 0, 0))

        def pose(u):
            a = 2 * math.pi * u
            br = math.sin(3 * a)               # three breaths per loop
            off = Vector((0, 0, 0.003 * br))
            rot = {'hips': qax(X1, 0.4 * br), 'chest': qax(X1, -0.8 * br)}
            rot['spine'] = rot['hips']
            rot['neck'] = qax(Z, 6 * math.sin(a)) @ qax(X1, -1.5 * br)
            rot['head'] = qax(Z, 16 * math.sin(a) + 4 * math.sin(2 * a)) @ qax(FWD, 5 * math.sin(a + 0.4))
            rot['tail_1'] = self.tail_swing(6 * math.sin(2 * a), rot['hips'], 'tail_1')
            rot['tail_2'] = self.tail_swing(8 * math.sin(2 * a - 0.7), rot['tail_1'], 'tail_2')
            self.still_legs(rot, off)
            return rot, off
        return pose

    def wag(self, wags):
        X1 = Vector((1, 0, 0))

        def pose(u):
            a = 2 * math.pi * u
            w = 2 * math.pi * wags * u
            br = math.sin(2 * a)
            off = Vector((0, 0, 0.002 * br))
            rot = {'hips': qax(Z, 2.0 * math.sin(w)) @ qax(X1, 0.3 * br), 'chest': qax(X1, -0.6 * br)}
            rot['spine'] = qax(Z, 1.0 * math.sin(w))
            rot['neck'] = qax(X1, -1.0 * br)
            rot['head'] = qax(Z, 5 * math.sin(a)) @ qax(FWD, 7 * math.sin(a))
            rot['tail_1'] = self.tail_swing(28 * math.sin(w), rot['hips'], 'tail_1')
            rot['tail_2'] = self.tail_swing(38 * math.sin(w - 0.9), rot['tail_1'], 'tail_2')
            self.still_legs(rot, off)
            return rot, off
        return pose


def build_dog():
    root = make_animal('dog', (0, 0, 0), 0, 1.75, 'stand')
    parts = world_meshes(root)
    J = dog_points(root)
    fw = (0, -1, 0)
    bones = [('hips', None, J['hips'], J['spine'], (0, 0, 1)), ('spine', 'hips', J['spine'], J['chest'], (0, 0, 1)),
             ('chest', 'spine', J['chest'], J['chest'] + Vector((0, -0.05, 0.05)), (0, 0, 1)),
             ('neck', 'chest', J['chest'], J['neck_t'], (0, 0, 1)), ('head', 'neck', J['neck_t'], J['head_t'], (0, 0, 1)),
             ('tail_1', 'hips', J['tail0'], J['tail1'], fw), ('tail_2', 'tail_1', J['tail1'], J['tail2'], fw)]
    for s_ in 'LR':
        bones += [('front_upper_' + s_, 'chest', J['fs' + s_], J['fe' + s_], fw), ('front_lower_' + s_, 'front_upper_' + s_, J['fe' + s_], J['fp' + s_], fw),
                  ('hind_upper_' + s_, 'hips', J['hs' + s_], J['hk' + s_], fw), ('hind_lower_' + s_, 'hind_upper_' + s_, J['hk' + s_], J['hp' + s_], fw)]
    rig = Rig('dog_rig', bones)
    rig.ob['size'] = root.scale.x
    mesh, info = build_mesh('dog', parts, lambda k: DOG_BUDGET.get(k, 100), rig.segs(), dog_allow, 7600)   # r3: body 2550 -> 4200 tris keeps the belly tuck-up line
    rig.skin(mesh)
    for o in list(root.children_recursive) + [root]:
        bpy.data.objects.remove(o)
    return rig, mesh, info


# ---------------------------------------------------------------- measure + export
def measure_walk(rig, pose_fn, frames, fps, feet_bones, forward=FWD, n=60):
    """60 samples of the baked pose function (FK; matches the evaluated armature to 1 mm, checked 28 Dec)."""
    T = frames / fps
    pos = {b: [] for b in feet_bones}
    hips = []
    for i in range(n):
        P = rig.fk(*pose_fn(i / n))
        for b in feet_bones:
            pos[b].append(np.array(P[b] @ (rig.rest[b].inverted() @ rig.tail[b])))
        hips.append(P[rig.order[0]].translation.z)
    dt = T / n
    fv = np.array(forward)
    per, all_v, strides, ctimes = {}, [], 0.0, 0.0
    for b in feet_bones:
        P = np.array(pos[b])
        V = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) / (2 * dt)
        c = P[:, 2] < 0.02
        per[b] = dict(contact_fraction=round(float(c.mean()), 3), peak_lift_m=round(float(P[:, 2].max()), 3))
        idx = np.nonzero(c)[0]                  # stride = backward travel between contact samples (contiguous, cyclic)
        for i in idx:
            if c[(i + 1) % n]:
                strides += float((P[(i + 1) % n] - P[i]) @ -fv)
                ctimes += dt
        cc = c & np.roll(c, 1) & np.roll(c, -1)  # speed only where both neighbours are planted too
        all_v.append((b, V, cc))
    v = strides / max(ctimes, 1e-9)
    res, res3 = [], []
    for b, V, c in all_v:
        Vw = V[c] + v * fv                       # world velocity of the foot when the root moves forward at v
        sp = np.linalg.norm(Vw[:, :2], axis=1)   # slide = horizontal speed; vertical is the last cm of touch-down / lift-off
        res.extend(sp.tolist()); res3.extend(np.linalg.norm(Vw, axis=1).tolist())
        per[b]['slide_mean_mps'] = round(float(sp.mean()), 4)
    res, res3 = np.array(res), np.array(res3)
    return dict(cycle_s=round(T, 4), v_mps=round(v, 4), slide_std_mps=round(float(res.std()), 4), slide_mean_mps=round(float(res.mean()), 4),
                slide_max_mps=round(float(res.max()), 4), speed3d_std_incl_touchdown_mps=round(float(res3.std()), 4),
                hip_bob_amplitude_m=round(float((max(hips) - min(hips)) / 2), 4), feet=per)


def export(objs, path):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_texcoords=False, export_normals=True,
              export_materials='EXPORT', export_cameras=False, export_lights=False, export_yup=True, export_apply=False,
              export_animations=True, export_animation_mode='NLA_TRACKS', export_skins=True, export_all_influences=False,
              export_force_sampling=True, export_optimize_animation_size=True, export_anim_single_armature=True,
              export_draco_mesh_compression_enable=False, export_def_bones=False, export_frame_range=False, export_anim_slide_to_zero=True)
    props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    if 'export_vertex_color' in props:
        kw['export_vertex_color'] = 'ACTIVE'
    bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in props})
    return os.path.getsize(path)


def glb_summary(path):
    import struct
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    anims = {}
    for a in j.get('animations', []):
        t = max(j['accessors'][s['input']]['max'][0] for s in a['samplers'])
        anims[a['name']] = round(t, 4)
    tri = sum(j['accessors'][p['indices']]['count'] // 3 for m in j['meshes'] for p in m['primitives'])
    return dict(bytes=len(b), tris=tri, clips=anims, materials=len(j.get('materials', [])),
                joints=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']] if j.get('skins') else [],
                attrs=sorted(j['meshes'][0]['primitives'][0]['attributes']))


def main():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['all']
    what, sheet = a[0], (a[1] if len(a) > 1 else None)
    os.makedirs(OUT, exist_ok=True)
    rep = json.load(open(REPORT)) if os.path.exists(REPORT) else {}
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    sc = bpy.context.scene
    made = {}
    sco, sizes = scooter_geo()
    if what in ('scooter', 'all', 'hero'):
        p = os.path.join(OUT, 'scooter.glb')
        export([sco], p)
        rep['scooter'] = dict(glb_summary(p), source='elements/density.py scooter()', ride_sizes=sizes)
    if what in ('hero', 'all'):
        sc.render.fps = H_FPS
        rig, mesh, feet, info = build_hero()
        an = HeroAnim(rig, None, feet)
        WALK_F, IDLE_F, RIDE_F, V = 32, 105, 60, 1.15
        acts = [rig.action('walk', WALK_F, an.walk(WALK_F, V)), rig.action('idle', IDLE_F, an.idle()), rig.action('ride', RIDE_F, an.ride(sizes))]
        m = measure_walk(rig, an.walk(WALK_F, V), WALK_F, H_FPS, ['foot_L', 'foot_R'])
        m['ride_max_ik_error_m'] = round(max(an.err), 4)
        rig.stash(acts)
        p = os.path.join(OUT, 'hero.glb')
        export([rig.ob, mesh], p)
        rep['hero'] = dict(glb_summary(p), walk=m, parts_tris=info, height_m=round(max((mesh.matrix_world @ v.co).z for v in mesh.data.vertices), 3))
        made['hero'] = (rig, mesh, acts)
        print('HERO', json.dumps({k: v for k, v in rep['hero'].items() if k != 'parts_tris'}))
    if what in ('dog', 'all'):
        sc.render.fps = D_FPS
        rig, mesh, info = build_dog()
        an = DogAnim(rig, None)
        WALK_F, IDLE_F, WAG_F, V = 28, 180, 120, 1.2
        acts = [rig.action('walk', WALK_F, an.walk(WALK_F, V)), rig.action('idle', IDLE_F, an.idle()), rig.action('wag', WAG_F, an.wag(5))]
        m = measure_walk(rig, an.walk(WALK_F, V), WALK_F, D_FPS, ['front_lower_L', 'front_lower_R', 'hind_lower_L', 'hind_lower_R'])
        rig.stash(acts)
        p = os.path.join(OUT, 'dog.glb')
        export([rig.ob, mesh], p)
        rep['dog'] = dict(glb_summary(p), walk=m, parts_tris=info)
        made['dog'] = (rig, mesh, acts)
        print('DOG', json.dumps({k: v for k, v in rep['dog'].items() if k != 'parts_tris'}))
    rep['conventions'] = 'metres; origin at the feet (ride: shared with scooter.glb origin); glTF Y-up, faces +Z; walk in place: move root at walk.v_mps'
    json.dump(rep, open(REPORT, 'w'), indent=1)
    if sheet:
        contact_sheet(made, sco, sheet)


# ---------------------------------------------------------------- contact sheet (Workbench, CPU)
def contact_sheet(made, sco, path, px=240):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'STUDIO'
    try:
        sh.color_type = 'VERTEX'
    except TypeError:
        sh.color_type = 'ATTRIBUTE'
    sh.show_shadows, sh.show_cavity = True, True
    sc.display.shading.show_object_outline = True
    sc.render.resolution_x = sc.render.resolution_y = px
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    gp = bpy.data.meshes.new('gp'); gp.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('ground', gp); sc.collection.objects.link(g)
    tmp = os.path.dirname(path)
    tiles = []

    def shot(show, act_for, frame, eye, look, scale, name):
        for o in sc.objects:
            if o.type in ('MESH', 'ARMATURE') and o is not g:
                o.hide_render = o not in show
        for rig, act in act_for:
            rig.ob.animation_data.action = act
        sc.frame_set(int(frame), subframe=frame - int(frame))
        cam.location = Vector(eye)
        cam.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = scale
        f = os.path.join(tmp, 'tile_%s.png' % name)
        sc.render.filepath = f
        bpy.ops.render.render(write_still=True)
        tiles.append(f)

    if 'hero' in made:
        rig, mesh, (walk, idle, ride) = made['hero']
        for i in range(6):
            shot([mesh], [(rig, walk)], 32 * i / 6, (4, 0, 1.0), (0, 0, 0.9), 2.1, 'hw%d' % i)
        for i in range(3):
            shot([mesh], [(rig, idle)], 105 * i / 3, (-2.2, -4, 1.9), (0, 0, 0.95), 2.0, 'hi%d' % i)
        shot([mesh, sco], [(rig, ride)], 0, (-3.0, -3.2, 2.1), (0, -0.1, 0.7), 2.3, 'hr')
        shot([mesh], [(rig, walk)], 0, (-1.2, -4, 1.62), (0, 0, 1.6), 0.45, 'hface')
    if 'dog' in made:
        rig, mesh, (walk, idle, wag) = made['dog']
        shot([mesh], [(rig, wag)], 30, (-2.5, -3.2, 1.6), (0, 0, 0.5), 1.6, 'dwag')
        for i in range(6):
            shot([mesh], [(rig, walk)], 28 * i / 6, (4, 0, 0.6), (0, 0, 0.5), 1.5, 'dw%d' % i)
    arr = []
    for f in tiles:
        im = bpy.data.images.load(f)
        a_ = np.array(im.pixels[:]).reshape(px, px, 4)
        arr.append(a_); bpy.data.images.remove(im)
    cols = 6
    rows = (len(arr) + cols - 1) // cols
    big = np.ones((rows * px, cols * px, 4))
    for i, a_ in enumerate(arr):
        r_, c_ = divmod(i, cols)
        big[(rows - 1 - r_) * px:(rows - r_) * px, c_ * px:(c_ + 1) * px] = a_
    im = bpy.data.images.new('sheet', cols * px, rows * px, alpha=True)
    im.pixels = big.ravel().tolist()
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()
    for f in tiles:
        os.remove(f)
    print('SHEET', path)


if __name__ == '__main__':
    main()
