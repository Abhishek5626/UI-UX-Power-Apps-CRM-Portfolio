# The portfolio city: one continuous street ground from layout_plan.py, built with the ground kit (elements/ground.py),
# one shared sun + sky rig (values from elements/diorama_work.py), the overview camera and one close-up camera per place.
# (The old 25 Dec lavender first draft that used this name is kept as city_draft_25dec.py.)
# Run: blender -b -P city.py -- <abs out.png>[,<out2.png>..] <samples> [camera[,camera2..]] [--places] [--pct N] [--size WxH]
#   camera: 'overview' (default, 1600x900) or a place camera 'cam_<key>' / '<key>' (e.g. my_studio, 1600x1200 = 22 m at 72.7 px/m)
#   samples 0 = build + checks only, no render.  --places adds the 7 city_blends/<place>.blend at their plots (step 3 on).
# Plan units are metres; the whole city hangs under one root empty scaled MU, so scene units = metres * MU (as the places).
import bpy, sys, os, math, types, random, bmesh
from mathutils import Vector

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
PLACES_ON = '--places' in argv
opt = {}
for k in ('--pct', '--size'):
    if k in argv:
        i = argv.index(k); opt[k] = argv[i + 1]; del argv[i:i + 2]
argv = [a for a in argv if a != '--places']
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
ROOT = bpy.data.objects.new('city', None)
sc.collection.objects.link(ROOT)
ROOT.scale = (MU,) * 3
G.FIBRES = 1500   # shortcut: kit grass is 6000 fibres/m2 (audit plate); 1500 keeps the 505 m2 park in GPU memory. Raise for park close-ups.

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


# ---------------------------------------------------------------- ground
# asphalt: ONE slab under the whole city (every carriageway and junction in one polygon: no seams); blocks sit on it as kerbed islands
make_road_area((BX0, BY0, BX1, COAST), parent=ROOT)
SQ_IN = (L.SQUARE[0] + 0.3, L.SQUARE[1] + 0.3, L.SQUARE[2] - 0.3, L.SQUARE[3] - 0.3)   # 0.30 m pale border = plot stone round the brick
TOP = PAVE_Z - 0.002   # block / plot ground 2 mm under the flags: a place's own plot slab (top at PAVE_Z) never z-fights it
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
    for q in rect_minus(inner, [L.PARK, SQ_IN]):
        prism('block_ground', [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])], 0.0, TOP, M_PLOT)

# zebra crossings wherever ROUTE crosses a carriageway: (x, y, road heading, carriageway width)
cross = []
for a, b in zip(L.ROUTE, L.ROUTE[1:]):
    for s in L.STREETS:
        lo, hi = (s[3], s[4]) if s[1] == 'x' else ys_span(s)
        if s[1] == 'x' and a[0] == b[0] and min(a[1], b[1]) < s[2] < max(a[1], b[1]) and lo < a[0] < hi:
            cross.append((a[0], s[2], 0, s[5]))
        if s[1] == 'y' and a[1] == b[1] and min(a[0], b[0]) < s[2] < max(a[0], b[0]) and lo < a[1] < hi:
            cross.append((s[2], a[1], 90, s[5]))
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

# PLACEHOLDER massing: low grey-cream boxes on free lots, ONLY to judge the test framing. NOT the layout (filler-house kit = step 5).
rnd = random.Random(4)
taken = [(c[0] - L.PLOT / 2 - 2, c[1] - L.PLOT / 2 - 2, c[0] + L.PLOT / 2 + 2, c[1] + L.PLOT / 2 + 2) for n, c, f, k, s in L.PLACES]
taken += [(L.SQUARE[0] - 1, L.SQUARE[1], L.SQUARE[2] + 1, L.SQUARE[3] + 12), L.PARK, (-8, -62, 8, -44)]
inners = [(x0 + (s[3][6] if s[3] else 0) + 1, y0 + (s[0][6] if s[0] else 0) + 1, x1 - (s[1][6] if s[1] else 0) - 1,
           y1 - (s[2][6] if s[2] else 0) - 1) for x0, y0, x1, y1, s in islands]
n_mass = 0
for gx in range(int(BX0), int(BX1), 13):
    for gy in range(int(BY0), int(COAST), 13):
        x, y, w, h, z = gx + rnd.uniform(-2, 2), gy + rnd.uniform(-2, 2), rnd.uniform(2.6, 4.2), rnd.uniform(2.4, 3.6), rnd.uniform(3.0, 4.5)
        b = (x - w, y - h, x + w, y + h)
        if not any(q[0] <= b[0] and q[1] <= b[1] and b[2] <= q[2] and b[3] <= q[3] for q in inners):
            continue
        if any(t[0] < b[2] and b[0] < t[2] and t[1] < b[3] and b[1] < t[3] for t in taken):
            continue
        prism('PLACEHOLDER_mass', [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])], 0.0, z, M_MASS)
        taken.append(b); n_mass += 1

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
if PLACES_ON:
    from pin import link_pins
    for n, (cx, cy), f, kind, s in L.PLACES:
        if n not in BLEND:
            continue
        key = BLEND[n]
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

# ---------------------------------------------------------------- self-check
bpy.context.view_layer.update()
gnd = [o for o in ROOT.children_recursive if o.type == 'MESH' and not o.name.startswith(('sea', 'beach', 'pier'))]
zmin = min((o.matrix_world @ Vector(c)).z for o in gnd for c in o.bound_box) / MU
lows = sorted({o.name.split('.')[0] for o in gnd if min((o.matrix_world @ Vector(c)).z for c in o.bound_box) / MU > 0.2})
ztop = max((o.matrix_world @ Vector(c)).z for o in gnd if o.name.startswith('block_ground') for c in o.bound_box) / MU
assert abs(zmin) < 1e-4, zmin
assert not lows, ('ground pieces starting above 0.2 m', lows)
assert abs(ztop - TOP) < 1e-4, ztop
assert len(cross) == 4, cross
print('CITY islands %d | crossings %s | Main dashes %d | placeholder boxes %d | ground min z %.4f m | plot top %.4f m (flags %.4f) | places %s' % (
    len(islands), [(round(x, 1), round(y, 1)) for x, y, h, w in cross], n_dash, n_mass, zmin, ztop, PAVE_Z, placed))
print('CITY objects %d, faces %d' % (len(sc.objects), sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH')))

# ---------------------------------------------------------------- shots: one build, any number of cameras (the build takes ~20 min)
# frame edges: a ray from every 20th border pixel must hit geometry (no void); probes: pixel spots of named surfaces -> <out>.json
import json
from bpy_extras.object_utils import world_to_camera_view
PROBES = {'road': (-20, 1.9), 'road_ML': (-20, -41.2), 'pave_main': (-20, 5.0), 'pave_ML': (-20, -36.0), 'grass': (27, 23),
          'plot_ground': (-58, 11.7), 'brick': (-6, 14), 'promenade': (-30, 68), 'beach': (-30, 73.5), 'sea': (-30, 110),
          'sq_border': (-14.85, 15), 'studio_plot': (3.5, 27)}
outs, keys = OUT.split(','), CAM.split(',')
assert len(outs) == len(keys), 'one out path per camera'
for out, key in zip(outs, keys):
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
    json.dump({'probes': pp, 'misses': miss, 'px_per_m': W_ / (cam.data.ortho_scale / MU)}, open(out + '.json', 'w'))
    print('CITY camera %s %dx%d | border rays %d, misses %d %s' % (cam.name, W_, H_, n_ray, len(miss), miss[:8]))
    if SAMPLES > 0:
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print('CITY rendered', out)
