# Reusable STREET LAMP for the portfolio city (clay / vinyl diorama style, as people.py and animals.py).
#
# Import (no side effects):
#   sys.path.insert(0, elements_dir); from lamp import make_lamp, TOWN_SCALE
#   root = make_lamp((x, y, ground_z), heading_deg=135, scale=TOWN_SCALE, style='lantern', lit=True, pool=False)
# style 'lantern' (default: four-sided post-top paper lantern) | 'globe' (shepherd's crook arm, hanging globe under a dark cap).
# heading: degrees about Z; at 0 the globe arm reaches towards -Y (as people.py faces). scale: world height of a standing
# 1.75 m ADULT (the same number you give make_person); the lamp is HEIGHT_M = 3.5 m (2.0 x adult). lit=False: plain frosted head.
# glow: core emission strength override (default GLOW_E[style], tuned for the daytime rig).
# r4: by day a tall lamp has a lit head and NO light on the ground. pool=True (with lit=True) adds one weak, plain warm, shadowless spot
# (root['parts']['pool'], at most about +6 L on sunlit paving) parented to the root: for dusk scenes only.
# The metal is one plain charcoal material: it knows nothing about the scene's lights.
# Returns the root empty (feet on its z); root['parts'] = {'body', 'head'[, 'pool']} object names, root['height_m'].
#
# Run: blender -b -P lamp.py -- <absolute out.png> <samples> [size] [mode] [x0,y0,x1,y1]
# mode: '-' normal | 'unlit' (lit=False) | 'rot' (both lamps turned 180 degrees) | 'pool' (pool=True); flags combine ('rot+pool') |
# 'cal' (rows of heads at several glow settings, no figures; a 4th item per entry = metal base colour, for a metal sweep). Last arg: render only that pixel box.
# Standard plate + paving, one lamp of each style, people.py adult 'A' and animals.py sitting dog for scale.
# Also writes <out>.json (heights, pole px, head RGB / hue / clip, pole lit / shade RGB; masks = ray-cast pixels of each part,
# clip = max channel >= 250, lit = normal . sun > 0.3, shade = < -0.1, pole = body between 0.6 and 2.4 m).
# Also per lamp: head core (top quarter by L) / rim (10 to 30 pct) RGB, pool rings (sunlit paving, L601 by radius), contact min L.
# r3: top_lit / top_shade (roof, cap, arm), shape (lantern glass and lid, screen px), globe_core, pool2 (delta RGB over far paving,
# size along both axes, the lamp's own sun shadow inside the pool).
# Shared rig (render, grade, camera, backdrop, sun, fill, world, plate, plinth, paving) is copied unchanged from
# diorama_nike.py; its building-local lights (door / deck spill, shade fill) are not used here.
import sys, os, math
import bpy, bmesh
from mathutils import Vector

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
_emission = glow   # make_lamp has an argument called glow


# ---------------------------------------------------------------- lamp
TOWN_SCALE = 0.37   # as people.py: world height of a standing adult
ADULT_M = 1.75      # the lamp is modelled in metres; root scale = scale / ADULT_M
HEIGHT_M = 3.5      # r2: 2.0 x adult
# r4: ONE plain metal material for every dark part: a fixed, slightly cool charcoal (linear RGB). No light-dependent terms.
CHAR = (0.053, 0.084, 0.131, 1)
CHAR_SPEC = 0.25     # specular: the plain way to lift the shaded side (it mirrors sky and paving); 0.5 turns the pole brown
GLOW_BASE = (0.10, 0.075, 0.05, 1)   # dark body: the emission alone sets the head colour, so the sunlit side cannot clip on top
# emission = GLOW_E x a 3-stop ramp: bright cream core -> paper body -> warmer rim. AgX washes bright colours out, so the
# scene colours are far more orange than the rendered targets (248,232,200) / (255,250,228) / (240,205,150).
GLOW_CORE, GLOW_BODY, GLOW_RIM = (1.0, 0.60, 0.20), (0.34, 0.30, 0.068), (0.24, 0.10, 0.008)
GLOW_E = {'globe': 5.0, 'lantern': 5.0}                                # tuned on the daytime rig
GLOW_MID = (0.64, 0.35, 0.080)   # globe only: between core and body, so the red channel still clips past the core
GLOW_STOPS = {'globe': (0.034, 0.09, 0.22, 0.70), 'lantern': (0.20, 0.68, 1.10)}   # where core / body / rim sit (globe: 1 - N.V; lantern: panel radius)
# pool=True only: a weak plain warm light (positive RGB; light only adds)
POOL_W = {'globe': 2.5, 'lantern': 2.5}                    # watts of the lamp-local pool light at TOWN_SCALE
POOL_DEG = {'globe': 72, 'lantern': 64}                    # spot cone along the long axis (local X, along the kerb): pool about 2.4 m
POOL_SQUASH = 0.5                                          # short axis (local Y, along the globe's arm) / long axis: 2.4 m by 1.2 m
POOL_COL = (1.0, 0.75, 0.45)
FROST_HEX = '#E9E2D2'                # lit=False head
# lit=False lantern: flat paper panels catch far less sun than the globe, so the cream comes from a soft self-lit paper (dim diffuse + emission)
FROST_LANTERN = ((0.20, 0.19, 0.16, 1), (1.39, 1.11, 0.54, 1))


def _skin(bm, rings, smooth):
    seg = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])).smooth = smooth
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def _lathe(bm, prof, f=0.0, seg=24, square=False):
    """Revolve [(radius, z), ...] about the vertical at f metres forward (-Y). square = four flat sides, radius = half width."""
    k, ph, n = (2 ** 0.5, math.pi / 4, 4) if square else (1.0, 0.0, seg)
    _skin(bm, [[bm.verts.new((max(r, 1e-4) * k * math.cos(ph + 2 * math.pi * i / n), -f + max(r, 1e-4) * k * math.sin(ph + 2 * math.pi * i / n), z))
                for i in range(n)] for r, z in prof], not square)


def _tube(bm, pts, r0, r1, side, seg=12):
    """Round tube along pts (Vectors), radius r0 -> r1; side = any vector not along the path."""
    rings, n = [], len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (side - side.dot(t) * t).normalized()
        v, r = t.cross(u), r0 + (r1 - r0) * i / (n - 1)
        rings.append([bm.verts.new(p + r * (math.cos(a) * u + math.sin(a) * v)) for a in (2 * math.pi * j / seg for j in range(seg))])
    _skin(bm, rings, True)


def _ball(r, z, n=12):
    return [(r * math.sin(math.pi * i / n), z - r * math.cos(math.pi * i / n)) for i in range(n + 1)]


def _head_mat(style, e, hc):
    """Glowing head: bright cream core fading to a warmer, dimmer rim (globe: by view angle; lantern: per paper panel)."""
    nm = 'lamp_glow_%s_%.2f_%d' % (style, e, hash((GLOW_CORE, GLOW_MID, GLOW_BODY, GLOW_RIM, GLOW_STOPS[style])) % 99991)
    m = bpy.data.materials.get(nm)
    if m:
        return m
    m = mat(nm, GLOW_BASE, 0.5, bevel=0.0)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')

    def math_(op, x, y=None):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((x, y)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs['Value']

    DMAX = 1.5   # the ramp factor is clamped to 0..1: panel corners reach 1.41
    if style == 'globe':
        lw = N.new('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.5
        d = math_('DIVIDE', lw.outputs['Facing'], DMAX)            # 0 facing the camera, 1 at the silhouette
    else:
        sub = N.new('ShaderNodeVectorMath')
        sub.operation = 'SUBTRACT'
        L.new(N.new('ShaderNodeTexCoord').outputs['Object'], sub.inputs[0])
        sub.inputs[1].default_value = hc
        xyz = N.new('ShaderNodeSeparateXYZ')
        L.new(sub.outputs['Vector'], xyz.inputs['Vector'])
        u = math_('MINIMUM', math_('ABSOLUTE', xyz.outputs['X']), math_('ABSOLUTE', xyz.outputs['Y']))   # along the panel
        u, v = math_('DIVIDE', u, 0.22), math_('DIVIDE', xyz.outputs['Z'], 0.431)   # panel half width / half height
        d = math_('DIVIDE', math_('SQRT', math_('ADD', math_('MULTIPLY', u, u), math_('MULTIPLY', v, v))), DMAX)   # 0 panel centre, 1 edge
    ramp = N.new('ShaderNodeValToRGB')
    if style == 'globe':
        ramp.color_ramp.interpolation = 'EASE'   # r3: a held core (0.35 of the diameter) that eases into the body, no linear cone
    els = ramp.color_ramp.elements
    cols = (GLOW_CORE, GLOW_MID, GLOW_BODY, GLOW_RIM) if style == 'globe' else (GLOW_CORE, GLOW_BODY, GLOW_RIM)
    for _ in cols[2:]:
        els.new(0.5)
    for el, pos, c in zip(els, GLOW_STOPS[style], cols):
        el.position, el.color = pos / DMAX, tuple(c) + (1,)
    L.new(d, ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = e
    return m


def make_lamp(location=(0, 0, 0), heading_deg=0.0, scale=TOWN_SCALE, style='lantern', lit=True, glow=None, pool=False):
    """Build one street lamp; returns the root empty (body and head are its children; pool=True adds a weak ground light). Feet on the root's z."""
    assert style in ('globe', 'lantern'), style
    D = bpy.data.materials
    m_body = D.get('lamp_charcoal')
    if not m_body:
        m_body = mat('lamp_charcoal', CHAR, 0.6, bump=0.15, bscale=400, fine=0.08, fscale=300, bevel=0.003)
        next(n for n in m_body.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = CHAR_SPEC
    body, head = bmesh.new(), bmesh.new()
    top = 2.95 if style == 'globe' else 2.309
    # base collar, plinth, ring and tapered shaft: one profile (r2: r1 profile, radii x1.4, base 0.63 m tall = 0.18 H)
    _lathe(body, [(0.25, 0), (0.25, 0.08), (0.175, 0.12), (0.147, 0.49), (0.175, 0.52), (0.175, 0.585), (0.105, 0.63), (0.073, top)])
    if style == 'globe':
        _lathe(body, [(0.073, 2.84), (0.10, 2.86), (0.10, 2.93), (0.073, 2.95)])                         # ring under the arm
        arc = [Vector((0, 0, 2.84)), Vector((0, 0, 3.05))] + [Vector((0, -(0.28 - 0.28 * math.cos(a)), 3.16 + 0.28 * math.sin(a)))
                                                              for a in (math.pi * i / 16 for i in range(17))] + [Vector((0, -0.56, 3.09))]
        _tube(body, arc, 0.067, 0.05, Vector((1, 0, 0)))                                                 # shepherd's crook, top at 3.50
        _lathe(body, [(0.04, 3.17), (0.07, 3.10), (0.18, 3.05), (0.21, 3.01), (0.19, 2.99)], f=0.56)     # dark cap, 0.6 of the globe
        _lathe(head, _ball(0.35, 2.69, 16), f=0.56, seg=32)                                              # globe 0.70 m = 0.20 H
        hc, hr, pool_z = (0.0, -0.56, 2.69), 0.35, 2.30
    else:
        # r4: glass 1.1 tall per wide on screen (it grew 0.076 m downwards) under a low pitched lid (0.4 of the glass height)
        _lathe(body, [(0.073, 2.249), (0.125, 2.309), (0.125, 2.369), (0.085, 2.389), (0.085, 2.439)])   # cup under the lantern
        _lathe(body, [(0.195, 2.429), (0.215, 2.444), (0.215, 2.479), (0.19, 2.489)], square=True)        # floor plate
        _lathe(head, [(0.18, 2.473), (0.25, 3.335)], square=True)                                        # four paper panels
        for sx in (-1, 1):
            for sy in (-1, 1):   # frame bars: 0.042 m = 3 px at 1200 px town size
                _tube(body, [Vector((sx * 0.184, sy * 0.184, 2.463)), Vector((sx * 0.254, sy * 0.254, 3.345))], 0.021, 0.021, Vector((-sy, sx, 0)), seg=8)
        # the lid's near corner to its apex is what reads as "roof" from the iso camera: the rise + the corner's drop = 0.4 of the glass
        _lathe(body, [(0.262, 3.325), (0.276, 3.33), (0.276, 3.348), (0.06, 3.388)], square=True)        # rim + low pitched lid
        _lathe(body, [(0.03, 3.38)] + _ball(0.045, 3.45, 8)[2:])                                         # finial on a short neck, top at 3.495
        hc, hr, pool_z = (0.0, 0.0, 2.904), 0.25, 2.53
    if lit:
        m_head = _head_mat(style, GLOW_E[style] if glow is None else glow, hc)
    else:
        m_head = D.get('lamp_frost') or mat('lamp_frost', lin(FROST_HEX), 0.35, bevel=0.0)
        if style == 'lantern':
            m_head = D.get('lamp_frost_lantern') or _emission(mat('lamp_frost_lantern', FROST_LANTERN[0], 0.35, bevel=0.0), FROST_LANTERN[1], 1.0)
    root = bpy.data.objects.new('lamp_' + style, None)
    root.location, root.rotation_euler, root.scale = location, (0, 0, R(heading_deg)), (scale / ADULT_M,) * 3
    col = bpy.context.scene.collection
    col.objects.link(root)
    parts = {}
    for key, bm, m, bev in (('body', body, m_body, 0.015), ('head', head, m_head, 0.0)):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('lamp.' + key)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        ob = bpy.data.objects.new('lamp.' + key, me)
        ob.parent = root
        col.objects.link(ob)
        if bev:   # soft edges: 0.015 m is about 1.1 px at 1200 px town size
            md = ob.modifiers.new('bev', 'BEVEL')
            md.width, md.segments, md.limit_method, md.angle_limit, md.harden_normals = bev, 2, 'ANGLE', R(35), True
        parts[key] = ob.name
    if lit:   # the glowing head is camera-only: it lights nothing, so the metal stays charcoal
        ob.visible_diffuse = ob.visible_glossy = False
    if lit and pool:   # optional weak warm spot under the head, travels with the root; light linking keeps it off every lamp
        nopool = bpy.data.collections.get('lamp_no_pool') or bpy.data.collections.new('lamp_no_pool')
        for key in ('body', 'head'):
            nopool.objects.link(bpy.data.objects[parts[key]])
            nopool.collection_objects[-1].light_linking.link_state = 'EXCLUDE'
        l = bpy.data.lights.new('lamp.pool', 'SPOT')
        l.energy, l.color = POOL_W[style] * (scale / TOWN_SCALE) ** 2, POOL_COL     # same pool brightness at any lamp scale
        l.spot_size, l.spot_blend = R(POOL_DEG[style]), 1.0
        l.use_shadow = False   # or the pole and floor plate cut a hole in the pool
        ob = bpy.data.objects.new('lamp.pool', l)
        ob.light_linking.receiver_collection = nopool
        ob.parent, ob.location = root, (hc[0], hc[1], pool_z)    # lights shine along local -Z: straight down
        ob.scale = (1, POOL_SQUASH, 1)                           # a squashed cone: an ellipse on the ground
        col.objects.link(ob)
        parts['pool'] = ob.name
    root['parts'], root['height_m'], root['head_c'], root['head_r'], root['style'] = parts, HEIGHT_M, hc, hr, style
    return root


if __name__ == '__main__':
    import json, random, colorsys
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [size] [mode] [x0,y0,x1,y1]"
    OUT, SAMPLES, RES = a[0], int(a[1]) if len(a) > 1 else 64, int(a[2]) if len(a) > 2 else 1200
    MODE = a[3] if len(a) > 3 else ''
    CROP = [int(v) for v in a[4].split(',')] if len(a) > 4 else None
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

    # ---------------- scene: laid out so no one stands in a neighbour's shadow (sun travels towards +x +y)
    lamps, adult = [], None
    if MODE == 'cal':
        CAL = json.loads(os.environ.get('LAMP_CAL', '[]'))   # [[style, e, [stop0, stop1, stop2]], ...] up to 10
        for i, (st_, e, stops, *cb) in enumerate(CAL):
            GLOW_STOPS[st_] = tuple(stops)
            t = (-0.9 + 0.45 * (i // 2)) * 0.7071
            o = -0.3 if i % 2 == 0 else 0.3
            if cb:   # metal sweep (up to 6 lamps): a fresh charcoal per lamp, staggered so no lamp stands in another's shadow
                if bpy.data.materials.get('lamp_charcoal'):
                    bpy.data.materials['lamp_charcoal'].name = 'lamp_charcoal_%d' % i
                CHAR, CHAR_SPEC, t, o = tuple(cb[0][:3]) + (1,), (list(cb[0]) + [CHAR_SPEC])[3], t + 0.16 * (i % 2), o + 0.2 * (i // 2)   # base = [r, g, b(, specular)]
            lamps.append(make_lamp((t + o, t - o, GND), 135 if st_ == 'globe' else 0, style=st_, glow=e))
    else:
        from people import make_person
        from animals import make_animal
        TURN, KW = 180 if 'rot' in MODE else 0, dict(lit='unlit' not in MODE, pool='pool' in MODE)
        lamps.append(make_lamp((-0.65, -0.35, GND), 135 + TURN, style='globe', **KW))
        lamps.append(make_lamp((0.45, -0.25, GND), TURN, style='lantern', **KW))
        adult = make_person('A', (0.318, -0.955, GND), 30, TOWN_SCALE)
        make_animal('dog', (0.92, -0.566, GND), 10, TOWN_SCALE, pose='sit')

    # ---------------- self-check + ray-cast masks
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    wz = lambda root, skip=(): [(ob.matrix_world @ Vector(c)).z for ob in root.children if ob.type == 'MESH'
                                and not any(s in ob.name for s in skip) for c in ob.bound_box]
    rt, up = cam.matrix_world.col[0].xyz, cam.matrix_world.col[1].xyz
    sun_d = SUN_POS.normalized()
    PXM = RES / 3.5 * TOWN_SCALE / ADULT_M   # px per metre across the screen

    def px(p):
        v = world_to_camera_view(sc, cam, Vector(p))
        return v.x * RES, (1 - v.y) * RES

    def cast(x, y):
        o = cam.location + rt * ((x + 0.5) / RES - 0.5) * 3.5 + up * (0.5 - (y + 0.5) / RES) * 3.5
        return sc.ray_cast(dg, o, -VIEW)

    info = []
    for root in lamps:
        zs = wz(root)
        assert abs(min(zs) - GND) < 1e-3, "lamp feet are not on the ground"
        h = max(zs) - GND
        assert abs(h / TOWN_SCALE * ADULT_M - HEIGHT_M) < 0.06, "lamp height %.2f m" % (h / TOWN_SCALE * ADULT_M)
        mw, parts = root.matrix_world, dict(root['parts'])
        cx, cy = px(mw @ Vector(root['head_c']))
        bx, by = px(root.location)
        x0, x1 = int(min(bx, cx) - 0.6 * PXM), int(max(bx, cx) + 0.6 * PXM)
        y0, y1 = int(px(root.location + Vector((0, 0, h)))[1] - 4), int(by + 0.45 * PXM)
        m = dict(head=[], lit=[], shade=[], contact=[], top_lit=[], top_shade=[], roof=[])
        ztop = GND + (2.97 if root['style'] == 'globe' else 3.325) * TOWN_SCALE / ADULT_M
        zfin = GND + 3.39 * TOWN_SCALE / ADULT_M
        sm = root.scale[0]
        zlo, zhi = (GND + q * TOWN_SCALE / ADULT_M for q in (0.6, 2.4))
        for y in range(y0, y1):
            for x in range(x0, x1):
                hit, loc, nor, _, ob, _ = cast(x, y)
                if not hit:
                    continue
                if ob.name == parts['head']:
                    m['head'].append((y, x))
                elif ob.name[:5] in ('brick', 'joint') and (loc.xy - root.location.xy).length < 0.45 * sm:
                    m['contact'].append((y, x))   # paving within 0.2 m of the base flange
                elif ob.name == parts['body'] and (zlo < loc.z < zhi or loc.z > ztop):
                    d, k_ = nor.dot(sun_d), '' if loc.z < zhi else 'top_'
                    if k_ and loc.z < zfin:
                        m['roof'].append((y, x))
                    if d > 0.3:
                        m[k_ + 'lit'].append((y, x))
                    elif d < -0.1:
                        m[k_ + 'shade'].append((y, x))
        pc = mw @ Vector((root['head_c'][0], root['head_c'][1], 0))   # pool centre: the ground under the head
        for ri in range(1, 33):                                        # rings every 0.1 m, sunlit paving only
            pts = []
            for k in range(64):
                q = pc + Vector((math.cos(k * math.pi / 32), math.sin(k * math.pi / 32), 0)) * (0.1 * ri * sm)
                x, y = (int(v) for v in px(q))
                if not (0 <= x < RES and 0 <= y < RES):
                    continue
                hit, loc, nor, _, ob, _ = cast(x, y)
                if hit and ob.name.startswith('brick') and not sc.ray_cast(dg, loc + Vector((0, 0, 0.002)), sun_d)[0]:
                    pts.append((y, x))
            m['ring%02d' % ri] = pts
        # pool ellipse: every paving pixel within twice the 2.4 m x 1.2 m ellipse: (y, x, local x m, local y m, sunlit, m from the pole)
        pe, iw = [], mw.inverted()
        sa, sb = sun_d.cross(Vector((0, 0, 1))).normalized(), sun_d.cross(sun_d.cross(Vector((0, 0, 1)))).normalized()
        suns = [sun_d] + [(sun_d + 0.158 * (ca * sa + cb * sb)).normalized() for ca, cb in ((1, 0), (-1, 0), (0, 1), (0, -1))]   # 9 deg half angle
        cs = [px(pc + mw.to_3x3() @ Vector((sx_ * 2.5, sy_ * 2.5, 0))) for sx_ in (-1, 1) for sy_ in (-1, 1)]
        st_ = 2 if RES >= 1200 else 1   # every other pixel at full size: the ray casts are the slow part
        for y in range(int(min(c_[1] for c_ in cs)), int(max(c_[1] for c_ in cs)) + 1, st_):
            for x in range(int(min(c_[0] for c_ in cs)), int(max(c_[0] for c_ in cs)) + 1, st_):
                if not (4 <= x < RES - 4 and 4 <= y < RES - 4):
                    continue
                hit, loc, nor, _, ob, _ = cast(x, y)
                if hit and ob.name[:5] in ('brick', 'joint'):
                    q = iw @ loc
                    lx, ly = q.x - root['head_c'][0], q.y - root['head_c'][1]
                    if (lx / 2.4) ** 2 + (ly / 1.2) ** 2 < 1:
                        occ = [sc.ray_cast(dg, loc + Vector((0, 0, 0.002)), s_)[0] for s_ in suns]
                        pe.append((y, x, lx, ly, 0 if occ[0] else (1 if any(occ) else 2), math.hypot(q.x, q.y)))   # 0 shadow, 1 penumbra, 2 full sun
        ym = int(px(root.location + Vector((0, 0, 1.5 * TOWN_SCALE / ADULT_M)))[1])
        pole = sum(1 for x in range(x0, x1) if (lambda r_: r_[0] and r_[4].name == parts['body'])(cast(x, ym)))
        info.append(dict(style=root['style'], glow=bpy.data.objects[parts['head']].data.materials[0].name, height_units=round(h, 4),
                         height_px=round(by - px(root.location + Vector((0, 0, h)))[1], 1), pole_px=pole, head_px=[round(cx, 1), round(cy, 1)], _m=m, _pe=pe,
                         _apex_y=px(mw @ Vector((0, 0, 3.388)))[1]))
    res = dict(size=RES, samples=SAMPLES, px_per_m=round(PXM, 2), lamps=info)
    if adult:
        ah = max(wz(adult, ('balloon', 'string'))) - GND
        res['adult_units'], res['lamp_over_adult'] = round(ah, 4), [round(i_['height_units'] / ah, 3) for i_ in info]

    bpy.ops.render.render(write_still=True)

    A = np.array(bpy.data.images.load(OUT).pixels[:], dtype=np.float32).reshape(RES, RES, 4)[::-1, :, :3] * 255
    L601 = np.array([0.299, 0.587, 0.114])
    for i_ in info:
        rings = {}
        pe = np.array(i_.pop('_pe'), dtype=float)
        if CROP and len(pe):
            pe = pe[A[pe[:, 0].astype(int), pe[:, 1].astype(int)].sum(1) > 0]
        for key, pts in i_.pop('_m').items():
            if not pts:
                continue
            P = A[tuple(np.array(pts).T)]
            P = P[P.sum(1) > 0] if CROP else P   # a crop render leaves the rest of the frame black
            if not len(P):
                continue
            if key == 'roof' and i_['style'] != 'lantern':
                continue
            if key == 'roof':   # lantern lid without the finial, against the glass (screen px)
                ry, hy, hx = np.array(pts)[:, 0], np.array(i_['_hpts'])[:, 0], np.array(i_['_hpts'])[:, 1]
                gw, gh, rh_ = int(np.ptp(hx)) + 1, int(np.ptp(hy)) + 1, round(float(ry.max() + 1 - i_['_apex_y']), 1)   # near corner of the rim to the apex
                i_['shape'] = dict(glass_px=[gw, gh], roof_h_px=rh_, roof_over_glass=round(rh_ / gh, 2), glass_tall_per_wide=round(gh / gw, 2))
                continue
            if key == 'head':
                i_['_hpts'] = pts
                if i_['style'] == 'globe':   # r3: core = inner 0.35 of the diameter; where L falls halfway from core to body
                    rr = np.hypot(np.array(pts)[:, 1] + 0.5 - i_['head_px'][0], np.array(pts)[:, 0] + 0.5 - i_['head_px'][1]) / (0.35 * PXM)
                    lh = P @ L601
                    prof = [float(lh[(rr >= q) & (rr < q + 0.1)].mean()) for q in np.arange(0, 1, 0.1)]
                    mid = (prof[0] + (prof[6] + prof[7]) / 2) / 2
                    i_['globe_core'] = dict(rgb035=[int(round(v)) for v in P[rr < 0.35].mean(0)], rgb_body=[int(round(v)) for v in P[(rr > 0.55) & (rr < 0.8)].mean(0)],
                                            L_by_r=[int(v) for v in prof], core_dia_frac=round(float(next((0.05 + 0.1 * j for j, v in enumerate(prof) if v < mid), 1)), 2))
            if key.startswith('ring'):
                rings[int(key[4:])] = (len(pts), float((P @ L601).mean()), P.mean(0))
                continue
            if key == 'contact':
                l = P @ L601
                i_[key] = dict(n=len(pts), minL=int(l.min()), p2L=int(np.percentile(l, 2)))
                continue
            mean = [float(v) for v in P.mean(0)]
            hsv = colorsys.rgb_to_hsv(*(v / 255 for v in mean))
            i_[key] = dict(n=len(pts), rgb=[int(round(v)) for v in mean], hue=round(hsv[0] * 360, 1), sat=round(hsv[1] * 100, 1))
            if key == 'head':
                l = P @ L601
                q = np.percentile(l, [10, 30, 75])
                i_[key].update(clip_pct=round(float((P.max(1) >= 250).mean()) * 100, 2), p90_max=int(np.percentile(P.max(1), 90)),
                               L=round(float(l.mean()), 1), median=[int(v) for v in np.median(P, 0)],
                               core=[int(round(v)) for v in P[l >= q[2]].mean(0)], rim=[int(round(v)) for v in P[(l >= q[0]) & (l <= q[1])].mean(0)])
        i_.pop('_hpts', None)
        i_.pop('_apex_y', None)
        far = [v for k, v in rings.items() if k >= 25 and v[0] >= 8]
        if far and len(pe):   # r3 pool: delta RGB over far paving, size along both axes, the sun shadow inside it
            fr = np.mean([v[2] for v in far], 0)
            yy, xx = pe[:, 0].astype(int), pe[:, 1].astype(int)
            B9 = np.mean([A[yy + dy, xx + dx] for dy in range(-4, 5, 2) for dx in range(-4, 5, 2)], 0)   # 9 px average: bricks and joints
            dl, e, sun_ = (B9 - fr) @ L601, (pe[:, 2] / 1.2) ** 2 + (pe[:, 3] / 0.6) ** 2, pe[:, 4] > 1
            cen = sun_ & (e < 0.2) & (pe[:, 5] > 0.45)
            pk = float(np.percentile(dl[cen], 90)) if cen.sum() > 5 else float('nan')
            def ext(ax, lim):   # full width along one axis where the gain stays above lim (sunlit pixels, 0.1 m bins)
                sel = sun_ & (np.abs(pe[:, 5 - ax]) < (0.15 if ax == 2 else 0.3)) & (pe[:, 5] > 0.4)
                bins = {}
                for v, d_ in zip(np.round(pe[sel, ax] / 2, 1) * 2, dl[sel]):
                    bins.setdefault(round(float(v), 1), []).append(d_)
                prof_ = {k: round(float(np.mean(v)), 1) for k, v in sorted(bins.items()) if len(v) >= 3}
                if lim is None:
                    return prof_
                ok = [k for k, v in prof_.items() if v > lim]
                return round(max(ok) - min(ok) + 0.2, 1) if ok else 0.0
            sh = (pe[:, 4] == 0) & (e < 1) & (pe[:, 5] > 0.3)
            i_['pool2'] = dict(far_rgb=[round(float(v), 1) for v in fr], centre_rgb=[int(round(v)) for v in B9[cen].mean(0)] if cen.sum() else None,
                               delta_rgb=[round(float(v), 1) for v in (B9[cen].mean(0) - fr)] if cen.sum() else None, peak_dL=round(pk, 1),
                               size_half_peak_m=[ext(2, pk / 2), ext(3, pk / 2)], size_plus4_m=[ext(2, 4.0), ext(3, 4.0)],
                               dL_x=ext(2, None), dL_y=ext(3, None),
                               edge_dL=round(float(dl[sun_ & (e > 0.9) & (e < 1.1)].mean()), 1), out_dL=round(float(dl[sun_ & (e > 2.5)].mean()), 1),
                               shadow_in_pool=dict(n=int(sh.sum()), minL=int((B9[sh] @ L601).min()), p5L=int(np.percentile(B9[sh] @ L601, 5)),
                                                   rgb=[int(v) for v in B9[sh].mean(0)]) if sh.sum() else None)
        if far and 'head' in i_:
            fl, hw = float(np.mean([v[1] for v in far])), 2 * (0.35 if i_['style'] == 'globe' else 0.28)
            prof = {k: round(v[1] - fl, 1) for k, v in sorted(rings.items()) if v[0] >= 8}
            near = [v for k, v in rings.items() if 0.1 * k <= 0.6 * hw and v[0] >= 8]
            peak = max(prof.values())
            rh = next((0.1 * k for k in sorted(prof) if 0.1 * k > 0.3 and prof[k] < peak / 2), None)
            nrgb = np.mean([v[2] for v in near], 0) if near else np.zeros(3)
            i_['pool'] = dict(far_L=round(fl, 1), head_minus_paving_L=round(i_['head']['L'] - fl, 1), peak_dL=peak,
                              near_dL=round(float(np.mean([v[1] for v in near])) - fl, 1) if near else None,
                              near_rgb=[int(v) for v in nrgb], near_hue=round(colorsys.rgb_to_hsv(*(nrgb / 255))[0] * 360, 1),
                              r_half_m=rh, r_half_headw=round(rh / hw, 2) if rh else None,
                              dL_by_m={('%.1f' % (0.1 * k)): v for k, v in prof.items() if k % 2 == 0})
        print('LAMP', json.dumps(i_, default=float))
    c = np.array([i_['head_px'] for i_ in info])
    pad = 0.62 * PXM
    res['heads_box'] = [int(c[:, 0].min() - pad), int(c[:, 1].min() - pad), int(c[:, 0].max() + pad), int(c[:, 1].max() + pad)]
    lum = A @ np.array([0.2126, 0.7152, 0.0722])
    res['p5'], res['p95'], res['clip_image_pct'] = int(np.percentile(lum, 5)), int(np.percentile(lum, 95)), round(float((A.max(2) >= 250).mean()) * 100, 3)
    print('IMAGE', {k: v for k, v in res.items() if k != 'lamps'})
    json.dump(res, open(OUT + '.json', 'w'), indent=1, default=float)
