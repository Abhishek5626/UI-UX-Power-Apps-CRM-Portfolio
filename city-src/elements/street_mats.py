# City-side street surface pass (s6): makes the cached kit asphalt, slab flags and kerbs read at the 14 px/m overview
# without touching ground.py (its audited ground_r4 close-up keeps the kit look). Applied after the ground cache loads.
# One float "street map" image over the whole city (0.1 m/px, built from the island rects) gives every shader its distance to
# the kerb line (R, + inside islands), to the pavement's building-side edge (G, + inside the block interior) and to the nearest
# zebra crossing (B). Every effect is a value multiplier on the kit's own Hue/Sat node, as ground._tone does.
import bpy
import numpy as np

RES = 0.1   # street map metres per pixel


def street_map(islands, bounds, cross, r_corner, path=None):
    """islands: city.py (x0, y0, x1, y1, [S, E, N, W street or None]); bounds (x0, y0, x1, y1) m; cross [(x, y, ..)]."""
    bx0, by0, bx1, by1 = bounds
    W, H = int(round((bx1 - bx0) / RES)), int(round((by1 - by0) / RES))
    X, Y = np.meshgrid(bx0 + (np.arange(W) + 0.5) * RES, by0 + (np.arange(H) + 0.5) * RES)

    def sdf_in(x0, y0, x1, y1, r):   # rounded-rect distance, + inside
        qx, qy = abs(X - (x0 + x1) / 2) - ((x1 - x0) / 2 - r), abs(Y - (y0 + y1) / 2) - ((y1 - y0) / 2 - r)
        return -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)

    d_isl = np.full(X.shape, -1e3, np.float32)
    d_inn = np.full(X.shape, -1e3, np.float32)
    for x0, y0, x1, y1, st in islands:
        pw = [s[6] if s else 0.0 for s in st]
        d_isl = np.maximum(d_isl, sdf_in(x0, y0, x1, y1, r_corner))
        d_inn = np.maximum(d_inn, sdf_in(x0 + pw[3], y0 + pw[0], x1 - pw[1], y1 - pw[2], 0.0))
    d_cr = np.full(X.shape, 1e3, np.float32)
    for c in cross:
        d_cr = np.minimum(d_cr, np.hypot(X - c[0], Y - c[1]))
    px = np.stack([d_isl, d_inn, d_cr, np.ones_like(d_isl)], -1).astype(np.float32)
    if path:
        np.save(path, px[..., :3])
    im = bpy.data.images.new('street_map', W, H, alpha=True, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(px.ravel())
    im.update()
    return im


class _NT:
    """Tiny node builder on one material: every helper returns an output socket."""

    def __init__(self, m, mu, bounds, im):
        self.N, self.L = m.node_tree.nodes, m.node_tree.links
        self.hsv = next(n for n in self.N if n.type == 'HUE_SAT')
        pos = self.N.new('ShaderNodeNewGeometry').outputs['Position']
        self.p = self.vec('SCALE', pos, scale=1 / mu)   # metres
        bx0, by0, bx1, by1 = bounds
        uv = self.vec('MULTIPLY', self.vec('SUBTRACT', self.p, v=(bx0, by0, 0)), v=(1 / (bx1 - bx0), 1 / (by1 - by0), 0))
        t = self.N.new('ShaderNodeTexImage')
        t.image, t.interpolation, t.extension = im, 'Linear', 'EXTEND'
        self.L.new(uv, t.inputs['Vector'])
        sep = self.N.new('ShaderNodeSeparateColor')
        self.L.new(t.outputs['Color'], sep.inputs['Color'])
        self.d_isl, self.d_inn, self.d_cr = sep.outputs[0], sep.outputs[1], sep.outputs[2]
        sx = self.N.new('ShaderNodeSeparateXYZ')
        self.L.new(self.p, sx.inputs['Vector'])
        self.x, self.y = sx.outputs['X'], sx.outputs['Y']
        self.f = None

    def vec(self, op, a, v=None, scale=None):
        n = self.N.new('ShaderNodeVectorMath')
        n.operation = op
        self.L.new(a, n.inputs[0])
        if v is not None:
            n.inputs[1].default_value = v
        if scale is not None:
            n.inputs['Scale'].default_value = scale
        return n.outputs[0]

    def math(self, op, a, b=None, c=None):
        n = self.N.new('ShaderNodeMath')
        n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                self.L.new(x, n.inputs[i])
        return n.outputs[0]

    def mr(self, src, f0, f1, t0, t1, smooth=False):
        n = self.N.new('ShaderNodeMapRange')
        n.clamp = True
        if smooth:
            n.interpolation_type = 'SMOOTHSTEP'
        for k, x in (('From Min', f0), ('From Max', f1), ('To Min', t0), ('To Max', t1)):
            n.inputs[k].default_value = x
        self.L.new(src, n.inputs['Value'])
        return n.outputs['Result']

    def noise(self, scale, detail=2.0):
        n = self.N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, detail
        self.L.new(self.p, n.inputs['Vector'])
        return n.outputs['Fac']

    def vor(self, scale, feature='F1', out='Color'):
        n = self.N.new('ShaderNodeTexVoronoi')
        n.feature = feature
        n.inputs['Scale'].default_value = scale
        self.L.new(self.p, n.inputs['Vector'])
        o = n.outputs[out]
        if out == 'Color':
            s = self.N.new('ShaderNodeSeparateColor')
            self.L.new(o, s.inputs['Color'])
            o = s.outputs[0]
        return o

    def mul(self, x):
        self.f = x if self.f is None else self.math('MULTIPLY', self.f, x)

    def band(self, src, centre, half, soft):   # 1 within |src - centre| < half, smooth to 0 over soft
        return self.mr(self.math('ABSOLUTE', self.math('SUBTRACT', src, centre)), half, half + soft, 1.0, 0.0, smooth=True)

    def done(self, gain):
        v = self.hsv.inputs['Value']
        src = v.links[0].from_socket if v.links else None
        out = self.math('MULTIPLY', self.f, gain)
        if src is not None:
            out = self.math('MULTIPLY', src, out)
        self.L.new(out, v)


# amplitudes are linear value multipliers (display change is about half); tuned on city_s6 (see QUEUE.md)
# 28 Dec: user ref ref/user_18_road_ref.webp = clean smooth slate asphalt, no grain/patches/cracks (old values in street_mats_s7.py)
A = dict(drift=0.02, drift2=0.01, speck=0.015, speck2=0.02, patch=0.0, crack=0.0, track=0.015, worn=0.02, shadow=0.32, gain_road=1.05,
         flag=0.17, fspeck=0.11, joint=0.46, grime_k=0.10, grime_b=0.08, gain_flag=1.09, kerb_face=0.88, kerb_edge=1.10, kerb_top=0.95)


def asphalt(nt):
    a = A
    nt.mul(nt.mr(nt.noise(0.22, 3), 0.3, 0.7, 1 - a['drift'], 1 + a['drift']))       # 2-6 m tone drift
    nt.mul(nt.mr(nt.noise(0.07, 2), 0.3, 0.7, 1 - a['drift2'], 1 + a['drift2']))     # 10-15 m
    # s7: aggregate ~4 cm cells (3 px at the 75 px/m street close-up; s6's 0.11 m cells at x0.26 read as camouflage blotches)
    nt.mul(nt.mr(nt.vor(26.0), 0, 1, 1 - a['speck'], 1 + a['speck']))
    nt.mul(nt.mr(nt.noise(3.5, 3), 0.3, 0.7, 1 - a['speck2'], 1 + a['speck2']))     # soft 0.1-0.3 m mottle: overview grain, no cell edges
    # repair patches: ~8 % of a 3.4 x 2.3 m world grid, inset rectangles, slightly darker
    cx, cy = nt.math('FLOOR', nt.math('DIVIDE', nt.x, 3.4)), nt.math('FLOOR', nt.math('DIVIDE', nt.y, 2.3))
    wn = nt.N.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '2D'
    cv = nt.N.new('ShaderNodeCombineXYZ')
    nt.L.new(cx, cv.inputs['X']); nt.L.new(cy, cv.inputs['Y'])
    nt.L.new(cv.outputs[0], wn.inputs['Vector'])
    pick = nt.math('GREATER_THAN', wn.outputs['Value'], 0.92)
    fx, fy = nt.math('FRACT', nt.math('DIVIDE', nt.x, 3.4)), nt.math('FRACT', nt.math('DIVIDE', nt.y, 2.3))
    inx = nt.band(fx, 0.5, 0.30, 0.02)
    iny = nt.band(fy, 0.5, 0.28, 0.03)
    road = nt.mr(nt.d_isl, -0.6, -0.3, 1.0, 0.0)   # not in the kerb channel
    patch = nt.math('MULTIPLY', nt.math('MULTIPLY', pick, nt.math('MULTIPLY', inx, iny)), road)
    nt.mul(nt.math('SUBTRACT', 1.0, nt.math('MULTIPLY', patch, a['patch'])))
    # tar-sealed crack seams: Voronoi cell edges (~3 m cells, ~5 cm lines) only where a broad noise allows (about a third)
    edge = nt.vor(0.33, 'DISTANCE_TO_EDGE', 'Distance')
    seam = nt.mr(edge, 0.004, 0.018, 1.0, 0.0)
    allow = nt.mr(nt.noise(0.05, 1), 0.52, 0.60, 0.0, 1.0)
    nt.mul(nt.math('SUBTRACT', 1.0, nt.math('MULTIPLY', nt.math('MULTIPLY', seam, allow), a['crack'])))
    # wheel tracks 0.85 m and 2.3 m out from each kerb, a lighter worn lane centre near crossings, the kerb's shadow line
    d = nt.math('MULTIPLY', nt.d_isl, -1.0)
    tr = nt.math('MAXIMUM', nt.band(d, 0.85, 0.12, 0.25), nt.band(d, 2.30, 0.12, 0.25))
    nt.mul(nt.math('SUBTRACT', 1.0, nt.math('MULTIPLY', tr, a['track'])))
    near = nt.mr(nt.d_cr, 3.0, 10.0, 1.0, 0.0, smooth=True)
    nt.mul(nt.math('ADD', 1.0, nt.math('MULTIPLY', nt.math('MULTIPLY', near, nt.math('SUBTRACT', 1.0, tr)), a['worn'])))
    nt.mul(nt.math('SUBTRACT', 1.0, nt.math('MULTIPLY', nt.mr(d, 0.03, 0.22, 1.0, 0.0, smooth=True), a['shadow'])))
    nt.done(a['gain_road'])


def flags(nt):
    a = A
    rnd = nt.N.new('ShaderNodeNewGeometry').outputs['Random Per Island']
    nt.mul(nt.mr(rnd, 0, 1, 1 - a['flag'], 1 + a['flag']))      # per flag tone
    nt.mul(nt.mr(nt.vor(9.0), 0, 1, 1 - a['fspeck'], 1 + a['fspeck']))
    # joints of the kit's half-bond grid (ground.FLAG 0.45 x 0.30, odd rows offset half a flag): a 2-3 cm darker line
    fx, fy = 0.45, 0.30
    v = nt.math('DIVIDE', nt.y, fy)
    off = nt.math('MULTIPLY', nt.math('FLOORED_MODULO', nt.math('FLOOR', v), 2.0), 0.5)
    u = nt.math('SUBTRACT', nt.math('DIVIDE', nt.x, fx), off)
    dist = lambda t, s: nt.math('MULTIPLY', nt.math('SUBTRACT', 0.5, nt.math('ABSOLUTE', nt.math('SUBTRACT', nt.math('FRACT', t), 0.5))), s)
    dj = nt.math('MINIMUM', dist(u, fx), dist(v, fy))
    nt.mul(nt.math('SUBTRACT', 1.0, nt.math('MULTIPLY', nt.mr(dj, 0.006, 0.02, 1.0, 0.0, smooth=True), a['joint'])))
    # wear / grime: behind the kerb (kerb body ends 0.24 m in) and along the building side
    gk = nt.math('MULTIPLY', nt.mr(nt.d_isl, 0.22, 0.9, 1.0, 0.0, smooth=True), nt.mr(nt.d_isl, 0.0, 0.1, 0.0, 1.0))
    gb = nt.math('MULTIPLY', nt.mr(nt.d_inn, -0.55, 0.0, 0.0, 1.0, smooth=True), nt.mr(nt.d_inn, 0.0, 0.05, 1.0, 0.0))   # pavement side only
    nt.mul(nt.math('SUBTRACT', 1.0, nt.math('ADD', nt.math('MULTIPLY', gk, a['grime_k']), nt.math('MULTIPLY', gb, a['grime_b']))))
    nt.done(a['gain_flag'])


def kerb(nt):
    a = A
    nz = nt.N.new('ShaderNodeSeparateXYZ')
    nt.L.new(nt.N.new('ShaderNodeNewGeometry').outputs['Normal'], nz.inputs['Vector'])
    z = nz.outputs['Z']
    nt.mul(nt.mr(z, 0.25, 0.75, a['kerb_face'], a['kerb_edge'], smooth=True))   # darker face, lit rounded edge
    nt.mul(nt.mr(z, 0.92, 0.99, 1.0, a['kerb_top'], smooth=True))               # flat top a touch under the edge
    nt.done(1.0)


ROAD_TINT = (0.62, 0.78, 1.0, 1.0)   # multiply on the grey kit asphalt -> cool slate blue-grey like user_18
ROAD_ROUGH = 0.42                    # soft satin sheen


def _slate(mat):
    nt = mat.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        return
    bc = b.inputs['Base Color']
    if bc.links:
        src = bc.links[0].from_socket
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0
        nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = ROAD_TINT
        nt.links.new(mx.outputs[2], bc)
    else:
        bc.default_value = tuple(a * t for a, t in zip(bc.default_value, ROAD_TINT))
    b.inputs['Roughness'].default_value = ROAD_ROUGH
    if b.inputs['Roughness'].links:
        nt.links.remove(b.inputs['Roughness'].links[0])


def _sea(mat):
    """28 Dec: stylised sea like the user's refs: deeper teal-blue, soft wind waves, sun glints (was one flat colour)."""
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        return
    for inp in ('Base Color', 'Roughness', 'Normal'):
        while b.inputs[inp].links:
            Lk.remove(b.inputs[inp].links[0])
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.35, 1.0, 1.0)          # waves stretched along the shore
    Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
    big = N.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 0.08; big.inputs['Detail'].default_value = 2
    Lk.new(mp.outputs['Vector'], big.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.05, 0.24, 0.36, 1); ramp.color_ramp.elements[1].color = (0.11, 0.38, 0.48, 1)
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.65
    Lk.new(big.outputs['Fac'], ramp.inputs['Fac']); Lk.new(ramp.outputs['Color'], b.inputs['Base Color'])
    wav = N.new('ShaderNodeTexWave'); wav.wave_type = 'BANDS'; wav.bands_direction = 'Y'
    wav.inputs['Scale'].default_value = 0.22; wav.inputs['Distortion'].default_value = 4.0; wav.inputs['Detail'].default_value = 3
    Lk.new(mp.outputs['Vector'], wav.inputs['Vector'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.10; bump.inputs['Distance'].default_value = 0.05
    Lk.new(wav.outputs['Fac'], bump.inputs['Height']); Lk.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.30                    # soft glints, less sky mirror on the wave crests


SAND_LO = (0.4793, 0.2232, 0.0953, 1.0)
SAND_HI = (0.7682, 0.4342, 0.2462, 1.0)


def _sand(mat):
    """28 Dec: beach sand like ref/user_19_sand_ref.png: warm orange-tan, soft hand-sculpted lumps + fine grain (was flat)."""
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        return
    for inp in ('Base Color', 'Roughness', 'Normal'):
        while b.inputs[inp].links:
            Lk.remove(b.inputs[inp].links[0])
    tc = N.new('ShaderNodeTexCoord')
    vor = N.new('ShaderNodeTexVoronoi'); vor.feature = 'SMOOTH_F1'; vor.inputs['Scale'].default_value = 0.9
    Lk.new(tc.outputs['Object'], vor.inputs['Vector'])
    fine = N.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 40.0; fine.inputs['Detail'].default_value = 6
    Lk.new(tc.outputs['Object'], fine.inputs['Vector'])
    h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'
    Lk.new(fine.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.15; Lk.new(vor.outputs['Distance'], h.inputs[2])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.45; bump.inputs['Distance'].default_value = 0.08
    Lk.new(h.outputs['Value'], bump.inputs['Height']); Lk.new(bump.outputs['Normal'], b.inputs['Normal'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = SAND_LO; ramp.color_ramp.elements[1].color = SAND_HI
    Lk.new(vor.outputs['Distance'], ramp.inputs['Fac']); Lk.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85


def apply(objs, mu, bounds, im):
    """Swap every ground object's kit asphalt / flag / kerb material for a city copy with the street pass. Returns counts."""
    kinds = {'gk_asphalt': asphalt, 'gk_flag': flags, 'gk_kerb': kerb, 'sea': None, 'sand': None}
    made, n = {}, {}
    for o in objs:
        if o.type != 'MESH':
            continue
        for i, m in enumerate(o.data.materials):
            k = m and m.name.split('.')[0]
            if k not in kinds:
                continue
            if m.name not in made:
                c = m.copy()
                c.name = 'city_' + k
                if k == 'sand':
                    _sand(c); made[m.name] = c; o.data.materials[i] = c; continue
                if k == 'sea':
                    _sea(c); made[m.name] = c; o.data.materials[i] = c; continue
                nt = _NT(c, mu, bounds, im)
                kinds[k](nt)
                if k == 'gk_asphalt':
                    _slate(c)
                made[m.name] = c
            o.data.materials[i] = made[m.name]
            n[k] = n.get(k, 0) + 1
    return n
