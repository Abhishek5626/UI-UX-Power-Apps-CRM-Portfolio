# Street tree for the city: make_tree(), a COPY of diorama_work.py r5 open_tree (passed audit at 0.6-0.7 leaf cover).
# The kit it needs (lin, shades, mat, merged, tube, card, leaf + trunk recipes) is copied verbatim from diorama_work.py;
# diorama_work.py and diorama_hello.py keep their own copies (their audit renders stay byte-for-byte as they were).
# Use: from trees import make_tree; make_tree((x, y, z), mu)   # z = top of the planter / ground, mu = scene units per metre
# Self-check: blender -b -P trees.py
import math, random
import bpy
from mathutils import Vector, Matrix

R = math.radians


def lin(h):
    """#RRGGBB -> linear RGBA."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def shades(h, pct, n=5):
    """n linear colours around #h, spread +/-pct in display value."""
    c = lin(h)
    return [tuple(x * (1 + pct * (2 * i / (n - 1) - 1)) ** 2.2 for x in c[:3]) + (1,) for i in range(n)]


# ---------------------------------------------------------------- materials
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



def merged(name, V, F, xf, m):
    """One mesh from many transformed copies of a small template (leaves, petals); each copy is its own island."""
    vs, fs, n = [], [], len(V)
    for k, M in enumerate(xf):
        vs += [tuple(M @ v) for v in V]
        fs += [tuple(i + k * n for i in f) for f in F]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set('use_smooth', [True] * len(fs))
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tube(name, splines, m):
    """Tapered round tubes from point lists [(Vector, radius), ...] (stems, trunk, branches, handles)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', 1.0, 3, True
    for s in splines:
        sp = cu.splines.new('POLY')
        sp.points.add(len(s) - 1)
        for p, (v, r) in zip(sp.points, s):
            p.co, p.radius = (v[0], v[1], v[2], 1), r
    cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob



def card(ln, wd, droop, cup):
    """Curved leaf card: pointed, drooping along its length, cupped across. Returns (verts, faces)."""
    V = []
    for t, hw in ((0, 0.15), (0.3, 0.5), (0.65, 0.42), (1, 0.04)):
        y, z = ln * t, -droop * ln * t * t
        V += [Vector((-wd * hw, y, z + cup * wd * hw)), Vector((0, y, z)), Vector((wd * hw, y, z + cup * wd * hw))]
    F = [(r * 3 + c, r * 3 + c + 1, r * 3 + c + 4, r * 3 + c + 3) for r in range(3) for c in range(2)]
    return V, F


LEAF = card(0.02, 0.011, 0.25, 0.35)
_MATS = {}


def _mats():
    """The two My Work r5 recipes, built once per file (named tree_* so they never take a diorama's 'leaf' / 'trunk')."""
    if not _MATS or _MATS['leaf'].name not in bpy.data.materials:
        _MATS['leaf'] = mat('tree_leaf', rand=shades('#69AE8C', 0.08), rough=0.6, bevel=0.0, island=True, hue=0.012, transl=0.45)
        _MATS['trunk'] = mat('tree_trunk', lin('#6D6762'), 0.9, bump=0.9, bscale=70, drift=0.25, dscale=30, fine=0.1, fscale=200, bevel=0.0)
    return _MATS['trunk'], _MATS['leaf']


def make_tree(loc, mu, seed=7, cull=None, m_trunk=None, m_leaf=None):
    """Open-branch tree: forked trunk, visible branches, irregular leaf clusters along the twig ends (My Work r5).
    loc = world point of the trunk foot, mu = scene units per metre (diorama scripts: TOWN_SCALE / 1.75).
    cull(q) -> True drops a leaf at world point q (My Work drops leaves past the plate edge or inside its wall).
    Returns (branch object, leaves object)."""
    mt, ml = _mats() if not (m_trunk and m_leaf) else (m_trunk, m_leaf)
    mz = lambda v: v * mu
    rng = random.Random(seed)
    base = Vector(loc)
    fork = base + Vector((0, 0, mz(2.3)))
    st, tips = [[(base, mz(0.09)), (base + Vector((0, 0, mz(1.0))), mz(0.075)), (fork, mz(0.065))]], []
    for k in range(4):
        a = R(-80) + k * R(37) + rng.uniform(-0.2, 0.2)   # crown leans toward the camera (az -45)
        d = Vector((math.cos(a), math.sin(a), 0))
        p1 = fork + d * mz(rng.uniform(0.3, 0.5)) + Vector((0, 0, mz(rng.uniform(0.8, 1.2))))
        st.append([(fork, mz(0.05)), (p1, mz(0.035))])
        for j in range(3):
            b = a + rng.uniform(-0.6, 0.6)
            e = Vector((math.cos(b), math.sin(b), 0))
            p2 = p1 + e * mz(rng.uniform(0.25, 0.5)) + Vector((0, 0, mz(rng.uniform(0.3, 0.9))))
            st.append([(p1, mz(0.025)), (p2, mz(0.012))])
            tips.append((p1, p2))
    br = tube('tree_branch', st, mt)
    xf = []
    for p1, p2 in tips:   # 5-6 uneven clumps per twig: ~65% cover, gaps still show branches
        for _ in range(rng.randint(5, 6)):
            c = p1.lerp(p2, rng.uniform(0.25, 1.2)) + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.6))) * mz(0.16)
            rr = mz(rng.uniform(0.16, 0.27))
            for _ in range(rng.randint(80, 130)):
                q = c + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.7))) * rr
                if cull and cull(q):
                    continue
                d = (q - c).normalized() if (q - c).length > 1e-6 else Vector((0, 0, 1))
                xf.append(Matrix.Translation(q) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Y') @ Matrix.Scale(rng.uniform(0.7, 1.05), 4))
    return br, merged('tree_leaves', LEAF[0], LEAF[1], xf, ml)


if __name__ == '__main__':   # self-check: one tree in an empty file, same seed twice = same leaves
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MU = 0.37 / 1.75
    b1, l1 = make_tree((0, 0, 0), MU)
    b2, l2 = make_tree((3, 0, 0), MU)
    n1, n2 = len(l1.data.vertices), len(l2.data.vertices)
    top = max(v.co.z for v in l1.data.vertices) / MU
    assert n1 == n2 and n1 > 0 and len(b1.data.splines) == 17, (n1, n2, len(b1.data.splines))
    assert 3.0 < top < 6.0, top
    print('TREES OK leaves %d verts, %d splines, crown top %.2f m, mats %s' % (n1, len(b1.data.splines), top, [m.name for m in l1.data.materials]))
