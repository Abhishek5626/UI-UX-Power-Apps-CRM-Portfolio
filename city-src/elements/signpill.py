# Reusable SIGN PILL for the portfolio city: the name sign on each of the client's own landmark buildings (round 5).
#
# Import (no side effects):
#   sys.path.insert(0, elements_dir); from signpill import make_sign, TOWN_SCALE
#   root = make_sign('My Studio', (x, y, z), heading_deg=0, scale=TOWN_SCALE, mount='fascia', theme='coral',
#                    door_top=2.1, facade_w=6.0, roof_z=3.6)
# A PILL IS ONE LINE, ALWAYS: cap 0.38 m, pill 0.70 m high, fully rounded ends, width = text + equal padding. Nothing wraps and
#   nothing shrinks. NAMES: at most 9 characters with a dot, 11 without (a low sign: about 9, no dot). A name that is wider than its
#   limit is still built at full size, but root['fits'] = False and one warning line names the text and the width it needs:
#   shorten the name. lines=2 is an explicit option only (wraps onto two lines when too wide: reads as a board, not a pill).
# Width limit = the smallest of: 3.45 m (low: 3.0 m), 0.575 * facade_w if given, max_width if given.
# mount 'fascia' (default): flat on a wall on two 0.08 m stand-off pins (soft shadow on the wall). heading = the wall's outward normal.
#   With door_top (m above the origin): origin = the wall face at the ground under the door's middle; the pill is centred over the
#   door, underside 0.30 m above the door head. roof_z (m above the origin): warns if less than 0.30 m of wall is left above the
#   pill. Without door_top: origin z = the pill's underside (as round 2). All of these are metres at real size (scale applies).
# mount 'low': free-standing on two slim 0.07 m legs, feet on origin z, top edge 1.25 m, underside 0.55 m; square legs: the iso camera sees their 0.10 m diagonal ('post' = deprecated alias).
# mount 'roof': option only: the pill on two short stand-offs, origin z = the roof top.
# heading 0: the text faces -Y (as people.py faces), reading along +X: readable from the town camera. scale = world height of a 1.75 m adult.
# theme: 'coral' | 'teal' | 'lilac' ('plum' = alias) | 'cream'. ONE face and letter colour for all themes; the theme colours the
#   pill's side wall, the whole 0.055 m border ring around the face (reads at town size, also on a shaded wall) and the dot.
#   badge=None: dot on for fascia / roof except cream, off for low. badge=True/False forces it. Dot 0.70 cap, 0.40 cap from the text;
#   dot + text are centred in the pill as one group.
# Letters are raised mesh, 0.04 m proud; their side walls are a lighter grey than the fronts, so the dark stroke at town size is the
#   front only. Font: fonts/Figtree-SemiBold.ttf beside this file (OFL; a static weight 600 made from the variable font with
#   fontTools varLib.instancer: Blender loads a variable font at its lightest weight only). The outline is the font's own: never
#   thickened. The text sits 0.03 m above centre so descenders clear the border. No emission anywhere: the materials know nothing about the lights.
# Returns the root empty; root['parts'] = object names, root['size_m'] = (pill width, pill height, thickness), root['cap_m'],
# root['center_m'] = pill centre height above the origin, root['lines'], root['fits'], root['need_m'], root['limit_m'], and for
# fascia with door_top / roof_z: root['door_gap_m'], root['roof_clear_m'].
#
# Run: blender -b -P signpill.py -- <absolute out.png> <samples> [size] [close|close2|closef]
# Standard plate + paving, two plain cream 6 m box buildings with fascia signs (A: sunlit sign wall; B: turned, sign wall in shade), two low signs, people.py adult 'A', one lantern lamp.
# 'close' = the same scene re-rendered with the camera framed on the SHADED fascia sign and the first low sign ('close2': the other pair; 'closef': the two fascia signs, sunlit + shaded).
# Also writes <out>.json: per sign the pill size, cap height in px, clearances, dot / group measurements and the rendered RGB / L601 /
# saturation of letter fronts and sides, face, border ring, side wall, dot, legs and the wall beside it (medians over ray-cast pixels).
# Shared rig (render, grade, camera, backdrop, sun, fill, world, plate, plinth, paving) is copied unchanged from
# diorama_nike.py (via lamp.py's copy).
import sys, os, math
import bpy, bmesh
from mathutils import Vector, Matrix

R = math.radians


# ---- copied unchanged from diorama_nike.py (lin, shades, mat, emit, glow)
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


def emit(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = col
    b.inputs['Emission Color'].default_value = col
    b.inputs['Emission Strength'].default_value = strength
    return m


def glow(m, col, strength):
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value = col
    b.inputs['Emission Strength'].default_value = strength
    return m


# ---- end of copy


# ---------------------------------------------------------------- sign pill (modelled in metres; local: text faces -Y, width along X)
TOWN_SCALE = 0.37   # as people.py: world height of a standing adult
ADULT_M = 1.75
CAP_M = 0.38        # capital letter height (floor for town legibility: 0.36)
PILL_H = 0.70       # one-line pill height
TEXT_UP = 0.03      # text (and dot) above the pill's middle: room for descenders
R_MAX = 0.35        # corner radius: a full stadium on one line, a rounded rectangle on two
MAX_W = 3.45        # widest pill (fascia / roof)
LOW_MAX_W = 3.0     # widest low sign
FACADE_FRAC = 0.575 # widest pill as a share of its facade
DOOR_GAP = 0.30     # fascia: door head to the pill's underside
ROOF_GAP = 0.30     # fascia: least wall left above the pill
PAD_M = 0.27        # from the text block to each pill end: equal on both sides
LINE_GAP = 0.16     # lines=2 only: between the lines (clears descenders)
THICK = 0.14        # whole pill, back to face
FACE_OUT = 0.008    # face plate proud of the body
EDGE_BEV = 0.012    # soft body edge
EDGE = 0.03         # where the border ring steps up 3 mm (the whole ring is theme-coloured)
RIM_W = 0.055       # theme-coloured border ring: from the pill outline to the face plate
LET_OUT = 0.04      # letters (and dot) proud of the face
TRACK = 1.0         # character spacing (Figtree 600 at its own metrics)
LET_BEV, LET_SINK = 0.006, 0.004
DOT_D, DOT_GAP = 0.70 * CAP_M, 0.40 * CAP_M
STANDOFF = 0.08     # fascia: wall to pill back
LEG_T = 0.07        # leg / stand-off thickness
LOW_TOP = 1.25      # low mount: pill top above the ground
ROOF_CLEAR = 0.15   # roof mount: clear height under the pill
FONTS = (os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Figtree-SemiBold.ttf'), 'C:/Windows/Fonts/seguisb.ttf', 'C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf')   # first that exists
# base colours of the MATERIALS (the high-key warm rig lifts and warms them; rendered values are in each round's report)
FACE_HEX, LETTER_HEX, LETTER_SIDE_HEX = '#F2FAFD', '#2A3650', '#A8B2CA'
THEMES = {  # side wall + border ring, badge dot (None = no dot by default)
    'coral': ('#DA7C84', '#955F5C'),
    'teal':  ('#86D0DE', '#6EB4C6'),
    'lilac': ('#AA9CFC', '#5C4EA8'),
    'cream': ('#D6C41C', None),
}
ALIAS_THEME, ALIAS_MOUNT = {'plum': 'lilac'}, {'post': 'low'}
# the lamp's charcoal (linear) x 0.7: slim legs catch more light than the lamp's thick pole. Specular 0.25: 0.5 turns dark metal brown
CHAR, CHAR_SPEC = (0.037, 0.059, 0.092, 1), 0.25


def _m(name, col, rough, spec=None):
    m = bpy.data.materials.get(name)
    if not m:
        if isinstance(col, str):
            m = mat(name, lin(col), rough, bevel=0.003)
        else:   # the lamp's metal recipe
            m = mat(name, col, rough, bump=0.15, bscale=400, fine=0.08, fscale=300, bevel=0.003)
        if spec is not None:
            next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = spec
    return m


def _skin(bm, rings, cap=True):
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if cap:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])


def _outline(w, h, inset, seg=12):
    """Pill outline w x h shrunk by inset, in (x, z): corner radius min(h / 2, R_MAX), so one line is a stadium."""
    r0 = min(h / 2, R_MAX)
    cx, cz, r = w / 2 - r0, h / 2 - r0, r0 - inset
    pts = []
    for (sx, sz), a0 in zip(((1, -1), (1, 1), (-1, 1), (-1, -1)), (-90, 0, 90, 180)):
        for i in range(seg + 1):
            if i == 0 and cz < 1e-6 and sz == 1 and sx == 1 or i == 0 and cz < 1e-6 and sz == -1 and sx == -1:
                continue   # stadium: the two arcs of one end share this point
            a = R(a0 + 90 * i / seg)
            pts.append((sx * cx + r * math.cos(a), sz * cz + r * math.sin(a)))
    return pts


def _slab(bm, w, h, y_back, y_front, bev, inset=0.0, steps=4):
    """Pill-shaped slab from y_back to y_front (front = towards -Y) with a quarter-round soft edge of radius bev on both faces."""
    prof = ([(bev * (1 - math.sin(t)), y_back - bev * (1 - math.cos(t))) for t in (math.pi / 2 * i / steps for i in range(steps + 1))] +
            [(bev * (1 - math.cos(t)), y_front + bev * (1 - math.sin(t))) for t in (math.pi / 2 * i / steps for i in range(steps + 1))])
    _skin(bm, [[bm.verts.new((x, y, z)) for x, z in _outline(w, h, inset + d)] for d, y in prof])


def _lathe(bm, prof, cx=0.0, seg=16, a0=0.0):
    _skin(bm, [[bm.verts.new((cx + max(r, 1e-4) * math.cos(a0 + 2 * math.pi * i / seg), max(r, 1e-4) * math.sin(a0 + 2 * math.pi * i / seg), z))
                for i in range(seg)] for r, z in prof])


_FONT = {}


def _text_mesh(text, probe=False):
    """One line of raised letters as a mesh in font space: x along the line, y up from the baseline - off, z out. Capital height = CAP_M."""
    if 'font' not in _FONT:
        _FONT['font'] = None                                     # None = Blender's built-in sans
        for f in FONTS:
            if os.path.exists(f):
                try:
                    _FONT['font'] = bpy.data.fonts.load(f)
                    break
                except RuntimeError:
                    pass
        ext = []
        for ch in 'Hl':   # native cap height and stem width at size 1
            me = _text_mesh(ch, probe=True)
            ext.append((max(v.co.y for v in me.vertices), max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)))
            bpy.data.meshes.remove(me)
        _FONT['k'], _FONT['stem_cap'] = CAP_M / ext[0][0], ext[1][1] / ext[0][0]
    cu = bpy.data.curves.new('signpill_src', 'FONT')
    cu.body, cu.size, cu.align_x, cu.align_y = text, 1.0 if probe else _FONT['k'], 'LEFT', 'BOTTOM_BASELINE'
    if not probe:   # the real pass: tracking, extrude + soft bevel (offset = -bevel: the bevel must not fatten the font's outline)
        cu.space_character = TRACK
        cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = (LET_OUT + LET_SINK) / 2 - LET_BEV, LET_BEV, 2, -LET_BEV
    cu.resolution_u = 8
    if _FONT['font']:
        cu.font = _FONT['font']
    ob = bpy.data.objects.new('signpill_src', cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return me


def _line(text):
    me = _text_mesh(text)
    xs = [v.co.x for v in me.vertices]
    return me, min(xs), max(xs)


def make_sign(text, origin=(0, 0, 0), heading_deg=0.0, scale=TOWN_SCALE, mount='fascia', theme='cream', badge=None, max_width=None,
              lines=1, door_top=None, facade_w=None, roof_z=None):
    """Build one name sign; returns the root empty (parts are its children). See the file header for each mount's origin."""
    mount, theme = ALIAS_MOUNT.get(mount, mount), ALIAS_THEME.get(theme, theme)
    assert mount in ('fascia', 'low', 'roof'), mount
    assert theme in THEMES, theme
    assert text.strip(), "empty sign text"
    assert lines in (1, 2), lines
    two = lines == 2
    limit = min(v for v in (LOW_MAX_W if mount == 'low' else MAX_W, facade_w and FACADE_FRAC * facade_w, max_width) if v)
    side_hex, dot_hex = THEMES[theme]
    if badge is None:
        badge = dot_hex is not None and mount != 'low'
    extra = DOT_D + DOT_GAP if badge else 0.0

    words = text.split()
    lines = [_line(' '.join(words))]
    texts = [' '.join(words)]
    if lines[0][2] - lines[0][1] + extra + 2 * PAD_M > limit and len(words) > 1 and two:   # explicit option only
        cands = [[_line(' '.join(words[:k])), _line(' '.join(words[k:]))] for k in range(1, len(words))]
        kb = min(range(len(cands)), key=lambda i: max(cands[i][0][2] - cands[i][0][1] + extra, cands[i][1][2] - cands[i][1][1]))
        for me in [lines[0][0]] + [l[0] for i, c in enumerate(cands) if i != kb for l in c]:
            bpy.data.meshes.remove(me)
        lines, texts = cands[kb], [' '.join(words[:kb + 1]), ' '.join(words[kb + 1:])]
    n = len(lines)
    rows = [l[2] - l[1] + (extra if i == 0 else 0.0) for i, l in enumerate(lines)]   # the dot leads the first line
    w = max(rows) + 2 * PAD_M                        # auto width; every row sits centred
    h = PILL_H + (n - 1) * (CAP_M + LINE_GAP)
    zc = {'fascia': h / 2 + (door_top + DOOR_GAP if door_top is not None else 0.0), 'low': LOW_TOP - h / 2, 'roof': ROOF_CLEAR + h / 2}[mount]
    yb = -STANDOFF if mount == 'fascia' else THICK / 2   # pill back; fascia: the wall is the plane y = 0
    yf = yb - THICK                                      # face plane
    top = zc + TEXT_UP + (n * CAP_M + (n - 1) * LINE_GAP) / 2
    base = [top - CAP_M - i * (CAP_M + LINE_GAP) for i in range(n)]

    k = scale / ADULT_M
    col = bpy.context.scene.collection
    root = bpy.data.objects.new('signpill', None)
    root.location, root.rotation_euler, root.scale = origin, (0, 0, R(heading_deg)), (k, k, k)
    col.objects.link(root)
    parts = {}

    def add(name, bm_or_me, m, smooth=True):
        me = bm_or_me
        if isinstance(bm_or_me, bmesh.types.BMesh):
            bmesh.ops.recalc_face_normals(bm_or_me, faces=bm_or_me.faces)
            me = bpy.data.meshes.new('signpill.' + name)
            bm_or_me.to_mesh(me)
            bm_or_me.free()
        me.name = 'signpill.' + name
        for p in me.polygons:
            p.use_smooth = smooth
        me.materials.append(m)
        ob = bpy.data.objects.new('signpill.' + name, me)
        ob.parent = root
        col.objects.link(ob)
        parts[name] = ob.name
        return ob

    lift = Matrix.Translation((0, 0, zc))

    def slab(name, m, *a_, **k_):
        bm = bmesh.new()
        _slab(bm, w, h, *a_, **k_)
        bmesh.ops.transform(bm, matrix=lift, verts=bm.verts)
        add(name, bm, m)

    slab('side', _m('signpill_side_%s' % theme, side_hex, 0.5), yb, yf + FACE_OUT, EDGE_BEV)             # body: theme colour
    slab('rim', _m('signpill_side_%s' % theme, side_hex, 0.5), yf + 0.02, yf + FACE_OUT - 0.003, 0.003, inset=EDGE)   # ring around the face
    slab('face', _m('signpill_face', FACE_HEX, 0.5), yf + 0.02, yf, 0.005, inset=RIM_W)
    bm = bmesh.new()
    for i, (me, x0, x1) in enumerate(lines):
        left = -rows[i] / 2 + (extra if i == 0 else 0.0)
        me.transform(Matrix(((1, 0, 0, left - x0), (0, 0, -1, yf + LET_SINK - (LET_OUT + LET_SINK) / 2), (0, 1, 0, base[i]), (0, 0, 0, 1))))
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    lo = add('letters', bm, _m('signpill_letter', LETTER_HEX, 0.45, CHAR_SPEC), smooth=False)
    lo.data.materials.append(_m('signpill_letter_side', LETTER_SIDE_HEX, 0.5, CHAR_SPEC))   # lighter side walls: they must not add to the dark stroke
    for p in lo.data.polygons:
        p.material_index = int(p.normal.y > -0.5)
    if badge:
        bm = bmesh.new()
        r = DOT_D / 2
        _skin(bm, [[bm.verts.new((-rows[0] / 2 + r + (r - d) * math.cos(a), y, base[0] + CAP_M / 2 + (r - d) * math.sin(a)))
                    for a in (2 * math.pi * i / 32 for i in range(32))]
                   for d, y in ((0, yf + LET_SINK), (0, yf - LET_OUT + 0.005), (0.005, yf - LET_OUT))])
        add('badge', bm, _m('signpill_dot_%s' % theme, dot_hex or LETTER_HEX, 0.45, CHAR_SPEC))
    bm = bmesh.new()
    r, lx = LEG_T / 2, max(w / 2 - 0.42, 0.18)
    for sx in (-1, 1):
        if mount == 'fascia':   # pins from the wall into the pill back, each with a small wall flange
            _lathe(bm, [(0.06, -0.004), (0.06, 0.012), (r, 0.018), (r, STANDOFF + 0.012)], cx=sx * lx)
        else:                   # slim legs up into the pill's underside, small feet
            # square 0.07 m bar, sides along the sign (the 45 degree town camera sees its 0.10 m diagonal), corners rounded 0.1 of the width
            _skin(bm, [[bm.verts.new((sx * lx + cx_ * (hw - b) + b * math.cos(t), cy_ * (hw - b) + b * math.sin(t), z))
                        for (cx_, cy_), t0 in zip(((1, 1), (-1, 1), (-1, -1), (1, -1)), (0, 90, 180, 270)) for t in (R(t0 + 45 * i) for i in range(3))]
                       for hw, z in ((0.078, 0), (0.078, 0.025), (r, 0.04), (r, zc - h / 2 + 0.04)) for b in (0.2 * hw,)])
    if mount == 'fascia':
        bmesh.ops.transform(bm, matrix=lift @ Matrix.Rotation(R(90), 4, 'X'), verts=bm.verts)
    add('mount', bm, _m('signpill_charcoal', CHAR, 0.6, CHAR_SPEC), smooth=mount == 'fascia')
    root['parts'], root['size_m'], root['cap_m'], root['center_m'] = parts, (w, h, THICK), CAP_M, zc
    root['text'], root['theme'], root['mount'] = text, theme, mount
    root['lines'], root['fits'], root['need_m'], root['limit_m'] = texts, bool(w <= limit + 1e-6), w, limit
    if not root['fits']:
        print('signpill WARNING: "%s" needs a %.2f m pill, limit %.2f m: does not fit (not wrapped, not shrunk): shorten the name' % (text, w, limit))
    if mount == 'fascia' and door_top is not None:
        root['door_gap_m'] = DOOR_GAP
    if mount == 'fascia' and roof_z is not None:
        root['roof_clear_m'] = roof_z - (zc + h / 2)
        if root['roof_clear_m'] < ROOF_GAP - 1e-6:
            print('signpill WARNING: "%s" leaves %.2f m under the roof (needs %.2f)' % (text, root['roof_clear_m'], ROOF_GAP))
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

    # ---- paving (whole plate: no building footprint)
    NB, CELL, GND = 46, 0.046, 0.008
    infield = lambda i, j: 0 <= i < NB and 0 <= j < NB
    box((0, 0, 0.0015), (NB * CELL + 0.006, NB * CELL + 0.006, 0.003), M_JOINT, name='joints')
    for i in range(NB):
        for j in range(NB):
            r = (i - j) % 4
            di, dj = {0: (1, 0), 1: (-1, 0), 2: (0, -1), 3: (0, 1)}[r]     # where this cell's partner is
            pair = infield(i + di, j + dj)
            if pair and r in (1, 3):
                continue                                                    # drawn by its partner
            ci, cj = (i + di / 2, j + dj / 2) if pair else (i, j)
            sx, sy = (2 if pair and di else 1), (2 if pair and dj else 1)
            h = 0.008 + random.uniform(-0.0015, 0.0)
            box(((ci + 0.5 - NB / 2) * CELL, (cj + 0.5 - NB / 2) * CELL, h / 2), (sx * CELL - 0.004, sy * CELL - 0.004, h),
                M_BRICK, rot=(0, 0, random.uniform(-0.012, 0.012)), name='brick')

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

    BLD_H = 3.6   # building height (m)
    # ---------------- scene (metres on the plate -> scene units). Sun travels towards +x +y; the camera sees walls facing -Y and +X.
    from people import make_person
    from lamp import make_lamp
    CLOSE = {'close': (1, 2), 'close2': (0, 3), 'closef': (0, 1)}.get(a[3]) if len(a) > 3 else None   # (fascia sign, low sign) to frame
    U = TOWN_SCALE / ADULT_M
    P = lambda x, y, z=0.0: (x * U, y * U, GND + z * U)
    M_WALL = mat('standin_cream', lin('#E8E0D0'), 0.8, bevel=0.004)
    M_DOOR = mat('standin_door', lin('#A8846A'), 0.6, bevel=0.003)
    M_GLASS = mat('standin_glass', lin('#9FB4C4'), 0.15, bevel=0.002)
    DOOR_W, DOOR_H = 0.9, 2.1

    def building(cx, yf, bw, bd, bh, win_dx=1.35, turn=0):   # win_dx: door middle to window middle; turn: about the door's ground point
        """Plain cream box, front wall at y = yf facing -Y: a recessed door in the middle and one recessed window beside it."""
        body = box(P(cx, yf + bd / 2, bh / 2), (bw * U, bd * U, bh * U), M_WALL, name='building')
        cuts = [box(P(cx, yf, DOOR_H / 2 - 0.1), (DOOR_W * U, 0.24 * U, (DOOR_H + 0.2) * U), None, name='cut'),
                box(P(cx + win_dx, yf, 1.55), (0.8 * U, 0.16 * U, 1.0 * U), None, name='cut')]
        for c in cuts:
            md = body.modifiers.new('cut', 'BOOLEAN')
            md.operation, md.object = 'DIFFERENCE', c
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        body.modifiers.clear()
        body.data = me
        for c in cuts:
            bpy.data.objects.remove(c)
        obs = [body, box(P(cx, yf + 0.10, DOOR_H / 2), (DOOR_W * U, 0.04 * U, DOOR_H * U), M_DOOR, name='door'),
               box(P(cx + win_dx, yf + 0.06, 1.55), (0.8 * U, 0.03 * U, 1.0 * U), M_GLASS, name='glass')]
        piv = Vector((cx * U, yf * U, 0))
        for o in obs:
            o.matrix_basis = Matrix.Translation(piv) @ Matrix.Rotation(R(turn), 4, 'Z') @ Matrix.Translation(-piv) @ o.matrix_basis
        return dict(cx=cx, yf=yf, w=bw, h=bh, turn=turn)

    # A at the back, sign wall facing -Y (sunlit); B on the left, turned 90: sign wall facing +X (in shade, seen by the camera)
    BLD = [building(1.8, 3.0, 6.0, 1.8, BLD_H, 1.9), building(-2.6, -0.5, 6.0, 2.0, BLD_H, 1.9, turn=90)]
    signs = []
    for txt, b, th in (('My Studio', BLD[0], 'coral'), ('Travel', BLD[1], 'teal')):
        s = make_sign(txt, P(b['cx'], b['yf']), b['turn'], TOWN_SCALE, mount='fascia', theme=th, door_top=DOOR_H, facade_w=b['w'], roof_z=b['h'])
        s['facade_m'] = b['w']
        signs.append(s)
    signs.append(make_sign('Say Hello', P(0.2, -3.0), mount='low', theme='lilac'))
    signs.append(make_sign('My Work', P(3.6, 0.8), mount='low', theme='cream'))
    make_person('A', P(2.4, -2.4), 30, TOWN_SCALE)
    lamp = make_lamp(P(4.4, -3.2), 0, TOWN_SCALE, style='lantern')

    # ---------------- self-check: ray-cast masks per part
    bpy.context.view_layer.update()
    rt, up = cam.matrix_world.col[0].xyz.copy(), cam.matrix_world.col[1].xyz.copy()
    ORTHO = 3.5

    def corners(s):
        w, h, _ = s['size_m']
        zc, z0 = s['center_m'], (s['center_m'] - s['size_m'][1] / 2 if s['mount'] == 'fascia' else 0.0)
        return [s.matrix_world @ Vector((sx * w / 2, y, z)) for sx in (-1, 1) for y in (-0.28, 0.12) for z in (z0, zc + h / 2)]

    if CLOSE:   # close-up: the same scene, the camera slid in its own plane and zoomed on one fascia sign + one low sign
        q = [p - cam.location for i in CLOSE for p in corners(signs[i])]
        us, vs = [p @ rt for p in q], [p @ up for p in q]
        cam.location += rt * (max(us) + min(us)) / 2 + up * (max(vs) + min(vs)) / 2
        ORTHO = cd.ortho_scale = max(max(us) - min(us), max(vs) - min(vs)) + 0.12
        bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def px(p):
        v = world_to_camera_view(sc, cam, Vector(p))
        return v.x * RES, (1 - v.y) * RES

    hit = {}

    def cast_(x, y):
        if (y, x) not in hit:
            o = cam.location + rt * ((x + 0.5) / RES - 0.5) * ORTHO + up * (0.5 - (y + 0.5) / RES) * ORTHO
            ok, _, nrm, _, ob, _ = sc.ray_cast(dg, o, -VIEW)
            hit[(y, x)] = (ob.name, nrm.copy()) if ok else ('', None)
        return hit[(y, x)]

    def masks(points, names, face=Vector((0, -1, 0))):
        def tag(x, y):   # '#band' = a hit that faces the way the sign faces: on the side object that is the border ring
            n, nrm = cast_(x, y)
            return n + ('#band' if n and nrm.dot(face) > 0.9 else '')
        return masks_(points, names, tag)

    def masks_(points, names, cast):
        """names: object name -> key. Returns key -> pixels (inner pixels when there are enough, else every pixel)."""
        c = [px(p) for p in points]
        x0, x1 = max(int(min(p[0] for p in c)) - 2, 1), min(int(max(p[0] for p in c)) + 3, RES - 1)
        y0, y1 = max(int(min(p[1] for p in c)) - 2, 1), min(int(max(p[1] for p in c)) + 3, RES - 1)
        strict, loose = {k: [] for k in names.values()}, {k: [] for k in names.values()}
        for y in range(y0, y1):
            for x in range(x0, x1):
                n = cast(x, y)
                if n in names:
                    loose[names[n]].append((y, x))
                    if all(names.get(cast(x + dx, y + dy)) == names[n] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        strict[names[n]].append((y, x))
        return {k: strict[k] if len(strict[k]) >= 12 else loose[k] for k in loose}, loose

    info = []
    for s in signs:
        w, h, _ = s['size_m']
        mw, zc = s.matrix_world, s['center_m']
        base, top = px(mw @ Vector((0, 0, zc - CAP_M / 2))), px(mw @ Vector((0, 0, zc + CAP_M / 2)))
        d = dict(text=s['text'], lines=list(s['lines']), theme=s['theme'], mount=s['mount'], pill_m=[round(w, 2), round(h, 2), round(s['size_m'][2], 2)],
                 fits=bool(s['fits']), top_m=round(zc + h / 2, 2), cap_px=round(base[1] - top[1], 1),
                 under_m=round(zc - h / 2, 2), need_m=round(s['need_m'], 2), limit_m=round(s['limit_m'], 2))
        nm = {v + '#band': k for k, v in dict(s['parts']).items()}   # front-facing hits: letters, face, rim, dot
        nm[dict(s['parts'])['side']] = 'side'
        nm[dict(s['parts'])['side'] + '#band'] = nm[dict(s['parts'])['rim'] + '#band'] = 'ring'   # the whole theme-coloured border
        nm[dict(s['parts'])['mount']] = nm[dict(s['parts'])['mount'] + '#band'] = 'mount'
        nm[dict(s['parts'])['letters']] = 'letside'
        fwd = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()
        d['_pts'], al = masks(corners(s), nm, fwd)
        if len(al['face']) > 50:   # (a sign outside a close-up frame has no pixels)
            fy, fxs = [y for y, _ in al['face']], sorted(x for _, x in al['face'])
            d['face_box'] = [fxs[0], min(fy), fxs[-1] + 1, max(fy) + 1]
            xc = fxs[len(fxs) // 2]
            ftop = min(y for y, x in al['face'] if x == xc)
            d['ring_top_px'] = sum(1 for y, x in al['ring'] if x == xc and y < ftop)
            d['wall_top_px'] = sum(1 for y, x in al['side'] if x == xc and y < ftop)
        if s['mount'] == 'low' and al['mount']:   # the legs sit on different pixel rows: median mount pixels per row = one leg's width
            rows_ = {}
            for y, _ in al['mount']:
                rows_[y] = rows_.get(y, 0) + 1
            d['leg_px'] = sorted(rows_.values())[len(rows_) // 2]
        zs = [v.co.z for v in bpy.data.objects[dict(s['parts'])['letters']].data.vertices]
        d['desc_clear_m'], d['asc_clear_m'] = round(min(zs) - (zc - h / 2 + RIM_W), 3), round(zc + h / 2 - RIM_W - max(zs), 3)
        sxm = RES / ORTHO * U * math.sqrt(0.5)   # screen px per sign metre along the sign (heading 0)
        ex = lambda k: (min(x for _, x in al[k]), max(x for _, x in al[k]) + 1) if al.get(k) else None
        fx, lx_, bx = ex('face'), ex('letters'), ex('badge')
        if fx and lx_:
            g0 = min(lx_[0], bx[0]) if bx else lx_[0]
            d['group_off_m'] = round(((g0 + lx_[1]) / 2 - (fx[0] + fx[1]) / 2) / sxm, 3)
            if bx:
                d['dot_d_m'], d['dot_gap_m'] = round((bx[1] - bx[0]) / sxm, 3), round((lx_[0] - bx[1]) / sxm, 3)
        for k in ('door_gap_m', 'roof_clear_m'):
            if k in s:
                d[k] = round(s[k], 2)
        if s['mount'] == 'fascia':   # the wall just left of the pill (its shadow falls right and down)
            c = [px(mw @ Vector((-w / 2 - dx, 0, zc + dz))) for dx, dz in ((0.6, -0.2), (0.2, 0.2))]
            d['_wall'] = [(y, x) for y in range(int(c[1][1]), int(c[0][1])) for x in range(int(c[0][0]), int(c[1][0]))
                          if 0 < x < RES and 0 < y < RES and cast_(x, y)[0].startswith('building')]
        if 'facade_m' in s:
            d['of_facade'] = round(w / s['facade_m'], 2)
        info.append(d)
    lm = lamp.matrix_world
    lamp_pts = masks([lm @ Vector((sx * 0.3, sy * 0.3, z)) for sx in (-1, 1) for sy in (-1, 1) for z in (0, 1.9)], {dict(lamp['parts'])['body'] + sfx: 'body' for sfx in ('', '#band')})[0]['body']

    bpy.ops.render.render(write_still=True)
    A = np.array(bpy.data.images.load(OUT).pixels[:], dtype=np.float32).reshape(RES, RES, 4)[::-1, :, :3] * 255
    L601 = np.array([0.299, 0.587, 0.114])

    def stat(v, half=None):
        if len(v) < 4:
            return None
        p_ = A[tuple(np.array(v).T)]
        Ls = p_ @ L601
        if half:   # 'hi' = the lit half, 'lo' = the shaded half
            p_ = p_[Ls >= np.median(Ls)] if half == 'hi' else p_[Ls <= np.median(Ls)]
        rgb = np.median(p_, axis=0)
        return dict(rgb=[int(round(c)) for c in rgb], L=round(float(rgb @ L601), 1), S=int(round(100 * (rgb.max() - rgb.min()) / max(rgb.max(), 1))), n=len(v))

    fails = []
    for i_ in info:
        pts = i_.pop('_pts')
        for k in ('letters', 'letside', 'face', 'ring', 'badge'):
            i_[k] = stat(pts.get(k, []))
        if '_wall' in i_:
            i_['wall'] = stat(i_.pop('_wall'))
            if i_['wall'] and i_['face']:
                i_['face_vs_wall_L'] = round(i_['face']['L'] - i_['wall']['L'], 1)
        i_['side'] = stat(pts['side'], 'hi')
        i_['leg_lit'], i_['leg_shade'] = stat(pts['mount'], 'hi'), stat(pts['mount'], 'lo')
        if i_['letters'] and i_['face']:
            i_['letter_vs_face_L'] = round(abs(i_['letters']['L'] - i_['face']['L']), 1)
            if i_['letter_vs_face_L'] < 150:
                fails.append('%s: letters only %.0f L off the face' % (i_['text'], i_['letter_vs_face_L']))
        if i_['ring'] and i_.get('wall'):
            i_['ring_vs_wall_L'] = round(i_['ring']['L'] - i_['wall']['L'], 1)
        if not i_['fits']:
            fails.append('%s: pill %.2f m is over its limit %.2f m' % (i_['text'], i_['pill_m'][0], i_['limit_m']))
    json.dump(dict(res=RES, samples=SAMPLES, close=bool(CLOSE), px_per_m=round(RES / ORTHO * U, 2), font=_FONT['font'].name if _FONT.get('font') else 'builtin', font_size=round(_FONT['k'], 4), stem_cap=round(_FONT['stem_cap'], 3), track=TRACK,
                   base=dict(face=FACE_HEX, letters=LETTER_HEX, letter_side=LETTER_SIDE_HEX, themes=THEMES), signs=info,
                   lamp=dict(lit=stat(lamp_pts, 'hi'), shade=stat(lamp_pts, 'lo')), fails=fails), open(OUT + '.json', 'w'), indent=1)
    print('FAILS', fails)
