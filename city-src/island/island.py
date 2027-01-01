# Island chain, stage 2: four small square cut-stone islands on a diagonal, linked by stone bridges (danielyesung.com layout idea).
#   blender -b --factory-startup -P island/island.py            (env ISL_SAMPLES, ISL_AO_DIST)
# 1 My Studio (start: My Studio on a raised terrace, Home, chai corner, pier)  2 My Work (+ How I Work, pond + little bridge)
# 3 Travel + Say Hello (dog spot, fenced garden)  4 Places I love (Starbucks, Nike, McDonald's, dock)
# Design language: island/DESIGN_LANGUAGE.md. Bake = AO into vertex colour (COLOR_0 = flat albedo x AO), no textures.
# Out: island/assets/isl_<id>_raw.glb per island (+ island_raw.glb = all four, for the stage-1 page) + island.json (schema: island/ASSETS.md).
import bpy, bmesh, os, math, json, random, time
import numpy as np
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K   # CC0 kit pieces (Kenney / KayKit), see assets/KITS_CREDITS.md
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
PLACES = {'my_studio': ('studio', -3.0, 4.9, 15.6, 0, 1.0), 'my_work': ('work', 3.3, 5.1, 9.2, 20000, 1.35),
          'travel': ('travel', -4.6, 5.4, 6.4, 0, 1.0), 'say_hello': ('travel', 6.4, 5.4, 6.4, 13000, 1.0),
          'starbucks': ('brands', -5.0, 5.6, 5.8, 13000, 1.0), 'nike': ('brands', 9.0, 5.6, 5.6, 13000, 1.0),   # d31f: shifted east for the wider house
          'mcdonalds': ('brands', 1.9, 5.2, 8.8, 0, 1.0), 'minh_hien': ('brands', -9.65, 5.8, 4.6, 0, 1.0)}   # d31f: house 4.2 x 4.6   # d31h: minh_hien procedural (minh_hien())   # travel, my_studio, mcdonalds: procedural (studio_hall, globe_landmark, mcd_shop)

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


TONED = {'stone', 'stone_dk', 'kerb', 'cap', 'joint', 'path', 'pathd', 'pathl', 's_top', 's_side', 's_low', 's_alt', 'pave1', 'pave2', 'pave3', 'tile1', 'tile2', 'tile3', 'lawn_edge'}


def tone(h, k=(0.867, 0.873, 0.93)):   # g2: his plaza crop reads (163,145,121), ours (188,166,130): stone a shade darker + less yellow; colours only, exposure untouched
    return '#%02X%02X%02X' % tuple(min(255, round(int(h[1 + 2 * j:3 + 2 * j], 16) * k[j])) for j in range(3))


def mat(name, col, emit=0.0, rough=0.8, soft=False):   # soft: albedo alpha 0.5 = light AO in the bake (glass, sign letters)
    if name in MATS:
        return MATS[name]
    col = tone(col) if name in TONED else col
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col, 0.5 if soft else 1.0); b.inputs['Roughness'].default_value = rough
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


def box(name, c, s, m, rz=0.0, bevel=0.06, tilt=0.0, seg=1, tiltx=0.0, taper=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    if taper:   # d31p: shrink the top face (kx, ky, x shift): a sloped cab greenhouse
        for v in bm.verts:
            if v.co.z > 0: v.co.x = v.co.x * taper[0] + taper[2]; v.co.y *= taper[1]
    M = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Rotation(tiltx, 4, 'X')
    bmesh.ops.transform(bm, matrix=M @ Matrix.Diagonal((*s, 1)), verts=bm.verts)
    o = obj_from_bm(name, bm, m)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = min(bevel, min(s) * 0.3); b.segments = seg; b.limit_method = 'NONE'
        apply_mods(o)
    return o


def box2(name, c, s, side, top=None, **kw):   # s1: two-tone block: up-facing faces (incl. their bevels) take `top`, the rest `side`
    o = box(name, c, s, side, **kw); o.data.materials.append(top or S_TOP)
    for p_ in o.data.polygons:
        p_.material_index = 1 if p_.normal.z > 0.6 else 0
    return o


def cyl(name, c, r, h, m, n=10, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, vec=Vector(c) + Vector((0, 0, h / 2)), verts=bm.verts)
    return obj_from_bm(name, bm, m)


def disc(name, c, r, m, n=24, wd=0.04):   # flat round plate facing -y (sign marks)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=wd)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=bm.verts)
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
STONE = mat('stone', '#D2BE9C'); STONE2 = mat('stone_dk', '#B39C7C'); KERB = mat('kerb', '#DDC9A8'); CAP = mat('cap', '#E8D9BF')
JOINT = mat('joint', '#B9A78F')   # d31: his NY plaza joints read as clear darker lines; slabs warmer beige (were near-white)
JOINT_D31_OLD = '#E2D6C2'   # q5: paler, lower-contrast joint to go with the paler tiles   # t4: joint close to the slab colour (his joints are faint)
JOINT_OLD = None  #   # tiles: darker, only a 4 cm groove floor now   # r14: #998B73 read 0.58, linear fit to his 0.61; r13: #C9B797 read 0.73 vs his 0.61; paving joints (core shows through the gaps); r9 a touch darker for joint/slab ~0.72 (r8 #D3C2A4 read 0.78)
PATHM = mat('path', '#CDB894')
# s1: his stone = tops one swatch lighter than sides (DETAIL_INVENTORY rule). His #DCD4C4 / #D4C8B8 / #B8AC9C mapped x1.15 through our light (his #D3C8B6 = our #F3E6C7)
S_TOP = mat('s_top', '#FBF0D9'); S_SIDE = mat('s_side', '#EFE0C4'); S_LOW = mat('s_low', '#D4C6AB'); S_ALT = mat('s_alt', '#F6E9D0')
MOSS = mat('moss', '#7E9A5C')
JOINT_DK = mat('joint_dk', '#6E604E')   # g3: his rim/kerb joints read as dark lines; ours showed the pale core through the gaps
# tiles: per-slab value jitter +-7% plus ~8% darker accent slabs (auditor t1: +-3% read as one beige) (his paving colour varies per tile on top of the AO); r13 base: warmer, toward his (210,180,145)
PAVE = [mat('pave%d' % (i + 1), h) for i, h in enumerate(('#DFC8AB', '#D9C0A1', '#E4CEB3'))] + [mat('tile%d' % (i + 1), h, soft=True) for i, h in enumerate(('#E9D5BC', '#F1E0C8', '#CDBBA3'))]   # t6b: dark slab greyer/darker (his dark slabs read stronger); t6: his plaza = bevelled cream grid + single off-colour slabs: base 75% / light 13% / dark 12% (his flat-slab colours #DDD3C4 / #B9AD9B mapped x1.15 through our light); PAVE[0..2] = bridges/terraces
PATHV = [mat('path%s' % k, '#%02X%02X%02X' % tuple(round(int('CDB894'[j:j + 2], 16) * f) for j in (0, 2, 4))) for k, f in (('', 1.0), ('d', 0.94), ('l', 1.06))]
G1, G2, EDGE = mat('lawn1', '#7E9A4C'), mat('lawn2', '#8BA65B'), mat('lawn_edge', '#C2AD8A'); LAWN_DK, LAWN_LT = mat('lawn_dk', '#7CA15C'), mat('lawn_lt', '#AAC17C'); HEDGE = mat('hedge', '#5E7D3E')
TUFT = [mat('tuft1', '#6F8A3E'), mat('tuft2', '#93A96A')]
LEAF = [mat('leaf_g1', '#5F8A45'), mat('leaf_g2', '#86A456'), mat('leaf_au', '#E8A12A'), mat('leaf_pk', '#EC94B0'), mat('leaf_g3', '#4F7244')]
NEEM = mat('leaf_neem', '#7FAE4A'); PINE = mat('leaf_pine', '#41693A'); BARK = mat('bark', '#6B4A33')
POST = mat('post', '#2F3B3A'); GLOW = mat('lamp_glow', '#FFE0AE', emit=8.5); WIN = mat('win_glow', '#FFCF8A', emit=1.5)
WIN_DK = mat('win_dark', '#34435C', soft=True); _wrnd = random.Random(3107)   # d31w: dark navy glass for the unlit half of the windows


def WINP():   # d31w: one whole window lit or dark, fixed seed (build order is fixed, so the pick is too)
    return WIN if _wrnd.random() < 0.5 else WIN_DK
WOOD = mat('wood', '#9A6A43'); SEAT = mat('seat', '#B5552F'); POT = mat('pot', '#7A4A32'); POT2 = mat('pot_neck', '#5E3826'); MARI = mat('marigold', '#F29A1E')
MARI2 = mat('marigold2', '#F6C531'); AWN = mat('awning', '#C8473A'); AWN2 = mat('awning2', '#F4EBDD'); TEAL = mat('teal', '#2F7F7A')
BRASS = mat('brass', '#C99A3A'); BLACK = mat('black', '#262626'); WHITE_P = mat('white_paint', '#F4EFE6'); RICK = mat('rick_yellow', '#F2C230')
RICK2 = mat('rick_green', '#2E7D4F'); TYRE = mat('tyre', '#2B2B2B'); WATER = mat('pond_water', '#5E9EA0', rough=0.3)
CREAM = mat('house_cream', '#EBD9B4'); SALMON = mat('house_salmon', '#E9A68A'); BRICK = mat('brick', '#B9573F'); GREY = mat('roof_grey', '#7E7A74')
ROOF = mat('roof_slate', '#5C636B'); RIDGE = mat('roof_ridge', '#8A8E94'); TIMBER = mat('timber', '#5A3B2A'); PILLAR = mat('pillar_red', '#B8372E')
OCHRE = mat('wall_ochre', '#DDA93A'); OCEAN = mat('globe_ocean', '#3F86B8'); LAND = [mat('land_g', '#7FB24A'), mat('land_s', '#E2C27A')]
MCRED = mat('mc_red', '#C8302A'); MCRED2 = mat('mc_red_dk', '#9E2622'); MCYEL = mat('mc_yellow', '#F4B81C')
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
    S['spots'].append((x, y, r)); S.setdefault('spot_by', []).append(sys._getframe(1).f_code.co_name)   # d31p: who placed it (path check log)


def collide(c, s, rz=0.0):
    S['col'].append([c[0], c[1], c[2], s[0] / 2, s[1] / 2, s[2] / 2, rz]); S.setdefault('col_by', []).append(sys._getframe(1).f_code.co_name)


def free(x, y, r, pad=0.0):
    if not inside_rr(x, y, HX - 1.3, HY - 1.3, RC):
        return False
    if S.get('road') and (on_road(x, y, min(r, 0.25)) or (not S.get('raised') and in_sw(x, y))):   # d31r: off the brands asphalt; street block only for raised props
        return False
    if any(math.hypot(x - a, y - b) < r + c + pad for a, b, c in S['spots']):
        return False
    return not any(seg_dist((x, y), a, b) < r + 0.85 for pl in S['paths'] for a, b in zip(pl, pl[1:]))


# ---------------------------------------------------------------- props
def lamp(x, y):   # s2: his path lamps are short (1.6-2.4 m) iron posts with a small lit lantern, not tall poles; ours: cast-iron Indian heritage post
    add(cyl('lp', (x, y, TOP), 0.15, 0.12, POST, 8), cyl('lp', (x, y, TOP + 0.12), 0.1, 0.22, POST, 8, r2=0.06),
        cyl('lp', (x, y, TOP + 0.34), 0.045, 1.7, POST, 8), cyl('lp', (x, y, TOP + 1.2), 0.07, 0.06, POST, 8),
        cyl('lp', (x, y, TOP + 2.02), 0.1, 0.06, POST, 8), box('lh', (x, y, TOP + 2.2), (0.2, 0.2, 0.28), GLOW, bevel=0.01),
        *[box('lf', (x + dx, y + dy, TOP + 2.2), (0.03, 0.03, 0.3), POST, bevel=0.0) for dx, dy in ((0.1, 0.1), (-0.1, 0.1), (0.1, -0.1), (-0.1, -0.1))],
        cyl('lcap', (x, y, TOP + 2.34), 0.17, 0.1, POST, 8, r2=0.03), ball('lknob', (x, y, TOP + 2.47), 0.04, POST, sub=1))
    spot(x, y, 0.4); collide((x, y, TOP + 1.1), (0.25, 0.25, 2.2)); S['marks'].setdefault('lamps', []).append([x, y, TOP + 2.2])


LP_GOLD = mat('lp_gold', '#C9A24A')
def lamp2(x, y):   # i5: heritage cast-iron double lamp (Kolkata / Mumbai Fort style) for the brands town: fluted post, gold collars, crossarm, two hung lanterns
    add(box('lq', (x, y, TOP + 0.1), (0.42, 0.42, 0.2), POST, bevel=0.03), cyl('lq', (x, y, TOP + 0.2), 0.16, 0.26, POST, 8, r2=0.09),
        cyl('lq', (x, y, TOP + 0.46), 0.06, 1.9, POST, 8), cyl('lq_g', (x, y, TOP + 0.48), 0.1, 0.06, LP_GOLD, 8), cyl('lq_g', (x, y, TOP + 1.4), 0.085, 0.05, LP_GOLD, 8),
        box('lq', (x, y, TOP + 2.32), (1.0, 0.06, 0.06), POST, bevel=0.0), cyl('lq', (x, y, TOP + 2.3), 0.1, 0.12, POST, 8), cyl('lq_f', (x, y, TOP + 2.42), 0.04, 0.34, POST, 6, r2=0.0))
    for sx in (-0.45, 0.45):
        add(box('lq', (x + sx, y, TOP + 2.26), (0.03, 0.03, 0.12), POST, bevel=0.0), box('lh', (x + sx, y, TOP + 2.02), (0.2, 0.2, 0.26), GLOW, bevel=0.01),
            cyl('lq', (x + sx, y, TOP + 1.86), 0.09, 0.04, POST, 8), frustum('lq', (x + sx, y, TOP + 2.15), (0.3, 0.3), (0.06, 0.06), 0.1, POST),
            cyl('lq_g', (x + sx, y, TOP + 1.82), 0.03, 0.05, LP_GOLD, 6))
        S['marks'].setdefault('lamps', []).append([x + sx, y, TOP + 2.02])
    spot(x, y, 0.5); collide((x, y, TOP + 1.1), (0.3, 0.3, 2.2))


TAXI_Y = mat('taxi_yellow', '#F4B41C'); CHROME = mat('chrome', '#D0D4D4', rough=0.35); TGLASS = mat('taxi_glass', '#607478', soft=True); TGLOSS = mat('taxi_gloss', '#262626')   # f1: own glb primitive (exports as taxi_gloss.001), the page makes it glossy


TK = 1.45   # d31: 1.3 -> 1.45; l1: 1.8 m cab read as a toy next to the 1.75 m hero (user saw no taxis); Padmini ~3.6 m, ours 2.3 m
THEAD = mat('taxi_head_glow', '#FFF4D6', emit=3.0); TTAIL = mat('taxi_tail', '#C8302A'); TPLATE = mat('taxi_plate', '#F4EFE6')   # d31p: 'glow' in the name -> GlowMaterial (page lights it)
def taxi(x, y, rz=None, lane=False):   # d31p: his NYC cab detail on a Mumbai kaali-peeli Padmini: black lower body, yellow upper, greenhouse with dark pillars, hood/boot panels, arches, chrome bumpers, lights, roof TAXI sign
    if not lane and not free(x, y, 1.0):   # d31r: lane cabs sit on the road (free() rejects asphalt)
        log('taxi skipped', x, y); return False
    for o in ([] if lane else S['trees']):   # d31: a crown south of the cab (camera side) hid 3 of 4 taxis from the default view
        vs = o.data.vertices; tx, ty = sum(v.co.x for v in vs) / len(vs), sum(v.co.y for v in vs) / len(vs)
        if -1.0 < tx - x < 2.8 and -4.8 < ty - y < 1.2:   # the camera sits south-east: only crowns on that side hide the cab
            log('taxi under a tree', round(x, 1), round(y, 1)); return False
    a_, b_ = min(((p_, q_) for pl in S['paths'] for p_, q_ in zip(pl, pl[1:])), key=lambda q: seg_dist((x, y), *q))
    if rz is None:   # l1: park parallel to the nearest path, kerbside
        rz = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
    c, s_ = math.cos(rz), math.sin(rz); at = lambda u, v, z: (x + u * c - v * s_, y + u * s_ + v * c, TOP + z)
    L, W = 1.8, 0.82; n0 = len(S['parts']); B = lambda n, u, v, z, sz, m, **k: box(n, at(u, v, z), sz, m, rz=rz, **k)
    add(B('tx_low', 0, 0, 0.27, (L, W, 0.2), TGLOSS, bevel=0.07, seg=2),   # black lower body + sills
        box2('tx_up', at(0, 0, 0.45), (L - 0.04, W - 0.02, 0.16), TAXI_Y, TAXI_Y, rz=rz, bevel=0.07, seg=2),
        B('tx_hood', 0.62, 0, 0.535, (0.5, W - 0.14, 0.025), TAXI_Y, bevel=0.012),   # separate hood + boot panels (AO draws the shut lines)
        B('tx_boot', -0.68, 0, 0.535, (0.36, W - 0.14, 0.025), TAXI_Y, bevel=0.012),
        B('tx_cab', -0.1, 0, 0.67, (1.0, W - 0.12, 0.28), TGLASS, bevel=0.05, taper=(0.74, 0.86, -0.02)),   # glass all round
        B('tx_roof', -0.11, 0, 0.82, (0.76, W - 0.2, 0.05), TAXI_Y, bevel=0.025),
        B('tx_sign', -0.11, 0, 0.9, (0.16, 0.46, 0.11), TAXI_Y, bevel=0.02),
        B('tx_sgn', -0.11, 0, 0.9, (0.165, 0.24, 0.05), BLACK, bevel=0.0),   # dark letter band, front + back faces
        B('tx_bp', -0.1, 0, 0.67, (0.05, W - 0.08, 0.29), BLACK, bevel=0.0),   # B pillar
        *[B('tx_ap', u_, v_ * (W - 0.16) / 2, 0.67, (0.05, 0.05, 0.31), BLACK, bevel=0.0, tilt=t_)
          for u_, t_ in ((0.325, -0.49), (-0.545, 0.37)) for v_ in (-1, 1)],   # A + C pillars on the sloped faces
        *[B('tx_door', u_, v_ * (W / 2 - 0.005), 0.45, (0.014, 0.012, 0.15), BLACK, bevel=0.0) for u_ in (0.38, -0.1, -0.56) for v_ in (-1, 1)],   # door shut lines
        *[B('tx_mir', 0.36, v_ * (W / 2 + 0.05), 0.57, (0.05, 0.08, 0.05), BLACK, bevel=0.012) for v_ in (-1, 1)],
        *[B('tx_arch', u_, v_ * (W / 2 + 0.005), 0.36, (0.46, 0.05, 0.07), TGLOSS, bevel=0.03) for u_ in (-0.55, 0.55) for v_ in (-1, 1)],   # wheel-arch flares
        B('tx_bf', L / 2 + 0.02, 0, 0.23, (0.07, W + 0.04, 0.08), CHROME, bevel=0.025), B('tx_bb', -L / 2 - 0.02, 0, 0.23, (0.07, W + 0.04, 0.08), CHROME, bevel=0.025),
        B('tx_grille', L / 2 + 0.005, 0, 0.4, (0.03, 0.34, 0.1), CHROME, bevel=0.0),
        *[B('tx_plate', u_, 0, 0.3, (0.02, 0.22, 0.06), TPLATE, bevel=0.0) for u_ in (L / 2 + 0.06, -L / 2 - 0.06)],
        *[B('tx_hl', L / 2 + 0.005, v_ * 0.29, 0.41, (0.03, 0.1, 0.08), THEAD, bevel=0.015) for v_ in (-1, 1)],
        *[B('tx_tl', -L / 2 - 0.005, v_ * 0.3, 0.42, (0.03, 0.12, 0.07), TTAIL, bevel=0.0) for v_ in (-1, 1)],
        *[wheel(at(u, v, 0.17), 0.17, 0.12, rz, TYRE) for u in (-0.55, 0.55) for v in (-W / 2 + 0.03, W / 2 - 0.03)],
        *[wheel(at(u, v * 1.08, 0.17), 0.09, 0.02, rz, CHROME) for u in (-0.55, 0.55) for v in (-W / 2 + 0.03, W / 2 - 0.03)])   # hubcaps
    M_ = Matrix.Translation((x, y, TOP)) @ Matrix.Scale(TK, 4) @ Matrix.Translation((-x, -y, -TOP))
    for o in S['parts'][n0:]:
        if o.data.users > 1: o.data = o.data.copy()
        o.data.transform(o.matrix_world); o.matrix_world = Matrix(); o.data.transform(M_)
    k_ = len(S.setdefault('taxis', [])) + sum(1 for i_ in INFO['islands']) * 10   # d31p: island index * 10 + n keeps names unique
    o_ = join(S['parts'][n0:], 'taxi_%d' % k_); S['parts'][n0:] = [o_]
    S['taxis'].append((o_, x, y, rz, (a_, b_)))   # d31p: own node, no static collider (the page drives it)
    spot(x, y, 1.0 * TK); S.setdefault('tx_sp', []).append((x, y, 1.0 * TK)); log('taxi at', round(x, 1), round(y, 1), 'rz', round(rz, 2), 'tris', tris(o_))
    return True


def bin_(x, y):   # his green litter bin -> ours green municipal bin
    add(cyl('bin', (x, y, TOP), 0.17, 0.46, RICK2, 10), cyl('binr', (x, y, TOP + 0.46), 0.19, 0.04, BLACK, 10))
    spot(x, y, 0.25); collide((x, y, TOP + 0.25), (0.36, 0.36, 0.5))


def hydrant(x, y):
    add(cyl('hyd', (x, y, TOP), 0.1, 0.34, mat('hyd_red', '#B84430'), 8), ball('hydc', (x, y, TOP + 0.36), 0.1, CHROME, sub=1),
        box('hydn', (x, y, TOP + 0.22), (0.3, 0.08, 0.08), CHROME, bevel=0.01))
    spot(x, y, 0.2)


def bench(x, y, rz=0.0, z=TOP):
    R_ = Matrix.Rotation(rz, 3, 'Z')
    at = lambda dx, dy, dz: Vector((x, y, z)) + R_ @ Vector((dx, dy, dz))
    S.setdefault('benches', []).append((x, y, rz))   # l1: sitters
    BW = mat('bench_wood', '#8A5A3C')   # b1: his Seoul bench = stone legs #D4C8B8 + dark wood slats, 0.94-1.18 m long (ours x1.18)
    add(*[box('bs', at(0, v, 0.46), (1.25, 0.2, 0.06), BW, rz, 0.02) for v in (-0.11, 0.11)],
        *[box('bb', at(0, 0.24, zz), (1.25, 0.05, 0.11), BW, rz, 0.02) for zz in (0.68, 0.84)],
        *[box('bbp', at(sx, 0.25, 0.66), (0.07, 0.07, 0.42), BW, rz, 0.01) for sx in (-0.5, 0.5)],
        *[box2('bl', at(sx, 0, 0.215), (0.16, 0.5, 0.43), S_SIDE, S_TOP, rz=rz, bevel=0.03) for sx in (-0.5, 0.5)])
    spot(x, y, 0.75); collide((x, y, z + 0.45), (1.3, 0.55, 0.9), rz)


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


def scooter(x, y, rz, m):   # d31s: Activa-style detail: apron + leg shield, seam seat, chrome mirrors/rail, head + tail light, mudguard, floorboard, hubs (~700 tris)
    R_ = Matrix.Rotation(rz, 3, 'Z'); at = lambda dx, dz, dy=0.0: Vector((x, y, TOP)) + R_ @ Vector((dx, dy, dz))
    add(box('sc', at(0.32, 0.52), (0.86, 0.42, 0.38), m, rz, 0.1, taper=(0.92, 0.86, 0.0)),   # rear body
        box('sc', at(-0.08, 0.3), (0.62, 0.36, 0.06), BLACK, rz, 0.0),   # floorboard
        box('sc', at(-0.44, 0.74), (0.13, 0.44, 0.78), m, rz, 0.05, tilt=0.22, taper=(1.0, 0.72, 0.0)),   # leg shield
        box('sc', at(-0.6, 0.62), (0.1, 0.4, 0.5), m, rz, 0.04, tilt=-0.3),   # front apron, curving forward
        box('sc', at(-0.6, 0.47), (0.36, 0.15, 0.05), m, rz, 0.02, tilt=0.15),   # front mudguard
        box('sc', at(-0.62, 0.36), (0.05, 0.12, 0.3), CHROME, rz, 0.0, tilt=0.25),   # fork
        box('sc', at(-0.5, 1.12), (0.24, 0.34, 0.14), m, rz, 0.04),   # handlebar cowl
        box('sc', at(-0.5, 1.2), (0.06, 0.74, 0.04), POST, rz, 0.0),   # handlebar
        *[box('sc', at(-0.5, 1.2, v_ * 0.34), (0.08, 0.1, 0.06), BLACK, rz, 0.0) for v_ in (-1, 1)],   # grips
        *[box('sc', at(-0.47, 1.32, v_ * 0.25), (0.02, 0.02, 0.2), CHROME, rz, 0.0) for v_ in (-1, 1)],   # mirror stems
        *[box('sc', at(-0.47, 1.45, v_ * 0.28), (0.03, 0.12, 0.08), CHROME, rz, 0.0) for v_ in (-1, 1)],   # mirrors
        ball('sc_glow', at(-0.63, 1.1), 0.065, THEAD, sub=1),   # headlight (material name has 'glow')
        box('sc', at(0.32, 0.8), (0.74, 0.34, 0.12), BLACK, rz, 0.05),   # seat
        box('sc', at(0.2, 0.865), (0.02, 0.33, 0.012), POST, rz, 0.0),   # seat seam
        box('sc', at(0.68, 0.86), (0.16, 0.36, 0.03), CHROME, rz, 0.0),   # grab rail
        box('sc', at(0.77, 0.6), (0.03, 0.22, 0.07), TTAIL, rz, 0.0),   # tail light
        box('sc', at(0.45, 0.24, 0.19), (0.42, 0.08, 0.1), CHROME, rz, 0.0),   # muffler
        wheel(at(-0.55, 0.22), 0.22, 0.12, rz, TYRE), wheel(at(0.55, 0.22), 0.22, 0.12, rz, TYRE),
        wheel(at(-0.55, 0.22), 0.11, 0.13, rz, CHROME), wheel(at(0.55, 0.22), 0.11, 0.13, rz, CHROME))   # hubs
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


def lawn(x0, y0, x1, y1, trees=0, leafs=None, z=TOP):
    TOP = z   # r12: lawns can sit on a terrace
    # i2: his lawns = dark #6C8C50 base + offset light #94A86C inner blob(s), soft rounded edges (x1.15 through our light -> #7CA15C / #AAC17C); visuals only
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    lr = random.Random(int(x0 * 1000 + y0 * 37 + z * 7))   # local seed: never touch the global rnd (it places trees = colliders)
    add(prism('ledge', rrect(hx, hy, min(0.7, 0.5 * min(hx, hy))), cx, cy, TOP, 0.16, EDGE, bevel=0.04))
    ix, iy = hx - 0.2, hy - 0.2
    add(prism('lawn', rrect(ix, iy, min(0.6, 0.45 * min(ix, iy))), cx, cy, TOP + 0.15, 0.1, LAWN_DK, bevel=min(0.05, 0.2 * min(ix, iy))))
    for k, f in enumerate((0.52, 0.3) if max(x1 - x0, y1 - y0) > 4 else (0.52,)):
        sg = 1 if k == 0 else -1; ph = lr.uniform(0, 6.28)
        ox, oy = sg * lr.uniform(0.1, 0.25) * ix, sg * lr.uniform(0.1, 0.25) * iy
        pts = [(ox + f * ix * math.cos(t) * (1 + 0.07 * math.sin(3 * t + ph)), oy + f * iy * math.sin(t) * (1 + 0.07 * math.sin(2 * t + ph))) for t in np.linspace(0, 6.2832, 28, endpoint=False)]
        add(prism('lawn_lt', pts, cx, cy, TOP + 0.15, 0.112, LAWN_LT, bevel=min(0.04, 0.15 * min(ix, iy) * f)))
    S['walk'].append({'kind': 'lawn', 'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'z': TOP + 0.25})
    for t in np.arange(0.04, 0.97, 0.75 / max(1.0, x1 - x0)):   # tall grass tufts along the lawn edges
        for ex, ey in ((x0 + (x1 - x0) * t, y0 + 0.35), (x0 + (x1 - x0) * t, y1 - 0.35)):
            tuft(ex, ey, TOP + 0.25, rnd.uniform(0.9, 1.25))
    for t in np.arange(0.12, 0.9, 0.75 / max(1.0, y1 - y0)):
        for ex in (x0 + 0.35, x1 - 0.35):
            tuft(ex, y0 + (y1 - y0) * t, TOP + 0.25, rnd.uniform(0.9, 1.25))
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
    spot((x0 + x1) / 2, (y0 + y1) / 2, 0.0); S['marks'].setdefault('lawns', []).append([x0, y0, x1, y1, TOP])
    S['fill_block'] = S.get('fill_block', []) + [(x0, y0, x1, y1)]


def tree(x, y, s=1.0, leaf=None, z=TOP):   # f6: his common tree = round puffy crown, dark #4C6C48 sides + light #708C5C top (x1.15 light = FT green tones); leaf arg ignored
    leaf = leaf or rnd.choice(LEAF[:2] * 2 + LEAF[2:4] + [NEEM])   # kept: same global rnd draws as before (placement stream unchanged)
    n = rnd.choice((5, 6)); j = [rnd.random() for _ in range(1 + 3 * (n - 1))]
    lt, dk = FT_TONES['green'][0], FT_TONES['green'][2]
    S['trees'].append(cyl('trunk', (x, y, z), 0.2 * s, 1.9 * s, TR_BARK, n=8, r2=0.13 * s))
    S['trees'].append(ball('crown', (x, y, z + 2.75 * s), 1.3 * s, dk, sub=2, sq=0.95))
    a0 = j[0] * 6.28
    for i in range(3):   # 3 dark side puffs round the core
        a = a0 + i * 2.094 + (j[1 + i] - 0.5) * 0.5
        S['trees'].append(ball('crown', (x + 0.78 * s * math.cos(a), y + 0.78 * s * math.sin(a), z + (2.45 + 0.2 * j[4 + i]) * s), 0.82 * s, dk, sub=2, sq=0.95))
    for i in range(n - 4):   # 1-2 light puffs on top = his light upper half
        a = a0 + 1.05 + i * 3.14
        d = 0.0 if n == 5 else 0.42 * s
        S['trees'].append(ball('crown', (x + d * math.cos(a), y + d * math.sin(a), z + 3.45 * s), (0.95 if n == 5 else 0.8) * s, lt, sub=2, sq=0.95))
    spot(x, y, 1.2 * s); collide((x, y, z + 1.0 * s), (0.5 * s, 0.5 * s, 2.0 * s))


TR_BARK = mat('tr_bark', '#885844')


FT_TONES = {   # i3: his feature trees as 3 tones each (light top, mid core, dark under); trunk his #8C7460
    'ginkgo': [mat('ft_gk_lt', '#E8B83C'), mat('ft_gk_md', '#D4A844'), mat('ft_gk_dk', '#B88A2C')],
    'maple': [mat('ft_mp_lt', '#DC6C34'), mat('ft_mp_md', '#D05830'), mat('ft_mp_dk', '#A8442A')],
    'green': [mat('ft_gr_lt', '#81A16A'), mat('ft_gr_md', '#6C8E60'), mat('ft_gr_dk', '#577C53')]}
FT_BARK = mat('ft_bark', '#8C7460')


def feature_tree(x, y, s=1.0, tone='ginkgo', z=TOP):   # i3: big round puffy crown read as one soft blob (his ginkgo / maple)
    lt, md, dk = FT_TONES[tone]
    S['trees'].append(cyl('ft_trunk', (x, y, z), 0.22 * s, 2.2 * s, FT_BARK, n=8, r2=0.15 * s))
    S['trees'].append(ball('ft_core', (x, y, z + 3.3 * s), 1.45 * s, md, sub=2, sq=0.9))
    for i in range(4):
        a = 0.6 + i * 1.5708
        S['trees'].append(ball('ft_side', (x + 0.95 * s * math.cos(a), y + 0.95 * s * math.sin(a), z + 2.85 * s), 0.95 * s, dk, sub=2, sq=0.9))
    for i in range(3):
        a = 1.2 + i * 2.094
        S['trees'].append(ball('ft_top', (x + 0.55 * s * math.cos(a), y + 0.55 * s * math.sin(a), z + 4.0 * s), 0.85 * s, lt, sub=2, sq=0.9))
    spot(x, y, 1.3 * s); collide((x, y, z + 1.0 * s), (0.5 * s, 0.5 * s, 2.0 * s))
    return True


def feature_trees(iid):   # i3: 1-2 per island at lawn corners (inset 0.8), never near a path
    tones = {'studio': ('ginkgo', 'maple'), 'work': ('maple', 'green'), 'travel': ('ginkgo', 'green'), 'brands': ('maple', 'ginkgo')}[iid]
    n = 0
    for x0, y0, x1, y1, zl in S['marks'].get('lawns', []):
        if min(x1 - x0, y1 - y0) < 1.8:
            continue
        for x, y in ((x0 + 0.8, y0 + 0.8), (x1 - 0.8, y1 - 0.8), (x1 - 0.8, y0 + 0.8), (x0 + 0.8, y1 - 0.8)):
            if n < 2 and near_path(x, y) >= 1.15 and free(x, y, 0.5) and feature_tree(x, y, 1.0, tones[n], z=zl + 0.25):
                log('feature_tree', iid, tones[n], round(x, 1), round(y, 1)); n += 1
                break
    log('feature_trees', iid, n)


ACC_SLATE = mat('lm_slate', '#6E7E8A'); ACC_RED = mat('lm_red', '#B84430'); ACC_GOLD = mat('lm_gold', '#D8A93C'); ACC_SAFF = mat('lm_saffron', '#E8822A')
LM_DARK = mat('lm_dark', '#4A3C34'); CLOCKF = mat('lm_clock', '#FFF6E6')


def faces4(name, x, y, z, half, w, h, m, t=0.05):   # g1: one thin plate on each of the 4 faces of a square shaft
    return [box(name, (x + dx * half, y + dy * half, z), (t if dx else w, w if dx else t, h), m, bevel=0.0) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]


def clock_tower(x, y):   # g1: Rajabai-style Gothic clock tower (studio landmark like his N Seoul Tower): 1.9 m footprint, 8.7 m tall
    z = TOP; p = [box2('ct', (x, y, z + 0.25), (1.9, 1.9, 0.5), S_LOW, S_TOP, bevel=0.04), box2('ct', (x, y, z + 2.75), (1.3, 1.3, 4.5), S_SIDE, S_TOP, bevel=0.03)]
    for i, zz in enumerate((0.5, 2.0, 3.5)):
        p += [box2('ct', (x, y, z + zz + 0.08), (1.5, 1.5, 0.16), S_ALT, S_TOP, bevel=0.03)] + faces4('ct_win', x, y, z + zz + 0.75, 0.66, 0.28, 0.6 + 0.15 * i, LM_DARK)
    p += [box2('ct', (x + dx * 0.62, y + dy * 0.62, z + 2.75), (0.22, 0.22, 4.5), S_ALT, S_TOP, bevel=0.02) for dx in (-1, 1) for dy in (-1, 1)]
    p += [box2('ct', (x, y, z + 5.65), (1.6, 1.6, 1.3), S_SIDE, S_TOP, bevel=0.04)] + faces4('ct_face', x, y, z + 5.7, 0.81, 0.95, 0.95, CLOCKF)
    p += faces4('ct_hand', x, y, z + 5.86, 0.84, 0.05, 0.36, LM_DARK, t=0.03) + faces4('ct_hand', x, y, z + 5.7, 0.845, 0.28, 0.05, LM_DARK, t=0.03)
    p += [cyl('ct_pin', (x + dx * 0.72, y + dy * 0.72, z + 6.3), 0.12, 0.9, ACC_SLATE, n=6, r2=0.0) for dx in (-1, 1) for dy in (-1, 1)]
    p += [box2('ct', (x, y, z + 6.38), (1.75, 1.75, 0.16), S_ALT, S_TOP, bevel=0.03), cyl('ct_spire', (x, y, z + 6.46), 0.78, 2.1, ACC_SLATE, n=8, r2=0.04),
          ball('ct_fin', (x, y, z + 8.62), 0.08, ACC_GOLD, sub=1)]
    add(*p); return 8.7


def shikhara(x, y):   # g1: Nagara temple shikhara (travel landmark): plinth, sanctum, 9 curving tiers with a rib on each face, amalaka, kalash, saffron flag; 2 m footprint, ~8.4 m
    z = TOP; p = [box2('sk', (x, y, z + 0.3), (2.0, 2.0, 0.6), S_LOW, S_TOP, bevel=0.05), box2('sk', (x, y, z + 1.4), (1.55, 1.55, 1.6), S_SIDE, S_TOP, bevel=0.04),
                  box2('sk_band', (x, y, z + 2.2), (1.7, 1.7, 0.12), ACC_SAFF, ACC_SAFF, bevel=0.02)] + faces4('sk_door', x, y, z + 1.25, 0.78, 0.45, 0.9, LM_DARK)
    zz = z + 2.26
    for i in range(9):
        w = 1.6 * (1 - 0.62 * (i / 8) ** 1.4); h = 0.62; sd = S_ALT if i % 2 else S_SIDE
        p += [box2('sk', (x, y, zz + h / 2), (w, w, h), sd, S_TOP, bevel=0.1, seg=2), box2('sk', (x, y, zz + h / 2), (w * 0.4, w + 0.14, h - 0.04), sd, S_TOP, bevel=0.04),
              box2('sk', (x, y, zz + h / 2), (w + 0.14, w * 0.4, h - 0.04), sd, S_TOP, bevel=0.04)]
        zz += h * 0.92
    p += [ball('sk_amalaka', (x, y, zz + 0.12), 0.42, S_ALT, sub=2, sq=0.45), ball('sk_kalash', (x, y, zz + 0.42), 0.15, ACC_GOLD, sub=1),
          cyl('sk_tip', (x, y, zz + 0.52), 0.06, 0.25, ACC_GOLD, n=6, r2=0.0), box('sk_pole', (x + 0.1, y, zz + 0.75), (0.03, 0.03, 1.0), LM_DARK, bevel=0.0),
          box('sk_flag', (x + 0.33, y, zz + 1.08), (0.44, 0.02, 0.26), ACC_SAFF, bevel=0.0)]
    add(*p); return zz + 1.25 - z


def lamp_tower(x, y):   # g6: Marine Drive harbour light (brands landmark), scaled to ~12 m (k height, s width) so it stands clear above the McDonald's + navy block from the default camera
    z = TOP; k, s = 1.25, 1.1; rr = lambda h: s * (0.74 - 0.3 * (h - 0.6) / 6.6)
    p = [box2('lt', (x, y, z + 0.3 * k), (1.8 * s, 1.8 * s, 0.6 * k), S_LOW, S_TOP, bevel=0.05), cyl('lt', (x, y, z + 0.6 * k), 0.74 * s, 6.6 * k, S_TOP, n=10, r2=0.44 * s)]
    p += [cyl('lt_band', (x, y, z + h * k), rr(h) + 0.02, 0.5 * k, ACC_RED, n=10, r2=rr(h + 0.5) + 0.02) for h in (1.5, 3.3, 5.1)]
    p += [cyl('lt_gal', (x, y, z + 7.2 * k), 0.95 * s, 0.16 * k, S_SIDE, n=12), cyl('lt_rail', (x, y, z + 7.66 * k), 0.93 * s, 0.05, POST, n=12),
          cyl('lt_lamp', (x, y, z + 7.36 * k), 0.48 * s, 1.05 * k, WIN, n=8), cyl('lt_roof', (x, y, z + 8.41 * k), 0.66 * s, 0.1 * k, ACC_RED, n=12),
          ball('lt_dome', (x, y, z + 8.5 * k), 0.55 * s, ACC_RED, sub=2, sq=0.85 * k / s), cyl('lt_vent', (x, y, z + 8.95 * k), 0.12 * s, 0.3 * k, LM_DARK, n=6, r2=0.05 * s),
          ball('lt_fin', (x, y, z + 9.45 * k), 0.1 * s, ACC_GOLD, sub=1)]
    p += [box('lt_post', (x + 0.92 * s * math.cos(a), y + 0.92 * s * math.sin(a), z + 7.5 * k), (0.04, 0.04, 0.34 * k), POST, bevel=0.0) for a in [i * math.pi / 6 for i in range(12)]]
    p += [box('lt_mul', (x + 0.49 * s * math.cos(a), y + 0.49 * s * math.sin(a), z + 7.88 * k), (0.05, 0.05, 1.05 * k), POST, bevel=0.0) for a in [i * math.pi / 3 for i in range(6)]]
    add(*p); return 9.6 * k


LANDMARK = {'studio': 'clock_tower', 'travel': 'shikhara', 'brands': 'lamp_tower'}


def hidden_by_globe(x, y, gx=-4.6, gy=5.4, r=3.4):   # g5: default camera looks from the SE (+x, -y); skip spots whose camera ray passes the travel globe (build_travel globe_landmark(-4.6, 5.4))
    ux, uy = 0.7071, -0.7071; dx, dy = gx - x, gy - y
    return dx * ux + dy * uy > -1.0 and abs(dx * uy - dy * ux) < r


def landmark(iid):   # g1: one slim tall landmark per island at a back corner (his N Seoul Tower / Space Needle), never on a path
    fn = LANDMARK.get(iid)
    if not fn:
        return
    corners = ((-9.6, 7.4), (9.6, 7.4), (-10.0, 6.4), (10.0, 6.4))
    grid = sorted(((float(xx), float(yy)) for xx in np.arange(-HX + 2, HX - 1.9, 0.4) for yy in np.arange(1.0, HY - 1.9, 0.4)),
                  key=lambda q: min(math.dist(q, c) for c in corners))   # back half, nearest a back corner first
    for x, y in (((-10.2, -8.2),) if iid == 'brands' else corners + tuple(grid)):   # d31r: brands tower stands on the road median
        if iid == 'travel' and hidden_by_globe(x, y):
            continue
        if near_path(x, y) >= 2.05 and free(x, y, 1.15) and (h := globals()[fn](x, y)) is not None:   # 2.05 = 0.9 path band + 1.15 footprint
            spot(x, y, 1.15); collide((x, y, TOP + h / 2), (2.0, 2.0, h)); S['marks']['landmark_' + iid] = (x, y); log(iid, 'landmark', fn, round(x, 1), round(y, 1))
            return
    log(iid, 'landmark blocked', fn, [why(x, y, 1.15) for x, y in corners])


def pine(x, y, s=1.0, z=TOP):   # r10: Korean-style pine like the ref: dark trunk, short leaning limbs, flat stacked pads
    S['trees'].append(cyl('trunk', (x, y, z), 0.2 * s, 2.6 * s, BARK, n=8, r2=0.12 * s))
    pads = [(x, y, z + 2.9 * s, 1.15 * s)]
    for k, (h, L, e) in enumerate(((1.5, 1.3, 0.45), (2.1, 1.1, 0.55))):
        a = rnd.uniform(0, 6.28) if k == 0 else a + rnd.uniform(2.4, 3.6); ex, ey = L * math.cos(e) * math.cos(a), L * math.cos(e) * math.sin(a)
        S['trees'].append(box('limb', (x + ex / 2 * s, y + ey / 2 * s, z + (h + L * math.sin(e) / 2) * s), (L * s, 0.16 * s, 0.16 * s), BARK, rz=a, tilt=-e, bevel=0.0))
        pads.append((x + ex * s, y + ey * s, z + (h + L * math.sin(e) + 0.15) * s, (0.85 - 0.1 * k) * s))
    for px, py, pz, r in pads:
        S['trees'].append(ball('crown', (px, py, pz), r, PINE, sub=1 if y > 2.5 else 2, sq=0.38))   # d31b: back-row pines (far from the camera) low-poly pads, keeps studio glb under 1 MB
    spot(x, y, 1.0 * s); collide((x, y, z + 1.0 * s), (0.5 * s, 0.5 * s, 2.0 * s))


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


def dog_spot(x, y):   # r4: water bowl + a mat only (ref = the animal alone, no kennel): the page puts the dog here
    add(cyl('bowl', (x + 0.9, y - 0.5, TOP), 0.18, 0.08, mat('bowl', '#3F6FA8'), 12),
        box('mat', (x - 0.2, y - 1.0, TOP + 0.01), (1.1, 0.7, 0.02), mat('dogmat', '#D9487E'), bevel=0.0))
    spot(x, y - 0.4, 1.0); S['marks']['dog'] = [x - 0.2, y - 1.0]


def crates(x, y):
    for i, (dx, dy, dz) in enumerate(((0, 0, 0), (0.62, 0, 0), (0.3, 0.05, 0.5))):
        add(box('crate', (x + dx, y + dy, TOP + 0.25 + dz), (0.58, 0.5, 0.5), WOOD, bevel=0.03))
    spot(x + 0.3, y, 0.8); collide((x + 0.3, y, TOP + 0.5), (1.2, 0.6, 1.0))


_frnd = random.Random(3131)   # d31f


def fwin(x, y, z, w_, h_, face, fr, sill):   # d31f: proud framed window, mullion, sill; lit or dark (fixed seed)
    nx, ny = {'S': (0, -1), 'N': (0, 1), 'E': (1, 0), 'W': (-1, 0)}[face]; rz = 0 if ny else math.pi / 2
    add(box('fwf', (x + nx * 0.04, y + ny * 0.04, z), (w_ + 0.18, 0.08, h_ + 0.18), fr, rz, 0.0),
        box('win_glow', (x + nx * 0.07, y + ny * 0.07, z), (w_, 0.06, h_), WIN if _frnd.random() < 0.5 else WIN_DK, rz, 0.0),
        box('fwm', (x + nx * 0.1, y + ny * 0.1, z), (0.05, 0.04, h_), fr, rz, 0.0),
        box('fws', (x + nx * 0.1, y + ny * 0.1, z - h_ / 2 - 0.12), (w_ + 0.3, 0.2, 0.07), sill, rz, 0.0))


def window(x, y, z, w_, h_, face):
    """Recessed window on a wall face: proud frame, inset glowing pane, small chajja (sunshade) above. face: 'S','E','W','N'."""
    nx, ny = {'S': (0, -1), 'N': (0, 1), 'E': (1, 0), 'W': (-1, 0)}[face]; rz = 0 if ny else math.pi / 2
    add(box('wf', (x + nx * 0.05, y + ny * 0.05, z), (w_ + 0.2, 0.1, h_ + 0.2), WHITE_P, rz, 0.02),
        box('win_glow', (x + nx * 0.07, y + ny * 0.07, z), (w_, 0.08, h_), WINP(), rz, 0.0),   # d31w: lit or dark per window
        box('wmul', (x + nx * 0.1, y + ny * 0.1, z), (0.05, 0.05, h_), WHITE_P, rz, 0.0),
        box('chajja', (x + nx * 0.25, y + ny * 0.25, z + h_ / 2 + 0.2), (w_ + 0.5, 0.5, 0.08), GREY, rz, 0.02))


# ---------------------------------------------------------------- procedural buildings
def outline(hx, hy, R, rs=0.15, n=8):
    """Plan loop (CCW) of a box with one big round corner (SE, the corner the camera sees) and small soft other corners."""
    pts = []
    for cx, cy, a0, r, k in ((hx - R, -hy + R, -90, R, n), (hx - rs, hy - rs, 0, rs, 2), (-hx + rs, hy - rs, 90, rs, 2), (-hx + rs, -hy + rs, 180, rs, 2)):
        for i in range(k + 1):
            a = math.radians(a0 + 90 * i / k); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _bev(o, w):
    b = o.modifiers.new('bev', 'BEVEL'); b.width = w; b.segments = 1; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40)
    apply_mods(o)
    return o


def prism(name, pts, x, y, z0, h, m, bevel=0.05):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x + px, y + py, z0)) for px, py in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, h), verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, m)
    return _bev(o, bevel) if bevel else o


def ring(name, po, pi, x, y, z0, h, m, bevel=0.03):   # hollow prism between two loops of equal vertex count (parapet)
    bm = bmesh.new(); n = len(po)
    L = [[bm.verts.new((x + p[0], y + p[1], z)) for p in pts] for pts, z in ((po, z0), (po, z0 + h), (pi, z0 + h), (pi, z0))]
    for i in range(n):
        j = (i + 1) % n
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
            bm.faces.new((L[a][i], L[a][j], L[b][j], L[b][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _bev(obj_from_bm(name, bm, m), bevel)


def run(name, path, z, h, t, m, off=0.0, bevel=0.0):   # boxes laid along a plan polyline (CCW: outward = right of travel)
    out = []
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); nx, ny = dy / L, -dx / L
        out.append(box(name, ((ax + bx) / 2 + nx * off, (ay + by) / 2 + ny * off, z), (L + 0.03, t, h), m, math.atan2(dy, dx), bevel))
    return out


def se_path(x, y, hx, hy, R, xa, yb, d, n=8):   # south face from xa, round the SE corner, up the east face to yb, at wall offset d
    p = [(x + xa, y - hy - d)]
    for i in range(n + 1):
        a = math.radians(-90 + 90 * i / n); p.append((x + hx - R + (R + d) * math.cos(a), y - hy + R + (R + d) * math.sin(a)))
    return p + [(x + hx + d, y + yb)]


def text3d(name, s, font, c, size, m, rz=0.0, ext=0.03):   # real letters as geometry, facing -y (rz = pi/2: facing +x)
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size; cu.extrude = ext; cu.resolution_u = 1 if len(s) > 2 else 2; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o); bpy.data.curves.remove(cu); me.materials.clear(); me.materials.append(m)
    me.transform(Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    return ob


H_WALL = mat('home_wall', '#F7D9C4'); H_RAIL = mat('home_rail', '#2E7D5B'); H_DOOR = mat('home_door', '#2A6FA0'); H_GLASS = mat('glass_dk', '#9EB6C4', soft=True); H_FRAME = mat('home_frame', '#738A8F'); H_LET = mat('sign_letter', '#FFF6E6', soft=True)   # bld r5: #5E8F96 baked near-black teal; his glass = light blue-grey
H_SIGNB = mat('sign_blue', '#2D5F9A'); H_SIGNR = mat('sign_red', '#C23B33'); H_AC = mat('ac_unit', '#E4E2DC'); H_FAN = mat('ac_fan', '#55595C')
FONT_NB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kits', 'fonts', 'AlfaSlabOne-Regular.ttf')   # d31: OFL
FONT_LAT = 'C:/Windows/Fonts/segoeuib.ttf'; FONT_DEV = 'C:/Windows/Fonts/Nirmala.ttc'


def grille_win(x, y, z, w_, h_, face):
    """Mumbai box grille: white frame, dark pane, a painted bar cage standing proud of the wall, sloped hood, a plant pot inside."""
    tx, ty, nx, ny, rz = {'S': (1, 0, 0, -1, 0.0), 'E': (0, 1, 1, 0, math.pi / 2)}[face]
    at = lambda u, n, dz: (x + tx * u + nx * n, y + ty * u + ny * n, z + dz)
    add(box('gwf', at(0, 0.04, 0), (w_ + 0.24, 0.1, h_ + 0.24), WHITE_P, rz, 0.03), box('gwg', at(0, 0.07, 0), (w_, 0.06, h_), H_GLASS, rz, 0.0),
        box('gwb', at(0, 0.2, -h_ / 2 - 0.08), (w_ + 0.2, 0.36, 0.06), H_RAIL, rz, 0.01), box('gwt', at(0, 0.2, h_ / 2 + 0.06), (w_ + 0.2, 0.36, 0.05), H_RAIL, rz, 0.0),
        box('gwh', at(0, 0.22, h_ / 2 + 0.17), (w_ + 0.36, 0.5, 0.06), WHITE_P, rz, 0.02, tiltx=0.0))
    for i in range(4):
        u = -w_ / 2 - 0.08 + i * (w_ + 0.16) / 3
        add(box('gwv', at(u, 0.37, 0), (0.035, 0.035, h_ + 0.16), H_RAIL, rz, 0.0))
    for s_ in (-1, 1):
        add(box('gws', at(s_ * (w_ / 2 + 0.08), 0.2, 0), (0.035, 0.34, 0.035), H_RAIL, rz, 0.0))


def home(x, y):
    """Mumbai/Thane stucco home (r2 bld): 3 storeys, round SE corner with wrap-round window bands + white floor bands + sunshades,
    painted-rail balconies with pots and washing, box grilles, blue door with a marigold toran, HOME fascia + red vertical 'ghar' sign,
    roof: parapet, stair hut with the black water tank on top, AC units, dish. Same 6 x 5 footprint + collider as before."""
    W, D, R = 6.0, 5.0, 1.7; hx, hy = W / 2, D / 2; n0 = len(S['parts'])
    Z = lambda dz: TOP + dz
    add(prism('hplinth', outline(hx + 0.06, hy + 0.06, R + 0.06), x, y, Z(0), 0.36, STONE2, 0.04),
        prism('hwall', outline(hx - 0.05, hy - 0.05, R - 0.05), x, y, Z(0.3), 6.3, H_WALL, 0.05))
    for zb in (2.45, 4.55):   # projecting white floor bands
        add(prism('hband', outline(hx + 0.1, hy + 0.1, R + 0.1), x, y, Z(zb - 0.11), 0.22, WHITE_P, 0.04))
    add(prism('hcorn', outline(hx + 0.14, hy + 0.14, R + 0.14), x, y, Z(6.5), 0.22, WHITE_P, 0.04),
        ring('hpara', outline(hx + 0.08, hy + 0.08, R + 0.08), outline(hx - 0.12, hy - 0.12, R - 0.12), x, y, Z(6.72), 0.5, WHITE_P))
    # wrap-round window bands on the round corner: dark glass, white sill + head, white mullions, a sunshade over each
    for fl, (z0, xa, yb) in enumerate(((0.36, 1.35, 0.9), (2.56, 0.55, 1.0), (4.66, 0.55, 1.0))):
        zc = z0 + 1.0; hh = 1.15
        p = se_path(x, y, hx, hy, R, xa, yb, 0.0, n=6)   # bld r5: 8 -> 6 corner panes (tris)
        gl = run('wglass', p, Z(zc), hh, 0.1, H_GLASS)
        for o in (gl[3],) if fl == 0 else (gl[6],) if fl == 1 else ():   # a lit pane per band: emissive glow like his window swatches
            o.data.materials[0] = WIN
        add(*gl, *run('wsill', p, Z(zc - hh / 2 - 0.05), 0.1, 0.22, WHITE_P, off=0.06),
            *run('whead', p, Z(zc + hh / 2 + 0.04), 0.08, 0.16, WHITE_P, off=0.04),
            *run('chajja', se_path(x, y, hx, hy, R, xa - 0.15, yb + 0.15, 0.0, n=6), Z(zc + hh / 2 + 0.2), 0.08, 0.38, WHITE_P, off=0.16))
        for k in range(len(p)):
            if True:   # bld r5: a frame at every pane joint (his panes read framed)
                px, py = p[k]; q = p[min(k + 1, len(p) - 1)] if k < len(p) - 1 else p[k - 1]
                ang = math.atan2(q[1] - py, q[0] - px) if k < len(p) - 1 else math.atan2(py - q[1], px - q[0])
                add(box('wmul', (px + math.sin(ang) * 0.08, py - math.cos(ang) * 0.08, Z(zc)), (0.07, 0.1, hh), H_FRAME, ang, 0.0))
        add(*run('wtran', p, Z(zc + hh * 0.18), 0.05, 0.16, H_FRAME, off=0.02))
    f = y - hy
    # ground floor: blue door + toran + steps, box grille window, HOME fascia
    dx = x - 1.9
    add(box('dframe', (dx, f - 0.05, Z(1.42)), (1.3, 0.12, 2.2), WHITE_P, bevel=0.04), box('door', (dx, f - 0.1, Z(1.37)), (1.0, 0.08, 1.95), H_DOOR, bevel=0.02),
        *[box('dpan', (dx + sx, f - 0.15, Z(zz)), (0.36, 0.04, 0.62), mat('home_door2', '#3C86B8'), bevel=0.02) for sx in (-0.22, 0.22) for zz in (0.85, 1.75)],
        ball('dknob', (dx + 0.38, f - 0.17, Z(1.3)), 0.05, BRASS, sub=1),
        box('dhood', (dx, f - 0.4, Z(2.6)), (1.7, 0.8, 0.09), WHITE_P, bevel=0.03),
        box('dstep', (dx, f - 0.45, Z(0.09)), (1.8, 0.9, 0.18), STONE, bevel=0.03), box('dstep', (dx, f - 0.22, Z(0.27)), (1.55, 0.44, 0.18), STONE, bevel=0.03),
        box('nameplate', (dx - 0.85, f - 0.06, Z(1.7)), (0.34, 0.04, 0.24), BRASS, bevel=0.01))
    for i in range(9):   # toran: marigold string + mango leaves over the door
        u = -0.6 + i * 0.15; sag = 0.06 * math.cos((i - 4) / 4 * 1.57)
        add(ball('toran', (dx + u, f - 0.14, Z(2.48) - sag), 0.065, MARI if i % 2 else MARI2, sub=1))
        if i % 2 == 0:
            add(box('tleaf', (dx + u, f - 0.13, Z(2.32) - sag), (0.06, 0.02, 0.16), NEEM, bevel=0.0))
    grille_win(x + 0.3, f, Z(1.0), 1.1, 0.75, 'S')
    add(box('fascia', (x + 0.3, f - 0.1, Z(2.03)), (1.9, 0.14, 0.56), H_SIGNB, bevel=0.04), box('fasciab', (x + 0.3, f - 0.06, Z(2.03)), (2.02, 0.1, 0.66), WHITE_P, bevel=0.03),
        text3d('fascia_txt', 'HOME', FONT_LAT, (x + 0.3, f - 0.18, Z(2.03)), 0.46, WHITE_P))
    # balconies on floors 1 + 2 (south-left): slab, French door + window behind, green painted railing, pots on the rail, washing on top floor
    bx, bw, bd = x - 1.85, 2.2, 1.0   # bld r3: 3.2 wide hid the HOME fascia from the high camera
    for fl, z0 in ((1, 2.56), (2, 4.66)):
        add(box('bslab', (bx, f - bd / 2, Z(z0 - 0.05)), (bw, bd, 0.16), WHITE_P, bevel=0.04),
            box('fdf', (x - 2.0, f - 0.04, Z(z0 + 0.95)), (1.0, 0.1, 1.85), WHITE_P, bevel=0.03),
            box('win_glow' if fl == 1 else 'fdg', (x - 2.0, f - 0.07, Z(z0 + 0.92)), (0.8, 0.06, 1.65), WIN if fl == 1 else H_GLASS, bevel=0.0),
            box('fdm', (x - 2.0, f - 0.1, Z(z0 + 0.92)), (0.05, 0.05, 1.65), WHITE_P, bevel=0.0))
        grille_win(x - 0.25, f, Z(z0 + 1.1), 0.7, 0.9, 'S') if fl == 2 else None
        ry = f - bd + 0.04; rz_ = Z(z0 + 0.03)
        add(box('brail', (bx, ry, rz_ + 0.9), (bw, 0.08, 0.07), H_RAIL, bevel=0.015), box('brail', (bx, ry, rz_ + 0.45), (bw, 0.05, 0.05), H_RAIL, bevel=0.0),
            *[box('brail', (bx + s_ * (bw / 2 - 0.04), f - bd / 2, rz_ + 0.9), (0.07, bd, 0.07), H_RAIL, bevel=0.015) for s_ in (-1, 1)])
        for i in range(5):
            add(box('bpost', (bx - bw / 2 + 0.06 + i * (bw - 0.12) / 4, ry, rz_ + 0.45), (0.045, 0.045, 0.9), H_RAIL, bevel=0.0))
        if fl == 2:   # bld r5: one pot on the top rail, the only balcony accent (was pots + washing + AC on both)
            add(cyl('bpot', (bx + 0.7, ry - 0.02, rz_ + 0.94), 0.14, 0.2, POT, 8), ball('bpl', (bx + 0.7, ry - 0.02, rz_ + 1.22), 0.19, LEAF[0], sub=1))
    # east face: grille window at the back, red vertical sign with 'ghar' in Devanagari
    grille_win(x + hx, y + 1.65, Z(1.2), 0.9, 0.9, 'E')
    # blade sign standing out from the south face between the balconies and the corner band, read side faces the camera (+x)
    sx_, sy_ = x + 0.33, f - 0.6
    add(box('vsign', (sx_, sy_, Z(4.45)), (0.12, 0.95, 2.6), H_SIGNR, bevel=0.04), box('vsignb', (sx_ - 0.02, sy_, Z(4.45)), (0.1, 1.07, 2.76), WHITE_P, bevel=0.03),
        *[box('vbr', (sx_ - 0.02, f - 0.09, Z(zz)), (0.06, 0.1, 0.06), POST, bevel=0.0) for zz in (3.35, 5.6)])
    for i, ch in enumerate('\u0918\u0930'):
        add(text3d('vsign_txt', ch, FONT_DEV, (sx_ + 0.1, sy_, Z(5.05 - i * 1.15)), 0.85, H_LET, rz=math.pi / 2, ext=0.04))   # bld r5: 0.62 half-buried letters read blank
    # roof: stair hut (mumty) with the black water tank on it, AC units, dish antenna, a couple of pots
    rz0 = Z(6.72); mx, my = x - 1.55, y + 1.3
    add(box('mumty', (mx, my, rz0 + 0.8), (1.9, 1.7, 1.6), H_WALL, bevel=0.05), box('mumtyr', (mx, my, rz0 + 1.66), (2.15, 1.95, 0.14), WHITE_P, bevel=0.04),
        box('mdoor', (mx + 0.3, my - 0.87, rz0 + 0.65), (0.65, 0.06, 1.3), WOOD, bevel=0.02),
        cyl('tank', (mx, my, rz0 + 1.73), 0.62, 1.0, BLACK, 16), *[cyl('tankr', (mx, my, rz0 + zz), 0.65, 0.06, BLACK, 16) for zz in (2.0, 2.35)],
        cyl('tankl', (mx, my, rz0 + 2.73), 0.32, 0.1, BLACK, 12), cyl('tankp', (mx + 0.5, my - 0.3, rz0 + 1.73), 0.04, 0.5, mat('pipe', '#E9E6DE'), 6))
    for ax_ in (x + 0.8,):
        add(box('acr', (ax_, y + 1.7, rz0 + 0.3), (0.8, 0.36, 0.56), H_AC, bevel=0.04), disc('acf', (ax_ - 0.05, y + 1.51, rz0 + 0.3), 0.2, H_FAN, n=14))
    # at the door: tulsi vrindavan, pots, a parked scooter
    tulsi(x - 3.35, f - 0.8); potted(x - 0.75, f - 0.45, s=0.9)
    scooter(x + 1.7, f - 1.0, 0.0, SCOOT[1])
    log('home tris', sum(tris(o) for o in S['parts'][n0:] if o.type == 'MESH'))
    _t = {}
    for o in S['parts'][n0:]:
        if o.type == 'MESH': _t[o.name.split('.')[0]] = _t.get(o.name.split('.')[0], 0) + tris(o)
    log('home top', sorted(_t.items(), key=lambda kv: -kv[1])[:14])
    spot(x, y, 3.6); collide((x, y, TOP + 3.0), (W, D, 6.0)); S['marks']['home'] = [x, y, W, D, 9.2]


def how_i_work(x, y):
    """Workshop: terracotta brick box with a three-tooth sawtooth roof (glowing north lights), big framed shop window, sign."""
    W, D, H = 6.4, 5.4, 3.4
    add(box('w1', (x, y, TOP + H / 2), (W, D, H), BRICK, bevel=0.06), box('wband', (x, y, TOP + 0.25), (W + 0.1, D + 0.1, 0.5), STONE2, bevel=0.03))
    for i in range(3):
        cx = x - W / 2 + W / 6 * (2 * i + 1)
        add(box('saw', (cx + 0.2, y, TOP + H + 0.55), (W / 3 * 1.08, D + 0.1, 0.14), GREY, tilt=-0.55, bevel=0.02),
            box('saw_glow', (cx - W / 6 + 0.15, y, TOP + H + 0.55), (0.1, D - 0.3, 1.0), WIN, bevel=0.0))
    f = y - D / 2
    add(box('wf', (x + 0.8, f - 0.05, TOP + 1.7), (3.2, 0.12, 2.0), POST, bevel=0.03), box('win_glow', (x + 0.8, f - 0.08, TOP + 1.7), (2.9, 0.08, 1.7), WINP(), bevel=0.0),   # d31w: lit or dark per window
        *[box('wm', (x + 0.8 + dx, f - 0.12, TOP + 1.7), (0.06, 0.06, 1.7), POST, bevel=0.0) for dx in (-0.5, 0.5)],
        box('door', (x - 1.9, f - 0.04, TOP + 1.1), (1.1, 0.1, 2.1), TEAL, bevel=0.02), box('canopy', (x - 1.9, f - 0.4, TOP + 2.35), (1.6, 0.8, 0.1), AWN, bevel=0.02),
        box('sign', (x + 0.8, f - 0.08, TOP + 3.05), (3.0, 0.1, 0.5), mat('bd_cream', '#F4EBDD'), bevel=0.03),
        box('signbar', (x + 0.8, f - 0.12, TOP + 3.05), (2.2, 0.06, 0.12), TEAL, bevel=0.0))
    window(x - W / 2, y + 0.5, TOP + 1.8, 1.4, 1.1, 'W')
    potted(x - 2.8, f - 0.6, s=1.1); crates(x + 2.6, f - 0.75)
    spot(x, y, 3.4); collide((x, y, TOP + 2.2), (W, D, 4.4)); S['marks']['how_i_work'] = [x, y, W, D, H + 1.2]


# ---------------------------------------------------------------- round 3: hero landmarks (procedural, chunky, bevelled) + density pieces
def frustum(name, c, b, t, h, m):
    """Box whose bottom is b=(sx, sy) and top t=(sx, sy): hip roofs, eave skirts, mansards. c = centre of the bottom face."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        sx, sy = t if v.co.z > 0 else b
        v.co = Vector((c[0] + v.co.x * sx, c[1] + v.co.y * sy, c[2] + (h if v.co.z > 0 else 0)))
    return obj_from_bm(name, bm, m)


def tuft(x, y, z=TOP, s=1.0):
    """Tall grass clump: 6 thin leaning 3-sided blades in one mesh."""
    bm = bmesh.new()
    for i in range(6):
        a = i / 6 * 6.28 + rnd.uniform(0, 1); h = rnd.uniform(0.45, 0.75) * s; d = rnd.uniform(0.02, 0.1) * s
        M = Matrix.Translation((x + d * math.cos(a), y + d * math.sin(a), z)) @ Matrix.Rotation(rnd.uniform(0.15, 0.4), 4, Vector((-math.sin(a), math.cos(a), 0))) @ Matrix.Translation((0, 0, h / 2))
        bmesh.ops.create_cone(bm, cap_ends=False, segments=3, radius1=0.06 * s, radius2=0.0, depth=h, matrix=M)
    o = obj_from_bm('tuft', bm, TUFT[rnd.random() < 0.4]); add(o)


def more_trees(n):
    """Round-blob trees in 4 colours on free ground, edges first (the reference packs trees around its landmarks)."""
    cols = [LEAF[0], LEAF[2], LEAF[1], LEAF[3], NEEM]; placed = 0
    for _ in range(400):
        if placed >= n:
            break
        x, y = rnd.uniform(-HX + 1.8, HX - 1.8), rnd.uniform(-HY + 1.8, HY - 1.8)
        if max(abs(x) / HX, abs(y) / HY) < 0.35 or not free(x, y, 1.1, 0.0) or near_path(x, y) < SW + 1.6:   # d31b: crown (1.2 s) + 0.3 m off the strip
            continue
        tree(x, y, rnd.uniform(0.8, 1.0), cols[placed % len(cols)]); placed += 1
    log('trees +%d' % placed)


def kerb_band():
    """Inside the kerb: hedge runs + grass strips with tall tufts, broken at paths, bridge landings, piers and anything already there."""
    pts, d = along(rrect(HX - 1.2, HY - 1.2, RC - 0.9), 1.25)
    for i, ((x, y), a) in enumerate(pts):
        if any(math.hypot(x - gx, y - gy) < gr + 0.9 for gx, gy, gr in S['skip_kerb']):
            continue
        if any(seg_dist((x, y), p, q) < 1.6 for pl in S['paths'] for p, q in zip(pl, pl[1:])):
            continue
        if in_sw(x, y):   # d31r
            continue
        if any(math.hypot(x - p, y - q) < r + 0.55 for p, q, r in S['spots']):
            continue
        if (i // 3) % 2 == 0:
            add(box('hedge', (x, y, TOP + 0.32), (d + 0.02, 0.75, 0.64), HEDGE, a, bevel=0.18, seg=2)); collide((x, y, TOP + 0.32), (d, 0.75, 0.64), a)
        else:
            add(box('gstrip', (x, y, TOP + 0.06), (d + 0.02, 0.8, 0.12), G2, a, bevel=0.03))
            for k in (-0.35, 0.1, 0.45):
                tuft(x + math.cos(a) * k, y + math.sin(a) * k, TOP + 0.12, rnd.uniform(0.9, 1.2))
        S['spots'].append((x, y, 0.55))


def studio_hall(x, y, z):
    """My Studio as the hero: stone plinth, red pillared veranda, ochre walls with recessed windows, timber beam,
    deep flared eaves and a big slate hip roof with tile ribs + upturned ridge ends (dominates like the reference palace)."""
    W, D, H = 12.0, 6.4, 6.0
    add(box('hplinth', (x, y - 0.4, z + 0.25), (W + 1.6, D + 2.4, 0.5), CAP, bevel=0.08),
        box('hplinth2', (x, y - 0.4, z + 0.04), (W + 2.0, D + 2.8, 0.1), STONE2, bevel=0.03))
    for i in range(2):   # front steps onto the plinth
        add(box('hstep', (x, y - 0.4 - (D + 2.4) / 2 - 0.3 * (2 - i), z + 0.125 * (i + 1)), (3.6 + 0.4 * (2 - i), 0.32, 0.25 * (i + 1)), STONE if i else CAP, bevel=0.03))
    zb = z + 0.5
    add(box('hwall', (x, y + 0.3, zb + H / 2), (W - 0.8, D - 0.6, H), OCHRE, bevel=0.06))
    fy = y + 0.3 - (D - 0.6) / 2
    for wx in (-4.2, -2.3, 2.3, 4.2):   # tall recessed lattice windows: deep timber frame, inset glow, white mullion
        add(box('hwf', (x + wx, fy - 0.1, zb + 2.9), (1.4, 0.3, 2.8), TIMBER, bevel=0.04),
            box('win_glow', (x + wx, fy - 0.12, zb + 2.9), (1.0, 0.3, 2.4), WINP(), bevel=0.0),   # d31w: lit or dark per window
            box('hmul', (x + wx, fy - 0.28, zb + 2.9), (0.08, 0.06, 2.4), TIMBER, bevel=0.0),
            box('hmul', (x + wx, fy - 0.28, zb + 2.9), (1.0, 0.06, 0.08), TIMBER, bevel=0.0))
    add(box('hdoorf', (x, fy - 0.1, zb + 1.8), (2.6, 0.3, 3.6), TIMBER, bevel=0.05), box('hdoor', (x, fy - 0.12, zb + 1.7), (2.1, 0.3, 3.3), PILLAR, bevel=0.03),
        box('hknob', (x, fy - 0.3, zb + 1.7), (0.1, 0.06, 3.0), BRASS, bevel=0.0))
    for side in (-1, 1):
        add(box('hwf', (x + side * (W - 0.8) / 2 + side * 0.1, y + 0.3, zb + 2.9), (0.3, 1.6, 2.6), TIMBER, bevel=0.04),
            box('win_glow', (x + side * (W - 0.8) / 2 + side * 0.12, y + 0.3, zb + 2.9), (0.3, 1.2, 2.2), WINP(), bevel=0.0))   # d31w: lit or dark per window
    cols = [(x - W / 2 + 0.2 + i * (W - 0.4) / 7, y - D / 2 - 0.9) for i in range(8)] + [(x + s_ * (W / 2 - 0.2), y - D / 2 + 1.4 + k * 2.2) for s_ in (-1, 1) for k in range(3)]
    for cx_, cy_ in cols:   # red round pillars on stone bases
        add(box('pbase', (cx_, cy_, zb + 0.15), (0.7, 0.7, 0.3), CAP, bevel=0.05), cyl('pillar', (cx_, cy_, zb + 0.3), 0.26, H - 0.3, PILLAR, n=12))
    zt = zb + H
    add(box('beam', (x, y - 0.3, zt + 0.25), (W + 0.4, D + 2.2, 0.5), TIMBER, bevel=0.05),
        box('beam2', (x, y - 0.3, zt + 0.62), (W + 1.0, D + 2.8, 0.24), PILLAR, bevel=0.04))
    for i in range(17):   # bracket blocks under the eaves (front + back)
        bx_ = x - W / 2 + i * W / 16
        for by_ in (y - 0.3 - (D + 2.2) / 2 - 0.2, y - 0.3 + (D + 2.2) / 2 + 0.2):
            add(box('brk', (bx_, by_, zt + 0.55), (0.3, 0.45, 0.3), TIMBER, bevel=0.03))
    ze = zt + 0.74; EW, ED = W + 3.6, D + 3.4
    add(box('eave', (x, y - 0.3, ze + 0.12), (EW, ED, 0.24), TIMBER, bevel=0.06),
        frustum('roof_skirt', (x, y - 0.3, ze + 0.24), (EW, ED), (W + 0.8, D + 1.4), 1.1, ROOF),
        frustum('roof', (x, y - 0.3, ze + 1.34), (W + 0.8, D + 1.4), (W * 0.5, 0.7), 4.0, ROOF))
    zr = ze + 5.34
    add(box('ridge', (x, y - 0.3, zr + 0.25), (W * 0.5 + 0.6, 0.8, 0.5), RIDGE, bevel=0.06))
    for s_ in (-1, 1):   # upturned ridge ends
        add(box('ridge_end', (x + s_ * (W * 0.25 + 0.55), y - 0.3, zr + 0.55), (0.9, 0.7, 0.5), RIDGE, tilt=s_ * 0.5, bevel=0.06))
    run, rise = (D + 1.4) / 2 - 0.35, 4.0; L = math.hypot(run, rise); tl = math.atan2(rise, run)
    for i in range(15):   # tile ribs down the front + back slopes (catch the sun like the reference roof)
        rx = x - (W * 0.25) + i * (W * 0.5) / 14
        for s_ in (-1, 1):
            add(box('rib', (rx + (rx - x) * 0.55, y - 0.3 + s_ * (0.35 + run / 2), ze + 1.34 + rise / 2 + 0.08), (0.16, L, 0.12), RIDGE, tiltx=-s_ * tl, bevel=0.0))
    for cx_ in (x - EW / 2 + 0.3, x + EW / 2 - 0.3):   # skirt corners kick up
        for cy_ in (y - 0.3 - ED / 2 + 0.3, y - 0.3 + ED / 2 - 0.3):
            add(box('kick', (cx_, cy_, ze + 0.36), (0.6, 0.6, 0.3), RIDGE, rz=0.785, bevel=0.06))
    add(box('sign', (x, y - D / 2 - 1.05, zt + 0.25), (3.6, 0.12, 0.7), BOARD[0], bevel=0.04), box('signbar', (x, y - D / 2 - 1.13, zt + 0.25), (2.8, 0.06, 0.16), CAP, bevel=0.0))
    h = zr + 0.8 - z
    spot(x, y, max(EW, ED) / 2 * 0.9); collide((x, y, z + 0.5 + H / 2), (W, D + 2.0, H + 1.0))
    S['marks']['my_studio'] = [x, y, EW, ED, round(h, 2), z]
    log('studio hall %.1f x %.1f, %.1f m tall above its terrace (%.1f above paving)' % (EW, ED, h, zr + 0.8 - TOP))


def front_lift(objs, yf, k=1.6):
    """r6: the hall's south (camera) face reads bright yellow like the ref palace: lift its albedo k x and tag it (alb alpha 0.5) for a softer AO in the bake."""
    objs = list(objs)
    for o in objs:
        co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', co)
        if co[1::3].mean() > yf + 0.6:
            continue
        a = o.data.color_attributes['alb']; buf = np.empty(len(o.data.loops) * 4, np.float32); a.data.foreach_get('color', buf); buf = buf.reshape(-1, 4)
        lift_alb(buf, k); a.data.foreach_set('color', buf.ravel())
    return objs


def lift_alb(buf, k, sel=slice(None)):
    """r7: lift albedo k x keeping the hue (scale down if a channel would clip; plain clip turned the yellow lattice lemon-grey), tag alpha 0.5 = soft AO."""
    c = buf[sel, :3] * k; c /= np.maximum(1.0, c.max(1, keepdims=True)); buf[sel, :3] = c; buf[sel, 3] = 0.5


def side_lift(o, k=1.4):
    """r7: brand shops' east/west walls sit in shade and out-read the sign face: lift faces whose normal is mostly +-x."""
    me = o.data; n = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', n)
    ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt)
    side = np.abs(n[0::3]) > 0.7; idx = np.concatenate([np.arange(a_, a_ + b_) for a_, b_, f_ in zip(ls, lt, side) if f_] or [np.zeros(0, int)])
    a = me.color_attributes['alb']; buf = np.empty(len(me.loops) * 4, np.float32); a.data.foreach_get('color', buf); buf = buf.reshape(-1, 4)
    lift_alb(buf, k, idx); a.data.foreach_set('color', buf.ravel())


def studio_hall_kit(x, y, z, k=0.86):   # r11b: 0.94 measured 0.655 of the phone width, 0.86 -> ~0.60; r11: 0.78 read too small on the phone (his palace ~0.60 of the width)
    """r10: build the hall, then scale it k x about its base centre (at matched hero size ours was ~25% too big vs his palace). Meshes are world-space."""
    n0, c0, s0 = len(S['parts']), len(S['col']), len(S['spots'])
    _studio_hall_kit(x, y, z)
    M = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation((-x, -y, -z)); seen = set()
    for o in S['parts'][n0:]:
        if o.data.as_pointer() not in seen:   # shared mesh data must be scaled once
            seen.add(o.data.as_pointer()); o.data.transform(M)
    for c in S['col'][c0:]:
        c[0], c[1], c[2] = x + (c[0] - x) * k, y + (c[1] - y) * k, z + (c[2] - z) * k; c[3] *= k; c[4] *= k; c[5] *= k
    S['spots'][s0:] = [(x + (a - x) * k, y + (b - y) * k, r * k) for a, b, r in S['spots'][s0:]]
    m_ = S['marks']['my_studio']; m_[2], m_[3], m_[4] = round(m_[2] * k, 2), round(m_[3] * k, 2), round(m_[4] * k, 2)
    log('studio hall scaled %.2f -> %.1f x %.1f, %.1f m' % (k, m_[2], m_[3], m_[4]))


def _studio_hall_kit(x, y, z):
    """My Studio hero from Kenney Fantasy Town Kit pieces (CC0) recoloured like the reference palace: ochre panelled walls with red posts,
    red veranda pillars, TWO low slate tiers (a skirt roof + a hip roof with a long ridge) with a visible ochre lattice band between them.
    Round 2: about half its island (12 x 9 m over the eaves), ~9 m tall above its terrace (was 13.4 m, three stacked pyramid steps)."""
    t, n, m = 1.5, 6, 4                       # 9 x 6 m hall on the 1 m kit grid scaled 1.5x
    W, D = n * t, m * t
    WALL = {K.WOOD: '#EAB83E', K.WOOD_DK: '#B88A36', K.STONE_K: '#CDBFA6'}   # r4: ochre lattice dominant, brown frames (ref palace)
    # h3: his hall split by part (DETAIL_INVENTORY row 6), x1.15 through our light: roof #7C7C80 -> #8F8F93, soffit #24605C -> #296E6A, columns #A84430 -> #C14E37,
    # brackets teal #308C74 -> #37A185 + gold #D8A848 -> #F8C153, base #D4C8B8 = S_SIDE with S_TOP treads, bells #225E5C / #D6A746 -> #276C6A / #F6C051
    PILL = {K.WOOD: '#C14E37', K.WOOD_DK: '#9A3E2C', K.STONE_K: '#CDBFA6'}
    ROOFC = {K.TEAL: '#86868B', K.RED: '#86868B', K.WOOD: '#7E7E83', K.WOOD_DK: '#6A6A6F', K.STONE_K: '#A2A2A6'}
    ROOFC2 = {K.TEAL: '#8F8F93', K.RED: '#8F8F93', K.WOOD: '#87878C', K.WOOD_DK: '#727277', K.STONE_K: '#AAAAAE'}
    SOFF = mat('hall_soffit', '#296E6A'); BTEAL = mat('hall_bteal', '#37A185'); BGOLD = mat('hall_bgold', '#F8C153'); BELL = mat('hall_bell', '#276C6A'); BELLG = mat('hall_bellg', '#F6C051')
    def band(hx_, hy_, zc_, h_, m_, th=0.18):   # a painted bracket band round the column line
        for sx_ in (-1, 1):
            add(box('hband', (x, y + sx_ * hy_, zc_), (2 * hx_ + th, th, h_), m_, bevel=0.01), box('hband', (x + sx_ * hx_, y, zc_), (th, 2 * hy_ + th, h_), m_, bevel=0.01))   # r3: upper tier lighter, like the ref palace; r9 both tiers darker slate (phone r8 upper read 126 vs ref ~78); r10 one more step (r9 read 101)
    add(box2('hplinth', (x, y - 0.4, z + 0.25), (W + 3.4, D + 3.4, 0.5), S_SIDE, S_TOP, bevel=0.05),
        box2('hplinth2', (x, y - 0.4, z + 0.04), (W + 3.8, D + 3.8, 0.1), S_LOW, S_SIDE, bevel=0.02))
    for i in range(2):
        add(box2('hstep', (x, y - 0.4 - (D + 3.4) / 2 - 0.3 * (2 - i), z + 0.125 * (i + 1)), (3.6 + 0.4 * (2 - i), 0.32, 0.25 * (i + 1)), S_SIDE, S_TOP, bevel=0.03))
    zb = z + 0.5; H1 = 4.4   # r12: 3.8 -> 4.4, his palace stands taller
    front = lambda i, j, a: K.FT + ('wall-wood-door.glb' if (j == 0 and i in (2, 3)) else 'wall-wood-window-glass.glb' if (i + j) % 2 == 0 or j == 0 else 'wall-wood.glb')
    add(*front_lift(K.ring(K.FT + 'wall-wood.glb', None, x, y, n, m, zb, t, sz=H1, recol=WALL, edge_out=0.0, pick=front), y - D / 2))
    for i in range(n + 1):                    # red veranda pillars under the skirt, front + back rows, and the side rows
        for yy in (y - D / 2 - t * 0.55, y + D / 2 + t * 0.55):
            add(K.place(K.FT + 'pillar-wood.glb', x - W / 2 + i * t, yy, zb, 0, 1.5, H1, PILL))
    for j in range(1, m):
        for xx in (x - W / 2 - t * 0.55, x + W / 2 + t * 0.55):
            add(K.place(K.FT + 'pillar-wood.glb', xx, y - D / 2 + j * t, zb, 0, 1.5, H1, PILL))
    zs = zb + H1
    add(box('beam', (x, y, zs - 0.15), (W + 2 * t, D + 2 * t, 0.3), SOFF, bevel=0.04))   # h3: its underside is the tier-1 eave soffit
    band(W / 2 + t * 0.55, D / 2 + t * 0.55, zs - 0.44, 0.28, BTEAL); band(W / 2 + t * 0.55, D / 2 + t * 0.55, zs - 0.63, 0.1, BGOLD)
    add(*K.ring(K.FT + 'roof.glb', K.FT + 'roof-corner.glb', x, y, n + 2, m + 2, zs, t, recol=ROOFC))   # tier 1: skirt, rises 0.95 m
    zd = zs + 0.63 * t
    add(box('deck', (x, y, zd - 0.06), (W + 0.1, D + 0.1, 0.12), mat('roof_deck', '#7A7A7F'), bevel=0.02))
    zu = zd; H2 = 2.9   # r12: 2.1 -> 2.9 so the band between the tiers reads clearly;                        # the ochre lattice band between the tiers, set back 1.5 m from the wall line
    add(*front_lift(K.ring(K.FT + 'wall-wood-window-glass.glb', None, x, y, n - 2, m - 2, zu, t, sz=H2, recol=WALL, edge_out=0.0), y - (m - 2) * t / 2))
    ze = zu + H2
    add(box('beam2', (x, y, ze - 0.1), ((n - 2) * t + 0.3, (m - 2) * t + 0.3, 0.2), BTEAL, bevel=0.03),
        box('soffit2', (x, y, ze - 0.03), (n * t * 1.15 - 0.2, m * t * 1.15 - 0.2, 0.06), SOFF, bevel=0.0))   # h3: tier-2 eave soffit
    band((n - 2) * t / 2 + 0.06, (m - 2) * t / 2 + 0.06, ze - 0.28, 0.1, BGOLD, 0.12)
    t2 = t * 1.15; sz2 = t2 * 1.45   # r13: upper hip bigger + heavier like his palace (eave 1.3 m past the band, rise 1.6 m; r12 0.95 m)
    add(*K.ring(K.FT + 'roof.glb', K.FT + 'roof-corner.glb', x, y, n, m, ze, t2, sz=sz2, recol=ROOFC2))   # tier 2: hip; r14 one more ring (n-1 -> n), nearly as wide as the skirt like his palace
    zr = ze + 0.63 * sz2
    add(box('roof_cap', (x, y, zr - 0.06), ((n - 2) * t2 + 0.2, (m - 2) * t2 + 0.2, 0.12), mat('roof_cap', '#7A7A7F'), bevel=0.02))   # r13: closes the hip-top slot (read red on the phone)
    for zc_, hx_, hy_ in ((zs, (n + 2) * t / 2, (m + 2) * t / 2), (ze, n * t2 / 2, m * t2 / 2)):   # r12: upturned eave corners on both tiers (ref palace)
        for sx_ in (-1, 1):
            for sy_ in (-1, 1):
                rz_ = math.atan2(sy_, sx_)
                add(box('eave_tip', (x + sx_ * (hx_ + 0.2), y + sy_ * (hy_ + 0.2), zc_ + 0.3), (1.2, 0.32, 0.16), RIDGE, rz_, 0.03, tilt=-0.5))
                bx_, by_ = x + sx_ * (hx_ + 0.05), y + sy_ * (hy_ + 0.05)   # h3: a small ghanta hanging from each eave corner (8)
                add(cyl('bell_cord', (bx_, by_, zc_ - 0.3), 0.025, 0.32, BELLG, 6), cyl('bell', (bx_, by_, zc_ - 0.62), 0.17, 0.32, BELL, 10, r2=0.07),
                    ball('bell_top', (bx_, by_, zc_ - 0.3), 0.08, BELLG, sub=1), cyl('bell_lip', (bx_, by_, zc_ - 0.65), 0.19, 0.05, BELLG, 10))
    add(box('ridge', (x, y, zr + 0.12), ((n - 2) * t2 + 1.2, 1.0, 0.26), RIDGE, bevel=0.05))   # r13: wider + heavier (r4 0.55 x 0.18)
    for s_ in (-1, 1):
        add(box('ridge_end', (x + s_ * ((n - 2) * t2 / 2 + 0.6), y, zr + 0.32), (0.7, 0.7, 0.38), RIDGE, tilt=s_ * 0.5, bevel=0.05))
    add(box('sign', (x, y - D / 2 - 0.12, zs - 0.7), (3.6, 0.12, 0.66), BOARD[0], bevel=0.04), box('signbar', (x, y - D / 2 - 0.2, zs - 0.7), (2.8, 0.06, 0.16), CAP, bevel=0.0))
    EW, ED = W + 2 * t + 0.2, D + 2 * t + 0.2; h = zr + 0.6 - z
    spot(x, y, max(EW, ED) / 2 * 0.9); collide((x, y, z + 0.5 + H1 / 2), (W + 2 * t, D + 2 * t, H1 + 1.0))
    S['marks']['my_studio'] = [x, y, EW, ED, round(h, 2), z]
    log('studio hall (kit) %.1f x %.1f, %.1f m tall above its terrace' % (EW, ED, h))


def stone_lantern(x, y, k=0.85):
    """Plaza stone lantern (r3, chunky like the ref): wide square base, short round shaft, platform, fire box with glowing windows,
    a wide hipped cap roof and a finial. ~2.3 m tall at k=1; r7: k=0.85 (1.9 m) = ~0.75 hero (2.45 m), the ref lanterns are ~0.7 hero."""
    LR = mat('lantern_roof', '#A9A196')
    add(box('slb', (x, y, TOP + 0.09 * k), (1.0 * k, 1.0 * k, 0.18 * k), STONE2, bevel=0.04), box('slb2', (x, y, TOP + 0.25 * k), (0.78 * k, 0.78 * k, 0.14 * k), CAP, bevel=0.04),
        cyl('slshaft', (x, y, TOP + 0.32 * k), 0.21 * k, 0.7 * k, CAP, 10), box('slplat', (x, y, TOP + 1.09 * k), (0.8 * k, 0.8 * k, 0.14 * k), STONE, bevel=0.04),
        box('slbox', (x, y, TOP + 1.41 * k), (0.58 * k, 0.58 * k, 0.5 * k), CAP, bevel=0.03),
        box('lamp_glow', (x, y, TOP + 1.43 * k), (0.62 * k, 0.3 * k, 0.26 * k), GLOW, bevel=0.0), box('lamp_glow', (x, y, TOP + 1.43 * k), (0.3 * k, 0.62 * k, 0.26 * k), GLOW, bevel=0.0),
        frustum('slroof', (x, y, TOP + 1.66 * k), (1.18 * k, 1.18 * k), (0.26 * k, 0.26 * k), 0.42 * k, LR), ball('slfin', (x, y, TOP + 2.14 * k), 0.12 * k, LR, sub=1))
    spot(x, y, 0.8 * k); collide((x, y, TOP + 1.1 * k), (1.0 * k, 1.0 * k, 2.2 * k)); S['marks'].setdefault('lamps', []).append([x, y, TOP + 1.43 * k])   # i5: halo on the studio lantern style


def deepstambh(x, y, k=1.0):
    """h5: his island has one tall landmark (tower on the lawn); ours = a Maharashtrian deepstambh (temple lamp pillar): stepped plinth,
    tapering octagonal shaft ringed with lamp ledges, glowing top lamp, kalash finial. ~7 m (2.9 hero). Low-poly: n=8 cylinders, sub=1 balls."""
    add(box2('dsplinth', (x, y, TOP + 0.2 * k), (1.5 * k, 1.5 * k, 0.4 * k), S_SIDE, S_TOP, bevel=0.04),
        box2('dsplinth2', (x, y, TOP + 0.55 * k), (1.1 * k, 1.1 * k, 0.3 * k), S_SIDE, S_TOP, bevel=0.03),
        cyl('dsshaft', (x, y, TOP + 0.7 * k), 0.38 * k, 5.3 * k, S_SIDE, n=8, r2=0.24 * k))
    for i in range(7):   # lamp ledges, shrinking with the shaft
        z = TOP + (1.3 + 0.72 * i) * k; r = (0.36 - 0.017 * i) * k
        add(cyl('dsledge', (x, y, z), r + 0.16 * k, 0.09 * k, S_TOP, n=8))
    zt = TOP + 6.0 * k
    add(cyl('dscap', (x, y, zt), 0.42 * k, 0.14 * k, S_TOP, n=8), box('lamp_glow', (x, y, zt + 0.32 * k), (0.34 * k, 0.34 * k, 0.36 * k), GLOW, bevel=0.0),
        frustum('dsroof', (x, y, zt + 0.5 * k), (0.62 * k, 0.62 * k), (0.12 * k, 0.12 * k), 0.36 * k, S_SIDE), ball('dsfin', (x, y, zt + 0.98 * k), 0.13 * k, BRASS, sub=1))
    spot(x, y, 0.9 * k); collide((x, y, TOP + 1.0 * k), (1.5 * k, 1.5 * k, 2.0 * k)); S['marks'].setdefault('lamps', []).append([x, y, zt + 0.32 * k])


def pigeons(pts):   # h5: his plaza has birds on the open paving; ours = grey Mumbai pigeons (kabutar), static, no collider
    G1_ = mat('pigeon', '#8C8F9A'); G2_ = mat('pigeon_head', '#5E6270')
    for x, y, yaw in pts:
        dx, dy = math.sin(yaw), math.cos(yaw)
        add(ball('pgbody', (x, y, TOP + 0.13), 0.13, G1_, sub=1, sq=0.75), ball('pghead', (x + dx * 0.12, y + dy * 0.12, TOP + 0.25), 0.065, G2_, sub=1))


def plaza_square(x0, y0, x1, y1):
    """r13: a 0.35 m darker stone border inlaid in the paving, a lantern on each corner, two low stone planters with grass flanking the steps axis."""
    zb = TOP + 0.035   # d31t: border top above the +0.04 slabs (was 0.012)
    for c, s_ in ((((x0 + x1) / 2, y0), (x1 - x0 + 0.35, 0.35)), (((x0 + x1) / 2, y1), (x1 - x0 + 0.35, 0.35)),
                  ((x0, (y0 + y1) / 2), (0.35, y1 - y0 - 0.35)), ((x1, (y0 + y1) / 2), (0.35, y1 - y0 - 0.35))):
        add(box('pborder', (c[0], c[1], zb), (s_[0], s_[1], 0.03), STONE2, bevel=0.0))
    for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        stone_lantern(cx, cy)
    mx = (x0 + x1) / 2
    y1 += 0.6   # d31b: planters 0.6 m north of the border: clear of the y -5 walkway strip
    for px in (mx - 2.0, mx + 2.0):
        add(box('splant', (px, y1, TOP + 0.2), (1.1, 1.1, 0.4), STONE, bevel=0.05), box('splant_cap', (px, y1, TOP + 0.42), (1.2, 1.2, 0.06), CAP, bevel=0.02),
            box('splant_soil', (px, y1, TOP + 0.45), (0.9, 0.9, 0.04), G1, bevel=0.0))
        for a in range(5):
            tuft(px + 0.28 * math.cos(a * 1.26), y1 + 0.28 * math.sin(a * 1.26), TOP + 0.46, 0.9)
        spot(px, y1, 0.7); collide((px, y1, TOP + 0.25), (1.2, 1.2, 0.5))


def matkas(x, y, n=3):
    """Clay water jars (matkas) in a little group: squat terracotta balls with a darker neck."""
    for i in range(n):
        a = i * 2.1 + 0.4; d = 0 if i == 0 else 0.74; r = 0.46 if i == 0 else 0.36
        px, py = x + d * math.cos(a), y + d * math.sin(a)
        add(ball('matka', (px, py, TOP + r * 0.85), r, POT, sub=1, sq=0.85), cyl('mneck', (px, py, TOP + r * 1.6), r * 0.42, r * 0.3, POT2, 10))   # d31b: sub 2 -> 1 (studio glb under 1 MB)
    spot(x, y, 0.9); collide((x, y, TOP + 0.45), (1.9, 1.9, 0.9))


def kit_tree(x, y, leaf, rel='tree_default.glb', s=3.0, z=TOP):
    """Kenney Nature Kit tree (CC0), round crown recoloured to leaf (hex), trunk kept. Goes in trees_<id> so the page sways it."""
    o = K.place(K.NK + rel, x, y, z, rnd.uniform(0, 6.28), s, name='ktree')
    a = o.data.color_attributes['alb']; buf = np.empty(len(o.data.loops) * 4, np.float32); a.data.foreach_get('color', buf); buf = buf.reshape(-1, 4)
    g = (buf[:, 1] > buf[:, 0] * 1.05) & (buf[:, 1] > buf[:, 2])   # leafy corners: green-dominant
    tgt = K._lin(np.array([int(leaf[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32))
    lum = buf[:, :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    if g.any():
        ratio = np.clip(lum / max(float(lum[g].mean()), 1e-4), 0.75, 1.25)
        buf[g, :3] = np.clip(tgt * ratio[g, None], 0, 1)
    a.data.foreach_set('color', buf.ravel())
    S['trees'].append(o); spot(x, y, 0.4 * s); collide((x, y, z + 0.75), (0.4, 0.4, 1.5))


# h3: Kenney commercial families -> distinct swatches (his small buildings: wall, stone trim, cream sill, frame #64787C -> #738A8F, glass #D0D4D8 -> #E4EAEE; x1.15)
def shop_recol(wall, wall_dk, trim='#EFE0C4', sill='#FFF4E8', frame='#738A8F', glass='#E4EAEE'):
    return {'#60667D': wall, '#5A6078': wall_dk, '#737990': trim, '#C9C9DD': trim, '#E8E8F0': sill, '#3D3F4B': frame, '#4E5160': frame, '#7DA6E1': glass}


def kit_windows(o, rel, seed, front_off=False):
    """d31w: his windows are big (40-50% of the bay), dark-framed, half lit warm cream, half dark navy. Kenney glass panes are ~0.7 x 0.35 m
    and recessed: replace each pane with a bigger proud pane + dark frame + mullion, lit panes on the glow material (index 1)."""
    src = K.load(rel); sa = src.color_attributes['alb']; sb = np.empty(len(src.loops) * 4, np.float32); sa.data.foreach_get('color', sb); sb = sb.reshape(-1, 4)
    sls = np.empty(len(src.polygons), np.int32); src.polygons.foreach_get('loop_start', sls); slt = np.empty(len(src.polygons), np.int32); src.polygons.foreach_get('loop_total', slt)
    fc = np.array([sb[a_:a_ + b_, :3].mean(0) for a_, b_ in zip(sls, slt)])
    g = (fc[:, 2] > 2 * fc[:, 0]) & (fc[:, 2] > 1.4 * fc[:, 1])   # Kenney commercial glass #7DA6E1 / #86ADE4 (face order kept by K.place)
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); lay = bm.loops.layers.float_color['alb']
    seen, wins = set(), []
    for f in bm.faces:
        if not g[f.index] or f.index in seen or abs(f.normal.z) > 0.3:
            continue
        st, grp = [f], []; seen.add(f.index)
        while st:
            q = st.pop(); grp.append(q)
            for e in q.edges:
                for h in e.link_faces:
                    if g[h.index] and h.index not in seen and h.normal.dot(f.normal) > 0.95:
                        seen.add(h.index); st.append(h)
        n = f.normal.copy(); n.z = 0; n.normalize(); t = Vector((0, 0, 1)).cross(n)
        vs = [v.co for q in grp for v in q.verts]; ts = [v.dot(t) for v in vs]; zs = [v.z for v in vs]
        wins.append({'f': grp, 'n': n, 't': t, 'd': vs[0].dot(n), 'tc': (min(ts) + max(ts)) / 2, 'zc': (min(zs) + max(zs)) / 2,
                     'hw': (max(ts) - min(ts)) / 2, 'hh': (max(zs) - min(zs)) / 2})
    if not wins:
        bm.free(); return 0
    zt = max(v.co.z for v in bm.verts); other = [q for q in bm.faces if not g[q.index] and abs(q.normal.z) < 0.3]
    for w in wins:   # grow toward 1.5 x wide / 2.2 x tall, keeping >= 0.5 m (h) / 0.45 m (v) of wall to the neighbours on the same face
        same = [u for u in wins if u is not w and u['n'].dot(w['n']) > 0.95 and abs(u['d'] - w['d']) < 0.3]
        gh = min([abs(u['tc'] - w['tc']) - w['hw'] - u['hw'] for u in same if abs(u['zc'] - w['zc']) < w['hh'] + u['hh']] or [9])
        gv = min([abs(u['zc'] - w['zc']) - w['hh'] - u['hh'] for u in same if abs(u['tc'] - w['tc']) < w['hw'] + u['hw']] or [9])
        w['HW'] = max(w['hw'], min(w['hw'] * 1.5, w['hw'] + (gh - 0.5) / 2)); w['HH'] = max(w['hh'], min(w['hh'] * 2.2, w['hh'] + (gv - 0.45) / 2, zt - 0.35 - w['zc']))
        dw = []
        for q in other:   # any same-facing wall face whose extent overlaps the new rect (centres miss big wall slabs)
            if q.normal.dot(w['n']) > 0.95:
                qt = [v.co.dot(w['t']) for v in q.verts]; qz = [v.co.z for v in q.verts]; qd = q.verts[0].co.dot(w['n'])
                if min(qt) < w['tc'] + w['HW'] + 0.1 and max(qt) > w['tc'] - w['HW'] - 0.1 and min(qz) < w['zc'] + w['HH'] + 0.1 and max(qz) > w['zc'] - w['HH'] - 0.1 and qd < w['d'] + 0.6:
                    dw.append(qd)
        w['D'] = max([w['d']] + dw)   # outermost wall plane over the new rect, so the pane sits proud of it
    lin = lambda h: K._lin(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32))
    FR, LIT, DK = lin('#2A2522'), lin('#F5D39A'), lin('#2A3A55')
    def quad(w, hw, hh, dz_, off, col, a_, mi, tc=None):
        c = w['t'] * (w['tc'] if tc is None else tc) + w['n'] * (w['D'] + off); c.z = w['zc'] + dz_
        vv = [bm.verts.new(c + w['t'] * sx * hw + Vector((0, 0, sz * hh))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        q = bm.faces.new(vv)
        q.normal_update()
        if q.normal.dot(w['n']) < 0:
            q.normal_flip()
        q.material_index = mi
        for l_ in q.loops:
            l_[lay] = (float(col[0]), float(col[1]), float(col[2]), a_)
    wr = random.Random(seed); lit = 0
    for w in wins:
        if front_off and w['n'].y < -0.9:   # d31f: wall patch flush with the biggest same-facing wall face, its colour
            q = max([q for q in other if q.normal.dot(w['n']) > 0.95], key=lambda q: q.calc_area())
            qd = q.verts[0].co.dot(w['n']); c_ = q.loops[0][lay]
            quad(w, w['hw'] + 0.08, w['hh'] + 0.08, 0, qd - w['D'] + 0.005, c_, 1.0, 0)
            continue
        on = wr.random() < 0.5; lit += on
        quad(w, w['HW'] + 0.09, w['HH'] + 0.09, 0, 0.025, FR, 1.0, 0)   # d31w: thick dark frame
        quad(w, w['HW'], w['HH'], 0, 0.045, LIT if on else DK, 0.5, 1 if on else 0)   # d31w: pane (soft AO)
        quad(w, 0.035, w['HH'], 0, 0.055, FR, 1.0, 0)   # d31w: centre mullion
        if w['HH'] > 0.3:
            quad(w, w['HW'], 0.03, w['HH'] * 0.35, 0.055, FR, 1.0, 0)   # d31w: transom
    bmesh.ops.delete(bm, geom=[q for w in wins for q in w['f']], context='FACES_ONLY')   # recessed originals sit hidden behind the new pane
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(WHITE_P); me.materials.append(WIN)   # d31w: index 0 palette (kit colour stays in 'alb'), 1 = page-lit glow
    log('kit windows', o.name, len(wins), 'lit', lit, 'pane %.2f x %.2f m' % (2 * wins[0]['HW'], 2 * wins[0]['HH']))
    return len(wins)


def kit_shop(key, rel, x, y, w_, sign, bar, recol=None, z=TOP):
    """Brand shop from a Kenney City Kit Commercial building (CC0), scaled to w_ m wide, front to the south, with our own fascia sign."""
    me = K.load(rel); lo, hi = me['lo'], me['hi']; s = w_ / max(hi[0] - lo[0], hi[1] - lo[1])
    o = K.place(rel, x - (lo[0] + hi[0]) / 2 * s, y - (lo[1] + hi[1]) / 2 * s, z - lo[2] * s, 0.0, s, recol=recol); side_lift(o); kit_windows(o, rel, 31 + sum(map(ord, key)), front_off=key == 'starbucks'); add(o)   # d31w: big lit/dark windows
    W, D, H = (hi[0] - lo[0]) * s, (hi[1] - lo[1]) * s, (hi[2] - lo[2]) * s
    f = y - D / 2
    zs = z + min(3.2, H * 0.62); add(box('sign', (x, f - 0.14, zs), (1.9 if key == 'starbucks' else W * 0.62, 0.16, 0.62), sign, bevel=0.04))   # d31f: Starbucks sign clears the windows
    if key == 'starbucks':   # r10: flat brand marks on the face (ours, simplified): white ring + green disc
        SBF = mat('sb_frame', '#2A2522')
        for dx in (-1.45, 1.6):   # d31f: upper floor, mark spans x +-0.8 (front runs -2.0..+2.2)
            fwin(x + dx, f, z + 3.25, 0.7, 1.3, 'S', SBF, CAP)
        add(box('fbelt', (x + 0.1, f - 0.05, z + 2.45), (4.4, 0.14, 0.12), CAP, bevel=0.0), box('fcorn', (x + 0.1, f - 0.06, z + 4.28), (4.5, 0.18, 0.16), CAP, bevel=0.02))
        sbux_mark(x, f - 0.26, zs + 0.12, R=0.8)   # d31h: 1.6 m mark   # d31L: real-looking round mark (ring text, stars, siren), white parts page-lit
    elif key == 'nike':   # white swoosh: short down-stroke into a long rising tail
        add(box('swoosh', (x - 0.42, f - 0.26, zs - 0.02), (0.38, 0.06, 0.16), WHITE_P, tilt=0.7, bevel=0.0),   # r11: strokes 0.1 -> 0.16 (r10 swoosh read as a hairline)
            box('swoosh', (x + 0.12, f - 0.26, zs - 0.03), (1.0, 0.06, 0.15), WHITE_P, tilt=-0.38, bevel=0.0))
    else:
        add(box('signbar', (x, f - 0.24, zs), (W * 0.42, 0.06, 0.16), bar, bevel=0.0))
    spot(x, y, max(W, D) / 2 * 0.95); collide((x, y, z + H / 2), (W * 0.95, D * 0.95, H))
    S['marks'][key] = [x, y, round(W, 2), round(D, 2), round(H, 2), z]
    log('kit shop', key, rel.split('/')[-1], '%.1f x %.1f x %.1f' % (W, D, H))


def globe_landmark(x, y):
    """Travel: a big globe on a stepped stone plinth, brass meridian ring, chunky continents."""
    add(cyl('gp1', (x, y, TOP), 3.1, 0.6, STONE, n=32), cyl('gp1c', (x, y, TOP + 0.6), 3.2, 0.1, CAP, n=32),   # r3: round stepped plinth
        cyl('gp2', (x, y, TOP + 0.7), 2.3, 0.65, CAP, n=32), cyl('gdrum', (x, y, TOP + 1.35), 1.5, 0.9, BRASS, n=24),
        cyl('gaxis', (x, y, TOP + 2.2), 0.18, 1.2, BRASS, n=10))
    R = 3.0; gz = TOP + 2.3 + R
    g_ = ball('globe', (x, y, gz), R, OCEAN, sub=4); [setattr(p, 'use_smooth', True) for p in g_.data.polygons]; add(g_)
    for k in range(7):
        u, v = rnd.uniform(-0.75, 0.75), rnd.uniform(0, 6.28)
        dv = Vector((math.cos(v) * math.sqrt(1 - u * u), math.sin(v) * math.sqrt(1 - u * u), u))
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rnd.uniform(0.9, 1.3))
        M = Matrix.Translation(Vector((x, y, gz)) + dv * (R - 0.02)) @ Vector((0, 0, 1)).rotation_difference(dv).to_matrix().to_4x4() @ Matrix.Diagonal((1.4, 1.0, 0.07, 1))
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        o = obj_from_bm('land', bm, LAND[k % 4 == 0]); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; add(o)
    bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.45, minor_radius=0.16, major_segments=64, minor_segments=10, location=(x, y, gz), rotation=(math.pi / 2, 0, 0.6))
    ring = bpy.context.active_object; ring.data.transform(ring.matrix_world); ring.matrix_world = Matrix(); ring.data.materials.append(BRASS); add(ring)   # bake the op's transform into the mesh: the island offset moves mesh data only
    for cx_, cy_ in ((x - 2.8, y - 2.8), (x + 2.8, y - 2.8)):
        add(box('gpost', (cx_, cy_, TOP + 1.1), (0.4, 0.4, 0.9), CAP, bevel=0.05), ball('glamp', (cx_, cy_, TOP + 1.75), 0.26, GLOW, sub=1))
    h = gz + R + 0.4 - TOP
    spot(x, y, 3.3); collide((x, y, TOP + 0.6), (6.2, 6.2, 1.2)); collide((x, y, gz), (5.6, 5.6, 2 * R))
    S['marks']['travel'] = [x, y, 6.4, 6.4, round(h, 2), TOP]
    log('globe landmark %.1f m tall' % h)


def travel_kiosk(x, y):
    """Travel kiosk: teal booth, glowing ticket window, striped awning, sign, suitcases, an arrow signpost."""
    add(box('kb', (x, y, TOP + 1.3), (2.8, 2.2, 2.6), TEAL, bevel=0.08), box('kband', (x, y, TOP + 0.2), (2.9, 2.3, 0.4), CAP, bevel=0.04),
        box('kroof', (x, y, TOP + 2.72), (3.3, 2.7, 0.24), WHITE_P, bevel=0.06),
        box('kwf', (x, y - 1.12, TOP + 1.55), (1.8, 0.2, 1.1), WHITE_P, bevel=0.03), box('win_glow', (x, y - 1.14, TOP + 1.55), (1.5, 0.2, 0.85), WINP(), bevel=0.0),   # d31w: lit or dark per window
        box('kcount', (x, y - 1.35, TOP + 1.0), (2.0, 0.5, 0.1), WOOD, bevel=0.03),
        box('ksign', (x, y - 1.0, TOP + 3.25), (2.6, 0.16, 0.7), BOARD[2], bevel=0.05), box('ksbar', (x, y - 1.1, TOP + 3.25), (1.9, 0.06, 0.16), BOARD[1], bevel=0.0))
    for i in range(6):
        add(box('awn', (x - 1.25 + i * 0.5, y - 1.5, TOP + 2.3), (0.5, 0.9, 0.08), AWN if i % 2 else AWN2, tiltx=0.35, bevel=0.0))
    for i, (c, sz) in enumerate(((SCOOT[1], (0.9, 0.5, 0.7)), (SCOOT[0], (0.8, 0.45, 0.6)), (BOARD[2], (0.6, 0.35, 0.45)))):
        add(box('case', (x - 1.9, y - 0.8, TOP + 0.35 + sum((0.7, 0.6, 0.45)[:i]) ), sz, c, bevel=0.06))
    add(cyl('spost', (x + 1.9, y - 1.4, TOP), 0.08, 2.8, POST, n=8))
    for i, (c, rz) in enumerate(((BOARD[0], 0.3), (BOARD[1], -0.5), (BOARD[2], 1.2))):
        add(box('arrow', (x + 1.9 + 0.45 * math.cos(rz), y - 1.4 + 0.45 * math.sin(rz), TOP + 2.0 + i * 0.32), (1.0, 0.08, 0.26), c, rz, 0.03))
    spot(x, y, 1.9); collide((x, y, TOP + 1.4), (2.8, 2.2, 2.8))


def d31_prism(name, loops, y, d, m):   # d31L: flat shapes in the x-z plane, front face at y facing -y, d thick
    """loops: list of ('strip', L, R) bands (quad chain between polylines) or ('fan', ctr, pts) star-shaped fills (closed)."""
    bm = bmesh.new()
    def F(vs, out):
        f_ = bm.faces.new(vs); f_.normal_update()
        if f_.normal.dot(Vector(out)) < 0:
            f_.normal_flip()
    def V(p, yy):
        return bm.verts.new((p[0], yy, p[1]))
    for kind, A, B in loops:
        if kind == 'fan':
            A, B = [A], B + B[:1]
        lf, rf, lb, rb = [V(p, y) for p in A], [V(p, y) for p in B], [V(p, y + d) for p in A], [V(p, y + d) for p in B]
        for i in range(len(B) - 1):
            if kind == 'fan':
                F((lf[0], rf[i], rf[i + 1]), (0, -1, 0)); F((lb[0], rb[i], rb[i + 1]), (0, 1, 0))
                F((rf[i], rf[i + 1], rb[i + 1], rb[i]), (B[i][0] - A[0][0], 0, B[i][1] - A[0][1]))
                continue
            F((lf[i], lf[i + 1], rf[i + 1], rf[i]), (0, -1, 0)); F((lb[i], lb[i + 1], rb[i + 1], rb[i]), (0, 1, 0))
            F((lf[i], lf[i + 1], lb[i + 1], lb[i]), (A[i][0] - B[i][0], 0, A[i][1] - B[i][1]))
            F((rf[i], rf[i + 1], rb[i + 1], rb[i]), (B[i][0] - A[i][0], 0, B[i][1] - A[i][1]))
        if kind == 'strip' and A[0] != A[-1]:   # open band: cap both ends
            for j, k in ((0, 1), (-1, -2)):
                F((lf[j], rf[j], rb[j], lb[j]), (A[j][0] - A[k][0], 0, A[j][1] - A[k][1]))
    return obj_from_bm(name, bm, m)


def d31_band(pts, w):   # d31L: centre polyline [(x, z)] -> ('strip', L, R) of width w
    L, R = [], []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]; tx, tz = b[0] - a[0], b[1] - a[1]; n = math.hypot(tx, tz) or 1.0
        nx, nz = -tz / n * w / 2, tx / n * w / 2; L.append((p[0] + nx, p[1] + nz)); R.append((p[0] - nx, p[1] - nz))
    return ('strip', L, R)


def d31_ring(cx, cz, r0, r1, n=40):   # d31L: closed annulus band
    c = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    return ('strip', [(cx + r1 * u, cz + r1 * v) for u, v in c], [(cx + r0 * u, cz + r0 * v) for u, v in c])


def d31_star(cx, cz, r, n=5):   # d31L: five-point star fill
    return ('fan', (cx, cz), [(cx + (r if i % 2 == 0 else r * 0.42) * math.sin(math.pi * i / n), cz + (r if i % 2 == 0 else r * 0.42) * math.cos(math.pi * i / n)) for i in range(2 * n)])


ARCH_G = mat('mcd_arch_glow', '#FFB400', emit=2.0); MCPAN = mat('mcd_panel', '#DA291C')   # d31L: #FFB400 not #FFC72C (page glow washed that pale); page-lit golden arches on a non-glow red panel


def arch_m(x, y, z, s, panel=False):
    """d31L: the golden arches 'M': two tall rounded parabolic arches (one continuous thick stroke each) meeting at a centre foot, extruded."""
    a, h, w = 0.38 * s, 1.25 * s, 0.2 * s
    arches = []
    for cx_ in (x - a, x + a):
        pts = [(cx_ + a * u, z + max(0.0, h * (1 - abs(u) ** 2.4))) for u in [-1 + 2 * i / 24 for i in range(25)]]
        kind, L, R = d31_band(pts, w)
        arches.append((kind, [(p[0], max(p[1], z)) for p in L], [(p[0], max(p[1], z)) for p in R]))   # feet cut flat on the base line
    add(d31_prism('arch_glow', arches, y - 0.04, 0.08, ARCH_G))
    if panel:   # rounded red board behind the M
        add(box('mpanel', (x, y + 0.08, z + 0.62 * s), (4 * a + w + 0.45, 0.08, h + w / 2 + 0.4), MCPAN, bevel=0.14))


def sbux_mark(x, y, zc, R=0.55):
    """d31L: Starbucks round mark, ~1.1 m: green disc, white outer + inner rings, STARBUCKS / COFFEE around the ring with two stars,
    and a simple siren (crown + star, face, flowing hair, two raised split tails). White parts on a 'glow' material so the page lights them."""
    G, Wt = mat('sbux_green', '#00704A'), mat('sbux_white_glow', '#FFFFFF', emit=1.5)
    add(disc('sbux', (x, y, zc), R, G, n=40, wd=0.06))
    yw = y - 0.05   # white relief proud of the green face (disc front at y - 0.03)
    k = R / 0.55
    def P(u, v):
        return (x + u * k, zc + v * k)
    parts = [d31_ring(x, zc, 0.52 * k, 0.55 * k), d31_ring(x, zc, 0.33 * k, 0.355 * k), d31_star(*P(-0.435, 0), 0.04 * k), d31_star(*P(0.435, 0), 0.04 * k),
             ('fan', P(0, 0.02), [P(0.085 * math.cos(math.pi * i / 10), 0.02 + 0.085 * math.sin(math.pi * i / 10)) for i in range(20)]),   # face
             d31_band([P(-0.1, 0.115), P(0.1, 0.115)], 0.045 * k), d31_star(*P(0, 0.19), 0.055 * k)]   # crown band + star
    for sd in (-1, 1):
        parts += [d31_band([P(sd * 0.09, 0.1), P(sd * 0.15, 0.03), P(sd * 0.16, -0.06), P(sd * 0.12, -0.16)], 0.05 * k),   # flowing hair
                  d31_band([P(sd * 0.05, -0.24), P(sd * 0.15, -0.22), P(sd * 0.22, -0.13), P(sd * 0.25, -0.02), P(sd * 0.25, 0.06)], 0.045 * k),   # raised tail
                  ('fan', P(sd * 0.25, 0.1), [P(sd * 0.21, 0.06), P(sd * 0.2, 0.17), P(sd * 0.25, 0.12), P(sd * 0.3, 0.17), P(sd * 0.29, 0.06)])]   # split fin
    add(d31_prism('smark_glow', parts, yw, 0.025, Wt))
    for word, mid, step, up in (('STARBUCKS', 0.0, 0.27, 1), ('COFFEE', math.pi, 0.3, -1)):   # letters on the ring, tops outward on top, upright reading on the bottom
        for i, ch in enumerate(word):
            t = (i - (len(word) - 1) / 2) * step; th = mid + t * up
            o = text3d('smark_glow', ch, FONT_LAT, (0, 0, 0), 0.155 * k, Wt, ext=0.012)
            o.data.transform(Matrix.Translation((x + 0.435 * k * math.sin(th), yw + 0.012, zc + 0.435 * k * math.cos(th))) @ Matrix.Rotation(t * up, 4, 'Y'))
            add(o)


MH_WALL = mat('mh_mint', '#BFE3D0'); MH_WOOD = mat('mh_shutter', '#7A4E2E'); MH_LANT = mat('mh_lantern_glow', '#E0301E', emit=1.2)   # d31h
MH_SIGN = mat('mh_sign', '#C8102E'); MH_GOLD = mat('mh_sign_glow', '#FFD54A', emit=1.2); MH_TILE = mat('mh_roof_tile', '#B65A3C'); MH_TANK = mat('mh_tank', '#C9CDD2')   # d31v: high-contrast red board, bright gold letters


def minh_hien(x, y):   # d31h: Minh Hien's home, a Hanoi 'nha ong' tube house, mint + white trim, shop floor, balcony, shutters, lanterns   # d31f: 2 storeys, 4.2 x 4.6
    W, D, H = 4.2, 4.6, 5.6; f = y - D / 2; Z = lambda dz: TOP + dz; zb = 3.0
    p = [box('mh_plinth', (x, y, Z(0.12)), (W + 0.12, D + 0.12, 0.24), STONE2, bevel=0.02), box('mh_wall', (x, y, Z(H / 2)), (W, D, H), MH_WALL, bevel=0.03),
         box('mh_corn', (x, y, Z(H)), (W + 0.14, D + 0.14, 0.16), WHITE_P, bevel=0.02), box('mh_band', (x, y, Z(zb)), (W + 0.08, D + 0.08, 0.14), WHITE_P, bevel=0.0)]
    p += [box('mh_pil', (x + sx * (W / 2 - 0.09), f - 0.03, Z(H / 2)), (0.18, 0.1, H), WHITE_P, bevel=0.0) for sx in (-1, 1)]
    p += [box('mh_para', (x, f + 0.08, Z(H + 0.4)), (W + 0.04, 0.16, 0.8), MH_WALL, bevel=0.0), box('mh_pcap', (x, f + 0.08, Z(H + 0.84)), (W + 0.14, 0.24, 0.08), WHITE_P, bevel=0.0),
          box('mh_crest', (x, f + 0.08, Z(H + 1.05)), (1.4, 0.16, 0.35), MH_WALL, bevel=0.03), box('mh_ccap', (x, f + 0.08, Z(H + 1.25)), (1.5, 0.22, 0.06), WHITE_P, bevel=0.0),
          box('mh_para', (x, y + D / 2 - 0.06, Z(H + 0.22)), (W, 0.12, 0.45), WHITE_P, bevel=0.0)]
    p += [box('mh_para', (x + sx * (W / 2 - 0.06), y, Z(H + 0.22)), (0.12, D, 0.45), WHITE_P, bevel=0.0) for sx in (-1, 1)]
    p += [box('mh_hut', (x + 0.9, y + 1.2, Z(H + 0.6)), (1.2, 1.6, 1.2), MH_WALL, bevel=0.02), box('mh_roof', (x + 0.9, y + 1.2, Z(H + 1.28)), (1.4, 1.9, 0.08), MH_TILE, tiltx=0.22, bevel=0.0),
          cyl('mh_tank', (x - 1.2, y + 1.5, Z(H)), 0.35, 0.8, MH_TANK, n=10)]
    p += [box('win_glow', (x, f - 0.01, Z(1.3)), (W - 0.5, 0.06, 2.1), WIN, bevel=0.0), box('mh_lintel', (x, f - 0.05, Z(2.42)), (W - 0.3, 0.1, 0.12), WHITE_P, bevel=0.0)]
    for sx in (-1, 1):
        cx_ = x + sx * (W / 2 - 0.5)
        p += [box('mh_door', (cx_, f - 0.06, Z(1.3)), (0.48, 0.05, 2.1), MH_WOOD, bevel=0.0)] + [box('mh_louv', (cx_, f - 0.09, Z(0.4 + 0.24 * i)), (0.42, 0.03, 0.05), WHITE_P, bevel=0.0) for i in range(8)]
    p += [box('mh_sign', (x, f - 0.6, Z(2.72)), (3.6, 0.06, 0.7), MH_SIGN, bevel=0.0)]   # d31v: flat on the balcony fascia (front plane) above the shop opening, nothing in front
    sc_ = (x, f - 0.645, Z(2.72)); st = text3d('mh_sign_glow', 'NHÀ MINH HIỀN', FONT_LAT, sc_, 0.42, MH_GOLD, ext=0.012)   # d31v: letters proud of the board face (f - 0.63)
    tw = st.dimensions.x; kk = min(1.0, 3.35 / tw) if tw > 0 else 1.0
    if kk < 1.0: st.data.transform(Matrix.Translation(sc_) @ Matrix.Diagonal((kk, 1.0, kk, 1.0)) @ Matrix.Translation((-sc_[0], -sc_[1], -sc_[2])))
    log('mh sign text w', round(tw, 2), 'fit', round(kk, 2)); add(*p, st)
    for sx in (-1, 1):
        lx = x + sx * 1.95   # d31v: lanterns outside the wider board
        add(box('mh_cord', (lx, f - 0.35, Z(2.85)), (0.02, 0.02, 0.3), POST, bevel=0.0), cyl('mh_lcap', (lx, f - 0.35, Z(2.66)), 0.07, 0.05, ACC_GOLD, n=8),
            ball('mh_lantern_glow', (lx, f - 0.35, Z(2.5)), 0.16, MH_LANT, sub=2, sq=1.25), cyl('mh_lcap', (lx, f - 0.35, Z(2.28)), 0.06, 0.05, ACC_GOLD, n=8))
    b = [box('mh_balc', (x, f - 0.28, Z(zb)), (W - 0.04, 0.56, 0.12), WHITE_P, bevel=0.01), box('mh_rail', (x, f - 0.53, Z(zb + 0.95)), (W - 0.1, 0.05, 0.05), H_RAIL, bevel=0.0)]
    b += [box('mh_rail', (x + sx * (W / 2 - 0.07), f - 0.28, Z(zb + 0.95)), (0.05, 0.5, 0.05), H_RAIL, bevel=0.0) for sx in (-1, 1)]
    b += [box('mh_bal', (x - W / 2 + 0.1 + k * (W - 0.2) / 14, f - 0.53, Z(zb + 0.5)), (0.03, 0.03, 0.85), H_RAIL, bevel=0.0) for k in range(15)]
    for sx in (-1, 1):
        px = x + sx * (W / 2 - 0.35)
        b += [cyl('mh_pot', (px, f - 0.28, Z(zb + 0.06)), 0.13, 0.26, POT, n=8, r2=0.16), ball('mh_leaf', (px, f - 0.28, Z(zb + 0.45)), 0.21, LEAF[(sx + 1) // 2], sub=1),
              box('mh_shut', (x + sx * 1.25, f - 0.06, Z(zb + 1.15)), (0.48, 0.05, 1.75), MH_WOOD, bevel=0.0)]
        b += [box('mh_louv', (x + sx * 1.25, f - 0.09, Z(zb + 0.45 + 0.25 * j)), (0.42, 0.03, 0.05), WHITE_P, bevel=0.0) for j in range(6)]
    add(*b); window(x, f, Z(zb + 1.15), 1.5, 1.7, 'S')
    VN_R, VN_Y = mat('vn_flag_red', '#DA251D'), mat('vn_flag_star', '#FFFF00')   # d31v: Vietnam flag on the front-left parapet corner, flies over the roof
    bx, by, bz = x - W / 2 + 0.15, f + 0.08, Z(H + 0.88); tz = bz + 3.0; fy = by - 0.04
    fl = [cyl('vn_pole', (bx, by, bz), 0.035, 3.0, WHITE_P, n=8), ball('vn_finial', (bx, by, tz + 0.04), 0.06, ACC_GOLD, sub=1),
          box('vn_flag', (bx + 0.64, fy, tz - 0.47), (1.2, 0.02, 0.8), VN_R, bevel=0.0),
          d31_prism('vn_star', [d31_star(bx + 0.64, tz - 0.47, 0.27)], fy - 0.012, 0.006, VN_Y)]
    lean = Matrix.Translation((bx, by, bz)) @ Matrix.Rotation(-0.1, 4, 'Y') @ Matrix.Translation((-bx, -by, -bz))   # lean out over the side
    for o in fl: o.data.transform(lean)
    add(*fl)
    window(x + W / 2, y + 0.6, Z(zb + 1.15), 0.7, 0.9, 'E')
    spot(x, y, max(W, D) / 2 * 0.95); collide((x, y, TOP + H / 2), (W, D, H))
    S['marks']['minh_hien'] = [x, y, W, D, round(H + 1.3, 2), TOP, (x, f - 0.6)]
    log('minh_hien house', round(x, 1), round(y, 1), 'front y', round(f, 2))


def mcd_shop(x, y):
    """McDonald's as a clean chunky toy shop: red body, deep-set glass front, dark mansard + yellow fascia, golden M on the fascia and a tall pylon."""
    W, D, H = 8.4, 6.0, 6.0   # d31f: 3.8 -> 6.0, upper floor with windows
    add(box('mb', (x, y, TOP + H / 2), (W, D, H), MCRED, bevel=0.1), box('mbase', (x, y, TOP + 0.2), (W + 0.12, D + 0.12, 0.4), STONE2, bevel=0.04))
    f = y - D / 2
    for wx in (-2.6, 2.6):   # deep-set shop windows
        add(box('mwf', (x + wx, f - 0.12, TOP + 1.9), (2.6, 0.3, 2.0), WHITE_P, bevel=0.05), box('win_glow', (x + wx, f - 0.14, TOP + 1.9), (2.2, 0.3, 1.6), WINP(), bevel=0.0),   # d31w: lit or dark per window
            box('mmul', (x + wx, f - 0.3, TOP + 1.9), (0.08, 0.06, 1.6), WHITE_P, bevel=0.0))
    add(box('mdf', (x, f - 0.12, TOP + 1.4), (1.8, 0.3, 2.7), WHITE_P, bevel=0.05), box('win_glow', (x, f - 0.14, TOP + 1.35), (1.4, 0.3, 2.4), WIN, bevel=0.0))
    for i in range(7):   # red/white striped awning over the windows
        add(box('mawn', (x - 1.5 + i * 0.5, f - 0.55, TOP + 3.05), (0.5, 1.0, 0.08), MCRED if i % 2 else AWN2, tiltx=0.32, bevel=0.0))
    add(box('mfascia', (x, y, TOP + H + 0.25), (W + 0.4, D + 0.4, 0.5), MCYEL, bevel=0.08),
        frustum('mansard', (x, y, TOP + H + 0.5), (W + 0.3, D + 0.3), (W - 1.0, D - 1.0), 0.9, MCRED2),   # d31f: 1.3 -> 0.9, pylon stays tallest
        box('mroof', (x, y, TOP + H + 1.46), (W - 0.9, D - 0.9, 0.12), GREY, bevel=0.03), box('mac', (x + 1.8, y + 0.8, TOP + H + 1.8), (1.4, 1.0, 0.6), WHITE_P, bevel=0.06))
    MBR = mat('mc_brown', '#5A3424')
    add(box('mtrim', (x, y, TOP + H - 0.12), (W + 0.24, D + 0.24, 0.24), MBR, bevel=0.02), box('mbelt', (x, y, TOP + 3.45), (W + 0.12, D + 0.12, 0.12), MCYEL, bevel=0.0))   # d31f
    for wx in (-3.5, -2.2, 2.2, 3.5):   # d31f: upper floor, 2 each side of the M board (x +-1.2)
        fwin(x + wx, f, TOP + 4.6, 0.8, 1.3, 'S', MBR, MCYEL)
    arch_m(x, f - 0.32, TOP + 3.7, 1.1, panel=True)   # d31L   # d31f: stays on the upper wall centre
    px, py = x - W / 2 + 0.4, y - D / 2 - 0.9   # d31f: west front corner (east is the Nike path)   # pylon sign, the tallest thing on the island
    add(box('pyl', (px, py, TOP + 4.0), (0.4, 0.4, 8.0), MCRED, bevel=0.05), box('pylb', (px, py, TOP + 8.4), (2.6, 0.5, 1.8), MCRED, bevel=0.1))   # d31f: +1 m
    arch_m(px, py - 0.3, TOP + 7.75, 1.1)   # d31L: fits the 2.6 x 1.8 red pylon board
    for tx, ty, c in ((-3.6, -3.4, MCRED), (-1.4, -3.4, MCYEL)):   # d31r: on the road median slabs (TOP + 0.1)   # d31b: in the open loop square (were in front of the shop, on the y -0.6 strip)   # outdoor tables with umbrellas
        add(cyl('mt', (tx, ty, 0.1 + TOP), 0.08, 0.75, POST, 8), cyl('mtt', (tx, ty, 0.1 + TOP + 0.75), 0.55, 0.06, WHITE_P, 14), cyl('mpole', (tx, ty, 0.1 + TOP + 0.8), 0.04, 1.4, POST, 6),
            cyl('mumb', (tx, ty, 0.1 + TOP + 2.0), 1.1, 0.5, c, 10, r2=0.05))
        spot(tx, ty, 0.9)
    spot(x, y, max(W, D) / 2 * 0.95); collide((x, y, TOP + H / 2), (W, D, H)); collide((px, py, TOP + 4.0), (0.4, 0.4, 8.0))
    S['marks']['mcdonalds'] = [x, y, W + 0.4, D + 0.4, 9.3, TOP]   # d31f


# ---------------------------------------------------------------- level changes
def terrace(x0, y0, x1, y1, h, step_x, step_w=3.2):
    """Raised cut-stone terrace (s1, his stone): block faces one swatch darker than the light cap, block steps with cheek walls, posts + 3 rails."""
    zc = TOP + h / 2; tr = random.Random(int(x0 * 100 + y0))
    add(box('tcore', ((x0 + x1) / 2, (y0 + y1) / 2, zc), (x1 - x0, y1 - y0, h), S_SIDE, bevel=0.05))
    for i, xx in enumerate(np.arange(x0 + 0.72, x1 - 0.3, 1.45)):   # cut-stone blocks on the visible south face, two courses, running bond
        for c_ in range(2):
            xb = xx + 0.72 * c_
            if xb > x1 - 0.5:
                continue
            u = tr.random()
            add(box2('tblk', (xb, y0 - 0.04, TOP + h * (0.25 + 0.5 * c_)), (1.36, 0.1, h / 2 - 0.08), S_LOW if c_ == 0 and u < 0.5 else S_SIDE if u < 0.7 else S_ALT, S_ALT, bevel=0.03))
    add(box2('tcap', ((x0 + x1) / 2, (y0 + y1) / 2, TOP + h + 0.05), (x1 - x0 + 0.24, y1 - y0 + 0.24, 0.1), S_SIDE, S_TOP, bevel=0.04),
        box('tpave', ((x0 + x1) / 2, (y0 + y1) / 2, TOP + h + 0.11), (x1 - x0 - 0.6, y1 - y0 - 0.6, 0.02), S_TOP, bevel=0.0))
    n = max(2, round(h / 0.26)); sh = h / n; dp = 0.6   # his flight: riser ~0.26, deep treads, same width all the way (no widening)
    for i in range(n):   # treads = side swatch, landing (cap) = light top, so the steps read against the terrace by colour + light
        add(box2('step', (step_x, y0 - (n - i) * dp + dp / 2, TOP + sh * (i + 1) / 2), (step_w, dp + 0.02, sh * (i + 1)), S_SIDE, S_SIDE, bevel=0.02))
    for sx_ in (-1, 1):   # cheek walls: stepped side blocks, light tops
        for i in range(n):
            add(box2('cheek', (step_x + sx_ * (step_w / 2 + 0.16), y0 - (n - i) * dp + dp / 2, TOP + (sh * (i + 1) + 0.12) / 2), (0.32, dp + 0.02, sh * (i + 1) + 0.12), S_SIDE, S_TOP, bevel=0.02))
    zt = TOP + h + 0.1
    gap = (step_x - step_w / 2 - 0.32, step_x + step_w / 2 + 0.32)
    rails = [((x0 + 0.1, y0 + 0.1), (gap[0], y0 + 0.1)), ((gap[1], y0 + 0.1), (x1 - 0.1, y0 + 0.1)),
             ((x0 + 0.1, y0 + 0.1), (x0 + 0.1, y1 - 0.1)), ((x1 - 0.1, y0 + 0.1), (x1 - 0.1, y1 - 0.1))]
    for a, b in rails:   # his rail: octagonal posts ~4 m apart with domed caps, base rail (dark), mid rail, top rail
        L = math.dist(a, b); rz = math.atan2(b[1] - a[1], b[0] - a[0]); k = max(1, round(L / 4.0)); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        for i in range(k + 1):
            t = i / k; px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            add(cyl('bpost', (px, py, zt + 0.12), 0.1, 0.68, S_SIDE, n=8), ball('bknob', (px, py, zt + 0.84), 0.09, S_TOP, sub=1))
        add(box2('bbase', (mx, my, zt + 0.06), (L, 0.25, 0.12), S_LOW, S_SIDE, rz=rz, bevel=0.02),
            box2('bmid', (mx, my, zt + 0.38), (L, 0.08, 0.06), S_SIDE, S_TOP, rz=rz, bevel=0.015),
            box2('brail', (mx, my, zt + 0.66), (L, 0.12, 0.08), S_SIDE, S_TOP, rz=rz, bevel=0.02))
        collide((mx, my, zt + 0.4), (L, 0.3, 0.8), rz)
    S['walk'].append({'kind': 'terrace', 'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'z': zt})
    S['ramps'].append({'kind': 'steps', 'x0': step_x - step_w / 2, 'x1': step_x + step_w / 2, 'y0': y0 - n * dp, 'y1': y0, 'z0': TOP, 'z1': zt, 'up': '+y'})
    spot((x0 + x1) / 2, (y0 + y1) / 2, 0.0)
    S['fill_block'] = S.get('fill_block', []) + [(x0 - 0.3, y0 - n * dp - 0.3, x1 + 0.3, y1 + 0.3)]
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
def place(key, x, y, ext, cap, zs, z=TOP, rz=0.0):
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
    o.data.transform(Matrix.Translation((x, y, z - 0.04)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((s, s, s * zs, 1)) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    sz = Vector(((hi.x - lo.x) * s, (hi.y - lo.y) * s, (hi.z - lo.z) * s * zs))
    if abs(math.sin(rz)) > 0.7:   # l1: quarter turn swaps the footprint (collider + mark stay axis-aligned)
        sz = Vector((sz.y, sz.x, sz.z))
    log('place', key, 'tris %d -> %d' % (tris, sum(len(p.vertices) - 2 for p in o.data.polygons)), 'size %.1f x %.1f x %.1f' % tuple(sz))
    add(o); spot(x, y, max(sz.x, sz.y) / 2 * 0.95)
    collide((x, y, z + sz.z / 2), (sz.x * 0.92, sz.y * 0.92, sz.z))
    S['marks'][key] = [x, y, sz.x, sz.y, sz.z, z]


# ---------------------------------------------------------------- island shell: paving (holes cut), stone courses, kerb (gaps at bridges/piers), path strips
SW = 0.9   # d31p: walkway half width (1.8 m street like his)
STRIPM = [mat('street', '#CFC6B8'), mat('street_d', '#C4BBAD'), mat('street_l', '#D8D0C3')]; KERBM = mat('street_kerb', '#E6DED2')   # d31r: his pale warm-grey sidewalk stone (user disliked the brown)


def _nrm(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1.0
    return (-dy / l, dx / l)


def strip_pls():   # d31p: S['paths'] clipped to the paving (strip ends meet the rim / bridge landings), no zero-length segments
    out = []
    for pl in S['paths']:
        q = []
        for x, y in pl:
            p_ = (max(-HX + 0.45, min(HX - 0.45, x)), max(-HY + 0.45, min(HY - 0.45, y)))
            if not q or math.dist(q[-1], p_) > 0.05: q.append(p_)
        if len(q) > 1: out.append(q)
    return out


def offset_pl(pl, d):   # mitred offset polyline (left of travel for d > 0)
    out = []
    for i, p in enumerate(pl):
        ns = ([_nrm(pl[i - 1], p)] if i else []) + ([_nrm(p, pl[i + 1])] if i < len(pl) - 1 else [])
        nx, ny = sum(n[0] for n in ns), sum(n[1] for n in ns); l = math.hypot(nx, ny) or 1.0; nx, ny = nx / l, ny / l
        k = d / max(0.5, nx * ns[0][0] + ny * ns[0][1]); out.append((p[0] + nx * k, p[1] + ny * k))
    return out


def on_strip(x, y, m=0.0):
    return any(seg_dist((x, y), a, b) < SW + m for pl in strip_pls() for a, b in zip(pl, pl[1:]))


def path_strip(iid):   # d31p: one clear paved walkway along every S['paths'] polyline: own darker slabs, a thin light kerb each side
    bm = bmesh.new(); tr = random.Random(7 + len(iid)); n_ = 0; kb = []
    hole = lambda x, y: any(a < x < b and e < y < f for a, e, b, f in S['holes'])
    pls = strip_pls(); segs = [(a, b) for pl in pls for a, b in zip(pl, pl[1:])]
    for k, pl in enumerate(pls):
        Lp, Rp = offset_pl(pl, SW), offset_pl(pl, -SW); z = TOP + (0.05 if k == 0 else 0.046)   # branches sit 4 mm under the main run (no z-fight at the joins)
        for i in range(len(pl) - 1):
            l = math.dist(pl[i], pl[i + 1]); n = max(1, round(l / 1.25)); g = 0.025 / l
            lerp = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            for j in range(n):
                t0, t1 = j / n + (g if j else 0), (j + 1) / n - (g if j < n - 1 else 0)
                q4 = [lerp(Rp[i], Rp[i + 1], t0), lerp(Rp[i], Rp[i + 1], t1), lerp(Lp[i], Lp[i + 1], t1), lerp(Lp[i], Lp[i + 1], t0)]
                cx_, cy_ = sum(p[0] for p in q4) / 4, sum(p[1] for p in q4) / 4
                if hole(cx_, cy_): continue
                t = [bm.verts.new((px, py, z)) for px, py in q4]; b_ = [bm.verts.new((px, py, TOP - 0.04)) for px, py in q4]
                bm.faces.new(t).material_index = tr.choices((0, 1, 2), (70, 18, 12))[0]
                for e in range(4):
                    bm.faces.new([t[e], b_[e], b_[(e + 1) % 4], t[(e + 1) % 4]]).material_index = 0
                n_ += 1
        for side in (SW + 0.06, -SW - 0.06):   # kerb line: 1 m pieces, broken where another run joins
            op = offset_pl(pl, side)
            for a, b in zip(op, op[1:]):
                l = math.dist(a, b); n = max(1, round(l / 1.0)); ang = math.atan2(b[1] - a[1], b[0] - a[0])
                for j in range(n):
                    mx, my = a[0] + (b[0] - a[0]) * (j + 0.5) / n, a[1] + (b[1] - a[1]) * (j + 0.5) / n
                    if any(seg_dist((mx, my), p_, q_) < SW for p_, q_ in segs) or hole(mx, my) or not inside_rr(mx, my, HX - 0.5, HY - 0.5, RC - 0.5): continue
                    kb.append(box('kerb', (mx, my, TOP + 0.035), (l / n - 0.03, 0.11, 0.08), KERBM, rz=ang, bevel=0.0))
    g = obj_from_bm('street', bm)
    for m in STRIPM: g.data.materials.append(m)
    add(g, *kb); log(iid, 'street slabs', n_, 'kerbs', len(kb), 'tris', tris(g) + 12 * len(kb))


def obb_d(p, c):   # distance from point p to a collider footprint (local coords, rotated box)
    dx, dy = p[0] - c[0], p[1] - c[1]; co, si = math.cos(-c[6]), math.sin(-c[6])
    lx, ly = dx * co - dy * si, dx * si + dy * co
    return math.hypot(max(abs(lx) - c[3], 0.0), max(abs(ly) - c[4], 0.0))


BLDG = ('kit_shop', 'mcd_shop', 'place')   # d31b: door spurs end at these; their footprint box is tested (bounding-circle spot skipped)


def path_check(iid):   # d31p: nothing may stand on the strip (+0.3 m): colliders (below head height) + spots; taxis = their own box
    pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for pl in strip_pls() for a, b in zip(pl, pl[1:]) for t in np.linspace(0, 1, max(2, int(math.dist(a, b) / 0.2)))]
    bad = []
    for c, by in zip(S['col'], S.get('col_by', [])):
        if c[2] - c[5] < 2.2 and min(obb_d(p, c) for p in pts) < (0.05 if by in BLDG and min(c[3], c[4]) > 1.5 else SW + 0.3): bad.append(('col', by, round(c[0], 1), round(c[1], 1)))
    tx = S.get('tx_sp', [])
    for (x, y, r), by in zip(S['spots'], S.get('spot_by', [])):
        if (x, y, r) not in tx and not (by in BLDG and r > 2.0) and min(math.hypot(x - p[0], y - p[1]) for p in pts) - r < SW + 0.3: bad.append(('spot', by, round(x, 1), round(y, 1), round(r, 2)))
    for o, x, y, rz, _ in S.get('taxis', []):
        c = [x, y, 0, 0.9 * TK, 0.41 * TK, 0, rz]
        if min(obb_d(p, c) for p in pts) < SW + 0.3: bad.append(('taxi', o.name, round(x, 1), round(y, 1)))
    for b in bad: log('path blocked', iid, *b)
    log('path clear', iid, len(bad))


def tile(bm, x0, y0, x1, y1, z, mi, zb=TOP - 0.04):   # d31t: plain box like his (vertical sides, no chamfer), same 8 v / 10 t
    t = [bm.verts.new(v) for v in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]
    b = [bm.verts.new((x, y, zb)) for x, y, _ in (v.co for v in t)]
    bm.faces.new(t).material_index = mi
    for k in range(4):
        bm.faces.new([t[k], b[k], b[(k + 1) % 4], t[(k + 1) % 4]]).material_index = mi


def shell(iid):
    bm = bmesh.new(); T_, G_ = 1.05, 0.0445   # d31t: his 0.089 m joint   # t6b: ours read 1.2x his slab on the t6 phone crop   # t4: measured his slab ~1.4x our 0.85 m on the t3b phone crop, hero-height corrected -> 1.25 m   # t3b: 0.85 m grid, 3 cm grooves (0.6 read 0.7x his, grooves too busy) (his slab ~ hero shoulder width; 1.2 m read 2x his); was his ~0.9-1.2 m slabs in 1x1/2x1/1x2/2x2 mixes, 6 cm grooves (was 1.4 m flat quads, 6 cm printed lines); paths = 0.55 m setts
    tr = random.Random(sum(map(ord, iid)))   # own stream: the global rnd would move every prop placed after the shell
    hole = lambda cx_, cy_: any(a - 0.05 < cx_ < b + 0.05 and e - 0.05 < cy_ < f + 0.05 for a, e, b, f in S['holes'])
    onpath = lambda x, y: iid != 'studio' and any(seg_dist((x, y), a, b) < 1.0 for pl in S['paths'] for a, b in zip(pl, pl[1:]))
    n_ = 0   # d31t: rows replace the cell grid

    def put(x0_, y0_, x1_, y1_, path):
        nonlocal n_
        cs = [(max(-HX + 0.5, min(HX - 0.5, a)), max(-HY + 0.5, min(HY - 0.5, b))) for a, b in ((x0_ + G_, y0_ + G_), (x1_ - G_, y1_ - G_))]
        (ax_, ay_), (bx_, by_) = cs
        if bx_ - ax_ < 0.22 or by_ - ay_ < 0.22 or not all(inside_rr(a, b, HX - 0.5, HY - 0.5, RC - 0.5) for a in (ax_, bx_) for b in (ay_, by_)) or any(hole(a, b) for a, b in (((ax_ + bx_) / 2, (ay_ + by_) / 2), (ax_ + 0.1, ay_ + 0.1), (bx_ - 0.1, ay_ + 0.1), (ax_ + 0.1, by_ - 0.1), (bx_ - 0.1, by_ - 0.1))):
            if x1_ - x0_ > 1.2:   # d31t: long slab hit a hole/corner: try both halves
                m_ = (x0_ + x1_) / 2; put(x0_, y0_, m_, y1_, path); put(m_, y0_, x1_, y1_, path)
            return
        if all(on_strip(a, b, -0.05) for a, b in ((ax_, ay_), (bx_, ay_), (ax_, by_), (bx_, by_))): return   # d31p: hidden under the street slabs
        if S.get('road') and (in_sw((ax_ + bx_) / 2, (ay_ + by_) / 2) or any(on_road(a, b, 0.15) for a, b in ((ax_, ay_), (bx_, ay_), (ax_, by_), (bx_, by_)))): return   # d31r: the street block has its own slabs
        mi_ = (len(PAVE) + tr.randrange(len(PATHV))) if path else 3 + (lambda u: 0 if u < 0.58 else 1 if u < 0.91 else 2)(tr.random())   # d31t: his 58/33/9
        tile(bm, ax_, ay_, bx_, by_, TOP + tr.choices((0.0, 0.02, 0.04), (74, 16, 10))[0], mi_); n_ += 1   # d31t: his 3 top levels   # q5: plaza bevel 0.03 -> 0.02 (softer joints)
    ROWD = (0.57, 0.34, 0.48, 0.37, 0.52, 0.48, 0.46, 0.48, 0.36, 0.44, 0.48, 0.35, 0.52, 0.33)   # d31t: his row depths (m, his), 0.19 dropped
    SC = 2.4   # d31t: his->ours is 2.062 (hero 1.443 -> 2.975); 2.4 (his NY slabs read ~1.2x Seoul) because studio glb stayed over 1 MB at 2.062 (330 slabs, splits near holes)
    y = -HY + 0.5
    while y < HY - 0.5:   # d31t: courses along x, random lengths, staggered joints (was a 1.05 m grid with 2x1/1x2 merges)
        d = tr.choice(ROWD) * SC; x = -HX + 0.5 - tr.uniform(0, 1.88)
        while x < HX - 0.5:
            L = tr.uniform(0.55 if iid == 'studio' else 0.40, 0.91) * SC   # d31t: studio glb was 1,001,200 B with 0.40: fewer, longer slabs keep it under 1 MB
            put(x, y, x + L, min(y + d, HY - 0.5), onpath(x + L / 2, y + d / 2)); x += L
        y += d
    log(iid, 'tiles', n_)
    g = obj_from_bm('ground', bm)
    for m in PAVE + PATHV:
        g.data.materials.append(m)
    log(iid, 'paving tris', tris(g))
    add(g)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, TOP - 0.04)) for x, y in rrect(HX - 0.4, HY - 0.4, RC - 0.4)])
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, -(TOP + 0.75)), verts=[g_ for g_ in r['geom'] if isinstance(g_, bmesh.types.BMVert)])
    add(obj_from_bm('core', bm, JOINT_DK))   # d31t: core + joints plane at TOP-0.04 (was -0.07)
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, TOP - 0.04)) for x, y in rrect(HX - 0.4, HY - 0.4, RC - 0.4)])
    add(obj_from_bm('joints', bm, JOINT))   # the extruded core has no top cap: without this the joints show the water
    # s1: his rim = 3 running-bond body courses of separate chamfered blocks (per-block swatch, darkest at the bottom, moss on the middle one) + a cap course; every top one swatch lighter than its face
    # q4: his rim = fine thin courses: 5 body courses (0.33 m, was 3 x 0.55) of 1.05 m blocks (was 1.45). Each block is a front slab with a chamfer ring
    # (10 tris, was a 44-tri box) on a recessed dark backing wall + one stone ledge ring: same outer face, height and footprint as the old boxes.
    zb, zc = -0.7, TOP - 0.06; NC = 5; hc = (zc - zb) / NC; FR = 0.45   # FR: block front, out from the block line
    sw = [S_LOW, S_SIDE, S_ALT]; bm = bmesh.new()
    for course in range(NC):
        z0 = zb + course * hc
        pts, d = along(rrect(HX - 0.05, HY - 0.05, RC), 1.05)
        for (x, y), a in pts:
            sh_ = d * (0.25 + 0.3 * (course % 2))
            ta, nx_, ny_ = (math.cos(a), math.sin(a)), math.sin(a), -math.cos(a)   # rrect runs CCW: (sin, -cos) points outward
            sx = x + ta[0] * sh_; sy = y + ta[1] * sh_
            u = tr.random()
            mi_ = 0 if course == 0 and u < 0.3 else (1 if u < 0.55 else 2 if u < 0.92 else 0)
            hl, hh, zm = (d - 0.07) / 2, (hc - 0.06) / 2, z0 + hc / 2
            ring = lambda c, o: [bm.verts.new((sx + nx_ * o + ta[0] * uu, sy + ny_ * o + ta[1] * uu, zm + vv)) for uu, vv in ((-hl + c, -hh + c), (hl - c, -hh + c), (hl - c, hh - c), (-hl + c, hh - c))]
            R = [ring(0.035, FR), ring(0.0, FR - 0.05)]
            bm.faces.new(R[0]).material_index = mi_
            for k in range(4):
                bm.faces.new([R[0][k], R[1][k], R[1][(k + 1) % 4], R[0][(k + 1) % 4]]).material_index = mi_
            if course == 2 and tr.random() < 0.1:
                add(box('moss', (sx + ta[0] * tr.uniform(-0.25, 0.25), sy + ta[1] * tr.uniform(-0.25, 0.25), z0 + hc * 0.4), (tr.uniform(0.3, 0.5), 0.93, tr.uniform(0.07, 0.12)), MOSS, rz=a, bevel=0.02))
    o = obj_from_bm('rim', bm)
    for m in sw:
        o.data.materials.append(m)
    add(o)
    E = FR - 0.04   # backing wall 4 cm behind the block faces (dark recessed joints)
    out_ = rrect(HX - 0.05 + E, HY - 0.05 + E, RC + E); in_ = rrect(HX - 0.4, HY - 0.4, RC - 0.4); n = len(out_)
    bm = bmesh.new(); ob = [bm.verts.new((x, y, zb)) for x, y in out_]; ot = [bm.verts.new((x, y, zc)) for x, y in out_]
    for k in range(n):
        bm.faces.new([ob[k], ob[(k + 1) % n], ot[(k + 1) % n], ot[k]])
    add(obj_from_bm('rim_back', bm, JOINT_DK))
    bm = bmesh.new()
    for zz, flip in ((zc, False), (zb, True)):   # ledge on top (seen between the kerb and the block faces) + underside ring
        vo = [bm.verts.new((x, y, zz)) for x, y in out_]; vi = [bm.verts.new((x, y, zz)) for x, y in in_]
        for k in range(n):
            q = [vi[k], vo[k], vo[(k + 1) % n], vi[(k + 1) % n]]
            bm.faces.new(q[::-1] if flip else q)
    add(obj_from_bm('rim_ledge', bm, S_ALT))
    pts, d = along(rrect(HX - 0.22, HY - 0.22, RC - 0.2), 1.25)
    for (x, y), a in pts:
        if any(math.hypot(x - gx, y - gy) < gr for gx, gy, gr in S['skip_kerb']):
            continue
        add(box2('kerb', (x, y, TOP + 0.105), (d - 0.07, 0.62, 0.21), S_SIDE, S_TOP if tr.random() < 0.85 else S_ALT, rz=a, bevel=0.035))   # q4: cap 0.26 -> 0.21 tall (his 0.10 x 2.06), same top
        add(box('kshadow', (x, y, TOP - 0.03), (d, 0.66, 0.06), JOINT_DK, rz=a, bevel=0.0))   # dark line under the cap (his ledge reads vc 0.22)
    # tiles: the walking loop is now laid as 0.55 m setts in the path stone inside the paving (was a flat 2 cm strip on top)
    S['walk'].insert(0, {'kind': 'island', 'hx': HX - 0.9, 'hy': HY - 0.9, 'r': RC, 'z': TOP})


def grassbed(x, y):
    """Small raised grass bed with tall tufts and a few marigolds: fills open paving the way the reference's lawns do."""
    add(box('gbed_e', (x, y, TOP + 0.09), (1.7, 1.7, 0.18), EDGE, bevel=0.05), box('gbed', (x, y, TOP + 0.2), (1.5, 1.5, 0.08), G1, bevel=0.03))
    for ox, oy in ((-0.45, -0.45), (0.45, -0.4), (0.0, 0.1), (-0.4, 0.45), (0.45, 0.45)):
        tuft(x + ox, y + oy, TOP + 0.24, rnd.uniform(0.9, 1.3))
    add(ball('fl', (x + 0.15, y - 0.5, TOP + 0.32), 0.16, MARI, sub=1), ball('fl', (x - 0.5, y + 0.05, TOP + 0.32), 0.16, MARI2, sub=1))
    spot(x, y, 0.9); collide((x, y, TOP + 0.12), (1.7, 1.7, 0.24))


def filler_tree(x, y):
    tree(x, y, rnd.uniform(0.75, 0.95))


def fill(iid):
    """Density pass (round 3): a 2 m grid; any cell whose nearest thing is more than 1.5 m away (an open patch over ~3 x 3 m)
    gets a prop. Returns the cells still open off the walking path (should be 0)."""
    kinds = [grassbed, planter, filler_tree, potted, bench, grassbed, lamp, potted, grassbed, filler_tree, bollard, planter]
    blocks = S.get('fill_block', [])
    k = 0; added = 0; empty = 0
    near_path = lambda x, y, d: any(seg_dist((x, y), a, b) < d for pl in S['paths'] for a, b in zip(pl, pl[1:]))
    for gx in np.arange(-HX + 1.8, HX - 1.5, 2.0):
        for gy in np.arange(-HY + 1.8, HY - 1.5, 2.0):
            if not inside_rr(gx, gy, HX - 1.3, HY - 1.3, RC) or any(a <= gx <= b and e <= gy <= f for a, e, b, f in blocks):
                continue
            if any(math.hypot(gx - a, gy - b) < 1.5 + c for a, b, c in S['spots']) or near_path(gx, gy, 1.5):
                continue
            done = False
            for ox, oy in ((0, 0), (0.6, 0), (-0.6, 0), (0, 0.6), (0, -0.6), (0.8, 0.8), (-0.8, -0.8)):
                x, y = gx + ox, gy + oy
                if free(x, y, 0.7, 0.2):
                    fn = kinds[k % len(kinds)]; k += 1
                    fn(x, y, rnd.choice((0, math.pi / 2, math.pi))) if fn is bench else fn(x, y); added += 1; done = True; break
            if not done:
                empty += 1; log(iid, 'open cell', round(gx, 1), round(gy, 1))
    log(iid, 'fill: +%d props, %d open cells off the path' % (added, empty))
    return empty


def vada_cart(x, y, rz=0.0):   # b1: his NYC hot-dog cart (1.24 x 1.67 x 1.08) -> a Mumbai vada-pav thela: wood cart, steel counter, kadhai, umbrella, steam
    c, s_ = math.cos(rz), math.sin(rz); at = lambda u, v, z: (x + u * c - v * s_, y + u * s_ + v * c, TOP + z)
    TL = mat('thela_teal', '#308C74'); UMB = [mat('umb_red', '#C8463A'), mat('umb_cream', '#F6E9D0')]
    add(box2('vc_body', at(0, 0, 0.62), (1.2, 0.75, 0.5), TL, CHROME, rz=rz, bevel=0.04),
        box('vc_top', at(0, 0, 0.9), (1.3, 0.85, 0.05), CHROME, rz=rz, bevel=0.02),
        box('vc_board', at(0, -0.39, 0.62), (0.7, 0.03, 0.26), mat('bd_yel', '#E8B73A'), rz=rz, bevel=0.01),
        *[wheel(at(u, 0.0, 0.3), 0.3, 0.05, rz, TYRE) for u in (-0.42, 0.42)],
        *[cyl('vc_leg', at(u, v, 0), 0.025, 0.4, POST, 6) for u in (-0.55, 0.55) for v in (-0.3, 0.3)][:2],
        cyl('vc_kadhai', at(0.3, -0.08, 0.92), 0.24, 0.1, BLACK, 12, r2=0.3), cyl('vc_oil', at(0.3, -0.08, 0.99), 0.26, 0.02, mat('oil', '#C8902A'), 12),
        *[ball('vc_vada', at(-0.25 + 0.13 * (i % 3), -0.12 + 0.13 * (i // 3), 0.97), 0.06, mat('vada', '#D89A3A'), sub=1, sq=0.8) for i in range(6)],
        *[ball('vc_pav', at(-0.4 + 0.12 * i, 0.22, 0.97), 0.06, mat('pav', '#E8C48A'), sub=1, sq=0.7) for i in range(4)],
        cyl('vc_pole', at(-0.05, 0.3, 0.92), 0.025, 0.85, POST, 6),
        *[box('vc_umb', at(-0.05 + 0.33 * math.cos(a), 0.3 + 0.33 * math.sin(a), 1.68), (0.62, 0.36, 0.04), UMB[i % 2], rz=rz + a, bevel=0.0, tilt=0.38) for i, a in enumerate(np.linspace(0, 2 * math.pi, 8, endpoint=False))],
        ball('vc_knob', at(-0.05, 0.3, 1.82), 0.04, POST, sub=1))
    spot(x, y, 0.8); collide((x, y, TOP + 0.85), (1.3, 0.85, 1.7), rz); S['marks']['steam'] = at(0.3, -0.08, 0)[:2]   # e1: the page's Steam puffs rise from the kadhai (World.tsx); no baked puffs
    log('vada cart at', round(x, 1), round(y, 1)); S['vada'] = (x, y)


# ---------------------------------------------------------------- the four islands (local coords: x east, y north; camera looks north)
# s1: clear walking lines (user 30 Dec: "no blockage in his walking path"): any standing prop whose footprint reaches the 2 m path band (+0.3 m) is not placed
CLEAR_R = {'lamp': 0.15, 'lamp2': 0.3, 'bollard': 0.15, 'potted': 0.35, 'tulsi': 0.45, 'planter': 0.55, 'bench': 0.65, 'vada_cart': 0.75, 'signboard': 0.4, 'rickshaw': 1.2, 'scooter': 0.8, 'chai_stall': 1.5,
           'cart': 0.9, 'taxi': 0.95, 'bin_': 0.2, 'hydrant': 0.15, 'cricket': 0.5, 'crates': 0.5, 'stone_lantern': 0.43, 'matkas': 0.95, 'grassbed': 0.85, 'tree': 0.5, 'feature_tree': 0.25, 'pine': 0.5, 'banyan': 0.8, 'clock_tower': 1.0, 'shikhara': 1.0, 'lamp_tower': 1.0}   # real footprint half-widths


def _clear(fn, r):
    def g_(x, y, *a, **k):
        d = min((seg_dist((x, y), p_, q_) for pl in S['paths'] for p_, q_ in zip(pl, pl[1:])), default=99)
        if d < (0.9 if fn.__name__ in ('lamp', 'lamp2', 'bollard') else 1.4) + r:   # 30 Dec: 2.8 m riding band (scooter); thin kerbside posts keep the old 1.8 m band (his paths ~1.9-2.4 m between lamp pairs)
            S['cleared'] = S.get('cleared', 0) + 1; log('clear', fn.__name__, round(x, 1), round(y, 1), 'd', round(d, 2))
            return None
        return fn(x, y, *a, **k)
    return g_


for _n, _r in CLEAR_R.items():
    globals()[_n] = _clear(globals()[_n], _r)


def fountain(cands):   # s3: his plaza fountain (2.2 m basin, low rim, water disc, spout) -> an octagonal stone kund with a lotus spout
    for x, y in cands:
        if free(x, y, 1.4):
            break
    else:
        log('fountain skipped'); return
    add(cyl('fn_rim', (x, y, TOP), 1.25, 0.32, S_SIDE, n=8), cyl('fn_rimt', (x, y, TOP + 0.32), 1.3, 0.06, S_TOP, n=8),
        cyl('fn_water', (x, y, TOP + 0.1), 1.08, 0.2, WATER, n=16), cyl('fn_ped', (x, y, TOP + 0.3), 0.18, 0.55, S_SIDE, n=8),
        cyl('fn_bowl', (x, y, TOP + 0.85), 0.42, 0.12, S_TOP, n=12, r2=0.5), cyl('fn_bw', (x, y, TOP + 0.92), 0.4, 0.06, WATER, n=12),
        *[ball('fn_petal', (x + 0.16 * math.cos(a), y + 0.16 * math.sin(a), TOP + 1.04), 0.09, mat('lotus', '#E89AA8'), sub=1, sq=1.6) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)],
        ball('fn_bud', (x, y, TOP + 1.1), 0.08, mat('lotus_l', '#F6C9D0'), sub=1))
    spot(x, y, 1.4); collide((x, y, TOP + 0.3), (2.5, 2.5, 0.6))
    S['marks']['fountain'] = (x, y)


def shamiana(cands, w=4.6, d=3.4, h=2.6):   # s3: his beer-garden pergola + string lights -> a wedding shamiana: 4 posts, striped canopy, toran, bulb strings
    for x, y in cands:   # a canopy: only the centre + the 4 posts must clear the paths
        if free(x, y, 0.8) and all(near_path(x + u * w / 2, y + v * d / 2) >= 0.95 for u in (-1, 1) for v in (-1, 1)):
            break
    else:
        g_ = sorted(((xx, yy) for xx in np.arange(-HX + 3, HX - 3, 0.5) for yy in np.arange(-HY + 3, HY - 3, 0.5)), key=lambda q: math.dist(q, cands[0]))
        x, y = next(((xx, yy) for xx, yy in g_ if free(xx, yy, 2.2)), (None, None))
        if x is None:
            log('shamiana skipped', why(cands[0][0], cands[0][1], 0.8)); return
        log('shamiana at', x, y)
    WD = mat('sh_wood', '#885844'); ST = [mat('sh_red', '#C8463A'), mat('sh_cream', '#F6E9D0')]
    for u in (-1, 1):
        for v in (-1, 1):
            add(cyl('sh_post', (x + u * w / 2, y + v * d / 2, TOP), 0.07, h, WD, 8)); collide((x + u * w / 2, y + v * d / 2, TOP + h / 2), (0.16, 0.16, h))
    n = 8
    for i in range(n):   # striped canopy panels, gently peaked
        add(box('sh_can', (x - w / 2 + w * (i + 0.5) / n, y, TOP + h + 0.12), (w / n + 0.01, d + 0.3, 0.06), ST[i % 2], bevel=0.0, tiltx=0.0))
    add(box('sh_ridge', (x, y, TOP + h + 0.2), (w + 0.1, 0.12, 0.08), WD, bevel=0.02))
    for v in (-1, 1):   # toran of marigold flags along the front + back, bulbs on a string under each edge
        for i in range(13):
            t = (i + 0.5) / 13; px = x - w / 2 + w * t
            add(box('sh_flag', (px, y + v * (d / 2 + 0.16), TOP + h - 0.05), (0.2, 0.02, 0.24), mat('marigold', '#F2A12E') if i % 2 else mat('leafg', '#3E8E4E'), bevel=0.0))
        for i in range(11):
            t = i / 10; px = x - w / 2 + w * t; sag = 0.22 * math.sin(math.pi * t)
            add(ball('sh_bulb', (px, y + v * d * 0.3, TOP + h - 0.25 - sag), 0.045, GLOW, sub=1))
    spot(x, y, 1.8)


def why(x, y, r):   # debug: what blocks free(x, y, r)
    if not inside_rr(x, y, HX - 1.3, HY - 1.3, RC):
        return 'edge'
    b = [(round(a, 1), round(b_, 1), round(c, 1)) for a, b_, c in S['spots'] if math.hypot(x - a, y - b_) < r + c]
    return 'spots %s path %.2f' % (b[:4], near_path(x, y))


def edge_tufts(n=110):   # s3: his ~170 small tufts per island hug the kerb, walls and lawn edges (0.25-0.32 m, ours x1.18); ours only had tall lawn tufts
    tr = random.Random(n + len(S['spots']))
    pts, _ = along(rrect(HX - 0.75, HY - 0.75, RC - 0.7), 0.35)
    k = 0
    for (x, y), a in tr.sample(pts, min(len(pts), n * 2)):
        if k >= n:
            break
        x += tr.uniform(-0.2, 0.2); y += tr.uniform(-0.2, 0.2)
        if in_sw(x, y) or near_path(x, y) < 1.1 or any(math.hypot(x - gx, y - gy) < gr for gx, gy, gr in S['skip_kerb']):
            continue
        tuft(x, y, TOP, tr.uniform(0.38, 0.5)); k += 1
    log('edge tufts', k)


def verge():   # h1: his island edges carry a green grass verge inside the kerb; ours were stone to the edge. Paths and kerb gaps stay open
    k = 0
    for (x, y), a in along(rrect(HX - 0.95, HY - 0.95, RC - 0.9), 0.9)[0]:
        if in_sw(x, y) or near_path(x, y) < 1.3 or any(math.hypot(x - gx, y - gy) < gr + 0.5 for gx, gy, gr in S['skip_kerb']):
            continue
        add(box('verge', (x, y, TOP + 0.035), (1.0, 0.75, 0.07), G1, rz=a, bevel=0.0)); k += 1
    log('verge', k)


def near_path(x, y):
    return min((seg_dist((x, y), p_, q_) for pl in S['paths'] for p_, q_ in zip(pl, pl[1:])), default=99)


def put_first(fn, r, cands, *a):   # first candidate that clears the path band and other props
    for x, y in cands:
        if near_path(x, y) >= 1.4 + r and free(x, y, r + 0.1) and (k_ := fn(x, y, *a)) is not False:
            return k_
    g_ = sorted(((xx, yy) for xx in np.arange(-HX + 2, HX - 2, 0.5) for yy in np.arange(-HY + 2, HY - 2, 0.5)), key=lambda q: math.dist(q, cands[0]))
    for x, y in g_:
        if near_path(x, y) >= 1.4 + r and near_path(x, y) < 3.1 + r and free(x, y, r + 0.1) and (k_ := fn(x, y, *a)) is not False:   # still kerbside: within a lane of a path
            log('put_first grid', round(x, 1), round(y, 1)); return k_
    log('put_first skipped', [why(x, y, r) for x, y in cands])


NB_SUB = {'studio': 'WHO I AM', 'work': 'WHAT I HAVE MADE', 'travel': 'WHERE I HAVE BEEN', 'brands': 'WHAT I LOVE'}


def name_board(name, k, sub='', W=5.3):   # b1: his SEOUL board: 4.9-5.7 x 1.8-2.1 m, slanted back ~20 deg on posts, big raised letters, front-left of the island
    PAL = [('#308C74', '#D8A848', '#5C3C2C', '#7C7C80'), ('#3C5848', '#FCF8F0', '#B8885C', '#B8885C'),
           ('#F4ECE4', '#3F6FA8', '#5C3C2C', '#80B8D4'), ('#2C2420', '#FCF8F0', '#2C2420', '#7C7C80')][k % 4]
    BDm, LT, PS, CP = [mat('nb%d_%d' % (k, i), c, soft=(i == 1)) for i, c in enumerate(PAL)]
    ok = lambda x, y: all(near_path(x + u, y + v) >= 1.0 and not on_road(x + u, y + v, 0.1) and inside_rr(x + u, y + v, HX - 0.7, HY - 0.7, RC) and not any(math.hypot(x + u - a, y + v - b) < c + 0.25 for a, b, c in S['spots'])
                          for u in np.arange(-W / 2, W / 2 + 0.01, 0.45) for v in (-0.15, 0.55))
    x, y = next(((xx, yy) for yy in (-HY + 1.2, -HY + 1.7, -HY + 2.3, -HY + 3.0) for xx in np.arange(-HX + 0.8 + W / 2, HX - 0.8 - W / 2, 0.25) if ok(xx, yy)), (None, None))
    if x is None:
        log('name board skipped', name, why(-HX + 4, -HY + 1.5, 0.5)); return
    a = math.radians(20); M = Matrix.Translation((x, y, TOP + 0.45)) @ Matrix.Rotation(-a, 4, 'X')   # local: board bottom-centre, faces -y; tilts top away from the camera
    parts = [box2('nb', (0, 0, 0.72), (W, 0.16, 1.44), BDm, BDm, bevel=0.05), box2('nbcap', (0, 0.02, 1.48), (W + 0.16, 0.26, 0.1), CP, CP, bevel=0.03),
             box2('nbrail', (0, 0.02, -0.03), (W + 0.1, 0.22, 0.08), CP, CP, bevel=0.03),
             *[box2('nbpost', (u * (W / 2 - 0.55), 0.14, 0.4), (0.16, 0.12, 1.9), PS, PS, bevel=0.03) for u in (-1, 1)]]
    for txt, sz, zz, ext in ((name.upper(), 1.02, 0.72, 0.08),):   # d31: his NEW YORK board = letters filling the board height, bold slab caps, no subline
        if not txt:
            continue
        o = text3d('nb_txt', txt, FONT_NB, (0, -0.09, zz), sz, LT, ext=ext)
        xs = [v.co.x for v in o.data.vertices]; zs_ = [v.co.z for v in o.data.vertices]
        fx = min(1.0, (W - 0.36) / max(0.01, max(xs) - min(xs))); fz = 1.0 if fx >= 0.7 else fx / 0.7   # condense up to 0.7 before shrinking the height
        fz = min(fz, 1.16 / max(0.01, max(zs_) - min(zs_)))
        o.data.transform(Matrix.Translation((0, -0.09, zz)) @ Matrix.Diagonal((fx, 1, fz, 1)) @ Matrix.Translation((0, 0.09, -zz)))
        zs_ = [v.co.z for v in o.data.vertices]; o.data.transform(Matrix.Translation((0, 0, zz - (max(zs_) + min(zs_)) / 2))); parts.append(o)
    for o in parts:
        o.data.transform(M)
    yb = y + 0.82 * math.sin(a) + 0.1   # back struts from the paving up to the board's back, plus stone footings
    parts += [box2('nbstrut', (x + u * (W / 2 - 0.55), yb, TOP + 0.62), (0.12, 0.12, 1.24), PS, PS, bevel=0.02) for u in (-1, 1)]
    parts += [box2('nbfoot', (x + u * (W / 2 - 0.55), y + 0.15, TOP + 0.07), (0.34, 0.7, 0.14), S_SIDE, S_TOP, bevel=0.03) for u in (-1, 1)]
    add(*parts)
    for u in (-W / 3, 0, W / 3):
        spot(x + u, y + 0.2, 1.0)
    collide((x, y + 0.25, TOP + 1.0), (W, 0.8, 2.0)); log('name board', name, round(x, 1), round(y, 1))


def flowers(n=30):   # b1: his ~15-35 small flowers per island (0.17-0.22 m ours), white heads on pale stems, clumped along lawn edges + near lamps; never on paths
    tr = random.Random(7 + n + len(S['spots']))
    HEAD = [mat('fl_white', '#FCF8F0'), mat('fl_yel', '#F2D04A'), mat('fl_mari', '#F29A1E')]; STEM = mat('fl_stem', '#B4CCA0')
    c_ = []
    for x0, y0, x1, y1, *zz in S['marks'].get('lawns', []):
        z = zz[0] if zz else TOP
        c_ += [((x0 + x1) / 2 + tr.uniform(-0.45, 0.45) * (x1 - x0), y0 + 0.3, z + 0.25) for _ in range(3)] + [(x0 + 0.3, (y0 + y1) / 2 + tr.uniform(-0.4, 0.4) * (y1 - y0), z + 0.25) for _ in range(2)]
    for lx, ly, lz in S['marks'].get('lamps', []):
        c_ += [(lx + 0.55 * math.cos(t), ly + 0.55 * math.sin(t), lz - 2.2) for t in (tr.uniform(0, 6.28), tr.uniform(0, 6.28))]
    tr.shuffle(c_); k = 0
    for cx_, cy_, z in c_:
        for _ in range(3):
            if k >= n:
                break
            x, y = cx_ + tr.uniform(-0.25, 0.25), cy_ + tr.uniform(-0.25, 0.25)
            if on_road(x, y, 0.15) or near_path(x, y) < 1.05 or any(math.hypot(x - a, y - b) < 0.3 for a, b, r in S['spots'] if r > 0.2 and r < 0.5):
                continue
            h = tr.uniform(0.13, 0.17)
            add(cyl('fl_stem', (x, y, z), 0.012, h, STEM, 4), ball('fl_head', (x, y, z + h + 0.025), tr.uniform(0.035, 0.045), HEAD[tr.random() < 0.45 and 1 + (tr.random() < 0.5) or 0], sub=1, sq=0.7)); k += 1
    log('flowers', k)


def build_studio():
    S['paths'] = [[(-3.5, -2.7), (-3.5, -5.0), (8.6, -5.0), (10.0, -5.6), (11.0, EAST_Y), (HX, EAST_Y)], [(-3.5, -5.0), (-5.6, -5.0), (-5.6, -HY + 0.5)]]
    zt = terrace(-11.0, -0.6, 3.0, 9.3, 1.1, step_x=-3.5, step_w=3.6)   # r14: hall + steps 1 m east (terrace 1 m wider east) for a real west lawn
    studio_hall_kit(-3.5, 5.0, zt)
    potted(2.32, 1.3, z=zt, s=1.0);   # r14: +1 m with the hall;   # r13: was (1.1, 0.2) s1.2, sat in the east lawn strip's tufts; now between the plinth (x 0.83) and the east rail (1.77)
    pine(-8.2, -0.1, 1.0, z=zt)   # r12: -9.6 -> -8.2 (was half cut at the phone's left edge); r11: front-left terrace pine in the phone frame, like his left-front pine
    home(8.3, 6.3)
    plaza_square(-7.6, -7.2, 0.6, -3.6)   # r14: +1 m with the steps axis;   # r13: his plaza detail: stone border, lanterns on the corners, 2 low stone planters by the steps
    chai_stall(8.2, -8.6)
    fountain([(-1.5, -7.8)])   # h6: before the h2 lanterns/matkas, which took its spot (lantern (-2.9,-6.5) 1.9 m, matkas (-1.6,-6.9) 0.9 m); (7.0,-8.0) = chai stall, (0.6,-7.6) = plaza corner lantern
    for c_ in ([(-2.9, -6.5), (-3.0, -3.0)], [(0.0, -6.5), (-1.2, -3.0)], [(2.4, -6.7), (1.8, -2.6)], [(4.4, -6.7), (-0.2, -2.4)]):   # h2: his 4 lanterns stand in the open paving, not only on corners
        put_first(stone_lantern, 0.43, c_)
    put_first(deepstambh, 0.85, [(-10.0, -2.4), (-10.2, -4.8), (-9.6, 1.0)]); pigeons([(-2.0, -5.5, 0.6), (-1.3, -5.0, 2.4), (1.1, -5.9, -1.0)])   # h5 gaps 2+3: landmark + plaza birds
    put_first(matkas, 0.95, [(-8.4, -5.6), (-1.6, -6.9), (1.2, -7.3), (-2.6, -7.4)], 4)   # h6: west of the plaza square ((6.8,-1.6) blocked the KeyS walk from the spawn); the plaza front row is the name board span (fountain took the rest); h2: his onggi cluster -> a group of 4 matkas
    put_first(bench, 0.65, [(5.6, -3.4), (1.6, -3.4), (6.5, -6.6)], 0.0)   # b1: his 4 benches sit beside paths, back to the plaza
    S.setdefault('taxi_req', []).append([(9.6, -2.2), (-4.4, -1.4)]); lively('studio')   # l1: a cab + chai drinkers on the start island
    signboard(-7.8, -8.6, 0.0, BOARD[0])   # d31b: was -7.4, on the x -5.6 strip   # s3: (4.5,-2.2) sat 1.7 m from the spawn; bin_(0.5, -6.6); hydrant(6.2, -6.6)   # s2: no pier (islands float in the sky now)
    lawn(-11.4, -8.4, -9.4, -3.2, trees=0); lawn(-11.4, -3.2, -6.2, -0.75, trees=0)   # r14: x1 -7.1 -> -6.2 (steps moved east);   # r13: front-left lawn bed under the terrace = the green mass his phone frame shows left of the palace
    for gx in np.arange(-10.6, -6.7, 0.75):   # lush: tall tufts across the bed, not only its edges
        for gy in (-2.2, -1.5):
            tuft(gx + rnd.uniform(-0.2, 0.2), gy + rnd.uniform(-0.15, 0.15), TOP + 0.25, rnd.uniform(1.1, 1.5))
    lawn(-10.7, 0.7, -9.2, 9.0, z=zt); lawn(-10.7, -0.3, -5.7, 0.5, z=zt); lawn(-1.3, -0.3, 2.7, 0.5, z=zt)   # r14: west lawn 0.8 -> 1.5 m wide (hall +1 m east)
    for gy in np.arange(1.2, 8.6, 0.7):   # r14: lush west lawn: an interior row of tall tufts, the green mass left of the hall
        tuft(-9.95 + rnd.uniform(-0.15, 0.15), gy + rnd.uniform(-0.2, 0.2), zt + 0.25, rnd.uniform(1.2, 1.6))
    # r12: lawn strips with tall tufts on the terrace (west edge + either side of the steps), like his
    banyan(-10.4, -5.0, 0.55)
    tree(11.0, -3.1, 0.95, LEAF[2])   # bld r2: was (10.8, -1.6) 1.2, hid the Home ground floor; r12: pink kit_tree(4.6, 0.6) dropped, read loud on the plaza (his has none)
    tree(6.9, 9.3, 1.33, LEAF[2]); pine(-11.6, 3.0, 1.1); pine(-10.5, 9.0, 1.0, z=zt); pine(3.9, 9.0, 1.05)   # r14: 2.6 -> 3.9, off the wider terrace; r12: these two were stranded inside the comment; r11: big yellow 0.7x, tucked behind the brick house (was 2.9, 8.2, 1.9; r11 at 9.2, 9.2 was fully hidden); pine(-10.5, 9.0, 1.0, z=zt); pine(2.6, 9.0, 1.05)   # r10: flat-pad pines (tree_plateau read as a plain kit tree); r9: smooth ball-cluster gold crowns + flat-pad pine like the ref (faceted tree_default, then blocky tree_detailed, read unlike his); r4: big round yellow + green by the hall (ref); r6: green on the west side, was hidden behind
    dog_spot(-2.2, -7.4)   # r3: the dog sits on the start plaza, like the ref's tiger
    # f2 clutter cut: planter(-0.3, -1.6)   # r14: +1.1 m, clears the moved steps (east edge -1.1); r13: (-7.0, -1.4) dropped (now in the lawn bed); (-2.0, -1.4) cut 0.25 m into the steps
    S['skip_kerb'].append((HX, EAST_Y, 1.7))


def build_work():
    # d31: gentler westbound turn off the bridge (scooter cut the old 1 m corner into the pond rim), same shape as travel
    S['paths'] = [[(-HX, WEST_Y), (-10.4, 0.4), (-9.0, -1.0), (6.8, -1.0), (8.6, -2.8), (9.3, -5.0), (10.0, -6.1), (HX, EAST_Y)], [(3.3, -1.0), (3.3, -0.3)],
                  [(-9.0, -1.0), (-9.0, -4.0), (-7.0, -6.0), (-3.4, -6.0)], [(7.4, -6.0), (9.9, -6.0)]]
    zt = terrace(-2.0, 0.6, 8.6, 9.2, 0.45, step_x=3.3, step_w=3.0)
    kit_shop('my_work', 'kenney-city-kit-commercial/x/Models/GLB format/building-n.glb', 3.3, 5.1, 7.0, BOARD[0], CAP, recol=shop_recol('#A14E3C', '#8C4434'), z=zt)   # r10: 9.0 -> 7.0 m (0.78x, hero buildings ~25% too big vs the hero); r3: bold kit hero
    kit_shop('how_i_work', 'kenney-city-kit-commercial/x/Models/GLB format/building-k.glb', -7.4, 5.8, 6.4, BOARD[1], CAP, recol=shop_recol('#F8DDCF', '#E6C8B8'))
    potted(-10.4, 3.4, s=1.1)
    pond(2.0, -6.0, 7.0, 3.4)
    hedge(-6.2, -9.1, -2.0, -8.5); hedge(6.0, -9.1, 9.6, -8.5)
    wall(-6.0, -3.05, -3.0, -2.75, 0.75); cricket(-5.0, -3.2)   # d31b: wall -0.15 m, off the y -1 strip (cricket stays: at -3.6 its spot hit the y -6 strip)
    lawn(8.9, 0.9, 11.4, 8.8, trees=1, leafs=[LEAF[0], LEAF[2]])   # h6 gap 4: broad east-side lawn (was 9.2..11.3 x 2.4..8.2)
    lawn(-11.3, -9.0, -10.0, -7.0, trees=0)   # h6: SW lawn 1.1 -> 2.0 m deep
    kit_tree(-10.9, -6.6, '#D8673A', 'tree_oak.glb', 3.4)   # d31b: was (-10.8, -3.0), crown over the x -9 strip
    put_first(bench, 0.65, [(5.4, -3.0)], 0.0)
    signboard(-10.6, -4.6, 0.0, BOARD[1]); lamp(-7.0, -3.4); lamp(9.1, 0.3); lamp(-2.6, 0.7)   # d31b: were (-7.6,-3.6) (7.3,0.2) (-1.2,0.2), on the strip edge
    put_first(bench, 0.65, [(7.0, -8.0)], 0.0); scooter(-1.6, -3.8, 0.3, SCOOT[3]); S.setdefault('taxi_req', []).append([(2.0, -3.5), (0.5, -3.4), (-1.0, -3.4)]); lively('work')   # d31: placed after the lawns/trees so the canopy test sees them
    S['skip_kerb'] += [(-HX, WEST_Y, 1.7), (HX, EAST_Y, 1.7)]


def build_travel():
    S['paths'] = [[(-HX, WEST_Y), (-9.6, -0.6), (6.8, -0.6), (8.6, -2.6), (9.3, -5.0), (10.0, -6.1), (HX, EAST_Y)], [(-4.4, -0.6), (-4.4, 0.8)], [(6.4, -0.6), (6.4, 1.6)],
                  [(0.5, -0.6), (0.5, -3.2), (-1.3, -5.0), (-6.0, -5.0)]]
    # drive: east diagonal = 4 turns <= 31 deg, none past the bridge end (x 10.8), so the 3.4 m turn radius fits
    globe_landmark(-4.6, 5.4)
    travel_kiosk(0.5, 6.4)
    place('say_hello', 6.4, 5.4, *PLACES['say_hello'][3:], rz=math.pi / 2)   # l1: square to the grid like the other shops, door to the camera (rz 0 = door west/camera-left; r6 had 0.6 = tilted)
    rangoli(1.1, 3.6, 0.5)
    fence([(2.2, -9.0), (2.2, -3.6), (6.0, -3.6)], m=WHITE_P)   # d31b: x 2.0 -> 2.2, corner off the branch strip   # drive: was to x 8, the westbound bridge turn overshot into it
    lawn(2.4, -8.9, 6.0, -4.0, trees=2, leafs=[LEAF[3], LEAF[1], LEAF[2]])
    banyan(-6.6, -2.6, 0.7)
    matkas(-2.8, -8.6); matkas(-10.0, 3.4)   # h5: was (-9.6, 1.6), its collider blocked the north half of the middle bridge's east mouth (walk 3.7 -> 1.5)
    wall(-6.4, -9.2, -3.6, -8.9, 0.6)
    put_first(bench, 0.65, [(1.1, 1.3)], math.pi); put_first(bench, 0.65, [(-2.0, -2.6)], 0.0)
    lamp(0.1, 1.05); lamp(2.4, 1.05); lamp(-11.0, -3.4)   # d31b: y 0.6 -> 1.05, off the strip
    scooter(9.6, 0.9, 0.0, SCOOT[0])
    signboard(-9.0, -2.6, 0.0, BOARD[2]); cart(-3.0, -2.4, 0.3)
    kit_tree(-10.9, 5.5, '#EE9FBA', 'tree_oak.glb', 3.3)
    st_ = rnd.getstate(); lawn(-11.3, -7.4, -7.2, -3.9, trees=0); rnd.setstate(st_)   # h6 gap 4: broad west lawn behind the front row (name board), 1.7 m off the (-6,-5) path end; rnd kept so later scatter does not shift
    S.setdefault('taxi_req', []).append([(4.5, -3.0), (2.5, -3.0), (6.0, 1.2)]); lively('travel')   # d31: after the trees
    S['skip_kerb'] += [(-HX, WEST_Y, 1.7), (HX, EAST_Y, 1.7)]


# d31r: brands street block (local coords): asphalt ring road, raised sidewalks + median, kerbs, zebras, dashed centre line; cabs loop it
RYC = -3.2; R_OUT = (10.1, 4.8, 3.2); R_IN = (6.5, 1.2, 0.6); SWL = (11.5, 6.4, 2.0); SWY = -3.1
ASPH = mat('road_asphalt', '#4A4642'); RLINE = mat('road_line', '#F2EEE6'); RJOINT = mat('street_joint', '#A99E8E')


def on_road(x, y, m=0.0):   # d31r: on the brands asphalt (grown by m)
    if not S.get('road'):
        return False
    return inside_rr(x, y - RYC, R_OUT[0] + m, R_OUT[1] + m, R_OUT[2] + m) and not inside_rr(x, y - RYC, R_IN[0] - m, R_IN[1] - m, max(0.0, R_IN[2] - m))


def in_sw(x, y):   # d31r: inside the brands street block (sidewalk loop incl. road + median)
    return bool(S.get('road')) and inside_rr(x, y - SWY, *SWL)


def raised(fn, *a, **k):   # d31r: props on the brands sidewalks stand on the slab top (TOP + 0.10)
    global TOP
    t0 = TOP; TOP = t0 + 0.10; S['raised'] = True
    try:
        return fn(*a, **k)
    finally:
        TOP = t0; S['raised'] = False


def brands_road():
    N = 6; zt = TOP + 0.10; dy = SWY - RYC
    po, pi_ = rrect(*R_OUT, N), rrect(*R_IN, N); ko, ki = rrect(10.25, 4.95, 3.35, N), rrect(6.35, 1.05, 0.45, N)
    add(ring('road_asph', po, pi_, 0, RYC, TOP - 0.04, 0.04, ASPH, bevel=0.01),
        ring('road_kerb', ko, po, 0, RYC, TOP - 0.04, 0.15, KERBM), ring('road_kerb', pi_, ki, 0, RYC, TOP - 0.04, 0.15, KERBM),
        ring('street_base', [(x, y + dy) for x, y in rrect(*SWL, N)], ko, 0, RYC, TOP - 0.04, 0.12, RJOINT, bevel=0.01),
        prism('street_base', ki, 0, RYC, TOP - 0.04, 0.12, RJOINT, bevel=0.0))
    bm = bmesh.new(); tr = random.Random(31); G = 0.025
    bands = [(-6.9, 1.75, 6.9, 3.3, 1), (-6.9, -9.5, 6.9, -8.15, 1), (10.25, -4.8, 11.5, -1.6, 0), (-11.5, -4.8, -10.25, -1.6, 0),
             (-6.2, -4.25, 6.2, -3.2, 1), (-6.2, -3.2, 6.2, -2.15, 1)]
    slab = lambda x0, y0, x1, y1: tile(bm, x0 + G, y0 + G, x1 - G, y1 - G, zt, tr.choice((0, 0, 1, 2)), zb=TOP + 0.06)
    for x0, y0, x1, y1, ax in bands:
        L = x1 - x0 if ax else y1 - y0; n = max(1, round(L / 0.95)); d = L / n
        for i in range(n):
            slab(x0 + i * d, y0, x0 + (i + 1) * d, y1) if ax else slab(x0, y0 + i * d, x1, y0 + (i + 1) * d)
    ins = lambda x, y: inside_rr(x, y - SWY, *SWL) and not inside_rr(x, y - RYC, 10.25, 4.95, 3.35)
    for gx in np.arange(-11.5, 11.5, 0.8):   # corner pieces between the curved kerb and the sidewalk edge
        for gy in np.arange(-9.5, 3.29, 0.8):
            cs = ((gx, gy), (gx + 0.8, gy), (gx, gy + 0.8), (gx + 0.8, gy + 0.8))
            if all(ins(a, b) for a, b in cs) and not any(gx < c - 0.01 and gx + 0.8 > a + 0.01 and gy < d_ - 0.01 and gy + 0.8 > b + 0.01 for a, b, c, d_, _ in bands):
                slab(gx, gy, gx + 0.8, gy + 0.8)
    g = obj_from_bm('road_slabs', bm)
    for m in STRIPM:
        g.data.materials.append(m)
    add(g)
    Z = [(-6.0, RYC + 3.0, 1), (0.4, RYC + 3.0, 1), (6.0, RYC + 3.0, 1), (-8.3, RYC, 0), (6.0, RYC - 3.0, 1)]   # zebra centres (1: road runs along x)
    for zx, zy, ax in Z:
        for k in range(4):
            o_ = (k - 1.5) * 0.9
            add(box('road_zebra', (zx, zy + o_, TOP + 0.004), (1.8, 0.45, 0.008), RLINE, bevel=0.0) if ax else box('road_zebra', (zx + o_, zy, TOP + 0.004), (0.45, 1.8, 0.008), RLINE, bevel=0.0))
    pts, _ = along(rrect(8.3, 3.0, 1.4, N), 2.0)
    for (x, y), a in pts:
        if all(math.hypot(x - zx, y + RYC - zy) > 1.6 for zx, zy, _ in Z):
            add(box('road_dash', (x, y + RYC, TOP + 0.004), (1.0, 0.12, 0.008), RLINE, rz=a, bevel=0.0))
    for x0, y0, x1, y1 in ((-9.6, 1.75, 9.6, 3.3), (-9.6, -9.5, 9.6, -8.15), (-11.4, -7.5, -10.25, 1.3), (10.25, -7.5, 11.4, 1.3), (-6.3, -4.25, 6.3, -2.15),
                           (-10.25, 0.7, -9.2, 1.75), (9.2, 0.7, 10.25, 1.75), (-10.25, -8.15, -9.2, -7.1), (9.2, -8.15, 10.25, -7.1)):
        S['walk'].append({'kind': 'terrace', 'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'z': zt})
    cr_ = SWL[2] - 0.05   # d31s: rounded sidewalk corners had no floor past the island's 1.3 m ride margin (rider stopped dead there): stepped strips inside the slab arc
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        cx_, cy_ = sx * (SWL[0] - SWL[2]), SWY + sy * (SWL[1] - SWL[2])
        for k in range(8):
            a0, a1 = k * cr_ / 8, (k + 1) * cr_ / 8; hw = math.sqrt(max(0.0, cr_ * cr_ - a1 * a1))
            xa, xb = sorted((cx_ - sx * 0.3, cx_ + sx * hw)); ya, yb = sorted((cy_ + sy * a0, cy_ + sy * a1))
            S['walk'].append({'kind': 'terrace', 'x0': round(xa, 3), 'y0': round(ya, 3), 'x1': round(xb, 3), 'y1': round(yb, 3), 'z': zt})
    # d31w2: board turning north->west onto the west bridge arcs ~2 m wide into the NW corner's stepped edge (stopped dead at local -11.0, 2.5): plain plinth floor there
    S['walk'].append({'kind': 'terrace', 'x0': -HX + 0.6, 'y0': WEST_Y + 0.8, 'x1': -9.6, 'y1': WEST_Y + 2.8, 'z': TOP})
    S['road_lane'] = [(x, y + RYC) for x, y in rrect(9.2, 3.9, 2.3, 3)]   # outer lane, CCW = lane order the page drives
    log('brands road dashes', len(pts))


def brands_props():   # d31r: everything on the sidewalks / median (run under raised())
    for x_ in (-3.4, 2.6, -9.0):
        lamp2(x_, 2.1)
    lamp2(10.8, -1.0); lamp2(10.8, -7.6)
    put_first(vada_cart, 0.75, [(-4.0, -3.2)], 0.0)   # d31s: carts + parked pair off the 1.4 m east/west sidewalks (they left ~0.4 m, rider stuck) onto the median's west half
    cart(-2.2, -3.2, 0.0)
    for i, m in enumerate(SCOOT[:2]):
        scooter(-0.8 + i * 0.6, -3.2, math.pi / 2, m)
    matkas(3.4, -3.2)   # d31h: SW corner is the lighthouse now; matkas on the old tower spot (median)
    kit_tree(-7.6, -8.85, '#EE9FBA', 'tree_oak.glb', 3.2, z=TOP); kit_tree(-2.5, -8.85, '#D8673A', 'tree_default.glb', 3.0, z=TOP)   # d31h: off the house door / SW corner
    put_first(lambda x, y, rz: bench(x, y, rz, z=TOP), 0.65, [(3.6, -8.6), (-3.0, 2.7)], math.pi)
    lively('brands')


def build_brands():   # d31r: shops on the north row, street ring in front; paths = crossings only (clearance + path_check)
    S['road'] = True
    S['paths'] = [[(-HX, WEST_Y), (-10.8, WEST_Y), (-10.8, RYC), (-6.2, RYC)], [(-5.0, 3.2), (-6.0, 2.0), (-6.0, -2.1)], [(1.9, 2.7), (0.4, 2.0), (0.4, -2.1)],
                  [(9.0, 3.3), (6.0, 2.0), (6.0, -2.1)], [(6.0, -4.3), (6.0, -9.0)]]
    brands_road()
    kit_shop('starbucks', 'kenney-city-kit-commercial/x/Models/GLB format/building-c.glb', -5.0, 6.2, 5.8, mat('sb_green', '#1E6B4A'), CAP, recol=shop_recol('#B9604A', '#9E5040'))
    mcd_shop(1.9, 5.9)   # d31f
    S.setdefault('no_ppl', []).append((-12.2, 0.6, -7.2, 3.7)); scooter(-7.9, 3.1, 0.0, SCOOT[2])   # d31s: off the NW corner + east of the x -9 lamp, against her front wall: 1.25 m sidewalk left   # d31: no crowd at her door, her cream scooter parked out front
    minh_hien(-9.65, 5.8)   # d31f: 4.2 m house, west edge at the rim   # d31h: west end of the shop row (Starbucks moved 1 m east), door to the street
    kit_shop('nike', 'kenney-city-kit-commercial/x/Models/GLB format/building-h.glb', 9.0, 6.2, 5.6, mat('nk_black', '#222222'), WHITE_P, recol=shop_recol('#E6DACB', '#CFC2B2', frame='#3E4246'))
    taxi(3.0, RYC + 3.9, math.pi, lane=True); taxi(-3.0, RYC - 3.9, 0.0, lane=True)   # d31r: taxi_30 / taxi_31, half a lap apart
    raised(brands_props)
    S['skip_kerb'] += [(-HX, WEST_Y, 1.7)]


# ---------------------------------------------------------------- l1: town people (elements/people.py = the set behind the Say Hello bench woman + mailbox man)
sys.path.insert(0, os.path.join(CITY, 'elements'))
import people as PPL
P_SOFT = [False]   # sitters: soft-AO tag, so bench + arm crevices no longer crush them to a dark lump
PPL.clay = lambda name, hexc, *a, **k: mat(('pps_' if P_SOFT[0] else 'pp_') + hexc.lower().lstrip('#'), hexc, soft=P_SOFT[0])   # flat island colours, shared by everyone (no clay node trees in the glb)
P_SKIN = ['#8C5A3C', '#B97F5C', '#6E4A34', '#C08A66', '#9A6446', '#A8704E']   # Indian city mix
P_TOP = ['#E08A2E', '#2E6FA8', '#F2EADB', '#3D8B5A', '#8E3B6B', '#D9534F', '#E9C46A', '#5A34B4']
P_LEG = ['#2F3A56', '#E8E0D0', '#4A4038', '#30467A']
P_N = [0]
HERO_PAGE = 1.75 * 1.7   # d31h: hero.glb ~1.75 m x src/Hero.tsx HS 1.7 = ~2.98 m in the live page; town people match him
P_TRIS = 650   # per figure after decimate (glb budget: each island <= 1 MB)
STAND = [('C', 0, {}), ('D', 15, {}), ('A', -10, dict(pose='stand', arms=('hang', 'cup'))), ('B', 20, dict(pose='stand', arms=('hang', 'strap'))),
         ('C', -25, dict(hair='short', fem=False, top='shirt', open=False, hem=0.45, beard=True))]
SIT = [{}, dict(hair='short', fem=False, bun=False, beard=True), dict(hair='bob', bun=False), dict(hair='short', fem=False, bun=False, glasses=True)]
SIT_FACE = dict(head_pitch=4, head_yaw=0, gaze=(0.0, 0.0))   # j1: face the camera, not the book (pitch 20 showed only the crown of dark hair)
SIT_LOOK = [dict(skin='#D9A87E', hair_col='#2A1D16', top_col='#3A8FD0', legs_col='#C9B48A', shoe_col='#F2EEE8', prop_col='#E0B83A'),   # j1: mid-value tops, legs another colour, hair far from skin
            dict(skin='#B9825E', hair_col='#17130F', top_col='#E07A3A', legs_col='#5B7BA8', shoe_col='#7A5436', prop_col='#3D8B5A'),
            dict(skin='#E0B48C', hair_col='#5A3A24', top_col='#4FA66A', legs_col='#6C737E', shoe_col='#F2EEE8', prop_col='#D9534F'),
            dict(skin='#C89470', hair_col='#8E8A86', top_col='#E0B83A', legs_col='#35507F', shoe_col='#6B4A33', prop_col='#3A8FD0'),
            dict(skin='#A8714F', hair_col='#1E1612', top_col='#D9534F', legs_col='#D8CFBE', shoe_col='#5B4636', prop_col='#F2EADB')]


def person(x, y, h, spec='C', sit=False, **over):
    i = P_N[0]; P_N[0] += 1
    over = dict(dict(skin=P_SKIN[i % 6], top_col=P_TOP[(i * 3) % 8], legs_col=P_LEG[i % 4], name='pp%d' % i), **over)
    over.update(stripes=(), belt=None, rib=None)   # j1: 3.5 mm band shells (shirt stripes, belt, rib) come apart under the 650-900 tri decimate: dark torn streaks on every figure
    if sit:
        over.setdefault('seat_h', 0.46); over = dict(over, **SIT_FACE, **SIT_LOOK[i % len(SIT_LOOK)])
    before = set(bpy.data.objects); P_SOFT[0] = sit
    PPL.make_person(spec, (x, y, TOP), h, HERO_PAGE, **over)   # d31: same height as the hero (1.75 m)
    P_SOFT[0] = False
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]; ms = [o for o in new if o.type == 'MESH']
    for o in ms:
        apply_mods(o); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix()
    for o in new:
        if o.type != 'MESH':
            bpy.data.objects.remove(o)
    T = sum(tris(o) for o in ms)
    cap_ = 900 if sit else P_TRIS; fl_ = min(30.0, cap_ / (2 * len(ms))) if sit else 0.0   # d31h: sitters keep a tri floor per part (shoes, hair, collar survive)
    for o in ms:
        if T > P_TRIS:
            d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = max(0.002, min(1.0, (fl_ + (cap_ - fl_ * len(ms)) * tris(o) / T) / max(1, tris(o)))); apply_mods(o)   # 0.02 floor left 3.8k tris a figure (studio glb 1.08 MB)
    o_ = join(ms, 'pp_%s_%d' % ('sit' if sit else 'stand', i)); S.setdefault('ppl', []).append(o_); add(o_)   # d31: own node, so the page can make it breathe / sway
    log('person', spec, 'sit' if sit else 'stand', round(x, 1), round(y, 1), 'tris %d -> %d' % (T, tris(o_)))
    spot(x, y, 0.35)
    if not sit:
        collide((x, y, TOP + 0.8), (0.4, 0.4, 1.6))
    return o_


def face(p, t):   # heading 0 faces -Y
    return math.degrees(math.atan2(t[1] - p[1], t[0] - p[0])) + 90


def p_ok(x, y):   # off every walk/ride line (1.4 m band + body), not in a building or on a prop
    return (near_path(x, y) >= 1.75 and not on_road(x, y, 0.3) and inside_rr(x, y, HX - 1.3, HY - 1.3, RC)
            and not any(math.hypot(x - a, y - b) < c + 0.4 for a, b, c in S['spots'] if c < 1.6)
            and not any(abs(x - c[0]) < c[3] + 0.3 and abs(y - c[1]) < c[4] + 0.3 for c in S['col'])
            and not any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in S.get('no_ppl', [])))   # d31: quiet zones (Minh Hien's doorstep)


def group(c, n, look, R=2.4):
    g_ = sorted(((c[0] + dx, c[1] + dy) for dx in np.arange(-R, R + 0.01, 0.4) for dy in np.arange(-R, R + 0.01, 0.4)), key=lambda q: math.dist(q, c)); k = 0
    for x, y in g_:
        if k >= n:
            break
        if p_ok(x, y):
            sp, yaw, ov = STAND[P_N[0] % len(STAND)]
            person(x, y, face((x, y), look) + yaw, sp, **ov); k += 1
    if k < n:
        log('people short', [round(v, 1) for v in c], k, 'of', n)
    return k


def lively(iid):
    bs = S.pop('benches', [])
    if iid in ('work', 'travel', 'brands'):
        for i, (bx, by, brz) in enumerate(bs[:2]):
            c, s_ = math.cos(brz), math.sin(brz)
            two = [person(bx + dx * c + 0.02 * s_, by + dx * s_ - 0.02 * c, math.degrees(brz), 'F', True, **SIT[P_N[0] % len(SIT)])
                   for dx in ((-0.34, 0.34) if (iid == 'travel' and i == 0) else (-0.28,))]
            if len(two) == 2:   # j1: push the pair apart along the bench until 6 cm of air shows between them
                ax_ = Vector((c, s_, 0.0)); ext = [[min(ax_.dot(v.co) for v in o.data.vertices), max(ax_.dot(v.co) for v in o.data.vertices)] for o in two]
                gap = ext[1][0] - ext[0][1]; push = max(0.0, 0.06 - gap) / 2
                for o, sg in zip(two, (-1, 1)):
                    o.data.transform(Matrix.Translation(ax_ * sg * push))
                log('sitters gap %.2f -> %.2f, widths %.2f %.2f' % (gap, gap + 2 * push, ext[0][1] - ext[0][0], ext[1][1] - ext[1][0]))
    if iid == 'studio':
        group((8.2 - 1.8, -8.6 + 0.3), 2, (8.2, -8.6))   # chai stall
    if iid == 'brands':
        for key, sides in (('mcdonalds', (2, 1)), ('starbucks', (2, 1))):
            m = S['marks'].get(key)
            if not m:
                log('people: no mark', key); continue
            door = (m[0], m[1] - m[3] / 2)
            left = 0   # a side with no free spot (Starbucks east: path branch + lamp) hands its people to the next side, then the front
            for c_, n_ in (((m[0] + 2.4, door[1] - 0.8), sides[0]), ((m[0] - 2.4, door[1] - 0.8), sides[1]), ((m[0], door[1] - 2.2), 0)):
                left = n_ + left - group(c_, n_ + left, door)
        if S.get('vada'):
            v = S.pop('vada'); n_ = 2 - group((v[0] + 0.3, v[1] - 1.4), 2, v)
            m = S['marks'].get('starbucks')
            if n_ and m:   # vada kerb has no free spot: its 2 stand at Starbucks west, then the front
                door = (m[0], m[1] - m[3] / 2)
                for c_ in ((m[0] - 2.4, door[1] - 0.8), (m[0], door[1] - 2.2), (m[0] - 3.6, door[1] - 2.0), (m[0] + 1.4, door[1] - 2.6), (m[0] - 1.4, door[1] - 3.0)):   # d31: 2 more front spots
                    n_ -= group(c_, n_, door)


BUILD = {'studio': build_studio, 'work': build_work, 'travel': build_travel, 'brands': build_brands}


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ---------------------------------------------------------------- albedo per corner (places keep their own per-corner colour)
def write_albedo(o):
    me = o.data; n = len(me.loops)
    out = np.ones((n, 4), np.float32)
    src = me.color_attributes[0] if ((o.name.startswith('place_') or o.get('kit')) and len(me.color_attributes)) else None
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
    # r8: keep the soft-AO tag (alpha 0.5) set by lift_alb on kit parts (was reset to 1, so front_lift/side_lift never got the soft AO); joints are soft too
    out[:, 3] = np.where(np.isclose(out[:, 3], 0.5), 0.5, 1.0) if src is not None else (0.5 if o.name.startswith('joints') else 1.0)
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
    RAISE_ = raised if iid == 'brands' else (lambda f, *a: f(*a))   # d31r: brands landmark + board stand on the sidewalk slabs
    RAISE_(landmark, iid)
    feature_trees(iid)
    RAISE_(name_board, name, [i[0] for i in ISLANDS].index(iid), NB_SUB[iid])
    if iid != 'studio':   # the studio square stays open paving like the reference plaza; props sit at the edges
        more_trees({'work': 3, 'travel': 2}.get(iid, 9))   # r6: work + travel calmer, like the ref islands
    kerb_band()
    verge()
    edge_tufts()
    fill_empty = fill(iid) if iid != 'studio' else 0
    for c_ in S.pop('taxi_req', []):   # d31: cabs go in after every tree pass, so the canopy test sees all trees
        put_first(taxi, 0.95, c_)
    flowers()
    path_check(iid)   # d31p
    if iid != 'brands': path_strip(iid)   # d31r: brands draws its own street (brands_road)
    shell(iid)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in new:
        o.data.transform(Matrix.Translation((cx, cy, 0)))
    for o in new:
        write_albedo(o)
    trees_ = [o for o in S['trees']]; ppl = [o for o in S.pop('ppl', []) if o.name in bpy.data.objects]
    txs = S.get('taxis', []); ppl += [t_[0] for t_ in txs]   # d31p: cabs ride the people path (own nodes)
    stat = [o for o in new if o not in set(trees_) and o not in set(ppl)]
    JOINED[iid] = {'static': join(stat, 'static_' + iid), 'trees': join(trees_, 'trees_' + iid)}
    for o in ppl:   # d31: origin at the feet so the page can turn / bob each figure in place
        vs = [v.co for v in o.data.vertices]; f = Vector((sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs), min(v.z for v in vs)))
        if o.name.startswith('taxi_'): f.z = TOP   # d31p: cab origin = its centre on the ground
        if o.name.startswith('taxi_'): f.x, f.y = next((x + cx, y + cy) for t_, x, y, *_ in txs if t_ is o)
        o.data.transform(Matrix.Translation(-f)); o.location = f; JOINED[iid][o.name] = o
    for o, x, y, rz, (a_, b_) in txs:   # d31p: straight kerb lane through the cab, parallel to its nearest path segment, 2 m inside the rim, stops short of colliders
        d_ = math.dist(a_, b_) or 1.0; ux, uy = (b_[0] - a_[0]) / d_, (b_[1] - a_[1]) / d_; ends = []
        for sg in (-1, 1):
            t = 0.0
            while t < 30 and inside_rr(x + sg * (t + 0.1) * ux, y + sg * (t + 0.1) * uy, HX - 2, HY - 2, RC - 2) and \
                    all(obb_d((x + sg * (t + 0.1 + 0.9 * TK) * ux, y + sg * (t + 0.1 + 0.9 * TK) * uy), c) > 0.75 for c in S['col'] if c[2] - c[5] < 1.5):
                t += 0.1
            ends.append([round(x + sg * t * ux + cx, 2), round(y + sg * t * uy + cy, 2)])
        lp_ = S.get('road_lane')   # d31r: brands cabs drive the street loop
        if lp_: ends = [[round(px + cx, 2), round(py + cy, 2)] for px, py in lp_]
        INFO.setdefault('taxis', []).append({'name': o.name, 'island': iid, 'x': round(x + cx, 3), 'y': round(y + cy, 3), 'rz': round(rz, 4), 'lane': ends, **({'loop': True} if lp_ else {})})
        log('taxi lane', o.name, len(ends), 'pts', ends[0], ends[-1], 'loop', bool(lp_))
    W = lambda x, y: [round(x + cx, 3), round(y + cy, 3)]
    for k, v in S['marks'].items():
        if k in PLACES:
            x, y, w_, d_, h_, z = v[:6]
            INFO['places'][k] = {'island': iid, 'x': W(x, y)[0], 'y': W(x, y)[1], 'z': round(z, 3), 'w': round(w_, 2), 'd': round(d_, 2), 'h': round(h_, 2),
                                 'pin': [*W(x, y), round(z + h_ + 1.6, 2)]}
            if len(v) > 6: INFO['places'][k]['door'] = W(*v[6])   # d31h: Minh Hien's door point
        elif k in ('home', 'how_i_work'):
            x, y, w_, d_, h_ = v[:5]   # kit_shop marks carry a 6th (floor z = TOP here)
            INFO['places'][k] = {'island': iid, 'x': W(x, y)[0], 'y': W(x, y)[1], 'z': TOP, 'w': w_, 'd': d_, 'h': h_, 'pin': [*W(x, y), round(TOP + h_ + 1.6, 2)]}
        elif k == 'lawns':
            pass
        elif k == 'lamps':   # s4: lantern centres for the page's soft glow halos (video tip: bloom on lit parts, faked cheaply)
            INFO.setdefault('lamps', []).extend([*W(x, y), round(z, 2)] for x, y, z in v)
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
    INFO['trees'] += [[round(x + cx, 2), round(y + cy, 2), round(r, 2)] for x, y, r in S['spots'] if r >= 1.0 and (x, y, r) not in S.get('tx_sp', [])]   # d31p: cabs move, not trees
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
    JOINT = mat('b_joint', '#A89880')   # i5: dark mortar between voussoirs and parapet blocks, like his stone arch bridge
    for i in range(n):
        t = (i + 0.5) / n; xx = x0 + L * t; slope = rise * math.pi / L * math.cos(math.pi * t); tl = -math.atan(slope)
        add(box2('bdeck', (xx, y, zf(t) - 0.2), (L / n + 0.03, 3.0, 0.44), S_LOW if i % 2 else S_SIDE, S_TOP, tilt=tl, bevel=0.03),
            box('bpave', (xx, y, zf(t) + 0.03), (L / n - 0.03, 1.7, 0.04), PAVE[i % 3], tilt=tl, bevel=0.0))   # i5: shorter slabs show dark joints
        for sy in (-1.05, 1.05):   # i5: camber: side slabs 1.5 cm lower than the crown
            add(box('bpave', (xx, y + sy, zf(t) + 0.015), (L / n - 0.03, 0.4, 0.04), PAVE[(i + 1) % 3], tilt=tl, bevel=0.0))
        for sy in (-1.35, 1.35):
            add(box2('bpar', (xx, y + sy, zf(t) + 0.32), (L / n + 0.03, 0.3, 0.62), S_SIDE if i % 2 else S_ALT, S_TOP, tilt=tl, bevel=0.03),
                box2('bcope', (xx, y + sy, zf(t) + 0.66), (L / n + 0.03, 0.42, 0.08), S_TOP, S_TOP, tilt=tl, bevel=0.02))
            if i:
                tj = i / n; add(box('bjoint', (x0 + L * tj, y + sy, zf(tj) + 0.32), (0.035, 0.32, 0.6), JOINT, tilt=-math.atan(rise * math.pi / L * math.cos(math.pi * tj)), bevel=0.0))
    for t in (0.0, 1.0):   # i5: end posts: plinth, two-tone shaft, cap slab, ball finial
        for sy in (-1.35, 1.35):
            px = x0 + L * t
            add(box2('bpil', (px, y + sy, TOP + 0.1), (0.62, 0.62, 0.2), S_LOW, S_TOP, bevel=0.03), box2('bpil', (px, y + sy, TOP + 0.6), (0.5, 0.5, 1.0), S_SIDE, S_TOP, bevel=0.04),
                box2('bpil', (px, y + sy, TOP + 1.15), (0.64, 0.64, 0.1), S_ALT, S_TOP, bevel=0.03), ball('bball', (px, y + sy, TOP + 1.36), 0.18, S_TOP, sub=1))
    for t in (0.22, 0.78):   # piers now rise to the deck so the arch springs from them
        add(box2('bpier', (x0 + L * t, y, -0.1), (0.9, 2.9, 2.2), S_LOW, S_TOP, bevel=0.06))
    pa, pb = x0 + L * 0.22 + 0.45, x0 + L * 0.78 - 0.45; c = (pb - pa) / 2; h = 0.55; R = (c * c + h * h) / (2 * h); zc = 0.5 + h - R; cx = (pa + pb) / 2
    th = math.asin(c / R); nv = 11
    for j in range(nv):   # i5: segmental arch of 11 voussoirs (keystone in S_TOP) on both faces + a dark barrel soffit
        a_ = -th + 2 * th * (j + 0.5) / nv; rm = R + 0.15; bx, bz = cx + rm * math.sin(a_), zc + rm * math.cos(a_); tw = 2 * th / nv * rm - 0.035
        for sy in (-1.5, 1.5):
            add(box2('bvous', (bx, y + sy, bz), (tw, 0.12, 0.3), S_TOP if j == nv // 2 else (S_SIDE if j % 2 else S_ALT), S_TOP, tilt=a_, bevel=0.015))
        add(box('bsoff', (cx + R * math.sin(a_), y, zc + R * math.cos(a_) + 0.03), (tw + 0.04, 2.9, 0.06), JOINT, tilt=a_, bevel=0.0))
    for sx in (pa + 0.3, pb - 0.3):   # spandrel blocks fill the haunches under the deck
        for sy in (-1.48, 1.48):
            add(box2('bspan', (sx, y + sy, 0.92), (0.6, 0.06, 0.36), S_SIDE, S_TOP, bevel=0.02))
    add(box('bkeel', (x0 + L / 2, y, zf(0.5) - 0.5), (1.4, 2.7, 0.3), STONE2, bevel=0.03))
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
# s2: boats dropped: the islands float in the sky (no water)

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
GLSM = bpy.data.materials.new('taxi_gloss'); GLSM.use_nodes = True; GLSM.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.35   # f1: differs from PALM so shrink dedup keeps it apart
GLOWM = bpy.data.materials.new('GlowMaterial'); GLOWM.use_nodes = True   # lamps + windows: the page lights these at dusk
gb = GLOWM.node_tree.nodes['Principled BSDF']; gb.inputs['Emission Color'].default_value = hexc('#FFCF8A'); gb.inputs['Emission Strength'].default_value = 0.25
glow_faces = 0
for o in VC:
    me = o.data
    alb = np.empty(len(me.loops) * 4, np.float32); me.color_attributes['alb'].data.foreach_get('color', alb); alb = alb.reshape(-1, 4)
    ao = np.empty(len(me.loops) * 4, np.float32); me.color_attributes['ao'].data.foreach_get('color', ao); ao = ao.reshape(-1, 4)[:, :1]
    soft = alb[:, 3:] < 0.99   # r8: soft-tagged faces (front_lift, side_lift, joints) keep a lighter AO (0.85..1) so the lattice stays bright
    col = alb.copy(); col[:, :3] *= np.where(soft, 0.85 + 0.15 * ao, 0.4 + 0.6 * ao); col[:, 3] = 1.0   # crevices tinted, not black
    me.color_attributes.remove(me.color_attributes['alb'])
    a = me.color_attributes['ao']; a.data.foreach_set('color', col.ravel()); a.name = 'Color'
    me.color_attributes.active_color = me.color_attributes['Color']
    kind = [(2 if 'taxi_gloss' in m.name else 1 if 'glow' in m.name.lower() else 0) if m else 0 for m in me.materials] or [0]   # 0 palette, 1 glow, 2 taxi gloss
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
    km = np.array(kind, np.int32)[np.clip(mi, 0, len(kind) - 1)]; flag = km == 1
    # d31: lit window panes keyed by their exact albedo too (the material tag was lost on joined statics: 0 window glow faces in the 31 Dec glbs)
    lt0 = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', lt0); fc = alb[lt0, :3]
    for hx_ in ('#F5D39A', '#FFCF8A'):
        km[np.all(np.abs(fc - np.array(hexc(hx_)[:3], np.float32)) < 0.03, axis=1)] = 1
        km[np.all(np.abs(fc - K._lin(np.array([int(hx_[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32))) < 0.03, axis=1)] = 1   # kit panes use kitlib's linear
    flag = km == 1
    me.materials.clear(); me.materials.append(PALM); me.materials.append(GLOWM); me.materials.append(GLSM)
    me.polygons.foreach_set('material_index', km); glow_faces += int(flag.sum())
    lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); lf = np.repeat(flag, lt)
    if lf.any():   # bld r5: lit panes/lamp heads skip the AO darkening, so they read as glowing swatches
        col[lf, :3] = alb[lf, :3]; a.data.foreach_set('color', col.ravel())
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
INFO['v'] = time.strftime('%Y%m%d%H%M')
assert all(i['tris'] < 80000 for i in INFO['islands']), 'island over 80k tris'
json.dump(INFO, open(os.path.join(OUT, 'island.json'), 'w'), indent=1)
log('DONE total tris', total)
