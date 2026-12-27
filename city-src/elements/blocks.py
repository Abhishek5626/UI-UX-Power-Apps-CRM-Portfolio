# Block interiors for city.py (step 5a): real ground inside every kerbed block instead of the flat plot prism.
# Per block (seeded): a recessed gravel base (paths show through it), parcels split by paths, each parcel one of
# lawn (mown stripes + stone edging, maybe a hedge), garden (beds of shrubs + lawn), court (flags or square brick with
# tree beds) or gravel garden (stepping slabs + shrub clumps). Every place plot keeps a paved apron, every placeholder
# box sits on a paved pad. Trees + shrubs are linked duplicates of a few templates (instanced: GPU memory).
# Units: metres, everything parented to the city root (scale MU). Self-check + test render: blender -b -P blocks.py -- <abs out.png>
import math, random, sys, os
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground as G
from ground import mat, lin, shades, make_pavement, make_kerb, rounded, PAVE_Z, GRASS_Z, ROAD_T

GB = GRASS_Z - 0.008          # gravel base top (paths are the base showing between parcels)
MULCH_Z = GRASS_Z + 0.025
APRON, PAD, PATH = 2.0, 0.8, 1.4   # paved apron round a place plot, pad round a placeholder box, path width (m)
STRIPE = 1.6                  # mown stripe width
_M, _TPL = {}, {}


def mats():
    if not _M or _M['gravel'].name not in bpy.data.materials:
        _M['gravel'] = mat('blk_gravel', rand=shades('#A3A39F', 0.03), rough=0.95, bump=0.9, bscale=300, drift=0.15, dscale=1.5,
                           fine=0.22, fscale=60, pores=0.5, pscale=120, bevel=0.0)
        _M['lawnA'] = mat('blk_lawnA', lin('#4A6847'), 0.85, bump=0.5, bscale=200, drift=0.2, dscale=2.5, fine=0.2, fscale=30, bevel=0.0)
        _M['lawnB'] = mat('blk_lawnB', lin('#56744F'), 0.85, bump=0.5, bscale=200, drift=0.2, dscale=2.5, fine=0.2, fscale=30, bevel=0.0)
        _M['mulch'] = mat('blk_mulch', lin('#4A433D'), 0.95, bump=0.9, bscale=180, drift=0.15, dscale=3, fine=0.25, fscale=50, bevel=0.0)
        _M['hedge'] = mat('blk_hedge', rand=shades('#3F6B4C', 0.06), rough=0.8, bump=1.0, bscale=45, drift=0.2, dscale=2, fine=0.3,
                          fscale=22, bevel=0.03)
        _M['shrub'] = mat('blk_shrub', rand=shades('#4F8058', 0.14), rough=0.75, bump=1.0, bscale=40, fine=0.25, fscale=18, hue=0.02,
                          bevel=0.0)
    return _M


def _box(name, r, z0, z1, m, root):
    bm = bmesh.new()
    G._prism(bm, [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], z0, z1)
    return G._finish(name, bm, m, root)


def _inst(kind, root, loc, s, rz=0.0):
    """Linked duplicate of a template (tree variant / shrub): shares mesh data, so Cycles instances it."""
    from trees import make_tree
    if kind not in _TPL:
        if kind.startswith('tree'):
            _TPL[kind] = list(make_tree((0, 0, 0), G.TOWN_SCALE / G.ADULT_M, seed=int(kind[4:])))   # leaf cards are not scaled by mu: build in scene units
        else:
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
            for v in bm.verts:
                v.co.z *= 0.8
            ob = G._finish('blk_shrub', bm, mats()['shrub'], None, smooth=True)
            _TPL[kind] = [ob]
        obs = _TPL[kind]
        _TPL[kind + '_used'] = False
    obs = _TPL[kind]
    if _TPL[kind + '_used']:
        obs = [o.copy() for o in obs]
        for o in obs:
            bpy.context.scene.collection.objects.link(o)
    _TPL[kind + '_used'] = True
    for o in obs:
        k = s / (G.TOWN_SCALE / G.ADULT_M) if kind.startswith('tree') else s   # trees are in scene units, the root scales by MU
        o.parent, o.location, o.scale, o.rotation_euler = root, loc, (k,) * 3, (0, 0, rz)
    return obs


def _cut(r, q):
    x0, y0, x1, y1 = max(r[0], q[0]), max(r[1], q[1]), min(r[2], q[2]), min(r[3], q[3])
    return (x0, y0, x1, y1) if x1 - x0 > 0.05 and y1 - y0 > 0.05 else None


def _grow(r, d):
    return (r[0] - d, r[1] - d, r[2] + d, r[3] + d)


def fill_block(q, plots, boxes, places, seed, root, rect_minus, plot_h, trees):
    """q = block interior rect (inside the pavements); plots = place plot centres in q; boxes = placeholder rects in q;
    places = every place centre in the city (tree occlusion); trees = city-wide list of trunk points (spacing), appended to.
    Returns counts per feature."""
    M = mats()
    rng = random.Random(seed)
    n = dict(lawn=0, garden=0, court=0, gravel=0, tree=0, shrub=0, hedge=0, pad=0)
    solids = []

    def pave(r, pattern='slab'):
        r = _cut(r, q)
        if not r:
            return
        for p in rect_minus(r, solids):
            if p[2] - p[0] > 0.2 and p[3] - p[1] > 0.2:
                make_pavement(p, pattern, parent=root)
        solids.append(r)

    psq = [(cx - plot_h, cy - plot_h, cx + plot_h, cy + plot_h) for cx, cy in plots]
    solids += psq                                   # the plot itself: city.py keeps its block_ground slab there
    for p in psq:
        pave(_grow(p, APRON))
    for b in boxes:
        pave(_grow(b, PAD)); n['pad'] += 1
    for r in rect_minus(q, psq):                    # recessed gravel base: what shows on the paths
        _box('blk_base', r, 0.0, GB, M['gravel'], root)

    def ok_tree(x, y, margin_rect):
        r = margin_rect
        if not (r[0] + 1.4 < x < r[2] - 1.4 and r[1] + 1.4 < y < r[3] - 1.4):
            return False
        if any(max(abs(x - cx), abs(y - cy)) < plot_h + APRON + 1.8 for cx, cy in plots):
            return False
        if any(b[0] - 1.8 < x < b[2] + 1.8 and b[1] - 1.8 < y < b[3] + 1.8 for b in boxes):
            return False
        if any(math.hypot(x - a, y - b) < 4.0 for a, b in trees):
            return False
        s, sn = math.sqrt(2), math.sin(math.radians(35))
        for px, py in places:   # camera from +x -y (az -45, el 35): no crown in front of a place or its pin on screen
            du = ((x + y) - (px + py)) / s
            dt, dp = (x - y) / s, (px - py) / s
            vt, vp = (y - x) / s * sn, (py - px) / s * sn
            if abs(du) < 10.0 and dt > dp - 6 and vt < vp + 13 and vt + 5 > vp - 4.5:
                return False
        return True

    def tree(x, y, z, r):
        if not ok_tree(x, y, r):
            return False
        _inst('tree%d' % rng.choice((3, 7, 11, 19)), root, (x, y, z), rng.uniform(0.8, 1.2), rng.uniform(0, 6.28))
        trees.append((x, y)); n['tree'] += 1
        return True

    def shrub(x, y, z, rad):
        _inst('shrub', root, (x, y, z + rad * 0.3), rad, rng.uniform(0, 6.28)); n['shrub'] += 1

    def lawn(r, hedge):
        x0, y0, x1, y1 = r
        along_x = (x1 - x0) >= (y1 - y0)
        L0, L1 = (y0, y1) if along_x else (x0, x1)
        k = max(1, round((L1 - L0) / STRIPE))
        for i in range(k):
            a, b = L0 + (L1 - L0) * i / k, L0 + (L1 - L0) * (i + 1) / k
            sr = (x0, a, x1, b) if along_x else (a, y0, b, y1)
            _box('blk_lawn', sr, 0.0, GRASS_Z, M['lawnA' if i % 2 else 'lawnB'], root)
        make_kerb(rounded([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.12), height=GRASS_Z - ROAD_T + 0.03, width=0.12, side=1,
                  closed=True, name='blk_edging', parent=root, gutter=0)
        n['lawn'] += 1
        if hedge and max(x1 - x0, y1 - y0) >= 6 and min(x1 - x0, y1 - y0) >= 3:
            side = rng.random() < 0.5
            hr = ((x0 + 0.6, (y1 - 0.85) if side else (y0 + 0.35), x1 - 0.6, (y1 - 0.35) if side else (y0 + 0.85)) if along_x else
                  ((x1 - 0.85) if side else (x0 + 0.35), y0 + 0.6, (x1 - 0.35) if side else (x0 + 0.85), y1 - 0.6))
            _box('blk_hedge', hr, GRASS_Z - 0.01, GRASS_Z + rng.uniform(0.55, 0.8), M['hedge'], root); n['hedge'] += 1
        area = (x1 - x0) * (y1 - y0)
        for _ in range(min(2, int(area // 60))):
            for _try in range(8):
                if tree(rng.uniform(x0, x1), rng.uniform(y0, y1), GRASS_Z, r):
                    break

    def bed(r, dense=1.0):
        _box('blk_bed', r, 0.0, MULCH_Z, M['mulch'], root)
        x0, y0, x1, y1 = r
        along_x = (x1 - x0) >= (y1 - y0)
        L = max(x1 - x0, y1 - y0)
        t = 0.5
        while t < L - 0.4:
            rad = rng.uniform(0.28, 0.48)
            if rng.random() < dense:
                c = (x0 + t, (y0 + y1) / 2 + rng.uniform(-0.15, 0.15)) if along_x else ((x0 + x1) / 2 + rng.uniform(-0.15, 0.15), y0 + t)
                shrub(c[0], c[1], MULCH_Z, rad)
            t += rad * 2 + rng.uniform(0.0, 0.35)

    def garden(r):
        x0, y0, x1, y1 = r
        sides = rng.sample(('S', 'N', 'E', 'W'), rng.choice((1, 2)))
        BW = 1.1
        core = list(r)
        for s in sides:
            br = {'S': (x0, y0, x1, y0 + BW), 'N': (x0, y1 - BW, x1, y1), 'W': (x0, y0, x0 + BW, y1), 'E': (x1 - BW, y0, x1, y1)}[s]
            br = _cut(br, tuple(core)) if br else None
            if not br:
                continue
            bed(br)
            if s == 'S': core[1] = y0 + BW + 0.3
            if s == 'N': core[3] = y1 - BW - 0.3
            if s == 'W': core[0] = x0 + BW + 0.3
            if s == 'E': core[2] = x1 - BW - 0.3
        if core[2] - core[0] >= 2.2 and core[3] - core[1] >= 2.2:
            lawn(tuple(core), hedge=False)
        n['garden'] += 1

    def court(r):
        x0, y0, x1, y1 = r
        beds = []
        for _ in range(rng.choice((1, 2))):
            for _try in range(8):
                x, y = rng.uniform(x0 + 1.6, x1 - 1.6), rng.uniform(y0 + 1.6, y1 - 1.6)
                b = (x - 0.8, y - 0.8, x + 0.8, y + 0.8)
                if any(_cut(_grow(b, 0.6), o) for o in beds) or not ok_tree(x, y, r):
                    continue
                beds.append(b)
                break
        pattern = 'herringbone' if rng.random() < 0.3 else 'slab'
        for p in rect_minus(r, beds):
            if p[2] - p[0] > 0.2 and p[3] - p[1] > 0.2:
                make_pavement(p, pattern, parent=root)
        for b in beds:
            _box('blk_bed', b, 0.0, MULCH_Z, M['mulch'], root)
            make_kerb(rounded([(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])], 0.05), height=PAVE_Z - ROAD_T + 0.03, width=0.1,
                      side=1, closed=True, name='blk_edging', parent=root, gutter=0)
            tree((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, MULCH_Z, _grow(b, 2))
            for a in range(3):
                shrub(b[0] + 0.35 + 0.45 * a, b[1] + 0.3, MULCH_Z, 0.22)
        n['court'] += 1

    def gravel(r):
        x0, y0, x1, y1 = r
        along_x = (x1 - x0) >= (y1 - y0)
        L, mid = (x1 - x0, (y0 + y1) / 2) if along_x else (y1 - y0, (x0 + x1) / 2)
        stone = G._m('kerb')
        t = 0.5
        while t < L - 0.5:   # stepping slabs down the middle
            c = (x0 + t, mid) if along_x else (mid, y0 + t)
            w, d = (0.45, 0.7) if along_x else (0.7, 0.45)
            _box('blk_step', (c[0] - w / 2, c[1] - d / 2, c[0] + w / 2, c[1] + d / 2), GB - 0.01, GRASS_Z + 0.015, stone, root)
            t += 0.85
        for _ in range(max(1, int((x1 - x0) * (y1 - y0) // 25))):   # shrub clumps off the slab line
            off = rng.choice((-1, 1)) * rng.uniform(0.9, max(1.0, (min(x1 - x0, y1 - y0) / 2) - 0.5))
            c = (rng.uniform(x0 + 0.6, x1 - 0.6), mid + off) if along_x else (mid + off, rng.uniform(y0 + 0.6, y1 - 0.6))
            for _k in range(rng.randint(2, 4)):
                shrub(c[0] + rng.uniform(-0.5, 0.5), c[1] + rng.uniform(-0.5, 0.5), GB, rng.uniform(0.25, 0.45))
        if (x1 - x0) * (y1 - y0) > 40:
            for _try in range(6):
                if tree(rng.uniform(x0, x1), rng.uniform(y0, y1), GB, r):
                    break
        n['gravel'] += 1

    # parcels: cut the long side every 9-15 m and a deep short side once, paths between (some blocks pave their paths)
    x0, y0, x1, y1 = q
    flag_paths = rng.random() < 0.4

    def cuts(a0, a1, lo, hi):
        out, t = [], a0
        while a1 - t > hi + PATH:
            s = rng.uniform(lo, hi)
            out.append((t, t + s)); t += s + PATH
        out.append((t, a1))
        return out

    along_x = (x1 - x0) >= (y1 - y0)
    A = cuts(x0, x1, 9, 15) if along_x else cuts(y0, y1, 9, 15)
    short = (y0, y1) if along_x else (x0, x1)
    B = [(short[0], (short[0] + short[1]) / 2 - PATH / 2), ((short[0] + short[1]) / 2 + PATH / 2, short[1])] if short[1] - short[0] > 24 else [short]
    parcels = [(a[0], b[0], a[1], b[1]) if along_x else (b[0], a[0], b[1], a[1]) for a in A for b in B]
    if flag_paths:   # path strips = everything between parcels
        for p in rect_minus(q, [_grow(c, 0.0) for c in parcels]):
            if p[2] - p[0] > 0.3 and p[3] - p[1] > 0.3:
                pave(p)
    for c in parcels:
        kind = rng.choices(('lawn', 'garden', 'court', 'gravel'), (0.36, 0.26, 0.23, 0.15))[0]
        for p in rect_minus(c, [_grow(s, 0.3) for s in solids]):
            w, h = p[2] - p[0], p[3] - p[1]
            if min(w, h) < 1.0:
                continue
            if min(w, h) < 2.4:
                if max(w, h) > 2.0:
                    bed((p[0] + 0.1, p[1] + 0.1, p[2] - 0.1, p[3] - 0.1), dense=0.8)
                continue
            if kind == 'court' and w * h > 12:
                court(p)
            elif kind == 'garden' and min(w, h) > 4.0:
                garden(p)
            elif kind == 'gravel':
                gravel(p)
            else:
                lawn(p, hedge=rng.random() < 0.5)
    return n


if __name__ == '__main__':   # test: one 40 x 28 m block with a plot + 2 boxes, city sun/world/AgX, ortho at 14.3 px/m
    from mathutils import Vector
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != 'CPU'
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = 'GPU', 48, True
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Very High Contrast'
    except TypeError:
        pass
    sc.view_settings.exposure = -0.12
    MU = 0.37 / 1.75
    ROOT = bpy.data.objects.new('city', None); sc.collection.objects.link(ROOT); ROOT.scale = (MU,) * 3

    def rect_minus(r, holes):
        out = [r]
        for h in holes:
            nxt = []
            for a in out:
                x0, y0, x1, y1 = max(a[0], h[0]), max(a[1], h[1]), min(a[2], h[2]), min(a[3], h[3])
                if x0 >= x1 or y0 >= y1:
                    nxt.append(a); continue
                nxt += [q for q in ((a[0], a[1], a[2], y0), (a[0], y1, a[2], a[3]), (a[0], y0, x0, y1), (x1, y0, a[2], y1))
                        if q[2] - q[0] > 1e-6 and q[3] - q[1] > 1e-6]
            out = nxt
        return out
    trees = []
    tot = {}
    for sd in range(3):   # three seeds side by side
        q = (-20 + 44 * sd - 44, -14, 20 + 44 * sd - 44, 14)
        cx = (q[0] + q[2]) / 2
        n = fill_block(q, [(cx - 8, -8.5)] if sd == 1 else [], [(cx + 8, 4, cx + 14, 9)], [(cx - 8, -8.5)], sd * 17 + 5, ROOT, rect_minus, 5.2, trees)
        for k, v in n.items():
            tot[k] = tot.get(k, 0) + v
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
    bg = next(nn for nn in w.node_tree.nodes if nn.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = lin('#D8DADF'); bg.inputs['Strength'].default_value = 0.13
    for name, loc, en, ang in (('SUN', (12.35 * math.cos(math.radians(-137)), 12.35 * math.sin(math.radians(-137)), 9.65), 7.3, 18),
                               ('FILL', (1.5, -1.5, 7.5), 1.3 * 1.045, 60)):
        l = bpy.data.lights.new(name, 'SUN'); l.energy, l.angle = en, math.radians(ang)
        if name == 'SUN':
            l.use_temperature, l.temperature = True, 4300
        else:
            l.color = (1.0, 0.89, 0.75)
        o = bpy.data.objects.new(name, l); o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    EL, AZ = math.radians(35), math.radians(-45)
    VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))
    cd = bpy.data.cameras.new('cam'); cd.type, cd.ortho_scale, cd.clip_end = 'ORTHO', 134 * MU, 600
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam)
    cam.location = Vector((0, 0, 0)) + VIEW * 200
    cam.rotation_euler = (-cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    print('BLOCKS test counts', tot, '| objects', len(sc.objects), 'faces', sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH'))
    assert tot['tree'] >= 2 and tot['lawn'] >= 2 and tot['pad'] == 3, tot
    if argv:
        sc.render.filepath = argv[0]
        bpy.ops.render.render(write_still=True)
