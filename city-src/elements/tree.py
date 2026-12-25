# Miniature flocked model tree, studio close-up.
# Run: blender -b -P tree.py -- <abs out.png> <samples> [resolution]
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector

# =====================================================================
# REUSABLE STUDIO SETUP (copy this block into later elements)
# =====================================================================
HDR = r"C:\Users\Kuki\Downloads\portfolio-studio\public\studio\desk\studio.hdr"


def parse_args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [resolution]"
    return a[0], int(a[1]) if len(a) > 1 else 160, int(a[2]) if len(a) > 2 else 1200


def setup_render(out, samples, res):
    """Empty scene, Cycles on OptiX GPUs only, denoise, AgX medium contrast, square PNG."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != 'CPU'
    assert any(d.use for d in prefs.devices), "no OptiX GPU device found (CPU fallback is not allowed)"
    sc.cycles.device = 'GPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = False  # adaptive stopped at ~30 s; every sample is used now
    sc.cycles.use_denoising = True
    try:  # denoise guided by albedo + normal so the fine flock is not smeared
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception:
        pass
    sc.view_settings.exposure = 0.5
    sc.view_settings.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast', 'AgX - Base Contrast'):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            pass
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = out
    return sc


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def new_material(name):
    """Principled material; returns (material, node tree, principled node)."""
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    return m, nt, next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def set_in(node, **kw):
    """Set node inputs by name, skipping names this Blender version lacks."""
    for k, v in kw.items():
        k = k.replace('_', ' ')
        if k in node.inputs:
            node.inputs[k].default_value = v


def setup_world(sc, strength=0.2):
    w = bpy.data.worlds.new("Studio")
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new('ShaderNodeBackground')
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs['Strength'].default_value = strength
    if os.path.exists(HDR):
        env = nt.nodes.new('ShaderNodeTexEnvironment')
        env.image = bpy.data.images.load(HDR)
        nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    else:  # soft gradient: bright warm top, greyer horizon
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (0.35, 0.36, 0.38, 1)
        ramp.color_ramp.elements[1].color = (1.0, 0.97, 0.93, 1)
        nt.links.new(tc.outputs['Generated'], sep.inputs[0])
        nt.links.new(sep.outputs['Z'], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bg.inputs['Color'])


def hexl(h):
    """'#RRGGBB' (sRGB) -> linear RGBA."""
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return (*np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4), 1.0)


def make_backdrop(color="#EDE8E1"):
    """Seamless sweep: floor at z=0 curving up into a back wall; warm paper, slightly darker with height."""
    prof = [(-10.0, 0.0), (2.0, 0.0)]
    prof += [(2 + 3 * math.sin(a), 3 - 3 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 33)[1:]]
    prof += [(5.0, 14.0)]
    V = [(x, y, z) for (y, z) in prof for x in (-14.0, 14.0)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]
    me = bpy.data.meshes.new("Backdrop")
    me.from_pydata(V, [], F)
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new("Backdrop", me))
    m, nt, b = new_material("BackdropPaper")
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    div = nt.nodes.new('ShaderNodeMath')
    div.operation, div.inputs[1].default_value = 'MULTIPLY', 1 / 7.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    c = np.array(hexl(color))
    ramp.color_ramp.elements[0].color = c
    ramp.color_ramp.elements[1].color = (*(c[:3] * (0.80, 0.76, 0.71)), 1)
    for a, bb in ((geo.outputs['Position'], sep.inputs[0]), (sep.outputs['Z'], div.inputs[0]),
                  (div.outputs[0], ramp.inputs[0]), (ramp.outputs[0], b.inputs['Base Color'])):
        nt.links.new(a, bb)
    set_in(b, Roughness=0.92)
    me.materials.append(m)
    return ob


def area_light(name, loc, target, size, power, color):
    L = bpy.data.lights.new(name, 'AREA')
    L.shape, L.size, L.energy, L.color = 'DISK', size, power, color
    ob = link(bpy.data.objects.new(name, L))
    ob.location = loc
    ob.visible_camera = False
    look_at(ob, target)
    return ob


def setup_lights(target, k=1.0, backdrop=None, key=1300, fill=150, key_loc=(-2.2, -1.5, 6.6)):
    """Watts are for a subject ~1.5 units tall with lights ~6 units away; scale k with distance squared."""
    area_light("KeyWarm", key_loc, target, 0.1, key * k, (1.0, 0.85, 0.70))  # small = hard enough for canopy gaps to dapple the shadow
    area_light("FillCool", (3.8, -3.4, 1.3), target, 3.0, fill * k, (0.82, 0.90, 1.0))
    rim = area_light("Rim", (2.6, 2.6, 2.9), target, 1.0, 450 * k, (1.0, 0.95, 0.88))  # behind right
    if backdrop:  # flag the rim off the paper (it was as strong as the key on the floor and erased the shadow)
        coll = bpy.data.collections.new("RimReceivers")
        coll.objects.link(backdrop)
        coll.collection_objects[0].light_linking.link_state = 'EXCLUDE'
        rim.light_linking.receiver_collection = coll


def setup_camera(sc, loc, target, focus, lens=85, fstop=2.8):
    cam = bpy.data.cameras.new("Cam")
    cam.lens, cam.sensor_width = lens, 36
    ob = link(bpy.data.objects.new("Cam", cam))
    ob.location = loc
    look_at(ob, target)
    cam.dof.use_dof = True
    fo = link(bpy.data.objects.new("Focus", None))  # focus empty: depth along the lens axis, not straight-line distance
    fo.location = focus
    cam.dof.focus_object = fo
    cam.dof.aperture_fstop = fstop
    sc.camera = ob
    return ob


def mesh_from(name, V, F):
    """Fast triangle mesh from numpy arrays V (n,3), F (m,3)."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32))
    try:
        me.polygons.foreach_set("loop_total", np.full(len(F), 3, dtype=np.int32))
    except Exception:
        pass  # derived from loop_start in Blender 4.1+
    me.update(calc_edges=True)
    assert len(me.polygons) == len(F) and not me.validate(), "bad mesh " + name
    return link(bpy.data.objects.new(name, me))


def ico(sub):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    V = np.array([v.co[:] for v in bm.verts])
    F = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    return V, F


def add_grain(path, sd=1.2):
    """Very light monochrome film grain (sd in 0-255 display values) written back into the PNG."""
    im = bpy.data.images.load(path)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(-1, 4)
    a[:, :3] = np.clip(a[:, :3] + np.random.default_rng(1).normal(0, sd / 255, (len(a), 1)), 0, 1)
    im.pixels.foreach_set(a.ravel())
    im.save()
    bpy.data.images.remove(im)


def image_stats(path, pts=None):
    """Self-check numbers (display values 0-255) so the render need not be opened to judge exposure."""
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[::-1, :, :3] * 255
    lum = a.mean(2)
    fol = (a[..., 1] > a[..., 0] * 1.04) & (a[..., 1] > a[..., 2] * 1.15)
    ys, xs = np.nonzero(fol)
    y0, y1, x0, x1 = np.percentile(ys, 1), np.percentile(ys, 99), np.percentile(xs, 1), np.percentile(xs, 99)
    box = fol[int(y0):int(y1), int(x0):int(x1)]
    print("STATS backdrop_top", int(np.median(lum[:h // 8, :w // 8])), "floor", int(np.median(lum[-h // 10:, :w // 8])),
          "foliage_median", int(np.median(lum[fol])), "foliage_rgb", a[fol].mean(0).astype(int),
          "white%", round(100 * (lum > 250).mean(), 2), "black%", round(100 * (lum < 5).mean(), 2),
          "foliage_box_xyxy", [round(float(v) / w, 2) for v in (x0, y0, x1, y1)], "open_in_box%", int(100 * (1 - box.mean())))
    if not pts:
        return

    def patch(arr, key, r):
        x, y = pts[key]
        return arr[max(y - r, 0):y + r, max(x - r, 0):x + r]

    def lapvar(key):  # variance of the Laplacian: higher = sharper
        p = patch(lum, key, w // 24)
        return int((4 * p[1:-1, 1:-1] - p[:-2, 1:-1] - p[2:, 1:-1] - p[1:-1, :-2] - p[1:-1, 2:]).var())

    mx, mn = a[fol].max(1), a[fol].min(1)
    hue = 120 + 60 * (a[fol][:, 2] - a[fol][:, 0]) / np.maximum(mx - mn, 1)
    # gap method: canopy outline = pixels with foliage both left+right in their row AND above+below in their column
    c = fol.copy()
    c[pts["canopy_bot"][1]:] = False  # drop the crumbs on the floor
    acc = np.logical_or.accumulate
    hull = acc(c, 1) & acc(c[:, ::-1], 1)[:, ::-1] & acc(c, 0) & acc(c[::-1], 0)[::-1]
    paper = hull & (np.abs(lum - np.median(lum[:h // 8, :w // 8])) < 40) & ((a.max(2) - a.min(2)) < 30)
    k = max(w // 130, 2)  # loose = foliage pixel whose (2k+1)^2 box is under 15% foliage
    S = np.pad(c, k).cumsum(0).cumsum(1).astype(np.int64)
    S = np.pad(S, ((1, 0), (1, 0)))
    n = 2 * k + 1
    box = S[n:, n:] - S[:-n, n:] - S[n:, :-n] + S[:-n, :-n]
    loose = c & (box < 0.15 * n * n)
    far = np.median(patch(lum, "far", w // 80))
    fl = lum[pts["floor_top"][1]:]
    dark = fl < far - 15
    m60 = 60 * w // 1200
    cols = np.nonzero(dark.sum(0) >= 4)[0]
    print("STATS3 gap%_not_foliage", round(100 * (hull & ~c).sum() / hull.sum(), 1), "gap%_paper_only", round(100 * paper.sum() / hull.sum(), 1),
          "gap%_open(lum>150)", [float(round(100 * (hull & ~c & (lum > t)).sum() / hull.sum(), 1)) for t in (150,)],
          "loose%", round(100 * loose.sum() / max(c.sum(), 1), 1), "hue_med", int(np.median(hue)),
          "baseL/R", int(np.median(patch(lum, "baseL", w // 240))), int(np.median(patch(lum, "baseR", w // 240))),
          "floor_p1", int(np.percentile(fl[:, w // 2 + w // 30:], 1)),
          "dark_px_in_right60", int(dark[:, -m60:].sum()), "shadow_cols", (int(cols.min()), int(cols.max())) if len(cols) else None,
          "limit_col", w - m60, "trunk_hex", '#%02X%02X%02X' % tuple(patch(a, "trunk", max(w // 200, 1)).reshape(-1, 3).mean(0).astype(int)))
    (tx, y0), (_, y1) = pts["trunk_hi"], pts["trunk_lo"]
    band = a[y0:y1, tx - w // 30:tx + w // 30].reshape(-1, 3)
    print("STATS4 trunk_mean_hex", '#%02X%02X%02X' % tuple(band[band.mean(1) < 150].mean(0).astype(int)))
    bx, by = pts["base"]
    band = lum[by:by + w // 100, bx + w // 40:int(bx + 0.45 * w)]  # floor strip running right from the trunk base
    print("STATS2 floor_far", int(np.median(patch(lum, "far", w // 80))), "floor_beside_base", int(np.median(patch(lum, "near", w // 120))),
          "canopy_shadow", int(np.median(patch(lum, "shadow", w // 60))), "shadow_sd", round(float(patch(lum, "shadow", w // 60).std()), 1), "strip_right_min/med", int(np.percentile(band, 5)), int(np.median(band)),
          "sharp_nearest", lapvar("nearest"), "sharp_top", lapvar("top"),
          "trunk_rgb", patch(a, "trunk", max(w // 300, 1)).reshape(-1, 3).mean(0).astype(int),
          "foliage_sat", round(float(np.median((mx - mn) / np.maximum(mx, 1))), 2), "pts", pts)


# =====================================================================
# THE TREE  (handmade look: twisted wire armature, clump foliage pinched onto the twig tips)
# =====================================================================
rng = np.random.default_rng(11)
rng2 = np.random.default_rng(5)  # round-3 additions draw here so the approved silhouette does not move
ZS = [0.42, 0.52, 0.61, 0.70, 0.78, 0.86]  # where each of the 6 trunk wires peels off as a limb; last = leader
TEAR, N_CRUMB = -0.2, 330000  # canopy openness knobs
N_PAD, PAD_M, PAD_Z, SAG = 6, 0.035, 0.45, 0.25  # round 5: foliage = flattened torn pads draped over groups of branches
N_FIBRE, N_POKE, N_TWIG = 4000, 50, 14
PASTE = 0.004  # trunk coating: grooves narrower than 2x this get filled
R_TIP = 0.00225  # twig tip radius: 0.3% of height across
FLOCK_HUE, FLOCK_SAT = 0.532, 1.07  # round 4: 8 degrees warmer, saturation x1.3
N_ST = 8  # trunk wires: the 6 limb wires + 2 that end tucked inside the trunk
SLOT = [0, 1, 3, 4, 6, 7]
SR = 0.0053 * rng2.uniform(0.8, 1.2, N_ST)  # uneven wire gauges
_Z = np.linspace(0, 1, 2001)
_PH = np.cumsum(41 + 69 * (0.5 + 0.5 * np.sin(9 * _Z - 1.2 + 1.7 * np.sin(23 * _Z))) ** 2.5) * _Z[1]  # twist pitch mostly 3-4 trunk diameters, short tight bits down to 1.5


def unit(v):
    return v / np.linalg.norm(v)


def trunk_c(z):  # gently wandering centre line
    return np.array([0.03 * math.sin(2.2 * z), 0.02 * math.sin(1.7 * z + 1.0), z])


def trunk_rh(z):  # helix radius of the bundle: thins as wires peel off, splays into roots at the floor
    n = sum(1 / (1 + math.exp((z - zs) / 0.03)) for zs in ZS)
    return 0.003 + 0.0107 * max(n - 1, 0) / 5 + 0.05 * math.exp(-z / 0.022)  # 8 thinner strands, same outer width as round 3


def strand(k, z1, tuck=False, n=320):
    """One trunk wire from the floor to z1: irregular twist, own phase wobble and radial wander (not parallel to its neighbours)."""
    zz = np.linspace(0, z1, n)
    ph = 2 * math.pi * k / N_ST + np.interp(zz, _Z, _PH) + 0.45 * np.sin(17 * zz + 2.4 * k) + 0.25 * np.sin(31 * zz + k)
    r = np.array([trunk_rh(z) for z in zz]) * (1 + 0.15 * np.sin(11 * zz + 1.7 * k))
    if tuck:  # trunk-only wire dives under its neighbours at the top
        r *= 1 - 0.7 * np.clip((zz - z1 + 0.05) / 0.05, 0, 1)
    pts = [trunk_c(z) + rr * np.array([math.cos(p), math.sin(p), 0]) for z, rr, p in zip(zz, r, ph)]
    rad = SR[k] * (1 - 0.16 * zz) * np.minimum(1.0, 0.45 + zz / 0.05)
    return pts, list(rad), ph[-1]


def path(p0, d, L, n=18, up=0.2, wob=0.10, rng=rng):
    """Hand-bent wire: mostly straight, a lazy sideways bend, slight lift."""
    d = unit(np.asarray(d, float))
    a = unit(np.cross(d, rng.normal(0, 1, 3)))
    s = np.linspace(0, 1, n)
    ph, k = rng.uniform(0, 6.28), rng.uniform(1.2, 2.6)
    w = (np.sin(k * np.pi * s + ph) - math.sin(ph)) * s
    return p0 + L * (np.outer(s, d) + up * np.outer(s * s, (0, 0, 1)) + wob * np.outer(w, a))


def build_armature():
    """6 wires twisted unevenly into a trunk; each peels off as a 2-wire limb -> 3 secondaries -> 3 twig tips each."""
    cu = bpy.data.curves.new("Trunk", 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', 1.0, 4, True
    cu2 = bpy.data.curves.new("Twigs", 'CURVE')  # thin twigs stay uncoated (too fine for the remesh)
    cu2.dimensions, cu2.bevel_depth, cu2.bevel_resolution, cu2.use_fill_caps = '3D', 1.0, 3, True
    tips, joints, branches = [], [], []

    def spline(pts, rad, c=cu):
        sp = c.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for p, q, r in zip(sp.points, pts, rad):
            p.co, p.radius = (*q, 1.0), r

    def twigs(sec):
        tips.append((sec[-1], unit(sec[-1] - sec[-3])))
        branches.append(np.array(sec))
        for s in (rng.uniform(.35, .55), rng.uniform(.65, .85)):
            i = int(s * (len(sec) - 1))
            t = path(sec[i], unit(sec[i + 1] - sec[i]) + rng.normal(0, .55, 3) + (0, 0, .25),
                     rng.uniform(.09, .15), 10, .15, .12)
            spline(t, np.linspace(0.003, R_TIP, 10), cu2)
            branches.append(t)
            joints.append((sec[i], 0.0055))
            tips.append((t[-1], unit(t[-1] - t[-3])))
        for s in (rng2.uniform(.45, .7), rng2.uniform(.75, .95)):  # bare hair-fine tips poking out of and between the clumps
            i = int(s * (len(sec) - 2))
            t = path(sec[i], unit(sec[i + 1] - sec[i]) + rng2.normal(0, .7, 3) + (0, 0, .3),
                     rng2.uniform(.09, .16), 10, .15, .15, rng2)  # round 4: shorter, so none pokes more than ~3% of height past the clumps
            spline(t, np.linspace(0.003, 0.0015, 10), cu2)
            branches.append(t)

    for i, zs in enumerate(ZS):
        lead = i == len(ZS) - 1
        az, el = i * 2.39996 + rng.uniform(-.3, .3), math.radians(80 if lead else rng.uniform(28, 48))
        d = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
        L = 0.24 if lead else rng.uniform(.27, .34) * (1.1 - 0.25 * i / 5)
        C = path(trunk_c(zs), d, L, 22, .25, .08)  # limb centre line
        u = unit(np.cross(d, rng.normal(0, 1, 3)))
        v = np.cross(d, u)
        # trunk part of this wire: uneven twist rate, each wire wanders a little in and out
        pts, rad, ph = strand(SLOT[i], zs)
        s = np.linspace(0, 1, 22)
        phl = ph + 50 * L * s * (1 + 0.3 * np.sin(5 * s + i))
        off = 0.0050 * (np.outer(np.cos(phl), u) + np.outer(np.sin(phl), v))
        dE = unit(C[-1] - C[-3])
        w = unit(np.cross(dE, rng.normal(0, 1, 3)))
        for sign, A in ((1, C + off), (-1, C - off)):  # the twisted pair, then each wire goes its own way
            sec = path(A[-1], dE + sign * .65 * w + rng.normal(0, .2, 3) + (0, 0, .2), rng.uniform(.16, .22), 16, .2, .1)
            limb_r = np.concatenate([np.linspace(0.0054, 0.0042, 22), np.linspace(0.0042, 0.003, 16)[1:]])
            if sign > 0:
                spline(pts[:-1] + list(A[1:]) + list(sec[1:]), rad[:-1] + list(limb_r[1:]))
            else:  # partner wire starts buried in the trunk
                spline([trunk_c(zs - 0.06)] + list(A) + list(sec[1:]), [0.0054] + list(limb_r))
            twigs(sec)
        sec = path(C[10], unit(C[11] - C[10]) + rng.normal(0, .6, 3) + (0, 0, .25), rng.uniform(.17, .24), 16, .2, .1)
        spline(sec, np.linspace(0.0045, 0.003, 16))
        twigs(sec)
        joints += [(C[10], 0.010), (C[-1], 0.0105), (trunk_c(zs) + 0.5 * (C[1] - C[0]), 0.013)]

    for k, zt in ((2, 0.47), (5, 0.66)):
        spline(*strand(k, zt, tuck=True)[:2])
    ob = link(bpy.data.objects.new("TrunkWire", cu))
    link(bpy.data.objects.new("Twigs", cu2))
    # matte dark grey-brown acrylic; grooves between strands darker, exposed strands dry-brushed lighter
    m, nt, b = new_material("PaintedWire")
    N = nt.nodes.new
    tc, ao, streak, grain = N('ShaderNodeTexCoord'), N('ShaderNodeAmbientOcclusion'), N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise')
    sq, hadd = N('ShaderNodeVectorMath'), N('ShaderNodeMath')  # streaks stretched along the trunk: brush strokes / bark
    sq.operation, sq.inputs[1].default_value = 'MULTIPLY', (1, 1, 0.25)
    ao.inputs['Distance'].default_value = 0.012
    streak.inputs['Scale'].default_value, streak.inputs['Detail'].default_value = 220, 4
    grain.inputs['Scale'].default_value, grain.inputs['Detail'].default_value = 250, 4
    ex, st = N('ShaderNodeMapRange'), N('ShaderNodeMapRange')
    ex.inputs[1].default_value, ex.inputs[2].default_value = 0.55, 0.92
    st.inputs[1].default_value, st.inputs[2].default_value = 0.56, 0.72
    mul = N('ShaderNodeMath')  # 0 = groove, .5 = exposed strand, 1 = exposed strand under a dry-brush streak
    mul.operation, mul.inputs[2].default_value = 'MULTIPLY_ADD', 0.0
    half = N('ShaderNodeMath')
    half.operation, half.inputs[1].default_value, half.inputs[2].default_value = 'MULTIPLY_ADD', 0.5, 0.5
    ramp = N('ShaderNodeValToRGB')
    base = np.array(hexl("#3E3833")) * (0.115, 0.13, 0.155, 1)  # albedo well under #3E3833: the high-key warm light lifts lit strands back to about that
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*(base[:3] * 0.5), 1)
    e[1].position, e[1].color = 0.5, base
    e.new(1.0).color = (*(np.array(hexl("#8A7F72"))[:3] * (0.19, 0.21, 0.235)), 1)  # dry-brush, same light compensation; streaks cover about a third of the crests
    bump = N('ShaderNodeBump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = 0.4, 0.002
    for a, bb in ((tc.outputs['Object'], sq.inputs[0]), (sq.outputs[0], streak.inputs['Vector']), (tc.outputs['Object'], grain.inputs['Vector']),
                  (ao.outputs['AO'], ex.inputs[0]), (streak.outputs[0], st.inputs[0]),
                  (st.outputs[0], half.inputs[0]), (ex.outputs[0], mul.inputs[0]), (half.outputs[0], mul.inputs[1]), (mul.outputs[0], ramp.inputs[0]),
                  (ramp.outputs[0], b.inputs['Base Color']),
                  (grain.outputs[0], hadd.inputs[0]), (streak.outputs[0], hadd.inputs[1]), (hadd.outputs[0], bump.inputs['Height']), (bump.outputs[0], b.inputs['Normal'])):
        nt.links.new(a, bb)
    set_in(b, Roughness=0.85, Specular_IOR_Level=0.3)
    cu.materials.append(m)
    cu2.materials.append(m)
    # coat: fatten by PASTE, fuse (voxel 0.15% of height), smooth, thin back by PASTE = paste fills the grooves, thickness unchanged
    H = max(p[2] for p, _ in tips) + 0.06
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    tr = link(bpy.data.objects.new("Trunk", me))
    if not me.materials:
        me.materials.append(m)
    for name, kind, kw in (("Paste", 'DISPLACE', dict(strength=PASTE, mid_level=0.0)),
                           ("Fuse", 'REMESH', dict(mode='VOXEL', voxel_size=0.0015 * H, use_smooth_shade=True)),
                           ("Smooth", 'SMOOTH', dict(factor=0.5, iterations=8)),
                           ("Thin", 'DISPLACE', dict(strength=-PASTE, mid_level=0.0))):
        md = tr.modifiers.new(name, kind)
        for k_, v_ in kw.items():
            setattr(md, k_, v_)

    # glue blobs at the joints (painted over with the trunk)
    gV, gF = ico(2)
    Vs = [c + r * gV * (1 + 0.18 * np.sin(3 * gV @ rng.normal(0, 1, 3) + k))[:, None] * rng.uniform(.75, 1.15, 3)
          for k, (c, r) in enumerate(joints)]
    glue = mesh_from("Glue", np.concatenate(Vs), np.concatenate([gF + k * len(gV) for k in range(len(joints))]))
    for p in glue.data.polygons:
        p.use_smooth = True
    glue.data.materials.append(m)
    return tips, branches


def rows(n, r=rng):
    D = r.normal(0, 1, (n, 3))
    return D / np.linalg.norm(D, axis=1, keepdims=True)


def build_foliage(tips, branches):
    """Fibre-mat look: flattened torn pads of sponge crumbs draped over groups of branches (branches run through them),
    kinked fibres woven in, short forking twigs at the outline."""
    H = max(p[2] for p, _ in tips) + 0.06
    g = 0.0015 * H  # crumb radius -> ~0.3% of tree height across
    TP, BP = np.array([p for p, _ in tips]), np.concatenate(branches)
    C = [TP[TP[:, 2].argmax()]]  # group the tips: farthest-point start, then k-means
    while len(C) < N_PAD:
        C.append(TP[np.min([((TP - c) ** 2).sum(1) for c in C], 0).argmax()])
    C = np.array(C)
    for _ in range(10):
        lab = ((TP[:, None] - C[None]) ** 2).sum(2).argmin(1)
        C = np.array([TP[lab == k].mean(0) if (lab == k).any() else C[k] for k in range(N_PAD)])
    pads = []  # (centre, tilt, radii): tilted to pass through its tips, z about .45 of the width
    for k in range(N_PAD):
        dx = TP[lab == k] - C[k]
        if not len(dx):
            continue
        ab = np.clip(np.linalg.lstsq(dx[:, :2], dx[:, 2], rcond=None)[0], -.5, .5) if len(dx) >= 3 else np.zeros(2)
        rx, ry = np.abs(dx[:, :2]).max(0) + PAD_M
        pads.append((C[k], ab, np.array([rx, ry, max(PAD_Z * math.sqrt(rx * ry), np.abs(dx[:, 2] - dx[:, :2] @ ab).max() + .02)])))
    vol = np.array([R.prod() for _, _, R in pads])
    P, T, Cn = [], [], []
    for (c, ab, R), n in zip(pads, (N_CRUMB * vol / vol.sum()).astype(int)):
        D = rows(n)
        lob = (.8 + .25 * np.sin(3 * D @ rng.normal(0, 1, 3) + rng.uniform(0, 6)) + .18 * np.sin(5 * D @ rng.normal(0, 1, 3))
               + .12 * np.sin(9 * D @ rng.normal(0, 1, 3)))
        t = rng.random(n) ** (1 / 3.5)  # denser towards the surface
        stray = rng.random(n) < 0.008  # shed crumbs: at most one crumb width off the surface
        t[stray] = 1 + rng.uniform(0, 2 * g / R.min(), stray.sum())
        X = (lob * t)[:, None] * D * R
        X[:, 2] += X[:, :2] @ ab - SAG * R[2] * ((X[:, :2] / R[:2]) ** 2).sum(1)  # tilt, and sag at the rim
        b = BP - c
        inb = b[((b - np.outer(b[:, :2] @ ab, (0, 0, 1))) ** 2 / R ** 2).sum(1) < 1.3]
        if len(inb):  # a quarter of the flock hugs the branches inside the pad
            m = n // 4
            X[:m] = inb[rng.integers(0, len(inb), m)] + rng.normal(0, .016, (m, 3))
            t[:m] = .9
        P.append(c + X)
        T.append(t)
        Cn.append(np.tile(c, (n, 1)))
    P, T, Cn = np.concatenate(P), np.concatenate(T), np.concatenate(Cn)
    K = rng.normal(0, 1, (6, 3))  # tear holes through the pads
    K *= 2 * math.pi / rng.uniform(.07, .15, (6, 1)) / np.linalg.norm(K, axis=1, keepdims=True)
    keep = np.sin(P @ K.T + rng.uniform(0, 6.28, 6)).sum(1) < TEAR
    P, T, Cn = P[keep], T[keep], Cn[keep]
    # 15% of crumbs fused into clusters of 3-5
    n0 = len(P)
    seeds = rng.choice(n0, int(0.0375 * n0), replace=False)
    seeds = np.repeat(seeds, rng.integers(2, 5, len(seeds)))
    keep = rng.random(n0) > len(seeds) / n0
    keep[seeds] = True
    P = np.concatenate([P[keep], P[seeds] + rng.normal(0, 0.8 * g, (len(seeds), 3))])
    T, Cn = np.concatenate([T[keep], T[seeds]]), np.concatenate([Cn[keep], Cn[seeds]])
    depth = 2 - np.digitize(T, [.6, .85])  # 2 = deep inside, 0 = surface

    # curved forking twigs at the outline: 2-4% of height in all, ending at most ~1.5% past the last crumb on their line
    cu, ctr, n_tw = bpy.data.curves["Twigs"], P.mean(0), [0]

    def fork(p0, d, L, lev):
        tw = path(p0, d, L, 7, 0.1, 0.35, rng2)
        sp = cu.splines.new('POLY')
        sp.points.add(6)
        for q, v, r in zip(sp.points, tw, np.linspace(0.0012 + 0.0005 * lev, 0.0009 + 0.0004 * lev, 7)):
            q.co, q.radius = (*v, 1.0), r
        n_tw[0] += lev == 0
        if lev:
            for i in rng2.choice([3, 4, 5, 6], 2, replace=False):
                fork(tw[i], unit(tw[i] - tw[i - 1]) + 0.7 * rows(1, rng2)[0], 0.6 * L, lev - 1)

    sc_ = np.hypot(*((TP[:, (0, 2)] - TP[:, (0, 2)].mean(0)) / TP[:, (0, 2)].std(0)).T)
    for j in np.argsort(-sc_)[:N_TWIG]:  # outermost tips as seen from the camera
        p, d = tips[j]
        dd = unit(0.5 * d + unit((p - ctr) * (1, .3, 1)) + rng2.normal(0, .35, 3))
        rel = P - p
        t = rel @ dd
        on = (t > -0.1) & (t < 0.2) & (np.linalg.norm(rel - np.outer(t, dd), axis=1) < 0.015)
        lev = int(rng2.integers(2, 4))
        Lt = rng2.uniform(.02, .04) * H
        fork(p + dd * ((t[on].max() if on.any() else 0) + rng2.uniform(.003, .015) * H - Lt), dd, Lt / (1.6 if lev == 2 else 1.96), lev)
    print("TWIG_TIPS", n_tw[0])

    # fibre net: thin kinked olive fibres woven through the pads, a few poking past the edges
    i = rng.integers(0, len(P), N_FIBRE)
    i[:N_POKE] = rng.choice(np.nonzero(T > .97)[0], N_POKE)
    d = rows(N_FIBRE)
    d[:N_POKE] = P[i[:N_POKE]] - Cn[i[:N_POKE]]
    step = rng.uniform(.01, .02, N_FIBRE)[:, None] * H / 4
    fp = [P[i]]
    for _ in range(4):
        d = d / np.linalg.norm(d, axis=1, keepdims=True) + rng.normal(0, .5, (N_FIBRE, 3))
        fp.append(fp[-1] + step * d / np.linalg.norm(d, axis=1, keepdims=True))
    fc = bpy.data.curves.new("Fibres", 'CURVE')
    fc.dimensions, fc.bevel_depth, fc.bevel_resolution = '3D', 0.00025 * H, 0  # .05% of height across (.03% was sub-pixel and invisible)
    for f in np.stack(fp, 1):
        sp = fc.splines.new('POLY')
        sp.points.add(4)
        sp.points.foreach_set("co", np.c_[f, np.ones(5)].ravel())
    fm, _, fb = new_material("Fibre")
    set_in(fb, Base_Color=hexl("#5A5A32"), Roughness=0.8)
    fc.materials.append(fm)
    link(bpy.data.objects.new("Fibres", fc))
    lumps = [(p, 0.07) for p in TP]  # for focus and the shadow estimate

    n_s = 60  # crumbs that fell on the ground around the base
    rr, aa = np.abs(rng.normal(0, 0.2, n_s)) + 0.04, rng.uniform(0, 6.28, n_s)
    P = np.concatenate([P, np.stack([rr * np.cos(aa), rr * np.sin(aa), np.full(n_s, g)], 1)])
    depth = np.concatenate([depth, np.zeros(n_s, int)])
    n = len(P)
    assert 120000 <= n <= 450000, f"granule count {n} out of range"

    # 5 torn-sponge crumbs + 1 fuzz fibre
    cV, cF = ico(1)  # low-poly, flat-shaded, strongly displaced: torn foam chunks, not beads
    shapes = []
    for k in range(5):
        r = np.clip(1 + rng.normal(0, .5, len(cV)), .3, 1.9)
        shapes.append((cV * r[:, None] * rng.uniform(.4, 1.6, 3) * g, cF))
    fV, fF = [], []
    for j in range(5):
        fV += [np.array([(j - 2) * 1.5, 0.5 * ((j - 2) / 2) ** 2 + 0.14 * math.cos(a), 0.14 * math.sin(a)]) for a in (0, 2.09, 4.19)]
    for j in range(4):
        for a in range(3):
            p, q = 3 * j + a, 3 * j + (a + 1) % 3
            fF += [(p, q, q + 3), (p, q + 3, p + 3)]
    shapes.append((np.array(fV) * g, np.array(fF)))

    m, nt, b = new_material("Flock")
    N = nt.nodes.new
    oi = N('ShaderNodeObjectInfo')
    dm, rm, cn, cs, add = (N('ShaderNodeMath') for _ in range(5))
    dm.operation, dm.inputs[1].default_value, dm.inputs[2].default_value = 'MULTIPLY_ADD', -0.15, 1.0  # darker mix inside
    rm.operation = 'MULTIPLY'
    noise = N('ShaderNodeTexNoise')  # whole clumps lean lighter or darker, like mixed bags of foliage
    noise.inputs['Scale'].default_value = 3.5
    cs.operation, cs.inputs[1].default_value, cs.inputs[2].default_value = 'MULTIPLY_ADD', 0.35, -0.175
    add.operation, add.use_clamp = 'ADD', True
    ramp = N('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, hexl("#2F4A22")
    e[1].position, e[1].color = 0.30, hexl("#4F6B2E")
    for pos, hx in ((0.70, "#6E8A3A"), (0.895, "#A3A852"), (0.975, "#A89A4A")):  # about 10% #93A651, trace of ochre
        e.new(pos).color = hexl(hx)
    ramp.color_ramp.interpolation = 'CONSTANT'
    hsv, val = N('ShaderNodeHueSaturation'), N('ShaderNodeMath')
    hsv.inputs['Hue'].default_value, hsv.inputs['Saturation'].default_value = FLOCK_HUE, FLOCK_SAT
    val.operation, val.inputs[1].default_value, val.inputs[2].default_value = 'MULTIPLY_ADD', -0.2, 1.0  # x0.6 deep inside
    tr = N('ShaderNodeBsdfTranslucent')
    tr.inputs['Color'].default_value = hexl("#5F7A3A")
    mix = N('ShaderNodeMixShader')
    mix.inputs[0].default_value = 0.10
    out = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL')
    for a, bb in ((oi.outputs['Object Index'], dm.inputs[0]), (oi.outputs['Random'], rm.inputs[0]), (dm.outputs[0], rm.inputs[1]),
                  (oi.outputs['Location'], noise.inputs['Vector']), (noise.outputs[0], cs.inputs[0]),
                  (rm.outputs[0], add.inputs[0]), (cs.outputs[0], add.inputs[1]), (add.outputs[0], ramp.inputs[0]),
                  (ramp.outputs[0], hsv.inputs['Color']), (oi.outputs['Object Index'], val.inputs[0]), (val.outputs[0], hsv.inputs['Value']),
                  (hsv.outputs[0], b.inputs['Base Color']), (b.outputs[0], mix.inputs[1]), (tr.outputs[0], mix.inputs[2]),
                  (mix.outputs[0], out.inputs['Surface'])):
        nt.links.new(a, bb)
    set_in(b, Roughness=0.9, Specular_IOR_Level=0.2, Sheen_Weight=0.3, Sheen_Roughness=0.6)

    # instancing: one hidden triangle per crumb gives position, full random rotation and scale .5-1.5
    q = rng.normal(0, 1, (n, 4))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    w, x, y, z = q.T
    Rm = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w),
                   2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                   2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(n, 3, 3)
    TAU = 0.001
    tri = np.array([[1, 0, 0], [-.5, .866, 0], [-.5, -.866, 0]])
    V = P[:, None, :] + TAU * np.clip(np.exp(rng.normal(-.1, .45, n)), .4, 2.0)[:, None, None] * np.einsum('nij,kj->nki', Rm, tri)  # scale .4-2.0
    which = rng.choice(6, n, p=[.192] * 5 + [.04])
    for k, (sV, sF) in enumerate(shapes):
        tmp = mesh_from(f"Crumb{k}", sV, sF)
        me = tmp.data
        bpy.data.objects.remove(tmp)
        me.materials.append(m)
        for dz in range(3):
            sel = (which == k) & (depth == dz)
            if not sel.any():
                continue
            par = mesh_from(f"Scatter{k}{dz}", V[sel].reshape(-1, 3), np.arange(sel.sum() * 3).reshape(-1, 3))
            par.instance_type, par.use_instance_faces_scale = 'FACES', True
            par.instance_faces_scale = 1 / (1.1398 * TAU)  # sqrt(area) of the unit triangle
            par.show_instancer_for_render = par.show_instancer_for_viewport = False
            ch = link(bpy.data.objects.new(f"Crumb{k}{dz}", me))
            ch.parent, ch.pass_index = par, dz
    print("GRANULES", n, "LUMPS", len(lumps), "TIPS", len(tips), "HEIGHT", round(H, 3),
          "trunk_base_%", round(100 * 2 * (0.0137 + 0.0053) / H, 2), "granule_%", round(100 * 2 * g / H, 2))
    return H, lumps


if __name__ == "__main__":
    out, samples, res = parse_args()
    sc = setup_render(out, samples, res)
    setup_world(sc)
    bd = make_backdrop()
    H, lumps = build_foliage(*build_armature())
    cam_loc = Vector((0.25, -4.3, 0.75))
    near = min(lumps, key=lambda l: (Vector(l[0]) - cam_loc).length - l[1])  # nearest canopy clump: focus on its front face
    top = max(lumps, key=lambda l: l[0][2])
    focus = Vector(near[0]) + (cam_loc - Vector(near[0])).normalized() * 0.7 * near[1]
    # scene is ~10x a real 15 cm model; f/4 keeps canopy and trunk sharp, only the paper behind softens
    cam = setup_camera(sc, cam_loc, (0, 0, 0.52 * H), focus=focus, fstop=4.0)
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view

    def px(p):
        v = world_to_camera_view(sc, cam, Vector(p))
        return int(v.x * res), int((1 - v.y) * res)
    # key: 60 deg elevation; shadow falls back-right, turned further back until the whole canopy shadow ends 90+ px (at 1200) inside the frame
    tgt, EL = np.array([0, 0, 0.6 * H]), math.radians(60)
    for back in range(55, 90, 2):  # degrees from screen-right towards the back; 55 = 35 deg right of straight back
        th = math.radians(back)
        Lp = tgt + 6.4 * np.array([-math.cos(EL) * math.cos(th), -math.cos(EL) * math.sin(th), math.sin(EL)])
        sh = [Lp + (np.array(c) + (R, 0, 0) - Lp) * Lp[2] / (Lp[2] - c[2]) for c, R in lumps]
        edge = max(px(q)[0] for q in sh)
        if edge < res * (1 - 60 / 1200):  # the estimate runs ~20 px long, so the rendered shadow ends 70+ px inside
            break
    cen = np.mean([q for q in sh], 0)
    print("KEY back_deg", back, "shadow_edge_px", edge, "of", res)
    setup_lights(tuple(tgt), backdrop=bd, key_loc=tuple(Lp))
    pts = {"nearest": px(focus), "top": px(top[0]), "base": px((0, 0, 0)), "near": px((0.13, -0.03, 0)), "far": px((-0.9, 0, 0)),
           "shadow": px((cen[0], cen[1], 0)), "trunk": px(trunk_c(0.25)), "trunk_hi": px(trunk_c(0.38)), "trunk_lo": px(trunk_c(0.08)), "canopy_bot": px((0, 0, 0.2)), "floor_top": px((0.9, 1.8, 0)),
           "baseL": px((-0.078, -0.02, 0)), "baseR": px((0.078, -0.02, 0))}
    bpy.ops.render.render(write_still=True)
    add_grain(out)
    image_stats(out, pts)
