# Filler houses for city.py (v2, 28 Dec): a mix-and-match kit of quiet Indian-town houses/shops on the free lots.
# Parts (seeded): footprint terrace / villa / L-house / corner shop; roof gable (ridge x or y) / hip / flat + parapet /
# mono-pitch; walls render / brick (coursed) / timber; plinth + floor bands + coping; framed windows with sills, lintels,
# optional chajja (sunshade), grille or louvred shutters; panelled double door with frame, step, canopy, nameplate;
# shop = rolling shutter half up + signboard + awning; balconies with baluster rails; tiled pitched roofs (coursed tile
# material) with ridge cap, gutters + downpipe; flat terraces with Sintex-style water tank, AC units, washing line, pots,
# stair hut where it fits; wall-hung AC units; compound wall + pillars + gate, bougainvillea, potted plants.
# Repeated details (windows, AC, tank, pots, bougainvillea, washing lines, nameplates) are LINKED DUPLICATES of one mesh
# each (Cycles instances them): per-house unique geometry stays ~1-2k faces.
# HEIGHT RULE: every filler stays under MAX_H (city_fill sets it to lowest place - 0.45 = 5.06 m). A lot may rise to TALL_H
# (2-3 storeys, pitched roofs, roof life) only when tall_ok(): >= TALL_CLEAR m from every place plot centre and never in a
# place's screen column on the overview camera unless its base sits above that place's pin tip (i.e. clearly BEHIND it).
# Use:  spec = pick_spec(lot_w, lot_d, seed, avoid)   (avoid = set of combos of the neighbours)
#       root = make_filler(lot_w, lot_d, seed, location=(x, y, z), parent=ROOT)   root['combo'], root['h'], root['tall']
# Test sheet: blender -b -P fillers.py -- <abs out.png> [ortho_m cx cy WxH]   (12 seeds: 6 low + 6 tall, self-checks)
import math, random, sys, os
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground as G
from ground import mat, lin, PAVE_Z

WALLS = {'render': ('#9A938A', '#8F948C', '#9C8F86', '#8E939A', '#A09A88', '#94918B', '#A3957E', '#8F9A92'),
         'brick': ('#6C5850', '#655650', '#6E5E52'),
         'timber': ('#6A5A49', '#5E6A66', '#706A5E')}
ROOFS = ('#725A50', '#4C5157', '#6C7176', '#6B5B4E', '#5A4A44')
DOORS = ('#4F5E54', '#4A5668', '#6E4B44', '#7A6A4A', '#55504A', '#5B4E5E')
AWNS = ('#7E6A5A', '#5F6E6A', '#7A5E5E', '#6E6B58')
FOOT = ('terrace', 'villa', 'lhouse', 'shop')
MAX_H = 6.6          # cap for every filler (city_fill lowers it to the lowest place - 0.45)
TALL_H = 7.0         # cap for lots where tall_ok() holds
TALL_CLEAR = 18.0    # m from any place plot centre
PIN_TIP = 11.0       # m: overview pins are scaled 1.6x, tip ~11 m up
MU = G.TOWN_SCALE / G.ADULT_M
_M, _LIB = {}, {}
STATS = []   # one row per built filler: (h, tall, storeys, unique faces, instanced faces, parts); summary printed at exit


def _courses(m, width, row, mortar, lo, hi, mort_k, bump=0.0):
    """Multiply a brick-pattern grey into Base Color (rows along world z, bricks along x+y) + optional joint bump."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    bc = b.inputs['Base Color']
    src = bc.links[0].from_socket if bc.links else None
    xyz = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], xyz.inputs['Vector'])
    add = N.new('ShaderNodeMath'); add.operation = 'ADD'
    L.new(xyz.outputs['X'], add.inputs[0]); L.new(xyz.outputs['Y'], add.inputs[1])
    cmb = N.new('ShaderNodeCombineXYZ')
    L.new(add.outputs['Value'], cmb.inputs['X'])
    L.new(xyz.outputs['Z'], cmb.inputs['Y'])
    br = N.new('ShaderNodeTexBrick')
    L.new(cmb.outputs['Vector'], br.inputs['Vector'])
    for k, v in (('Scale', 1.0), ('Mortar Size', mortar * MU), ('Brick Width', width * MU), ('Row Height', row * MU)):
        br.inputs[k].default_value = v
    br.inputs['Color1'].default_value, br.inputs['Color2'].default_value = (lo,) * 3 + (1,), (hi,) * 3 + (1,)
    br.inputs['Mortar'].default_value = (mort_k,) * 3 + (1,)
    mul = N.new('ShaderNodeMixRGB')
    mul.blend_type, mul.inputs['Fac'].default_value = 'MULTIPLY', 1.0
    if src:
        L.new(src, mul.inputs['Color1'])
    else:
        mul.inputs['Color1'].default_value = bc.default_value
    L.new(br.outputs['Color'], mul.inputs['Color2'])
    L.new(mul.outputs['Color'], bc)
    if bump:
        bev = next(n for n in N if n.type == 'BEVEL')
        bp = N.new('ShaderNodeBump')
        bp.invert = True
        bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = bump, 0.003
        L.new(br.outputs['Fac'], bp.inputs['Height'])
        nl = bev.inputs['Normal'].links
        if nl:
            L.new(nl[0].from_socket, bp.inputs['Normal'])
        L.new(bp.outputs['Normal'], bev.inputs['Normal'])
    return m


def _mat(key):
    if key in _M and _M[key].name in bpy.data.materials:
        return _M[key]
    k, _, i = key.partition(':')
    i = int(i or 0)
    if k == 'render':
        m = mat('fl_render%d' % i, lin(WALLS['render'][i]), 0.85, bump=0.25, bscale=220, drift=0.08, dscale=2.0, fine=0.06, fscale=80, bevel=0.004)
    elif k == 'brick':   # v2: real coursing (23 x 7.5 cm, light mortar); sub-pixel at the overview, reads in close-ups
        m = _courses(mat('fl_brick%d' % i, lin(WALLS['brick'][i]), 0.9, bump=0.3, bscale=160, drift=0.12, dscale=1.2, fine=0.08, fscale=90,
                         bevel=0.004), 0.23, 0.075, 0.012, 0.9, 1.08, 1.45, bump=0.4)
    elif k == 'timber':
        m = mat('fl_timber%d' % i, lin(WALLS['timber'][i]), 0.8, bump=0.3, bscale=200, wood=True, drift=0.08, bevel=0.004)
    elif k == 'roof':    # v2: clay/cement tile courses (rows along z = constant height on any slope) + staggered seams
        m = _courses(mat('fl_roof%d' % i, lin(ROOFS[i]), 0.8, bump=0.3, bscale=120, drift=0.1, dscale=1.5, fine=0.08, fscale=60, bevel=0.004),
                     0.3, 0.16, 0.025, 0.94, 1.06, 0.62, bump=0.8)
    elif k == 'door':
        m = mat('fl_door%d' % i, lin(DOORS[i]), 0.6, bump=0.1, bevel=0.003)
    elif k == 'awn':
        m = mat('fl_awn%d' % i, lin(AWNS[i]), 0.9, bump=0.2, bscale=300, bevel=0.004, transl=0.1)
    elif k == 'glass':
        m = mat('fl_glass', lin('#36424C'), 0.18, bump=0.0, drift=0.15, dscale=0.8, bevel=0.002)
    elif k == 'trim':
        m = mat('fl_trim', lin('#B5AFA5'), 0.7, bump=0.1, bevel=0.003)
    elif k == 'flat':
        m = mat('fl_flatroof', lin('#7D7B76'), 0.95, bump=0.7, bscale=250, drift=0.1, fine=0.15, fscale=70, bevel=0.0)
    elif k == 'stone':
        m = mat('fl_stone', lin('#9E9A92'), 0.85, bump=0.3, bscale=200, fine=0.08, bevel=0.004)
    elif k == 'plinth':
        m = mat('fl_plinth', lin('#77736C'), 0.9, bump=0.4, bscale=180, fine=0.1, bevel=0.004)
    elif k == 'metal':
        m = mat('fl_metal', lin('#3E4144'), 0.5, bump=0.0, bevel=0.002)
    elif k == 'shutter':   # louvred window shutters
        m = _courses(mat('fl_shutter', lin('#66736F'), 0.7, bump=0.1, bevel=0.002), 9.0, 0.06, 0.008, 1.0, 1.0, 0.6)
    elif k == 'rshutter':  # shop rolling shutter ribs
        m = _courses(mat('fl_rshutter', lin('#8B8D8A'), 0.45, metallic=0.4, bump=0.0, bevel=0.002), 9.0, 0.08, 0.012, 1.0, 1.0, 0.55, bump=0.6)
    elif k == 'acbody':
        m = mat('fl_acbody', lin('#C4C2BC'), 0.45, bump=0.0, bevel=0.01)
    elif k == 'tank':      # black Sintex-style loft tank
        m = mat('fl_tank', lin('#36383A'), 0.55, bump=0.0, bevel=0.01)
    elif k == 'terracotta':
        m = mat('fl_pot', lin('#8A5C4A'), 0.85, bump=0.2, bscale=200, bevel=0.006)
    elif k == 'flower':    # bougainvillea, muted magenta
        m = mat('fl_flower', rand=[lin('#A2557A'), lin('#9A4F6C'), lin('#AE6585')], rough=0.8, bump=0.8, bscale=60, fine=0.2, fscale=25,
                island=True, transl=0.15)
    elif k == 'cloth':
        m = mat('fl_cloth', rand=[lin('#8E7FA0'), lin('#B49A62'), lin('#7C98A6'), lin('#A8746A'), lin('#C8C2B6')], rough=0.9, bump=0.1,
                island=True, transl=0.2)
    elif k == 'plate':
        m = mat('fl_plate', lin('#B8A67E'), 0.4, metallic=0.5, bump=0.0, bevel=0.002)
    elif k in ('hedge', 'shrub', 'mulch'):
        from blocks import mats   # the block kit's own greens: fillers read as part of the same gardens
        m = mats()[k]
    else:
        raise KeyError(key)
    _M[key] = m
    return m


# ---------------------------------------------------------------- instanced detail library (one mesh each, linked duplicates)
def _bx(bm, x0, y0, z0, x1, y1, z1, mi):
    v = [bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                   (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f]).material_index = mi


def _cyl(bm, x, y, z0, z1, r0, r1, n, mi, axis='z'):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r0, radius2=r1, depth=z1 - z0)
    vs = res['verts']
    for v in vs:
        c = v.co.copy()
        if axis == 'y':   # disc facing -y
            v.co = Vector((x + c.x, y + c.z, z0 + c.y))
        else:
            v.co = Vector((x + c.x, y + c.y, (z0 + z1) / 2 + c.z))
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = mi


def _ball(bm, x, y, z, r, mi, sq=1.0):
    vs = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)['verts']
    for v in vs:
        v.co = Vector((v.co.x + x, v.co.y + y, v.co.z * sq + z))
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = mi


def _lib(kind):
    """Mesh for a detail kind (built once per file). Window kinds: unit 1 x 1 m opening at u 0..1, z 0..1 on the wall plane
    y = 0, facing -y. Others: origin bottom centre, back on y = 0, facing -y."""
    me = _LIB.get(kind)
    if me is not None and me.name in bpy.data.meshes:
        return me
    bm = bmesh.new()
    if kind.startswith('win'):
        mats = ['trim', 'glass', 'metal', 'shutter']
        _bx(bm, 0, -0.03, 0, 1, 0, 1, 1)                                     # glass
        for a in ((-0.07, 0, 0, 1), (1, 0, 1.07, 1), (-0.07, 1, 1.07, 1.07), (-0.07, -0.07, 1.07, 0)):
            _bx(bm, a[0], -0.07, a[1], a[2], 0, a[3], 0)                       # frame
        _bx(bm, 0.48, -0.06, 0, 0.52, 0, 1, 0)                                 # mullion
        _bx(bm, 0, -0.05, 0.64, 1, 0, 0.67, 0)                                 # transom
        _bx(bm, -0.12, -0.16, -0.1, 1.12, 0, -0.03, 0)                         # sill
        if 'ch' in kind:
            _bx(bm, -0.2, -0.42, 1.12, 1.2, 0, 1.2, 0)                         # chajja (sunshade slab)
        else:
            _bx(bm, -0.1, -0.06, 1.07, 1.1, 0, 1.15, 0)                        # lintel
        if kind.startswith('win_b'):                                          # safety grille
            for u in (0.2, 0.4, 0.6, 0.8):
                _bx(bm, u - 0.012, -0.1, 0, u + 0.012, -0.075, 1, 2)
            for z in (0.33, 0.66):
                _bx(bm, 0, -0.1, z - 0.012, 1, -0.075, z + 0.012, 2)
        if kind.startswith('win_c'):                                          # louvred shutters, open
            _bx(bm, -0.55, -0.05, 0, -0.08, 0, 1, 3)
            _bx(bm, 1.08, -0.05, 0, 1.55, 0, 1, 3)
    elif kind == 'ac':    # split-AC outdoor unit on wall brackets
        mats = ['acbody', 'metal']
        _bx(bm, -0.4, -0.32, 0, 0.4, -0.02, 0.55, 0)
        _cyl(bm, -0.08, -0.33, 0.275, 0.295, 0.2, 0.2, 12, 1, axis='y')   # fan grille disc
        _bx(bm, -0.36, -0.36, -0.05, -0.32, 0, 0, 1)
        _bx(bm, 0.32, -0.36, -0.05, 0.36, 0, 0, 1)
    elif kind == 'tank':  # 1.0 m loft tank on a low steel stand
        mats = ['tank', 'metal']
        for x, y in ((-0.38, -0.38), (0.34, -0.38), (-0.38, 0.34), (0.34, 0.34)):
            _bx(bm, x, y, 0, x + 0.04, y + 0.04, 0.22, 1)
        _bx(bm, -0.42, -0.42, 0.22, 0.42, 0.42, 0.26, 1)
        _cyl(bm, 0, 0, 0.26, 1.0, 0.44, 0.42, 16, 0)
        for z in (0.5, 0.75):
            _cyl(bm, 0, 0, z, z + 0.04, 0.455, 0.455, 16, 0)
        _cyl(bm, 0, 0, 1.0, 1.08, 0.2, 0.17, 12, 0)
    elif kind in ('pot', 'pot2'):
        mats = ['terracotta', 'shrub', 'flower']
        _cyl(bm, 0, -0.2, 0, 0.3, 0.13, 0.17, 10, 0)
        if kind == 'pot':
            _ball(bm, 0, -0.2, 0.46, 0.23, 1, 0.85)
        else:
            _ball(bm, 0, -0.2, 0.5, 0.2, 1, 1.3)
            for dx, dz in ((-0.1, 0.62), (0.1, 0.55), (0.0, 0.75)):
                _ball(bm, dx, -0.3, dz, 0.08, 2)
    elif kind == 'bougain':   # clump spilling over a wall top / pillar, 1.5 w x 0.6 d x 1.1 h
        mats = ['flower', 'shrub']
        rng = random.Random(7)
        for k in range(14):
            x, z = rng.uniform(-0.7, 0.7), rng.uniform(0.0, 1.0)
            r = rng.uniform(0.16, 0.3) * (1.0 - 0.35 * abs(x) / 0.7)
            _ball(bm, x, -rng.uniform(0.1, 0.35), z + r * 0.5, r, 0 if k % 4 else 1)
    elif kind == 'wline':     # washing line: 2 poles, a line, 5 cloths
        mats = ['metal', 'cloth']
        for x in (-1.0, 0.96):
            _bx(bm, x, -0.02, 0, x + 0.04, 0.02, 1.35, 0)
        _bx(bm, -1.0, -0.006, 1.3, 1.0, 0.006, 1.312, 0)
        x = -0.85
        for w, h in ((0.32, 0.55), (0.4, 0.42), (0.26, 0.6), (0.38, 0.5), (0.3, 0.38)):
            _bx(bm, x, -0.012, 1.3 - h, x + w, 0.012, 1.3, 1)
            x += w + 0.06
    elif kind == 'plate':     # nameplate with a dark name strip
        mats = ['plate', 'metal']
        _bx(bm, -0.17, -0.025, 0, 0.17, 0, 0.21, 0)
        _bx(bm, -0.13, -0.032, 0.07, 0.13, -0.02, 0.14, 1)
    else:
        raise KeyError(kind)
    me = bpy.data.meshes.new('fl_lib_' + kind)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(_mat(m))
    if kind in ('pot', 'pot2', 'bougain'):
        for p in me.polygons:
            p.use_smooth = p.material_index != 0 or kind == 'bougain'
    _LIB[kind] = me
    return me


def tall_ok(x, y):
    """May a filler at lot centre (x, y) (city metres) rise to TALL_H? Away from every place and never in front of one /
    over its pin on the overview (screen u = (x+y)/sqrt2, ground v = (y-x)/sqrt2, larger v = further from the camera)."""
    try:
        import layout_plan as LP
    except ImportError:
        return False
    sE, cE = math.sin(LP.EL), math.cos(LP.EL)
    uf, vf = (x + y) / math.sqrt(2), (y - x) / math.sqrt(2)
    for n, (cx, cy), f, kind, scr in LP.PLACES:
        if math.hypot(x - cx, y - cy) < TALL_CLEAR:
            return False
        up, vp = (cx + cy) / math.sqrt(2), (cy - cx) / math.sqrt(2)
        if abs(uf - up) < 10.0 and (vf - vp) * sE < PIN_TIP * cE + 1.0:   # in its column: only clearly behind the pin tip
            return False
    return True


def pick_spec(lot_w, lot_d, seed, avoid=(), cap=None):
    """Deterministic part list for a lot; tries seed, seed+1000, ... until (footprint, roof, wall) is not in avoid."""
    for k in range(40):
        s = _spec(lot_w, lot_d, seed + 1000 * k, MAX_H if cap is None else cap)
        if s['combo'] not in avoid:
            return s
    return s


def _spec(lot_w, lot_d, seed, cap):
    rng = random.Random(seed)
    tall = cap >= 6.0
    ok = ['terrace'] + (['villa'] if lot_w >= 5.4 and lot_d >= 5.0 else []) + (['lhouse'] if lot_w >= 6.0 and lot_d >= 5.4 else []) + \
         (['shop'] if lot_w >= 5.0 else [])
    fp = rng.choice(ok)
    roof = rng.choice({'terrace': ('gable_y', 'mono', 'flat', 'gable_x', 'flat'), 'villa': ('hip', 'gable_x', 'hip', 'mono', 'flat'),
                       'lhouse': ('gable_x', 'hip', 'flat'), 'shop': ('flat', 'mono', 'gable_y', 'flat')}[fp])
    wall = rng.choice(('render', 'render', 'render', 'brick', 'timber') if fp != 'shop' else ('render', 'render', 'brick'))
    if tall:   # 2-3 storeys; 3 only under a flat roof (TALL_H)
        st = 3 if roof == 'flat' and fp in ('terrace', 'shop') and rng.random() < 0.5 else 2
    else:
        st = 2 if fp == 'terrace' else (1 if fp == 'villa' and rng.random() < 0.45 else 2 if fp != 'shop' else rng.choice((1, 2)))
        if roof != 'flat':
            st = 1   # under the low cap a pitched roof only fits over one storey
    return dict(fp=fp, roof=roof, wall=wall, st=st, combo=(fp, roof.split('_')[0], wall),
                wcol=rng.randrange(len(WALLS[wall])), rcol=rng.randrange(len(ROOFS)), dcol=rng.randrange(len(DOORS)),
                acol=rng.randrange(len(AWNS)), setback=rng.uniform(1.0, 1.5), door=rng.choice(('l', 'c', 'r')),
                ww=rng.uniform(0.8, 1.2), wh=rng.uniform(1.15, 1.45), gap=rng.uniform(0.7, 1.3),
                win=rng.choice(('win_a', 'win_b', 'win_c', 'win_b')), chajja=rng.random() < 0.55,
                balcony=st >= 2 and fp in ('villa', 'lhouse', 'terrace', 'shop') and rng.random() < 0.6,
                wbox=rng.random() < 0.3, awning=fp == 'shop' or rng.random() < 0.15, chimney=rng.random() < 0.2,
                front=rng.choice(('wall', 'wall', 'hedge', 'bed')), wing=rng.choice(('l', 'r')),
                ac=rng.choice((0, 1, 1, 2)), bougain=rng.random() < 0.55, wline=rng.random() < 0.6, seed=seed)


def make_filler(lot_w, lot_d, seed, location=(0, 0, PAVE_Z), parent=None, avoid=(), spec=None, tall=None):
    """Build one filler house on a lot_w x lot_d lot centred on location (metres, under parent; parent None = own MU root).
    tall None = tall_ok(location); True/False forces it (test sheet)."""
    if tall is None:
        tall = tall_ok(location[0], location[1])
    cap = max(MAX_H, TALL_H) if tall else MAX_H
    s = spec or pick_spec(lot_w, lot_d, seed, avoid, cap)
    rng = random.Random(s['seed'] * 7 + 3)
    root = G._root('FILLER', G.TOWN_SCALE, parent)
    root.location = location
    bms, parts = {}, {}
    insts = []

    def part(k, n=1):
        parts[k] = parts.get(k, 0) + n

    def bm_(key):
        if key not in bms:
            bms[key] = bmesh.new()
        return bms[key]

    def box(key, x0, y0, z0, x1, y1, z1):
        if x1 - x0 > 1e-3 and y1 - y0 > 1e-3 and z1 - z0 > 1e-3:
            G._prism(bm_(key), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

    def ext(key, poly, a0, a1, axis):
        """poly = (cross, z) points, extruded a0..a1 along axis 'x' or 'y'."""
        bm = bm_(key)
        cv = []
        for a in (a0, a1):
            cv.append([bm.verts.new((a, c, z) if axis == 'x' else (c, a, z)) for c, z in poly])
        from mathutils.geometry import tessellate_polygon
        for t in tessellate_polygon([[Vector((c, z, 0)) for c, z in poly]]):
            bm.faces.new([cv[0][i] for i in t])
            bm.faces.new([cv[1][i] for i in reversed(t)])
        n = len(poly)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((cv[0][i], cv[0][j], cv[1][j], cv[1][i]))

    def hull(key, pts):
        bm = bm_(key)
        vs = [bm.verts.new(p) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)

    def inst(kind, x, y, z, face='s', sc=(1, 1, 1)):
        """Linked duplicate; face 's' = faces -y, 'e' = faces +x."""
        ob = bpy.data.objects.new('fl_' + kind, _lib(kind))
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = root
        ob.location = (x, y, z)
        ob.rotation_euler = (0, 0, math.pi / 2 if face == 'e' else 0)
        ob.scale = sc
        insts.append(ob)
        part(kind.split('_')[0] if kind.startswith('win') else kind)
        return ob

    W = '%s:%d' % (s['wall'], s['wcol'])
    RF, DR, AW = 'roof:%d' % s['rcol'], 'door:%d' % s['dcol'], 'awn:%d' % s['acol']
    st = s['st']
    flat = s['roof'] == 'flat'
    pp = 0.3 if cap < 6.0 else 0.4   # parapet height
    roof_need = pp + 0.06 if flat else 0.71
    shop0 = 2.75 if s['fp'] == 'shop' else None
    while True:   # storey height: as tall as the cap allows, 2.15..2.7 m (shops: 2.75 m ground floor when it fits)
        fl = min(2.7 if cap >= 6.0 else 2.5, (cap - 0.15 - roof_need - (0.2 if st == 1 else 0)) / st)
        if fl >= (2.1 if st == 3 else 2.15) or st == 1:   # 3 storeys under TALL_H: 2.13 m each
            break
        st -= 1
    hs = [fl] * st
    if shop0 and sum(hs) - fl + shop0 <= cap - 0.15 - roof_need:
        hs[0] = shop0
    base = lambda j: 0.15 + sum(hs[:j])   # floor z of storey j
    eave = base(st) + (0.2 if st == 1 else 0.0)
    # footprint(s) inside the lot: front garden strip of `setback`, 0.3 m round the rest
    x0, x1 = -lot_w / 2 + 0.3, lot_w / 2 - 0.3
    yb = lot_d / 2 - 0.3
    yf = -lot_d / 2 + s['setback']
    if s['fp'] == 'terrace':
        w = min(x1 - x0, rng.uniform(4.3, 5.3))
        c = rng.uniform(x0 + w / 2, x1 - w / 2)
        rects = [(c - w / 2, yf, c + w / 2, yb, eave)]
    elif s['fp'] == 'villa':
        side = min(x1 - x0, yb - yf, rng.uniform(5.0, 6.6))
        c = rng.uniform(x0 + side / 2, x1 - side / 2)
        rects = [(c - side / 2, yb - side * 0.95, c + side / 2, yb, eave)]
    elif s['fp'] == 'lhouse':
        mw = (x1 - x0) * rng.uniform(0.55, 0.65)
        dd = (yb - yf) * rng.uniform(0.5, 0.6)
        lo = base(1) + 0.2 if st >= 2 else eave
        if s['wing'] == 'l':   # main bar at the back, a lower wing comes forward on one side
            rects = [(x0, yb - dd, x1, yb, eave), (x0, yf, x0 + (x1 - x0 - mw) + 0.6, yb - dd, lo)]
        else:
            rects = [(x0, yb - dd, x1, yb, eave), (x1 - (x1 - x0 - mw) - 0.6, yf, x1, yb - dd, lo)]
    else:
        rects = [(x0, yb - min(yb - yf, 6.0), x1, yb, eave)]
    o = 0.25   # roof overhang
    top = 0.0
    flat_roofs = []   # (a0, b0, a1, b1, e) of flat roofs: terrace life goes there

    def gutter(axis, at, l0, l1, z, down):
        """Eave gutter along axis at cross position `at`, from l0 to l1, top z; downpipe at l1 end when down."""
        if axis == 'x':
            box('metal', l0, at - 0.06, z - 0.1, l1, at + 0.06, z)
            if down:
                box('metal', l1 - 0.12, at - 0.04, 0.1, l1 - 0.04, at + 0.04, z - 0.1)
        else:
            box('metal', at - 0.06, l0, z - 0.1, at + 0.06, l1, z)
            if down:
                box('metal', at - 0.04, l0 + 0.04, 0.1, at + 0.04, l0 + 0.12, z - 0.1)
        part('gutter')

    for k, (a0, b0, a1, b1, e) in enumerate(rects):
        roof = s['roof'] if k == 0 else ('mono' if s['roof'] == 'flat' and e + 0.6 > cap else 'flat' if s['roof'] == 'flat' else s['roof'])
        if k == 1 and roof == 'gable_x':
            roof = 'gable_y'   # the wing's ridge runs front to back: its gable faces the street
        wdt, dpt = a1 - a0, b1 - b0
        # plinth band (darker, proud) + floor bands on the two visible faces
        box('plinth', a0 - 0.04, b0 - 0.04, 0, a1 + 0.04, b1, 0.55)
        nst_k = sum(1 for j in range(1, st) if base(j) < e - 0.5)
        for j in range(1, nst_k + 1):
            zb = base(j)
            box('trim', a0 - 0.04, b0 - 0.05, zb - 0.12, a1 + 0.05, b0, zb)
            box('trim', a1, b0, zb - 0.12, a1 + 0.05, b1, zb)
            part('band')
        if roof == 'flat':
            box(W, a0, b0, 0, a1, b1, e)
            box('flat', a0 + 0.18, b0 + 0.18, e, a1 - 0.18, b1 - 0.18, e + 0.04)
            for r in ((a0, b0, a1, b0 + 0.18), (a0, b1 - 0.18, a1, b1), (a0, b0, a0 + 0.18, b1), (a1 - 0.18, b0, a1, b1)):
                box(W, r[0], r[1], e, r[2], r[3], e + pp)
            box('trim', a0 - 0.05, b0 - 0.05, e + pp, a1 + 0.05, b0 + 0.21, e + pp + 0.06)   # coping, front + side lit edges
            box('trim', a1 - 0.21, b0 - 0.05, e + pp, a1 + 0.05, b1 + 0.03, e + pp + 0.06)
            box('trim', a0 - 0.06, b0 - 0.07, e - 0.14, a1 + 0.07, b0, e)                     # cornice band under the parapet
            box('trim', a1, b0, e - 0.14, a1 + 0.07, b1, e)
            # rainwater spout pipe down the front-east corner
            box('metal', a1 - 0.2, b0 - 0.08, 0.1, a1 - 0.12, b0 - 0.0, e + 0.1)
            part('downpipe')
            t = e + pp + 0.06
            flat_roofs.append((a0, b0, a1, b1, e))
        elif roof == 'mono':
            rise = max(0.4, min(0.9, dpt * 0.16, cap - 0.4 - e))
            ext(W, [(b0, 0), (b1, 0), (b1, e + rise), (b0, e)], a0, a1, 'x')
            sl = rise / dpt
            ext(RF, [(b0 - o, e - sl * o), (b1 + o, e + rise + sl * o), (b1 + o, e + rise + sl * o + 0.16), (b0 - o, e - sl * o + 0.16)],
                a0 - o, a1 + o, 'x')
            gutter('x', b0 - o + 0.02, a0 - o, a1 + o, e - sl * o, True)
            box('trim', a1 + o - 0.04, b0 - o, e - sl * o - 0.06, a1 + o + 0.02, b1 + o, e - sl * o + 0.16)   # barge board (rough)
            t = e + rise + sl * o + 0.16
        elif roof in ('gable_x', 'gable_y'):
            ax = 'x' if roof == 'gable_x' else 'y'
            c0, c1, l0, l1 = (b0, b1, a0, a1) if ax == 'x' else (a0, a1, b0, b1)
            half = (c1 - c0) / 2
            rise = max(0.55, min(1.4, half * rng.uniform(0.5, 0.68), cap - 0.25 - e))
            sl, cm, th = rise / half, (c0 + c1) / 2, 0.16
            box(W, a0, b0, 0, a1, b1, e)
            ext(W, [(c0, e), (c1, e), (cm, e + rise - 0.05)], l0, l1, ax)            # gable triangles
            ea = e - sl * o
            ext(RF, [(c0 - o, ea), (cm, e + rise), (c1 + o, ea), (c1 + o, ea + th), (cm, e + rise + th), (c0 - o, ea + th)],
                l0 - o, l1 + o, ax)
            ext('metal', [(cm - 0.09, e + rise + th - 0.04), (cm + 0.09, e + rise + th - 0.04), (cm, e + rise + th + 0.06)],
                l0 - o, l1 + o, ax)                                                   # ridge cap
            gutter(ax, c0 - o + 0.02, l0 - o, l1 + o, ea, True)
            gutter(ax, c1 + o - 0.02, l0 - o, l1 + o, ea, False)
            if ax == 'x':   # vent in the east gable
                box('metal', a1, (b0 + b1) / 2 - 0.2, e + rise * 0.3, a1 + 0.04, (b0 + b1) / 2 + 0.2, e + rise * 0.3 + 0.3)
            else:
                box('metal', (a0 + a1) / 2 - 0.2, b0 - 0.04, e + rise * 0.3, (a0 + a1) / 2 + 0.2, b0, e + rise * 0.3 + 0.3)
            t = e + rise + th + 0.06
        else:   # hip
            rise = max(0.6, min(1.3, min(wdt, dpt) / 2 * 0.55, cap - 0.1 - e))
            box(W, a0, b0, 0, a1, b1, e)
            ea, h = e - 0.12, min(wdt, dpt) / 2 + o
            if wdt >= dpt:
                ridge = [(a0 - o + h, (b0 + b1) / 2, e + rise), (a1 + o - h, (b0 + b1) / 2, e + rise)]
            else:
                ridge = [((a0 + a1) / 2, b0 - o + h, e + rise), ((a0 + a1) / 2, b1 + o - h, e + rise)]
            hull(RF, [(a0 - o, b0 - o, ea), (a1 + o, b0 - o, ea), (a1 + o, b1 + o, ea), (a0 - o, b1 + o, ea)] + ridge)
            gutter('x', b0 - o + 0.02, a0 - o, a1 + o, ea, True)
            gutter('y', a1 + o - 0.02, b0 - o, b1 + o, ea, False)
            t = e + rise
        part('roof')
        top = max(top, t)
        if k == 0 and s['chimney'] and roof not in ('flat',):
            cx = a1 - 0.9 if rng.random() < 0.5 else a0 + 0.9
            cy = b0 + dpt * 0.62
            box('brick:%d' % (s['wcol'] % 3) if s['wall'] != 'brick' else 'trim', cx - 0.25, cy - 0.25, e, cx + 0.25, cy + 0.25,
                min(t + 0.35, cap))
            top = max(top, min(t + 0.35, cap))
            part('chimney')

    # openings: only the south (-y) and east (+x) faces show (fixed az -45 camera). shortcut: N/W faces left blank, add if the camera turns
    ww, wh, gap = s['ww'], s['wh'], s['gap']
    wkind = s['win'] + ('_ch' if s['chajja'] else '')
    front = rects[1] if len(rects) > 1 else rects[0]
    door_done = False
    door_x = None
    ac_left = s['ac']

    for k, (a0, b0, a1, b1, e) in enumerate(rects):
        nst = sum(1 for j in range(st) if base(j) + 1.6 < e)
        for face, u0, u1, at in (('s', a0, a1, b0), ('e', b0, b1, a1)):
            if k == 0 and len(rects) > 1 and face == 's':
                u0, u1 = (front[2], a1) if s['wing'] == 'l' else (a0, front[0])   # main bar south face beside the wing
            L = u1 - u0
            if L < ww + 0.8:
                continue
            n = max(1, int((L - 0.6 + gap) / (ww + gap)))
            sp = (L - n * ww) / (n + 1)
            us = [u0 + sp + i * (ww + sp) for i in range(n)]
            ground_us = list(us)
            shopfront = False
            if face == 's' and rects[k] is front and not door_done:
                di = {'l': 0, 'c': n // 2, 'r': n - 1}[s['door']]
                if s['fp'] == 'shop':   # shopfront: rolling shutter half up over a wide opening + door, signboard, awning
                    g0, g1 = u0 + 0.3, u1 - 0.3
                    h0 = hs[0]
                    box('glass', g0, at - 0.06, 0.15, g1, at, h0 - 0.35)                       # dark shop interior
                    box('rshutter', g0, at - 0.1, h0 - 1.05, g1, at - 0.04, h0 - 0.35)          # shutter, half up
                    box('metal', g0 - 0.05, at - 0.2, h0 - 0.35, g1 + 0.05, at, h0 - 0.2)       # shutter box
                    for xx in (g0 - 0.06, g1):
                        box('trim', xx, at - 0.08, 0.15, xx + 0.06, at, h0 - 0.2)              # jambs
                    box('stone', g0 - 0.1, at - 0.5, 0, g1 + 0.1, at, 0.15)                     # shop step
                    box(AW, u0 + 0.15, at - 0.1, h0 - 0.12, u1 - 0.15, at, h0 + 0.42)          # signboard
                    box('trim', u0 + 0.1, at - 0.12, h0 - 0.16, u1 - 0.1, at, h0 - 0.12)
                    ext(AW, [(at, h0 - 0.22), (at - 1.0, h0 - 0.62), (at - 1.0, h0 - 0.7), (at, h0 - 0.3)], u0 + 0.3, u1 - 0.3, 'x')
                    for xx in (u0 + 0.35, u1 - 0.35):                                           # awning arms
                        box('metal', xx - 0.02, at - 1.0, h0 - 0.72, xx + 0.02, at, h0 - 0.67)
                    part('shopfront', 4)
                    door_x = (g0 + g1) / 2
                    shopfront = True
                else:
                    dx = us[di] + ww / 2 - 0.55
                    dz1 = min(2.3, hs[0] - 0.15)
                    for a in ((dx - 0.1, dx, 0.15, dz1 + 0.1), (dx + 1.1, dx + 1.2, 0.15, dz1 + 0.1), (dx - 0.1, dx + 1.2, dz1, dz1 + 0.1)):
                        box('trim', a[0], at - 0.09, a[2], a[1], at, a[3])                     # door frame
                    box(DR, dx, at - 0.05, 0.15, dx + 0.54, at, dz1)                           # two leaves
                    box(DR, dx + 0.56, at - 0.05, 0.15, dx + 1.1, at, dz1)
                    for lx in (dx + 0.08, dx + 0.64):                                          # raised panels
                        box(DR, lx, at - 0.075, 0.4, lx + 0.38, at - 0.05, 1.05)
                        box(DR, lx, at - 0.075, 1.25, lx + 0.38, at - 0.05, dz1 - 0.2)
                    box('metal', dx + 0.47, at - 0.11, 1.0, dx + 0.51, at - 0.05, 1.2)         # handle
                    box('stone', dx - 0.35, at - 0.7, 0, dx + 1.45, at, 0.15)                  # front step
                    box('stone', dx - 0.2, at - 0.95, 0, dx + 1.3, at - 0.7, 0.08)
                    box('trim', dx - 0.3, at - 0.6, dz1 + 0.18, dx + 1.4, at, dz1 + 0.28)      # door canopy (chajja)
                    inst('plate', dx + 1.42, at, 1.45)
                    for px in (dx - 0.32, dx + 1.42):
                        inst('pot' if rng.random() < 0.5 else 'pot2', px, at - 0.45, 0.15)
                    part('door')
                    door_x = dx + 0.55
                    del us[di]
                    ground_us = us
                door_done = True
            for j in range(nst):
                z0 = base(j) + (0.85 if j == 0 else 0.75)
                z1 = min(z0 + wh, (base(j + 1) if j + 1 < st else e) - 0.35)
                if z1 - z0 < 0.6 or (shopfront and j == 0):
                    continue
                row = ground_us if j == 0 else ([u0 + sp + i * (ww + sp) for i in range(n)])
                for u in row:
                    if face == 's':
                        inst(wkind, u, at, z0, 's', (ww, 1, z1 - z0))
                    else:
                        inst(wkind, at, u, z0, 'e', (ww, 1, z1 - z0))
                    if s['wbox'] and face == 's' and j == 0 and not shopfront:
                        box('stone', u - 0.05, at - 0.32, z0 - 0.34, u + ww + 0.05, at - 0.16, z0 - 0.12)
                        box('hedge', u, at - 0.3, z0 - 0.12, u + ww, at - 0.18, z0 + 0.04)
                        part('windowbox')
                # wall-hung split AC beside an upper window (east face first, then south)
                if ac_left and j >= 1 and row and (face == 'e' or ac_left > 1):
                    u = row[-1] + ww + 0.25 if row[-1] + ww + 1.15 < u1 else row[0] - 1.05
                    if u > u0 + 0.1:
                        if face == 's':
                            inst('ac', u + 0.4, at, z0 - 0.1, 's')
                        else:
                            inst('ac', at, u + 0.4, z0 - 0.1, 'e')
                        ac_left -= 1
            if s['awning'] and s['fp'] != 'shop' and face == 's' and ground_us:
                u = ground_us[0]
                ext(AW, [(at, 2.5), (at - 0.7, 2.1), (at - 0.7, 2.03), (at, 2.42)], u - 0.15, u + ww + 0.15, 'x')
                part('awning')
            # balconies with baluster rails on the main block's south face, one per upper storey (alternating storeys on 3)
            if s['balcony'] and k == 0 and face == 's' and nst >= 2 and L > 2.6:
                bw = min(2.6, L - 0.6)
                bx = u0 + (L - bw) / 2
                for j in range(1, nst, 1 if nst < 3 else 2):
                    zb = base(j)
                    box('trim', bx, at - 0.9, zb - 0.15, bx + bw, at, zb)                     # slab
                    box('metal', bx, at - 0.9, zb + 0.9, bx + bw, at - 0.85, zb + 0.95)        # top rail
                    for yy0, yy1 in ((at - 0.9, at - 0.85),):
                        nb = int(bw / 0.13)
                        for q in range(nb + 1):
                            xx = bx + q * bw / nb
                            box('metal', xx - 0.012, yy0, zb, xx + 0.012, yy1, zb + 0.9)       # balusters
                    for xx in (bx, bx + bw - 0.04):                                            # side rails
                        box('metal', xx, at - 0.9, zb + 0.9, xx + 0.04, at, zb + 0.95)
                        for q in range(1, 6):
                            box('metal', xx + 0.008, at - 0.9 + q * 0.15, zb, xx + 0.032, at - 0.88 + q * 0.15, zb + 0.9)
                    inst('pot2' if rng.random() < 0.5 else 'pot', bx + 0.3, at - 0.55, zb)
                    if s['bougain'] and j == 1:
                        inst('bougain', bx + bw - 0.5, at - 0.82, zb + 0.55, 's', (0.7, 0.8, 0.75))
                    part('balcony')
    # terrace life on flat roofs (only what fits under the cap): tank, AC units, washing line, pots, stair hut
    for a0, b0, a1, b1, e in flat_roofs:
        fz = e + 0.04
        room = cap - fz
        if room >= 0.85:
            tz = min(1.0, room - 0.08) / 1.08
            hut = room >= 2.15 and (a1 - a0) > 4.0 and (b1 - b0) > 4.0
            if hut:   # stair hut (mumty) at the back-west corner with its door to the south
                hx0, hy0, hh = a0 + 0.2, b1 - 2.3, min(2.1, room - 0.05)
                box(W, hx0, hy0, fz, hx0 + 1.9, b1 - 0.2, fz + hh)
                box('trim', hx0 - 0.05, hy0 - 0.05, fz + hh - 0.08, hx0 + 1.95, b1 - 0.15, fz + hh)
                box(DR, hx0 + 0.5, hy0 - 0.04, fz, hx0 + 1.3, hy0, fz + 1.85)
                part('stairhut')
                top = max(top, fz + hh)
                tx, ty = hx0 + 2.5, b1 - 0.75
            else:
                tx, ty = a0 + 0.75, b1 - 0.75
            inst('tank', tx, ty, fz, 's', (1, 1, tz))
            top = max(top, fz + 1.08 * tz)
        if room >= 0.6:
            inst('ac', a1 - 0.7, b0 + 1.2, fz + 0.02, 'e' if rng.random() < 0.5 else 's')
            top = max(top, fz + 0.6)
        if room >= 1.4 and s['wline'] and (a1 - a0) > 3.2:
            inst('wline', (a0 + a1) / 2 + 0.3, (b0 + b1) / 2, fz)
            top = max(top, fz + 1.35)
        if room >= 0.75:
            for q in range(rng.randint(1, 3)):
                inst('pot' if q % 2 else 'pot2', a0 + 0.6 + q * 0.7, b0 + 0.55, fz)
            top = max(top, fz + 0.72)
    # front: compound wall + gate pillars + gate (Indian), or hedge / bed; shops keep open paving
    gy0, gy1 = -lot_d / 2 + 0.1, front[1] - (0.95 if s['fp'] != 'shop' else 1.25)
    lx0, lx1 = -lot_w / 2 + 0.15, lot_w / 2 - 0.15
    if s['fp'] != 'shop' and gy1 - gy0 > 0.3:
        gx = door_x if door_x is not None else 0.0
        if s['front'] == 'wall':
            for w0, w1 in ((lx0, gx - 0.8), (gx + 0.8, lx1)):
                if w1 - w0 > 0.2:
                    box(W, w0, gy0, 0, w1, gy0 + 0.14, 0.8)
                    box('trim', w0 - 0.02, gy0 - 0.02, 0.8, w1 + 0.02, gy0 + 0.16, 0.86)
            for px in (gx - 0.8, gx + 0.6):
                box(W, px, gy0 - 0.04, 0, px + 0.2, gy0 + 0.18, 1.1)
                box('trim', px - 0.03, gy0 - 0.07, 1.1, px + 0.23, gy0 + 0.21, 1.17)
            for q in range(9):   # gate bars
                xx = gx - 0.6 + q * 1.2 / 8
                box('metal', xx - 0.012, gy0 + 0.05, 0.05, xx + 0.012, gy0 + 0.08, 1.0)
            box('metal', gx - 0.6, gy0 + 0.05, 0.95, gx + 0.6, gy0 + 0.08, 1.0)
            box('metal', gx - 0.6, gy0 + 0.05, 0.05, gx + 0.6, gy0 + 0.08, 0.1)
            part('compound_wall'); part('gate')
            if s['bougain']:
                inst('bougain', gx + 1.5 if gx + 2.3 < lx1 else gx - 1.5, gy0 + 0.6, 0.55)
            for g0, g1 in ((lx0 + 0.2, gx - 1.0), (gx + 1.0, lx1 - 0.2)):   # bed behind the wall
                if g1 - g0 > 0.8 and gy1 - (gy0 + 0.2) > 0.3:
                    box('mulch', g0, gy0 + 0.2, 0, g1, gy1, 0.06)
                    t = g0 + 0.3
                    while t < g1 - 0.3:
                        r = rng.uniform(0.2, 0.32)
                        bm = bm_('shrub')
                        vs = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)['verts']
                        for v in vs:
                            v.co = Vector((v.co.x + t, v.co.y + (gy0 + 0.2 + gy1) / 2, v.co.z * 0.8 + 0.06 + r * 0.55))
                        t += 2 * r + rng.uniform(0.1, 0.4)
        else:
            for g0, g1 in ((x0 + 0.1, front[0] + 0.6), (front[2] - (front[2] - front[0]) * 0.45, x1 - 0.1)):
                if g1 - g0 < 0.8:
                    continue
                if s['front'] == 'hedge':
                    box('hedge', g0, gy0, 0, g1, min(gy1, gy0 + 0.45), 0.55)
                else:
                    box('mulch', g0, gy0, 0, g1, gy1, 0.06)
                    t = g0 + 0.35
                    while t < g1 - 0.3:
                        r = rng.uniform(0.22, 0.36)
                        bm = bm_('shrub')
                        vs = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)['verts']
                        for v in vs:
                            v.co = Vector((v.co.x + t, v.co.y + (gy0 + gy1) / 2, v.co.z * 0.8 + 0.06 + r * 0.55))
                        t += 2 * r + rng.uniform(0.05, 0.3)
            part('garden')
            if s['bougain']:
                inst('bougain', front[2] - 0.6, front[1] - 0.05, 0.0, 's', (0.8, 0.8, 1.4))
    elif s['fp'] == 'shop':
        for q in range(2):
            inst('pot', (door_x or 0) + (-1.0 if q else 1.0) * (front[2] - front[0]) / 2.6, front[1] - 0.7, 0.15)
    faces = 0
    for key, bm in bms.items():
        ob = G._finish('filler_' + key.replace(':', ''), bm, _mat(key), root)
        faces += len(ob.data.polygons)
        if key == 'shrub':
            for p in ob.data.polygons:
                p.use_smooth = True
    root['combo'] = '|'.join(s['combo'])
    root['h'] = top
    root['tall'] = bool(tall)
    root['st'] = st
    root['faces'] = faces                                         # unique geometry
    root['faces_inst'] = sum(len(i.data.polygons) for i in insts)  # instanced (shared meshes)
    root['parts'] = sum(parts.values())
    root['part_kinds'] = len(parts)
    STATS.append((top, bool(tall), st, faces, root['faces_inst'], root['parts']))
    return root


def _summary():
    if len(STATS) < 2:
        return
    n = len(STATS)
    t = [r for r in STATS if r[1]]
    print('FILLERS summary n %d | tall %d (max %.2f m) | low max %.2f m (cap %.2f) | storeys %s | unique faces %d (%.0f/house) | '
          'instanced faces %d | parts/house %.1f' % (n, len(t), max([r[0] for r in t] or [0]), max([r[0] for r in STATS if not r[1]] or [0]),
          MAX_H, {k: sum(1 for r in STATS if r[2] == k) for k in (1, 2, 3)}, sum(r[3] for r in STATS), sum(r[3] for r in STATS) / n,
          sum(r[4] for r in STATS), sum(r[5] for r in STATS) / n), flush=True)


import atexit
atexit.register(_summary)


if __name__ == '__main__':   # test sheet: 12 lots in a 4 x 3 grid (front 6 = low cap 5.06 m, back 6 = tall), city rig
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != 'CPU'
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = 'GPU', 16, True
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Very High Contrast'
    except TypeError:
        pass
    sc.view_settings.exposure = -0.12
    MAX_H = 5.06   # as in the city (lowest place 5.51 - 0.45)
    ROOT = bpy.data.objects.new('city', None); sc.collection.objects.link(ROOT); ROOT.scale = (MU,) * 3
    rng = random.Random(5)
    lots, combos, hs, rows = [], [], [], []
    for i in range(12):
        cx, cy = (i % 4 - 1.5) * 11.0, (i // 4 - 1) * 10.0
        lw, ld = rng.uniform(5.2, 8.4), rng.uniform(4.8, 7.2)
        G.make_pavement((cx - lw / 2 - 0.8, cy - ld / 2 - 0.8, cx + lw / 2 + 0.8, cy + ld / 2 + 0.8), parent=ROOT)
        tall = i >= 6   # back half tall (behind on screen), front half low
        r = make_filler(lw, ld, 11 + i * 37, (cx, cy, PAVE_Z), ROOT, avoid=set(combos), tall=tall)
        combos.append(tuple(r['combo'].split('|'))); hs.append(r['h'])
        rows.append((i, r['combo'], r['st'], r['tall'], round(r['h'], 2), r['parts'], r['part_kinds'], r['faces'], r['faces_inst']))
        assert r['h'] <= (TALL_H if tall else MAX_H) + 0.01, (i, r['h'], tall)
    for row in rows:
        print('FILLERS house', row)
    tot_u, tot_i = sum(r[7] for r in rows), sum(r[8] for r in rows)
    print('FILLERS combos', combos)
    print('FILLERS heights m %.2f..%.2f | unique faces %d (%.0f/house) | instanced faces %d | parts/house %.1f' %
          (min(hs), max(hs), tot_u, tot_u / 12, tot_i, sum(r[5] for r in rows) / 12))
    assert len(set(combos)) == 12, combos
    assert 3.0 <= min(hs), hs
    gp = bpy.data.meshes.new('gnd'); bm = bmesh.new()
    G._prism(bm, [(-30, -22), (30, -22), (30, 22), (-30, 22)], -0.02, 0.0); bm.to_mesh(gp)
    g = bpy.data.objects.new('gnd', gp); g.parent = ROOT; sc.collection.objects.link(g)
    gp.materials.append(mat('gnd', lin('#8A8A84'), 0.9))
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
    cd = bpy.data.cameras.new('cam'); cd.type, cd.ortho_scale, cd.clip_end = 'ORTHO', (float(argv[1]) if len(argv) > 1 else 58) * MU, 600
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam)
    cam.location = Vector(((float(argv[2]) if len(argv) > 2 else 0) * MU, (float(argv[3]) if len(argv) > 3 else 0) * MU, 1.0 * MU)) + VIEW * 200
    cam.rotation_euler = (-VIEW).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    res = argv[4].split('x') if len(argv) > 4 else (400, 300)
    sc.render.resolution_x, sc.render.resolution_y = int(res[0]), int(res[1])
    if argv:
        sc.render.filepath = argv[0]
        bpy.ops.render.render(write_still=True)
