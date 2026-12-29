# Island chain, stage 2: four small square cut-stone islands on a diagonal, linked by stone bridges (danielyesung.com layout idea).
#   blender -b --factory-startup -P island/island.py            (env ISL_SAMPLES, ISL_AO_DIST)
# 1 My Studio (start: My Studio on a raised terrace, Home, chai corner, pier)  2 My Work (+ How I Work, pond + little bridge)
# 3 Travel + Say Hello (dog spot, fenced garden)  4 Places I love (Starbucks, Nike, McDonald's, dock)
# Design language: island/DESIGN_LANGUAGE.md. Bake = AO into vertex colour (COLOR_0 = flat albedo x AO), no textures.
# Out: island/assets/isl_<id>_raw.glb per island (+ island_raw.glb = all four, for the stage-1 page) + island.json (schema: island/ASSETS.md).
import bpy, bmesh, os, math, json, random, time
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'assets')
os.makedirs(OUT, exist_ok=True)
SAMPLES = int(os.environ.get('ISL_SAMPLES', 128))
T0 = time.time()
rnd = random.Random(7)
log = lambda *a: print('ISL %5.0fs' % (time.time() - T0), *a, flush=True)

HX, HY, RC = 12.0, 10.0, 2.5      # island half sizes + corner radius (m): 24 x 20
TOP = 1.0                          # paving height above the water (z = 0)
EAST_Y, WEST_Y = -6.5, 0.5        # bridge landings (local y) on the east / west kerb; centres step +30 x, -7 y so they line up
# chain runs upper-left -> lower-right on screen (camera looks north), like the reference's whole-world view
ISLANDS = [('studio', 'My Studio', -45.0, 10.5), ('work', 'My Work', -15.0, 3.5),
           ('travel', 'Travel & Say Hello', 15.0, -3.5), ('brands', 'Places I love', 45.0, -10.5)]
# place key -> (island, local x, y, max footprint m, tri cap, z stretch)
PLACES = {'my_studio': ('studio', -3.0, 4.2, 10.0, 30000, 1.6), 'my_work': ('work', 3.3, 5.1, 7.8, 18000, 1.1),
          'travel': ('travel', -5.0, 5.0, 8.2, 15000, 1.0), 'say_hello': ('travel', 6.0, 5.4, 7.6, 13000, 1.0),
          'starbucks': ('brands', -6.8, 5.2, 6.8, 13000, 1.0), 'nike': ('brands', 0.6, 5.4, 6.8, 13000, 1.0),
          'mcdonalds': ('brands', 8.2, 4.8, 6.6, 13000, 1.0)}

# ---------------------------------------------------------------- scene, GPU, light (same rig as stage 1)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type != 'CPU'
assert any(d.use for d in prefs.devices), 'no OptiX GPU device'
sc.cycles.device = 'GPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_adaptive_sampling = False


def hexc(h, a=1.0):
    h = h.lstrip('#'); s = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in s) + (a,)


w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = hexc('#D8DADF'); bg.inputs['Strength'].default_value = 0.13

# ---------------------------------------------------------------- helpers
MATS = {}


def mat(name, col, emit=0.0, rough=0.8):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = hexc(col); b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m
    return m


def obj_from_bm(name, bm, m=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if m:
        me.materials.append(m)
    return o


def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = o.data; o.modifiers.clear(); o.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


def box(name, c, s, m, rz=0.0, bevel=0.06, tilt=0.0, seg=1, tiltx=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    M = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Rotation(tiltx, 4, 'X')
    bmesh.ops.transform(bm, matrix=M @ Matrix.Diagonal((*s, 1)), verts=bm.verts)
    o = obj_from_bm(name, bm, m)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = min(bevel, min(s) * 0.3); b.segments = seg; b.limit_method = 'NONE'
        apply_mods(o)
    return o


def cyl(name, c, r, h, m, n=10, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, vec=Vector(c) + Vector((0, 0, h / 2)), verts=bm.verts)
    return obj_from_bm(name, bm, m)


def wheel(c, r, wd, rz, m):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r, radius2=r, depth=wd)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=bm.verts)
    return obj_from_bm('wheel', bm, m)


def ball(name, c, r, m, sub=2, sq=1.0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((1, 1, sq, 1)), verts=bm.verts)
    o = obj_from_bm(name, bm, m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def join(objs, name):
    objs = [o for o in objs if o.type == 'MESH']
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def rrect(hx, hy, r, n_corner=6):
    pts = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        for i in range(n_corner + 1):
            a = math.radians(a0 + 90 * i / n_corner)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def along(pts, step):
    segs = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    L = sum(math.dist(a, b) for a, b in segs); n = max(4, round(L / step)); d = L / n
    out, acc, k = [], 0.0, 0
    for i in range(n):
        t = i * d
        while acc + math.dist(*segs[k]) < t:
            acc += math.dist(*segs[k]); k += 1
        a, b = segs[k]; f = (t - acc) / max(1e-6, math.dist(a, b))
        out.append(((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), math.atan2(b[1] - a[1], b[0] - a[0])))
    return out, d


def inside_rr(x, y, hx, hy, r):
    qx, qy = abs(x) - hx + r, abs(y) - hy + r
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r < 0


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / max(1e-9, ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


# ---------------------------------------------------------------- palette (flat matte colours; *glow* names = GlowMaterial at export)
STONE = mat('stone', '#CDBDA4'); STONE2 = mat('stone_dk', '#B9A88F'); KERB = mat('kerb', '#DCCDB5'); CAP = mat('cap', '#E6DAC6')
PAVE = [mat('pave1', '#E8DCC8'), mat('pave2', '#E2D4BD'), mat('pave3', '#EDE3D2')]; PATHM = mat('path', '#D3C3A9')
G1, G2, EDGE = mat('lawn1', '#5F9440'), mat('lawn2', '#6FA34A'), mat('lawn_edge', '#C9B89C'); HEDGE = mat('hedge', '#3F7A3F')
LEAF = [mat('leaf_g1', '#4E8A3A'), mat('leaf_g2', '#6E9F45'), mat('leaf_au', '#E2A13A'), mat('leaf_pk', '#E99CB4'), mat('leaf_g3', '#3F7A3F')]
NEEM = mat('leaf_neem', '#7FAE4A'); BARK = mat('bark', '#6B4A33')
POST = mat('post', '#2F3B3A'); GLOW = mat('lamp_glow', '#FFD9A0', emit=6.0); WIN = mat('win_glow', '#FFCF8A', emit=1.5)
WOOD = mat('wood', '#9A6A43'); SEAT = mat('seat', '#B5552F'); POT = mat('pot', '#B8643C'); MARI = mat('marigold', '#F29A1E')
MARI2 = mat('marigold2', '#F6C531'); AWN = mat('awning', '#C8473A'); AWN2 = mat('awning2', '#F4EBDD'); TEAL = mat('teal', '#2F7F7A')
BRASS = mat('brass', '#C99A3A'); BLACK = mat('black', '#262626'); WHITE_P = mat('white_paint', '#F4EFE6'); RICK = mat('rick_yellow', '#F2C230')
RICK2 = mat('rick_green', '#2E7D4F'); TYRE = mat('tyre', '#2B2B2B'); WATER = mat('pond_water', '#5E9EA0', rough=0.3)
CREAM = mat('house_cream', '#EBD9B4'); SALMON = mat('house_salmon', '#E9A68A'); BRICK = mat('brick', '#B9573F'); GREY = mat('roof_grey', '#9C978F')
SCOOT = [mat('sc_red', '#C8473A'), mat('sc_blue', '#3F6FA8'), mat('sc_cream', '#EFE3C8'), mat('sc_teal', '#3E8C8A')]
BOARD = [mat('bd_teal', '#2F7F7A'), mat('bd_red', '#B0583F'), mat('bd_yel', '#E8B73A')]
RG = [mat('rg%d' % i, c) for i, c in enumerate(('#C8473A', '#F2B43C', '#E4E0D6', '#D9487E', '#F08A2E', '#F7D46A'))]
RG_PETAL = mat('rg_petal', '#3E8C8A'); FRUIT = [mat('fr_or', '#F08A2E'), mat('fr_gr', '#7FAE4A'), mat('fr_red', '#C8473A')]

# per-island build state (local coords; converted to world when the island is done)
S = {}


def new_state():
    return {'parts': [], 'trees': [], 'spots': [], 'col': [], 'walk': [], 'ramps': [], 'holes': [], 'paths': [], 'skip_kerb': [], 'marks': {}}


def add(*objs):
    S['parts'].extend(objs)


def spot(x, y, r):
    S['spots'].append((x, y, r))


def collide(c, s, rz=0.0):
    S['col'].append([c[0], c[1], c[2], s[0] / 2, s[1] / 2, s[2] / 2, rz])


def free(x, y, r, pad=0.0):
    if not inside_rr(x, y, HX - 1.3, HY - 1.3, RC):
        return False
    if any(math.hypot(x - a, y - b) < r + c + pad for a, b, c in S['spots']):
        return False
    return not any(seg_dist((x, y), a, b) < r + 0.85 for pl in S['paths'] for a, b in zip(pl, pl[1:]))


# ---------------------------------------------------------------- props
def lamp(x, y):
    add(cyl('lp', (x, y, TOP), 0.16, 0.25, POST, 8), cyl('lp', (x, y, TOP), 0.07, 3.1, POST, 8),
        box('lh', (x, y, TOP + 3.25), (0.42, 0.42, 0.12), POST, bevel=0.03), ball('lamp_glow', (x, y, TOP + 3.02), 0.2, GLOW, sub=1))
    spot(x, y, 0.4); collide((x, y, TOP + 1.6), (0.3, 0.3, 3.2))


def bench(x, y, rz=0.0, z=TOP):
    R_ = Matrix.Rotation(rz, 3, 'Z')
    at = lambda dx, dy, dz: Vector((x, y, z)) + R_ @ Vector((dx, dy, dz))
    add(box('bs', at(0, 0, 0.45), (1.8, 0.5, 0.1), SEAT, rz, 0.03), box('bb', at(0, 0.24, 0.8), (1.8, 0.08, 0.42), SEAT, rz, 0.03),
        *[box('bl', at(sx, 0, 0.22), (0.1, 0.5, 0.44), POST, rz, 0.02) for sx in (-0.75, 0.75)])
    spot(x, y, 1.0); collide((x, y, z + 0.45), (1.8, 0.6, 0.9), rz)


def planter(x, y, z=TOP):
    add(cyl('pt', (x, y, z), 0.55, 0.55, POT, 12, r2=0.65))
    for i in range(7):
        a = i / 7 * 6.28; d = 0 if i == 0 else 0.35
        add(ball('mg', (x + d * math.cos(a), y + d * math.sin(a), z + 0.68 + (0.1 if i == 0 else 0)), 0.2, MARI if i % 2 else MARI2, sub=1))
    spot(x, y, 0.7); collide((x, y, z + 0.4), (1.3, 1.3, 0.8))


def potted(x, y, z=TOP, s=1.0):
    add(cyl('pp', (x, y, z), 0.28 * s, 0.45 * s, POT, 10, r2=0.34 * s))
    for i in range(3):
        a = i * 2.1
        add(ball('ppl', (x + 0.13 * s * math.cos(a), y + 0.13 * s * math.sin(a), z + (0.65 + 0.1 * i) * s), 0.24 * s, LEAF[i % 2], sub=1))
    spot(x, y, 0.4 * s); collide((x, y, z + 0.4 * s), (0.7 * s, 0.7 * s, 0.8 * s))


def tulsi(x, y):   # tulsi vrindavan: a little square shrine-pot with the holy basil on top
    add(box('tv', (x, y, TOP + 0.45), (0.75, 0.75, 0.9), WHITE_P, bevel=0.05), box('tv2', (x, y, TOP + 0.93), (0.9, 0.9, 0.08), POT, bevel=0.03),
        box('tv3', (x, y - 0.38, TOP + 0.45), (0.3, 0.04, 0.35), AWN, bevel=0.0))
    for i in range(4):
        add(ball('tl', (x + 0.12 * math.cos(i * 1.6), y + 0.12 * math.sin(i * 1.6), TOP + 1.15 + 0.08 * i), 0.18, NEEM, sub=1))
    spot(x, y, 0.6); collide((x, y, TOP + 0.6), (0.9, 0.9, 1.2))


def bollard(x, y):
    add(cyl('bo', (x, y, TOP), 0.14, 0.7, POST, 8), ball('bc', (x, y, TOP + 0.72), 0.15, POST, sub=1))
    spot(x, y, 0.25)


def signboard(x, y, rz, col):
    R_ = Matrix.Rotation(rz, 3, 'Z'); at = lambda dx, dz: Vector((x, y, TOP)) + R_ @ Vector((dx, 0, dz))
    add(box('sp', at(-0.6, 0.8), (0.1, 0.1, 1.6), WOOD, rz, 0.02), box('sp', at(0.6, 0.8), (0.1, 0.1, 1.6), WOOD, rz, 0.02),
        box('sb', at(0, 1.45), (1.5, 0.1, 0.6), col, rz, 0.04), box('sf', at(0, 1.45), (1.36, 0.13, 0.12), WHITE_P, rz, 0.0))
    spot(x, y, 0.8); collide((x, y, TOP + 0.9), (1.5, 0.3, 1.8), rz)


def rangoli(x, y, s=1.0):
    for i, r in enumerate((2.0, 1.75, 1.45, 1.05, 0.7, 0.32)):
        add(cyl('rangoli', (x, y, TOP), r * s, 0.02 + i * 0.006, RG[i], n=32))
    for k in range(8):
        a = k / 8 * 6.283
        add(ball('petal', (x + 1.3 * s * math.cos(a), y + 1.3 * s * math.sin(a), TOP + 0.03), 0.22 * s, RG_PETAL, sub=1, sq=0.08))
    spot(x, y, 2.0 * s)


def rickshaw(x, y, rz):
    R_ = Matrix.Rotation(rz, 3, 'Z'); at = lambda dx, dy, dz: Vector((x, y, TOP)) + R_ @ Vector((dx, dy, dz))
    add(box('rk', at(0.1, 0, 0.75), (2.0, 1.25, 0.75), RICK2, rz, 0.12, seg=2),          # green lower body
        box('rk', at(0.25, 0, 1.25), (1.6, 1.25, 0.25), RICK, rz, 0.08),                   # yellow belt
        box('rk', at(0.0, 0, 1.95), (2.2, 1.38, 0.16), BLACK, rz, 0.07, seg=2),            # canopy
        box('rk', at(-0.9, 0, 1.3), (0.5, 1.15, 0.95), RICK, rz, 0.1, seg=2),              # nose / cowl
        box('rk', at(-0.95, 0, 1.6), (0.12, 1.0, 0.45), mat('glass_glow', '#BFD8DA', emit=0.6), rz, 0.0),
        box('rk', at(0.75, 0, 1.6), (0.08, 1.3, 0.7), BLACK, rz, 0.02),                    # back
        *[cyl('rkp', at(dx, dy, 1.0), 0.03, 0.9, POST, 6) for dx, dy in ((-0.65, 0.6), (-0.65, -0.6))],
        wheel(at(-1.2, 0, 0.3), 0.3, 0.2, rz, TYRE), wheel(at(0.6, 0.6, 0.3), 0.3, 0.2, rz, TYRE), wheel(at(0.6, -0.6, 0.3), 0.3, 0.2, rz, TYRE))
    spot(x, y, 1.4); collide((x, y, TOP + 1.0), (2.6, 1.4, 2.0), rz)


def scooter(x, y, rz, m):
    R_ = Matrix.Rotation(rz, 3, 'Z'); at = lambda dx, dz: Vector((x, y, TOP)) + R_ @ Vector((dx, 0, dz))
    add(box('sc', at(0.15, 0.5), (1.0, 0.42, 0.35), m, rz, 0.12, seg=2), box('sc', at(-0.45, 0.75), (0.2, 0.42, 0.85), m, rz, 0.08),
        box('sc', at(0.3, 0.78), (0.7, 0.34, 0.12), BLACK, rz, 0.05), box('sc', at(-0.5, 1.22), (0.12, 0.7, 0.06), POST, rz, 0.02),
        ball('sc_glow', at(-0.58, 1.05), 0.07, GLOW, sub=1),
        wheel(at(-0.55, 0.22), 0.22, 0.12, rz, TYRE), wheel(at(0.55, 0.22), 0.22, 0.12, rz, TYRE))
    spot(x, y, 0.75); collide((x, y, TOP + 0.6), (1.5, 0.5, 1.2), rz)


def hedge(x0, y0, x1, y1, h=0.8):
    add(box('hedge', ((x0 + x1) / 2, (y0 + y1) / 2, TOP + h / 2), (x1 - x0, y1 - y0, h), HEDGE, bevel=0.2, seg=2))
    for t in np.linspace(0, 1, max(2, int(max(x1 - x0, y1 - y0) / 1.2))):
        spot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.6)
    collide(((x0 + x1) / 2, (y0 + y1) / 2, TOP + h / 2), (x1 - x0, y1 - y0, h))


def wall(x0, y0, x1, y1, h=0.7, z=TOP):
    add(box('wall', ((x0 + x1) / 2, (y0 + y1) / 2, z + h / 2), (x1 - x0, y1 - y0, h), STONE, bevel=0.05),
        box('wcap', ((x0 + x1) / 2, (y0 + y1) / 2, z + h + 0.05), (x1 - x0 + 0.1, y1 - y0 + 0.1, 0.1), CAP, bevel=0.03))
    for t in np.linspace(0, 1, max(2, int(max(x1 - x0, y1 - y0) / 1.2))):
        spot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.5)
    collide(((x0 + x1) / 2, (y0 + y1) / 2, z + h / 2), (x1 - x0, y1 - y0, h))


def fence(pts, h=0.85, m=WHITE_P):
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); rz = math.atan2(b[1] - a[1], b[0] - a[0]); n = max(1, round(L / 0.9))
        for i in range(n + 1):
            t = i / n; add(box('fp', (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, TOP + h / 2), (0.1, 0.1, h), m, rz, 0.02))
        for zz in (0.35, 0.7):
            add(box('fr', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, TOP + zz * h / 0.85), (L, 0.06, 0.08), m, rz, 0.0))
        for t in np.linspace(0, 1, max(2, int(L / 1.2))):
            spot(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.4)
        collide(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, TOP + h / 2), (L, 0.15, h), rz)


def lawn(x0, y0, x1, y1, trees=0, leafs=None):
    add(box('ledge', ((x0 + x1) / 2, (y0 + y1) / 2, TOP + 0.08), (x1 - x0, y1 - y0, 0.16), EDGE, bevel=0.05))
    n = max(1, round((x1 - x0 - 0.4) / 1.4)); sw = (x1 - x0 - 0.4) / n
    for i in range(n):
        add(box('lawn', (x0 + 0.2 + sw * (i + 0.5), (y0 + y1) / 2, TOP + 0.2), (sw + 0.002, y1 - y0 - 0.4, 0.1), G1 if i % 2 else G2, bevel=0.0))
    S['walk'].append({'kind': 'lawn', 'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'z': TOP + 0.25})
    placed = 0
    for _ in range(80):
        if placed >= trees:
            break
        x, y, s = rnd.uniform(x0 + 1.0, x1 - 1.0), rnd.uniform(y0 + 1.0, y1 - 1.0), rnd.uniform(0.85, 1.15)
        if all(math.hypot(x - a, y - b) > 1.1 * s + c for a, b, c in S['spots']):
            tree(x, y, s, (leafs or [None])[placed % len(leafs or [None])], z=TOP + 0.25); placed += 1
    if trees == 0:   # bare lawn: still counts as filled, flowers along its edge
        for t in np.linspace(0.15, 0.85, max(1, int((x1 - x0) / 1.6))):
            add(ball('fl', (x0 + (x1 - x0) * t, y0 + 0.45, TOP + 0.3), 0.22, MARI2 if int(t * 10) % 2 else LEAF[3], sub=1))
    spot((x0 + x1) / 2, (y0 + y1) / 2, 0.0); S['marks'].setdefault('lawns', []).append([x0, y0, x1, y1])
    S['fill_block'] = S.get('fill_block', []) + [(x0, y0, x1, y1)]


def tree(x, y, s=1.0, leaf=None, z=TOP):
    leaf = leaf or rnd.choice(LEAF[:2] * 3 + LEAF[2:])
    S['trees'].append(cyl('trunk', (x, y, z), 0.2 * s, 1.9 * s, BARK, n=8, r2=0.13 * s))
    for i in range(rnd.choice((5, 6))):   # one big core ball + smaller balls around and on top
        a = rnd.uniform(0, 6.28); d = 0 if i == 0 else rnd.uniform(0.7, 1.0) * s
        r = (1.3 if i == 0 else rnd.uniform(0.7, 0.9)) * s
        zz = 2.8 if i == 0 else (rnd.uniform(3.3, 3.6) if i > 3 else rnd.uniform(2.3, 3.0))
        S['trees'].append(ball('crown', (x + d * math.cos(a), y + d * math.sin(a), z + zz * s), r, leaf, sub=3 if i == 0 else 2, sq=0.92))
    spot(x, y, 1.2 * s); collide((x, y, z + 1.0 * s), (0.5 * s, 0.5 * s, 2.0 * s))


def banyan(x, y, s=1.0):   # wide flat crown, thick trunk, hanging aerial roots
    S['trees'].append(cyl('trunk', (x, y, TOP + 0.25), 0.5 * s, 2.6 * s, BARK, n=10, r2=0.34 * s))
    for k in range(6):
        a = k / 6 * 6.28 + 0.3; d = rnd.uniform(1.3, 1.9) * s
        S['trees'].append(cyl('root', (x + d * math.cos(a), y + d * math.sin(a), TOP + 0.25), 0.06 * s, 2.7 * s, BARK, n=5))
    for k in range(8):
        a = k / 8 * 6.28; d = 0 if k == 0 else 1.6 * s
        S['trees'].append(ball('crown', (x + d * math.cos(a), y + d * math.sin(a), TOP + (3.4 if k == 0 else 3.0) * s), (1.5 if k == 0 else 1.05) * s,
                               LEAF[4] if k % 2 else LEAF[0], sub=3 if k == 0 else 2, sq=0.62))
    spot(x, y, 2.6 * s); collide((x, y, TOP + 1.3 * s), (1.0 * s, 1.0 * s, 2.6 * s))


def chai_stall(cx, cy):
    add(box('cs', (cx, cy, TOP + 0.5), (2.6, 1.2, 1.0), TEAL, bevel=0.06), box('ct', (cx, cy, TOP + 1.04), (2.8, 1.35, 0.08), WOOD, bevel=0.03),
        *[cyl('cp', (cx + sx, cy + 0.55, TOP), 0.05, 2.4, WOOD, 6) for sx in (-1.3, 1.3)],
        *[box('aw', (cx - 1.3 + 0.26 + i * 0.52, cy - 0.05, TOP + 2.45), (0.52, 1.9, 0.07), AWN if i % 2 == 0 else AWN2, bevel=0.0) for i in range(6)],
        ball('kt', (cx + 0.6, cy, TOP + 1.25), 0.2, BRASS, sub=1), cyl('ks', (cx + 0.6, cy, TOP + 1.38), 0.05, 0.14, BRASS, 6),
        *[cyl('glass', (cx - 0.5 + 0.22 * i, cy - 0.3, TOP + 1.08), 0.05, 0.12, mat('chai_glass', '#E2B07A'), 6) for i in range(4)],
        *[cyl('st', (cx + sx, cy - 1.3, TOP), 0.22, 0.5, SEAT, 10) for sx in (-0.7, 0.7)],
        box('sign', (cx, cy + 0.62, TOP + 2.0), (1.6, 0.08, 0.45), mat('bd_yel', '#E8B73A'), bevel=0.03))
    spot(cx, cy, 2.0); spot(cx, cy - 1.3, 0.8); collide((cx, cy, TOP + 1.2), (2.8, 1.4, 2.4))


def cart(x, y, rz):   # fruit cart: wooden tray on two cycle wheels, heaped fruit
    R_ = Matrix.Rotation(rz, 3, 'Z'); at = lambda dx, dy, dz: Vector((x, y, TOP)) + R_ @ Vector((dx, dy, dz))
    add(box('ca', at(0, 0, 0.8), (1.8, 0.9, 0.14), WOOD, rz, 0.03), *[box('cr', at(0, sy, 0.92), (1.8, 0.06, 0.14), WOOD, rz, 0.0) for sy in (-0.42, 0.42)],
        wheel(at(0, 0.5, 0.42), 0.4, 0.06, rz, TYRE), wheel(at(0, -0.5, 0.42), 0.4, 0.06, rz, TYRE), box('cl', at(-0.85, 0, 0.4), (0.06, 0.06, 0.8), WOOD, rz, 0.0))
    for i in range(14):
        add(ball('fr', at(rnd.uniform(-0.75, 0.75), rnd.uniform(-0.33, 0.33), 0.97 + rnd.uniform(0, 0.12)), 0.12, FRUIT[i % 3], sub=1))
    spot(x, y, 1.1); collide((x, y, TOP + 0.5), (1.9, 1.0, 1.1), rz)


def cricket(x, y):   # bat leaning on a wall (wall at y + 0.35), stumps + ball in front
    add(box('bat', (x, y + 0.2, TOP + 0.38), (0.12, 0.04, 0.6), mat('willow', '#E7CF9A'), tiltx=-0.25, bevel=0.015),
        cyl('handle', (x, y + 0.27, TOP + 0.65), 0.025, 0.28, mat('grip', '#2F6F8F'), 6),
        *[cyl('stump', (x + 1.2 + dx, y - 1.4, TOP), 0.025, 0.7, mat('stump', '#E7D7B0'), 6) for dx in (-0.12, 0, 0.12)],
        box('bail', (x + 1.2, y - 1.4, TOP + 0.71), (0.3, 0.03, 0.03), mat('stump', '#E7D7B0'), bevel=0.0),
        ball('cball', (x + 0.6, y - 0.9, TOP + 0.04), 0.04, mat('cball', '#B0303A'), sub=1))
    spot(x + 0.6, y - 0.6, 0.9); S['marks']['cricket'] = [x, y]


def dog_spot(x, y):   # kennel, water bowl, a mat: the page puts the dog here
    add(box('kn', (x, y, TOP + 0.4), (1.0, 0.9, 0.8), mat('kennel', '#C9874A'), bevel=0.05),
        box('kr', (x - 0.28, y, TOP + 0.95), (0.7, 1.05, 0.08), AWN, tilt=0.6, bevel=0.02), box('kr', (x + 0.28, y, TOP + 0.95), (0.7, 1.05, 0.08), AWN, tilt=-0.6, bevel=0.02),
        box('kd', (x, y - 0.46, TOP + 0.3), (0.42, 0.03, 0.45), BLACK, bevel=0.0), cyl('bowl', (x + 0.9, y - 0.5, TOP), 0.18, 0.08, mat('bowl', '#3F6FA8'), 12),
        box('mat', (x - 0.2, y - 1.0, TOP + 0.01), (1.1, 0.7, 0.02), mat('dogmat', '#D9487E'), bevel=0.0))
    spot(x, y - 0.4, 1.3); collide((x, y, TOP + 0.5), (1.1, 1.0, 1.1)); S['marks']['dog'] = [x - 0.2, y - 1.0]


def crates(x, y):
    for i, (dx, dy, dz) in enumerate(((0, 0, 0), (0.62, 0, 0), (0.3, 0.05, 0.5))):
        add(box('crate', (x + dx, y + dy, TOP + 0.25 + dz), (0.58, 0.5, 0.5), WOOD, bevel=0.03))
    spot(x + 0.3, y, 0.8); collide((x + 0.3, y, TOP + 0.5), (1.2, 0.6, 1.0))


def window(x, y, z, w_, h_, face):
    """Recessed window on a wall face: proud frame, inset glowing pane, small chajja (sunshade) above. face: 'S','E','W','N'."""
    nx, ny = {'S': (0, -1), 'N': (0, 1), 'E': (1, 0), 'W': (-1, 0)}[face]; rz = 0 if ny else math.pi / 2
    add(box('wf', (x + nx * 0.05, y + ny * 0.05, z), (w_ + 0.2, 0.1, h_ + 0.2), WHITE_P, rz, 0.02),
        box('win_glow', (x + nx * 0.07, y + ny * 0.07, z), (w_, 0.08, h_), WIN, rz, 0.0),
        box('wmul', (x + nx * 0.1, y + ny * 0.1, z), (0.05, 0.05, h_), WHITE_P, rz, 0.0),
        box('chajja', (x + nx * 0.25, y + ny * 0.25, z + h_ / 2 + 0.2), (w_ + 0.5, 0.5, 0.08), GREY, rz, 0.02))


# ---------------------------------------------------------------- procedural buildings
def home(x, y):
    """Two-storey Indian house: cream ground floor, salmon first floor, flat roof + parapet, black water tank, stair room, balcony, compound wall."""
    W, D = 6.0, 5.0
    add(box('h1', (x, y, TOP + 1.5), (W, D, 3.0), CREAM, bevel=0.06), box('hband', (x, y, TOP + 3.05), (W + 0.16, D + 0.16, 0.18), WHITE_P, bevel=0.03),
        box('h2', (x, y + 0.3, TOP + 4.5), (W - 0.4, D - 0.6, 2.8), SALMON, bevel=0.06), box('hroof', (x, y + 0.3, TOP + 5.95), (W - 0.2, D - 0.4, 0.14), GREY, bevel=0.03))
    for dx, dy, sx, sy in ((0, (D - 0.4) / 2 - 0.08, W - 0.2, 0.16), (0, -(D - 0.4) / 2 + 0.08, W - 0.2, 0.16), ((W - 0.2) / 2 - 0.08, 0, 0.16, D - 0.4), (-(W - 0.2) / 2 + 0.08, 0, 0.16, D - 0.4)):
        add(box('parapet', (x + dx, y + 0.3 + dy, TOP + 6.25), (sx, sy, 0.5), WHITE_P, bevel=0.03))
    add(cyl('tank', (x + 1.6, y + 1.3, TOP + 6.02), 0.55, 0.95, BLACK, 14), cyl('tankl', (x + 1.6, y + 1.3, TOP + 6.97), 0.3, 0.08, BLACK, 10),
        box('stair', (x - 1.4, y + 1.2, TOP + 6.7), (1.7, 1.7, 1.4), CREAM, bevel=0.05), box('stairr', (x - 1.4, y + 1.2, TOP + 7.45), (1.9, 1.9, 0.1), GREY, bevel=0.02))
    f = y - D / 2
    add(box('door', (x - 1.5, f - 0.03, TOP + 1.05), (1.0, 0.1, 2.0), TEAL, bevel=0.02), box('dstep', (x - 1.5, f - 0.35, TOP + 0.08), (1.4, 0.6, 0.16), STONE, bevel=0.03),
        box('nameplate', (x - 0.6, f - 0.04, TOP + 1.7), (0.4, 0.04, 0.25), BRASS, bevel=0.0))
    window(x + 1.3, f, TOP + 1.6, 1.4, 1.1, 'S')
    f2 = y + 0.3 - (D - 0.6) / 2
    window(x - 1.3, f2, TOP + 4.5, 1.2, 1.1, 'S'); window(x + 1.3, f2, TOP + 4.5, 1.2, 1.1, 'S')
    window(x + W / 2, y, TOP + 1.6, 1.2, 1.0, 'E'); window(x + (W - 0.4) / 2, y + 0.3, TOP + 4.5, 1.2, 1.0, 'E')
    add(box('balc', (x, f2 - 0.55, TOP + 3.2), (3.8, 1.1, 0.12), WHITE_P, bevel=0.03))
    for i in range(9):
        add(box('bal', (x - 1.8 + i * 0.45, f2 - 1.05, TOP + 3.65), (0.06, 0.06, 0.8), WHITE_P, bevel=0.0))
    add(box('balr', (x, f2 - 1.05, TOP + 4.05), (3.8, 0.08, 0.08), WHITE_P, bevel=0.0))
    for i, c in enumerate(('#D9487E', '#F2B43C', '#3F6FA8')):   # washing line on the balcony
        add(box('cloth', (x - 1.0 + i * 0.7, f2 - 0.9, TOP + 3.9), (0.45, 0.03, 0.5), mat('cloth%d' % i, c), bevel=0.0))
    spot(x, y, 3.6); collide((x, y, TOP + 3.0), (W, D, 6.0)); S['marks']['home'] = [x, y, W, D, 7.5]


def how_i_work(x, y):
    """Workshop: terracotta brick box with a three-tooth sawtooth roof (glowing north lights), big framed shop window, sign."""
    W, D, H = 6.4, 5.4, 3.4
    add(box('w1', (x, y, TOP + H / 2), (W, D, H), BRICK, bevel=0.06), box('wband', (x, y, TOP + 0.25), (W + 0.1, D + 0.1, 0.5), STONE2, bevel=0.03))
    for i in range(3):
        cx = x - W / 2 + W / 6 * (2 * i + 1)
        add(box('saw', (cx + 0.2, y, TOP + H + 0.55), (W / 3 * 1.08, D + 0.1, 0.14), GREY, tilt=-0.55, bevel=0.02),
            box('saw_glow', (cx - W / 6 + 0.15, y, TOP + H + 0.55), (0.1, D - 0.3, 1.0), WIN, bevel=0.0))
    f = y - D / 2
    add(box('wf', (x + 0.8, f - 0.05, TOP + 1.7), (3.2, 0.12, 2.0), POST, bevel=0.03), box('win_glow', (x + 0.8, f - 0.08, TOP + 1.7), (2.9, 0.08, 1.7), WIN, bevel=0.0),
        *[box('wm', (x + 0.8 + dx, f - 0.12, TOP + 1.7), (0.06, 0.06, 1.7), POST, bevel=0.0) for dx in (-0.5, 0.5)],
        box('door', (x - 1.9, f - 0.04, TOP + 1.1), (1.1, 0.1, 2.1), TEAL, bevel=0.02), box('canopy', (x - 1.9, f - 0.4, TOP + 2.35), (1.6, 0.8, 0.1), AWN, bevel=0.02),
        box('sign', (x + 0.8, f - 0.08, TOP + 3.05), (3.0, 0.1, 0.5), mat('bd_cream', '#F4EBDD'), bevel=0.03),
        box('signbar', (x + 0.8, f - 0.12, TOP + 3.05), (2.2, 0.06, 0.12), TEAL, bevel=0.0))
    window(x - W / 2, y + 0.5, TOP + 1.8, 1.4, 1.1, 'W')
    potted(x - 2.8, f - 0.6, s=1.1); crates(x + 2.6, f - 0.75)
    spot(x, y, 3.4); collide((x, y, TOP + 2.2), (W, D, 4.4)); S['marks']['how_i_work'] = [x, y, W, D, H + 1.2]


# ---------------------------------------------------------------- level changes
def terrace(x0, y0, x1, y1, h, step_x, step_w=3.2):
    """Raised cut-stone terrace: block faces, chunky cap, balustrade on the front, steps down at step_x (south face)."""
    zc = TOP + h / 2
    add(box('tcore', ((x0 + x1) / 2, (y0 + y1) / 2, zc), (x1 - x0, y1 - y0, h), STONE, bevel=0.05))
    for i, xx in enumerate(np.arange(x0 + 0.6, x1 - 0.3, 1.2)):   # cut-stone blocks on the visible south face
        add(box('tblk', (xx, y0 - 0.04, zc), (1.14, 0.1, h - 0.08), STONE2 if i % 3 == 0 else STONE, bevel=0.03))
    add(box('tcap', ((x0 + x1) / 2, (y0 + y1) / 2, TOP + h + 0.05), (x1 - x0 + 0.16, y1 - y0 + 0.16, 0.1), CAP, bevel=0.04),
        box('tpave', ((x0 + x1) / 2, (y0 + y1) / 2, TOP + h + 0.11), (x1 - x0 - 0.6, y1 - y0 - 0.6, 0.02), PAVE[2], bevel=0.0))
    n = max(2, round(h / 0.17)); sh = h / n
    for i in range(n):   # steps: bottom one widest, each 0.34 deep
        add(box('step', (step_x, y0 - (n - i) * 0.34 + 0.17, TOP + sh * (i + 1) / 2), (step_w + 0.2 * (n - i), 0.36, sh * (i + 1)), CAP if i % 2 else STONE, bevel=0.03))
    zt = TOP + h + 0.1
    gap = (step_x - step_w / 2 - 0.1, step_x + step_w / 2 + 0.1)
    rails = [((x0 + 0.1, y0 + 0.1), (gap[0], y0 + 0.1)), ((gap[1], y0 + 0.1), (x1 - 0.1, y0 + 0.1)),
             ((x0 + 0.1, y0 + 0.1), (x0 + 0.1, y1 - 0.1)), ((x1 - 0.1, y0 + 0.1), (x1 - 0.1, y1 - 0.1))]
    for a, b in rails:
        L = math.dist(a, b); rz = math.atan2(b[1] - a[1], b[0] - a[0]); k = max(1, round(L / 0.55))
        for i in range(k + 1):
            t = i / k; px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            big = i in (0, k)
            add(box('bpost', (px, py, zt + (0.42 if big else 0.32)), (0.26 if big else 0.13, 0.26 if big else 0.13, 0.84 if big else 0.64), CAP, rz, 0.03))
            if big:
                add(ball('bknob', (px, py, zt + 0.92), 0.13, CAP, sub=1))
        add(box('brail', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zt + 0.68), (L, 0.2, 0.1), CAP, rz, 0.03),
            box('bbase', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zt + 0.05), (L, 0.24, 0.1), CAP, rz, 0.02))
        collide(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zt + 0.4), (L, 0.3, 0.8), rz)
    S['walk'].append({'kind': 'terrace', 'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'z': zt})
    S['ramps'].append({'kind': 'steps', 'x0': step_x - step_w / 2, 'x1': step_x + step_w / 2, 'y0': y0 - n * 0.34, 'y1': y0, 'z0': TOP, 'z1': zt, 'up': '+y'})
    spot((x0 + x1) / 2, (y0 + y1) / 2, 0.0)
    S['fill_block'] = S.get('fill_block', []) + [(x0 - 0.3, y0 - n * 0.34 - 0.3, x1 + 0.3, y1 + 0.3)]
    return zt


def pond(cx, cy, w_, d_, bridge_axis='x'):
    """Sunken pond with a stone rim, lily pads, reeds and a little arched wooden footbridge across it (walkable ramp)."""
    S['holes'].append((cx - w_ / 2, cy - d_ / 2, cx + w_ / 2, cy + d_ / 2))
    add(box('pbed', (cx, cy, TOP - 0.45), (w_, d_, 0.5), STONE2, bevel=0.0), box('pwater', (cx, cy, TOP - 0.17), (w_, d_, 0.04), WATER, bevel=0.0))
    for (a, b) in (((cx - w_ / 2, cy - d_ / 2), (cx + w_ / 2, cy - d_ / 2)), ((cx - w_ / 2, cy + d_ / 2), (cx + w_ / 2, cy + d_ / 2)),
                   ((cx - w_ / 2, cy - d_ / 2), (cx - w_ / 2, cy + d_ / 2)), ((cx + w_ / 2, cy - d_ / 2), (cx + w_ / 2, cy + d_ / 2))):
        L = math.dist(a, b); rz = math.atan2(b[1] - a[1], b[0] - a[0]); k = max(1, round(L / 0.9))
        for i in range(k):
            t = (i + 0.5) / k
            add(box('prim', (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, TOP + 0.08), (L / k - 0.05, 0.42, 0.22), KERB if i % 2 else CAP, rz, 0.06))
    for i in range(5):
        add(cyl('lily', (cx + rnd.uniform(-w_ / 2 + 0.6, w_ / 2 - 0.6), cy + rnd.uniform(-d_ / 2 + 0.5, d_ / 2 - 0.5), TOP - 0.15), 0.28, 0.02, LEAF[1], 10))
    for i in range(6):
        add(cyl('reed', (cx - w_ / 2 + 0.35 + 0.12 * i, cy + d_ / 2 - 0.35, TOP - 0.2), 0.03, 0.9 + 0.1 * (i % 3), LEAF[4], 5))
    # footbridge along x over the middle
    L = w_ + 1.2; n = 9
    for i in range(n):
        t = (i + 0.5) / n; xx = cx - L / 2 + L * t; z = TOP + 0.12 + 0.45 * math.sin(math.pi * t)
        slope = 0.45 * math.pi / L * math.cos(math.pi * t)
        add(box('fb', (xx, cy, z), (L / n + 0.02, 1.5, 0.1), WOOD, tilt=-math.atan(slope), bevel=0.02))
        for sy in (-0.72, 0.72):
            add(box('fbp', (xx, cy + sy, z + 0.4), (0.07, 0.07, 0.75), AWN, bevel=0.0))
    for sy in (-0.72, 0.72):
        for i in range(4):
            t0, t1 = i / 4, (i + 1) / 4; xa, xb = cx - L / 2 + L * t0, cx - L / 2 + L * t1
            za, zb = TOP + 0.12 + 0.45 * math.sin(math.pi * t0), TOP + 0.12 + 0.45 * math.sin(math.pi * t1)
            add(box('fbr', ((xa + xb) / 2, cy + sy, (za + zb) / 2 + 0.78), (math.hypot(xb - xa, zb - za), 0.08, 0.08), AWN, tilt=-math.atan2(zb - za, xb - xa), bevel=0.0))
    collide((cx, cy - d_ / 4 - 0.4, TOP - 0.2), (w_, d_ / 2 - 0.8, 1.0)); collide((cx, cy + d_ / 4 + 0.4, TOP - 0.2), (w_, d_ / 2 - 0.8, 1.0))
    S['ramps'].append({'kind': 'footbridge', 'path': [[cx - L / 2 + L * t, cy, TOP + 0.17 + 0.45 * math.sin(math.pi * t)] for t in np.linspace(0, 1, 7)], 'width': 1.4})
    spot(cx, cy, 0.0); S['fill_block'] = S.get('fill_block', []) + [(cx - w_ / 2 - 0.3, cy - d_ / 2 - 0.3, cx + w_ / 2 + 0.3, cy + d_ / 2 + 0.3)]


def pier(x, y, direction, n=7):
    """Wooden pier off the kerb: direction (dx, dy) unit; leaves a kerb gap."""
    dx, dy = direction; rz = math.atan2(dy, dx)
    for i in range(n):
        add(box('pl', (x + dx * (0.5 + i * 0.9), y + dy * (0.5 + i * 0.9), TOP - 0.12), (0.82, 2.4, 0.14), WOOD, rz, 0.03))
    for i in range(3):
        for s in (-1.15, 1.15):
            add(cyl('pp', (x + dx * (1.0 + i * 2.4) - dy * s, y + dy * (1.0 + i * 2.4) + dx * s, -0.6), 0.14, TOP + 0.7, WOOD, 8))
    add(box('pbox', (x + dx * (n * 0.9 - 0.4) + dy * 0.8, y + dy * (n * 0.9 - 0.4) - dx * 0.8, TOP + 0.2), (0.6, 0.6, 0.5), mat('buoy', '#C8473A'), bevel=0.05))
    S['skip_kerb'].append((x, y, 1.5))
    S['walk'].append({'kind': 'pier', 'path': [[x, y, TOP], [x + dx * n * 0.9, y + dy * n * 0.9, TOP - 0.05]], 'width': 2.2})


def boat(name, x, y, rz=0.0):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.01], context='VERTS')
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((1.0, 2.4, 0.55, 1)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, 0.45), verts=bm.verts)
    hull = obj_from_bm(name, bm, mat('hull', '#2F6F8F'))
    b = join([hull, box('bseat', (0, 0, 0.42), (1.6, 0.4, 0.1), WOOD, bevel=0.02), box('brim', (0, 0, 0.47), (0.12, 4.6, 0.08), mat('rim', '#F4EBDD'), bevel=0.02)], name)
    b.data.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rz, 4, 'Z'))
    return b


# ---------------------------------------------------------------- places from rt/assets/src (flat colour per corner)
def place(key, x, y, ext, cap, zs, z=TOP):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(CITY, 'rt', 'assets', 'src', key + '.glb'))
    keep = []
    for o in [o for o in bpy.data.objects if o not in before]:
        nm = (o.name + ' ' + ' '.join(m.name for m in getattr(o.data, 'materials', []) if m)).lower()
        if o.type != 'MESH' or 'pin' in nm:
            bpy.data.objects.remove(o); continue
        keep.append(o)
    for o in keep:
        o.data.transform(o.matrix_world); o.matrix_world = Matrix(); o.parent = None
    o = join(keep, 'place_' + key)
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if tris > cap:
        d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = cap / tris; apply_mods(o)
    bb = [Vector(c) for c in o.bound_box]
    lo, hi = Vector([min(v[i] for v in bb) for i in range(3)]), Vector([max(v[i] for v in bb) for i in range(3)])
    s = ext / max(hi.x - lo.x, hi.y - lo.y)
    o.data.transform(Matrix.Translation((x, y, z - 0.04)) @ Matrix.Diagonal((s, s, s * zs, 1)) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    sz = Vector(((hi.x - lo.x) * s, (hi.y - lo.y) * s, (hi.z - lo.z) * s * zs))
    log('place', key, 'tris %d -> %d' % (tris, sum(len(p.vertices) - 2 for p in o.data.polygons)), 'size %.1f x %.1f x %.1f' % tuple(sz))
    add(o); spot(x, y, max(sz.x, sz.y) / 2 * 0.95)
    collide((x, y, z + sz.z / 2), (sz.x * 0.92, sz.y * 0.92, sz.z))
    S['marks'][key] = [x, y, sz.x, sz.y, sz.z, z]


# ---------------------------------------------------------------- island shell: paving (holes cut), stone courses, kerb (gaps at bridges/piers), path strips
def shell(iid):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=int(2 * HX / 0.6), y_segments=int(2 * HY / 0.6), size=1.0)
    bmesh.ops.scale(bm, vec=(HX, HY, 1), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, 0, TOP), verts=bm.verts)
    hole = lambda c: any(a - 0.05 < c.x < b + 0.05 and e - 0.05 < c.y < f + 0.05 for a, e, b, f in S['holes'])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not inside_rr(f.calc_center_median().x, f.calc_center_median().y, HX - 0.55, HY - 0.55, RC - 0.55)
                               or hole(f.calc_center_median())], context='FACES')
    for f in bm.faces:
        c = f.calc_center_median(); tx, ty = math.floor((c.x + 0.2) / 1.5), math.floor(c.y / 1.2)
        f.material_index = (tx * 7 + ty * 13 + (tx * ty) % 5) % 3
    g = obj_from_bm('ground', bm)
    for m in PAVE:
        g.data.materials.append(m)
    add(g)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, TOP - 0.02)) for x, y in rrect(HX - 0.4, HY - 0.4, RC - 0.4)])
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, -(TOP + 0.8)), verts=[g_ for g_ in r['geom'] if isinstance(g_, bmesh.types.BMVert)])
    add(obj_from_bm('core', bm, STONE2))
    for course, (z0, h) in enumerate(((-0.7, 0.85), (0.15, 0.62))):
        pts, d = along(rrect(HX - 0.05, HY - 0.05, RC), 1.55)
        for i, ((x, y), a) in enumerate(pts):
            sx = x + math.cos(a) * d * 0.5 * course; sy = y + math.sin(a) * d * 0.5 * course
            add(box('blk', (sx, sy, z0 + h / 2), (d - 0.06, 0.9, h - 0.04), STONE if (i * 7 + course) % 5 else STONE2, rz=a, bevel=0.07))
    pts, d = along(rrect(HX - 0.25, HY - 0.25, RC - 0.2), 1.25)
    for (x, y), a in pts:
        if any(math.hypot(x - gx, y - gy) < gr for gx, gy, gr in S['skip_kerb']):
            continue
        add(box('kerb', (x, y, TOP + 0.12), (d - 0.05, 0.75, 0.42), KERB, rz=a, bevel=0.08))
    for pl in S['paths']:   # walking loop: slightly darker cut-stone strip, 1.8 m wide
        for a, b in zip(pl, pl[1:]):
            L = math.dist(a, b); rz = math.atan2(b[1] - a[1], b[0] - a[0])
            add(box('path', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, TOP + 0.012), (L + 1.8, 1.8, 0.02), PATHM, rz, 0.0))
    S['walk'].insert(0, {'kind': 'island', 'hx': HX - 0.9, 'hy': HY - 0.9, 'r': RC, 'z': TOP})


def fill(iid):
    """Density pass: every 3.4 m cell on open paving that has nothing within 2 m gets a prop. Returns cells still empty (should be 0)."""
    kinds = [planter, potted, bench, lamp, crates, potted, bollard, planter]
    blocks = S.get('fill_block', [])
    k = 0; added = 0; empty = 0
    for gx in np.arange(-HX + 2.0, HX - 1.7, 3.0):
        for gy in np.arange(-HY + 2.0, HY - 1.7, 3.0):
            if any(a <= gx <= b and e <= gy <= f for a, e, b, f in blocks):
                continue
            if any(math.hypot(gx - a, gy - b) < 1.1 + c for a, b, c in S['spots']):
                continue
            done = False
            for ox, oy in ((0, 0), (0.8, 0), (-0.8, 0), (0, 0.8), (0, -0.8), (1.2, 1.2), (-1.2, -1.2)):
                x, y = gx + ox, gy + oy
                if free(x, y, 0.8, 0.3):
                    fn = kinds[k % len(kinds)]; k += 1
                    fn(x, y, rnd.choice((0, math.pi / 2, math.pi))) if fn is bench else fn(x, y); added += 1; done = True; break
            if not done and not any(seg_dist((gx, gy), a, b) < 1.9 for pl in S['paths'] for a, b in zip(pl, pl[1:])):
                empty += 1
    log(iid, 'fill: +%d props, %d empty cells off the path' % (added, empty))
    return empty


# ---------------------------------------------------------------- the four islands (local coords: x east, y north; camera looks north)
def build_studio():
    S['paths'] = [[(-3, -3.0), (-3, -5.0), (9.5, -5.0), (10.6, EAST_Y), (HX, EAST_Y)], [(-3, -5.0), (-8.5, -5.0), (-8.5, -HY + 0.5)]]
    zt = terrace(-10.9, -1.2, 4.9, 9.4, 0.85, step_x=-3.0)
    place('my_studio', -3.0, 4.2, *PLACES['my_studio'][3:], z=zt)
    for x in (-10.1, 4.1):
        potted(x, -0.4, z=zt, s=1.2)
    planter(-7.6, -0.5, z=zt); planter(1.6, -0.5, z=zt)
    lamp(-5.4, -3.4); lamp(-0.6, -3.4)
    home(8.3, 6.3)
    tulsi(6.4, 2.6)
    chai_stall(6.8, -8.2); bench(4.0, -8.6, 0.0)
    rangoli(-3.0, -7.4, 0.9)
    rickshaw(1.2, -8.0, 0.2)
    scooter(-6.6, -7.8, 0.4, SCOOT[1]); scooter(-5.6, -8.4, 0.4, SCOOT[2])
    pier(-8.5, -HY, (0, -1)); signboard(-10.0, -8.2, 0.0, BOARD[0])
    lawn(-11.4, -6.6, -10.4, -1.2, trees=0)
    banyan(-7.6, -3.6, 0.7)
    tree(10.8, -2.4, 0.9, LEAF[2]); tree(6.0, 1.2, 0.85, LEAF[3])
    bollard(HX - 0.9, EAST_Y - 1.6); bollard(HX - 0.9, EAST_Y + 1.6)
    S['skip_kerb'].append((HX, EAST_Y, 1.7))


def build_work():
    S['paths'] = [[(-HX, WEST_Y), (-9.0, WEST_Y), (-9.0, -1.0), (8.5, -1.0), (10.6, EAST_Y), (HX, EAST_Y)], [(3.3, -1.0), (3.3, -0.3)],
                  [(-9.0, -1.0), (-9.0, -6.0), (-3.4, -6.0)], [(7.4, -6.0), (9.9, -6.0)]]
    zt = terrace(-2.0, 0.6, 8.6, 9.2, 0.45, step_x=3.3, step_w=3.0)
    place('my_work', 3.3, 5.1, *PLACES['my_work'][3:], z=zt)
    how_i_work(-7.4, 5.8)
    pond(2.0, -6.0, 7.0, 3.4)
    hedge(-6.2, -9.1, -2.0, -8.5); hedge(6.0, -9.1, 9.6, -8.5)
    wall(-6.0, -2.9, -3.0, -2.6, 0.75); cricket(-5.0, -3.2)
    lawn(9.2, 2.4, 11.3, 8.2, trees=2, leafs=[LEAF[0], LEAF[2]])
    lawn(-11.3, -9.0, -8.9, -7.9, trees=0)
    tree(-10.8, -3.0, 0.9, LEAF[1]); tree(-4.2, 1.6, 0.8, NEEM)
    signboard(-10.6, -4.6, 0.0, BOARD[1]); lamp(-7.6, -3.6); lamp(7.3, 0.2); lamp(-1.2, 0.2)
    bench(7.0, -8.0, 0.0); scooter(-1.6, -3.8, 0.3, SCOOT[3])
    for gy in (WEST_Y - 1.6, WEST_Y + 1.6):
        bollard(-HX + 0.9, gy)
    bollard(HX - 0.9, EAST_Y - 1.6); bollard(HX - 0.9, EAST_Y + 1.6)
    S['skip_kerb'] += [(-HX, WEST_Y, 1.7), (HX, EAST_Y, 1.7)]


def build_travel():
    S['paths'] = [[(-HX, WEST_Y), (-9.6, -0.6), (8.5, -0.6), (10.6, EAST_Y), (HX, EAST_Y)], [(-4.4, -0.6), (-4.4, 0.8)], [(6.3, -0.6), (6.3, 1.4)],
                  [(0.5, -0.6), (0.5, -5.0), (-6.0, -5.0)]]
    place('travel', -4.4, 5.2, *PLACES['travel'][3:])
    place('say_hello', 6.3, 5.4, *PLACES['say_hello'][3:])
    rangoli(1.1, 3.6, 0.5)
    fence([(2.0, -9.0), (2.0, -3.6), (8.0, -3.6)], m=WHITE_P)
    lawn(2.4, -8.9, 8.0, -4.0, trees=3, leafs=[LEAF[3], LEAF[1], LEAF[2]])
    banyan(-6.6, -2.6, 0.7)
    dog_spot(-2.4, -8.0)
    wall(-6.4, -9.2, -3.6, -8.9, 0.6)
    bench(1.1, 1.3, math.pi); bench(-2.0, -2.6, 0.0)
    lamp(0.1, 0.6); lamp(2.4, 0.6); lamp(-11.0, -3.4)
    scooter(9.6, 0.9, 0.0, SCOOT[0]); scooter(10.4, -1.6, 0.0, SCOOT[2])
    signboard(-9.0, -2.6, 0.0, BOARD[2]); cart(-3.0, -2.4, 0.3)
    tree(-10.9, 5.5, 0.85, LEAF[0]); tree(10.9, 8.5, 0.8, LEAF[2]); tree(1.0, 8.6, 0.85, NEEM)
    for gy in (WEST_Y - 1.6, WEST_Y + 1.6):
        bollard(-HX + 0.9, gy)
    bollard(HX - 0.9, EAST_Y - 1.6); bollard(HX - 0.9, EAST_Y + 1.6)
    S['skip_kerb'] += [(-HX, WEST_Y, 1.7), (HX, EAST_Y, 1.7)]


def build_brands():
    S['paths'] = [[(-HX, WEST_Y), (-9.6, -0.6), (9.0, -0.6), (9.0, -4.0), (HX, -4.0)], [(-6.8, -0.6), (-6.8, 1.6)], [(0.6, -0.6), (0.6, 1.8)],
                  [(8.2, -0.6), (8.2, 1.4)], [(-6.0, -0.6), (-6.0, -6.0), (2.0, -6.0), (2.0, -0.6)]]
    place('starbucks', -6.8, 5.4, *PLACES['starbucks'][3:])
    place('nike', 0.6, 5.6, *PLACES['nike'][3:])
    place('mcdonalds', 8.2, 5.0, *PLACES['mcdonalds'][3:])
    rickshaw(-3.4, -3.2, 0.0); cart(4.8, -2.6, 0.0)
    for i, m in enumerate(SCOOT):
        scooter(-3.2 + i * 0.9, -8.6, math.pi / 2, m)
    planter(-10.2, -2.6); planter(10.8, 1.2); planter(3.6, -8.4)
    signboard(-10.6, -4.2, 0.0, BOARD[0]); signboard(4.6, -5.0, 0.0, BOARD[2])
    lawn(5.6, -9.0, 10.6, -6.2, trees=2, leafs=[LEAF[2], LEAF[0]])
    tree(-10.4, -8.4, 0.8, LEAF[3])
    bench(-1.0, -2.6, 0.0); lamp(-4.6, 0.6); lamp(4.5, 0.6); lamp(-8.9, -3.0)
    crates(6.6, -3.6)
    pier(HX, -4.0, (1, 0)); hedge(-6.6, -9.2, -4.0, -8.6)
    for gy in (WEST_Y - 1.6, WEST_Y + 1.6):
        bollard(-HX + 0.9, gy)
    S['skip_kerb'] += [(-HX, WEST_Y, 1.7)]


BUILD = {'studio': build_studio, 'work': build_work, 'travel': build_travel, 'brands': build_brands}


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ---------------------------------------------------------------- albedo per corner (places keep their own per-corner colour)
def write_albedo(o):
    me = o.data; n = len(me.loops)
    out = np.ones((n, 4), np.float32)
    src = me.color_attributes[0] if (o.name.startswith('place_') and len(me.color_attributes)) else None
    if src is not None:
        buf = np.empty(len(src.data) * 4, np.float32); src.data.foreach_get('color', buf); buf = buf.reshape(-1, 4)
        if src.domain == 'POINT':
            vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi); buf = buf[vi]
        out[:] = buf
    else:
        cols = np.array([list(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value) if m and m.node_tree and 'Principled BSDF' in m.node_tree.nodes else [0.8] * 4
                         for m in me.materials] or [[0.8] * 4], np.float32)
        mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
        ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', ls)
        out[:] = cols[np.repeat(mi, ls)]
    out[:, 3] = 1
    for c in list(me.color_attributes):
        me.color_attributes.remove(c)
    a = me.color_attributes.new('alb', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', out.ravel())


# ---------------------------------------------------------------- build
INFO = {'_schema': 'see island/ASSETS.md', 'units': 'm, Blender axes: x east, y north, z up (three.js: x, z, -y)', 'top': TOP,
        'islands': [], 'bridges': [], 'places': {}, 'walk': [], 'ramps': [], 'colliders': [], 'spots': {}, 'trees': []}
JOINED = {}
for iid, name, cx, cy in ISLANDS:
    S = new_state()
    before = set(bpy.data.objects)
    BUILD[iid]()
    fill_empty = fill(iid)
    shell(iid)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in new:
        o.data.transform(Matrix.Translation((cx, cy, 0)))
    for o in new:
        write_albedo(o)
    trees_ = [o for o in S['trees']]
    stat = [o for o in new if o not in set(trees_)]
    JOINED[iid] = {'static': join(stat, 'static_' + iid), 'trees': join(trees_, 'trees_' + iid)}
    W = lambda x, y: [round(x + cx, 3), round(y + cy, 3)]
    for k, v in S['marks'].items():
        if k in PLACES:
            x, y, w_, d_, h_, z = v
            INFO['places'][k] = {'island': iid, 'x': W(x, y)[0], 'y': W(x, y)[1], 'z': round(z, 3), 'w': round(w_, 2), 'd': round(d_, 2), 'h': round(h_, 2),
                                 'pin': [*W(x, y), round(z + h_ + 1.6, 2)]}
        elif k in ('home', 'how_i_work'):
            x, y, w_, d_, h_ = v
            INFO['places'][k] = {'island': iid, 'x': W(x, y)[0], 'y': W(x, y)[1], 'z': TOP, 'w': w_, 'd': d_, 'h': h_, 'pin': [*W(x, y), round(TOP + h_ + 1.6, 2)]}
        elif k == 'lawns':
            pass
        else:
            INFO['spots'][k] = W(*v)
    for c in S['col']:
        INFO['colliders'].append([round(c[0] + cx, 3), round(c[1] + cy, 3)] + [round(v, 3) for v in c[2:]] + [iid])
    for wk in S['walk']:
        wk = dict(wk); wk['island'] = iid
        if 'path' in wk:
            wk['path'] = [[round(p[0] + cx, 3), round(p[1] + cy, 3), round(p[2], 3)] for p in wk['path']]
        elif wk['kind'] == 'island':
            wk['cx'], wk['cy'] = cx, cy
        else:
            wk.update(x0=round(wk['x0'] + cx, 3), x1=round(wk['x1'] + cx, 3), y0=round(wk['y0'] + cy, 3), y1=round(wk['y1'] + cy, 3))
        INFO['walk'].append(wk)
    for rp in S['ramps']:
        rp = dict(rp); rp['island'] = iid
        if 'path' in rp:
            rp['path'] = [[round(p[0] + cx, 3), round(p[1] + cy, 3), round(p[2], 3)] for p in rp['path']]
        else:
            rp.update(x0=round(rp['x0'] + cx, 3), x1=round(rp['x1'] + cx, 3), y0=round(rp['y0'] + cy, 3), y1=round(rp['y1'] + cy, 3))
        INFO['ramps'].append(rp)
    INFO['trees'] += [[round(x + cx, 2), round(y + cy, 2), round(r, 2)] for x, y, r in S['spots'] if r >= 1.0]
    INFO['islands'].append({'id': iid, 'name': name, 'glb': 'assets/isl_%s.glb' % iid, 'cx': cx, 'cy': cy, 'hx': HX, 'hy': HY, 'r': RC,
                            'bounds': [cx - HX, cy - HY, cx + HX, cy + HY], 'frame': {'target': [cx, cy, TOP + 2.0], 'radius': round(math.hypot(HX, HY) + 2, 1)},
                            'places': sorted(k for k, v in INFO['places'].items() if v['island'] == iid), 'empty_cells': fill_empty})
    log(iid, 'static tris', tris(JOINED[iid]['static']), 'trees tris', tris(JOINED[iid]['trees']))

# ---------------------------------------------------------------- stone bridges between neighbours (owned by the west island's glb)
BR = []
for (a, _, ax, ay), (b, _, bx, by) in zip(ISLANDS, ISLANDS[1:]):
    S = new_state(); before = set(bpy.data.objects)
    y = ay + EAST_Y; x0, x1 = ax + HX - 0.6, bx - HX + 0.6; L = x1 - x0; n = 10; rise = 0.55
    zf = lambda t: TOP + 0.08 + rise * math.sin(math.pi * t)
    for i in range(n):
        t = (i + 0.5) / n; xx = x0 + L * t; slope = rise * math.pi / L * math.cos(math.pi * t); tl = -math.atan(slope)
        add(box('bdeck', (xx, y, zf(t) - 0.2), (L / n + 0.03, 3.0, 0.44), STONE if i % 2 else STONE2, tilt=tl, bevel=0.03),
            box('bpave', (xx, y, zf(t) + 0.03), (L / n + 0.03, 2.5, 0.04), PAVE[i % 3], tilt=tl, bevel=0.0))
        for sy in (-1.35, 1.35):
            add(box('bpar', (xx, y + sy, zf(t) + 0.32), (L / n + 0.03, 0.3, 0.62), CAP if i % 2 else KERB, tilt=tl, bevel=0.03))
    for t in (0.0, 1.0):   # pillars with ball caps at both ends
        for sy in (-1.35, 1.35):
            add(box('bpil', (x0 + L * t, y + sy, TOP + 0.55), (0.5, 0.5, 1.1), CAP, bevel=0.05), ball('bball', (x0 + L * t, y + sy, TOP + 1.22), 0.2, CAP, sub=1))
    for t in (0.22, 0.78):   # two arched piers into the water
        add(box('bpier', (x0 + L * t, y, -0.3), (0.9, 2.9, 1.6), STONE2, bevel=0.06))
    add(box('bkeel', (x0 + L / 2, y, zf(0.5) - 0.5), (1.4, 3.0, 0.3), STONE2, bevel=0.03))
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in new:
        write_albedo(o)
    BR.append((a, join(new, 'bridge_%s_%s' % (a, b))))
    INFO['bridges'].append({'from': a, 'to': b, 'width': 2.4, 'path': [[round(x0 - 0.6 + (L + 1.2) * t, 3), y, round(zf(min(1, max(0, (t * (L + 1.2) - 0.6) / L))), 3)] for t in np.linspace(0, 1, 9)]})
    for i in range(n):
        t = (i + 0.5) / n
        for sy in (-1.35, 1.35):
            INFO['colliders'].append([round(x0 + L * t, 3), y + sy, round(zf(t) + 0.32, 3), round(L / n / 2, 3), 0.15, 0.31, 0, a])
log('bridges built')
for a, o in BR:
    JOINED[a]['static'] = join([JOINED[a]['static'], o], 'static_' + a)

# boats: one moored by the studio pier (the page bobs 'boat'), a skiff by the brands dock
sx, sy = ISLANDS[0][2], ISLANDS[0][3]
B1 = boat('boat', sx - 6.3, sy - HY - 3.6); write_albedo(B1)
bx, by = ISLANDS[3][2], ISLANDS[3][3]
B2 = boat('skiff', bx + HX + 4.0, by - 6.0, math.pi / 2); write_albedo(B2)
JOINED['studio']['boat'] = B1; JOINED['brands']['boat'] = B2

# ---------------------------------------------------------------- bake AO (one pass, all objects), COLOR_0 = albedo x AO, GlowMaterial split
VC = [o for d in JOINED.values() for o in d.values()]
log('baking', len(VC), 'objects', sum(tris(o) for o in VC), 'tris')
sc.world.light_settings.distance = float(os.environ.get('ISL_AO_DIST', 1.6))
for o in VC:
    o.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER')
    o.data.color_attributes.active_color = o.data.color_attributes['ao']
for o in bpy.data.objects:
    o.select_set(o in VC)
bpy.context.view_layer.objects.active = VC[0]
t = time.time()
bpy.ops.object.bake(type='AO', target='VERTEX_COLORS', use_clear=True)
log('bake AO', len(VC), 'objects %.0fs' % (time.time() - t))

PALM = bpy.data.materials.new('PaletteMaterial')
GLOWM = bpy.data.materials.new('GlowMaterial'); GLOWM.use_nodes = True   # lamps + windows: the page lights these at dusk
gb = GLOWM.node_tree.nodes['Principled BSDF']; gb.inputs['Emission Color'].default_value = hexc('#FFCF8A'); gb.inputs['Emission Strength'].default_value = 0.25
glow_faces = 0
for o in VC:
    me = o.data
    alb = np.empty(len(me.loops) * 4, np.float32); me.color_attributes['alb'].data.foreach_get('color', alb); alb = alb.reshape(-1, 4)
    ao = np.empty(len(me.loops) * 4, np.float32); me.color_attributes['ao'].data.foreach_get('color', ao); ao = ao.reshape(-1, 4)[:, :1]
    col = alb.copy(); col[:, :3] *= 0.25 + 0.75 * ao   # crevices tinted, not black
    me.color_attributes.remove(me.color_attributes['alb'])
    a = me.color_attributes['ao']; a.data.foreach_set('color', col.ravel()); a.name = 'Color'
    me.color_attributes.active_color = me.color_attributes['Color']
    isglow = [bool(m and 'glow' in m.name.lower()) for m in me.materials] or [False]
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
    flag = np.array(isglow, bool)[np.clip(mi, 0, len(isglow) - 1)]
    me.materials.clear(); me.materials.append(PALM); me.materials.append(GLOWM)
    me.polygons.foreach_set('material_index', flag.astype(np.int32)); glow_faces += int(flag.sum())
log('glow faces', glow_faces)
for o in list(bpy.data.objects):
    if o.type == 'LIGHT':
        bpy.data.objects.remove(o)


def export(objs, path):
    for o in bpy.data.objects:
        o.select_set(o in objs)
    kw = dict(filepath=path, export_format='GLB', export_apply=True, export_yup=True, use_selection=True)
    try:
        bpy.ops.export_scene.gltf(**kw, export_vertex_color='ACTIVE')
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    return os.path.getsize(path)


total = 0
for isl in INFO['islands']:
    objs = list(JOINED[isl['id']].values())
    isl['tris'] = sum(tris(o) for o in objs)
    isl['raw_bytes'] = export(objs, os.path.join(OUT, 'isl_%s_raw.glb' % isl['id']))
    total += isl['tris']
    log(isl['id'], 'tris', isl['tris'], 'raw KB', isl['raw_bytes'] // 1024, 'empty cells', isl['empty_cells'])
export(VC, os.path.join(OUT, 'island_raw.glb'))   # all four in one, for the stage-1 page (index.html loads assets/island.glb)
# stage-1 page compat: plinth = half sizes of the whole chain (its walk clamp + water rim use one box)
xs = [i['bounds'][0] for i in INFO['islands']] + [i['bounds'][2] for i in INFO['islands']]
ys = [i['bounds'][1] for i in INFO['islands']] + [i['bounds'][3] for i in INFO['islands']]
INFO['plinth'] = [max(map(abs, xs)), max(map(abs, ys)), RC]
INFO['start'] = 'studio'
INFO['camera'] = {'dir': [0.6, -0.6, 0.85], 'note': 'unit-ish vector target -> camera (from the south-east, high); makes the chain run upper-left -> lower-right on screen like the reference', 'fov': 30}
INFO['total_tris'] = total
assert all(i['tris'] < 80000 for i in INFO['islands']), 'island over 80k tris'
json.dump(INFO, open(os.path.join(OUT, 'island.json'), 'w'), indent=1)
log('DONE total tris', total)
