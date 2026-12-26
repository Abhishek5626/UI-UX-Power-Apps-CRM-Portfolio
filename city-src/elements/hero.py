# HERO: the client's own figure for the portfolio city, on the people.py legs, shoes, shirt and materials (people.py is import-only).
#
# Import (no side effects):   from hero import make_hero
#   root = make_hero(origin=(x, y, z), heading_deg=-15, scale=TOWN_SCALE, pose='stand')     # 'stand' | 'walk' | 'wave'
# Same conventions as people.make_person: origin at the feet, at heading 0 the figure faces -Y, scale = world height of a
# people.py adult; the hero stands TALLER (1.03) x that in every pose. root['m'] = measured ratios, root['hero_parts'] = names.
# Round 2: head, hair, beard, face, jacket, arms and hands are built here (people's are removed after its build).
#
# Run: blender -b -P hero.py -- <absolute out.png> <samples> [size 1200] [main|head|small]
#   main  = big front 3/4 stand + side profile, back 3/4, walk, wave and people.py adult 'A' (prints the measurements)
#   head  = head close-ups, front 3/4 and pure side, side by side (2 x size wide);  small = town size next to 'A'
# Render setup, lights, world and backdrop are copied unchanged from people.py.
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people as pp
from people import TOWN_SCALE, clay, loft, ring, blob, P, pw, sstep, lin, axes, CLOTH, CHIN, UA, FA

R = math.radians
# base colours (the high-key rig washes them out; rendered values are printed by the main render)
SKIN, HAIR, OLIVE, TROUSER, CREAM, SHOE = '#B07A5C', '#1E1510', '#29342C', '#28332B', '#9AA59F', '#4C2D20'
BEARD, BEIGE, STRAP, STEEL, DIAL, BUTTON, ACCENT = '#5E4434', '#A8957A', '#4E2814', '#9A9A96', '#0C0C0E', '#17190E', '#E2A54C'
SKIN_HAND = '#AB7252'     # hanging hand: renders as the face's lit (216,146,108) in the sun
HEAD_YAW, TALLER = 20, 1.03
CURL_ROWS, CURL_K, CURL_R, CURL_SM = ((42, 9, 150, 0), (58, 7, 130, 8), (73, 4, 100, 0)), 1.15, 0.011, 2   # (elevation, count, half spread, offset) deg
A1, B1, C1, HN = 0.0745, 0.085, 0.0947, 2.6          # people.py's skull half axes (width, depth, height) for HS = 1


def hdir1(d, k=1.0):
    q = (abs(d.x / A1) ** HN + abs(d.y / B1) ** HN + abs(d.z / C1) ** HN) ** (-1 / HN)
    p = d * q
    p.x *= 1 - 0.15 * min(1.0, max(0.0, -p.z / C1)) ** 2
    return p * k


def hs1(phi, el, k=1.0):    # phi: 0 = face front, + = the figure's left; el: elevation. Degrees.
    return hdir1(Vector((math.sin(R(phi)) * math.cos(R(el)), -math.cos(R(phi)) * math.cos(R(el)), math.sin(R(el)))), k)


def face1(x, z, k=1.0):     # point on the front of the skull at side offset x, height z (z >= 0)
    return Vector((x, -B1 * max(0.0, 1 - abs(x / A1) ** HN - abs(z / C1) ** HN) ** (1 / HN), z)) * k


def solve(f, lo, hi):       # root of an increasing f
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return lo


# the client's measured face ratios (AUDIT.md, main character round 1), as fractions of brow-to-chin (BC) or head width (2 A1)
EYE_Z, EYE_R, BROW_T = hs1(0, 5).z, 0.075 * A1, 0.05   # brows placed for 0.075 eyes; brows 0.05 BC thick
EYE_DOT = 0.085 * A1    # drawn dot: sinks into the 3/4 face, renders 0.075 W (r3 0.075 rendered 0.056)
EYE_UP, BROW_DN = 0.008, 0.003     # of BC: eyes up, brows down -> 0.04 BC of skin between them as rendered
BROW_Z = (EYE_Z + EYE_R + (0.04 + BROW_T / 2) * C1) / (0.96 - BROW_T / 2)   # 0.04 BC of bare skin between eye top and brow
BC = BROW_Z + C1
HAIR_Z = BROW_Z + 0.87 * BC                          # hair top 0.87 BC above the brows
HAIR_W = 1.10 * A1                                   # hair half width = 1.10 x the head's
HCB = 0.25 * CHIN / (1 + HAIR_Z / C1)               # skull half height that makes chin-to-hair-top 0.20 of the figure
HS = HCB / C1
HH = CHIN + HCB + HAIR_Z * HS                        # the hero's height in body units
HR = 2 * HCB * pp.HAIR_TOP['short'] / (CHIN + 2 * HCB * pp.HAIR_TOP['short'])    # people.py's head field for this skull
MOUTH_EL = -32.0
MOUTH_PH = solve(lambda p: hs1(p, MOUTH_EL).x - 0.18 * A1, 0, 40)   # mouth 0.18 of the head width
SH_L, SLV = 0.20 * HH - 0.051, 0.041                 # shoulder joint offset and sleeve-head radius: shoulders 0.40 HH wide
POSES = {'stand': ('pocket', 'hang'), 'walk': ('swing_back', 'swing_fwd'), 'wave': ('hang', 'wave')}    # (left arm, right arm)
OFF = {'hang': (0.035, 0.025, -0.28), 'swing_back': pp.ARM_OFF['swing_back'], 'swing_fwd': pp.ARM_OFF['swing_fwd']}
DROP = ('head', 'ears', 'hair', 'mouth', 'eye_white', 'eye_glint', 'eye_pupil', 'brows', 'top', 'armL', 'armR', 'handL', 'handR', 'buttons')
LAPEL = [(0.612, 0.006, 0), (0.64, 0.022, 0), (0.67, 0.038, 0), (0.70, 0.052, 0), (0.725, 0.064, 0.004), (0.742, 0.074, 0.016),
         (0.750, 0.19 * 0.40 * HH, 0.034), (0.759, 0.050, 0.008), (0.775, 0.046, 0), (0.797, 0.038, 0)]   # (height, width, tip rise)


def jrows(sweep):           # (z, rx, ry, half front gap left, right): open blazer; sweep = left front pushed back by the pocket hand
    gl = (78, 78, 74, 30) if sweep else (15, 14, 12, 11)
    base = [(0.36 * HH + 0.006, 0.128, 0.104, 15), (0.478, 0.126, 0.101, 14), (0.54, 0.125, 0.099, 12), (0.60, 0.126, 0.097, 11),
            (0.68, 0.150, 0.104, 14), (0.74, 0.178, 0.106, 18), (0.785, 0.176, 0.092, 24), (0.806, 0.125, 0.068, 42), (0.816, 0.070, 0.058, 62)]
    return [(z, rx, ry, gl[i] if i < 4 else g, g) for i, (z, rx, ry, g) in enumerate(base)]


def beard_mat(hair):        # the hair material itself, plus only an alpha from 'dens' (feathered edge): one colour under any light
    m = bpy.data.materials.get('hero_beard5')
    if m:
        return m
    m = hair.copy()
    m.name = 'hero_beard5'
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    hsv = next(n for n in N if n.type == 'HUE_SAT')     # hair's shader; one lighter base: the beard faces down, out of the sun
    hsv.inputs['Color'].default_value, hsv.inputs['Saturation'].default_value = lin(BEARD), 0.8
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    dens = N.new('ShaderNodeAttribute')
    dens.attribute_name = 'dens'
    mix = N.new('ShaderNodeMixShader')
    L.new(dens.outputs['Fac'], mix.inputs['Fac'])
    L.new(N.new('ShaderNodeBsdfTransparent').outputs['BSDF'], mix.inputs[1])
    L.new(b.outputs['BSDF'], mix.inputs[2])
    L.new(mix.outputs['Shader'], out.inputs['Surface'])
    return m


def make_hero(origin=(0, 0, 0), heading_deg=0, scale=TOWN_SCALE, pose='stand'):
    assert pose in POSES, pose
    walk, arms = pose == 'walk', POSES[pose]
    spec = dict(name='hero', pose='walk' if walk else 'stand', relax=True, skin=SKIN, hair='short', hair_col=HAIR, head=HR,
                top='shirt', top_col=OLIVE, open=True, tee_col=CREAM, hem=0.44, sleeve=0.74,
                legs='trousers', legs_col=TROUSER, shoe_col=SHOE, arms=('hang', 'hang'), head_yaw=HEAD_YAW)
    root = pp.make_person(spec, origin, heading_deg, scale)     # used: legs, shoes, shirt body; the rest is rebuilt below
    for ob in list(root.children):
        if ob.name.split('.')[1] in DROP:
            d = ob.data
            bpy.data.objects.remove(ob)
            (bpy.data.curves if isinstance(d, bpy.types.Curve) else bpy.data.meshes).remove(d)
    # the same torso frame as people.make_person (copied: it is local to that function)
    lean = (lambda z: 0.03 + 0.07 * max(0.0, z - 0.5)) if walk else (lambda z: 0.03 * max(0.0, z - 0.5))
    yaw_at = (lambda z: -6 + 16 * sstep(0.5, 0.8, z)) if walk else (lambda z: 0.0)

    def tors(z, l, f=0.0):
        y = R(yaw_at(z))
        return P(lean(z) + f * math.cos(y) - l * math.sin(y), l * math.cos(y) + f * math.sin(y), z)

    extra = {}

    def add(name, bm, m, voxel=0.0, smooth=0, solid=0.0, local=False, subsurf=0):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('hero.' + name)
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.materials.append(m)
        ob = bpy.data.objects.new('hero.' + name, me)
        bpy.context.scene.collection.objects.link(ob)
        if solid:
            md = ob.modifiers.new('solid', 'SOLIDIFY')
            md.thickness, md.offset = solid, 1.0
        if voxel:
            md = ob.modifiers.new('fuse', 'REMESH')
            md.mode, md.voxel_size, md.use_smooth_shade = 'VOXEL', voxel, True
        if subsurf:
            ob.modifiers.new('sub', 'SUBSURF').levels = subsurf
        if smooth:
            md = ob.modifiers.new('relax', 'SMOOTH')
            md.factor, md.iterations = 0.5, smooth
        if ob.modifiers:    # plain meshes, like people.py
            bpy.context.view_layer.update()
            new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            ob.modifiers.clear()
            ob.data = new
            bpy.data.meshes.remove(me)
        if not local:
            ob.parent = root
        extra[name] = ob
        return ob

    M_TOP = clay('suit', OLIVE, bump=0.03, var=0.03, **{k: v for k, v in CLOTH.items() if k != 'bump'})     # smooth cloth, no weave
    M_LEG = clay('legs', TROUSER, weave='plain', wscale=80, var=0.04, **CLOTH)      # cache hit: the trousers' own material
    M_HAIR = clay('hair', HAIR, 0.7, bump=0.05, var=0.04, fine=160)
    M_SKIN = clay('skin', SKIN, 0.6, bump=0.04, var=0.03, sss=0.12, fine=500)
    M_CREAM = clay('collar', CREAM, var=0.02, **CLOTH)

    # ---------------- head: people.py's skull, nose, neck and ears, upright (its 4 degree roll tilted mouth and brows)
    MH = Matrix.Translation(P(lean(0.95) + 0.004, 0, CHIN + HCB)) @ Matrix.Rotation(R(HEAD_YAW), 4, 'Z')
    H = lambda p: MH @ (p * HS)
    bm = bmesh.new()
    for v in bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)['verts']:
        v.co = hdir1(v.co.normalized()) * HS
    blob(bm, hs1(0, -9, 1.03) * HS, Vector((0.0095, 0.012, 0.012)) * HS)
    bmesh.ops.transform(bm, matrix=MH, verts=bm.verts)
    loft(bm, [ring(P(lean(0.79), 0, 0.785), 0.038), ring(P(lean(0.83) + 0.002, 0, 0.83), 0.035), ring(MH.translation - Vector((0, 0, 0.06 * HS)), 0.035)])
    add('head', bm, M_SKIN, voxel=0.004, smooth=4)
    bm = bmesh.new()
    for sg in (-1, 1):
        blob(bm, H(hs1(sg * 90, -5)), Vector((0.011, 0.012, 0.0133)) * HS, MH.to_3x3().to_4x4())
    add('ears', bm, M_SKIN)

    def shell(name, m, kfn, seg=96, rg=72, attrs=()):   # raised mass on the head: the skull pushed out by kfn; under the skin where kfn < 0
        bm = bmesh.new()
        lay = {a_: bm.verts.layers.float.new(a_) for a_ in attrs}     # kfn returns (k, {attr: value}) when attrs are named
        for v in bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rg, radius=1.0)['verts']:
            d = v.co.normalized()
            k_ = kfn(d, math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(max(-1.0, min(1.0, d.z)))))
            if attrs:
                k_, at = k_
                for a_, x_ in at.items():
                    v[lay[a_]] = x_
            v.co = H(hdir1(d, 1 + k_))
        return add(name, bm, m)

    # ---------------- hair: a tight fade on the sides and nape, a scalp layer, and curl clusters of mixed size on top
    low = lambda a: pw([(0, 34), (35, 32), (55, 25), (75, 19), (110, 17), (150, 2), (180, -6)], a)       # lower edge of the curls
    fade_lo = lambda a: pw([(0, 99), (58, 99), (63, 18), (70, 10), (80, 2), (100, 2), (108, -22), (140, -32), (180, -34)], a)
    shell('fade', M_HAIR, lambda d, ph, el: -0.03 + 0.042 * sstep(-1.5, 2.5, el - fade_lo(abs(ph))), 192, 128)     # one hair colour
    shell('scalp', M_HAIR, lambda d, ph, el: -0.03 + 0.05 * sstep(-2.0, 2.0, el - low(abs(ph))), 192, 128)
    bm = bmesh.new()
    # 10 flattened S-lobes (3 overlapping discs each) on the top only; sides and back stay the thin shells above
    for ph, el, turn, s_ in ((-60, 47, 10, 1.0), (-22, 52, -8, 1.05), (17, 51, 12, 1.0), (55, 47, -10, 1.0), (-84, 38, 70, 0.9), (84, 38, -70, 0.9),
                             (-35, 74, 40, 1.1), (30, 76, -35, 1.1), (-135, 52, 60, 1.0), (135, 52, -60, 1.0)):
        c0 = hs1(ph, el)
        n = c0.normalized()
        t0 = Vector((0, 0, 1)).cross(n)
        t0 = (t0 if t0.length > 1e-4 else Vector((1, 0, 0))).normalized()
        b0 = n.cross(t0)
        t = t0 * math.cos(R(turn)) + b0 * math.sin(R(turn))
        b = n.cross(t)
        for a_, w_, r_ in ((-0.019, -0.004, 0.025), (0.003, 0.005, 0.023), (0.022, -0.002, 0.018)):
            p = hdir1((c0 + (t * a_ + b * w_) * s_).normalized(), 1.07)
            nn = p.normalized()
            tt = (t - nn * t.dot(nn)).normalized()
            blob(bm, p, (r_ * s_, r_ * 0.8 * s_, 0.014 * s_), axes(tt, nn.cross(tt), nn))
    for el_, n_, ph0, off in CURL_ROWS:     # tight curl clumps over the lobes: the dark gaps between them read as curly
        for i in range(n_):
            p = hdir1(hs1(-ph0 + 2 * ph0 * i / (n_ - 1) + off, el_), CURL_K)
            nn = p.normalized()
            tt = Vector((0, 0, 1)).cross(nn).normalized()
            blob(bm, p, (CURL_R, CURL_R, 0.8 * CURL_R), axes(tt, nn.cross(tt), nn))
    curls = add('curls', bm, M_HAIR, voxel=0.003 / HS, smooth=CURL_SM, local=True)
    vs = curls.data.vertices     # fit the mass to the measured silhouette: half width HAIR_W, top at HAIR_Z (head units)
    sx, sz = HAIR_W / max(abs(v.co.x) for v in vs), (HAIR_Z - BROW_Z) / (max(v.co.z for v in vs) - BROW_Z)
    for v in vs:
        v.co.x *= sx
        if v.co.z > BROW_Z:
            v.co.z = BROW_Z + (v.co.z - BROW_Z) * sz
    wide = max(vs, key=lambda v: abs(v.co.x)).co.z
    curls.data.transform(MH @ Matrix.Scale(HS, 4))
    curls.parent = root
    bm = bmesh.new()    # fringe: three rounded curls, bottoms 0.15 / 0.25 / 0.20 BC above the brows (lowest >= 0.12, mean 0.20)
    FRINGE = ((-0.30, 0.15, 1), (0.03, 0.25, -1), (0.34, 0.20, 1))
    for x0, f_, sg in FRINGE:
        c_ = face1(x0 * A1, BROW_Z + f_ * BC + 0.010, 1.022)
        nrm = c_.normalized()
        tx = Vector((0, 0, 1)).cross(nrm).normalized()
        up = nrm.cross(tx)
        tl = math.radians(18 * sg)      # each lock leans a little, alternating
        tx, up = tx * math.cos(tl) + up * math.sin(tl), up * math.cos(tl) - tx * math.sin(tl)
        blob(bm, H(c_), Vector((0.015, 0.0045, 0.010)) * HS, MH.to_3x3().to_4x4() @ axes(tx, nrm, up))
    add('fringe', bm, M_HAIR)

    # ---------------- beard, "Italian" lined: straight cheek line, narrow sideburns, edge under the jaw, thin moustache joined to the chin
    VM = (BROW_Z - hs1(0, MOUTH_EL).z) / BC     # mouth level below the brows, of BC (about 0.60)

    A30 = solve(lambda p_: hs1(p_, MOUTH_EL).x / (2 * A1) - 0.30, 0, 90)      # where the cheek line leaves the front (0.30 W)

    def smax(x, y, k=0.03):     # smooth union: fillets the sideburn / cheek-line corner
        h_ = max(k - abs(x - y), 0.0) / k
        return max(x, y) + h_ * h_ * k / 4

    def beard_k(d, ph, el):     # regions as signed distances (+ inside) in W (face width) across and F (BC) down from the brows
        a, p = abs(ph), hdir1(d)
        if a > 92:
            return -0.02, {'dens': 0.0}
        u, v = abs(p.x) / (2 * A1), (BROW_Z - p.z) / BC
        jaw = ((0.012 - 0.042 * (-0.015 - p.z) / (C1 - 0.015)) - p.y) / BC       # clean edge just under the jaw
        # cheek line: smooth in angle on the side (0.62 F at 0.30 W up to 0.50 F at the sideburn), and on the front it holds 0.62 F
        # to 0.16 W, then rises to the chin band 0.02 F under the soul patch (bare notches beside the soul patch)
        line = pw([(A30, 0.62), (72, 0.50)], a) if a >= A30 else 0.62 + (VM + 0.10 - 0.62) * sstep(0.115, 0.095, u)
        cheek = min(v - line, (pw([(-50, 60), (-15, 78)], el) - a) * 0.014)      # rear edge: a diagonal rising back into the sideburn
        q = min(1.0, u / 0.25)
        mb = VM - 0.02 + 0.075 * q ** 1.6                                            # moustache: one filled chevron 0.46 W, 0.08 F seen
        mous = min(v - (mb - 0.11 + 0.03 * q), mb + 0.07 * sstep(0.55, 0.95, q) - v, 0.25 - u)   # tips droop into the cheek beard: no bare gap                  # (0.11 drawn: the feather eats 0.03), tips drooping into the cheek beard
        soul = min(0.085 - u, v - (VM + 0.01), VM + 0.07 - v)                      # soul patch 0.15 W x 0.04 F seen (feather eats 0.015) right under the lip
        sb = min(a - 71, 80 - a, 14 - el, el + 34) * 0.014                         # sideburn 0.06 W, from the cheek diagonal up under the side hair
        sd = min(smax(smax(cheek, sb, 0.08), max(mous, soul)), jaw)     # wide fillet at the sideburn join: no spikes
        t = 0.011 + 0.004 * sstep(0.80, 0.90, v)                                   # chin band a touch fuller; shell <= 0.01 W
        if sb > cheek:
            t = 0.011 - 0.007 * sstep(-14, 12, el)
        k = -0.02 + sstep(-0.010, 0.0, sd) * 0.0215 + sstep(0.0, 0.03, sd) * t     # rises just above the skin before it shows
        return k, {'dens': sstep(0.0, 0.022, sd)}                    # feathered edge: alpha ramps over 0.022

    shell('beard', beard_mat(M_HAIR), beard_k, seg=256, rg=192, attrs=('dens',))
    bm = bmesh.new()    # closed soft smile, level, between moustache and soul patch
    loft(bm, [ring(H(hs1(MOUTH_PH * i / 6, MOUTH_EL - 0.8 + 2.4 * (i / 6) ** 2, 1.006)), (0.0027 - 0.0009 * (i / 6) ** 2) * HS) for i in range(-6, 7)], seg=8, sub=2)
    add('mouth', bm, clay('mouth', '#8A3F38', 0.7, bump=0, var=0))
    bm = bmesh.new()    # eyes: small dark dots, no whites
    for sg in (-1, 1):
        p = face1(sg * 0.40 * A1, EYE_Z + EYE_UP * BC, 1.004)
        nrm = p.normalized()
        tx = Vector((0, 0, 1)).cross(nrm).normalized()
        blob(bm, H(p), Vector((EYE_DOT, 0.035 * A1, EYE_DOT)) * HS, MH.to_3x3().to_4x4() @ axes(tx, nrm, nrm.cross(tx)))
    add('eyes', bm, clay('eye', '#0E0B0A', 0.35, bump=0, var=0))
    bm = bmesh.new()    # brows: flat, thick, low
    for sg in (-1, 1):
        loft(bm, [ring(H(face1(sg * x * A1, BROW_Z - BROW_DN * BC + (0.025 * BC if sg > 0 else 0), 1.012)), r_ * BC * HS) for x, r_ in ((0.15, 0.022), (0.26, 0.025), (0.40, 0.025), (0.51, 0.023), (0.59, 0.017))], seg=10)
    add('brows', bm, M_HAIR)

    # ---------------- arms: shoulder, elbow, wrist; hand frame (fingers, back of hand, curl)
    def arm(sg, act):
        S = tors(0.776, sg * SH_L)
        if act == 'wave':       # elbow out at shoulder height, forearm up, palm to the viewer
            E = S + P(0.0, sg, 0.10).normalized() * UA
            return S, E, E + P(0.04, sg * 0.12, 1).normalized() * FA, None, P(-1, 0, 0), 0.25
        if act == 'pocket':     # hand in the trouser pocket: fingers run down into the hip
            E, W = pp.ik(S, tors(0.548, sg * 0.100, 0.046), UA, FA, P(-1, sg * 0.5, 0))     # sunk to the knuckles
            return S, E, W, P(-0.25, -sg * 0.5, -1), P(0.3, sg, 0), 0.6
        f, l, u = OFF[act]
        E, W = pp.ik(S, S + P(f, sg * l, u).normalized() * math.sqrt(UA * UA + FA * FA + 2 * UA * FA * math.cos(R(20))), UA, FA, P(-1, 0, 0))
        return S, E, W, None, P(1.0, sg * 0.6, 0), 1.5    # relaxed curl ~25 deg; back of the hand turned a little forward, out of its own shade

    def hand(bm, W, ydir, zdir, curl, flip):    # people.py's mitten with a 1.5x thicker palm and separated, round-tipped fingers
        k, y = pp.HAND_K, ydir.normalized()
        z = (zdir - y * zdir.dot(y)).normalized()
        x = y.cross(z) * (-1 if flip else 1)
        Tt = lambda px, py, pz: W + (x * px + y * py * pp.HAND_KY + z * pz) * k
        blob(bm, Tt(0, 0.040, 0), (0.034 * k, 0.046 * k * pp.HAND_KY, 0.024 * k), axes(x, y, z))
        sk = 1.0 if curl == 0.6 else 0.15       # hanging / waving hand: fingers together, not splayed
        for fx_, ln, sp in ((-0.027, 0.93, -0.006 * sk), (-0.009, 1.0, -0.002 * sk), (0.009, 1.0, 0.002 * sk), (0.027, 0.95, 0.006 * sk)):
            loft(bm, [ring(Tt(fx_, 0.05, 0), 0.0088 * k), ring(Tt(fx_ + sp * 0.6, 0.07 + 0.03 * ln, -0.007 * curl), 0.0088 * k),
                      ring(Tt(fx_ + sp, 0.07 + 0.05 * ln, -0.024 * curl), 0.0082 * k)], side=x, seg=12)
        th = ((0.024, 0.016, -0.004), (0.040, 0.044, -0.012), (0.046, 0.072, -0.020)) if curl == 0.6 else \
             ((0.024, 0.016, -0.004), (0.052, 0.040, -0.012), (0.074, 0.066, -0.020))    # pocket hand: thumb lies down along the pocket edge
        loft(bm, [ring(Tt(*th[0]), 0.0125 * k), ring(Tt(*th[1]), 0.0115 * k), ring(Tt(*th[2]), 0.010 * k)], side=z, seg=12)

    # ---------------- blazer: smooth open torso sheet and straight sleeves in one skin; square shoulders
    ROWS = jrows(pose == 'stand')
    rad = lambda z, i: pw([(r[0], r[i]) for r in ROWS], z)
    surf = lambda z, l, out=0.008: tors(z, l, rad(z, 2) * math.sqrt(max(0.06, 1 - (l / rad(z, 1)) ** 2)) + out)
    edge = lambda z, sg: rad(z, 1) * math.sin(R(rad(z, 3 if sg > 0 else 4)))        # the front edge's side offset
    bt, bc, bw, bf, bd = (bmesh.new() for _ in range(5))
    bhs = {1: bmesh.new(), -1: bmesh.new()}
    loft(bt, [ring(tors(z, 0, 0.016 * sstep(0.52, 0.45, z)), rx, ry, yaw_at(z), -90 + gl, 270 - gr) for z, rx, ry, gl, gr in ROWS], seg=48, open_=True, sub=6)
    for sg, act in zip((1, -1), arms):
        S, E, W, ydir, zdir, curl = arm(sg, act)
        d, hinge = W - E, (E - S).cross(W - E)
        hinge = hinge if hinge.length > 1e-5 else (E - S).orthogonal()
        loft(bt, [ring(S + Vector((-sg * 0.030, 0, -0.012)), 0.030), ring(S - Vector((0, 0, 0.004)), SLV), ring(S.lerp(E, 0.5), 0.040), ring(E, 0.038),
                  ring(E + d * 0.5, 0.036), ring(E + d * 0.84, 0.0345)], side=hinge, cap='flat')
        loft(bc, [ring(E + d * q, 0.0335) for q in (0.80, 0.87, 0.925)], cap='flat')         # 1 cm of shirt cuff below the sleeve
        bh = bhs[sg]
        loft(bh, [ring(E + d * 0.85, 0.024), ring(W, 0.023), ring(W + d.normalized() * 0.02, 0.023)], side=hinge)
        hand(bh, W, ydir or d, zdir, curl, sg < 0)
        if sg > 0:  # watch on the left wrist: brown strap, steel case, black dial on the back-of-hand side
            loft(bw, [ring(E + d * q, 0.0285) for q in (0.945, 0.972, 1.0)], cap='flat')
            y = d.normalized()
            o = (zdir - y * zdir.dot(y)).normalized()
            rot = axes(o, y, o.cross(y))
            blob(bf, E + d * 0.972 + o * 0.028, (0.006, 0.019, 0.019), rot)
            blob(bd, E + d * 0.972 + o * 0.0305, (0.005, 0.015, 0.015), rot)
    top = add('top', bt, M_TOP, voxel=0.003, smooth=3, solid=0.006)
    add('hand_l', bhs[1], M_SKIN)     # the face's own skin
    add('hand_r', bhs[-1], M_SKIN if arms[1] != 'hang' else clay('skin_hand', SKIN_HAND, 0.6, bump=0.04, var=0.03, sss=0.12, fine=500))
    add('shirt_cuffs', bc, M_CREAM)
    add('watch_strap', bw, clay('strap', STRAP, 0.5, bump=0.08, var=0.03))
    add('watch_case', bf, clay('steel', STEEL, 0.3, bump=0, var=0))
    add('watch_dial', bd, clay('dial', DIAL, 0.3, bump=0, var=0))

    bm = bmesh.new()    # peak lapels: widening to a tip that points up about 25 degrees, gorge, collar part
    for sg in (-1, 1):
        g = [[bm.verts.new(surf(z + up * c / 8, sg * (edge(z, sg) - 0.006 + w * c / 8), 0.010)) for c in range(9)] for z, w, up in LAPEL]
        for ra, rb in zip(g, g[1:]):
            for c in range(8):
                bm.faces.new((ra[c], ra[c + 1], rb[c + 1], rb[c]))
    add('lapels', bm, M_TOP, solid=0.008, subsurf=2)     # one smooth bevelled slab; voxel remesh of the thin slab tore its edges
    bm = bmesh.new()    # two dark buttons on the right front
    for z in (0.585, 0.535):
        blob(bm, surf(z, -(edge(z, -1) + 0.016), 0.011), (0.009, 0.004, 0.009))
    add('jbuttons', bm, clay('button', BUTTON, 0.4, bump=0, var=0))
    bm = bmesh.new()    # pocket square: a folded cloth panel, three soft points above the welt, its base tucked under the jacket
    top_ = lambda t: pw([(0, 0.006), (0.18, 0.011), (0.33, 0.007), (0.52, 0.015), (0.70, 0.008), (0.84, 0.012), (1, 0.005)], t)   # points 0.7-1.5 cm up
    g = [[bm.verts.new(surf(0.692 + (top_(c / 12) + 0.008) * r / 4, 0.131 - 0.017 + 0.034 * c / 12, 0.009 + 0.004 * r / 4)) for c in range(13)] for r in range(5)]
    for ra, rb in zip(g, g[1:]):
        for c in range(12):
            bm.faces.new((ra[c], ra[c + 1], rb[c + 1], rb[c]))
    add('pocket_square', bm, clay('square5', BEIGE, 0.8, bump=0, var=0.02), solid=0.003, subsurf=2)
    tee = lambda z, l, out: tors(z, l, pw([(r[0], r[2]) for r in pp.TEE], z) * math.sqrt(max(0.06, 1 - (l / pw([(r[0], r[1]) for r in pp.TEE], z)) ** 2)) + out)
    VB = CHIN - 0.08 * HH     # skin seen from the chin to the V tip: 0.08 of the height
    bm = bmesh.new()    # skin in the open collar: a V 0.08 of the height deep, lying on the shirt
    g = [[bm.verts.new(tee(z, w * c / 2, 0.004)) for c in (-2, -1, 0, 1, 2)] for z, w in ((0.824, 0.034), (0.824 - (0.824 - VB) * 0.3, 0.026), (0.824 - (0.824 - VB) * 0.65, 0.014), (VB, 0.002))]
    for ra, rb in zip(g, g[1:]):
        for c in range(4):
            bm.faces.new((ra[c], ra[c + 1], rb[c + 1], rb[c]))
    add('neck_v', bm, M_SKIN, solid=0.003)
    bm = bmesh.new()    # shirt collar: people's neckline band opened 40 degrees each side, its front ends pulled down into points
    loft(bm, [ring(tors(0.817, 0), 0.068, 0.063, 0, -50, 230), ring(tors(0.828, 0), 0.052, 0.050, 0, -50, 230),
              ring(tors(0.841, 0), 0.043, 0.042, 0, -50, 230)], seg=40, open_=True)
    c0 = tors(0.817, 0)
    for v in bm.verts:
        e = sstep(0.030, 0.058, c0.y - v.co.y) * sstep(0.832, 0.817, v.co.z)
        v.co += Vector((0, -0.006, -0.026)) * e
    add('collar', bm, M_CREAM, solid=0.005)

    # ---------------- trousers to the shoe with one break (people's stop above the ankle)
    # shortcut: people.py's ankle and knee points are local to make_person, copied here; read them from the spec if it ever exposes them
    if walk:
        zmin = min((Matrix.Rotation(R(185), 4, 'Z') @ Matrix.Rotation(R(-55), 4, 'X') @ (Vector(q) - Vector((0, -0.008, 0.075)))).z + 0.135
                   for q in ((0, -0.05, 0), (0, 0.114, 0), (0.035, 0.07, 0), (-0.035, 0.07, 0)))
        LEGS = ((P(0.140, 0.068, 0.075), P(0.105, 0.064, 0.300)), (P(-0.165, -0.080, 0.135 - zmin), P(-0.005, -0.070, 0.298)))
    else:
        kz = 0.075 + (0.53 - 0.075) * 0.4945
        LEGS = ((P(0.030, 0.070, 0.075), P(0.030, 0.066, kz)), (P(0.012, -0.083, 0.075), P(0.052, -0.073, kz - 0.006)))
    bm = bmesh.new()
    for A, K in LEGS:
        sh = (K - A).normalized()
        loft(bm, [ring(A + sh * 0.080, 0.0445), ring(A + sh * 0.046 + P(0.004, 0, 0), 0.0475), ring(A + sh * 0.022 - P(0.002, 0, 0), 0.0435),
                  ring(A + sh * 0.004, 0.0455)], cap='flat')
    add('trouser_ends', bm, M_LEG)

    bm = bmesh.new()    # accent ground ring, 1.6 x the shoulder width across, flat on the ground
    ro, ri = 0.256 * HH, 0.236 * HH
    cs = [(math.cos(R(i * 3)), math.sin(R(i * 3))) for i in range(120)]
    vo, vi = [bm.verts.new((ro * c, ro * s_, 0.002)) for c, s_ in cs], [bm.verts.new((ri * c, ri * s_, 0.002)) for c, s_ in cs]
    for i in range(120):
        bm.faces.new((vo[i], vo[i - 1], vi[i - 1], vi[i]))
    add('ring', bm, clay('accent', ACCENT, 0.6, bump=0, var=0), solid=0.002)

    # ---------------- size and measures (body units; head ratios in head units)
    tv = [v.co for v in top.data.vertices]
    hz = max(v.co.z for v in curls.data.vertices)
    root.scale = (TALLER * scale / hz,) * 3             # TALLER x a people.py adult of this scale, in every pose
    sh_ = [c.x for c in tv if c.z > 0.74]
    root['taller'], root['head_ratio'], root['head_c'] = TALLER, 2 * HCB / hz, list(MH.translation)
    root['m'] = dict(hair_w=HAIR_W / A1, hair_up=(HAIR_Z - BROW_Z) / BC, hair_fit_x=sx, hair_fit_z=sz, widest_above_brow=(wide - BROW_Z) / BC,
                     head=2 * HCB / hz, shoulders=(max(sh_) - min(sh_)) / hz, hem=min(c.z for c in tv) / hz, v_depth=(CHIN - VB) / hz,
                     lapel=LAPEL[6][1] / (max(sh_) - min(sh_)), lapel_deg=math.degrees(math.atan2(LAPEL[6][2], LAPEL[6][1])),
                     chin_depth=(hs1(0, -47.0).z + C1) / BC, mouth_w=hs1(MOUTH_PH, MOUTH_EL).x / A1, eye_d=EYE_R / A1, eye_gap=0.40,
                     brow_eye=(BROW_Z - EYE_Z) / BC, brow_gap=(BROW_Z - EYE_Z - EYE_R) / BC - 0.025, brow_thick=2 * 0.025,
                     fringe_low=min(f_ for _, f_, _ in FRINGE), fringe_mean=sum(f_ for _, f_, _ in FRINGE) / 3, mouth_v=VM, head_hair=HCB * (1 + HAIR_Z / C1) / hz, height=hz)
    root['parts'] = {'top': top.name, 'legs': root['parts']['legs'], 'hair': curls.name, 'skin': extra['head'].name, 'shoe': root['parts']['shoe']}
    root['hero_parts'] = {k: ob.name for k, ob in extra.items()}
    return root


# ================================================================ test renders (only when run as a script)
if __name__ == '__main__':
    import numpy as np
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [size] [main|head|small]"
    OUT, SAMPLES = a[0], int(a[1]) if len(a) > 1 else 64
    SIZE, MODE = int(a[2]) if len(a) > 2 else 1200, a[3] if len(a) > 3 else 'main'
    assert MODE in ('main', 'head', 'small')
    SMALL = MODE == 'small'

    # ---------------- render (copied unchanged from people.py)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != 'CPU'
    assert any(d.use for d in prefs.devices), "no OptiX GPU device (CPU fallback not allowed)"
    sc.cycles.device = 'GPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception:
        pass
    sc.cycles.max_bounces = 10
    sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = 'AgX'
    for look in ('AgX - Very High Contrast', 'Very High Contrast'):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            pass
    RX = RY = 600 if SMALL else SIZE
    if MODE == 'head':
        RX = 2 * SIZE
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RX, RY, 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = OUT
    sc.view_settings.exposure = -0.12  # no grade on the PNG

    EL, AZ = (R(35), R(-45)) if SMALL else (R(12), R(-66))  # shared town camera / people.py's 3/4 front line-up
    VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))
    RIGHT = Vector((-math.sin(AZ), math.cos(AZ), 0))
    UP = VIEW.cross(RIGHT) * -1 if VIEW.cross(RIGHT).z < 0 else VIEW.cross(RIGHT)
    BACK = Vector((-math.cos(AZ), -math.sin(AZ), 0))

    # ---------------- figures. The sun throws shadows towards (+0.73, +0.68): the big one stands last in the row
    BIG, SML, Z0 = 2.4, 0.7, 0.0 if SMALL else 0.03
    F = {}      # label -> (root, scale)
    if SMALL:
        pa, ph_ = RIGHT * 0.22 + BACK * 0.13, RIGHT * -0.22 + BACK * -0.13
        F['A'] = (pp.make_person('A', (pa.x, pa.y, 0), 10, TOWN_SCALE), TOWN_SCALE)
        F['hero'] = (make_hero((ph_.x, ph_.y, 0), 20, TOWN_SCALE, 'stand'), TOWN_SCALE)
    else:
        F['hero'] = (make_hero((1.10, 0, Z0), -15, BIG, 'stand'), BIG)
        if MODE == 'head':      # pure side profile (heading -86 puts the turned head square to the camera), left of the 3/4 head
            ps = Vector((1.10, 0, Z0)) - RIGHT * 0.5 * BIG
            F['side'] = (make_hero(ps, -86, BIG, 'stand'), BIG)
        if MODE == 'main':
            F['A'] = (pp.make_person('A', (-1.56, 0, Z0), -30, SML), SML)
            F['wave'] = (make_hero((-1.15, 0, Z0), -15, SML, 'wave'), SML)
            F['walk'] = (make_hero((-0.74, 0, Z0), -30, SML, 'walk'), SML)
            F['back'] = (make_hero((-0.33, 0, Z0), 160, SML, 'stand'), SML)
            F['side'] = (make_hero((0.08, 0, Z0), -86, SML, 'stand'), SML)

    def box(name, m, c, size):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        bmesh.ops.translate(bm, vec=c, verts=bm.verts)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        return ob

    if SMALL:   # the paving colour of diorama_mcd.py (M_PAVER base #CFC6B6, roughness 0.78)
        box('paving', clay('paver', '#CFC6B6', 0.78, bump=0.2, var=0.03, fine=140), (0, 0, -0.02), (6.0, 6.0, 0.04))
    else:
        box('plinth', clay('plinth', '#CFCBC3', 0.75, bump=0.25, var=0.04, fine=120), (0, 0.45, 0.015), (4.3, 2.2, 0.03))

    bpy.context.view_layer.update()
    xs, ys = [], []
    for r_, _ in F.values():
        for ob in r_.children:
            for c in ob.bound_box:
                w_ = ob.matrix_world @ Vector(c)
                xs.append(w_.dot(RIGHT)); ys.append(w_.dot(UP))
    cd = bpy.data.cameras.new('cam')
    cd.type, cd.clip_end = 'ORTHO', 100
    cam = bpy.data.objects.new('cam', cd)
    if SMALL:
        cd.ortho_scale, tgt, dist = 3.5, Vector((0, 0, 0.5)), 14
        sc.render.use_border = sc.render.use_crop_to_border = True      # the centre 300 px of the 600 px town frame
        sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = 0.25, 0.75, 0.17, 0.67
    elif MODE == 'head':
        hc = sum((F[k][0].matrix_world @ Vector(F[k][0]['head_c']) for k in ('hero', 'side')), Vector()) / 2
        cd.ortho_scale, tgt, dist = 1.0 * BIG, RIGHT * hc.dot(RIGHT) + UP * (hc.dot(UP) - 0.045 * BIG), 10
    else:
        cd.ortho_scale = 1.06 * max(max(xs) - min(xs), max(ys) - min(ys))
        tgt, dist = RIGHT * (max(xs) + min(xs)) / 2 + UP * (max(ys) + min(ys)) / 2, 10
    cam.location = tgt + VIEW * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam

    # ---------------- backdrop: the shared cool-to-warm vertical gradient (copied)
    fm = bpy.data.materials.new('backdrop')
    fm.use_nodes = True
    N, L = fm.node_tree.nodes, fm.node_tree.links
    fb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    fb.inputs['Roughness'].default_value = 0.9
    dot = N.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], dot.inputs[0])
    dot.inputs[1].default_value = BACK
    mr = N.new('ShaderNodeMapRange')
    if SMALL:
        g0, g1 = -2.96 * 0.70711, 5.67 * 0.70711
    else:
        g0, g1 = [(s_ * cd.ortho_scale * RY / RX / 2 - tgt.dot(UP)) / math.sin(EL) for s_ in (-1, 1)]
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = g0, g1
    L.new(dot.outputs['Value'], mr.inputs['Value'])
    gm = N.new('ShaderNodeMixRGB')
    gm.inputs['Color1'].default_value, gm.inputs['Color2'].default_value = lin('#9FA9BA'), lin('#7897BC')
    L.new(mr.outputs['Result'], gm.inputs['Fac'])
    L.new(gm.outputs['Color'], fb.inputs['Base Color'])
    box('floor', fm, (0, 0, -0.05 - (0.04 if SMALL else 0)), (80, 80, 0.1))

    # ---------------- light + world (copied unchanged)
    WORLD, SUN, FILL = 0.13, 7.3, 1.3
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = lin('#D8DADF')
    bg.inputs['Strength'].default_value = WORLD

    def kelvin(l, k, fallback):
        try:
            l.use_temperature, l.temperature = True, k
        except AttributeError:
            l.color = fallback

    def light(kind, loc, energy, color, size, target=(0, 0, 0.4), k=0):
        l = bpy.data.lights.new(kind, kind)
        l.energy, l.color = energy, color
        if k:
            l.color = (1, 1, 1)
            kelvin(l, k, color)
        l.angle = size
        ob = bpy.data.objects.new(kind, l)
        ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(ob)

    SUN_AZ = R(-137)
    light('SUN', (12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65), SUN, (1.0, 0.80, 0.60), R(18), k=4300)
    light('SUN', (1.5, -1.5, 7.5), FILL * 1.045, (1.0, 0.89, 0.75), R(60))
    X1 = 0.65
    _l = bpy.data.lights.new('shade_fill', 'AREA')
    _l.shape, _l.size, _l.size_y, _l.energy, _l.color = 'RECTANGLE', 8.0, 1.4, 620.0, (1.0, 1.0, 1.0)
    _o = bpy.data.objects.new('shade_fill', _l)
    _o.location = (X1 + 12, 1.0, 0.75)
    _o.rotation_euler = (Vector((X1, 1.0, 0.45)) - Vector(_o.location)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(_o)

    bpy.ops.render.render(write_still=True)
    assert os.path.exists(OUT), 'render did not write ' + OUT

    # ---------------- measure: colours read from the PNG at visible faces (people.py's method)
    def zspan(r_):
        zz = [(ob.matrix_world @ Vector(c)).z for ob in r_.children for c in ob.bound_box]
        return max(zz) - min(zz)

    h = F['hero'][0]
    print('MEASURE hero: ' + ' | '.join('%s %.3f' % kv for kv in h['m'].items()))
    if 'A' in F:
        print('MEASURE height / adult A: ' + ', '.join('%s %.3f' % (k, zspan(r_) / s_ / (zspan(F['A'][0]) / F['A'][1])) for k, (r_, s_) in F.items()))
    if MODE == 'main' or SMALL:
        from bpy_extras.object_utils import world_to_camera_view
        img = bpy.data.images.load(OUT)
        img.colorspace_settings.name = 'Non-Color'
        IW, IH = img.size
        px = np.array(img.pixels[:], dtype=np.float32).reshape(IH, IW, 4)[:, :, :3] * 255
        dg = bpy.context.evaluated_depsgraph_get()
        bx = (sc.render.border_min_x, sc.render.border_min_y) if SMALL else (0.0, 0.0)

        def sample(ob, k, n=1500):
            me, mw, out = ob.data, ob.matrix_world, []
            m3 = mw.to_3x3()
            for p in (me.polygons[i] for i in range(0, len(me.polygons), max(1, len(me.polygons) // n))):
                c, nn = mw @ p.center, (m3 @ p.normal).normalized()
                if nn.dot(VIEW) < 0.3 or sc.ray_cast(dg, c + nn * 0.0006 * k, VIEW)[0]:
                    continue
                v = world_to_camera_view(sc, cam, c)
                x, y = int((v.x - bx[0]) * RX), int((v.y - bx[1]) * RY)
                if 0 <= x < IW and 0 <= y < IH:
                    out.append(px[y, x])
            return np.array(out) if out else np.zeros((1, 3))

        kids = {ob.name.split('.')[1]: ob for ob in h.children if ob.type == 'MESH'}
        for lab, part in (('skin', 'head'), ('shirt', 'tee'), ('collar', 'collar'), ('hair', 'curls'), ('fade', 'fade'), ('beard', 'beard'), ('jacket', 'top'),
                          ('lapels', 'lapels'), ('hand_l', 'hand_l'), ('hand_r', 'hand_r'), ('trousers', 'legs'), ('shoe', 'shoeL_upper'), ('square', 'pocket_square'), ('strap', 'watch_strap')):
            c = sample(kids[part], F['hero'][1])
            v = c.max(axis=1)
            print('MEASURE %-8s n%4d median %s | lit %s | shade %s' % (lab, len(c), np.median(c, axis=0).astype(int),
                  c[v >= np.percentile(v, 70)].mean(axis=0).astype(int), c[v <= np.percentile(v, 30)].mean(axis=0).astype(int)))
        print('MEASURE px tall: ' + ', '.join('%s %d' % (k, round(zspan(r_) * math.cos(EL) / cd.ortho_scale * RX)) for k, (r_, _) in F.items()))
