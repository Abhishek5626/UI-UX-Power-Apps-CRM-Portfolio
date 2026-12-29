# Floating-island world, stage 1: a raised cut-stone plinth (calm water is drawn by the page) holding my places.
#   blender -b --factory-startup -P island/island.py            (env ISL_SAMPLES, ISL_RES, ISL_PLACE_TRIS)
# Design language: island/DESIGN_LANGUAGE.md (flat matte colour per material, chunky bevelled forms, light does the work).
# Light = city.py's Cycles rig (sun 7.3 @ 4300 K, fill, sky #D8DADF x 0.13) so the page's real-time hero matches.
# Bakes: ground top -> one lightmap PNG (colour + light, AgX VHC display look); everything else -> per-corner vertex colour
# (scene-linear radiance x 0.5; the page multiplies by 2 and tone maps with the same patched AgX as rt/main.js).
# Out: island/assets/island_raw.glb + island/assets/island.json (place boxes for pins + walking).
import bpy, bmesh, os, sys, math, json, random, time
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'assets')
os.makedirs(OUT, exist_ok=True)
SAMPLES = int(os.environ.get('ISL_SAMPLES', 192))
RES = int(os.environ.get('ISL_RES', 2048))
PLACE_TRIS = int(os.environ.get('ISL_PLACE_TRIS', 26000))
T0 = time.time()
rnd = random.Random(7)
log = lambda *a: print('ISL %5.0fs' % (time.time() - T0), *a, flush=True)

HX, HY, RC = 30.0, 24.0, 6.0      # plinth half sizes + corner radius (m)
TOP = 1.0                          # paving height above the water (z = 0)
# key: (centre x, y, max footprint extent m)   hero landmark = My Studio, oversized
PLACES = {'my_studio': (0, 12.5, 17.5), 'my_work': (-19.5, 8.5, 12), 'say_hello': (19.5, 8.5, 12),
          'travel': (-19.5, -10.5, 12), 'nike': (19.5, -10.5, 12)}

# ---------------------------------------------------------------- scene, GPU, light (city.py rig)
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
sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'AgX'
for look in ('AgX - Very High Contrast', 'Very High Contrast'):
    try:
        sc.view_settings.look = look; break
    except TypeError:
        pass
sc.view_settings.exposure = -0.12
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.image_settings.color_depth = '8'


def hexc(h, a=1.0):
    h = h.lstrip('#'); s = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in s) + (a,)


w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = hexc('#D8DADF'); bg.inputs['Strength'].default_value = 0.13


def sun(name, loc, energy, angle, k=0, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'SUN'); l.energy, l.angle, l.color = energy, angle, color
    if k:
        l.use_temperature, l.temperature = True, k
    ob = bpy.data.objects.new(name, l); ob.location = loc
    ob.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(ob)


# low warm sun from the left (screen upper-left, camera looks north): long soft shadows to the right; fronts (south) still lit
sun('SUN', (-10.0, -5.5, 8.6), 7.3, math.radians(12), k=4300)
sun('FILL', (1.5, -1.5, 7.5), 1.3 * 1.045, math.radians(60), color=(1.0, 0.89, 0.75))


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


def box(name, c, s, m, rz=0.0, bevel=0.06):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((*s, 1)), verts=bm.verts)
    o = obj_from_bm(name, bm, m)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = min(bevel, min(s) * 0.3); b.segments = 2; b.limit_method = 'NONE'
        apply_mods(o)
    return o


def cyl(name, c, r, h, m, n=10, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, vec=Vector(c) + Vector((0, 0, h / 2)), verts=bm.verts)
    return obj_from_bm(name, bm, m)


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


def rrect(hx, hy, r, n_corner=10):
    """Rounded-rect outline points (ccw) + tangent angle."""
    pts = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        for i in range(n_corner + 1):
            a = math.radians(a0 + 90 * i / n_corner)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def along(pts, step):
    """Points every `step` m along a closed outline, with the tangent angle."""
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


# ---------------------------------------------------------------- places (rt/assets/src: one flat colour per material in a per-corner colour)
STATIC, TREES = [], []
info = {'places': {}, 'plinth': [HX, HY, RC], 'top': TOP}
for key, (px, py, ext) in PLACES.items():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(CITY, 'rt', 'assets', 'src', key + '.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    keep = []
    for o in new:
        nm = (o.name + ' ' + ' '.join(m.name for m in getattr(o.data, 'materials', []) if m)).lower()
        if o.type != 'MESH' or 'pin' in nm:
            bpy.data.objects.remove(o); continue
        keep.append(o)
    for o in keep:
        o.data.transform(o.matrix_world); o.matrix_world = Matrix(); o.parent = None
        ca = o.data.color_attributes
        cname = ca[0].name if len(ca) else None
        for i, m in enumerate(o.data.materials):   # one material per look: base (or emission) = the per-corner colour
            if not m:
                continue
            nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b is None or not cname:
                continue
            at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = cname
            for l in list(b.inputs['Base Color'].links):
                nt.links.remove(l)
            nt.links.new(at.outputs['Color'], b.inputs['Base Color'])
            b.inputs['Roughness'].default_value = 0.8; b.inputs['Metallic'].default_value = 0
            if 'glow' in m.name.lower():
                nt.links.new(at.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.0
            if 'glass' in m.name.lower() or 'water' in m.name.lower():
                b.inputs['Roughness'].default_value = 0.3
            try:
                b.inputs['Alpha'].default_value = 1.0
            except KeyError:
                pass
    o = join(keep, 'place_' + key)
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if tris > PLACE_TRIS * (1.7 if key == 'my_studio' else 1):
        d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = PLACE_TRIS * (1.7 if key == 'my_studio' else 1) / tris
        apply_mods(o)
    bb = [Vector(c) for c in o.bound_box]
    lo, hi = Vector([min(v[i] for v in bb) for i in range(3)]), Vector([max(v[i] for v in bb) for i in range(3)])
    s = ext / max(hi.x - lo.x, hi.y - lo.y)
    o.data.transform(Matrix.Translation((px, py, TOP - 0.04)) @ Matrix.Scale(s, 4) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    sz = (hi - lo) * s
    info['places'][key] = {'x': px, 'y': py, 'w': sz.x, 'd': sz.y, 'h': sz.z, 'scale': s}
    log('place', key, 'tris %d -> %d' % (tris, sum(len(p.vertices) - 2 for p in o.data.polygons)), 'scale %.2f' % s, 'size %.1f x %.1f x %.1f' % tuple(sz))
    STATIC.append(o)


def in_place(x, y, pad=0.8):
    return any(abs(x - p['x']) < p['w'] / 2 + pad and abs(y - p['y']) < p['d'] / 2 + pad for p in info['places'].values())


# ---------------------------------------------------------------- plinth: paving top (lightmapped), core, two courses of cut stone, a chunky kerb
STONE = mat('stone', '#CDBDA4'); STONE2 = mat('stone_dk', '#B9A88F'); KERB = mat('kerb', '#DCCDB5')
outline = rrect(HX, HY, RC)
# paving top: a 0.6 m grid (vertex AO needs the density), 1.5 m cut-stone tiles in three close creams
PAVE = [mat('pave1', '#E8DCC8'), mat('pave2', '#E2D4BD'), mat('pave3', '#EDE3D2')]
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=int(2 * HX / 0.6), y_segments=int(2 * HY / 0.6), size=1.0)
bmesh.ops.scale(bm, vec=(HX, HY, 1), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, 0, TOP), verts=bm.verts)


def inside_rr(x, y, hx, hy, r):
    qx, qy = abs(x) - hx + r, abs(y) - hy + r
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r < 0


bmesh.ops.delete(bm, geom=[f for f in bm.faces if not inside_rr(f.calc_center_median().x, f.calc_center_median().y, HX - 0.55, HY - 0.55, RC - 0.55)], context='FACES')
for f in bm.faces:
    c = f.calc_center_median(); tx, ty = math.floor((c.x + 0.2) / 1.5), math.floor(c.y / 1.2)
    f.material_index = (tx * 7 + ty * 13 + (tx * ty) % 5) % 3
GROUND = obj_from_bm('ground', bm)
for m in PAVE:
    GROUND.data.materials.append(m)
# core under the paving (hidden behind the stone courses; keeps light from leaking in)
bm = bmesh.new()
f = bm.faces.new([bm.verts.new((x, y, TOP - 0.02)) for x, y in rrect(HX - 0.4, HY - 0.4, RC - 0.4)])
r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, -(TOP + 0.8)), verts=[g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)])
STATIC.append(obj_from_bm('core', bm, STONE2))
blocks = []
for course, (z0, h, off) in enumerate(((-0.7, 0.85, 0.0), (0.15, 0.62, 0.5))):
    pts, d = along(rrect(HX - 0.05, HY - 0.05, RC), 1.55)
    for i, ((x, y), a) in enumerate(pts):
        j = (i + off) if course else i
        # stagger: second course shifts half a block along the tangent
        sx = x + math.cos(a) * d * 0.5 * course; sy = y + math.sin(a) * d * 0.5 * course
        blocks.append(box('blk', (sx, sy, z0 + h / 2), (d - 0.06, 0.9, h - 0.04), STONE if (i * 7 + course) % 5 else STONE2, rz=a, bevel=0.07))
pts, d = along(rrect(HX - 0.25, HY - 0.25, RC - 0.2), 1.25)
for (x, y), a in pts:   # kerb proud of the paving: every edge catches the sun
    blocks.append(box('kerb', (x, y, TOP + 0.12), (d - 0.05, 0.75, 0.42), KERB, rz=a, bevel=0.08))
STATIC.append(join(blocks, 'stonework'))

# ---------------------------------------------------------------- lawns (raised, mown stripes) and a rangoli at the plaza: real geometry, flat colours
LAWNS = [(-28.6, 16.5, -13.0, 22.4), (13.0, 16.5, 28.6, 22.4), (-28.6, -22.4, -11.0, -17.5), (11.0, -22.4, 28.6, -17.5),
         (-10.5, 1.5, -6.0, 5.0), (6.0, 1.5, 10.5, 5.0)]
PLAZA = (0.0, -4.5)
G1, G2, EDGE = mat('lawn1', '#5F9440'), mat('lawn2', '#6FA34A'), mat('lawn_edge', '#C9B89C')
LW = []
for (x0, y0, x1, y1) in LAWNS:
    LW.append(box('ledge', ((x0 + x1) / 2, (y0 + y1) / 2, TOP + 0.06), (x1 - x0, y1 - y0, 0.12), EDGE, bevel=0.05))
    n = max(1, round((x1 - x0 - 0.5) / 1.6)); sw = (x1 - x0 - 0.5) / n
    for i in range(n):
        LW.append(box('lawn', (x0 + 0.25 + sw * (i + 0.5), (y0 + y1) / 2, TOP + 0.16), (sw + 0.002, y1 - y0 - 0.5, 0.1), G1 if i % 2 else G2, bevel=0.0))
for i, (r, c) in enumerate(((4.0, '#C8473A'), (3.6, '#F2B43C'), (3.0, '#E4E0D6'), (2.2, '#D9487E'), (1.5, '#F08A2E'), (0.7, '#F7D46A'))):
    LW.append(cyl('rangoli', (PLAZA[0], PLAZA[1], TOP), r, 0.02 + i * 0.006, mat('rg%d' % i, c), n=48))
for k in range(8):
    a = k / 8 * 6.283
    LW.append(ball('petal', (PLAZA[0] + 2.6 * math.cos(a), PLAZA[1] + 2.6 * math.sin(a), TOP + 0.03), 0.42, mat('rg_petal', '#3E8C8A'), sub=1, sq=0.08))
STATIC.append(join(LW, 'lawns'))

# ---------------------------------------------------------------- trees: round blobs (greens, autumn, blossom), trunks
LEAF = [mat('leaf_g1', '#4E8A3A'), mat('leaf_g2', '#6E9F45'), mat('leaf_au', '#E2A13A'), mat('leaf_pk', '#E99CB4'), mat('leaf_g3', '#3F7A3F')]
BARK = mat('bark', '#6B4A33')
spots = []


def tree(x, y, s=1.0, leaf=None):
    leaf = leaf or rnd.choice(LEAF[:2] * 3 + LEAF[2:])
    parts = [cyl('trunk', (x, y, TOP), 0.2 * s, 1.9 * s, BARK, n=8, r2=0.13 * s)]
    for i in range(rnd.choice((5, 6, 7))):   # a lush round clump: one big core ball + smaller balls around and on top
        a = rnd.uniform(0, 6.28); d = 0 if i == 0 else rnd.uniform(0.7, 1.05) * s
        r = (1.35 if i == 0 else rnd.uniform(0.7, 0.95)) * s
        z = 2.8 if i == 0 else (rnd.uniform(3.3, 3.7) if i > 4 else rnd.uniform(2.3, 3.0))
        parts.append(ball('crown', (x + d * math.cos(a), y + d * math.sin(a), TOP + z * s), r, leaf, sub=2, sq=0.92))
    TREES.extend(parts); spots.append((x, y, 1.25 * s))


def free(x, y, r):
    return not in_place(x, y, r) and all(math.hypot(x - a, y - b) > r + c for a, b, c in spots) and abs(x) < HX - 1.5 and abs(y) < HY - 1.5


for (x0, y0, x1, y1) in LAWNS:
    for _ in range(90):
        x, y = rnd.uniform(x0 + 1.2, x1 - 1.2), rnd.uniform(y0 + 1.2, y1 - 1.2); s = rnd.uniform(0.85, 1.2)
        if free(x, y, 1.25 * s):
            tree(x, y, s)
for x, y in ((-27.5, -1.0), (27.5, -1.0), (-27.5, 4.0), (27.5, 4.0), (-8.5, 21.8), (8.5, 21.8)):
    if free(x, y, 1.5):
        tree(x, y, 1.0, LEAF[3] if x > 0 else LEAF[2])

# ---------------------------------------------------------------- props: lamps, benches, marigold planters, a chai stall, a pier
P = []
POST = mat('post', '#2F3B3A'); GLOW = mat('lamp_glow', '#FFD9A0', emit=6.0); WOOD = mat('wood', '#9A6A43'); SEAT = mat('seat', '#B5552F')
POT = mat('pot', '#B8643C'); MARI = mat('marigold', '#F29A1E'); MARI2 = mat('marigold2', '#F6C531'); AWN = mat('awning', '#C8473A')
AWN2 = mat('awning2', '#F4EBDD'); TEAL = mat('teal', '#2F7F7A'); BRASS = mat('brass', '#C99A3A')


def lamp(x, y):
    P.extend([cyl('lp', (x, y, TOP), 0.16, 0.25, POST, 8), cyl('lp', (x, y, TOP), 0.07, 3.1, POST, 8),
              box('lh', (x, y, TOP + 3.25), (0.42, 0.42, 0.12), POST, bevel=0.03), ball('lg', (x, y, TOP + 3.02), 0.2, GLOW, sub=1)])
    spots.append((x, y, 0.4))


def bench(x, y, rz=0.0):
    R_ = Matrix.Rotation(rz, 3, 'Z')
    at = lambda dx, dy, dz: Vector((x, y, TOP)) + R_ @ Vector((dx, dy, dz))
    P.extend([box('bs', at(0, 0, 0.45), (1.8, 0.5, 0.1), SEAT, rz, 0.03), box('bb', at(0, 0.24, 0.8), (1.8, 0.08, 0.42), SEAT, rz, 0.03)]
             + [box('bl', at(sx, 0, 0.22), (0.1, 0.5, 0.44), POST, rz, 0.02) for sx in (-0.75, 0.75)])
    spots.append((x, y, 1.0))


def planter(x, y):
    P.append(cyl('pt', (x, y, TOP), 0.55, 0.55, POT, 12, r2=0.65))
    for i in range(7):
        a = i / 7 * 6.28; d = 0 if i == 0 else 0.35
        P.append(ball('mg', (x + d * math.cos(a), y + d * math.sin(a), TOP + 0.68 + (0.1 if i == 0 else 0)), 0.2, MARI if i % 2 else MARI2, sub=1))
    spots.append((x, y, 0.7))


for x, y in ((-6.5, -9.5), (6.5, -9.5), (-6.5, 0.5), (6.5, 0.5), (-11.5, -16.0), (11.5, -16.0), (-11.5, 16.0), (11.5, 16.0), (0, -22.0)):
    if not in_place(x, y, 0.3):
        lamp(x, y)
for x, y, rz in ((-4.8, -4.5, -math.pi / 2), (4.8, -4.5, math.pi / 2), (0, 0.3, math.pi), (-9.0, -19.6, 0), (9.0, -19.6, 0)):
    bench(x, y, rz)
for x, y in ((-3.6, -8.6), (3.6, -8.6), (-3.6, -0.4), (3.6, -0.4), (-12.0, 1.2), (12.0, 1.2), (-26.5, -15.0), (26.5, -15.0)):
    if not in_place(x, y, 0.3):
        planter(x, y)
# chai stall by the plaza: counter, striped awning, a brass kettle, two stools
cx, cy = -8.0, -13.0
P += [box('cs', (cx, cy, TOP + 0.5), (2.6, 1.2, 1.0), TEAL, bevel=0.06), box('ct', (cx, cy, TOP + 1.04), (2.8, 1.35, 0.08), WOOD, bevel=0.03)]
P += [cyl('cp', (cx + sx, cy + 0.55, TOP), 0.05, 2.4, WOOD, 6) for sx in (-1.3, 1.3)]
for i in range(6):
    P.append(box('aw', (cx - 1.3 + 0.26 + i * 0.52, cy - 0.05, TOP + 2.45), (0.52, 1.9, 0.07), AWN if i % 2 == 0 else AWN2, rz=0, bevel=0.0))
P += [ball('kt', (cx + 0.6, cy, TOP + 1.25), 0.2, BRASS, sub=1), cyl('ks', (cx + 0.6, cy, TOP + 1.38), 0.05, 0.14, BRASS, 6)]
P += [cyl('st', (cx + sx, cy - 1.2, TOP), 0.22, 0.5, SEAT, 10) for sx in (-0.7, 0.7)]
spots.append((cx, cy, 2.0))
info['places']['chai'] = {'x': cx, 'y': cy, 'w': 2.8, 'd': 1.4, 'h': 2.5, 'scale': 1}
# pier off the south kerb + a moored boat (the page bobs it)
for i in range(9):
    P.append(box('pl', (0, -HY - 0.4 - i * 0.9, TOP - 0.15), (2.6, 0.82, 0.14), WOOD, bevel=0.03))
for sy in range(3):
    for sx in (-1.25, 1.25):
        P.append(cyl('pp', (sx, -HY - 1.2 - sy * 3.2, -0.6), 0.14, TOP + 0.6, WOOD, 8))
STATIC.append(join(P, 'props'))
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.01], context='VERTS')
bmesh.ops.transform(bm, matrix=Matrix.Diagonal((1.0, 2.4, 0.55, 1)), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, 0.45), verts=bm.verts)
boat = obj_from_bm('boat_hull', bm, mat('hull', '#2F6F8F'))
bseat = box('boat_seat', (0, 0, 0.42), (1.6, 0.4, 0.1), WOOD, bevel=0.02)
brim = box('boat_rim', (0, 0, 0.47), (0.12, 4.6, 0.08), mat('rim', '#F4EBDD'), bevel=0.02)
BOAT = join([boat, bseat, brim], 'boat')
BOAT.location = (4.2, -HY - 4.5, 0)

TREE = join(TREES, 'trees')
STATIC.append(GROUND)


# ---------------------------------------------------------------- bake: AO only (vertex colour), then COLOR_0 = flat albedo x AO
def albedo(o):
    """Per-corner linear albedo: places keep their own per-corner colour; everything else = its material's flat colour."""
    me = o.data; n = len(me.loops)
    out = np.ones((n, 4), np.float32)
    src = me.color_attributes[0] if (o.name.startswith('place_') and len(me.color_attributes)) else None
    if src is not None:
        buf = np.empty(len(src.data) * 4, np.float32); src.data.foreach_get('color', buf); buf = buf.reshape(-1, 4)
        if src.domain == 'POINT':
            vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi); buf = buf[vi]
        out[:] = buf
    else:
        cols = np.array([list(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value) if m and m.node_tree else [0.8] * 4
                         for m in me.materials] or [[0.8] * 4], np.float32)
        mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
        ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', ls)
        out[:] = cols[np.repeat(mi, ls)]
    out[:, 3] = 1
    return out


VC = [TREE, BOAT] + STATIC
ALB = {o.name: albedo(o) for o in VC}
sc.world.light_settings.distance = float(os.environ.get('ISL_AO_DIST', 1.6))
for o in VC:
    o.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER')
    o.data.color_attributes.active_color = o.data.color_attributes['ao']
for o in bpy.data.objects:
    o.select_set(o in VC)
bpy.context.view_layer.objects.active = TREE
t = time.time()
bpy.ops.object.bake(type='AO', target='VERTEX_COLORS', use_clear=True)
log('bake AO', len(VC), 'objects %.0fs' % (time.time() - t))

# ---------------------------------------------------------------- export: one white material, COLOR_0 = albedo x AO (gltf-transform palette/meshopt after)
WHITE = bpy.data.materials.new('PaletteMaterial')
for o in VC:   # colours per object, before the join (join order is not guaranteed)
    me = o.data; alb = ALB[o.name]
    a = me.color_attributes['ao']
    buf = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', buf); ao = buf.reshape(-1, 4)[:, :1]
    ao = 0.25 + 0.75 * ao   # keep crevices from going black (their aoShade is a tint, not black)
    col = alb.copy(); col[:, :3] *= ao
    for c in [c for c in me.color_attributes if c.name != 'ao']:
        me.color_attributes.remove(c)
    a = me.color_attributes['ao']; a.data.foreach_set('color', col.ravel()); a.name = 'Color'
    me.color_attributes.active_color = me.color_attributes['Color']
    me.materials.clear(); me.materials.append(WHITE)
STAT = join(STATIC, 'static')
for o in (STAT, TREE, BOAT):
    log(o.name, 'tris', sum(len(p.vertices) - 2 for p in o.data.polygons))
for o in list(bpy.data.objects):
    if o.type == 'LIGHT':
        bpy.data.objects.remove(o)
kw = dict(filepath=os.path.join(OUT, 'island_raw.glb'), export_format='GLB', export_apply=True, export_yup=True)
try:
    bpy.ops.export_scene.gltf(**kw, export_vertex_color='ACTIVE')
except TypeError:
    bpy.ops.export_scene.gltf(**kw)
info['trees'] = [[x, y, r] for x, y, r in spots]
json.dump(info, open(os.path.join(OUT, 'island.json'), 'w'), indent=1)
log('DONE', os.path.getsize(kw['filepath']) // 1024, 'KB')
