# Reusable GROUND KIT for the portfolio city (clay / vinyl diorama style): asphalt road, lane markings, zebra crossing,
# raised kerb, pavement (herringbone | slab) and a tufted grass lot. Target: ref/user_01.jpg (measured numbers at the constants).
#
# Import (no side effects):
#   sys.path.insert(0, elements_dir); from ground import (make_road, make_lane_line, make_crossing, make_pavement,
#       make_kerb, make_grass, make_road_area, make_edge_band, make_block_demo, rounded, arc, TOWN_SCALE, ROAD_T, PAVE_Z)
# Every make_* takes plan coordinates in METRES (x, y) and returns a root empty holding its meshes. With parent=None the
# root is scaled scale / 1.75 (scale = world height of a 1.75 m adult, TOWN_SCALE 0.37 as people.py) and sits at z 0 = plate top;
# move the root to place it. With parent=<another root> the piece joins that root unscaled (one root per block).
#   make_road(p0, p1, width=5.5, markings='none'|'dashed'|'edge')   straight asphalt strip, top at ROAD_T (0.04 m); default plain: the
#                                                                 kerb alone is the pale band (audit 2); 'dashed' = thin centre
#                                                                 dashes; 'edge' = optional painted band along both sides
#   make_road_area(rect or polygon)                              asphalt as ONE mesh for bends and junctions (no seams)
#   make_edge_band(path, side)                                   OPTIONAL painted band beside a kerb (off by default): same path and side as its make_kerb
#   make_lane_line(path, width, dash, gap, start, bends=False)   dashed paint along any polyline: 0.22 x 2.2 m, gap 2.2 m; dashes on a bend are left out
#   make_crossing(center, heading_deg, width)                    zebra bars across a road that runs along heading
#   make_pavement(rect or polygon, pattern='slab'|'herringbone', kerbs=None) raised paving, top at PAVE_Z (0.115 m); slab = default, cast look:
#                                                                 soft tone drift, darker behind the kerbs whose paths are passed in kerbs;
#                                                                 herringbone for squares only; default width PAVE_W 2.5 m
#   make_kerb(path, height=0.09, width=0.25, side=1|-1, closed=False, gutter=0.04)   stones along a polyline; road face ON the path, body to
#                                                                 the left (side=1) or right (-1); top = ROAD_T + height; gutter = dark
#                                                                 channel strip on the road at the kerb foot (0 for edging off the road;
#                                                                 KERB_H - 0.03 + GUTTER_W for a kerb the camera sees from behind)
#   make_grass(rect or polygon, margin=0.14)                     green mat + dense flock of short fibres (no emission); margin 0.03
#                                                                 for a planted verge (VERGE_W 1 m, between kerb and pavement)
#   rounded(points, radius or {index: radius}, closed=True) / arc(center, r, deg0, deg1)   corner helpers for polygons and paths
# Feet heights in world units: road ROAD_T * scale / 1.75, pavement PAVE_Z * scale / 1.75.
# Materials know nothing about the scene's lights. The herringbone joint recipe is diorama_nike.py's; its brick is desaturated here.
#
# Run: blender -b -P ground.py -- <absolute out.png> <samples> [size]
# Standard plate (its paving replaced by make_block_demo): road with a bend, centre dashes, zebra, pavements + kerbs, verge, grass lot, people.py adult 'A',
# lamp.py lantern and the sitting dog for scale. Also writes <out>.cls.npy (300 x 300 map: surface class * 4 + 1 shade | 2 lit,
# by rays from the camera and to the sun) and <out>.json (class names, crop centres) for the measuring script.
# Shared rig (render, grade, camera, backdrop, sun, fill, world, plate, plinth) is copied unchanged from diorama_nike.py (via lamp.py).
import sys, os, math, bisect
import bpy, bmesh
from mathutils import Vector, Matrix, noise
from mathutils.geometry import tessellate_polygon

R = math.radians


# ---- copied unchanged from diorama_nike.py (lin, shades, mat), via lamp.py
def lin(h):
    """#RRGGBB -> linear RGBA."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def shades(h, pct, n=5):
    """n linear colours around #h, spread +/-pct in display value."""
    c = lin(h)
    return [tuple(x * (1 + pct * (2 * i / (n - 1) - 1)) ** 2.2 for x in c[:3]) + (1,) for i in range(n)]


def mat(name, col=None, rough=0.6, bump=0.0, bscale=250, drift=0.0, dscale=4.0, metallic=0.0,
        rand=None, wood=False, bevel=0.007, fine=0.0, fscale=140, rvar=0.0, pores=0.0, pscale=30,
        island=False, hue=0.0, transl=0.0):
    """Principled + fine bump + value drift + bevel-shader soft edges.
    rand = list of linear colours picked per object (per mesh island if island=True).
    wood = grain along the object. fine = small-scale value noise, rvar = roughness noise, pores = dark pits,
    hue = random hue shift (node units), transl = translucent mix (leaves, petals, cloth)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metallic
    geo = N.new('ShaderNodeNewGeometry')
    co = N.new('ShaderNodeTexCoord').outputs['Generated'] if wood else geo.outputs['Position']
    rnd = geo.outputs['Random Per Island'] if island else N.new('ShaderNodeObjectInfo').outputs['Random']
    hsv = N.new('ShaderNodeHueSaturation')

    def noise(scale, detail):
        n = N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        L.new(co, n.inputs['Vector'])
        return n.outputs['Fac']

    def remap(src, f0, f1, t0, t1):
        mr = N.new('ShaderNodeMapRange')
        for k, v in (('From Min', f0), ('From Max', f1), ('To Min', t0), ('To Max', t1)):
            mr.inputs[k].default_value = v
        L.new(src, mr.inputs['Value'])
        return mr.outputs['Result']

    def math_(op, x, y):
        n = N.new('ShaderNodeMath')
        n.operation = op
        L.new(x, n.inputs[0])
        L.new(y, n.inputs[1])
        return n.outputs['Value']

    if rand:
        ramp = N.new('ShaderNodeValToRGB')
        els = ramp.color_ramp.elements
        while len(els) < len(rand):
            els.new(0.5)
        for i, c in enumerate(rand):
            els[i].position = i / max(1, len(rand) - 1)
            els[i].color = c
        L.new(rnd, ramp.inputs['Fac'])
        L.new(ramp.outputs['Color'], hsv.inputs['Color'])
    else:
        hsv.inputs['Color'].default_value = col
    if hue:
        wn = N.new('ShaderNodeTexWhiteNoise')
        wn.noise_dimensions = '1D'
        L.new(rnd, wn.inputs['W'])
        L.new(remap(wn.outputs['Value'], 0, 1, 0.5 - hue, 0.5 + hue), hsv.inputs['Hue'])
    vals, pore = [], None
    if drift:
        vals.append(remap(noise(dscale, 6), 0.25, 0.75, 1 - drift, 1 + drift))
    if fine:
        vals.append(remap(noise(fscale, 3), 0.3, 0.7, 1 - fine, 1 + fine))
    if pores:
        vo = N.new('ShaderNodeTexVoronoi')
        vo.inputs['Scale'].default_value = pscale
        L.new(co, vo.inputs['Vector'])
        pore = remap(vo.outputs['Distance'], 0.0, 0.2, 0.0, 1.0)  # 0 in the pit, 1 outside
        vals.append(remap(pore, 0, 1, 1 - pores, 1))
    if vals:
        v = vals[0]
        for x in vals[1:]:
            v = math_('MULTIPLY', v, x)
        L.new(v, hsv.inputs['Value'])
    if rvar:
        L.new(remap(noise(dscale * 6, 3), 0.25, 0.75, rough - rvar, rough + rvar), b.inputs['Roughness'])
    L.new(hsv.outputs['Color'], b.inputs['Base Color'])
    bev = N.new('ShaderNodeBevel')
    bev.inputs['Radius'].default_value = bevel
    if bump:
        h = noise(bscale, 4)
        if pore:
            h = math_('ADD', h, math_('MULTIPLY', pore, pore))
        bp = N.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.004
        L.new(h, bp.inputs['Height'])
        L.new(bp.outputs['Normal'], bev.inputs['Normal'])
    L.new(bev.outputs['Normal'], b.inputs['Normal'])
    if transl:
        tl = N.new('ShaderNodeBsdfTranslucent')
        L.new(hsv.outputs['Color'], tl.inputs['Color'])
        mx = N.new('ShaderNodeMixShader')
        mx.inputs['Fac'].default_value = transl
        L.new(b.outputs['BSDF'], mx.inputs[1])
        L.new(tl.outputs['BSDF'], mx.inputs[2])
        L.new(mx.outputs['Shader'], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    return m


# ---- end of copy


# ---------------------------------------------------------------- ground kit
TOWN_SCALE = 0.37   # as people.py: world height of a standing adult
ADULT_M = 1.75      # the kit is modelled in metres; root scale = scale / ADULT_M
ROAD_T = 0.04       # asphalt thickness = road surface height above the plate
KERB_H, KERB_W, KERB_R = 0.09, 0.25, 0.05   # kerb above the road, depth, rounded road-side top edge (audit 3: visible face 0.10 m)
KERB_STONE, KERB_GAP, KERB_CORE = 0.9, 0.008, 0.003   # stone length, joint, joint depth (a solid core fills the joint: a groove, not a void)
ROAD_W, PAVE_W, VERGE_W = 5.5, 2.5, 1.0     # defaults: road, pavement (0.45 of the road), planted verge
PAVE_Z = ROAD_T + KERB_H - 0.015            # paving top: just under the kerb top
GRASS_Z = PAVE_Z - 0.02                     # grass mat top: fibres end near the kerb top
JOINT_D, BRICK_T, BRICK_GAP = 0.001, 0.038, 0.008   # herringbone joint recess, brick thickness, joint width (audit 2: joints under 12 L)
SLAB_JOINT_D, SLAB_GAP = 0.0003, 0.004      # slab: a hairline only (user_01 pavement shows no joints; audit 2: under 5 L)
CELL = 0.046 * ADULT_M / TOWN_SCALE         # nike herringbone cell (0.046 units) in metres: brick 0.22 x 0.44 m
FLAG = (0.45, 0.30)                         # 'slab' pattern: half-bond flags
MARK_K = 0.04       # dashed lane line width / road width: 0.22 m on a 5.5 m road (audit 3)
DASH, GAP = 2.2, 2.2
EDGE_BAND, EDGE_INSET = 0.15, 0.02          # optional painted band along a kerb, and its gap to the kerb face
GUTTER_W = 0.04                             # dark channel strip at the kerb foot (user_01: dark line, L 90, where kerb meets road)
ZEBRA_BAR, ZEBRA_LEN = 0.35, 1.6            # bar width = gap; bar length along the road
PAINT_T, PAINT_JIT, WEAR_END = 0.006, 0.010, 0.12   # raised paint thickness; edge wobble; wear only this close to a mark's ends
FIBRES, FIBRE_R, GRASS_MARGIN = 6000, 0.013, 0.14   # grass: fibres per m2, fibre base radius, bare rim (room for the edging kerb)
# base colours: far from the rendered targets on purpose (high-key warm sun); measured on the renders
ASPHALT_HEX = '#445469'   # target lit (105,108,110) (user_01)
PAINT_HEX = '#A8B1B4'     # target (216,208,198): 8 L under the kerb top, never brighter than the kerb (audit 2)
KERB_HEX = '#BFC0BF'      # target (226,227,224) (user_01 road edge band L 218 to 231)
FLAG_HEX = '#8E8E88'      # target lit (203,186,167), hue 27 to 33; shade hue under 40 (audit 2)
BRICK_HEX = '#7F807B'     # herringbone, squares only: target (192,168,146), darker than the slab (audit 3)
GRASS_HEX = '#86A09B'     # target lit (90,100,74), saturation 26, patch L std 7 to 10 at 14 px/m (audit 3)
GUTTER_HEX = '#344152'    # target lit L about 90 (road 103); in the kerb's own shadow it goes near black
RIM_HEX = '#E9E1D2'       # the plate's own stone (diorama_nike.py M_STONE): block rim, so the ground reads inlaid in the plate
SOIL_HEX = '#5E726D'      # the mat under the fibres: darker base, renders within 10 L of the tips (it catches more sun than they do)
# slab tone (audit 3: cast clay, not blank): (noise scale in world units, detail, +-value) soft drift over 2 to 4 m, mottle about 0.3 m
FLAG_TONE = ((2.0, 0.0, 0.085), (22.0, 2.0, 0.15))
GRIME, GRIME_W = 0.20, 0.6                  # slab value lost at a kerb's back edge, fading out (smoothstep) over GRIME_W metres
GRASS_TONE = ((2.4, 0.0, 0.05),)            # extra soft lawn drift over about 2 m (audit 3)
RIM_W, RIM_R = 0.064, 0.06                  # block rim: width on top, rounded top outer edge


def _tone(m, tones, attr=None):
    """Multiply a mat()'s value by soft world-space noises (1 +- amp) and, with attr, by 1 - GRIME * that mesh attribute (0 if missing)."""
    N, L = m.node_tree.nodes, m.node_tree.links
    hsv = next(n for n in N if n.type == 'HUE_SAT')
    v = hsv.inputs['Value'].links[0].from_socket
    pos = N.new('ShaderNodeNewGeometry').outputs['Position']

    def mul(src, f0, f1, t0, t1):
        nonlocal v
        mr = N.new('ShaderNodeMapRange')
        for k, x in (('From Min', f0), ('From Max', f1), ('To Min', t0), ('To Max', t1)):
            mr.inputs[k].default_value = x
        L.new(src, mr.inputs['Value'])
        mm = N.new('ShaderNodeMath')
        mm.operation = 'MULTIPLY'
        L.new(v, mm.inputs[0])
        L.new(mr.outputs['Result'], mm.inputs[1])
        v = mm.outputs['Value']

    for scale, detail, amp in tones:
        if amp:
            nz = N.new('ShaderNodeTexNoise')
            nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = scale, detail
            L.new(pos, nz.inputs['Vector'])
            mul(nz.outputs['Fac'], 0.25, 0.75, 1 - amp, 1 + amp)
    if attr:
        at = N.new('ShaderNodeAttribute')
        at.attribute_name = attr
        mul(at.outputs['Fac'], 0.0, 1.0, 1.0, 1 - GRIME)
    L.new(v, hsv.inputs['Value'])
    return m


def _paint_mat():
    """Road paint: clean; worn patches (asphalt colour) only near the ends of a mark, over mat()'s bump."""
    m = mat('gk_paint', lin(PAINT_HEX), 0.6, bump=0.08, bscale=500, bevel=0.0)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    hsv = next(n for n in N if n.type == 'HUE_SAT')
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 75, 5
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange')
    for k, v in (('From Min', 0.50), ('From Max', 0.60), ('To Min', 0.0), ('To Max', 0.8)):
        mr.inputs[k].default_value = v
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeTexCoord').outputs['UV'], sep.inputs['Vector'])
    mul = N.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    L.new(mr.outputs['Result'], mul.inputs[0])
    L.new(sep.outputs['X'], mul.inputs[1])
    mx = N.new('ShaderNodeMixRGB')
    mx.inputs['Color2'].default_value = lin(ASPHALT_HEX)
    L.new(mul.outputs['Value'], mx.inputs['Fac'])
    L.new(hsv.outputs['Color'], mx.inputs['Color1'])
    L.new(mx.outputs['Color'], b.inputs['Base Color'])
    return m


_MAT_DEFS = {
    # bevel 0: abutting road pieces show no seam (the noise is in world space already)
    'asphalt': lambda: mat('gk_asphalt', lin(ASPHALT_HEX), 0.85, bump=0.7, bscale=700, drift=0.05, dscale=3.0, fine=0.125, fscale=45,
                           rvar=0.05, bevel=0.0),
    'paint': _paint_mat,
    'kerb': lambda: mat('gk_kerb', rand=shades(KERB_HEX, 0.03), rough=0.8, bump=0.4, bscale=160, drift=0.05, dscale=8, fine=0.06,
                        fscale=110, pores=0.15, pscale=45, bevel=0.004, island=True),
    # joint: the brick's own base colour (a hairline, not a dark grid); brick: nike recipe with a desaturated base
    'joint': lambda: mat('gk_joint', lin(BRICK_HEX), 0.95, bump=0.6, bscale=300),
    'gutter': lambda: mat('gk_gutter', lin(GUTTER_HEX), 0.9, bump=0.5, bscale=700, bevel=0.0),
    'rim': lambda: mat('gk_rim', lin(RIM_HEX), 0.75, bump=0.8, bscale=70, drift=0.07, dscale=7, bevel=0.01, fine=0.12, fscale=90, rvar=0.08,
                       pores=0.5, pscale=22),
    'brick': lambda: mat('gk_brick', rand=shades(BRICK_HEX, 0.02), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9, fine=0.12,
                         pores=0.3, pscale=40, bevel=0.0015, island=True),
    'flag': lambda: _tone(mat('gk_flag', rand=shades(FLAG_HEX, 0.018), rough=0.8, bump=0.3, bscale=140, drift=0.03, dscale=9, fine=0.03,
                              fscale=90, pores=0.04, pscale=40, bevel=0.0, island=True), FLAG_TONE, 'gk_grime'),
    # grass: mottling = drift (patches about 2 m), flock texture = fine (about 0.15 m); mat and fibres share both
    'soil': lambda: mat('gk_soil', lin(SOIL_HEX), 0.95, bump=0.8, bscale=300, drift=0.25, dscale=2.5, fine=0.26, fscale=30, bevel=0.0),
    'blade': lambda: _tone(mat('gk_blade', rand=shades(GRASS_HEX, 0.16), rough=0.7, drift=0.25, dscale=2.5, fine=0.26, fscale=30, bevel=0.0,
                               island=True, hue=0.015, transl=0.4), GRASS_TONE),
}
_MATS = {}


def _m(key):
    """Materials are made on first use (import has no side effects) and remade after a file reset."""
    try:
        if _MATS[key].name:
            return _MATS[key]
    except (KeyError, ReferenceError):
        pass
    _MATS[key] = _MAT_DEFS[key]()
    return _MATS[key]


def arc(center, r, deg0, deg1, n=12):
    """Points on a circle from deg0 to deg1 (metres)."""
    return [(center[0] + r * math.cos(R(deg0 + (deg1 - deg0) * i / n)), center[1] + r * math.sin(R(deg0 + (deg1 - deg0) * i / n)))
            for i in range(n + 1)]


def rounded(pts, radius, closed=True, n=10):
    """Fillet polygon / polyline corners. radius = one number, or {corner index: radius}."""
    out, k = [], len(pts)
    for i, p in enumerate(pts):
        r = radius.get(i, 0) if isinstance(radius, dict) else radius
        if not r or (not closed and i in (0, k - 1)):
            out.append((p[0], p[1]))
            continue
        P = Vector(p[:2])
        u, v = (Vector(pts[i - 1][:2]) - P).normalized(), (Vector(pts[(i + 1) % k][:2]) - P).normalized()
        th = u.angle(v)
        c = P + (u + v).normalized() * (r / math.sin(th / 2))
        a, b = P + u * (r / math.tan(th / 2)) - c, P + v * (r / math.tan(th / 2)) - c
        a0 = math.atan2(a.y, a.x)
        d = (math.atan2(b.y, b.x) - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(c.x + r * math.cos(a0 + d * j / n), c.y + r * math.sin(a0 + d * j / n)) for j in range(n + 1)]
    return out


def _poly(shape):
    """(x0, y0, x1, y1) rect or a list of points -> list of (x, y)."""
    if len(shape) == 4 and not hasattr(shape[0], '__len__'):
        x0, y0, x1, y1 = shape
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [(p[0], p[1]) for p in shape]


class _Path:
    def __init__(self, pts, closed=False):
        ps = [Vector(p[:2]) for p in pts] + ([Vector(pts[0][:2])] if closed else [])
        self.p = [ps[0]] + [b for a, b in zip(ps, ps[1:]) if (b - a).length > 1e-6]
        self.cum = [0.0]
        for a, b in zip(self.p, self.p[1:]):
            self.cum.append(self.cum[-1] + (b - a).length)
        self.length, self.closed = self.cum[-1], closed

    def at(self, d):
        d = d % self.length if self.closed else min(max(d, 0.0), self.length)
        i = min(bisect.bisect_right(self.cum, d) - 1, len(self.p) - 2)
        return self.p[i].lerp(self.p[i + 1], (d - self.cum[i]) / (self.cum[i + 1] - self.cum[i]))

    def tan(self, d, e=0.03):
        if not self.closed:
            d = min(max(d, e), self.length - e)
        return (self.at(d + e) - self.at(d - e)).normalized()


def _root(name, scale, parent):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    if parent is not None:
        e.parent = parent
    else:
        e.scale = (scale / ADULT_M,) * 3
    return e


def _finish(name, bm, m, root, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=R(35))
        except AttributeError:
            pass
    if m:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = root
    return ob


def _prism(bm, poly, z0, z1):
    k = len(poly)
    lo = [bm.verts.new((p[0], p[1], z0)) for p in poly]
    hi = [bm.verts.new((p[0], p[1], z1)) for p in poly]
    for t in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in poly]]):
        bm.faces.new([hi[i] for i in t])
        bm.faces.new([lo[i] for i in reversed(t)])
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))


def _clip(ob, poly):
    """Keep only what lies inside the polygon (exact boolean); done before parenting, both at identity."""
    cb = bmesh.new()
    _prism(cb, poly, -1.0, 2.0)
    cut = _finish('gk_cut', cb, None, None)
    md = ob.modifiers.new('clip', 'BOOLEAN')
    md.operation, md.object = 'INTERSECT', cut
    try:
        md.solver = 'EXACT'
    except TypeError:
        pass
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    assert len(me.polygons), "pavement clip left nothing: check the polygon"
    ob.modifiers.clear()
    old, ob.data = ob.data, me
    bpy.data.meshes.remove(old)
    cm = cut.data
    bpy.data.objects.remove(cut)
    bpy.data.meshes.remove(cm)


def _strip(bm, pts, width, seed):
    """One paint mark along pts: raised PAINT_T, edges wobbling +-PAINT_JIT. UV x = wear weight (1 at the two ends, 0 inside)."""
    P = _Path(pts)
    uv = bm.loops.layers.uv.verify()
    k = max(1, math.ceil(P.length / 0.08))
    rows = []
    for i in range(k + 1):
        d = P.length * i / k
        p, t = P.at(d), P.tan(d)
        nrm = Vector((-t.y, t.x))
        e = t * (noise.noise(Vector((p.x * 9, p.y * 9, seed + 3.1))) * PAINT_JIT * (-1 if i == 0 else 1 if i == k else 0))
        a = p + e + nrm * (width / 2 + noise.noise(Vector((p.x * 9, p.y * 9, seed))) * PAINT_JIT)
        b = p + e - nrm * (width / 2 + noise.noise(Vector((p.x * 9, p.y * 9, seed + 7.3))) * PAINT_JIT)
        rows.append(([bm.verts.new((q.x, q.y, z)) for q in (a, b) for z in (ROAD_T - 0.002, ROAD_T + PAINT_T)],
                     max(0.0, 1 - min(d, P.length - d) / WEAR_END)))

    def face(vs, ws):
        for lp, w in zip(bm.faces.new(vs).loops, ws):
            lp[uv].uv = (w, 0.0)

    for ((a0, a1, b0, b1), w0), ((c0, c1, d0, d1), w1) in zip(rows, rows[1:]):
        face((a1, c1, d1, b1), (w0, w1, w1, w0))      # top
        face((a0, c0, c1, a1), (w0, w1, w1, w0))      # sides
        face((b0, b1, d1, d0), (w0, w0, w1, w1))
    for (a0, a1, b0, b1), w in (rows[0], rows[-1]):
        face((a0, a1, b1, b0), (w,) * 4)


def _dashes(bm, path, width, dash, gap, start, bends=False):
    P = _Path(path)
    s0, i = start, 0
    while s0 < P.length - 0.4 * dash:
        s1 = min(s0 + dash, P.length)
        if not bends and min(P.tan(s0).dot(P.tan(s)) for s in (s1, (s0 + s1) / 2)) < 0.9998:   # no dash on a bend (audit 3)
            s0, i = s0 + dash + gap, i + 1
            continue
        k = max(1, math.ceil((s1 - s0) / 0.1))
        _strip(bm, [P.at(s0 + (s1 - s0) * j / k) for j in range(k + 1)], width, 11.0 * i + P.p[0].x)
        s0, i = s0 + dash + gap, i + 1


def make_lane_line(path, width=MARK_K * ROAD_W, dash=DASH, gap=GAP, start=0.0, scale=TOWN_SCALE, parent=None, bends=False):
    """Dashed paint along a polyline (metres). dash=path length for a solid line. Dashes that would lie on a bend are left out unless bends=True."""
    root = _root('lane_line', scale, parent)
    bm = bmesh.new()
    _dashes(bm, path, width, dash, gap, start, bends)
    if not bm.faces:   # every dash fell on a bend
        bm.free()
        return root
    _finish('gk_mark', bm, _m('paint'), root)
    return root


def make_edge_band(path, side=1, width=EDGE_BAND, inset=EDGE_INSET, closed=False, scale=TOWN_SCALE, parent=None):
    """Solid pale band on the road beside a kerb: pass the kerb's own path and side (the band lies on the other side of the path)."""
    P = _Path(path, closed)
    k = max(1, math.ceil(P.length / 0.1))
    pts = []
    for i in range(k + 1):
        d = P.length * i / k
        t = P.tan(d)
        pts.append(P.at(d) - Vector((-t.y, t.x)) * side * (inset + width / 2))
    return make_lane_line(pts, width, dash=P.length + 1.0, gap=0.0, scale=scale, parent=parent, bends=True)


def make_road_area(shape, scale=TOWN_SCALE, parent=None):
    """Asphalt over a rect or polygon as ONE mesh (bends, junctions: no seams). Add kerbs, edge bands and marks yourself."""
    root = _root('road', scale, parent)
    bm = bmesh.new()
    _prism(bm, _poly(shape), 0.0, ROAD_T)
    _finish('gk_road', bm, _m('asphalt'), root)
    return root


def make_road(p0, p1, width=ROAD_W, markings='none', scale=TOWN_SCALE, parent=None):
    """Straight asphalt strip from p0 to p1 (centre line, metres). markings: 'none' (default: the kerb is the pale band) |
    'dashed' thin centre dashes | 'edge' painted band along both sides."""
    assert markings in ('edge', 'dashed', 'none'), markings
    a, b = Vector(p0[:2]), Vector(p1[:2])
    t = (b - a).normalized()
    n = Vector((-t.y, t.x)) * (width / 2)
    root = make_road_area([a - n, b - n, b + n, a + n], scale, parent)
    if markings == 'edge':
        for sd in (1, -1):
            make_edge_band([a + n * sd, b + n * sd], side=sd, parent=root)
    if markings == 'dashed':
        ln = (b - a).length
        k = max(1, int((ln + GAP) // (DASH + GAP)))
        make_lane_line([a, b], MARK_K * width, DASH, GAP, max(0.0, (ln - k * DASH - (k - 1) * GAP) / 2), parent=root)
    return root


def make_crossing(center, heading, width, length=ZEBRA_LEN, scale=TOWN_SCALE, parent=None):
    """Zebra crossing: bars lie along the road direction (heading, degrees), spread across the road width."""
    root = _root('crossing', scale, parent)
    c, d = Vector(center[:2]), Vector((math.cos(R(heading)), math.sin(R(heading))))
    n = Vector((-d.y, d.x))
    k = max(2, int((width - 0.4) / (2 * ZEBRA_BAR) + 0.5))
    bm = bmesh.new()
    for i in range(k):
        o = c + n * ((i - (k - 1) / 2) * 2 * ZEBRA_BAR)
        _strip(bm, [o - d * (length / 2), o + d * (length / 2)], ZEBRA_BAR, 5.0 * i + c.x)
    _finish('gk_mark', bm, _m('paint'), root)
    root['bars'] = k
    return root


def make_pavement(shape, pattern='slab', height=PAVE_Z, scale=TOWN_SCALE, parent=None, kerbs=None):
    """Raised paving over a rect (x0, y0, x1, y1) or polygon. 'slab' (default) = near-plain half-bond flags; 'herringbone' = the town's brick recipe, for squares.
    kerbs = the paths of the make_kerb pieces that border a slab pavement: the slab darkens softly behind them (grime)."""
    import random
    assert pattern in ('herringbone', 'slab'), pattern
    poly = _poly(shape)
    rng = random.Random(int(poly[0][0] * 100) * 31 + int(poly[0][1] * 100))
    root = _root('pavement', scale, parent)
    bm = bmesh.new()
    slab = pattern == 'slab'
    _prism(bm, poly, 0.0, height - (SLAB_JOINT_D if slab else JOINT_D))
    _finish('gk_joint', bm, _m('flag' if slab else 'joint'), root)
    x0, x1 = min(p[0] for p in poly), max(p[0] for p in poly)
    y0, y1 = min(p[1] for p in poly), max(p[1] for p in poly)
    bm = bmesh.new()

    def tile(cx, cy, sx, sy, jit, g):
        top = height - rng.uniform(0.0, jit)
        mx = (Matrix.Translation((cx, cy, (height - BRICK_T + top) / 2)) @ Matrix.Rotation(rng.uniform(-1, 1) * 0.6 * g / max(sx, sy), 4, 'Z')   # ends never close the joint
              @ Matrix.Diagonal((sx - g, sy - g, top - height + BRICK_T, 1)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mx)

    if pattern == 'herringbone':   # nike recipe on the town-wide grid, so neighbouring pavements line up
        for i in range(math.floor(x0 / CELL) - 1, math.ceil(x1 / CELL) + 1):
            for j in range(math.floor(y0 / CELL) - 1, math.ceil(y1 / CELL) + 2):
                r = (i - j) % 4
                if r == 0:
                    tile((i + 1) * CELL, (j + 0.5) * CELL, 2 * CELL, CELL, 0.0008, BRICK_GAP)
                elif r == 2:
                    tile((i + 0.5) * CELL, j * CELL, CELL, 2 * CELL, 0.0008, BRICK_GAP)
    else:
        fx, fy = FLAG
        for j in range(math.floor(y0 / fy), math.ceil(y1 / fy)):
            for i in range(math.floor(x0 / fx) - 1, math.ceil(x1 / fx)):
                tile((i + 0.5 + 0.5 * (j % 2)) * fx, (j + 0.5) * fy, fx, fy, 0.0002, SLAB_GAP)
    if slab and kerbs:   # finer top so the grime gradient is smooth across flags
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    ob = _finish('gk_brick' if pattern == 'herringbone' else 'gk_flag', bm, _m('brick' if pattern == 'herringbone' else 'flag'), None)
    _clip(ob, poly)
    if slab and kerbs:
        import numpy as np
        kp = np.array([_Path(k).at(d)[:] for k in kerbs for d in np.arange(0.0, _Path(k).length + 0.05, 0.05)])
        v = np.array([p.co[:2] for p in ob.data.vertices])
        d = np.array([np.hypot(*(kp - q).T).min() for q in v]) - KERB_W
        g = np.clip(1 - d / GRIME_W, 0, 1)
        ob.data.attributes.new('gk_grime', 'FLOAT', 'POINT').data.foreach_set('value', (g * g * (3 - 2 * g)).astype(np.float32))
    ob.parent = root
    return root


def make_kerb(path, height=KERB_H, width=KERB_W, side=1, closed=False, name='gk_kerb', scale=TOWN_SCALE, parent=None, gutter=GUTTER_W):
    """Kerb stones along a polyline (metres): road face on the path (1 cm proud), body to the left (side=1) or right (-1),
    top at ROAD_T + height, road-side top edge rounded KERB_R. gutter = width of the dark channel strip on the road at the
    kerb foot (0 = none, for edging that is not beside a road)."""
    root = _root('kerb', scale, parent)
    P = _Path(path, closed)
    z1, r, r2, u0 = ROAD_T + height, min(KERB_R, width / 3), min(0.02, width / 6), -0.01
    prof = ([(u0, 0.0)] + [(u0 + r - r * math.cos(R(22.5 * j)), z1 - r + r * math.sin(R(22.5 * j))) for j in range(5)]
            + [(u0 + width - r2, z1), (u0 + width, z1 - r2), (u0 + width, 0.0)])
    c = KERB_CORE
    core = [(u0 + c, 0.0), (u0 + c, z1 - r), (u0 + r, z1 - c), (u0 + width - c, z1 - c), (u0 + width - c, 0.0)]
    k = max(1, round(P.length / KERB_STONE))
    bm = bmesh.new()
    for d0, d1, pf in [(s * P.length / k + KERB_GAP / 2, (s + 1) * P.length / k - KERB_GAP / 2, prof) for s in range(k)] + [(0.0, P.length, core)]:
        q = max(1, math.ceil((d1 - d0) / 0.12))
        rings = []
        for i in range(q + 1):
            d = d0 + (d1 - d0) * i / q
            p, t = P.at(d), P.tan(d)
            n = Vector((-t.y, t.x)) * side
            rings.append([bm.verts.new((p.x + n.x * u, p.y + n.y * u, z)) for u, z in pf])
        for a, b in zip(rings, rings[1:]):
            for j in range(len(pf) - 1):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    _finish(name, bm, _m('kerb'), root, smooth=True)
    if gutter:
        bm = bmesh.new()
        q = max(1, math.ceil(P.length / 0.12))
        rows = []
        for i in range(q + 1):
            p, t = P.at(P.length * i / q), P.tan(P.length * i / q)
            n = Vector((-t.y, t.x)) * side
            rows.append([bm.verts.new((p.x + n.x * u, p.y + n.y * u, ROAD_T + 0.002)) for u in (u0 - gutter, u0 + 0.005)])
        for r0, r1 in zip(rows, rows[1:]):
            bm.faces.new((r0[0], r0[1], r1[1], r1[0]))
        _finish('gk_gutter', bm, _m('gutter'), root)
    return root


def _inside(c, poly, margin):
    """numpy: which points c (n, 2) lie inside poly and at least margin from its edges."""
    import numpy as np
    P = np.asarray(poly, float)
    inside, near = np.zeros(len(c), bool), np.zeros(len(c), bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        if abs(b[1] - a[1]) > 1e-12:
            hit = ((a[1] > c[:, 1]) != (b[1] > c[:, 1])) & (c[:, 0] < a[0] + (c[:, 1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
            inside ^= hit
        e = b - a
        t = np.clip(((c - a) @ e) / max(e @ e, 1e-12), 0, 1)
        near |= np.hypot(*(c - a - t[:, None] * e).T) < margin
    return inside & ~near


def make_grass(shape, height=GRASS_Z, seed=3, margin=GRASS_MARGIN, scale=TOWN_SCALE, parent=None):
    """Grass over a rect or polygon: a green mat + a dense flock of short lying fibres (user_01: smooth flocked carpet).
    margin = bare rim: GRASS_MARGIN where an edging kerb sits on the rim, about 0.03 for a verge between kerb and pavement."""
    import numpy as np
    poly = _poly(shape)
    root = _root('grass', scale, parent)
    bm = bmesh.new()
    _prism(bm, poly, 0.0, height)
    _finish('gk_grassbase', bm, _m('soil'), root)
    rng = np.random.default_rng(seed)
    P = np.asarray(poly, float)
    lo, hi = P.min(0), P.max(0)
    c = rng.uniform(lo, hi, (int(np.prod(hi - lo) * FIBRES), 2))
    c = c[_inside(c, poly, margin)]
    n = len(c)
    az, tilt, h = rng.uniform(0, 2 * np.pi, n), rng.uniform(0.35, 1.05, n), rng.uniform(0.05, 0.08, n)
    lean = lambda: c + (h * np.sin(tilt))[:, None] * np.column_stack([np.cos(az), np.sin(az)])
    az[~_inside(lean(), poly, margin * 0.6)] += np.pi          # rim fibres lean inward: a clean edge at the kerb
    base = np.column_stack([c, np.full(n, height - 0.004)])
    v = np.empty((n, 4, 3))
    ph = rng.uniform(0, 2 * np.pi, n)
    for k in range(3):
        v[:, k] = base + FIBRE_R * np.column_stack([np.cos(ph + k * 2.0944), np.sin(ph + k * 2.0944), np.zeros(n)])
    v[:, 3] = np.column_stack([lean(), height + h * np.cos(tilt)])
    i4 = np.arange(n)[:, None] * 4
    f = np.concatenate([i4 + np.array([[0, 1, 3]]), i4 + np.array([[1, 2, 3]]), i4 + np.array([[2, 0, 3]])])
    me = bpy.data.meshes.new('gk_blade')
    me.from_pydata(v.reshape(-1, 3).tolist(), [], f.tolist())
    me.materials.append(_m('blade'))
    ob = bpy.data.objects.new('gk_blade', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = root
    return root


def make_block_demo(scale=TOWN_SCALE):
    """One block filling the standard 2.2-unit plate (10.38 m at TOWN_SCALE): a 5.5 m road with a bend (one mesh, kerbs with
    gutters, no edge bands, thin centre dashes on the near leg, zebra on the far stub), 2.5 m slab pavement along the near and
    right sides, slab block inside the bend, planted verge (1 m) on the right, herringbone square at the right far corner,
    kerbed grass lot at the near corner, plate-stone rim on the two camera-side edges. Returns the block root."""
    RIM = RIM_W                                  # rim width; its outer face sits 2 mm proud of the plate side
    E, W = 1.1 * ADULT_M / scale - RIM + 0.002, ROAD_W
    a, b = -E + PAVE_W, -E + PAVE_W + W      # road leg B: y from a to b; leg A: x from -b to -a
    root = _root('ground_block', scale, None)
    make_road_area(rounded([(-E, a), (-a, a), (-a, E), (-b, E), (-b, b), (-E, b)], {1: 2.0, 4: 1.5}), parent=root)
    ko = rounded([(-E, a), (-a, a), (-a, E)], 2.0, closed=False)      # outer kerb line (pavement on its right)
    ki = rounded([(-E, b), (-b, b), (-b, E)], 1.5, closed=False)      # inner kerb line (pavement on its left)
    # seen from behind (camera 35 deg up), a kerb hides about KERB_H - 0.03 of the road at its foot: widen that gutter so GUTTER_W still shows
    make_kerb(ko, side=-1, parent=root, gutter=KERB_H - 0.03 + GUTTER_W)
    make_kerb(ki, side=1, parent=root)
    xc, yc = (-a - b) / 2, (a + b) / 2
    make_crossing((xc, 4.0), 90, W, parent=root)
    make_lane_line(rounded([(-E, yc), (xc, yc), (xc, 2.7)], 2.5, closed=False), MARK_K * W, start=(E + xc - 2.5 - DASH) / 2, parent=root)   # one straight dash; the bend gets none
    q, xv, v0, v1 = E - 2.28, -a + KERB_W + VERGE_W, -0.5, 2.35         # lot corner; verge back edge and ends
    band = [(-E, -E), (q, -E), (q, -q), (E, -q), (E, -a), (-a, -a), (-a, v1), (xv, v1), (xv, v0), (-a, v0), (-a, a), (-E, a)]
    make_pavement(rounded(band, {10: 2.0}), 'slab', parent=root, kerbs=[ko])
    make_pavement(rounded([(-E, b), (-b, b), (-b, E), (-E, E)], {1: 1.5}), 'slab', parent=root, kerbs=[ki])
    make_pavement((-a, -a, E, E), 'herringbone', parent=root)
    make_grass((-a + KERB_W - 0.01, v0, xv, v1), seed=5, margin=0.03, parent=root)                 # planted verge
    lawn = rounded([(q, -E), (E, -E), (E, -q), (q, -q)], {0: 0.12, 1: 0.35, 2: 0.12, 3: 0.12})
    make_grass(lawn, parent=root)
    make_kerb(lawn, height=PAVE_Z - ROAD_T + 0.045, width=0.12, side=1, closed=True, name='gk_edging', parent=root, gutter=0)   # lawn edging, 4.5 cm proud
    # rim: one plate-stone skin over the two camera-side faces, from the plate's bottom edge (0.12 units down) to the block top,
    # top outer edge rounded RIM_R: no seam on the face, a soft block edge (audit 3)
    bm = bmesh.new()
    P = _Path(rounded([(-E, -E - RIM), (E + RIM, -E - RIM), (E + RIM, E)], 0.066, closed=False))
    z0, z1 = -0.12 * ADULT_M / scale, PAVE_Z - 0.003
    prof = ([(0.0, z0)] + [(RIM_R * (1 - math.cos(R(15 * j))), z1 - RIM_R * (1 - math.sin(R(15 * j)))) for j in range(7)] + [(RIM, z1), (RIM, z0)])
    rings = []
    for d in P.cum:
        p, t = P.at(d), P.tan(d, 0.004)
        rings.append([bm.verts.new((p.x - t.y * u, p.y + t.x * u, z)) for u, z in prof])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(len(prof) - 1):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    _finish('gk_rim', bm, _m('rim'), root, smooth=True)
    return root


if __name__ == '__main__':
    import json, random
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [size]"
    OUT, SAMPLES, RES = a[0], int(a[1]) if len(a) > 1 else 64, int(a[2]) if len(a) > 2 else 1200
    CROP = None
    random.seed(7)

    # ---- shared rig, copied unchanged from diorama_nike.py: render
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
    sc.cycles.samples = SAMPLES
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
    sc.render.resolution_x = sc.render.resolution_y = RES
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = OUT
    if CROP:   # calibration crop: same pixel grid, only this box is rendered
        sc.render.use_border = True
        sc.render.border_min_x, sc.render.border_max_x = CROP[0] / RES, CROP[2] / RES
        sc.render.border_min_y, sc.render.border_max_y = 1 - CROP[3] / RES, 1 - CROP[1] / RES
    EL, AZ = R(35), R(-45)
    VIEW = Vector((math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL)))
    EXPOSURE = -0.12
    sc.view_settings.exposure = EXPOSURE

    def box(c, s, m, rot=(0, 0, 0), name='box'):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=s, verts=bm.verts)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = False
        if m:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        ob.location, ob.rotation_euler = c, rot
        sc.collection.objects.link(ob)
        return ob

    # ---- plate + plinth + backdrop
    M_STONE = mat('stone', lin('#E9E1D2'), 0.75, bump=0.8, bscale=70, drift=0.07, dscale=7, bevel=0.01, fine=0.12,
                  fscale=90, rvar=0.08, pores=0.5, pscale=22)
    M_JOINT = mat('joint', lin('#C1B8A9'), 0.95, bump=0.6, bscale=300)
    M_PLINTH = mat('plinth', lin('#3A3531'), 0.8)
    M_BRICK = mat('brick', rand=shades('#B5A08C', 0.09), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9, fine=0.12,
                  pores=0.3, pscale=40, bevel=0.004)
    PLATE_T, FLOOR_Z = 0.12, -0.17
    plate = box((0, 0, -PLATE_T / 2), (2.2, 2.2, PLATE_T), M_STONE, name='plate')
    md = plate.modifiers.new('bev', 'BEVEL')
    md.width, md.segments = 0.014, 4
    box((0, 0, (FLOOR_Z - PLATE_T) / 2), (2.12, 2.12, -FLOOR_Z - PLATE_T), M_PLINTH, name='plinth')  # recess = contact shadow
    fm = bpy.data.materials.new('backdrop')
    fm.use_nodes = True
    N, L = fm.node_tree.nodes, fm.node_tree.links
    fb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    fb.inputs['Roughness'].default_value = 0.9
    BD_BOT, BD_TOP = '#9FA9BA', '#7897BC'
    xyz = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], xyz.inputs['Vector'])
    sub = N.new('ShaderNodeMath')
    sub.operation = 'SUBTRACT'
    L.new(xyz.outputs['Y'], sub.inputs[0])
    L.new(xyz.outputs['X'], sub.inputs[1])
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -2.96, 5.67
    L.new(sub.outputs['Value'], mr.inputs['Value'])
    gm = N.new('ShaderNodeMixRGB')
    gm.inputs['Color1'].default_value, gm.inputs['Color2'].default_value = lin(BD_BOT), lin(BD_TOP)
    L.new(mr.outputs['Result'], gm.inputs['Fac'])
    L.new(gm.outputs['Color'], fb.inputs['Base Color'])
    box((0, 0, FLOOR_Z - 0.05), (80, 80, 0.1), fm, name='floor')

    # ---- world + sun + overhead fill
    WORLD, SUN, FILL = 0.13, 7.3, 1.3
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = lin('#D8DADF')
    bg.inputs['Strength'].default_value = WORLD

    def light(loc, energy, color, size, target=(0, 0, 0.4), k=0):
        l = bpy.data.lights.new('SUN', 'SUN')
        l.energy, l.color = energy, color
        if k:
            l.color = (1, 1, 1)
            try:
                l.use_temperature, l.temperature = True, k
            except AttributeError:
                l.color = color
        l.angle = size
        ob = bpy.data.objects.new('SUN', l)
        ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(ob)

    SUN_AZ = R(-137)
    SUN_POS = Vector((12.35 * math.cos(SUN_AZ), 12.35 * math.sin(SUN_AZ), 9.65))
    light(SUN_POS, SUN, (1.0, 0.80, 0.60), R(18), k=4300)
    light((1.5, -1.5, 7.5), FILL * 1.045, (1.0, 0.89, 0.75), R(60))

    # ---- camera
    cd = bpy.data.cameras.new('cam')
    cd.type, cd.ortho_scale, cd.clip_end = 'ORTHO', 3.5, 100
    cam = bpy.data.objects.new('cam', cd)
    tgt = Vector((0, 0, 0.5))
    cam.location = tgt + VIEW * 14
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    # ---- end of shared rig

    # ---------------- scene: the block replaces the plate's paving; adult, dog and lantern stand on the near pavement
    from people import make_person
    from animals import make_animal
    from lamp import make_lamp
    make_block_demo()
    S = TOWN_SCALE / ADULT_M
    make_person('A', (2.2 * S, -4.2 * S, PAVE_Z * S), 20, TOWN_SCALE)
    make_animal('dog', (0.4 * S, -3.9 * S, PAVE_Z * S), 10, TOWN_SCALE, pose='sit')
    make_lamp((-1.6 * S, -4.3 * S, PAVE_Z * S), 0, TOWN_SCALE, style='lantern')   # 1.1 m nearer the edge than round 3: its head hid the one straight dash

    # ---- surface map for measuring: one ray per cell from the camera, then 5 rays to the sun disc (all free = lit, all blocked = shade)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    CLS = ['other', 'road', 'mark', 'kerb_top', 'kerb_face', 'brick', 'flag', 'joint', 'grass', 'edging', 'grass_mat', 'gutter', 'rim']
    KEY = {'gk_road': 1, 'gk_mark': 2, 'gk_kerb': 3, 'gk_brick': 5, 'gk_flag': 6, 'gk_joint': 7, 'gk_grassbase': 10, 'gk_blade': 8, 'gk_edging': 9, 'gk_gutter': 11, 'gk_rim': 12}
    G = 300
    mw = cam.matrix_world
    right, up = mw.col[0].xyz, mw.col[1].xyz
    sun = (SUN_POS - Vector((0, 0, 0.4))).normalized()
    sx = sun.cross(Vector((0, 0, 1))).normalized()
    sy = sun.cross(sx)
    suns = [sun] + [(sun + (sx * cx + sy * cy) * math.tan(R(7))).normalized() for cx, cy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    cmap = np.zeros((G, G), np.uint8)
    for j in range(G):
        for i in range(G):
            o = cam.location + right * (((i + 0.5) / G - 0.5) * 3.5) + up * ((0.5 - (j + 0.5) / G) * 3.5)
            hit, loc, nrm, _, ob, _ = sc.ray_cast(dg, o, -VIEW)
            c = KEY.get(ob.name.split('.')[0], 0) if hit else 0
            if not c:
                continue
            if c == 3 and nrm.z < 0.7:
                c = 4
            p = loc + Vector((0, 0, 0.2 * S if c in (8, 10) else 0.004)) + (nrm if nrm.dot(VIEW) > 0 else -nrm) * 0.002   # grass: from above the blades (cast shadows only)
            hits = [sc.ray_cast(dg, p, d)[0] for d in suns]
            cmap[j, i] = c * 4 + (2 if not any(hits) else 1 if hits[0] and sum(hits) >= 4 else 0)
    np.save(OUT + '.cls.npy', cmap)
    missing = [CLS[c] for c in (1, 2, 3, 5, 6, 8, 9) if not ((cmap // 4) == c).any()]
    assert not missing, "surfaces not visible from the camera: %s" % missing

    def px(x, y, z):
        v = world_to_camera_view(sc, cam, Vector((x * S, y * S, z * S)))
        return [round(v.x * RES), round((1 - v.y) * RES)]

    json.dump({'classes': CLS, 'res': RES, 'crops': {'kerb': px(-0.8, 3.6, 0.1), 'grass': px(3.7, -1.6, 0.2)},
               'grass_cover': float(((cmap // 4) == 8).sum() / max(1, np.isin(cmap // 4, (8, 10)).sum())),
               'px_per_m': RES / 3.5 * S}, open(OUT + '.json', 'w'))
    bpy.ops.render.render(write_still=True)
    print('GROUND DONE', OUT)
