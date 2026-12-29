# hero.glb + dog.glb rebuilt from CC0 Quaternius bases (see island/assets/chars/CREDITS.md), same conventions as chars.py:
# one skinned mesh, one PaletteMaterial, COLOR_0 = flat albedo x baked AO, metres, glTF Y-up, forward +Z, origin on the ground.
# Clips are re-baked from the packs' own animation (retimed, IK foot-locked, offsets for seat/scooter), see CHARS.md.
#   run:  SCRIPT=chars2.py bash island/chars/run.sh      (writes island/chars/raw/{hero,dog}.glb + contact sheets)
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw'); SRC = os.path.join(HERE, 'cc0_src')
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else RAW
PARITY = os.path.join(os.path.dirname(OUT), 'parity')
UBC = os.path.join(SRC, 'ubc', 'Universal Base Characters[Standard]')
HERO_SRC = os.path.join(UBC, 'Base Characters', 'Godot - UE', 'Superhero_Male_FullBody.gltf')
HAIR_SRC = os.path.join(UBC, 'Hairstyles', 'Rigged to Head Bone', 'glTF (Godot -Unreal)', 'Hair_SimpleParted.gltf')
BEARD_SRC = os.path.join(UBC, 'Hairstyles', 'Rigged to Head Bone', 'glTF (Godot -Unreal)', 'Hair_Beard.gltf')
UAL = os.path.join(SRC, 'ual', 'Universal Animation Library[Standard]', 'Unreal-Godot', 'UAL1_Standard.glb')
DOG_SRC = os.path.join(SRC, 'polypizza_shiba', 'ShibaInu.glb')
FPS = 60
WALK_STRIDE = 0.82   # his steps are 0.31 body-heights vs our clip's 0.38 (phone video of the reference)
WALK_V, RUN_V, DOG_V = 1.4, 2.8, 0.945          # built-for speeds (Hero.tsx CLIP_V uses 1.4 / 2.8 x HS)
HERO_H, DOG_WITHERS = 1.75, 0.55
# scooter ride layout (chars.py RIDE_T x scooter node scale 1.45), Blender coords: forward = -Y
SC = 1.45; SEAT_TOP = 0.54 * SC; HIP_Y = 0.10 * SC; DECK_Z = 0.17 * SC; FOOT_Y = -0.17 * SC; GRIP_Y, GRIP_Z, GRIP_X = -0.30 * SC, 0.76 * SC, 0.25 * SC
REPORT = {}
sc = None


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0], np.float32)


def reset():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS


def imp(p):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p)
    return [o for o in bpy.data.objects if o not in before]


def set_action(ob, act):
    ad = ob.animation_data or ob.animation_data_create(); ad.action = act
    if act is not None and getattr(ad, 'action_slot', 1) is None and len(act.slots):
        ad.action_slot = act.slots[0]


def active(ob, mode='OBJECT'):
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for o in sc.objects:
        o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob
    if mode != 'OBJECT':
        bpy.ops.object.mode_set(mode=mode)


def wpos(arm, bone, tail=False):
    pb = arm.pose.bones[bone]; return arm.matrix_world @ (pb.tail if tail else pb.head)


def to_local_axis(arm, bone, axis_w):
    a = (arm.matrix_world.to_3x3().inverted() @ Vector(axis_w)).normalized()
    return (arm.data.bones[bone].matrix_local.to_3x3().inverted() @ a).normalized()


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- clip baking: NLA base (+ overlay), constraints, visual bake
class Baker:
    def __init__(s, arm):
        s.arm = arm; s.clips = {}; s.tmp = []

    def base(s, act, f0=None, f1=None, L=None):
        ad = s.arm.animation_data or s.arm.animation_data_create(); ad.action = None
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
        a0, a1 = act.frame_range
        f0 = a0 if f0 is None else f0; f1 = a1 if f1 is None else f1
        tr = ad.nla_tracks.new(); st = tr.strips.new('base', 0, act)
        if hasattr(st, 'action_slot') and st.action_slot is None and len(act.slots):
            st.action_slot = act.slots[0]
        st.action_frame_start, st.action_frame_end = f0, f1
        L = int(round(f1 - f0)) if L is None else L
        st.scale = L / (f1 - f0); st.frame_start = 0; st.frame_end = L; st.extrapolation = 'HOLD'
        s.L = L
        return L

    def overlay(s, fn, step=2):
        """fn(t_seconds) -> {bone: (axis_world, deg) or ('loc', vec_world_m)}; added on top (COMBINE)."""
        ad = s.arm.animation_data
        act = bpy.data.actions.new('ovl'); s.tmp.append(act); ad.action = act
        if getattr(ad, 'action_slot', 1) is None and len(act.slots):
            ad.action_slot = act.slots[0]
        for f in range(0, s.L + 1, step):
            for b, v in fn(f / FPS).items():
                pb = s.arm.pose.bones[b]
                for kind, val in (v if isinstance(v, list) else [v]):
                    if kind == 'loc':
                        a = s.arm.matrix_world.to_3x3().inverted() @ Vector(val)
                        pb.location = s.arm.data.bones[b].matrix_local.to_3x3().inverted() @ a
                        pb.keyframe_insert('location', frame=f, group=b)
                    else:
                        pb.rotation_mode = 'QUATERNION'
                        pb.rotation_quaternion = Quaternion(to_local_axis(s.arm, b, kind), math.radians(val))
                        pb.keyframe_insert('rotation_quaternion', frame=f, group=b)
        tmp_act = ad.action; ad.action = None
        tr = ad.nla_tracks.new(); st = tr.strips.new('ovl', 0, tmp_act); st.blend_type = 'COMBINE'
        if hasattr(st, 'action_slot') and st.action_slot is None and len(tmp_act.slots):
            st.action_slot = tmp_act.slots[0]
        st.extrapolation = 'HOLD'
        for pb in s.arm.pose.bones:      # clear the keyed values so they do not linger in the rest pose
            pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)

    def empty(s, keys):
        """keys: list of world positions per frame (len L+1) or one Vector."""
        e = bpy.data.objects.new('tgt', None); sc.collection.objects.link(e); s.tmp.append(e)
        if isinstance(keys, Vector):
            e.location = keys
        else:
            for f, p in enumerate(keys):
                e.location = p; e.keyframe_insert('location', frame=f)
            if e.animation_data and e.animation_data.action:
                s.tmp.append(e.animation_data.action)
        return e

    def ik(s, bone, target, chain, pole=None, pole_angle=-90, influence=None):
        c = s.arm.pose.bones[bone].constraints.new('IK'); c.target = s.empty(target); c.chain_count = chain
        if pole is not None:
            c.pole_target = s.empty(pole); c.pole_angle = math.radians(pole_angle)
        if influence:
            for f, w in influence:
                c.influence = w; c.keyframe_insert('influence', frame=f)
        return c

    def childof(s, bone, M):
        e = bpy.data.objects.new('ctl', None); sc.collection.objects.link(e); s.tmp.append(e); e.matrix_world = M
        c = s.arm.pose.bones[bone].constraints.new('CHILD_OF'); c.target = e; c.inverse_matrix = Matrix.Identity(4)
        bpy.context.view_layer.update()

    def lock_feet(s, bones, V, eps=0.02, full=0.008, by_vel=False, stride=1.0):
        """Foot lock. While the foot (tail of `bone`) is within `full` of its lowest point it is fully planted: held at
        the ground height and moved back at exactly V (in-place clip, the page moves the root). Between full and eps
        the lock fades out by height, so any frame near the ground is either fully planted or clearly lifted."""
        P = {b: [] for b in bones}
        for f in range(s.L + 1):
            sc.frame_set(f)
            for b in bones:
                P[b].append(wpos(s.arm, b, tail=True))
        for b in bones:
            p = P[b]; m = len(p) - 1
            if stride != 1.0:   # shorter steps: squeeze the foot path along y about its mean; IK swings the legs less
                ym = sum(q.y for q in p[:m]) / m; p = [Vector((q.x, ym + stride * (q.y - ym), q.z)) for q in p]
            vy = [(p[(i + 1) % m].y - p[(i - 1) % m].y) * FPS / 2 for i in range(m)]
            # run: the lowest point is in the swing, so stance = the foot travels backward; walk/dog: by height only
            back = [v > 0.3 * V for v in vy] if by_vel else [True] * m
            z0 = min(p[i].z for i in range(m) if back[i]); zf = z0 + full
            st = [back[i] and p[i].z < z0 + eps for i in range(m)]
            tg = [Vector((q.x, q.y, max(q.z, z0 + 0.007))) if by_vel else q.copy() for q in p]   # run swing never brushes the ground
            if not all(st) and any(st):
                start = next(i for i in range(m) if not st[i]); idx = [(start + k) % m for k in range(m)]; k = 0
                while k < m:
                    if not st[idx[k]]:
                        k += 1; continue
                    j = k
                    while j < m and st[idx[j]]:
                        j += 1
                    w = idx[k:j]; pf = idx[k - 1]; k = j   # idx[0] is lifted, so k >= 1
                    low = [q for q, fi in enumerate(w) if p[fi].z < zf + 0.006]
                    if not low:
                        continue
                    q0 = low[0]; A = p[w[q0]]
                    for q, fi in enumerate(w):
                        zo = p[fi].z; wt = 1.0 if q < q0 else 1 - ss(zf + 0.006, z0 + eps, zo)   # touchdown: xy locked before z lands
                        lk = Vector((A.x, A.y + V * (q - q0) / FPS, 0))
                        xy = p[fi].lerp(lk, wt)
                        tg[fi] = Vector((xy.x, xy.y, z0 + max(0.0, zo - zf) * eps / (eps - full)))
                    tg[pf] = Vector((A.x, A.y + V * (-1 - q0) / FPS, p[pf].z))   # last airborne key already over the spot: no slide as it drops
            tg[m] = tg[0].copy()
            s.ik(b, tg, 2 if not b.startswith('paw_') else (3 if b.startswith('paw_F') else 4))

    def lock_run(s, bones, V, lo=-1, hi=5, blend=4):
        """Jog: plant each foot for a short core centred on its lowest back-moving frame c, moving back at exactly V
        (Blender +Y = backward); blend each side keeps z >= z0+6 mm (outside verify's 4 mm band); swing >= z0+7 mm."""
        P = {b: [] for b in bones}
        for f in range(s.L + 1):
            sc.frame_set(f)
            for b in bones:
                P[b].append(wpos(s.arm, b, tail=True))
        for b in bones:
            p = P[b]; m = len(p) - 1
            vy = [(p[(i + 1) % m].y - p[(i - 1) % m].y) * FPS / 2 for i in range(m)]
            back = [i for i in range(m) if vy[i] > 0.3 * V]
            c = min(back, key=lambda i: p[i].z); z0 = p[c].z; A = p[c]
            tg = [Vector((q.x, q.y, max(q.z, z0 + 0.007))) for q in p]
            for d in range(lo - blend, hi + blend + 1):   # core starts 1 frame before c: earlier the leg cannot reach (7 cm miss)
                i = (c + d) % m; lk = Vector((A.x, A.y + V * d / FPS, z0))
                if lo <= d <= hi:
                    tg[i] = lk
                else:
                    w = 1 - ss(0, blend + 1, lo - d if d < lo else d - hi); xy = p[i].lerp(lk, w)
                    tg[i] = Vector((xy.x, xy.y, max(xy.z, z0 + 0.006)))
            tg[m] = tg[0].copy()
            s.ik(b, tg, 2)
            miss = []
            for d in range(lo, hi + 1):
                sc.frame_set((c + d) % m); miss.append(round((wpos(s.arm, b, tail=True) - tg[(c + d) % m]).length, 3))
            REPORT.setdefault('lock_run', {})[b] = dict(c=c, m=m, travel_m=round(V * (hi - lo) / FPS, 3), miss=miss)

    def calm(s, feet=('calf_l', 'calf_r'), half=0.13, arms=('upperarm_l', 'upperarm_r'), deg=7):
        """Relaxed stance over the pack's wide idle: ankles in to x = +-half (IK), arms hang closer (sign UNCHECKED)."""
        P = {b: [] for b in feet}
        for f in range(s.L + 1):
            sc.frame_set(f)
            for b in feet:
                P[b].append(wpos(s.arm, b, tail=True))
        for b in feet:
            sg = 1 if b.endswith('_l') else -1
            REPORT.setdefault('calm_ankle_x', {})[b] = round(P[b][0].x, 3)
            s.ik(b, [Vector((sg * half, q.y, q.z)) for q in P[b]], 2)
        if arms:
            s.overlay(lambda t: {a: ((0, 1, 0), deg if a.endswith('_l') else -deg) for a in arms})

    def bake(s, name, step=1):
        active(s.arm, 'POSE')
        bpy.ops.pose.select_all(action='SELECT')
        bpy.ops.nla.bake(frame_start=0, frame_end=s.L, step=step, only_selected=False, visual_keying=True,
                         clear_constraints=False, clear_parents=False, use_current_action=False, clean_curves=False, bake_types={'POSE'})
        bpy.ops.object.mode_set(mode='OBJECT')
        ad = s.arm.animation_data; act = ad.action; act.name = name; act.use_fake_user = True; ad.action = None
        for pb in s.arm.pose.bones:
            for c in list(pb.constraints):
                pb.constraints.remove(c)
            pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
        for x in s.tmp:
            try:
                (bpy.data.objects if isinstance(x, bpy.types.Object) else bpy.data.actions).remove(x)
            except (ReferenceError, RuntimeError):
                pass
        s.tmp = []; s.clips[name] = act
        print('CLIP', name, s.L, 'frames')


def native_speed(arm, feet, L):
    """In-place gait: median ground speed of the lower foot (= the speed the clip was authored for)."""
    v = []; prev = None
    for f in range(0, L + 1):
        sc.frame_set(f); P = [wpos(arm, b, tail=True) for b in feet]
        if prev:
            i = min(range(len(P)), key=lambda k: P[k].z); v.append(abs(P[i].y - prev[i].y) * FPS)
        prev = P
    v.sort(); return v[len(v) // 2]


# ---------------------------------------------------------------- mesh colour + AO
def palette_material():
    m = bpy.data.materials.get('PaletteMaterial') or bpy.data.materials.new('PaletteMaterial')
    m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    if not any(n.type == 'VERTEX_COLOR' for n in nt.nodes):
        ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Color'; nt.links.new(ca.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.9; bs.inputs['Metallic'].default_value = 0.0
    return m


def bake_colours(ob, face_cols, ao_dist, ao_mix=0.55):
    """face_cols: (n_faces, 4) linear albedo. COLOR_0 (corner) = albedo x ((1-ao_mix) + ao_mix*AO)."""
    me = ob.data
    others = [o for o in sc.collection.objects if o.type == 'MESH' and o is not ob]
    for o in others:
        sc.collection.objects.unlink(o)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 64
    if not sc.world:
        sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = ao_dist
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    ao = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ao
    me.materials.clear(); me.materials.append(palette_material())
    if ob.name not in sc.collection.objects:
        sc.collection.objects.link(ob)
    ob.hide_render = False; ob.hide_viewport = False; ob.hide_set(False)
    active(ob)
    print('REPORT bake', ob.name, [c.name for c in ob.users_collection], ob.visible_get(), len(me.materials), len(me.polygons))
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS', use_clear=True)
    a = np.empty(len(me.loops) * 4, np.float32); ao.data.foreach_get('color', a); a = a.reshape(-1, 4)[:, :1]
    lf = np.empty(len(me.loops), np.int32)
    for p in me.polygons:
        lf[p.loop_start:p.loop_start + p.loop_total] = p.index
    out = face_cols[lf].copy(); out[:, :3] *= (1 - ao_mix) + ao_mix * a
    ao.data.foreach_set('color', out.ravel())
    me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0
    for o in others:
        sc.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True


def smooth_and_inflate(me, idx, push, iters=6):
    """Laplacian-smooth the vertices in idx (clothes hide the muscle detail), then push them out along the normal."""
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    no = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    deg = np.bincount(ed.ravel(), minlength=len(co)).astype(np.float32)[:, None]; deg[deg == 0] = 1
    sel = np.zeros(len(co), bool); sel[idx] = True
    edge = np.zeros(len(co), bool); x = sel[ed[:, 0]] != sel[ed[:, 1]]; edge[ed[x].ravel()] = True
    mv = sel & ~edge
    for _ in range(iters):
        acc = np.zeros_like(co); np.add.at(acc, ed[:, 0], co[ed[:, 1]]); np.add.at(acc, ed[:, 1], co[ed[:, 0]])
        co[mv] = co[mv] * 0.5 + (acc[mv] / deg[mv]) * 0.5
    co[sel] += no[sel] * push[sel][:, None]
    me.vertices.foreach_set('co', co.ravel()); me.update()


# ================================================================ HERO
TONGUE, LACE = '#DEDAD3', '#9C978F'   # sneaker tongue strip + flat lace bars (read at game zoom)
SKIN, SHIRT, TROUS, SHOE, SOLE, HAIR, BELT, STRAP, DIAL = '#DCAE85', '#EEF0F2', '#2B2E35', '#F4F2EE', '#BDB8AF', '#1A1512', '#3B2B22', '#26262A', '#C9CDD2'
EYE_W, EYE_I, EYE_P, BROW, BEARD = '#EDE7DF', '#4A3020', '#140D0A', '#231A15', '#1E1813'


def collar_f(P, B):
    """Signed height above the crew-neck surface: a 16-sided cone z = zc + K (y - yc) + S r, lower in front (-Y) and
    rising with the radius r, so the neckline is a round U from the front instead of a flat bottom with straight sides."""
    n = B['neck_01']; return P[2] - (n.z + COLLAR_C + COLLAR_K * (P[1] - n.y) + COLLAR_S * collar_r(P, B))


COLLAR_K = 0.15    # collar plane slope (front lower); shared by collar_f and the bisect in slim_and_cut
COLLAR_R = 0.088   # crew-neck opening half-width (16-gon walls), so trap tops above the cone stay shirt
COLLAR_S = 0.5     # cone rise per metre of radius: sides of the neckline sit higher than the front dip
COLLAR_C = 0.015 - COLLAR_S * 0.06   # same front-centre height as the old flat plane (front neck skin at r ~ 0.06)
OCT = [Vector((math.cos(k * math.pi / 8), math.sin(k * math.pi / 8), 0)) for k in range(16)]


def collar_r(P, B):
    """16-gon 'radius' of P around the neck axis (matches the 16 wall and cone cuts in slim_and_cut)."""
    n = B['neck_01']; d = Vector((P[0] - n.x, P[1] - n.y, 0)); return max(d.dot(o) for o in OCT)


def region_of(p, d, B):
    """Clothes map on the rest body: p = point (pack units, 1.81 m tall), d = dominant bone."""
    z = p[2]; P = Vector(p)
    t_of = lambda a, b: (P - B[a]).dot(B[b] - B[a]) / (B[b] - B[a]).length_squared
    if d.startswith(('hand_', 'index', 'middle', 'pinky', 'ring', 'thumb', 'lowerarm')):
        return 'strap' if d.startswith(('lowerarm_l', 'hand_l')) and 0.80 < t_of('lowerarm_l', 'hand_l') < 0.95 else 'skin'
    if d.startswith('upperarm'):
        return 'shirt' if t_of('upperarm_' + d[-1], 'lowerarm_' + d[-1]) < 0.5 else 'skin'
    if -0.08 < collar_f(p, B) < 0.03 and collar_r(p, B) < 0.13:   # near the collar: position only, so cut and colour agree
        return 'skin' if collar_f(p, B) >= 0.0005 and collar_r(p, B) < COLLAR_R - 0.0005 else 'shirt'
    if d == 'Head':
        return 'skin'
    if d in ('neck_01', 'spine_03', 'clavicle_l', 'clavicle_r'):
        return 'skin' if collar_f(p, B) >= 0.0005 and collar_r(p, B) < COLLAR_R - 0.0005 else 'shirt'
    if d.startswith(('foot', 'ball')) or z < 0.115:
        return 'sole' if z < 0.022 else 'shoe'
    return 'shirt' if z > 0.995 else 'belt' if z > 0.975 else 'trous'


def dominant(o):
    gname = {g.index: g.name for g in o.vertex_groups}
    return [gname[max(v.groups, key=lambda x: x.weight).group] if len(v.groups) else 'pelvis' for v in o.data.vertices]


def slim_and_cut(o, B):
    """Everyday build instead of the superhero one (thinner arms, neck, chest), then cut the mesh along the clothes edges
    (hem, belt, sleeves, collar, shoe tops, watch) so colour boundaries are straight lines, not face zigzags."""
    import bmesh
    me = o.data; dom = dominant(o)
    for v, d in zip(me.vertices, dom):
        c = v.co
        for pre, k in (('upperarm', 0.70), ('lowerarm', 0.82), ('neck_01', 0.84)):
            if d.startswith(pre):
                a = B[d] if pre != 'neck_01' else B['neck_01']; b = B[{'upperarm': 'lowerarm', 'lowerarm': 'hand'}.get(pre, '') + d[-2:]] if pre != 'neck_01' else B['Head']
                ax = (b - a).normalized(); q = a + ax * (c - a).dot(ax); v.co = q + (c - q) * k
        if d == 'spine_03':
            v.co.x *= 0.85; v.co.y *= 0.90
        elif d == 'spine_02':
            v.co.x *= 0.88; v.co.y *= 0.92
        elif d in ('clavicle_l', 'clavicle_r'):
            v.co.x *= 0.85; v.co.y *= 0.92
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); dl = bm.verts.layers.deform.active
    gidx = {g.name: g.index for g in o.vertex_groups}
    def faces_of(names):
        ids = {gidx[n] for n in names if n in gidx}; out = set()
        for f in bm.faces:
            for v in f.verts:
                w = v[dl]
                if w and max(w.items(), key=lambda kv: kv[1])[0] in ids:
                    out.add(f); break
        return out
    def cut(names, co, no):
        fs = faces_of(names); geom = list(fs) + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=1e-5)
        bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    trunk = ['pelvis', 'spine_01', 'spine_02', 'thigh_l', 'thigh_r']
    cut(trunk, (0, 0, 0.995), (0, 0, 1)); cut(trunk, (0, 0, 0.975), (0, 0, 1))
    legs = ['calf_l', 'calf_r', 'foot_l', 'foot_r', 'ball_l', 'ball_r']
    cut(legs, (0, 0, 0.115), (0, 0, 1)); cut(legs, (0, 0, 0.022), (0, 0, 1))
    for s_ in 'lr':
        a, b = B['upperarm_' + s_], B['lowerarm_' + s_]; cut(['upperarm_' + s_, 'clavicle_' + s_], a.lerp(b, 0.5), b - a)
    n = B['neck_01']; nb = ['neck_01', 'spine_03', 'clavicle_l', 'clavicle_r']
    for o in OCT:   # cone facet: z - C - K dy - S (d . o) = 0, and the wall d . o = R
        cut(nb, (n.x, n.y, n.z + COLLAR_C), Vector((-COLLAR_S * o.x, -COLLAR_S * o.y - COLLAR_K, 1)).normalized())
        cut(nb, Vector((n.x, n.y, n.z)) + o * COLLAR_R, o)
    a, b = B['lowerarm_l'], B['hand_l']
    for t in (0.80, 0.95):
        cut(['lowerarm_l', 'hand_l'], a.lerp(b, t), b - a)
    bm.to_mesh(me); bm.free(); me.update()


def beard_edge_smooth(me, iters=12, k=0.5):
    """Smooth the beard's open border along itself (tuft zigzags at the jaw/chin edge -> one clean line); inner verts stay."""
    from collections import Counter, defaultdict
    ec = Counter(tuple(sorted(e)) for p in me.polygons for e in p.edge_keys)
    nb = defaultdict(set)
    for (a, b), c in ec.items():
        if c == 1:
            nb[a].add(b); nb[b].add(a)
    vs, seen = [], set()
    for v0 in nb:   # walk each border loop; only long loops (the beard's outline), not small card/tuft holes
        if v0 in seen:
            continue
        loop, st = [], [v0]; seen.add(v0)
        while st:
            v = st.pop(); loop.append(v)
            for u in nb[v] - seen:
                seen.add(u); st.append(u)
        if len(loop) > 30:
            vs += [v for v in loop if len(nb[v]) == 2]
    print('BEARD edge loops smoothed verts', len(vs))
    co = np.array([v.co for v in me.vertices])
    for _ in range(iters):
        co[vs] = co[vs] * (1 - k) + k * np.array([co[list(nb[v])].mean(0) for v in vs])
    for v in vs:
        me.vertices[v].co = co[v]
    me.update()


def sneakers(body, B, cut_z=0.095):
    """White sneakers: one closed loft per foot (rounded toe box, heel collar, sole band, toe spring) rigid to foot/ball
    by y vs the ball head; the bare-foot faces inside (all verts z < cut_z) are deleted (verts kept, indices stable)."""
    import bmesh
    co = np.array([v.co for v in body.data.vertices]); out = []
    for sg, s_ in ((1, 'l'), (-1, 'r')):
        f = co[(co[:, 2] < 0.115) & (co[:, 0] * sg > 0.03)]
        x0, x1 = f[:, 0].min(), f[:, 0].max(); y0, y1 = f[:, 1].min() - 0.012, f[:, 1].max() + 0.008   # -Y = toe
        zf = f[:, 2].min(); W = (x1 - x0) / 2 + 0.008; cx = (x0 + x1) / 2; L = y1 - y0
        NS, NR = 24, 24; ring = []
        US = (1 - 0.5 ** 0.55) / 2   # sole band = ring rows up to a = 210/330 deg, at a fixed 25 mm height all along
        for i in range(NS):
            t = i / (NS - 1)                       # 0 = heel, 1 = toe
            end = math.sqrt(max(0.0, 1 - ((t - 0.5) / 0.5) ** 8)) ** 0.6   # rounded both ends
            w = W * (0.86 + 0.14 * math.sin(math.pi * min(1, t * 1.25))) * max(end, 0.25 if 0 < t < 1 else 0)
            top = 0.115 if t < 0.42 else 0.115 - (0.115 - 0.068) * ss(0.42, 0.82, t)
            top = zf + 0.025 + (top - 0.025) * (max(end, 0.3) if t > 0.85 else 1)
            spring = 0.012 * ss(0.8, 1.0, t)
            y = y1 - L * t
            for k in range(NR):
                a = 2 * math.pi * k / NR; c, sn = math.cos(a), math.sin(a)
                ex = math.copysign(abs(c) ** 0.55, c); ez = math.copysign(abs(sn) ** 0.55, sn)
                u = (ez + 1) / 2; sole = u <= US + 1e-9
                z = zf + spring * (ez > 0 or 0.4) + (0.025 * u / US if sole else 0.025 + (top - zf - 0.025) * (u - US) / (1 - US))
                z = min(z, top) if end > 0 else zf + 0.03
                ring.append((cx + ex * (w + (0.006 if sole else 0)), y, z if end > 0 else zf + 0.035))
        me = bpy.data.meshes.new('shoe_' + s_); fc = [(i * NR + k, i * NR + (k + 1) % NR, (i + 1) * NR + (k + 1) % NR, (i + 1) * NR + k)
                                                       for i in range(NS - 1) for k in range(NR)]
        me.from_pydata(ring, [], fc); me.update()
        o = bpy.data.objects.new('shoe_' + s_, me); sc.collection.objects.link(o); o.matrix_world = body.matrix_world
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        by = B['ball_' + s_].y; gf, gb = o.vertex_groups.new(name='foot_' + s_), o.vertex_groups.new(name='ball_' + s_)
        for v in me.vertices:
            wb = ss(by + 0.015, by - 0.015, v.co.y); gb.add([v.index], wb, 'REPLACE'); gf.add([v.index], 1 - wb, 'REPLACE')
        o['kind'] = 'shoe'; o['loft'] = [float(v) for v in (cx, y1, L, W, zf, NS)]; out.append(o)
    bm = bmesh.new(); bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[p for p in bm.faces if abs(p.calc_center_median().x) > 0.03 and all(v.co.z < cut_z for v in p.verts)], context='FACES_ONLY')
    bm.to_mesh(body.data); bm.free(); body.data.update()
    return out


def hero():
    reset()
    objs = imp(HERO_SRC); arm = next(o for o in objs if o.type == 'ARMATURE')
    for o in objs:
        if o.type == 'MESH' and o.parent is None:
            bpy.data.objects.remove(o)          # stray icosphere in the pack
    for src, kind in ((HAIR_SRC, 'hair'), (BEARD_SRC, 'beard')):
        hair = imp(src)
        for o in hair:
            if o.type == 'MESH' and not o.name.startswith('Icosphere'):   # importer adds an icosphere bone shape
                mw = o.matrix_world.copy(); o.parent = arm; o.matrix_world = mw
                for md in list(o.modifiers):
                    o.modifiers.remove(md)
                o.vertex_groups.clear(); g = o.vertex_groups.new(name='Head'); g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
                md = o.modifiers.new('rig', 'ARMATURE'); md.object = arm; o['kind'] = kind
        for o in hair:
            if o.type != 'MESH' or o.name.startswith('Icosphere'):
                bpy.data.objects.remove(o)
    meshes = [o for o in arm.children if o.type == 'MESH']
    for o in meshes:   # bake parent transforms into the mesh data so joined coords are armature space
        if o.get('kind') is None:
            o['kind'] = 'eyes' if 'Eye' in o.name and 'brow' not in o.name.lower() else 'brows' if 'brow' in o.name.lower() else 'body'
    print('REPORT hero meshes', [(o.name, o['kind'], len(o.data.vertices)) for o in meshes])
    B = {b.name: arm.matrix_world @ b.head_local for b in arm.data.bones}
    body = next(o for o in meshes if o['kind'] == 'body')
    active(body, 'EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
    slim_and_cut(body, B)
    dom = dominant(body); co = np.array([v.co for v in body.data.vertices])
    reg = np.array([region_of(c, d, B) for c, d in zip(co, dom)]); n = len(reg)
    push = np.zeros(n, np.float32)
    push[reg == 'shirt'] = 0.012; push[(reg == 'shirt') & (co[:, 2] < 1.06)] = 0.02
    cf = np.array([collar_f(c, B) for c in co]); nk = B['neck_01']; near = np.hypot(co[:, 0] - nk.x, co[:, 1] - nk.y) < 0.11
    push[(reg == 'shirt') & (cf > -0.03) & near] = 0.006   # collar hugs the neck
    ed = np.array([e.vertices[:] for e in body.data.edges]); sk = reg == 'skin'; ring = np.zeros(n, bool)
    ring[ed[sk[ed[:, 0]] != sk[ed[:, 1]]].ravel()] = True
    push[ring & near] = 0   # the shirt ring on the neck cut stays on the cut: a clean crew-neck edge, no shards
    push[reg == 'belt'] = 0.016; push[reg == 'trous'] = 0.016; push[(reg == 'trous') & (co[:, 2] < 0.55)] = 0.02
    push[reg == 'shoe'] = 0.007; push[reg == 'sole'] = 0.009; push[reg == 'strap'] = 0.006
    smooth_and_inflate(body.data, np.where(np.isin(reg, ('shirt', 'belt', 'trous')))[0], push, iters=6)
    smooth_and_inflate(body.data, np.where(np.isin(reg, ('shoe', 'sole', 'strap')))[0], push, iters=0)
    from mathutils.bvhtree import BVHTree
    bw = [body.matrix_world @ v.co for v in body.data.vertices]
    bvh = BVHTree.FromPolygons(bw, [tuple(p.vertices) for p in body.data.polygons])
    for o in meshes:
        if o['kind'] == 'beard':   # Italian beard: short and groomed, so pull the pack's beard in to ~40% of its depth
            iw = o.matrix_world.inverted()
            for v in o.data.vertices:
                w = o.matrix_world @ v.co; q, _, _, dist = bvh.find_nearest(w)
                if q is not None and dist < 0.06:
                    d = w - q; L = max(0.004, d.length * 0.4); v.co = iw @ (q + d.normalized() * L)
            beard_edge_smooth(o.data)
    meshes += sneakers(body, B)
    C = {k: lin(v) for k, v in dict(beard=BEARD, skin=SKIN, shirt=SHIRT, trous=TROUS, shoe=SHOE, sole=SOLE, belt=BELT, strap=STRAP, hair=HAIR, brows=BROW).items()}
    cols = []   # per-mesh face colours go into a FACE attribute so the join keeps them in place
    def put(o, c):
        at = o.data.attributes.new('fc', 'FLOAT_COLOR', 'FACE'); at.data.foreach_set('color', np.array(c, np.float32).ravel())
    for p in body.data.polygons:   # classify at the face centre (faces now end on the cut lines)
        ds = [dom[i] for i in p.vertices]; r = region_of(co[list(p.vertices)].mean(0), max(set(ds), key=ds.count), B)   # rest centre, before inflate
        cols.append(lin(DIAL) if r == 'strap' and p.normal.z > 0.6 else C[r])
    put(body, cols); cols = []
    for o in meshes:
        if o is body:
            continue
        w = np.array([o.matrix_world @ v.co for v in o.data.vertices])
        if o['kind'] == 'eyes':
            cent = {sg: w[w[:, 0] * sg > 0].mean(0) for sg in (1, -1) if (w[:, 0] * sg > 0).any()}
            for p in o.data.polygons:
                c = Vector(w[list(p.vertices)].mean(0)); ec = Vector(cent[1 if c.x > 0 else -1])
                d = (c - ec).normalized().dot(Vector((0, -1, 0)))
                cols.append(lin(EYE_P) if d > 0.93 else lin(EYE_I) if d > 0.80 else lin(EYE_W))
        elif o['kind'] == 'shoe':
            cx, y1, L, W, zf, NS = o['loft']; NS = int(NS)
            for p in o.data.polygons:   # local = body rest coords: sole band, then tongue strip with lace bars on top of the vamp
                c = p.center; t = (y1 - c.y) / L; row = round(t * (NS - 1) - 0.5)
                top = p.normal.z > 0.55 and abs(c.x - cx) < 0.5 * W
                cols.append(lin(SOLE) if c.z < zf + 0.4 * 0.012 * ss(0.8, 1.0, t) + 0.025 else
                            lin(LACE) if top and 0.47 < t < 0.80 and row % 2 == 0 else
                            lin(TONGUE) if top and 0.38 < t < 0.80 else C['shoe'])
        else:
            cols += [C[o['kind']]] * len(o.data.polygons)
        put(o, cols); cols = []
    active(body)
    for o in meshes:
        o.select_set(True)
    bpy.ops.object.join()
    active(body, 'EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.delete_loose(); bpy.ops.object.mode_set(mode='OBJECT')
    me = body.data; cols = np.empty(len(me.polygons) * 4, np.float32); me.attributes['fc'].data.foreach_get('color', cols)
    cols = cols.reshape(-1, 4); me.attributes.remove(me.attributes['fc'])
    zmax = max(v.co.z for v in me.vertices); s = HERO_H / zmax; arm.scale = (s, s, s); bpy.context.view_layer.update()
    REPORT['hero_scale'] = round(s, 4)
    bake_colours(body, cols, ao_dist=0.25 / s, ao_mix=0.5)
    body.name = 'hero'; body.data.name = 'hero'
    REPORT['hero_tris'] = sum(len(p.vertices) - 2 for p in me.polygons)
    # --- clips
    ual = imp(UAL)
    A = {a.name.split('|')[-1]: a for a in bpy.data.actions}
    for a in A.values():
        a.use_fake_user = True
    for o in ual:
        bpy.data.objects.remove(o)
    k = Baker(arm); feet = ['calf_l', 'calf_r']
    get = lambda n: next(a for nm, a in A.items() if nm.startswith(n))
    k.base(get('Idle_Loop')); k.calm(); k.bake('idle', step=2)
    for name, src, V in (('walk', 'Walk_Loop', WALK_V), ('run', 'Jog_Fwd_Loop', RUN_V)):
        act = get(src); L0 = k.base(act); v0 = native_speed(arm, feet, L0)
        sk = WALK_STRIDE if name == 'walk' else 1.0   # stride squeeze with cadence raised 1/sk: still V at timeScale 1
        L = int(round(L0 * v0 / V * sk)); k.base(act, L=L)
        k.lock_feet(feet, V, 0.02, 0.008, stride=sk) if name == 'walk' else k.lock_run(feet, V)
        k.bake(name)
        REPORT[name] = dict(src=src, native_mps=round(v0, 3), built_for=V, seconds=round(L / FPS, 3), cadence_x=round(L0 / L, 2))
    drv = get('Driving_Loop'); k.base(drv); sc.frame_set(0)
    pel = wpos(arm, 'pelvis'); butt = seat_contact(arm, body)
    d = Vector((-pel.x, HIP_Y - pel.y, SEAT_TOP - butt)); REPORT['ride_offset'] = [round(x, 3) for x in d]
    for name, lean in (('ride', 0), ('ride_lean_L', 12), ('ride_lean_R', -12)):
        k.base(drv) if name == 'ride' else k.base(drv, L=60)
        P = Vector((0, HIP_Y, SEAT_TOP))
        k.childof('root', Matrix.Translation(P) @ Matrix.Rotation(math.radians(lean), 4, 'Y') @ Matrix.Translation(-P) @ Matrix.Translation(d))
        for sg, s_ in ((1, 'l'), (-1, 'r')):
            k.ik('lowerarm_' + s_, Vector((sg * (GRIP_X - 0.04), GRIP_Y + 0.07, GRIP_Z + 0.03)), 2)
            k.ik('calf_' + s_, Vector((sg * 0.13, FOOT_Y + 0.07, DECK_Z + 0.08)), 2)
        k.bake(name, step=2)
    sit = get('Sitting_Idle_Loop'); k.base(sit); sc.frame_set(0)
    butt = seat_contact(arm, body); knee_y = (wpos(arm, 'calf_l').y + wpos(arm, 'calf_r').y) / 2
    pel = wpos(arm, 'pelvis'); d = Vector((-pel.x, -0.05 - knee_y, 0.45 - butt))
    ank = [wpos(arm, 'calf_' + s_, tail=True) + d for s_ in 'lr']; REPORT['sit_offset'] = [round(x, 3) for x in d]
    k.base(sit); k.childof('root', Matrix.Translation(d))
    for s_, a in zip('lr', ank):
        k.ik('calf_' + s_, Vector((a.x, a.y, 0.075)), 2)
    k.bake('sit', step=2)
    idle = get('Idle_Loop'); L = k.base(idle, 0, 132, L=132)
    up = Vector((-0.36, -0.10, 1.58))
    path = [up + Vector((0.07 * math.sin(2 * math.pi * 2.0 * f / FPS), 0, 0.02 * math.cos(4 * math.pi * 2.0 * f / FPS))) for f in range(L + 1)]
    k.ik('lowerarm_r', path, 2, pole=Vector((-0.9, 0.3, 0.9)), influence=[(0, 0), (22, 1), (100, 1), (132, 0)])
    k.overlay(lambda t: {'Head': ((0, 0, 1), -10 * ss(0, 0.4, t) * (1 - ss(1.7, 2.2, t)))})
    k.calm(arms=('upperarm_l',)); k.bake('wave', step=2)
    cr = get('Crouch_Idle_Loop'); L = k.base(cr, 0, 144, L=144)
    def stroke(t):   # reach down (0-0.4 s), three strokes from the head back along the neck (0.5-2.0 s), lift away
        u = ss(0.5, 0.65, t) * (1 - ss(1.85, 2.0, t)); ph = 0.5 - 0.5 * math.cos(2 * math.pi * 2.0 * max(0, t - 0.5))
        return Vector((-0.06, -0.52 - 0.16 * ph * u, 0.86 - 0.03 * math.sin(math.pi * ph) * u))
    path = [stroke(f / FPS) for f in range(L + 1)]
    k.ik('lowerarm_r', path, 4, influence=[(0, 0), (24, 1), (120, 1), (144, 0)])
    k.bake('pet', step=2)
    js = get('Jump_Start'); a0, a1 = js.frame_range; t0 = takeoff(arm, js); REPORT['jump_takeoff_frame'] = t0
    k.base(js, max(a0, t0 - 12), a1); k.bake('jump_up', step=2)
    k.base(get('Jump_Loop')); k.bake('fall', step=2)
    k.base(get('Jump_Land'), 0, 42); k.bake('land', step=2)
    for a in A.values():
        bpy.data.actions.remove(a)
    return arm, body, k.clips


def seat_contact(arm, body):
    """Lowest point of the evaluated mesh under the pelvis (the buttocks)."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(dg); m = e.to_mesh()
    pel = wpos(arm, 'pelvis'); z = 9
    for v in m.vertices:
        w = body.matrix_world @ v.co
        if abs(w.x - pel.x) < 0.16 and abs(w.y - pel.y) < 0.2 and w.z < pel.z:
            z = min(z, w.z)
    e.to_mesh_clear(); return z


def takeoff(arm, act):
    set_action(arm, act); f0, f1 = map(int, act.frame_range); zs = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f); zs.append(min(wpos(arm, 'ball_l').z, wpos(arm, 'ball_r').z))
    z0 = zs[0]; t = next((f0 + i for i, z in enumerate(zs) if z > z0 + 0.03), f1 - 12)
    set_action(arm, None); return t


# ================================================================ DOG (Quaternius Shiba Inu -> Indian indie: tan, white chest, slimmer)
TAN, WHITE, NOSE, DEYE = '#C38A55', '#F2EBDD', '#2B211C', '#1A1410'


def dog():
    reset()
    objs = imp(DOG_SRC); arm = next(o for o in objs if o.type == 'ARMATURE'); ob = max((o for o in objs if o.type == 'MESH'), key=lambda o: len(o.data.polygons))   # importer adds an icosphere bone shape
    mw = arm.matrix_world.copy(); arm.parent = None; arm.matrix_world = mw
    for o in objs:
        if o not in (arm, ob):
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    s = DOG_WITHERS / (arm.matrix_world @ arm.data.bones['Back'].head_local).z
    arm.scale = arm.scale * s; bpy.context.view_layer.update()
    REPORT['dog_node_scale'] = round(arm.scale.x, 4)
    me = ob.data; gname = {g.index: g.name for g in ob.vertex_groups}
    for v in me.vertices:      # slimmer than a stocky shiba
        g = max(v.groups, key=lambda x: x.weight, default=None); n = gname[g.group] if g else ''
        if n in ('Body', 'Back', 'Torso', 'Torso2', 'Torso3', 'Neck1', 'Neck2'):
            v.co.x *= 0.86
    MC = {'Main': TAN, 'Main_Light': WHITE, 'Black': NOSE, 'Eyes_White': DEYE, 'Eyes_Pupil': DEYE, 'Eyes_Black': DEYE}
    # Blender 5.3 drops this file's materials on import: read them from the glb (faces come in primitive order)
    import struct
    raw = open(DOG_SRC, 'rb').read(); j = json.loads(raw[20:20 + struct.unpack('<I', raw[12:16])[0]])
    seq = []
    for pr in j['meshes'][0]['primitives']:
        seq += [j['materials'][pr['material']]['name']] * (j['accessors'][pr['indices']]['count'] // 3)
    print('REPORT dog prims', [(pr['material'], j['accessors'][pr['indices']]['count'] // 3) for pr in j['meshes'][0]['primitives']], len(seq), len(me.polygons))
    assert len(seq) == len(me.polygons)
    fc = np.array([lin(MC.get(m, TAN)) for m in seq], np.float32)
    at = me.attributes.new('fc', 'FLOAT_COLOR', 'FACE'); at.data.foreach_set('color', fc.ravel())
    active(ob, 'EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-4); bpy.ops.object.mode_set(mode='OBJECT')
    sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    active(ob)
    while ob.modifiers[0].name != 'sub':
        bpy.ops.object.modifier_move_up(modifier='sub')
    bpy.ops.object.modifier_apply(modifier='sub')
    dec = ob.modifiers.new('dec', 'DECIMATE'); dec.ratio = 0.35
    while ob.modifiers[0].name != 'dec':
        bpy.ops.object.modifier_move_up(modifier='dec')
    bpy.ops.object.modifier_apply(modifier='dec')
    me = ob.data; cols = np.empty(len(me.polygons) * 4, np.float32); me.attributes['fc'].data.foreach_get('color', cols)
    cols = cols.reshape(-1, 4); me.attributes.remove(me.attributes['fc'])
    bake_colours(ob, cols, ao_dist=0.12 / arm.scale.x, ao_mix=0.45)
    ob.name = 'dog'; ob.data.name = 'dog'
    REPORT['dog_tris'] = sum(len(p.vertices) - 2 for p in me.polygons)
    active(arm, 'EDIT'); eb = arm.data.edit_bones
    for tip, par, ref in (('paw_FL', 'FrontLowerLeg.L', 'FF.L'), ('paw_FR', 'FrontLowerLeg.R', 'FF.R'), ('paw_BL', 'BackLowerLeg.L', 'FFB.L'), ('paw_BR', 'BackLowerLeg.R', 'FFB.R')):
        b = eb.new(tip); b.head = eb[ref].head.copy(); b.tail = b.head + Vector((0, 0, -0.001 / arm.scale.x)); b.parent = eb[par]; b.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for a in list(bpy.data.actions):
        if '|' in a.name:
            bpy.data.actions.remove(a)      # the pack carries every clip twice
    A = {a.name: a for a in bpy.data.actions}
    for a in A.values():
        a.use_fake_user = True
    k = Baker(arm); paws = ['paw_FL', 'paw_FR', 'paw_BL', 'paw_BR']
    k.base(A['Idle']); k.bake('idle', step=3)
    wk = A['Walk']; L0 = k.base(wk); v0 = native_speed(arm, paws, L0); L = int(round(L0 * v0 / DOG_V)); k.base(wk, L=L)
    k.lock_feet(paws, DOG_V, eps=0.025, full=0.01); k.bake('walk')
    REPORT['dog_walk'] = dict(native_mps=round(v0, 3), built_for=DOG_V, seconds=round(L / FPS, 3))
    tail = lambda t, amp, hz: {b: ((0, 0, 1), amp * w * math.sin(2 * math.pi * hz * t - i * 0.6)) for i, (b, w) in enumerate((('Tail1', 0.5), ('Tail2', 0.8), ('Tail3', 1.0)))}
    k.base(A['Idle'], 0, 60, L=60); k.overlay(lambda t: tail(t, 38, 4.0)); k.bake('wag', step=3)

    def happy(t):
        o = tail(t, 45, 6.0); hop = 0.035 * abs(math.sin(2 * math.pi * 2.5 * t))
        o['Body'] = ('loc', (0, 0, hop)); o['Torso'] = ((0, 0, 1), 7 * math.sin(2 * math.pi * 2.5 * t))
        o['Neck1'] = ((1, 0, 0), 8 * math.sin(2 * math.pi * 1.25 * t)); return o
    k.base(A['Idle_2'], 0, 120, L=120); k.overlay(happy); k.bake('happy', step=3)
    k.base(A['Idle']); sc.frame_set(0)
    P = wpos(arm, 'FrontUpperLeg.L'); P = Vector((0, P.y, P.z)); hip = wpos(arm, 'Back')
    ang = -math.degrees(math.asin(min(0.95, (hip.z - DOG_WITHERS * 0.42) / (hip - P).length)))
    pw = {p: wpos(arm, p, tail=True) for p in paws}
    R = Matrix.Rotation(math.radians(ang), 3, 'X'); tr = (P - hip) - R @ (P - hip)
    k.overlay(lambda t: {'Back': [((1, 0, 0), ang), ('loc', tuple(tr))], 'Neck1': ((1, 0, 0), -ang * 0.55), 'Tail1': ((1, 0, 0), 35)})
    for p in paws:
        q = pw[p].copy()
        if p.startswith('paw_B'):
            q.y -= 0.10
        k.ik(p, q, 3 if p.startswith('paw_F') else 4)
    k.bake('sit', step=3)
    REPORT['dog_sit_pitch_deg'] = round(ang, 1)
    return arm, ob, k.clips


# ================================================================ export, sheets
def export(arm, mesh, clips, path):
    ad = arm.animation_data; ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    for name, act in clips.items():
        tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, int(act.frame_range[0]), act)
        if hasattr(st, 'action_slot') and st.action_slot is None and len(act.slots):
            st.action_slot = act.slots[0]
    for o in sc.objects:
        o.select_set(o in (arm, mesh))
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_texcoords=False, export_normals=True,
              export_materials='EXPORT', export_cameras=False, export_lights=False, export_yup=True, export_apply=False,
              export_animations=True, export_animation_mode='NLA_TRACKS', export_skins=True, export_all_influences=False,
              export_force_sampling=False, export_optimize_animation_size=True, export_anim_single_armature=True,
              export_draco_mesh_compression_enable=False, export_def_bones=False, export_frame_range=False,
              export_anim_slide_to_zero=True, export_vertex_color='ACTIVE')
    props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in props})
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    print('MADE', path, os.path.getsize(path))


def stage():
    """Warm page light: sun #ffe1bd 2.5, hemi sky #f8f1e6 / ground #9f907f 1.45 (three units -> /pi), Neutral tone map."""
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try:
            sc.render.engine = eng; break
        except TypeError:
            pass
    try:
        sc.view_settings.view_transform = 'Khronos PBR Neutral'
    except TypeError:
        sc.view_settings.view_transform = 'Standard'
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; sky, gnd = lin('#f8f1e6'), lin('#9f907f')
    bg.inputs[0].default_value = tuple(sky * 0.65 + gnd * 0.35); bg.inputs[1].default_value = 1.45 / math.pi
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 2.5; sun.data.color = tuple(lin('#ffe1bd')[:3]); sun.data.angle = math.radians(3)
    sun.rotation_euler = (math.radians(48), 0, math.radians(-35))
    gm = bpy.data.meshes.new('ground'); gm.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('ground', gm); sc.collection.objects.link(g)
    mat = bpy.data.materials.new('stone'); mat.use_nodes = True; b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = tuple(lin('#d8ccb8')); b.inputs['Roughness'].default_value = 0.95; gm.materials.append(mat)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    return cam


def pose(arm, clip, u):
    act = bpy.data.actions[clip]; set_action(arm, act); a0, a1 = act.frame_range; sc.frame_set(int(round(a0 + u * (a1 - a0))))


def shoot(cam, eye, look, scale, path, px, py=None):
    cam.location = Vector(eye); cam.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = scale
    sc.render.resolution_x = px; sc.render.resolution_y = py or px; sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def sheet(tiles, path, px, cols=6):
    rows = (len(tiles) + cols - 1) // cols; big = np.ones((rows * px, cols * px, 4), np.float32)
    for i, f in enumerate(tiles):
        im = bpy.data.images.load(f); a = np.array(im.pixels[:], np.float32).reshape(px, px, 4); bpy.data.images.remove(im); os.remove(f)
        r_, c_ = divmod(i, cols); big[(rows - 1 - r_) * px:(rows - r_) * px, c_ * px:(c_ + 1) * px] = a
    im = bpy.data.images.new('sheet', cols * px, rows * px, alpha=False); im.pixels = big.ravel().tolist()
    im.filepath_raw = path; im.file_format = 'JPEG'; im.save(); print('SHEET', path)


def hero_sheet():
    """Fresh scene from the exported glbs (checks the files, not the build scene)."""
    reset(); cam = stage(); px = 300
    h = imp(os.path.join(RAW, 'hero.glb')); arm = next(o for o in h if o.type == 'ARMATURE')
    hacts = {a.name for a in bpy.data.actions}
    sco = imp(os.path.join(RAW, 'scooter.glb'))
    before = {a.name for a in bpy.data.actions}
    dg = imp(os.path.join(RAW, 'dog.glb')); darm = next(o for o in dg if o.type == 'ARMATURE')
    dacts = {a.name.split('.')[0]: a for a in bpy.data.actions if a.name not in before}
    print('REPORT sheet clips', sorted(hacts), sorted(dacts))
    darm.location = (0, -0.89, 0); darm.rotation_euler = (0, 0, math.pi)
    show = lambda objs, on: [setattr(o, 'hide_render', not on) for o in objs]
    T = []; t = lambda: os.path.join(RAW, '_t%02d.png' % len(T))
    show(sco, False); show(dg, False)
    for eye in ((0, -6, 1.0), (6, 0, 1.0), (0, 6, 1.0), (-4.2, -4.2, 1.6)):
        pose(arm, 'idle', 0.3); f = t(); shoot(cam, eye, (0, 0, 0.9), 2.1, f, px); T.append(f)
    pose(arm, 'idle', 0.3); f = t(); shoot(cam, (-1.2, -3, 1.75), (0, 0, 1.58), 0.42, f, px); T.append(f)
    pose(arm, 'idle', 0.3); f = t(); shoot(cam, (0, -3, 1.62), (0, 0, 1.58), 0.42, f, px); T.append(f)              # face front
    for c, u in (('walk', 0), ('walk', 0.25), ('walk', 0.5), ('run', 0), ('run', 0.3), ('run', 0.6)):
        pose(arm, c, u); f = t(); shoot(cam, (6, 0, 1.0), (0, 0, 0.95), 2.2, f, px); T.append(f)
    for c, u in (('wave', 0.5), ('sit', 0.3), ('jump_up', 0.2), ('jump_up', 1.0), ('fall', 0.5), ('land', 0.3)):
        pose(arm, c, u); f = t(); shoot(cam, (-4, -4.5, 1.4), (0, 0, 0.9), 2.3, f, px); T.append(f)
    show(sco, True)
    for c, eye in (('ride', (5, -1.5, 1.4)), ('ride', (-4, -4.5, 1.6)), ('ride_lean_L', (0, -6, 1.0)), ('ride_lean_R', (0, -6, 1.0))):
        pose(arm, c, 0.3); f = t(); shoot(cam, eye, (0, -0.1, 0.8), 2.4, f, px); T.append(f)
    show(sco, False); show(dg, True)
    set_action(darm, dacts.get('happy'))
    pose(arm, 'pet', 0.45); f = t(); shoot(cam, (5, -1.2, 1.3), (0, -0.45, 0.6), 2.2, f, px); T.append(f)
    pose(arm, 'pet', 0.45); f = t(); shoot(cam, (-4, -4, 1.8), (0, -0.45, 0.6), 2.2, f, px); T.append(f)
    sheet(T, os.path.join(OUT, 'chars3_hero.jpg'), px)
    # parity close-up at the reference framing (high 3/4 iso, dog sitting beside him)
    darm.location = (0.95, -0.35, 0); darm.rotation_euler = (0, 0, math.radians(200)); set_action(darm, dacts.get('sit'))
    pose(arm, 'idle', 0.3)
    os.makedirs(PARITY, exist_ok=True)
    shoot(cam, (-5.0, -5.5, 6.2), (0.3, -0.2, 0.75), 3.0, os.path.join(PARITY, '_ours_char.png'), 800, 800)
    print('SHOT', os.path.join(PARITY, '_ours_char.png'))


def dog_sheet():
    reset(); cam = stage(); px = 300; T = []; t = lambda: os.path.join(RAW, '_d%02d.png' % len(T))
    d = imp(os.path.join(RAW, 'dog.glb')); arm = next(o for o in d if o.type == 'ARMATURE')
    for eye in ((0, -5, 0.5), (5, 0, 0.5), (-3.5, -3.5, 1.6), (0, 5, 0.5)):
        pose(arm, 'idle', 0.2); f = t(); shoot(cam, eye, (0, -0.05, 0.35), 1.2, f, px); T.append(f)
    pose(arm, 'idle', 0.2); f = t(); shoot(cam, (-1.2, -3, 0.9), (0, -0.4, 0.55), 0.5, f, px); T.append(f)
    for c, u in (('walk', 0), ('walk', 0.33), ('walk', 0.66), ('wag', 0.25), ('wag', 0.75), ('happy', 0.1), ('happy', 0.3), ('sit', 0.2)):
        pose(arm, c, u); f = t(); shoot(cam, (5, -1.0, 0.8) if c != 'wag' else (2.5, 3.5, 1.0), (0, 0, 0.35), 1.25, f, px); T.append(f)
    pose(arm, 'sit', 0.2); f = t(); shoot(cam, (-3.5, -3.5, 1.6), (0, 0, 0.3), 1.2, f, px); T.append(f)
    sheet(T, os.path.join(OUT, 'chars3_dog.jpg'), px)


def main():
    os.makedirs(RAW, exist_ok=True)
    only = os.environ.get('ONLY', 'dog,hero').split(',')
    if 'dog' in only:
        arm, ob, clips = dog(); export(arm, ob, clips, os.path.join(RAW, 'dog.glb'))
    if 'hero' in only:
        arm, ob, clips = hero(); export(arm, ob, clips, os.path.join(RAW, 'hero.glb'))
    print('REPORT', json.dumps(REPORT))
    json.dump(REPORT, open(os.path.join(RAW, 'report2.json'), 'w'), indent=1)
    dog_sheet(); hero_sheet()


main()
