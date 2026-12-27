# Filler houses for city.py: a mix-and-match kit of small, quiet houses/shops that replace the PLACEHOLDER_ boxes.
# Parts (seeded): footprint terrace / villa / L-house / corner shop; roof gable (ridge x or y) / hip / flat + parapet /
# mono-pitch; walls render / brick / timber; window rhythm, door spot + colour, awning, balcony, window boxes, chimney;
# each house sits on its own lot with a front step + a small front garden (hedge or bed). Muted palette, 3-7 m tall:
# the user places stay taller and brighter. Built in metres, front = -Y (faces the sun and camera like every place).
# One object per material per house (cheap: ~200-600 faces a house).
# Use:  spec = pick_spec(lot_w, lot_d, seed, avoid)   (avoid = set of combos of the neighbours)
#       root = make_filler(lot_w, lot_d, seed, location=(x, y, z), parent=ROOT)   root['combo'], root['h']
# Test sheet: blender -b -P fillers.py -- <abs out.png>   (12 seeds, self-check that no two share footprint+roof+wall)
import math, random, sys, os
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground as G
from ground import mat, lin, PAVE_Z

WALLS = {'render': ('#9A938A', '#8F948C', '#9C8F86', '#8E939A', '#A09A88', '#94918B'),
         'brick': ('#6C5850', '#655650', '#6E5E52'),
         'timber': ('#6A5A49', '#5E6A66', '#706A5E')}
ROOFS = ('#725A50', '#4C5157', '#6C7176', '#6B5B4E', '#5A4A44')
DOORS = ('#4F5E54', '#4A5668', '#6E4B44', '#7A6A4A', '#55504A', '#5B4E5E')
AWNS = ('#7E6A5A', '#5F6E6A', '#7A5E5E', '#6E6B58')
FOOT = ('terrace', 'villa', 'lhouse', 'shop')
MAX_H = 6.6
_M = {}


def _mat(key):
    if key in _M and _M[key].name in bpy.data.materials:
        return _M[key]
    k, _, i = key.partition(':')
    i = int(i or 0)
    if k == 'render':
        m = mat('fl_render%d' % i, lin(WALLS['render'][i]), 0.85, bump=0.25, bscale=220, drift=0.08, dscale=2.0, fine=0.06, fscale=80, bevel=0.004)
    elif k == 'brick':
        # shortcut: no coursing pattern (a 7.5 cm course is under 1 px at the overview), add one for close-ups
        m = mat('fl_brick%d' % i, lin(WALLS['brick'][i]), 0.9, bump=0.6, bscale=160, drift=0.12, dscale=1.2, fine=0.14, fscale=90,
                pores=0.3, pscale=60, bevel=0.004)
    elif k == 'timber':
        m = mat('fl_timber%d' % i, lin(WALLS['timber'][i]), 0.8, bump=0.3, bscale=200, wood=True, drift=0.08, bevel=0.004)
    elif k == 'roof':
        m = mat('fl_roof%d' % i, lin(ROOFS[i]), 0.8, bump=0.5, bscale=120, drift=0.1, dscale=1.5, fine=0.1, fscale=60, bevel=0.004)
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
    elif k == 'metal':
        m = mat('fl_metal', lin('#3E4144'), 0.5, bump=0.0, bevel=0.002)
    elif k in ('hedge', 'shrub', 'mulch'):
        from blocks import mats   # the block kit's own greens: fillers read as part of the same gardens
        m = mats()[k]
    else:
        raise KeyError(key)
    _M[key] = m
    return m


def pick_spec(lot_w, lot_d, seed, avoid=()):
    """Deterministic part list for a lot; tries seed, seed+1000, ... until (footprint, roof, wall) is not in avoid."""
    for k in range(40):
        s = _spec(lot_w, lot_d, seed + 1000 * k)
        if s['combo'] not in avoid:
            return s
    return s


def _spec(lot_w, lot_d, seed):
    rng = random.Random(seed)
    ok = ['terrace'] + (['villa'] if lot_w >= 5.4 and lot_d >= 5.0 else []) + (['lhouse'] if lot_w >= 6.0 and lot_d >= 5.4 else []) + \
         (['shop'] if lot_w >= 5.0 else [])
    fp = rng.choice(ok)
    roof = rng.choice({'terrace': ('gable_y', 'mono', 'flat', 'gable_x'), 'villa': ('hip', 'gable_x', 'hip', 'mono'),
                       'lhouse': ('gable_x', 'hip', 'flat'), 'shop': ('flat', 'mono', 'gable_y')}[fp])
    wall = rng.choice(('render', 'render', 'render', 'brick', 'timber') if fp != 'shop' else ('render', 'render', 'brick'))
    st = 2 if fp == 'terrace' else (1 if fp == 'villa' and rng.random() < 0.45 else 2 if fp != 'shop' else rng.choice((1, 2)))
    if roof != 'flat' and st == 2 and rng.random() < 0.3:
        st = 1   # some low 1-storey cottages under a pitched roof
    if (fp == 'shop' and roof != 'flat') or (MAX_H < 6.0 and (fp == 'shop' or roof != 'flat')):
        st = 1   # 2-storey shops keep a flat roof: a pitched one would pass MAX_H
    return dict(fp=fp, roof=roof, wall=wall, st=st, combo=(fp, roof.split('_')[0], wall),
                wcol=rng.randrange(len(WALLS[wall])), rcol=rng.randrange(len(ROOFS)), dcol=rng.randrange(len(DOORS)),
                acol=rng.randrange(len(AWNS)), setback=rng.uniform(1.0, 1.5), door=rng.choice(('l', 'c', 'r')),
                ww=rng.uniform(0.8, 1.25), wh=rng.uniform(1.15, 1.5), gap=rng.uniform(0.7, 1.4),
                balcony=st == 2 and fp in ('villa', 'lhouse', 'terrace') and rng.random() < 0.4,
                wbox=rng.random() < 0.4, awning=fp == 'shop' or rng.random() < 0.15, chimney=rng.random() < 0.45,
                garden=rng.choice(('hedge', 'bed', 'bed', 'none')), wing=rng.choice(('l', 'r')), seed=seed)


def make_filler(lot_w, lot_d, seed, location=(0, 0, PAVE_Z), parent=None, avoid=(), spec=None):
    """Build one filler house on a lot_w x lot_d lot centred on location (metres, under parent; parent None = own MU root)."""
    s = spec or pick_spec(lot_w, lot_d, seed, avoid)
    rng = random.Random(s['seed'] * 7 + 3)
    root = G._root('FILLER', G.TOWN_SCALE, parent)
    root.location = location
    bms = {}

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

    W = '%s:%d' % (s['wall'], s['wcol'])
    RF, DR, AW = 'roof:%d' % s['rcol'], 'door:%d' % s['dcol'], 'awn:%d' % s['acol']
    st = s['st']
    low = MAX_H < 6.0   # city cap under the lowest place (Nike 5.5 m): flat 2-storey houses get 2.3 + 2.25 m storeys, 0.3 m parapet (top 5.06 m)
    fl = 2.9 if s['fp'] == 'shop' else (2.3 if low and st == 2 else 2.5)
    fl1 = 2.25 if low else fl
    pp = 0.3 if low else 0.38   # parapet height
    base = lambda j: 0.15 + (fl + (j - 1) * fl1 if j else 0.0)   # floor z of storey j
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
        lo = base(1) + 0.2 if st == 2 else eave
        if s['wing'] == 'l':   # main bar at the back, a lower wing comes forward on one side
            rects = [(x0, yb - dd, x1, yb, eave), (x0, yf, x0 + (x1 - x0 - mw) + 0.6, yb - dd, lo)]
        else:
            rects = [(x0, yb - dd, x1, yb, eave), (x1 - (x1 - x0 - mw) - 0.6, yf, x1, yb - dd, lo)]
    else:
        rects = [(x0, yb - min(yb - yf, 6.0), x1, yb, eave)]
    o = 0.25   # roof overhang
    top = 0.0
    for k, (a0, b0, a1, b1, e) in enumerate(rects):
        roof = s['roof'] if k == 0 else ('mono' if s['roof'] == 'flat' else s['roof'])
        if k == 1 and roof == 'gable_x':
            roof = 'gable_y'   # the wing's ridge runs front to back: its gable faces the street
        wdt, dpt = a1 - a0, b1 - b0
        if roof == 'flat':
            box(W, a0, b0, 0, a1, b1, e)
            box('flat', a0 + 0.18, b0 + 0.18, e, a1 - 0.18, b1 - 0.18, e + 0.04)
            for r in ((a0, b0, a1, b0 + 0.18), (a0, b1 - 0.18, a1, b1), (a0, b0, a0 + 0.18, b1), (a1 - 0.18, b0, a1, b1)):
                box(W, r[0], r[1], e, r[2], r[3], e + pp)
            box('trim', a0 - 0.03, b0 - 0.03, e + pp, a1 + 0.03, b0 + 0.21, e + pp + 0.06)   # coping, front + side lit edges
            box('trim', a1 - 0.21, b0 - 0.03, e + pp, a1 + 0.03, b1 + 0.03, e + pp + 0.06)
            t = e + pp + 0.06
        elif roof == 'mono':
            rise = max(0.4, min(0.9, dpt * 0.16, MAX_H - 0.4 - e))
            ext(W, [(b0, 0), (b1, 0), (b1, e + rise), (b0, e)], a0, a1, 'x')
            sl = rise / dpt
            ext(RF, [(b0 - o, e - sl * o), (b1 + o, e + rise + sl * o), (b1 + o, e + rise + sl * o + 0.16), (b0 - o, e - sl * o + 0.16)],
                a0 - o, a1 + o, 'x')
            t = e + rise + sl * o + 0.16
        elif roof in ('gable_x', 'gable_y'):
            ax = 'x' if roof == 'gable_x' else 'y'
            c0, c1, l0, l1 = (b0, b1, a0, a1) if ax == 'x' else (a0, a1, b0, b1)
            half = (c1 - c0) / 2
            rise = max(0.6, min(1.4, half * rng.uniform(0.5, 0.68), MAX_H - 0.25 - e))
            sl, cm, th = rise / half, (c0 + c1) / 2, 0.16
            box(W, a0, b0, 0, a1, b1, e)
            ext(W, [(c0, e), (c1, e), (cm, e + rise - 0.05)], l0, l1, ax)            # gable triangles
            ea = e - sl * o
            ext(RF, [(c0 - o, ea), (cm, e + rise), (c1 + o, ea), (c1 + o, ea + th), (cm, e + rise + th), (c0 - o, ea + th)],
                l0 - o, l1 + o, ax)
            t = e + rise + th
        else:   # hip
            rise = max(0.6, min(1.3, min(wdt, dpt) / 2 * 0.55, MAX_H - 0.1 - e))
            box(W, a0, b0, 0, a1, b1, e)
            ea, h = e - 0.12, min(wdt, dpt) / 2 + o
            if wdt >= dpt:
                ridge = [(a0 - o + h, (b0 + b1) / 2, e + rise), (a1 + o - h, (b0 + b1) / 2, e + rise)]
            else:
                ridge = [((a0 + a1) / 2, b0 - o + h, e + rise), ((a0 + a1) / 2, b1 + o - h, e + rise)]
            hull(RF, [(a0 - o, b0 - o, ea), (a1 + o, b0 - o, ea), (a1 + o, b1 + o, ea), (a0 - o, b1 + o, ea)] + ridge)
            t = e + rise
        top = max(top, t)
        if k == 0 and s['chimney'] and roof not in ('flat',):
            cx = a1 - 0.9 if rng.random() < 0.5 else a0 + 0.9
            cy = b0 + dpt * 0.62
            box('brick:%d' % (s['wcol'] % 3) if s['wall'] != 'brick' else 'trim', cx - 0.25, cy - 0.25, e, cx + 0.25, cy + 0.25,
                min(t + 0.35, MAX_H))
            top = max(top, min(t + 0.35, MAX_H))

    # openings: only the south (-y) and east (+x) faces show (fixed az -45 camera). shortcut: N/W faces left blank, add if the camera turns
    ww, wh, gap = s['ww'], s['wh'], s['gap']
    front = rects[1] if len(rects) > 1 else rects[0]
    door_done = False

    def opening(face, u0, u1, z0, z1, key='glass', frame=True):
        """face: ('s', y) or ('e', x); u along the face (x for south, y for east)."""
        f, at = face
        d = 0.05
        if f == 's':
            if frame:
                box('trim', u0 - 0.07, at - d - 0.02, z0 - 0.07, u1 + 0.07, at + 0.02, z1 + 0.07)
            box(key, u0, at - d - 0.04, z0, u1, at, z1)
            if frame:
                box('trim', u0 - 0.1, at - 0.14, z0 - 0.1, u1 + 0.1, at, z0 - 0.04)   # sill
        else:
            if frame:
                box('trim', at - 0.02, u0 - 0.07, z0 - 0.07, at + d + 0.02, u1 + 0.07, z1 + 0.07)
            box(key, at, u0, z0, at + d + 0.04, u1, z1)
            if frame:
                box('trim', at, u0 - 0.1, z0 - 0.1, at + 0.14, u1 + 0.1, z0 - 0.04)

    for k, (a0, b0, a1, b1, e) in enumerate(rects):
        nst = 2 if e > base(1) + 1.0 else 1
        for face, u0, u1, at in (('s', a0, a1, b0), ('e', b0, b1, a1)):
            if k == 0 and len(rects) > 1 and face == 's':
                u0, u1 = (front[2], a1) if s['wing'] == 'l' else (a0, front[0])   # main bar south face beside the wing
            L = u1 - u0
            if L < ww + 0.8:
                continue
            n = max(1, int((L - 0.6 + gap) / (ww + gap)))
            sp = (L - n * ww) / (n + 1)
            us = [u0 + sp + i * (ww + sp) for i in range(n)]
            dz = None
            if face == 's' and rects[k] is front and not door_done:
                di = {'l': 0, 'c': n // 2, 'r': n - 1}[s['door']]
                if s['fp'] == 'shop':   # shopfront: one wide glass band + door at one end, awning over it
                    gx0, gx1 = u0 + 0.35, u1 - 0.35
                    dx0 = gx0 if s['door'] != 'r' else gx1 - 1.0
                    opening(('s', at), dx0, dx0 + 1.0, 0.15, 2.35, DR)
                    g0, g1 = (dx0 + 1.18, gx1) if s['door'] != 'r' else (gx0, dx0 - 0.18)
                    opening(('s', at), g0, g1, 0.75, 2.5)
                    box('trim', u0 + 0.2, at - 0.08, 2.65, u1 - 0.2, at, 3.05)                       # fascia band
                    ext(AW, [(at, 2.62), (at - 1.1, 2.25), (at - 1.1, 2.17), (at, 2.52)], u0 + 0.3, u1 - 0.3, 'x')
                    for xx in (u0 + 0.35, u1 - 0.35):                                                # awning arms
                        box('metal', xx - 0.02, at - 1.1, 2.15, xx + 0.02, at, 2.2)
                    dz = 0
                else:
                    dx = us[di] + ww / 2 - 0.5
                    opening(('s', at), dx, dx + 1.0, 0.15, 2.3, DR)
                    box('stone', dx - 0.3, at - 0.65, 0, dx + 1.3, at, 0.15)                         # front step
                    if rng.random() < 0.5:
                        box('trim', dx - 0.2, at - 0.55, 2.45, dx + 1.2, at, 2.55)                   # door canopy
                    del us[di]
                    dz = 0
                door_done = True
            for j in range(nst):
                z0 = base(j) + (0.85 if j == 0 else 0.75)
                z1 = min(z0 + wh, (base(j + 1) if j + 1 < nst else e) - 0.3)
                if dz == 0 and j == 0 and s['fp'] == 'shop':
                    continue
                for u in us:
                    opening((face, at), u, u + ww, z0, z1)
                    if s['wbox'] and face == 's' and j == nst - 1 and nst > 1 or (s['wbox'] and face == 's' and nst == 1):
                        box('stone', u - 0.05, at - 0.3, z0 - 0.32, u + ww + 0.05, at, z0 - 0.1)
                        box('hedge', u, at - 0.27, z0 - 0.1, u + ww, at - 0.03, z0 + 0.05)
            if s['awning'] and s['fp'] != 'shop' and face == 's' and us:
                u = us[0]
                ext(AW, [(at, 0.15 + 2.35), (at - 0.7, 2.1), (at - 0.7, 2.03), (at, 2.42)], u - 0.15, u + ww + 0.15, 'x')
            if s['balcony'] and k == 0 and face == 's' and nst == 2 and L > 2.6:
                bw = min(2.4, L - 0.6)
                bx = u0 + (L - bw) / 2
                zb = base(1)
                box('trim', bx, at - 0.85, zb - 0.15, bx + bw, at, zb)
                box('metal', bx, at - 0.85, zb, bx + bw, at - 0.81, zb + 0.95)
                for xx in (bx, bx + bw - 0.04):
                    box('metal', xx, at - 0.85, zb, xx + 0.04, at, zb + 0.95)
                # the balcony door replaces the window behind it
    # front garden in the setback strip (y from lot front to the house front)
    gy0, gy1 = -lot_d / 2 + 0.1, front[1] - (0.7 if s['fp'] != 'shop' else 1.25)
    if s['garden'] != 'none' and gy1 - gy0 > 0.35 and s['fp'] != 'shop':
        for g0, g1 in ((x0 + 0.1, front[0] + 0.6), (front[2] - (front[2] - front[0]) * 0.45, x1 - 0.1)):
            if g1 - g0 < 0.8:
                continue
            if s['garden'] == 'hedge':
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
    for key, bm in bms.items():
        ob = G._finish('filler_' + key.replace(':', ''), bm, _mat(key), root)
        if key == 'shrub':
            for p in ob.data.polygons:
                p.use_smooth = True
    root['combo'] = '|'.join(s['combo'])
    root['h'] = top
    return root


if __name__ == '__main__':   # test sheet: 12 lots in a 4 x 3 grid, city rig, small Cycles render; self-check of the combos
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
    MU = G.TOWN_SCALE / G.ADULT_M
    ROOT = bpy.data.objects.new('city', None); sc.collection.objects.link(ROOT); ROOT.scale = (MU,) * 3
    rng = random.Random(5)
    lots, combos, hs = [], [], []
    for i in range(12):
        cx, cy = (i % 4 - 1.5) * 11.0, (i // 4 - 1) * 10.0
        lw, ld = rng.uniform(5.2, 8.4), rng.uniform(4.8, 7.2)
        G.make_pavement((cx - lw / 2 - 0.8, cy - ld / 2 - 0.8, cx + lw / 2 + 0.8, cy + ld / 2 + 0.8), parent=ROOT)
        r = make_filler(lw, ld, 11 + i * 37, (cx, cy, PAVE_Z), ROOT, avoid=set(combos))
        combos.append(tuple(r['combo'].split('|'))); hs.append(r['h'])
    print('FILLERS combos', combos)
    print('FILLERS heights m %.2f..%.2f | faces %d' % (min(hs), max(hs), sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH')))
    assert len(set(combos)) == 12, combos
    assert 3.0 <= min(hs) and max(hs) <= MAX_H + 0.01, hs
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
    sc.render.resolution_x, sc.render.resolution_y = 400, 300
    if argv:
        sc.render.filepath = argv[0]
        bpy.ops.render.render(write_still=True)
