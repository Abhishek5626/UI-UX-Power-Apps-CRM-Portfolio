# The portfolio city: one continuous street ground from layout_plan.py, built with the ground kit (elements/ground.py),
# one shared sun + sky rig (values from elements/diorama_work.py), the overview camera and one close-up camera per place.
# (The old 25 Dec lavender first draft that used this name is kept as city_draft_25dec.py.)
# Run: blender -b -P city.py -- <abs out.png>[,<out2.png>..] <samples> [camera[,camera2..]] [--places] [--pct N] [--size WxH]
#   camera: 'overview' (default, 1600x900) or a place camera 'cam_<key>' / '<key>' (e.g. my_studio, 1600x1200 = 22 m at 72.7 px/m)
#   samples 0 = build + checks only, no render.  --places adds the 7 city_blends/<place>.blend at their plots (step 3 on).
# Plan units are metres; the whole city hangs under one root empty scaled MU, so scene units = metres * MU (as the places).
import bpy, sys, os, math, types, random, bmesh
from mathutils import Vector, Matrix
sys.stdout.reconfigure(line_buffering=True)   # s7: progress lines reach the log as they happen

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'elements'))
sys.path.insert(0, HERE)
if 'PIL' not in sys.modules:   # Blender's python has no PIL; layout_plan only needs it to draw its plan image
    _s = types.ModuleType('PIL')
    _s.Image = _s.ImageDraw = types.SimpleNamespace()
    _s.ImageFont = types.SimpleNamespace(truetype=lambda *a, **k: None)
    sys.modules['PIL'] = _s
import layout_plan as L
import ground as G
from ground import (make_road_area, make_lane_line, make_crossing, make_pavement, make_kerb, make_grass, rounded, arc,
                    lin, shades, mat, TOWN_SCALE, ADULT_M, ROAD_T, PAVE_Z, KERB_H, GUTTER_W, MARK_K, DASH, GAP)

R = math.radians
MU = TOWN_SCALE / ADULT_M

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
REBUILD = '--rebuild-ground' in argv
NO_TINT = '--no-tint' in argv   # measure the places untinted (tint before/after)
opt = {}
for k in ('--pct', '--size'):
    if k in argv:
        i = argv.index(k); opt[k] = argv[i + 1]; del argv[i:i + 2]
PLACES_ON = None   # --places [key,key..]: None = no places, [] = all 7
KEYS = ('my_studio', 'starbucks', 'nike', 'my_work', 'mcdonalds', 'travel', 'say_hello')
if '--places' in argv:
    i = argv.index('--places')
    nxt = argv[i + 1].split(',') if i + 1 < len(argv) else []
    PLACES_ON = nxt if nxt and set(nxt) <= set(KEYS) else []
    del argv[i:i + 1 + bool(PLACES_ON)]
argv = [a for a in argv if a not in ('--rebuild-ground', '--no-tint', '--no-street', '--no-fill')]
assert argv and os.path.isabs(argv[0]), 'usage: -- <abs out.png> <samples> [camera] [--places] [--pct N] [--size WxH]'
OUT, SAMPLES = argv[0], int(argv[1]) if len(argv) > 1 else 48
CAM = argv[2] if len(argv) > 2 else 'overview'

# ---------------------------------------------------------------- render (copied from diorama_work.py)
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
sc.cycles.samples = max(SAMPLES, 1)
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
sc.view_settings.exposure = -0.12   # diorama_work EXPOSURE
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = OUT

# ---------------------------------------------------------------- the street net (all from layout_plan.STREETS)
BX0, BX1, BY0 = -170.0, 120.0, -100.0   # ground bounds: past every corner of the overview frame on the ground (x -163..109, y -89..)
COAST = L.COAST_Y
R_CORNER = 1.0                          # kerb radius where two streets meet

XS = [s for s in L.STREETS if s[1] == 'x']   # E-W streets: (name, 'x', y, x0, x1, carriageway, pavement)
YS = [s for s in L.STREETS if s[1] == 'y']   # N-S streets
MAIN = next(s for s in XS if s[0] == 'Main Street')
MAIN_S = MAIN[2] - MAIN[5] / 2


def ys_span(s):
    """Carriageway y span of a N-S street. Streets that stop at the plan's south edge run on to the ground bound (LAYOUT:
    streets run past the frame, no dead ends in view); Centre Avenue's carriageway joins Main Street's (T junction)."""
    lo = BY0 if s[3] <= -70 else s[3]
    hi = MAIN_S if s[0] == 'Centre Avenue' else s[4]
    return lo, hi


rows = []   # non-road bands between E-W carriageways: (y0, y1, street south, street north); E-W streets run on to the x bounds
xs = sorted(XS, key=lambda s: s[2])
edges = [(BY0, None)] + [e for s in xs for e in ((s[2] - s[5] / 2, s), (s[2] + s[5] / 2, s))] + [(COAST, None)]
for k in range(0, len(edges), 2):
    rows.append((edges[k][0], edges[k + 1][0], edges[k][1], edges[k + 1][1]))

islands = []   # kerbed blocks: (x0, y0, x1, y1, [S, E, N, W street or None])
for y0, y1, ss, sn in rows:
    cut = sorted((s for s in YS if ys_span(s)[0] < (y0 + y1) / 2 < ys_span(s)[1]), key=lambda s: s[2])
    xe = [(BX0, None)] + [e for s in cut for e in ((s[2] - s[5] / 2, s), (s[2] + s[5] / 2, s))] + [(BX1, None)]
    for k in range(0, len(xe), 2):
        islands.append((xe[k][0], y0, xe[k + 1][0], y1, [ss, xe[k + 1][1], sn, xe[k][1]]))
assert len(islands) == 15, len(islands)

# >>> ground: everything in build_ground() is cached in city_blends/ground.blend (key = sha1 of this block + ground.py,
# layout_plan.py, trees.py). Change any of them and the next run rebuilds (~20 min); --rebuild-ground forces it.
# zebra crossings wherever ROUTE crosses a carriageway: (x, y, road heading, carriageway width)
cross = []
for a, b in zip(L.ROUTE, L.ROUTE[1:]):
    for s in L.STREETS:
        lo, hi = (s[3], s[4]) if s[1] == 'x' else ys_span(s)
        if s[1] == 'x' and a[0] == b[0] and min(a[1], b[1]) < s[2] < max(a[1], b[1]) and lo < a[0] < hi:
            cross.append((a[0], s[2], 0, s[5]))
        if s[1] == 'y' and a[1] == b[1] and min(a[0], b[0]) < s[2] < max(a[0], b[0]) and lo < a[1] < hi:
            cross.append((s[2], a[1], 90, s[5]))
PLOT_HM = 1.1 / MU     # citymode PLOT_HALF (2.2 units square) in metres
TOP = PAVE_Z - 0.002   # block / plot ground 2 mm under the flags: a place's own plot slab (top at PAVE_Z) never z-fights it


def build_ground():
    """The whole street ground under ROOT; returns (Main Street dashes, placeholder boxes)."""
    G.FIBRES = 1500   # shortcut: kit grass is 6000 fibres/m2 (audit plate); 1500 keeps the 505 m2 park in GPU memory. Raise for park close-ups.
    # ---------------------------------------------------------------- materials not in the kit
    def plain(name, hexc, rough=0.8, **kw):
        return mat(name, lin(hexc), rough, **kw)


    M_PLOT = mat('plot_street', rand=shades('#C1C1C0', 0.03), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9, fine=0.12,
                 pores=0.3, pscale=40, bevel=0.004)   # citymode.py plot recipe: renders the shared street colour (228,215,203)
    M_SAND = plain('sand', '#CFC6AC', 0.9, bump=0.6, bscale=200, drift=0.05, dscale=6, fine=0.1, fscale=60)
    M_SEA = plain('sea', '#7FA9B4', 0.32, bump=0.15, bscale=12, drift=0.04, dscale=20)
    M_WOOD = plain('pier_wood', '#8A7058', 0.8, bump=0.4, bscale=120)
    M_MASS = plain('PLACEHOLDER_massing', '#B9B3A9', 0.85)   # test-framing stand-ins only: NOT the layout, replaced in step 5
    # Ground fix 1 (ground_r4 audit): square brick (182,160,137) = 0.87 of the slab, was (191,172,149): kit hex scaled per channel
    G._MATS['brick'] = mat('gk_brick_square', rand=shades('#797771', 0.02), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9,
                           fine=0.12, pores=0.3, pscale=40, bevel=0.0015, island=True)


    def prism(name, poly, z0, z1, m):
        bm = bmesh.new()
        G._prism(bm, poly, z0, z1)
        return G._finish(name, bm, m, ROOT)


    def rect_minus(r, holes):
        """Axis rects: r minus each hole, as up to 4 rects per hole."""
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


    # PLACEHOLDER massing: low grey-cream boxes on free lots, ONLY to judge the test framing. NOT the layout (filler-house kit = step 5).
    rnd = random.Random(4)
    taken = [(c[0] - L.PLOT / 2 - 2, c[1] - L.PLOT / 2 - 2, c[0] + L.PLOT / 2 + 2, c[1] + L.PLOT / 2 + 2) for n, c, f, k, s in L.PLACES]
    taken += [(L.SQUARE[0] - 1, L.SQUARE[1], L.SQUARE[2] + 1, L.SQUARE[3] + 12), L.PARK, (-8, -62, 8, -44)]
    inners = [(x0 + (s[3][6] if s[3] else 0) + 1, y0 + (s[0][6] if s[0] else 0) + 1, x1 - (s[1][6] if s[1] else 0) - 1,
               y1 - (s[2][6] if s[2] else 0) - 1) for x0, y0, x1, y1, s in islands]
    n_mass, boxes = 0, []
    for gx in range(int(BX0), int(BX1), 13):
        for gy in range(int(BY0), int(COAST), 13):
            x, y, w, h, z = gx + rnd.uniform(-2, 2), gy + rnd.uniform(-2, 2), rnd.uniform(2.6, 4.2), rnd.uniform(2.4, 3.6), rnd.uniform(3.0, 4.5)
            b = (x - w, y - h, x + w, y + h)
            if not any(q[0] <= b[0] and q[1] <= b[1] and b[2] <= q[2] and b[3] <= q[3] for q in inners):
                continue
            if any(t[0] < b[2] and b[0] < t[2] and t[1] < b[3] and b[1] < t[3] for t in taken):
                continue
            prism('PLACEHOLDER_mass', [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])], 0.0, z, M_MASS)
            taken.append(b); boxes.append(b); n_mass += 1
    # ---------------------------------------------------------------- ground
    # asphalt: ONE slab under the whole city (every carriageway and junction in one polygon: no seams); blocks sit on it as kerbed islands
    make_road_area((BX0, BY0, BX1, COAST), parent=ROOT)
    SQ_IN = (L.SQUARE[0] + 0.3, L.SQUARE[1] + 0.3, L.SQUARE[2] - 0.3, L.SQUARE[3] - 0.3)   # 0.30 m pale border = plot stone round the brick
    interiors = []
    for x0, y0, x1, y1, st in islands:
        c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        f = [s is not None for s in st]
        pw = [s[6] if s else 0.0 for s in st]
        rc = [R_CORNER if f[k - 1] and f[k] else 0.0 for k in range(4)]   # corner k starts side k
        for k in range(4):   # one kerb per street side, with the arc of its starting corner; N and W kerbs face away: wide gutter
            if not f[k]:
                continue
            t = (Vector(c[(k + 1) % 4]) - Vector(c[k])).normalized()
            cen = Vector(c[k]) + Vector((t.x - t.y, t.y + t.x)) * rc[k]
            path = (arc(cen, rc[k], 180 + 90 * k, 270 + 90 * k) if rc[k] else [c[k]]) + [tuple(Vector(c[(k + 1) % 4]) - t * rc[(k + 1) % 4])]
            make_kerb(path, side=1, parent=ROOT, gutter=GUTTER_W if k in (0, 1) else KERB_H - 0.03 + GUTTER_W)
        # shortcut: no kerb grime on the flags (kerbs= subdivides every flag: ~14 M tris city-wide, over the free GPU memory)
        if f[0]:
            make_pavement(rounded([c[0], c[1], (x1, y0 + pw[0]), (x0, y0 + pw[0])], {0: rc[0], 1: rc[1]}), 'slab', parent=ROOT)
        if f[2]:
            make_pavement(rounded([(x0, y1 - pw[2]), (x1, y1 - pw[2]), c[2], c[3]], {2: rc[2], 3: rc[3]}), 'slab', parent=ROOT)
        if f[1]:
            make_pavement((x1 - pw[1], y0 + pw[0], x1, y1 - pw[2]), 'slab', parent=ROOT)
        if f[3]:
            make_pavement((x0, y0 + pw[0], x0 + pw[3], y1 - pw[2]), 'slab', parent=ROOT)
        inner = (x0 + pw[3], y0 + pw[0], x1 - pw[1], y1 - pw[2])
        interiors.extend(rect_minus(inner, [L.PARK, SQ_IN]))

    # step 5: real ground inside every block (elements/blocks.py): lawns, gardens, courts, gravel, trees; the plain plot slab
    # (M_PLOT, top TOP) stays only under each place plot, so a place still sits on it with the 2 mm step
    from blocks import fill_block
    pc = [c for n, c, f, k, s in L.PLACES]
    inside = lambda p, q: q[0] <= p[0] < q[2] and q[1] <= p[1] < q[3]
    trees, tot = [], {}
    for k, q in enumerate(interiors):
        mine = [c for c in pc if inside(c, q)]
        for cx, cy in mine:
            r = (max(q[0], cx - PLOT_HM), max(q[1], cy - PLOT_HM), min(q[2], cx + PLOT_HM), min(q[3], cy + PLOT_HM))
            prism('block_ground', [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], 0.0, TOP, M_PLOT)
        bx = [b for b in boxes if inside(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), q)]
        for kk, v in fill_block(q, mine, bx, pc, 101 + 7 * k, ROOT, rect_minus, PLOT_HM, trees).items():
            tot[kk] = tot.get(kk, 0) + v
    print('CITY block interiors', len(interiors), tot)
    for x, y, h, w in cross:
        make_crossing((x, y), h, w, parent=ROOT)
    # Main Street centre dashes, broken at every junction mouth and at its crossing
    stops = sorted([(s[2] - s[5] / 2 - R_CORNER - 1.0, s[2] + s[5] / 2 + R_CORNER + 1.0) for s in YS
                    if ys_span(s)[0] < MAIN[2] and ys_span(s)[1] >= MAIN_S - 1e-6]
                   + [(x - 2.0, x + 2.0) for x, y, h, w in cross if h == 0 and y == MAIN[2]])
    t0, n_dash = BX0, 0
    for a0, a1 in stops + [(BX1, BX1)]:
        ln = a0 - t0
        if ln >= 8:   # ground_r4: no dashes on arms under 8 m
            k = int((ln + GAP) // (DASH + GAP))
            make_lane_line([(t0, MAIN[2]), (a0, MAIN[2])], MARK_K * MAIN[5], DASH, GAP, (ln - k * DASH - (k - 1) * GAP) / 2, parent=ROOT)
            n_dash += k
        t0 = max(t0, a1)

    # Studio Square (brick, pale border) and Square Gardens (grass, pale edging)
    make_pavement(SQ_IN, 'herringbone', parent=ROOT)
    lawn = rounded([(L.PARK[0], L.PARK[1]), (L.PARK[2], L.PARK[1]), (L.PARK[2], L.PARK[3]), (L.PARK[0], L.PARK[3])], 0.35)
    make_grass(lawn, parent=ROOT)
    make_kerb(lawn, height=PAVE_Z - ROAD_T + 0.045, width=0.12, side=1, closed=True, name='gk_edging', parent=ROOT, gutter=0)

    # coast: promenade (slab), sea-wall edging, beach sloping under the sea, sea, pier stub (lighthouse = step 7)
    make_pavement((BX0, COAST, BX1, L.BEACH_Y), 'slab', parent=ROOT)
    make_kerb([(BX1, L.BEACH_Y), (BX0, L.BEACH_Y)], height=PAVE_Z - ROAD_T + 0.03, width=0.3, side=1, name='sea_wall', parent=ROOT, gutter=0)
    bm = bmesh.new()
    pts = [(BX0 - 30, L.BEACH_Y, 0.03), (BX1 + 30, L.BEACH_Y, 0.03), (BX1 + 30, L.SEA_Y + 2, -0.12), (BX0 - 30, L.SEA_Y + 2, -0.12)]
    v = [bm.verts.new(p) for p in pts] + [bm.verts.new((p[0], p[1], -0.4)) for p in pts]
    bm.faces.new(v[:4]); bm.faces.new(v[4:][::-1])
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((v[i + 4], v[j + 4], v[j], v[i]))
    G._finish('beach', bm, M_SAND, ROOT)
    prism('sea', [(-600, L.SEA_Y - 0.5), (600, L.SEA_Y - 0.5), (600, 700), (-600, 700)], -0.6, -0.03, M_SEA)
    px0, py0, px1, py1 = L.PIER
    prism('pier_deck', [(px0, py0 - 0.5), (px1, py0 - 0.5), (px1, py1), (px0, py1)], 0.16, 0.30, M_WOOD)
    for y in range(int(py0) + 2, int(py1) + 1, 3):
        for x in (px0 + 0.25, px1 - 0.25):
            prism('pier_post', [(x - 0.14, y - 0.14), (x + 0.14, y - 0.14), (x + 0.14, y + 0.14), (x - 0.14, y + 0.14)], -0.6, 0.16, M_WOOD)

    return n_dash, n_mass
# <<< ground
import hashlib, json, time
print('CITY start ground', time.strftime('%H:%M:%S'))
GROUND_BLEND = os.path.join(HERE, 'city_blends', 'ground.blend')
_src = open(os.path.abspath(__file__), encoding='utf-8').read()
_h = hashlib.sha1(_src[_src.index('# >>> ground'):_src.index('# <<< ground')].encode())
for _f in ('elements/ground.py', 'layout_plan.py', 'elements/trees.py', 'elements/blocks.py'):
    _h.update(open(os.path.join(HERE, _f), 'rb').read())
GHASH = _h.hexdigest()
_meta = json.load(open(GROUND_BLEND + '.json')) if os.path.exists(GROUND_BLEND + '.json') else {}
if os.path.exists(GROUND_BLEND) and _meta.get('hash') == GHASH and not REBUILD:
    with bpy.data.libraries.load(GROUND_BLEND, link=False) as (src, dst):
        dst.collections = ['city_ground']
    sc.collection.children.link(dst.collections[0])
    ROOT = dst.collections[0].objects['city']
    n_dash, n_mass = _meta['n_dash'], _meta['n_mass']
    print('CITY ground from cache', GROUND_BLEND, GHASH[:10], time.strftime('%H:%M:%S'))
else:
    ROOT = bpy.data.objects.new('city', None)
    sc.collection.objects.link(ROOT)
    ROOT.scale = (MU,) * 3
    n_dash, n_mass = build_ground()
    gcol = bpy.data.collections.new('city_ground')
    sc.collection.children.link(gcol)
    for o in [ROOT] + list(ROOT.children_recursive):
        gcol.objects.link(o)
        sc.collection.objects.unlink(o)
    bpy.data.libraries.write(GROUND_BLEND, {gcol}, compress=False)
    json.dump({'hash': GHASH, 'n_dash': n_dash, 'n_mass': n_mass}, open(GROUND_BLEND + '.json', 'w'))
    print('CITY ground built and cached', GROUND_BLEND, GHASH[:10])

# s6 street pass (elements/street_mats.py): asphalt grain/patches/seams/tracks, per-flag tone + joints + grime, kerb edge, on city
# copies of the cached kit materials (ground.py and the cache stay as they are). --no-street = the s5 kit look.
if '--no-street' not in sys.argv:
    import street_mats as SM
    SB = (BX0, BY0, BX1, L.BEACH_Y + 2)
    _sm = SM.street_map(islands, SB, cross, R_CORNER, os.path.join(HERE, 'city_blends', 'street_map.npy'))
    print('CITY street pass', SM.apply([ROOT] + list(ROOT.children_recursive), MU, SB, _sm))


# ---------------------------------------------------------------- one city sun + sky (diorama_work.py values; door/deck spills stay in the places)
WORLD, SUN, FILL = 0.13, 7.3, 1.3
w = bpy.data.worlds.new('sky')
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = lin('#D8DADF')
bg.inputs['Strength'].default_value = WORLD


def sun(name, loc, energy, color, angle, k=0):
    l = bpy.data.lights.new(name, 'SUN')
    l.energy, l.color, l.angle = energy, color, angle
    if k:   # diorama_work kelvin()
        try:
            l.color = (1, 1, 1); l.use_temperature, l.temperature = True, k
        except AttributeError:
            l.color = color
    ob = bpy.data.objects.new(name, l)
    ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(ob)


SUN_AZ = R(-137)
sun('SUN', (12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65), SUN, (1.0, 0.80, 0.60), R(18), k=4300)
sun('FILL', (1.5, -1.5, 7.5), FILL * 1.045, (1.0, 0.89, 0.75), R(60))

# ---------------------------------------------------------------- places (step 3 on): from city_blends at their plots
BLEND = {'My Studio': 'my_studio', 'Starbucks': 'starbucks', 'Nike': 'nike', 'My Work': 'my_work', "McDonald's": 'mcdonalds',
         'Travel': 'travel', 'Say Hello': 'say_hello'}
placed = []
if PLACES_ON is not None:
    from pin import link_pins
    for n, (cx, cy), f, kind, s in L.PLACES:
        if n not in BLEND:
            continue
        key = BLEND[n]
        if PLACES_ON and key not in PLACES_ON:
            continue
        # appended, not instanced: the pins must be real scene objects for link_pins' light linking; datablock name clashes
        # between places only get .001 suffixes (the scripts' by-name look-ups ran when the blends were built)
        with bpy.data.libraries.load(os.path.join(HERE, 'city_blends', key + '.blend'), link=False) as (src, dst):
            assert key in src.collections, (key, list(src.collections))
            dst.collections = [key]
        col = dst.collections[0]
        sc.collection.children.link(col)
        root = next(o for o in col.objects if o.parent is None and o.type == 'EMPTY')
        root.location = (cx * MU, cy * MU, PAVE_Z * MU)   # no rotation: every place was lit facing -Y
        placed.append(key)
    link_pins(sc)   # after the sun: pins take no sun and cast no shadow

# ---------------------------------------------------------------- plot edging (step 3): a cream stone band round EVERY place plot
# One closed ring mesh per plot (no corner joints): inner edge 1 cm inside the plot slab, 0.15 m wide outside it, top +1.5 cm over
# the plot / flags, bottom sunk into the block ground. Lit stone target ~(214,203,190) vs plot ground (231,219,208).
EDGE_W, EDGE_UP, EDGE_IN = 0.15, 0.015, 0.01
M_EDGE = mat('plot_edging', rand=shades('#ABAAA7', 0.02), rough=0.7, bump=0.3, bscale=90, drift=0.05, dscale=6, fine=0.08, bevel=0.006)
PLOT_H = 1.1 / MU   # citymode PLOT_HALF (2.2 units square) in metres
for n, (cx, cy), f, kind, s in L.PLACES:
    bm = bmesh.new()
    ri, ro = PLOT_H - EDGE_IN, PLOT_H + EDGE_W
    sq = lambda r, z: [bm.verts.new((cx + a * r, cy + b * r, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ot, it, ob, ib = sq(ro, PAVE_Z + EDGE_UP), sq(ri, PAVE_Z + EDGE_UP), sq(ro, TOP - 0.02), sq(ri, TOP - 0.02)
    for k in range(4):
        j = (k + 1) % 4
        for q in ((ot[k], ot[j], it[j], it[k]), (ob[k], ib[k], ib[j], ob[j]), (ob[k], ob[j], ot[j], ot[k]), (ib[k], it[k], it[j], ib[j])):
            bm.faces.new(q)
    G._finish('plot_edging', bm, M_EDGE, ROOT)

# s4 tuning values (sRGB 0-255 base colours for '#col' overrides; measured runs in QUEUE.md)
BAND_RGB = (10, 64, 72)
NIKE_T = {'#col roof_rim': (82, 89, 100), 'charcoal_shade': (0.5, 1.0, 1.4), 'shoebox_dark': (0.5, 1.0, 2.3), 'roof_dark': (0.5, 1.0, 1.7)}
WORK_FASCIA = (122, 127, 138)
WORK_T = {'#light lamp_wash': (0.6, (1.0, 0.62, 0.36))}
HELLO_POOL = (0.6, (1.0, 0.56, 0.20))   # s7 t1 (1.0, (1, .64, .27)): pool L 243 sat .10, +25 over the paving   # energy x, colour (r5 44 W (1, .77, .42) read sat .13)
# s7 prop moves, city metres in the place's own frame (roots are pure translations): (name prefixes, near (x, y, r) or None, dx, dy)
MOVES = {'travel': [(('sglobe',), None, 0.0, -0.30),                         # globe off the side shutter, toward the front lip
                    (('finger_',), None, 0.42, -1.78),                      # fingerpost beside the globe (screen right)
                    (('bench_', 'suitcase', 'strap', 'handle'), (2.94, -3.27, 0.9), 0.39, 1.38)],   # s7 t2 (0.72, 1.71) read 16 px; bench: one plaza corner by the globe
         'mcdonalds': []}
CANOPY_K = 1.0   # s7: 0.85 lost the canopy in the render (ribs only): off until checked; McD parasol canopy radius x (QUEUE 5: a sitter hidden by the parasol)
# ---------------------------------------------------------------- city-side tint pass (the parked audit scripts stay untouched)
# key -> {material base name: (hue, saturation, value) of a Hue/Sat node put after the colour that feeds Base Color};
# '#light <name>': (energy x, colour) for the place's own lights. Values found by measuring city_s2_studio.png (QUEUE open list).
TINT = {'my_studio': {'blossom_studio': (0.515, 0.70, 1.20),     # blossom mid (201,153,146) -> ~(225,190,180)
                      'gk_blade': (0.5, 0.97, 1.05), 'gk_soil': (0.5, 0.97, 1.05),   # lawn shade (83,96,48) -> (112,126,70)
                      '#light lantern_pool': (0.78, (1.0, 0.64, 0.08))},   # pool: warm, +8 L over the surround
        # Starbucks (AUDIT r5 open list): wood sat x0.7 value x0.75 (sign board (211,129,70) -> ~(141,84,50)); fascia/wall green
        # toward #1F4636, lit L under 75 (was L 90; the wall green_panel already renders L 62 hue 135 in the city: untouched); parasol dark side sat 0.30 and lighter (was (126,114,215) sat 0.47)
        # t1 (sat 0.7 val 0.75): clad lit (214,130,70) L 149 sat .67 -> (196,136,96) L 150 sat .51; band hue 0.58 L 91 -> 82 still olive;
        # parasol emit (0.6,0.5,1)@0.55: dark side sat .48 -> .18, L 126 -> 184 (overshot)
        # t2 (sat 0.8 val 0.5): clad lit (168,99,51) L 115 sat .70; band hue 0.64 val 0.6: L 60 but hue 57 sat .20 (grey olive)
        'starbucks': {'clad': (0.5, 0.65, 0.45), 'fascia': (0.5, 0.65, 0.45),
                      # s4: the band takes a colour override (City s3 lesson: Hue/Sat (0.5,1.6,0.7) stuck at L 67 hue 92 olive)
                      '#col band_green': BAND_RGB,
                      '#emit parasol': ((0.40, 0.31, 1.0), 0.50)},
        # s4 Nike (AUDIT r5 list): rim top -> (128,117,106); blacks: building p1 13 -> >=20, skirting L23 -> 30
        'nike': NIKE_T,
        # s4 My Work (QUEUE open list): navy sign/fascia mount -> (70,68,64); lamp wash on the brick L <= 205
        'my_work': WORK_T,
        # s7 (QUEUE open lists): Travel window glow +25 %; Say Hello lamp pool warmer (r5 sat .13); McDonald's roof plants lighter
        'travel': {'#emitx win_glow_travel': 1.25},
        'say_hello': {'#light lamp_pool': (HELLO_POOL[0], HELLO_POOL[1])},
        'mcdonalds': {'roof_leaf': (0.5, 1.0, 1.45)}}


def tint(m, hue, sat, val):
    N, Lk = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    hs = N.new('ShaderNodeHueSaturation')
    hs.inputs['Hue'].default_value, hs.inputs['Saturation'].default_value, hs.inputs['Value'].default_value = hue, sat, val
    bc = b.inputs['Base Color']
    if bc.links:
        src = bc.links[0].from_socket
        for to in [l.to_socket for l in Lk if l.from_socket == src]:   # base colour and the translucent mix alike
            Lk.new(hs.outputs['Color'], to)
        Lk.new(src, hs.inputs['Color'])
    else:
        hs.inputs['Color'].default_value = bc.default_value
        Lk.new(hs.outputs['Color'], bc)


def override(m, rgb):
    N, Lk = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    c = N.new('ShaderNodeRGB')
    c.outputs[0].default_value = (*lin('#%02X%02X%02X' % tuple(rgb))[:3], 1)
    bc = b.inputs['Base Color']
    tos = [l.to_socket for l in Lk if bc.links and l.from_socket == bc.links[0].from_socket] or [bc]
    for to in tos:   # base colour and any translucent mix fed by the same source
        Lk.new(c.outputs[0], to)


# s4 My Work tree (QUEUE open item 1): the r5 corner tree hid 56% of the side door + 22% of the window. Move its group (planter,
# plants, trunk, crown) into the open paving right of the side window, behind the back-right corner; leaf cards that would land
# inside the building are dropped. Local place units (diorama_work: mx = -0.80 + m*MU, my = -0.30 + m*MU).
TREE_OLD, TREE_NEW = (6.4 + 0.9, 1.0 + 0.05), (7.45, 5.85)


def move_work_tree(col):
    root = col.objects['my_work']
    mxw, myw = (lambda v: -0.80 + v * MU), (lambda v: -0.30 + v * MU)
    d = Vector((mxw(TREE_NEW[0]) - mxw(TREE_OLD[0]), myw(TREE_NEW[1]) - myw(TREE_OLD[1]), 0))
    cx, cy, r = mxw(TREE_OLD[0]), myw(TREE_OLD[1]), 0.45 * MU
    moved = []
    for o in col.all_objects:
        if o.parent is not root or o.type not in ('MESH', 'CURVE'):
            continue
        if o.name.split('.')[0] in ('tree_branch', 'tree_leaves'):
            moved.append(o); continue
        bb = [Vector(c) for c in o.bound_box]
        c = sum(bb, Vector()) / 8 + o.location
        if abs(c.x - cx) < r and abs(c.y - cy) < r and o.name.split('.')[0] in ('planter', 'planter_soil', 'core', 'leaves'):
            moved.append(o)
    lv = next(o for o in moved if o.name.split('.')[0] == 'tree_leaves')
    bm = bmesh.new(); bm.from_mesh(lv.data)
    bm.verts.ensure_lookup_table()
    seen_, drop = set(), []
    for v0 in bm.verts:   # one leaf card = one connected island
        if v0.index in seen_:
            continue
        isl, st = [], [v0]
        seen_.add(v0.index)
        while st:
            v = st.pop(); isl.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen_:
                    seen_.add(w.index); st.append(w)
        q = sum((v.co for v in isl), Vector()) / len(isl) + d
        if q.x < mxw(6.4) + 0.01 and myw(1.0) - 0.01 < q.y < myw(5.4) + 0.01:
            drop += isl
    bmesh.ops.delete(bm, geom=drop, context='VERTS')
    bm.to_mesh(lv.data); bm.free()
    for o in moved:
        o.location += d
    print('CITY my_work tree moved', len(moved), 'objects by m', tuple(round(v / MU, 2) for v in d), '| leaf verts dropped', len(drop))
    return len(moved)


def work_fascia(col, rgb):
    """QUEUE 'fascia navy': the 0.12 m edge faces of the roof slabs (roof_zinc) read navy. They get their own material copy."""
    n = 0
    for o in [o for o in col.all_objects if o.name.split('.')[0] == 'roof_slab']:
        me = o.data
        big = max(me.polygons, key=lambda f: f.area).normal
        m = next(m for m in me.materials if m.name.split('.')[0] == 'roof_zinc').copy()
        m.name = 'roof_fascia'
        override(m, rgb)
        me.materials.append(m)
        for f in me.polygons:
            if abs(f.normal.dot(big)) < 0.5:
                f.material_index = len(me.materials) - 1
                n += 1
    print('CITY my_work fascia faces', n)


def move_props(col, key):
    root = col.objects[key]
    bpy.context.view_layer.update()
    n = 0
    for pre, near, dx, dy in MOVES.get(key, []):
        for o in [o for o in col.all_objects if o.parent is root and o.name.split('.')[0].startswith(pre)]:
            if near:
                vs = o.data.vertices if o.type == 'MESH' else []   # matrices + bound_box are stale before a depsgraph update
                c = (root.matrix_world.inverted() @ o.matrix_world @ (sum((v.co for v in vs), Vector()) / max(1, len(vs)))) / MU
                if math.hypot(c.x - near[0], c.y - near[1]) > near[2]:
                    continue
            o.location += Vector((dx * MU, dy * MU, 0))
            n += 1
    return n


def shrink_canopy(col, k):
    pole = next(o for o in col.all_objects if o.name.split('.')[0] == 'parasol_pole')
    ax = pole.matrix_world.translation
    n = 0
    for o in [o for o in col.all_objects if o.name.split('.')[0] in ('parasol', 'parasol_ribs')]:
        mw = o.matrix_world.copy()
        S = Matrix.Translation(ax) @ Matrix.Diagonal((k, k, 1, 1)) @ Matrix.Translation(-ax)
        o.matrix_world = S @ mw
        n += 1
    return n


tinted = []
for key in placed:
    if not NO_TINT and key in MOVES:
        print('CITY s7 moved', key, move_props(bpy.data.collections[key], key))
    if not NO_TINT and key == 'mcdonalds' and CANOPY_K != 1.0:
        print('CITY s7 parasol canopy x%.2f' % CANOPY_K, shrink_canopy(bpy.data.collections[key], CANOPY_K))
    if key == 'my_work' and not NO_TINT:
        move_work_tree(bpy.data.collections[key])
        work_fascia(bpy.data.collections[key], WORK_FASCIA)
    col = bpy.data.collections[key]
    mats = {m for o in col.all_objects if o.type == 'MESH' for m in o.data.materials if m}   # this place's own copies only
    for name, t in ({} if NO_TINT else TINT.get(key, {})).items():
        if name.startswith('#emit '):   # emission colour + strength of a self-glowing material (parasol)
            for m in [m for m in mats if m.name.split('.')[0] == name[6:]]:
                b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
                b.inputs['Emission Color'].default_value = (*t[0], 1)
                b.inputs['Emission Strength'].default_value = t[1]
                tinted.append(name)
            assert name in tinted, (key, name)
            continue
        if name.startswith('#emitx '):   # emission strength x (emission-only glows and Principled emission alike)
            for m in [m for m in mats if m.name.split('.')[0] == name[7:]]:
                for nd in m.node_tree.nodes:
                    if nd.type == 'EMISSION':
                        nd.inputs['Strength'].default_value *= t
                    elif nd.type == 'BSDF_PRINCIPLED':
                        nd.inputs['Emission Strength'].default_value *= t
                tinted.append(name)
            assert name in tinted, (key, name)
            continue
        if name.startswith('#light '):
            lo = next(o for o in col.all_objects if o.type == 'LIGHT' and o.name.split('.')[0] == name[7:])
            lo.data.energy *= t[0]
            lo.data.color = t[1]
            tinted.append(name[7:])
            continue
        if name.startswith('#col '):   # colour override: a flat base colour replaces whatever fed Base Color
            hit = [m for m in mats if m.name.split('.')[0] == name[5:]]
            assert hit, (key, name)
            for m in hit:
                override(m, t)
            tinted.append(name)
            continue
        hit = [m for m in mats if m.name.split('.')[0] == name]
        assert hit, (key, name)
        for m in hit:
            tint(m, *t)
        tinted.append(name)
print('CITY tints', tinted, time.strftime('%H:%M:%S'))

# ---------------------------------------------------------------- cameras (ortho, az -45, el 35: the audit angles)
EL, AZ = R(35), R(-45)
VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))


def camera(name, tgt_m, width_m):
    cd = bpy.data.cameras.new(name)
    cd.type, cd.ortho_scale = 'ORTHO', width_m * MU
    cd.clip_start, cd.clip_end = 0.1, 600
    ob = bpy.data.objects.new(name, cd)
    tgt = Vector(tgt_m) * MU
    ob.location = tgt + VIEW * 200
    ob.rotation_euler = (tgt - ob.location).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(ob)
    return ob


cams = {'overview': (camera('cam_overview', (-27, 47, 0), 168), (1600, 900))}   # LAYOUT: ortho 168 m, target (-27, 47, 0)
for n, (cx, cy), f, kind, s in L.PLACES:   # LAYOUT: 22 m, target plot centre + 2 m; 1600 px wide = 72.7 px/m (audit scale)
    key = BLEND.get(n) or n.lower().replace("'", '').replace(' ', '_')
    cams[key] = (camera('cam_' + key, (cx, cy, 2.0), 22), (1600, 1200))
cams['arrival'] = (camera('cam_arrival', (*L.ARRIVAL, 2.0), 22), (1600, 1200))
cams['street'] = (camera('cam_street', (2.5, -1.5, 0), 16), (1200, 900))   # s6: Main Street / Centre Avenue corner + zebra south of My Studio
cams['beach'] = (camera('cam_beach', (-46, 81, 0), 30), (1600, 1200))   # water r2: shoreline + wet sand + boat0 wake close-up

# ---------------------------------------------------------------- self-check
bpy.context.view_layer.update()
gnd = [o for o in ROOT.children_recursive if o.type == 'MESH' and not o.name.startswith(('sea', 'beach', 'pier', 'blk_shrub', 'tree_'))]   # shrubs sit sunk in the beds
zmin = min((o.matrix_world @ Vector(c)).z for o in gnd for c in o.bound_box) / MU
lows = sorted({o.name.split('.')[0] for o in gnd if min((o.matrix_world @ Vector(c)).z for c in o.bound_box) / MU > 0.2})
ztop = max((o.matrix_world @ Vector(c)).z for o in gnd if o.name.startswith('block_ground') for c in o.bound_box) / MU
assert abs(zmin) < 1e-4, zmin
assert not lows, ('ground pieces starting above 0.2 m', lows)
assert abs(ztop - TOP) < 1e-4, ztop
assert len(cross) == 4, cross
# step 5: settle every block tree on what is really under its trunk (a few landed on a bed edge / gravel 3-5 cm lower): trunk
# + leaves move together, foot 1 cm into the ground. shortcut: done after the cache load, move into blocks.py at the next rebuild.
_dg = bpy.context.evaluated_depsgraph_get()
_tr = [o for o in ROOT.children_recursive if o.name.split('.')[0] in ('tree_branch', 'tree_leaves')]
_settled = 0
for o in [o for o in _tr if o.name.split('.')[0] == 'tree_branch']:
    p = o.matrix_world.translation.copy()
    q = p + Vector((0, 0, 0.5 * MU))
    for _ in range(12):
        h = sc.ray_cast(_dg, q, Vector((0, 0, -1)))
        if not h[0] or h[4].name.split('.')[0] not in ('tree_branch', 'tree_leaves'):
            break
        q = h[1] - Vector((0, 0, 1e-5))
    if h[0] and abs(p.z - h[1].z) > 0.005 * MU:
        dz = (h[1].z - p.z) / MU - 0.01
        for t in [t for t in _tr if (t.location - o.location).length < 1e-4]:
            t.location.z += dz
        _settled += 1
print('CITY block trees settled', _settled)
bpy.context.view_layer.update()
# step 5: nothing in the block interiors floats (trunk feet, shrubs, hedges, placeholder boxes vs the ground under them)
_dg = bpy.context.evaluated_depsgraph_get()
_fl, _nf = [], 0
for o in ROOT.children_recursive:
    if o.name.split('.')[0] not in ('tree_branch', 'blk_shrub', 'blk_hedge', 'PLACEHOLDER_mass', 'blk_step'):
        continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    p = (sum(bb, Vector()) / 8) if o.type == 'MESH' else o.matrix_world.translation.copy()
    z0 = min(v.z for v in bb) if o.type == 'MESH' else p.z
    q = Vector((p.x, p.y, z0 + 0.5 * MU))
    for _ in range(8):   # first hit under the object that is not the object itself
        h = sc.ray_cast(_dg, q, Vector((0, 0, -1)))
        if not h[0] or h[4] != o:
            break
        q = h[1] - Vector((0, 0, 1e-5))
    _nf += 1
    g = (z0 - h[1].z) / MU if h[0] else 99
    if g > 0.03:
        _fl.append((o.name, round(g, 3)))
print('CITY block objects checked %d, floating > 3 cm: %d %s' % (_nf, len(_fl), _fl[:6]))
assert not _fl, _fl[:6]
# s8: every PLACEHOLDER_ box -> a filler house on its pad, then street life (elements/city_fill.py). Runs after the cache load and
# the ground checks above, so the cached ground block and its hash stay as they are. --no-fill = the s7 look.
FILL_PTS = []
if '--no-fill' not in sys.argv:
    import city_fill
    FILL = city_fill.run(sc, ROOT, MU, islands, cross, placed, os.path.join(HERE, 'city_blends'))
    FILL_PTS = json.load(open(os.path.join(HERE, 'city_blends', 'fill_points.json')))['filler_south_points_world']
cams['life'] = (camera('cam_life', (*(FILL['view'] if FILL_PTS else (62, 2)), 1.5), 20), (1200, 900))   # s8: Main Street east: filler houses, trees, lamps, people
if FILL_PTS:   # r5 (29 Dec audit): Studio Square paving + edges + people, street/arrival people + lane traffic, life framing
    import r5_fixes
    R5 = r5_fixes.run(sc, ROOT, MU, cams, cross)
print('CITY islands %d | crossings %s | Main dashes %d | placeholder boxes %d | ground min z %.4f m | plot top %.4f m (flags %.4f) | places %s' % (
    len(islands), [(round(x, 1), round(y, 1)) for x, y, h, w in cross], n_dash, n_mass, zmin, ztop, PAVE_Z, placed))
_pc = {BLEND[n]: c for n, c, f, k, s_ in L.PLACES if n in BLEND and BLEND[n] in placed}
print('CITY place distances m', sorted((round(math.dist(_pc[a], _pc[b]), 1), a, b) for a in _pc for b in _pc if a < b)[:4])
print('CITY objects %d, faces %d' % (len(sc.objects), sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH')))

# ---------------------------------------------------------------- shots: one build, any number of cameras (the build takes ~20 min)
# frame edges: a ray from every 20th border pixel must hit geometry (no void); probes: pixel spots of named surfaces -> <out>.json
import json
from bpy_extras.object_utils import world_to_camera_view
PROBES = {'road': (-20, 1.9), 'road_ML': (-20, -41.2), 'pave_main': (-20, 5.0), 'pave_ML': (-20, -36.0), 'grass': (27, 23),
          'plot_ground': (-58, 11.7), 'brick': (-6, 14), 'promenade': (-30, 68), 'beach': (-30, 73.5), 'sea': (-30, 110),
          'sq_border': (-14.85, 15), 'studio_plot': (3.5, 27)}


def to_px(cam, p, W, H):
    q = world_to_camera_view(sc, cam, p)
    return q.x * W, (1 - q.y) * H


def seen(dg, fwd, p, ok):
    """True when the camera ray through world point p first hits an object whose name passes ok() (ortho: rays are parallel)."""
    hit, loc, nrm, i, ob, mx = sc.ray_cast(dg, p - fwd * 60, fwd)
    return hit and ok(ob.name) and (loc - p).length < 0.03


_KERB = []


def kerb_obs():
    if not _KERB:
        _KERB.append({o.name for o in ROOT.children_recursive if o.type == 'MESH' and o.data.materials and
                      all(m and 'gk_kerb' in m.name for m in o.data.materials)})
    return _KERB[0]


def place_probes(key, cam, W, H, dg, fwd):
    """Pixel spots per material of a loaded place, for measuring the city render with PIL (each spot visible from the camera)."""
    col = bpy.data.collections[key]
    obs = {o.name: o for o in col.all_objects}
    base = lambda n: n.split('.')[0]
    sun_d = -(bpy.data.objects['SUN'].matrix_world.to_quaternion() @ Vector((0, 0, -1)))
    rnd, out = random.Random(7), {}
    def surf(name, n):   # face centres facing the camera
        pts = []
        for o in [o for o in col.all_objects if o.type == 'MESH' and base(o.name) == name]:
            me = o.evaluated_get(dg).to_mesh()
            fs = [(o.matrix_world @ f.center, (o.matrix_world.to_3x3() @ f.normal).normalized()) for f in me.polygons]
            o.evaluated_get(dg).to_mesh_clear()
            pts += [c for c, nn in fs if nn.dot(-fwd) > 0.3]
        rnd.shuffle(pts)
        return [c for c in pts[:n * 3] if seen(dg, fwd, c, lambda h: h in obs and base(h) == name)][:n]
    if key == 'my_studio':
        out['blossom'] = [to_px(cam, c, W, H) for c in surf('tree_blossom', 400)]
        out['lamp'] = [to_px(cam, c, W, H) for c in surf('lantern_glow', 60)]
        gb = next(o for o in col.all_objects if base(o.name) == 'gk_grassbase')
        bb = [gb.matrix_world @ Vector(c) for c in gb.bound_box]
        x0, x1, y0, y1, zt = min(v.x for v in bb), max(v.x for v in bb), min(v.y for v in bb), max(v.y for v in bb), max(v.z for v in bb)
        lit, shade = [], []
        for _ in range(1500):
            p = Vector((rnd.uniform(x0, x1), rnd.uniform(y0, y1), zt + 0.5))
            h = sc.ray_cast(dg, p, Vector((0, 0, -1)))
            if not (h[0] and base(h[4].name) in ('gk_blade', 'gk_grassbase') and h[4].name in obs):
                continue
            if not seen(dg, fwd, h[1], lambda n: n in obs and base(n) in ('gk_blade', 'gk_grassbase')):
                continue
            (shade if sc.ray_cast(dg, h[1] + sun_d * 0.03, sun_d)[0] else lit).append(to_px(cam, h[1], W, H))
        out['lawn_lit'], out['lawn_shade'] = lit, shade
        lg = next(o for o in col.all_objects if base(o.name) == 'lantern_glow').matrix_world.translation
        for k, r0, r1 in (('pool', 0.12, 0.30), ('pool_surround', 0.55, 0.85)):   # metres from the lantern centre
            pts = []
            for _ in range(500):
                a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(r0, r1) * MU
                h = sc.ray_cast(dg, Vector((lg.x + r * math.cos(a), lg.y + r * math.sin(a), lg.z + 0.5)), Vector((0, 0, -1)))
                if h[0] and h[4].name in obs and base(h[4].name) in ('bed', 'plot', 'paver', 'slab', 'boulder') and seen(dg, fwd, h[1], lambda n: n == h[4].name):
                    pts.append(to_px(cam, h[1], W, H))
            out[k] = pts
    if key == 'say_hello':   # s7: the lamp pool on the brick paving vs the paving 1.3-1.7 m out (QUEUE: >= +8 L, sat .18-.22 at L 228-234)
        lg = next(o for o in col.all_objects if o.type == 'LIGHT' and base(o.name) == 'lamp_pool').matrix_world.translation
        for k, r0, r1 in (('pool', 0.15, 0.45), ('pool_surround', 1.3, 1.7)):
            pts = []
            for _ in range(600):
                a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(r0, r1) * MU
                h = sc.ray_cast(dg, Vector((lg.x + r * math.cos(a), lg.y + r * math.sin(a), (PAVE_Z + 0.25) * MU)), Vector((0, 0, -1)))
                if h[0] and base(h[4].name) in ('brick', 'joints', 'plot', 'gk_flag') and seen(dg, fwd, h[1], lambda n: n == h[4].name):
                    pts.append(to_px(cam, h[1], W, H))
            out[k] = pts
    for name in PROBE_MATS.get(key, ()):   # visible faces of one material, split sun-lit / shade (normal + shadow ray)
        lit, shade, top = [], [], []
        for o in [o for o in col.all_objects if o.type == 'MESH']:
            slots = [base(sl.material.name) if sl.material else '' for sl in o.material_slots]
            if name not in slots:
                continue
            me = o.evaluated_get(dg).to_mesh()
            fs = []
            for f in me.polygons:   # 6 random spots per face (big flat boxes have few faces)
                if f.material_index < len(slots) and slots[f.material_index] == name:
                    vs, nn = [me.vertices[i].co for i in f.vertices], (o.matrix_world.to_3x3() @ f.normal).normalized()
                    for _ in range(6):
                        wt = [rnd.random() ** 2 for _ in vs]
                        fs.append((o.matrix_world @ (sum((v * w_ for v, w_ in zip(vs, wt)), Vector()) / sum(wt)), nn))
            o.evaluated_get(dg).to_mesh_clear()
            rnd.shuffle(fs)
            for c, nn in fs[:400]:
                if nn.dot(-fwd) <= 0.2 or not seen(dg, fwd, c, lambda h: h == o.name):
                    continue
                sh = nn.dot(sun_d) <= 0.05 or sc.ray_cast(dg, c + nn * 0.003, sun_d)[0]
                (shade if sh else lit).append(to_px(cam, c, W, H))
                if not sh and nn.z > 0.7:
                    top.append(to_px(cam, c, W, H))
        out['mat_' + name + '_lit'], out['mat_' + name + '_shade'] = lit, shade
        if top:
            out['mat_' + name + '_top'] = top
    # plot seam (step 3): spot triples per plot side, 0.25 m inside the plot, on the edging midline, 0.25 m past the edging
    plot = next(o for o in col.all_objects if base(o.name) == 'plot')
    pb = [plot.matrix_world @ Vector(c) for c in plot.bound_box]
    px0, px1, py0, py1, pz = min(v.x for v in pb), max(v.x for v in pb), min(v.y for v in pb), max(v.y for v in pb), max(v.z for v in pb)
    gnames = {o.name for o in ROOT.children_recursive}
    is_edge = lambda nm: base(nm) == 'plot_edging'
    down = lambda q: sc.ray_cast(dg, q + Vector((0, 0, 0.5)), Vector((0, 0, -1)))
    em, eo = (EDGE_W / 2 - EDGE_IN / 2) * MU, (EDGE_W + 0.25) * MU
    seam, ring = [], {'edging': 0, 'place_on_top': 0, 'gap': []}
    for side, (a0, a1, nrm) in {'S': ((px0, py0), (px1, py0), (0, -1)), 'E': ((px1, py0), (px1, py1), (1, 0)),
                                'N': ((px0, py1), (px1, py1), (0, 1)), 'W': ((px0, py0), (px0, py1), (-1, 0))}.items():
        nv = Vector((*nrm, 0))
        for t in [i / 120 for i in range(-1, 122)]:   # 8.7 cm past both ends (edging is 15 cm): the corners are probed too
            e = Vector((a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t, pz))
            he = down(e + nv * em)
            if he[0] and is_edge(he[4].name):
                ring['edging'] += 1
            elif he[0] and he[4].name in obs:
                ring['place_on_top'] += 1
            else:
                ring['gap'].append((side, round(t, 3), base(he[4].name) if he[0] else None))
            if not 0.02 < t < 0.98:
                continue
            hi, ho = down(e - nv * 0.25 * MU), down(e + nv * eo)
            if not (he[0] and is_edge(he[4].name) and ho[0] and ho[4].name in gnames and not is_edge(ho[4].name)):
                continue
            if not hi[0] or hi[4].name not in obs or hi[1].z - pz > 0.1 * MU:
                continue
            if all(seen(dg, fwd, h[1], lambda n, h=h: n == h[4].name) for h in (hi, he, ho)):
                seam.append((side, base(hi[4].name) + '|' + base(ho[4].name), to_px(cam, hi[1], W, H), to_px(cam, he[1], W, H),
                             to_px(cam, ho[1], W, H)))
    out['seam3'], out['edging_ring'] = seam, ring
    if key in ('mcdonalds', 'travel', 'say_hello'):   # s7: visible surface points per object group (a px ray grid took ~1 h per place)
        pts, gp = {}, {'travel': ('sglobe', 'shutter', 'finger_', 'bench_'), 'say_hello': ('tree_ring', 'tree_soil'), 'mcdonalds': ()}[key]
        flat = ('pin', 'plot', 'brick', 'joints', 'seam', 'paver', 'slab', 'tile', 'gk_', 'signpill')
        for o in [o for o in col.all_objects if o.type == 'MESH' and not o.hide_render and not o.get('pin_part')]:
            b_ = base(o.name)
            grp = next((p_ for p_ in gp if b_.startswith(p_)), None)
            if grp is None and b_.startswith(flat):
                continue
            me = o.evaluated_get(dg).data
            vs = [o.matrix_world @ v.co for v in me.vertices]
            step = max(1, len(vs) // (150 if grp else 8))   # scene.ray_cast costs ~10 ms here: keep a few thousand rays per place
            for c in vs[::step]:
                if seen(dg, fwd, c, lambda h: h == o.name):
                    pts.setdefault(grp or 'props', []).append(to_px(cam, c, W, H))
        g_m = [m for m in bpy.data.materials if m.name.startswith('win_glow_travel')] if key == 'travel' else []
        for o in [o for o in col.all_objects if o.type == 'MESH' and any(m in g_m for m in o.data.materials)]:
            for f in list(o.data.polygons)[::max(1, len(o.data.polygons) // 60)]:
                c = o.matrix_world @ f.center
                if seen(dg, fwd, c, lambda h: h == o.name):
                    pts.setdefault('glow', []).append(to_px(cam, c, W, H))
        pc = col.objects[key].matrix_world.translation
        for o in [o for o in ROOT.children_recursive if o.name in kerb_obs()]:   # kerb vertices within 14 m of the plot centre
            mw = o.matrix_world
            for v in o.data.vertices:
                c = mw @ v.co
                q = world_to_camera_view(sc, cam, c)
                if (c - pc).length < 14 * MU and 0 < q.x < 1 and 0 < q.y < 1:
                    pts.setdefault('kerb', []).append(to_px(cam, c, W, H))
        out['pts'] = pts
        print('CITY s7 probe pts', key, {k: len(v) for k, v in pts.items()}, time.strftime('%H:%M:%S'))
    if key in ('nike', 'my_work', 'starbucks'):   # s4: every 4th px -> (x, y, object, material) of the first hit
        fr = [cam.matrix_world @ p for p in cam.data.view_frame(scene=sc)]
        g, stp, MI_CACHE = [], 4, {}
        for j in range(1, H, stp):
            for i in range(1, W, stp):
                u, v = i / W, j / H
                q = fr[3].lerp(fr[0], u).lerp(fr[2].lerp(fr[1], u), v) - fwd * 60
                for _ in range(6):   # skip hidden boolean cutters (ray_cast still hits them)
                    hit, loc, nrm, fi, ob, mx_ = sc.ray_cast(dg, q, fwd)
                    if not (hit and ob.hide_render):
                        break
                    q = loc + fwd * 1e-4
                if hit and ob.name in obs:
                    ms = ob.material_slots
                    if ob.name not in MI_CACHE:   # s7: evaluated mesh once per object (per ray it took ~1 h per place at 2 px)
                        me_ = ob.evaluated_get(dg).data if ob.type == 'MESH' else None
                        a_ = [0] * len(me_.polygons) if me_ else []
                        if me_:
                            me_.polygons.foreach_get('material_index', a_)
                        MI_CACHE[ob.name] = a_
                    a_ = MI_CACHE[ob.name]
                    mi = a_[fi] if fi < len(a_) else 0
                    g.append((i, j, base(ob.name), base(ms[mi].material.name) if mi < len(ms) and ms[mi].material else ''))
        out['grid'] = g
    if key == 'my_work':   # s4: tree cover of the side door + window (camera rays from a grid on each side glass)
        root = col.objects['my_work'].matrix_world
        gl = [o for o in col.all_objects if base(o.name) == 'glass']
        side = []
        for o in gl:
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            ex = [max(v[i] for v in bb) - min(v[i] for v in bb) for i in range(3)]
            if ex[0] < ex[1] * 0.2:
                side.append((ex[2], o, bb))
        side.sort(key=lambda t: -t[0])   # taller = door
        cov = {}
        for nm, (hz, o, bb) in zip(('door', 'window'), side):
            x = max(v.x for v in bb)
            y0, y1, z0, z1 = min(v.y for v in bb), max(v.y for v in bb), min(v.z for v in bb), max(v.z for v in bb)
            n = tr = 0
            for a in range(1, 20):
                for b_ in range(1, 30):
                    p = Vector((x, y0 + (y1 - y0) * a / 20, z0 + (z1 - z0) * b_ / 30))
                    h = sc.ray_cast(dg, p - fwd * 60, fwd)
                    n += 1
                    tr += h[0] and base(h[4].name) in ('tree_leaves', 'tree_branch')
            cov[nm] = round(tr / n, 3)
        out['tree_cover'] = cov
        mxw, myw = (lambda v: -0.80 + v * MU), (lambda v: -0.30 + v * MU)
        # lantern wash region on the front wall (diorama_work px['lamp_wash']: u LPU+.2..+.55, z LPZ +-.35) as a px box; the wall
        # brick there is material clay_front (brick_work is the paving)
        bx = [to_px(cam, root @ Vector((mxw(u), myw(1.0), z * MU)), W, H) for u in (5.75, 6.1) for z in (1.7, 2.4)]
        out['lamp_box'] = (min(q[0] for q in bx), min(q[1] for q in bx), max(q[0] for q in bx), max(q[1] for q in bx))
    etop = PAVE_Z + EDGE_UP
    near = [round((v.z / MU - etop) * 1000, 1) for o in col.all_objects if o.type == 'MESH' and not o.get('pin_part')
            for v in [o.matrix_world @ Vector(c) for c in o.bound_box]
            if min(abs(v.x - px0), abs(v.x - px1), abs(v.y - py0), abs(v.y - py1)) < 0.03 * MU and abs(v.z / MU - etop) < 0.003]
    out['coplanar_with_edging_mm'] = near[:10]   # place geometry within 3 mm of the edging top AT the plot edge = z-fight risk
    # nothing floats: the plot and every place object bottom vs the city plot ground under it
    gaps = []
    for o in col.all_objects:   # ray down from each object's bottom centre to whatever is under it
        if o.type != 'MESH' or o.get('pin_part') or o.hide_render or base(o.name) in ('signpill',):
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        c = sum(bb, Vector()) / 8
        z0 = min(v.z for v in bb)
        h = sc.ray_cast(dg, Vector((c.x, c.y, z0 - 1e-5)), Vector((0, 0, -1)))
        g = (z0 - h[1].z) / MU if h[0] else 99
        if g > 0.03:
            gaps.append((o.name, round(g, 3)))
    out['floating_over_3cm'] = sorted(gaps, key=lambda t: -t[1])[:15]
    out['leftover_plate'] = [o.name for o in col.all_objects if base(o.name) in ('plate', 'plinth', 'floor', 'backdrop')]
    out['plot_z_m'], out['block_top_m'] = pz / MU, TOP
    out['root_matrix_pure_translation'] = all(abs(col.objects[key].matrix_world[i][j] - (i == j)) < 1e-9 for i in range(3) for j in range(3))
    walls = [o for o in col.all_objects if base(o.name) in ('wallsW', 'wallsC', 'roofW', 'roofC', 'parapetW', 'cladboard', 'walls', 'fascia', 'sheet')]
    wp = [to_px(cam, o.matrix_world @ Vector(c), W, H) for o in walls for c in o.bound_box]
    out['building_px_box'] = (min(p[0] for p in wp), min(p[1] for p in wp), max(p[0] for p in wp), max(p[1] for p in wp))
    pr = next((o for o in col.all_objects if o.get('halo') and 'theme' in o), None)   # the place's 3D pin in this camera
    if pr:
        b = pin_box(cam, pr, W, H, dg)
        out['pin'] = {'theme': pr['theme'], 'box': b, 'clear_px': roof_y(cam, pr, W, H, dg, b[0], b[2]) - b[3], 'roof_ob': ROOF_HIT[0]}
    return out


PIN_MIN_PX, PIN_AIM_PX, PIN_CLEAR_OV = 28, 30, 12   # overview: pin height >= 28 px; tip >= 12 px over the roofline in its columns
PROBE_MATS = {'starbucks': ('clad', 'fascia', 'green_panel', 'green_panel_shade', 'band_green', 'parasol'),   # tint check materials
              'nike': ('roof_rim', 'roof_rim_shade', 'swoosh_side', 'charcoal_shade', 'frame', 'roof_dark', 'plaster_nike'),
              'my_work': ('clay_front', 'roof_zinc', 'roof_fascia')}


def pin_parts(root):
    return [o for o in root.children_recursive if o.type == 'MESH' and not o.name.startswith('pin.halo')]


def pin_box(cam, root, W, H, dg):
    pp = [to_px(cam, o.matrix_world @ v.co, W, H) for o in pin_parts(root) for v in o.evaluated_get(dg).data.vertices]
    return min(p[0] for p in pp), min(p[1] for p in pp), max(p[0] for p in pp), max(p[1] for p in pp)


ROOF_HIT = [None]


def own_key(root):
    """The place collection a pin belongs to (s4: the roofline is that place's only; Nike's roof sat above Starbucks' pin columns)."""
    return next(c.name for c in root.users_collection if c.name in placed)


def roof_y(cam, root, W, H, dg, u0, u1):
    """Top px row of non-pin geometry of the pin's own place in the pin's screen columns (the ground is lower)."""
    top = H
    for key in [own_key(root)]:
        for o in bpy.data.collections[key].all_objects:
            if o.type != 'MESH' or o.get('pin_part') or o.hide_render:
                continue
            bb = [to_px(cam, o.matrix_world @ Vector(c), W, H) for c in o.bound_box]
            if max(b[0] for b in bb) < u0 or min(b[0] for b in bb) > u1 or min(b[1] for b in bb) >= top:
                continue
            for v in o.evaluated_get(dg).data.vertices:
                x, y = to_px(cam, o.matrix_world @ v.co, W, H)
                if u0 <= x <= u1 and y < top:
                    top = y
                    ROOF_HIT[0] = o.name   # which object sets the roofline (close-up pin check)
    return top


def overview_pins(cam, W, H):
    """Scale each pin about its tip to read >= PIN_MIN_PX tall, then lift it to PIN_CLEAR_OV px over its roofline. Returns undo list."""
    undo, rep = [], []
    pz = to_px(cam, Vector((0, 0, 0)), W, H)[1] - to_px(cam, Vector((0, 0, 1)), W, H)[1]   # px per unit of height
    for root in [o for o in sc.objects if o.get('halo') and 'theme' in o]:
        # s4: anchor_ob says 'pin_anchor' in every blend; appended places renamed theirs .001.. so take the one in this place
        anchor = next(o for o in bpy.data.collections[own_key(root)].all_objects if o.name.split('.')[0] == root['anchor_ob'])
        undo.append((root, root.scale.copy(), root.location.copy(), anchor, anchor.scale.copy()))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        b = pin_box(cam, root, W, H, dg)
        k = max(1.0, PIN_AIM_PX / (b[3] - b[1]))
        root.scale *= k
        anchor.scale *= k
        for _ in range(3):
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            b = pin_box(cam, root, W, H, dg)
            clear = roof_y(cam, root, W, H, dg, b[0], b[2]) - b[3]
            if clear >= PIN_CLEAR_OV:
                break
            root.location.z += (PIN_CLEAR_OV + 1 - clear) / pz
        rep.append({'pin': root.name, 'scale_x': round(k, 3), 'h_px': round(b[3] - b[1], 1), 'w_px': round(b[2] - b[0], 1),
                    'clear_px': round(clear, 1), 'box': [round(v, 1) for v in b]})
        assert b[3] - b[1] >= PIN_MIN_PX and clear >= PIN_CLEAR_OV, rep[-1]
    print('CITY overview pins', rep)
    return undo, rep


outs, keys = OUT.split(','), CAM.split(',')
assert len(outs) == len(keys), 'one out path per camera'
for out, key in zip(outs, keys):
    key, _, smp = key.partition(':')   # camera:64 = that camera at 64 samples
    sc.cycles.samples = int(smp) if smp else max(SAMPLES, 1)
    key, _, pct = key.partition('@')   # camera@75 = render that camera at 75 %
    key = key[4:] if key.startswith('cam_') else key
    assert key in cams, ('unknown camera', key, sorted(cams))
    sc.camera, (sc.render.resolution_x, sc.render.resolution_y) = cams[key]
    if '--size' in opt:
        sc.render.resolution_x, sc.render.resolution_y = map(int, opt['--size'].split('x'))
    sc.render.resolution_percentage = int(pct or opt.get('--pct', 100))
    bpy.context.view_layer.update()
    cam, dg = sc.camera, bpy.context.evaluated_depsgraph_get()
    W_, H_ = int(sc.render.resolution_x * sc.render.resolution_percentage / 100), int(sc.render.resolution_y * sc.render.resolution_percentage / 100)
    fr = [cam.matrix_world @ p for p in cam.data.view_frame(scene=sc)]   # top-right, bottom-right, bottom-left, top-left
    fwd = (cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))).normalized()
    miss, n_ray = [], 0
    for u, v in [(i / W_, e) for i in range(0, W_ + 1, 20) for e in (0.0, 1.0)] + [(e, j / H_) for j in range(0, H_ + 1, 20) for e in (0.0, 1.0)]:
        u, v = min(max(u, 0.0005), 0.9995), min(max(v, 0.0005), 0.9995)
        p = fr[3].lerp(fr[0], u).lerp(fr[2].lerp(fr[1], u), v) - fwd * 50
        n_ray += 1
        if not sc.ray_cast(dg, p, fwd)[0]:
            miss.append((round(u * W_), round(v * H_)))
    pp = {}
    for k, (x, y) in PROBES.items():
        q = world_to_camera_view(sc, cam, Vector((x, y, PAVE_Z)) * MU)
        if 0 < q.x < 1 and 0 < q.y < 1:
            pp[k] = (round(q.x * W_), round((1 - q.y) * H_))
    info = {'probes': pp, 'misses': miss, 'px_per_m': W_ / (cam.data.ortho_scale / MU), 'size': (W_, H_)}
    info['fillers'] = [to_px(cam, Vector(q), W_, H_) for q in FILL_PTS]   # s8: filler south-wall points (brightness check)
    if key in placed:
        info['place'] = place_probes(key, cam, W_, H_, dg, fwd)
    undo = []
    if key == 'overview':   # step 5 measure: 5 sample block interiors (central half, no place plot, no park/square) + the land outline
        smp = []
        for x0, y0, x1, y1, st in islands:
            pw = [t[6] if t else 0.0 for t in st]
            a0, b0, a1, b1 = x0 + pw[3], y0 + pw[0], x1 - pw[1], y1 - pw[2]
            r = (a0 + (a1 - a0) / 4, b0 + (b1 - b0) / 4, a1 - (a1 - a0) / 4, b1 - (b1 - b0) / 4)
            if any(r[0] - 6 < c[0] < r[2] + 6 and r[1] - 6 < c[1] < r[3] + 6 for n, c, f, k_, s_ in L.PLACES):
                continue
            if any(r[0] < z[2] and z[0] < r[2] and r[1] < z[3] and z[1] < r[3] for z in (L.PARK, L.SQUARE)):
                continue
            poly = [to_px(cam, Vector((x, y, PAVE_Z)) * MU, W_, H_) for x, y in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))]
            if all(0 <= u < W_ and 0 <= v < H_ for u, v in poly):
                smp.append(((r[2] - r[0]) * (r[3] - r[1]), [round(x0), round(y0)], poly))
        info['blocks'] = [(c, pl) for a, c, pl in sorted(smp, key=lambda t: -t[0])[:5]]
        info['land'] = [to_px(cam, Vector((x, y, 0)) * MU, W_, H_) for x, y in ((BX0, BY0), (BX1, BY0), (BX1, COAST), (BX0, COAST))]
    if key == 'overview' and placed:
        undo, info['pins'] = overview_pins(cam, W_, H_)
    json.dump(info, open(out + '.json', 'w'))
    print('CITY camera %s %dx%d | border rays %d, misses %d %s' % (cam.name, W_, H_, n_ray, len(miss), miss[:8]))
    if SAMPLES > 0:
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print('CITY rendered', out)
    for root, rs, rl, anchor, as_ in undo:   # the overview pin scale is for that camera only
        root.scale, root.location, anchor.scale = rs, rl, as_
