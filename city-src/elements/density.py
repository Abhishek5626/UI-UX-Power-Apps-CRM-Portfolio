# City density pass (28 Dec, user: "the city feels EMPTY"). Called from city_fill.run after street life, outside the ground cache.
# 1 finds blank paved courts inside the blocks (top-down rays on a 0.5 m grid: first hit is paving at PAVE_Z, nothing on it)
#   and fills the biggest with a market row, a kids' cricket patch, small parks, chai stalls and fruit/veg carts, each with people;
# 2 pavement groups until the city has ~90 people; 3 parked cars, scooters and cycles along the kerbs; 4 traffic lights at the
# Main Street / Market Lane junctions; 5 round lush trees along the N-S streets; 6 three small boats on the sea.
# Everything repeated is a collection instance (streetlife._inst). Muted, stylised, own shapes (never the refs).
# Use: st = run(sc, root, mu, inners, boxes, life, ground_z, cross)   life = streetlife placed list (kind, x, y, r), appended to.
import math, random
import bpy, bmesh
from mathutils import Matrix, Vector
import numpy as np
import ground as G
from ground import lin, PAVE_Z
import layout_plan as L
import streetlife as SL

CELL = 0.5
VIEW, VIEW_C = (-140, -75, 90, 64), (-27, 20)   # features inside the overview frame (plan m), the busiest near its middle
PAVE_NAMES = ('gk_flag', 'gk_brick', 'gk_joint')
_MT = {}


def _m(name, hexc, rough=0.6, bevel=0.006, **kw):
    if name not in _MT or _MT[name].name not in bpy.data.materials:
        _MT[name] = G.mat('dn_' + name, lin(hexc), rough, bevel=bevel, **kw)
    return _MT[name]


def _emit(name, hexc, k):
    m = _m(name, hexc, 0.4, bevel=0.0)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value = lin(hexc)
    b.inputs['Emission Strength'].default_value = k
    return m


class _B:
    """Parts by material, plan metres in, world units out (x mu). finish() links one object per material."""

    def __init__(self, mu):
        self.mu, self.parts = mu, {}

    def bm(self, m):
        return self.parts.setdefault(m, bmesh.new())

    def box(self, m, x0, y0, z0, x1, y1, z1):
        u = self.mu
        G._prism(self.bm(m), [(x0 * u, y0 * u), (x1 * u, y0 * u), (x1 * u, y1 * u), (x0 * u, y1 * u)], z0 * u, z1 * u)

    def cyl(self, m, c, r, h, axis='z', seg=14, r2=None):   # c = centre of the base (z) / of the cylinder (x, y axes)
        u = self.mu
        rot = {'z': Matrix(), 'x': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'y': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]
        off = Vector((0, 0, h / 2 * u)) if axis == 'z' else Vector()
        bmesh.ops.create_cone(self.bm(m), cap_ends=True, segments=seg, radius1=r * u, radius2=(r if r2 is None else r2) * u, depth=h * u,
                              matrix=Matrix.Translation(Vector(c) * u + off) @ rot)

    def ball(self, m, c, r, sub=2, squash=1.0):
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r * self.mu)
        for v in b.verts:
            v.co.z *= squash
            v.co += Vector(c) * self.mu
        me = bpy.data.meshes.new('tmp'); b.to_mesh(me); b.free()
        self.bm(m).from_mesh(me); bpy.data.meshes.remove(me)

    def poly(self, m, rings):   # loft closed rings [(x, y, z), ..] of equal length, capped
        b = self.bm(m)
        vs = [[b.verts.new(Vector(p) * self.mu) for p in r] for r in rings]
        k = len(rings[0])
        for a, c in zip(vs, vs[1:]):
            for i in range(k):
                b.faces.new((a[i], a[(i + 1) % k], c[(i + 1) % k], c[i]))
        b.faces.new(vs[0][::-1]); b.faces.new(vs[-1])

    def finish(self, name, smooth=()):
        for m, b in self.parts.items():
            bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=1e-6)
            bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
            me = bpy.data.meshes.new(name + '_' + m.name); b.to_mesh(me); b.free(); me.materials.append(m)
            if m.name in smooth:
                me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(name + '_' + m.name, me))


# ---------------------------------------------------------------- templates (built at the origin; length along +X)
CAR_COLS = ['#8C9AA3', '#B9AE9C', '#7E4A43', '#5E6F7E', '#D9D4CA', '#6F7B5E']   # muted: slate, sand, oxide, steel, off-white, olive


def car(mu, col):
    b = _B(mu); body, glass, tyre, hub = _m('car_' + col, col, 0.35, 0.03), _m('glass', '#2B3440', 0.15), _m('tyre', '#26272A', 0.8), _m('hub', '#A7A9AB', 0.3)
    b.box(body, -1.85, -0.8, 0.22, 1.85, 0.8, 0.78)              # lower body
    b.box(body, -1.0, -0.7, 0.78, 0.85, 0.7, 1.32)               # cabin
    b.box(glass, -0.95, -0.72, 0.84, 0.8, 0.72, 1.24)            # side windows (glass proud of the cabin sides)
    b.box(glass, 0.85, -0.62, 0.84, 0.88, 0.62, 1.24)            # windscreen
    b.box(glass, -1.03, -0.62, 0.84, -1.0, 0.62, 1.24)           # rear window
    for x in (-1.2, 1.2):
        for y in (-0.72, 0.72):
            b.cyl(tyre, (x, y, 0.3), 0.3, 0.2, 'y'); b.cyl(hub, (x, y + (0.1 if y > 0 else -0.1), 0.3), 0.15, 0.02, 'y')
    b.box(_emit('tail', '#B0302A', 0.6), -1.87, -0.7, 0.55, -1.85, -0.45, 0.68); b.box(_emit('tail', '#B0302A', 0.6), -1.87, 0.45, 0.55, -1.85, 0.7, 0.68)
    b.finish('car', smooth=('dn_tyre',))


SCOOT_COLS = ['#C9C0B0', '#8FA58B', '#A8473E', '#4F6B84', '#D8B661']


def scooter(mu, col):
    b = _B(mu); body, dark, seat, chrome = _m('sc_' + col, col, 0.35, 0.02), _m('tyre', '#26272A', 0.8), _m('seat', '#3E3530', 0.6), _m('hub', '#A7A9AB', 0.3)
    for x in (-0.6, 0.62):
        b.cyl(dark, (x, 0, 0.2), 0.2, 0.1, 'y')
    b.box(body, -0.45, -0.2, 0.18, 0.5, 0.2, 0.26)                # floorboard
    b.box(body, 0.48, -0.22, 0.2, 0.58, 0.22, 0.9)                # leg shield
    b.box(body, -0.75, -0.21, 0.25, -0.2, 0.21, 0.62)             # rear cowl
    b.box(seat, -0.72, -0.17, 0.62, -0.22, 0.17, 0.72)            # seat
    b.box(chrome, 0.56, -0.025, 0.8, 0.61, 0.025, 1.1)            # steering column
    b.box(chrome, 0.56, -0.33, 1.08, 0.62, 0.33, 1.13)            # handlebar
    b.ball(body, (0.66, 0, 1.02), 0.09)                           # headlamp housing
    b.finish('scooter', smooth=('dn_tyre',))


def cycle(mu):
    b = _B(mu); frame, dark, seat = _m('cyc_frame', '#2F4A5C', 0.4, 0.0), _m('tyre', '#26272A', 0.8), _m('seat', '#3E3530', 0.6)
    for x in (-0.52, 0.52):
        b.cyl(dark, (x, 0, 0.34), 0.34, 0.04, 'y', seg=20); b.cyl(frame, (x, 0, 0.34), 0.29, 0.045, 'y', seg=20)
    for (x0, z0), (x1, z1) in (((-0.52, 0.34), (0.0, 0.36)), ((0.0, 0.36), (0.4, 0.8)), ((-0.15, 0.82), (0.4, 0.8)), ((-0.52, 0.34), (-0.15, 0.82)),
                               ((0.0, 0.36), (-0.15, 0.82)), ((0.52, 0.34), (0.42, 0.95))):
        n, ln = 8, math.hypot(x1 - x0, z1 - z0)   # tube as a thin box stepped along the bar
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            xa, za, xb, zb = x0 + (x1 - x0) * t0, z0 + (z1 - z0) * t0, x0 + (x1 - x0) * t1, z0 + (z1 - z0) * t1
            b.box(frame, min(xa, xb) - 0.02, -0.02, min(za, zb) - 0.02, max(xa, xb) + 0.02, 0.02, max(za, zb) + 0.02)
    b.box(seat, -0.25, -0.06, 0.84, -0.05, 0.06, 0.9); b.box(frame, 0.38, -0.25, 0.94, 0.44, 0.25, 0.98)
    b.finish('cycle', smooth=('dn_tyre',))


def signal(mu, lit):
    """Traffic light: dark pole, head with three lamps on the -Y and +X faces (the faces the city camera sees)."""
    b = _B(mu); pole, head = _m('sig_pole', '#3A3D40', 0.5), _m('sig_head', '#2A2C2E', 0.5)
    b.cyl(pole, (0, 0, 0), 0.06, 3.0); b.cyl(pole, (0, 0, 0), 0.13, 0.12)
    b.box(head, -0.16, -0.16, 2.2, 0.16, 0.16, 3.05)
    for i, (c, on) in enumerate((('#C8463A', lit == 'red'), ('#D9A23A', False), ('#5FA06A', lit == 'green'))):
        m = _emit('sig_' + c + ('on' if on else ''), c, 4.0) if on else _m('sig_off_' + c, G_dim(c), 0.4)
        z = 2.88 - i * 0.27
        b.cyl(m, (0, -0.17, z), 0.085, 0.03, 'y'); b.cyl(m, (0.17, 0, z), 0.085, 0.03, 'x')
    b.finish('signal')


def G_dim(c):   # unlit lens: the lamp colour at a third of its value
    r, g, bb = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02X%02X%02X' % (r // 3 + 20, g // 3 + 20, bb // 3 + 20)


PRODUCE = ['#B8483A', '#D08A3A', '#7E9A48', '#C9A443', '#8A4E6E', '#5E8A4A']   # tomato, orange, greens, banana, onion, gourd


def _produce(b, rng, x0, x1, y0, y1, z, r=0.07):
    """Rounded heaps of fruit/veg on a tray: one colour per heap."""
    n = max(1, int((x1 - x0) / 0.45))
    for i in range(n):
        m = _m('pr' + str(i % 6), PRODUCE[(i + rng.randint(0, 5)) % 6], 0.55, 0.0)
        cx = x0 + (i + 0.5) * (x1 - x0) / n
        for j in range(9):
            a, rr = rng.uniform(0, 6.28), rng.uniform(0, 0.15)
            b.ball(m, (cx + rr * math.cos(a), (y0 + y1) / 2 + rr * math.sin(a), z + r + (0.06 if rr < 0.07 else 0)), r, sub=1)


def stall(mu, seed):
    """Market stall 2.0 x 1.4 m: table with produce, four posts, a sloped cloth awning (front, -Y, lower)."""
    rng = random.Random(seed)
    b = _B(mu); wood, cloth = _m('wood', '#7A5E45', 0.7, wood=True), _m('awn%d' % (seed % 4), ['#B9654E', '#C79A4A', '#4E8A86', '#7E8A55'][seed % 4], 0.8)
    b.box(wood, -1.0, -0.7, 0.72, 1.0, 0.5, 0.8)
    for x in (-0.95, 0.95):
        for y in (-0.65, 0.45):
            b.box(wood, x - 0.03, y - 0.03, 0.0, x + 0.03, y + 0.03, 0.72)
        b.box(wood, x - 0.03, -0.75, 0.0, x + 0.03, -0.69, 1.95); b.box(wood, x - 0.03, 0.62, 0.0, x + 0.03, 0.68, 2.25)
    b.poly(cloth, [[(x, -0.95, 1.9), (x, 0.75, 2.25), (x, 0.75, 2.29), (x, -0.95, 1.94)] for x in (-1.12, 1.12)])
    b.box(cloth, -1.12, -0.97, 1.72, 1.12, -0.93, 1.94)          # valance
    _produce(b, rng, -0.9, 0.9, -0.6, 0.4, 0.8)
    b.finish('stall%d' % seed)


def chai(mu):
    """Chai stall: blue-green wooden counter on wheels, kettle + glass jars, a flat faded-orange canopy, two benches."""
    rng = random.Random(4)
    b = _B(mu); wood, paint, cloth, steel = _m('wood', '#7A5E45', 0.7, wood=True), _m('chai_paint', '#4E7E7A', 0.6), _m('awn0', '#B9654E', 0.8), _m('steel', '#B4B2AE', 0.25)
    tyre = _m('tyre', '#26272A', 0.8)
    b.box(paint, -0.8, -0.45, 0.35, 0.8, 0.45, 1.0); b.box(wood, -0.85, -0.5, 1.0, 0.85, 0.5, 1.05)
    for x in (-0.55, 0.55):
        b.cyl(tyre, (x, -0.47, 0.25), 0.25, 0.08, 'y'); b.cyl(tyre, (x, 0.47, 0.25), 0.25, 0.08, 'y')
    b.cyl(steel, (-0.4, 0, 1.05), 0.13, 0.22, r2=0.09); b.cyl(steel, (-0.4, 0, 1.27), 0.03, 0.08)
    for i in range(4):
        b.cyl(_m('jar', '#C9B98E', 0.2, 0.0), (0.05 + i * 0.18, 0.15, 1.05), 0.07, 0.2)
    for x in (-0.95, 0.95):
        for y in (-0.6, 0.6):
            b.box(wood, x - 0.03, y - 0.03, 0.0, x + 0.03, y + 0.03, 2.1)
    b.box(cloth, -1.1, -0.75, 2.1, 1.1, 0.75, 2.16)
    for y in (-1.45, 1.35):   # two plain benches, front and back
        b.box(wood, -0.9, y - 0.18, 0.42, 0.9, y + 0.18, 0.47)
        for x in (-0.8, 0.8):
            b.box(wood, x - 0.03, y - 0.15, 0.0, x + 0.03, y + 0.15, 0.42)
    b.finish('chai')


def cart(mu, seed):
    """Fruit/veg handcart: wooden tray on two big wheels, handles, produce, a canvas umbrella."""
    rng = random.Random(seed)
    b = _B(mu); wood, tyre, cloth = _m('wood', '#7A5E45', 0.7, wood=True), _m('tyre', '#26272A', 0.8), _m('awn%d' % ((seed + 1) % 4), ['#B9654E', '#C79A4A', '#4E8A86', '#7E8A55'][(seed + 1) % 4], 0.8)
    b.box(wood, -0.85, -0.45, 0.75, 0.85, 0.45, 0.82)
    for y in (-0.45, 0.45):
        b.box(wood, -0.85, y - 0.03, 0.82, 0.85, y + 0.03, 0.92)
        b.cyl(tyre, (0.1, y * 1.12, 0.38), 0.38, 0.06, 'y', seg=18)
        b.box(wood, 0.85, y - 0.03, 0.78, 1.35, y + 0.03, 0.82)           # handles
    b.box(wood, -0.82, -0.03, 0.0, -0.76, 0.03, 0.75)                    # rest leg
    _produce(b, rng, -0.75, 0.75, -0.38, 0.38, 0.82, 0.075)
    b.cyl(wood, (-0.6, 0.3, 0.82), 0.02, 1.2)
    b.cyl(cloth, (-0.6, 0.3, 1.95), 0.85, 0.3, r2=0.05, seg=10)
    b.finish('cart%d' % seed)


def cricket(mu):
    """Kids' cricket patch: a dusty worn pitch strip with stumps at both ends and a bat."""
    b = _B(mu); dust, wood = _m('pitch', '#B79E7A', 0.95, 0.0, bump=0.5, bscale=120), _m('stump', '#D9CBB0', 0.6, 0.0)
    b.box(dust, -3.2, -0.9, -0.01, 3.2, 0.9, 0.006)
    for x in (-2.7, 2.7):
        for dy in (-0.11, 0.0, 0.11):
            b.cyl(wood, (x, dy, 0.0), 0.02, 0.7, seg=8)
    b.box(_m('wood', '#7A5E45', 0.7, wood=True), 2.25, 0.25, 0.0, 2.35, 0.36, 0.8)   # bat leaning by the batter
    b.finish('cricket')


def roundtree(mu, seed):
    """Round lush crown (user_18 density look, our own shape), built from the street trees' own kit (trees.py: leaf cards, tree_leaf +
    tree_trunk recipes): short trunk, 5 limbs, 13-15 dense leaf clumps on a rounded shell, leaves facing out. Same leaf as make_tree."""
    import trees as T
    rng = random.Random(seed)
    mt, ml = T._mats()
    mz = lambda v: v * mu
    fork, C = Vector((0, 0, mz(1.9))), Vector((0, 0, mz(3.25)))
    RX, RZ = 1.3 + 0.1 * (seed % 2), 1.05
    st = [[(Vector(), mz(0.11)), (Vector((0, 0, mz(1.0))), mz(0.09)), (fork, mz(0.075))]]
    nc = rng.randint(13, 15)
    cl = []
    for i in range(nc):   # golden-spiral points on the upper 85% of an ellipsoid shell
        zf = 1 - 1.85 * (i + 0.5) / nc
        a = i * 2.39996 + rng.uniform(-0.2, 0.2)
        rf = math.sqrt(max(0.0, 1 - zf * zf))
        cl.append(C + Vector((RX * rf * math.cos(a), RX * rf * math.sin(a), RZ * zf)) * mu * 0.8)
    for c in cl[::3]:
        st.append([(fork, mz(0.05)), (fork.lerp(c, 0.6), mz(0.032)), (c, mz(0.014))])
    br = T.tube('tree_branch', st, mt)
    xf = []
    for c in cl + [C + Vector((0, 0, mz(0.3)))]:
        rr = mz(rng.uniform(0.42, 0.56))
        for _ in range(rng.randint(650, 750)):   # r4b: tight clumps (0.55 sigma) = a full round crown, no stray leaves
            q = c + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.8))) * rr * 0.55
            d = (q - C).normalized() if (q - C).length > 1e-6 else Vector((0, 0, 1))
            xf.append(Matrix.Translation(q) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Y')
                      @ Matrix.Scale(rng.uniform(1.0, 1.4), 4))
    T.merged('tree_leaves', T.LEAF[0], T.LEAF[1], xf, ml)
    return br


def boat(mu, seed):
    """Small wooden fishing boat ~5 m: pointed bow, flat stern, painted band, a cloth canopy; one has a short mast."""
    b = _B(mu)
    hull = _m('hull%d' % seed, ['#3E6A86', '#8A4A3C', '#5E7A5A'][seed % 3], 0.5, 0.01)
    band, cloth = _m('band', '#E4DED2', 0.5, 0.01), _m('awn%d' % (seed % 4), ['#B9654E', '#C79A4A', '#4E8A86', '#7E8A55'][seed % 4], 0.8)
    plan = lambda k: [(2.5 * k, 0), (1.6 * k, 0.62 * k), (0.0, 0.8 * k), (-1.9 * k, 0.72 * k), (-2.15 * k, 0.0), (-1.9 * k, -0.72 * k), (0.0, -0.8 * k), (1.6 * k, -0.62 * k)]
    b.poly(hull, [[(x, y, z) for x, y in plan(k)] for k, z in ((0.55, -0.3), (0.92, 0.12))])
    b.poly(band, [[(x, y, z) for x, y in plan(k)] for k, z in ((0.93, 0.12), (1.0, 0.32))])
    b.box(_m('wood', '#7A5E45', 0.7, wood=True), -1.5, -0.6, 0.2, 1.4, 0.6, 0.25)     # deck
    for x in (-1.2, 0.2):
        for y in (-0.5, 0.5):
            b.box(_m('wood', '#7A5E45', 0.7, wood=True), x - 0.03, y - 0.03, 0.25, x + 0.03, y + 0.03, 1.15)
    b.box(cloth, -1.3, -0.62, 1.15, 0.3, 0.62, 1.22)
    if seed % 3 == 1:
        b.cyl(_m('wood', '#7A5E45', 0.7, wood=True), (1.2, 0, 0.25), 0.05, 3.2)
    b.finish('boat%d' % seed)


def park_pad(mu, w, d):
    """Raised lawn pad with a stone edging: the small park's ground (not instanced: one per size)."""
    b = _B(mu); lawn = bpy.data.materials.get('blk_lawnA') or _m('lawn', '#4A6847', 0.85, 0.0)
    edge = _m('edge', '#C9C2B6', 0.7, 0.01)
    b.box(edge, -w / 2, -d / 2, PAVE_Z - 0.03, w / 2, d / 2, PAVE_Z + 0.06)
    b.box(lawn, -w / 2 + 0.15, -d / 2 + 0.15, PAVE_Z - 0.03, w / 2 - 0.15, d / 2 - 0.15, PAVE_Z + 0.075)
    b.finish('park')


HOARD = [('#8FA58B', '#E4DED2'), ('#C9B79A', '#4E7E7A'), ('#A9B8C2', '#B9654E'), ('#D9CBB0', '#5E7A5A')]   # panel, band: city palette


def standin(mu, seed):
    """Stand-in for a place still to be designed (10.4 m plot, front = -Y): a low site hoarding at the back (no text, no scaffold)
    round a sand heap, a brick stack and planks; a garden plaza in front: striped lawn panel with stone edging, two shrub planters.
    Trees, benches and people are instanced by run(). Origin = plot centre on the plot top."""
    rng = random.Random(seed)
    b = _B(mu)
    pan, band = (_m('hd_%d' % seed, HOARD[seed % 4][0], 0.75, 0.004), _m('hb_%d' % seed, HOARD[seed % 4][1], 0.7, 0.004))
    post, edge = _m('hd_post', '#5A5C5E', 0.5), _m('edge', '#C9C2B6', 0.7, 0.01)
    la, lb = (bpy.data.materials.get('blk_lawnA') or _m('lawn', '#4A6847', 0.85, 0.0)), (bpy.data.materials.get('blk_lawnB') or _m('lawnB', '#56744F', 0.85, 0.0))
    shrub = bpy.data.materials.get('blk_shrub') or _m('leaf', '#4F8058', 0.75, 0.0)
    soil = _m('pl_soil', '#4A433D', 0.95, 0.0)
    x0, x1, y0, y1, H = -3.7, 3.7, 0.7, 4.6, 1.7
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        lo_x, hi_x, lo_y, hi_y = min(ax, bx), max(ax, bx), min(ay, by), max(ay, by)
        t = 0.03
        b.box(pan, lo_x - t, lo_y - t, 0.0, hi_x + t, hi_y + t, H)
        b.box(band, lo_x - t - 0.005, lo_y - t - 0.005, 1.05, hi_x + t + 0.005, hi_y + t + 0.005, 1.3)   # painted band, no lettering
        n = max(1, int(round(math.hypot(bx - ax, by - ay) / 1.85)))
        for i in range(n + 1):   # posts + panel joints
            px, py = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            b.box(post, px - 0.05, py - 0.05, 0.0, px + 0.05, py + 0.05, H + 0.08)
    sx = 1.4 if seed % 2 else -1.4
    b.ball(_m('sandheap', '#C9A27A', 0.95, 0.0, bump=0.6, bscale=90), (sx, 2.7, 0.0), 1.1, sub=3, squash=0.42)
    br = _m('bricks', '#9C5A44', 0.85, 0.004)
    for k in range(3):
        b.box(br, -sx - 0.7, 2.0 + k * 0.05, k * 0.22, -sx + 0.5 - k * 0.1, 2.9 - k * 0.05, (k + 1) * 0.22)
    wood = _m('wood', '#7A5E45', 0.7, wood=True)
    for k in range(3):
        b.box(wood, -0.9 + k * 0.32, 3.4, 0.0 + k * 0.05, -0.65 + k * 0.32, 4.3, 0.05 + k * 0.05)
    # striped lawn panel with stone edging (stripes as on the block lawns)
    lx0, lx1, ly0, ly1 = -2.3, 2.3, -3.7, -1.2
    b.box(edge, lx0 - 0.15, ly0 - 0.15, 0.0, lx1 + 0.15, ly1 + 0.15, 0.09)
    for i in range(4):
        a0, a1 = lx0 + (lx1 - lx0) * i / 4, lx0 + (lx1 - lx0) * (i + 1) / 4
        b.box(la if i % 2 else lb, a0, ly0, 0.0, a1, ly1, 0.1)
    for px in (-3.9, 3.9):   # shrub planters either side
        b.box(edge, px - 0.6, -1.0, 0.0, px + 0.6, 0.0, 0.45); b.box(soil, px - 0.5, -0.9, 0.0, px + 0.5, -0.1, 0.47)
        for k in range(3):
            b.ball(shrub, (px - 0.3 + k * 0.3, -0.5 + rng.uniform(-0.1, 0.1), 0.62), rng.uniform(0.24, 0.32), sub=2, squash=0.8)
    for px in (-3.85, 3.85):   # round tree planters at the front corners (trees instanced on top, z 0.45)
        b.cyl(edge, (px, -3.95, 0.0), 0.75, 0.42, seg=24); b.cyl(soil, (px, -3.95, 0.0), 0.65, 0.45, seg=24)
    b.finish('standin%d' % seed, smooth=(shrub.name,))


def standin_planter(mu):
    """Round stone tree planter 0.75 m, soil top at +0.45 m over the paving (tree instanced on top)."""
    b = _B(mu)
    b.cyl(_m('edge', '#C9C2B6', 0.7, 0.01), (0, 0, PAVE_Z), 0.75, 0.42, seg=24); b.cyl(_m('pl_soil', '#4A433D', 0.95, 0.0), (0, 0, PAVE_Z), 0.65, 0.45, seg=24)
    b.finish('tplanter')


def stripes(mu, w, d):
    """Mown stripes over a lawn rect (blocks.py lawn rule: bands across the short side), local origin = rect centre."""
    b = _B(mu)
    la, lb = (bpy.data.materials.get('blk_lawnA') or _m('lawn', '#4A6847', 0.85, 0.0)), (bpy.data.materials.get('blk_lawnB') or _m('lawnB', '#56744F', 0.85, 0.0))
    along_x = w >= d
    span = d if along_x else w
    k = max(1, round(span / 1.6))
    for i in range(k):
        a, c = -span / 2 + span * i / k, -span / 2 + span * (i + 1) / k
        if along_x:
            b.box(la if i % 2 else lb, -w / 2, a, 0.0, w / 2, c, 0.06)
        else:
            b.box(la if i % 2 else lb, a, -d / 2, 0.0, c, d / 2, 0.06)
    b.finish('stripes')


def pitch(mu, ln):
    """Kids' cricket pitch on a lawn: worn dusty strip along +Y, white creases, stumps both ends."""
    b = _B(mu); dust, wood, chalk = _m('pitch', '#B79E7A', 0.95, 0.0, bump=0.5, bscale=120), _m('stump', '#D9CBB0', 0.6, 0.0), _m('crease', '#EDE8DF', 0.6, 0.0)
    b.box(dust, -1.3, -ln / 2, -0.01, 1.3, ln / 2, 0.012)
    for sy in (-1, 1):
        y = sy * (ln / 2 - 1.2)
        b.box(chalk, -1.2, y - 0.03, 0.0, 1.2, y + 0.03, 0.014)
        for dx in (-0.11, 0.0, 0.11):
            b.cyl(wood, (dx, y, 0.0), 0.02, 0.7, seg=8)
    b.finish('pitch')


# ---------------------------------------------------------------- placement
def run(sc, root, mu, inners, boxes, life, ground_z, cross, seed=28):
    rng = random.Random(seed)
    n = dict(market_stall=0, cricket=0, park=0, standin=0, chai=0, cart=0, person=0, car=0, scooter=0, cycle=0, signal=0, round_tree=0, boat=0)
    placed = []   # (kind, x, y, r) of this pass
    have = sum(1 for k, *_ in life if k == 'person') + 3   # + the 3 bench sitters streetlife does not list
    allp = lambda: life + placed
    H = L.PLOT / 2
    plots = [c for nm, c, f, k, s in L.PLACES]

    def W(x, y, z=None):
        if z is None:
            z = ground_z(x, y)[0]
            z = PAVE_Z if z is None else z
        return Vector((x * mu, y * mu, z * mu))

    def inst(key, build, x, y, hd=0.0, z=None):
        e = SL._inst(key, build, W(x, y, z), hd, name='DN_' + key)
        return e

    def person(x, y, hd, look=None, kid=False, z=None):
        if have + n['person'] >= 100:   # user: 80-100 people city-wide
            return
        look = look or ('E' if kid else rng.choice(['A', 'A2', 'B', 'B2', 'C', 'C2', 'D', 'D2']))
        inst('p_' + look, lambda lk=look: SL._person(lk, mu), x, y, hd, z)
        placed.append(('person', x, y, 0.4)); n['person'] += 1

    def free(x, y, r):
        return all(math.hypot(x - a, y - b) >= r + rr for k, a, b, rr in allp())

    def near_plot(x, y, m):
        return any(abs(x - c[0]) < H + m and abs(y - c[1]) < H + m for c in plots)

    def door_clear(x, y, m):
        return all(math.hypot(x - c[0], y - (c[1] - H)) >= m for c in plots)

    def cross_clear(x, y, m):
        return all(math.hypot(x - c[0], y - c[1]) >= m for c in cross)

    # ---- 1 blank paved cells (first hit from above is paving at PAVE_Z, away from plots, lots, square and park, street life)
    # object bounding boxes in plan metres, not rays: scene.ray_cast walks all ~16k objects per call (a 0.5 m scan took > 15 min)
    import time
    t0 = time.time()
    bpy.context.view_layer.update()
    paved, occ, base, low = [], [], [], []
    for o in sc.objects:
        if o.type != 'MESH':
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        r = (min(v.x for v in bb) / mu, min(v.y for v in bb) / mu, max(v.x for v in bb) / mu, max(v.y for v in bb) / mu)
        top = max(v.z for v in bb) / mu
        if o.name.startswith(PAVE_NAMES) and abs(top - PAVE_Z) < 0.03:
            paved.append(r)
        elif o.name.startswith('blk_base'):   # open gravel (gravel gardens + paths) reads as blank from the overview too
            base.append(r)
        elif top <= PAVE_Z + 0.03 and (r[2] - r[0]) * (r[3] - r[1]) < 2500:
            low.append(r)                     # lawns, beds, mulch: ground that is already "something"
        elif top > PAVE_Z + 0.03 and (r[2] - r[0]) * (r[3] - r[1]) < 2500:
            occ.append(r)
    grids, blank0 = [], 0
    no_go = [L.SQUARE, L.PARK]
    for q in inners:
        nx, ny = int((q[2] - q[0]) / CELL), int((q[3] - q[1]) / CELL)
        if nx < 4 or ny < 4:
            continue
        g = np.zeros((ny, nx), bool)
        cell = lambda r: (max(0, int(math.floor((r[0] - q[0]) / CELL + 0.5))), max(0, int(math.floor((r[1] - q[1]) / CELL + 0.5))),
                          min(nx, int(math.floor((r[2] - q[0]) / CELL + 0.5))), min(ny, int(math.floor((r[3] - q[1]) / CELL + 0.5))))
        for rs, val in ((base, True), (low, False), (paved, True)):   # gravel base, minus lawns/beds, plus paving on top
            for r in rs:
                i0, j0, i1, j1 = cell(r)
                if i1 > i0 and j1 > j0:
                    g[j0:j1, i0:i1] = val
        for r in occ:     # any cell a raised object's footprint touches
            i0, j0 = max(0, int((r[0] - q[0]) / CELL)), max(0, int((r[1] - q[1]) / CELL))
            i1, j1 = min(nx, int(math.ceil((r[2] - q[0]) / CELL))), min(ny, int(math.ceil((r[3] - q[1]) / CELL)))
            if i1 > i0 and j1 > j0:
                g[j0:j1, i0:i1] = False
        blank0 += int(g.sum())
        for j, i in zip(*np.nonzero(g)):   # keep-outs that the rays cannot see (instances) or that must stay open (aprons, doors)
            x, y = q[0] + (i + 0.5) * CELL, q[1] + (j + 0.5) * CELL
            if (near_plot(x, y, 2.6) or not door_clear(x, y, 7.0) or any(b[0] - 0.8 < x < b[2] + 0.8 and b[1] - 0.8 < y < b[3] + 0.8 for b in boxes)
                    or any(r[0] - 1 < x < r[2] + 1 and r[1] - 1 < y < r[3] + 1 for r in no_go) or not free(x, y, 0.4)):
                g[j, i] = False
        grids.append((q, g))
    blank_open0 = sum(int(g.sum()) for q, g in grids)
    print('CITY density scan %.1f s, paved rects %d, gravel %d, low %d, raised %d' % (time.time() - t0, len(paved), len(base), len(low), len(occ)))

    def take(w, d, tall):
        """Best spot for a w x d m footprint: all cells free, most free cells within 3 m (the middle of the biggest court)."""
        cands = []
        fw, fd, M = int(math.ceil(w / CELL)), int(math.ceil(d / CELL)), 6
        for gi, (q, g) in enumerate(grids):
            ny, nx = g.shape
            if fw > nx or fd > ny:
                continue
            S = np.pad(g.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
            ok = (S[fd:, fw:] - S[:-fd, fw:] - S[fd:, :-fw] + S[:-fd, :-fw]) == fw * fd        # [j, i] = footprint at cell (j, i) free
            P = np.pad(g.astype(np.int32), M).cumsum(0).cumsum(1)
            P = np.pad(P, ((1, 0), (1, 0)))
            F, Fw = fd + 2 * M, fw + 2 * M
            score = P[F:, Fw:] - P[:-F, Fw:] - P[F:, :-Fw] + P[:-F, :-Fw]                     # free cells round the footprint
            for j, i in zip(*np.nonzero(ok)):
                x, y = q[0] + (i + fw / 2) * CELL, q[1] + (j + fd / 2) * CELL
                if not (VIEW[0] < x < VIEW[2] and VIEW[1] < y < VIEW[3]):
                    continue
                cands.append((int(score[j, i]) - 1.5 * math.hypot(x - VIEW_C[0], y - VIEW_C[1]), gi, int(i), int(j)))
        for sc_, gi, i, j in sorted(cands, reverse=True):
            q, g = grids[gi]
            x, y = q[0] + (i + fw / 2) * CELL, q[1] + (j + fd / 2) * CELL
            if tall and SL.hides_place(x, y, tall):
                continue
            g[max(0, j - 2):j + fd + 2, max(0, i - 2):i + fw + 2] = False   # 1 m gap to the next feature
            return x, y
        return None

    def ring(x, y, r, k, face_in=True, kid=False, a0=None):   # k people round (x, y), facing the centre
        a0 = rng.uniform(0, 6.28) if a0 is None else a0
        for i in range(k):
            a = a0 + i * 6.28 / k + rng.uniform(-0.3, 0.3)
            px, py = x + r * math.cos(a), y + r * math.sin(a)
            person(px, py, math.degrees(a) + (-90 if face_in else 90), kid=kid)   # heading 0 faces -Y: facing angle = heading - 90

    spots = []
    # kids' cricket patch
    p = take(9.0, 5.5, 0)
    if p:
        x, y = p
        inst('cricket', lambda: cricket(mu), x, y)
        placed.append(('cricket', x, y, 3.0)); n['cricket'] += 1; spots.append(('cricket', round(x), round(y)))
        for px, py, hd in ((x + 2.4, y, 270), (x - 2.2, y, 90), (x + 3.3, y + 0.2, 270), (x, y + 2.1, 0), (x - 0.6, y - 2.1, 180), (x + 1.5, y - 2.2, 160)):
            person(px, py, hd, kid=True)
    # market row: 4 stalls side by side, vendors behind, shoppers in front
    p = take(10.0, 5.0, 2.4)
    if p:
        x, y = p
        spots.append(('market', round(x), round(y)))
        for k in range(4):
            sx = x - 3.3 + k * 2.2
            inst('stall%d' % k, lambda s=k: stall(mu, s), sx, y + 0.3)
            placed.append(('stall', sx, y + 0.3, 1.1)); n['market_stall'] += 1
            person(sx + rng.uniform(-0.4, 0.4), y + 1.3, rng.uniform(-20, 20))                   # vendor faces the front (-Y)
            if k % 2 == 0 or rng.random() < 0.5:
                person(sx + rng.uniform(-0.5, 0.5), y - 1.0 - rng.uniform(0, 0.4), 180 + rng.uniform(-25, 25))   # shopper faces the stall
        person(x + 4.4, y - 1.6, rng.uniform(60, 120)); person(x + 4.9, y - 1.2, rng.uniform(200, 260))
    # small parks, chai stalls, carts, in turn while courts are left
    order = ['park', 'chai', 'cart', 'park', 'cart', 'chai', 'park', 'cart', 'park', 'cart', 'park', 'park', 'chai', 'park', 'cart', 'park'] + ['park', 'cart'] * 6
    for kind in order:
        if kind == 'park':
            p = take(7.0, 7.0, 5.0)
            if not p:
                continue
            x, y = p
            key = 'park_6x6'
            inst(key, lambda: park_pad(mu, 6.0, 6.0), x, y, z=0.0)
            for tx, ty in ((x - 1.4, y + 1.2), (x + 1.6, y + 1.5)):
                s = rng.randint(0, 2)
                inst('rtree%d' % s, lambda s=s: roundtree(mu, s), tx, ty, rng.uniform(0, 360), z=PAVE_Z + 0.07)
                placed.append(('tree', tx, ty, 1.2)); n['round_tree'] += 1
            inst('bench', lambda: SL._bench(mu), x, y - 1.8, 0, z=PAVE_Z + 0.07)
            off = Vector((0.25, -0.12, 0))
            person(x + off.x, y - 1.8 + off.y, 0, look='F', z=PAVE_Z + 0.07)
            person(x - 1.0, y - 3.6, rng.uniform(-40, 40)); person(x - 0.4, y - 3.9, rng.uniform(140, 200))
            placed.append(('park', x, y, 3.0)); n['park'] += 1
        elif kind == 'chai':
            p = take(5.0, 5.0, 2.4)
            if not p:
                continue
            x, y = p
            inst('chai', lambda: chai(mu), x, y)
            placed.append(('chai', x, y, 1.5)); n['chai'] += 1
            person(x + 0.3, y + 0.9, 0)                       # chaiwala behind the counter, facing front
            ring(x, y - 0.2, 1.9, rng.randint(3, 4))
        else:
            p = take(3.6, 3.2, 2.0)
            if not p:
                continue
            x, y = p
            s = n['cart'] % 3
            inst('cart%d' % s, lambda s=s: cart(mu, s), x, y, rng.choice((0, 180)) + rng.uniform(-10, 10))
            placed.append(('cart', x, y, 1.2)); n['cart'] += 1
            person(x + 1.0, y + 0.8, rng.uniform(-40, 20)); person(x - 0.2, y - 1.05, rng.uniform(150, 210))
    blank_open1 = sum(int(g.sum()) for q, g in grids)
    # ---- 2 pavement groups (2-3 people talking, pairs walking) until ~90 people city-wide
    streets = [s for s in L.STREETS]
    tries = 0
    while have + n['person'] < 76 and tries < 400:   # r4: 76 here, the stand-ins, Square Gardens and Studio Square bring it to ~100
        tries += 1
        nm, ax, at, a0, a1, cw, pw = rng.choice(streets)
        sd = rng.choice((-1, 1))
        u, v = rng.uniform(max(a0, -150) + 4, min(a1, 110) - 4), at + sd * (cw / 2 + rng.uniform(1.2, pw - 0.6))
        x, y = (u, v) if ax == 'x' else (v, u)
        if not (SL.kerb_dist(x, y) > 1.0 and free(x, y, 1.6) and cross_clear(x, y, 3.0) and door_clear(x, y, 3.0)
                and not near_plot(x, y, 0.3) and math.hypot(x - SL.HERO[0], y - SL.HERO[1]) > 4 and ground_z(x, y)[0] is not None):
            continue
        if rng.random() < 0.55:
            ring(x, y, 0.55, rng.choice((2, 3)))
        else:
            hd = (90 if ax == 'x' else 0) + rng.choice((0, 180))
            dx, dy = (0, 0.65) if ax == 'x' else (0.65, 0)
            person(x, y, hd); person(x + dx, y + dy, hd)
    # ---- 3 parked vehicles along the kerbs (on the carriageway, beside a real kerb, off crossings and junction mouths)
    def kerbside(x, y, ax, sd, length, out):   # a kerb along the whole vehicle side (no junction mouth beside it)
        for t in (-length / 2, 0, length / 2):
            px, py = (x + t, y + sd * out) if ax == 'x' else (x + sd * out, y + t)
            if SL.kerb_dist(px, py) < 0.2:
                return False
        return True

    for nm, ax, at, a0, a1, cw, pw in L.STREETS:
        u = max(a0, -150) + rng.uniform(4, 12)
        while u < min(a1, 110) - 4:
            sd = rng.choice((-1, 1))
            kind = rng.choices(('car', 'scooters', 'cycle', 'gap'), (0.3, 0.12, 0.1, 0.48))[0]   # r4: more cars + cycles
            ln = {'car': 4.0, 'scooters': 3.2, 'cycle': 1.4, 'gap': 10.0}[kind]
            off = {'car': 0.95, 'scooters': 0.55, 'cycle': 0.4, 'gap': 0}[kind]
            v = at + sd * (cw / 2 - off)
            x, y = (u, v) if ax == 'x' else (v, u)
            if kind != 'gap' and cross_clear(x, y, 8.0) and free(x, y, ln / 2) and kerbside(x, y, ax, sd, ln, off + 0.6) and ground_z(x, y)[0] is not None:
                hd = (0 if ax == 'x' else 90) + (0 if rng.random() < 0.5 else 180)
                if kind == 'car':
                    c = rng.choice(CAR_COLS)
                    inst('car' + c, lambda c=c: car(mu, c), x, y, hd); n['car'] += 1
                elif kind == 'cycle':
                    inst('cycle', lambda: cycle(mu), x, y, hd); n['cycle'] += 1
                else:   # 2-4 scooters nose-in at an angle to the kerb
                    for i in range(rng.randint(2, 4)):
                        c = rng.choice(SCOOT_COLS)
                        sx, sy = (x - 1.2 + i * 0.8, y) if ax == 'x' else (x, y - 1.2 + i * 0.8)
                        inst('sc' + c, lambda c=c: scooter(mu, c), sx, sy, (0 if ax == 'x' else 90) + 60 * sd)   # angled 60 deg to the kerb
                        n['scooter'] += 1
                placed.append((kind, x, y, ln / 2))
            u += ln + rng.uniform(1.5, 5)
    # ---- 4 traffic lights: two diagonal corners of every Main Street / Market Lane junction with a N-S street
    for nm, ax, at, a0, a1, cw, pw in [s for s in L.STREETS if s[0] in ('Main Street', 'Market Lane')]:
        for nm2, ax2, at2, b0, b1, cw2, pw2 in [s for s in L.STREETS if s[1] == 'y']:
            if not (b0 - 7 <= at <= b1 + 7):
                continue
            for k, (sx, sy) in enumerate(((1, -1), (-1, 1))):
                x, y = at2 + sx * (cw2 / 2 + 1.0), at + sy * (cw / 2 + 1.0)
                if SL.kerb_dist(x, y) < 0.6 or not free(x, y, 0.5) or near_plot(x, y, 0.3):
                    continue
                inst('sig_' + ('red', 'green')[k], lambda lit=('red', 'green')[k]: signal(mu, lit), x, y, 0)   # lamps on the faces the camera sees
                placed.append(('signal', x, y, 0.4)); n['signal'] += 1
    # ---- 5 round lush trees along the N-S streets (pavement, both sides, every 13 m) and in leftover court corners
    for nm, ax, at, a0, a1, cw, pw in [s for s in L.STREETS if s[1] == 'y']:
        for sd in (-1, 1):
            x, y = at + sd * (cw / 2 + 1.3), a0 + 6 + (6.5 if sd > 0 else 0)
            while y < a1 - 4:
                if (SL.kerb_dist(x, y) >= 0.95 and free(x, y, 1.4) and cross_clear(x, y, 5.0) and door_clear(x, y, 5.5)
                        and not near_plot(x, y, 1.0) and not SL.hides_place(x, y, 5.0) and ground_z(x, y)[0] is not None):
                    s = rng.randint(0, 2)
                    inst('rtree%d' % s, lambda s=s: roundtree(mu, s), x, y, rng.uniform(0, 360), z=PAVE_Z - 0.01)
                    inst('pit', lambda: SL._pit(mu), x, y, z=0.0)
                    placed.append(('tree', x, y, 1.2)); n['round_tree'] += 1
                y += 13.0
    for _ in range(50):   # leftover blank courts: a single round tree in a pit
        p = take(3.0, 3.0, 5.0)
        if not p:
            break
        s = rng.randint(0, 2)
        inst('rtree%d' % s, lambda s=s: roundtree(mu, s), p[0], p[1], rng.uniform(0, 360), z=PAVE_Z - 0.01)
        inst('pit', lambda: SL._pit(mu), p[0], p[1], z=0.0)
        placed.append(('tree', p[0], p[1], 1.2)); n['round_tree'] += 1
    blank_open2 = sum(int(g.sum()) for q, g in grids)
    # ---- 7 (r4) stand-ins on the 4 queued place plots: designed later with the user, so no building, only a tidy lived-in plaza.
    # Pins stay as they are (queued plots have none in the render); trees only at the plot's front corners and never over another place.
    def hides_other(x, y, tall, own):
        keep = L.PLACES
        L.PLACES = [p for p in keep if p[0] != own]
        try:
            return SL.hides_place(x, y, tall)
        finally:
            L.PLACES = keep

    for k, (nm, (cx, cy), f, kind, s_) in enumerate([p for p in L.PLACES if p[3] == 'queued']):
        z = ground_z(cx, cy - 2.0)[0]
        z = PAVE_Z if z is None else z
        inst('standin%d' % k, lambda s=k: standin(mu, s), cx, cy, z=z)
        placed.append(('standin', cx, cy, 5.2)); n['standin'] += 1
        for px in (-3.85, 3.85):
            if not hides_other(cx + px, cy - 3.95, 5.0, nm):
                t = rng.randint(0, 2)
                inst('rtree%d' % t, lambda t=t: roundtree(mu, t), cx + px, cy - 3.95, rng.uniform(0, 360), z=z + 0.45)
                n['round_tree'] += 1
        for bx in (-1.2, 1.2):
            inst('bench', lambda: SL._bench(mu), cx + bx, cy - 0.45, 0, z=z)   # benches face the lawn (south, heading 0), backs to the hoarding
        person(cx - 1.2 + 0.25, cy - 0.45 - 0.12, 0, look='F', z=z)
        person(cx + 2.9, cy - 4.6, rng.uniform(60, 120), z=z); person(cx + 2.3, cy - 4.8, rng.uniform(250, 290), z=z)
        if k % 2 == 0:
            person(cx - 0.4, cy - 4.7, rng.uniform(150, 210), kid=True, z=z)
    # ---- 8 (r4) Square Gardens (L.PARK): the plain flocked lawn gets the block-lawn mown stripes + a kids' cricket pitch, edge trees
    px0, py0, px1, py1 = L.PARK
    hid = 0
    for o in sc.objects:   # the flocked grass of the park (ground.make_grass) sits under the stripes: hide it so fibres don't poke through
        if o.type == 'MESH' and o.name.startswith('gk_blade'):
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            if px0 - 0.5 <= min(v.x for v in bb) / mu and max(v.x for v in bb) / mu <= px1 + 0.5 and py0 - 0.5 <= min(v.y for v in bb) / mu and max(v.y for v in bb) / mu <= py1 + 0.5:
                o.hide_render = True; hid += 1
    gx, gy, gw, gd = (px0 + px1) / 2, (py0 + py1) / 2, px1 - px0 - 0.3, py1 - py0 - 0.3
    zg = ground_z(gx, gy)[0] or PAVE_Z
    inst('stripes_park', lambda: stripes(mu, gw, gd), gx, gy, z=G.GRASS_Z if hid else zg)
    inst('pitch', lambda: pitch(mu, 16.0), gx, gy, z=(G.GRASS_Z if hid else zg) + 0.06)
    zt = (G.GRASS_Z if hid else zg) + 0.06
    for px, py, hd in ((gx, gy - 6.4, 0), (gx + 0.3, gy + 7.6, 180), (gx, gy + 8.4, 180), (gx - 3.5, gy + 1.0, 90), (gx + 4.0, gy - 2.5, 270), (gx + 2.5, gy + 4.0, 230)):
        person(px, py, hd, kid=True, z=zt)
    for side in (px0 + 1.0, px1 - 1.0):   # trees along both long edges, benches at the south end
        y = py0 + 2.5
        while y < py1 - 2:
            if not SL.hides_place(side, y, 5.0) and free(side, y, 1.2):
                t = rng.randint(0, 2)
                inst('rtree%d' % t, lambda t=t: roundtree(mu, t), side, y, rng.uniform(0, 360), z=zt)
                placed.append(('tree', side, y, 1.2)); n['round_tree'] += 1
            y += 6.5
    for bx in (gx - 3.0, gx + 3.0):
        inst('bench', lambda: SL._bench(mu), bx, py0 + 1.0, 180, z=zt)
    person(gx - 3.0 - 0.25, py0 + 1.0 + 0.12, 180, look='F', z=zt)   # heading 180: faces the pitch (north)
    # ---- 9 (r4) Studio Square edges: corner tree planters, a chai stall and a cart with people; the middle (hero start, door path) stays open
    sq0, sqy0, sq1, sqy1 = L.SQUARE
    for x, y in ((sq0 + 2.0, sqy0 + 2.0), (sq1 - 2.0, sqy0 + 2.0), (sq0 + 2.0, sqy1 - 2.5), (sq1 - 2.0, sqy1 - 2.5), (sq0 + 2.0, (sqy0 + sqy1) / 2), (sq1 - 2.0, (sqy0 + sqy1) / 2)):
        if not SL.hides_place(x, y, 5.0) and free(x, y, 1.3) and door_clear(x, y, 5.0):
            t = rng.randint(0, 2)
            inst('tplanter', lambda: standin_planter(mu), x, y, z=0.0)
            inst('rtree%d' % t, lambda t=t: roundtree(mu, t), x, y, rng.uniform(0, 360), z=PAVE_Z + 0.45)
            placed.append(('tree', x, y, 1.2)); n['round_tree'] += 1
    for kind, x, y in (('chai', sq0 + 6.0, sqy0 + 3.0), ('cart', sq1 - 6.5, sqy0 + 2.6), ('cart', sq0 + 6.0, sqy1 - 4.0)):
        if not (free(x, y, 1.8) and door_clear(x, y, 5.0) and math.hypot(x - SL.HERO[0], y - SL.HERO[1]) > 4):
            continue
        if kind == 'chai':
            inst('chai', lambda: chai(mu), x, y); n['chai'] += 1
            person(x + 0.3, y + 0.9, 0); ring(x, y - 0.2, 1.9, 3)
        else:
            s = n['cart'] % 3
            inst('cart%d' % s, lambda s=s: cart(mu, s), x, y, rng.uniform(-10, 10)); n['cart'] += 1
            person(x + 1.0, y + 0.8, rng.uniform(-40, 20)); person(x - 0.2, y - 1.05, rng.uniform(150, 210))
        placed.append((kind, x, y, 1.5))
    # leftover open courts (for the log): biggest 4-connected blank areas still in the grids
    left = []
    for q, g in grids:
        seen = np.zeros_like(g)
        for j0, i0 in zip(*np.nonzero(g)):
            if seen[j0, i0]:
                continue
            stack, cells = [(j0, i0)], []
            seen[j0, i0] = True
            while stack:
                j, i = stack.pop(); cells.append((j, i))
                for a, c in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
                    if 0 <= a < g.shape[0] and 0 <= c < g.shape[1] and g[a, c] and not seen[a, c]:
                        seen[a, c] = True; stack.append((a, c))
            if len(cells) * CELL * CELL >= 20:
                J, I = np.array(cells).T
                left.append((round(len(cells) * CELL * CELL), round(q[0] + I.mean() * CELL), round(q[1] + J.mean() * CELL),
                             round((I.max() - I.min() + 1) * CELL), round((J.max() - J.min() + 1) * CELL)))
    print('CITY density leftover courts (m2, x, y, w, d)', sorted(left, reverse=True)[:10], 'park grass hidden', hid)
    # ---- 6 boats on the sea (sea top z -0.03 m; hull keel at -0.3 sits in the water)
    for k, (bx, by, hd) in enumerate(((-52, 92, 15), (-14, 108, -160), (22, 95, 200))):
        inst('boat%d' % k, lambda s=k: boat(mu, s), bx, by, hd, z=-0.03)
        n['boat'] += 1
    # self-checks: walkables on pavement, vehicles on the carriageway, totals
    bad = [(k, round(x, 1), round(y, 1)) for k, x, y, r in placed
           if (k in ('car', 'scooters', 'cycle') and SL.kerb_dist(x, y) > -0.1) or (k not in ('car', 'scooters', 'cycle') and SL.kerb_dist(x, y) < 0.3)]
    st = dict(n, people_total=have + n['person'], blank_paved_m2=round(blank0 * CELL * CELL), open_court_m2=(round(blank_open0 * CELL * CELL),
              round(blank_open1 * CELL * CELL), round(blank_open2 * CELL * CELL)), misplaced=bad[:6], spots=spots)
    print('CITY density', st)
    if bad:
        print('CITY density CHECK FAILED', bad[:6])
    return st
