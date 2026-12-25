# Miniature card/foamboard scale-model town house, studio close-up.
# Run: blender -b -P house.py -- <abs out.png> <samples> [resolution]
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix, Euler

# =====================================================================
# STUDIO SETUP (copied from tree.py so all elements match)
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
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception:
        pass
    sc.view_settings.exposure = float(os.environ.get("EXPO", -0.4))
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
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    return m, nt, next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def set_in(node, **kw):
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
    else:
        bg.inputs['Color'].default_value = (0.8, 0.8, 0.8, 1)


def hexl(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return (*np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4), 1.0)


def make_backdrop(color="#EDE8E1"):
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


def setup_lights(target, k=1.0, backdrop=None, key=1300, fill=150, key_loc=(-2.2, -1.5, 6.6), key_size=0.1, fill_loc=(3.8, -3.4, 1.3), rim=450):
    area_light("KeyWarm", key_loc, target, key_size, key * k, (1.0, 0.85, 0.70))
    area_light("FillCool", fill_loc, target, 3.0, fill * k, (0.82, 0.90, 1.0))
    rim = area_light("Rim", (2.6, 2.6, 2.9), target, 1.0, rim * k, (1.0, 0.95, 0.88))
    if backdrop:  # rim flagged off the paper so it does not erase the cast shadow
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
    fo = link(bpy.data.objects.new("Focus", None))
    fo.location = focus
    cam.dof.focus_object = fo
    cam.dof.aperture_fstop = fstop
    sc.camera = ob
    return ob


def add_grain(path, sd=1.2):
    im = bpy.data.images.load(path)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(-1, 4)
    a[:, :3] = np.clip(a[:, :3] + np.random.default_rng(1).normal(0, sd / 255, (len(a), 1)), 0, 1)
    im.pixels.foreach_set(a.ravel())
    im.save()
    bpy.data.images.remove(im)


# =====================================================================
# THE HOUSE  (card panels butt-jointed, card roof slabs, hand-laid card tiles)
# =====================================================================
rng = np.random.default_rng(7)
Z0, HW, T = 0.03, 0.90, 0.03          # base plate thickness, wall height, card thickness
HX, HY = 0.6, 0.5                     # half width (x), half depth (y)
RISE, OV, OVG, TH, GAP = 0.55, 0.07, 0.05, 0.022, 0.004   # roof rise, eave/gable overhang, slab thickness, gap under roof
PITCH = math.atan2(RISE, HY)
TANP = math.tan(PITCH)
ROOT, WINS = None, []


def EV(k, d):  # look tuning from the environment, defaults are the round-2 look
    return float(os.environ.get(k, d))

_CV = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]) * 0.5
_CF = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def card(name, hx, rough=0.82, grain=1.0, blotch=0.05, island=False, bevel=0.003, tex=0.10):
    """Painted card/paper: blotchy paint, fine fibre grain in colour, roughness and bump, shader-rounded edges."""
    m, nt, b = new_material(name)
    N, L = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord')
    n1, n2, n3, n4 = (N('ShaderNodeTexNoise') for _ in range(4))
    for n, s, d in ((n1, 5, 3), (n2, 100, 6), (n3, 60, 3), (n4, 500, 2)):
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = s, d
    st = N('ShaderNodeVectorMath')  # fibres run one way
    st.operation, st.inputs[1].default_value = 'MULTIPLY', (1, 1, 0.12)
    L(tc.outputs['Object'], n1.inputs['Vector'])
    L(tc.outputs['Object'], n2.inputs['Vector'])
    L(tc.outputs['Object'], n4.inputs['Vector'])
    L(tc.outputs['Object'], st.inputs[0])
    L(st.outputs[0], n3.inputs['Vector'])

    def ma(a, k, c):  # a*k + c
        x = N('ShaderNodeMath')
        x.operation, x.inputs[1].default_value, x.inputs[2].default_value = 'MULTIPLY_ADD', k, c
        L(a, x.inputs[0])
        return x.outputs[0]

    def add(a, c):
        x = N('ShaderNodeMath')
        L(a, x.inputs[0])
        L(c, x.inputs[1])
        return x.outputs[0]

    val = add(add(ma(n1.outputs[0], 2 * blotch, 1 - blotch), ma(n2.outputs[0], tex, -tex / 2)), ma(n3.outputs[0], 0.3 * tex, -0.15 * tex))
    hsv = N('ShaderNodeHueSaturation')
    hsv.inputs['Color'].default_value = hexl(hx)
    if island:  # each tile its own tone
        geo = N('ShaderNodeNewGeometry')
        r = geo.outputs['Random Per Island']
        val = add(val, ma(r, 0.34, -0.17))
        fr = N('ShaderNodeMath')
        fr.operation = 'FRACT'
        L(ma(r, 7.31, 0.0), fr.inputs[0])
        L(ma(fr.outputs[0], 0.03, 0.485), hsv.inputs['Hue'])
        fr2 = N('ShaderNodeMath')
        fr2.operation = 'FRACT'
        L(ma(r, 13.7, 0.0), fr2.inputs[0])
        L(ma(fr2.outputs[0], 0.3, 0.85), hsv.inputs['Saturation'])
    L(val, hsv.inputs['Value'])
    L(hsv.outputs[0], b.inputs['Base Color'])
    L(ma(n2.outputs[0], 0.10, rough - 0.05), b.inputs['Roughness'])
    bump = N('ShaderNodeBump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = 0.8 * grain, 0.0015
    L(add(n2.outputs[0], ma(n3.outputs[0], 0.6, 0.0)), bump.inputs['Height'])
    fine = N('ShaderNodeBump')  # paper fibre tooth
    fine.inputs['Strength'].default_value, fine.inputs['Distance'].default_value = 0.12, 0.004
    L(n4.outputs[0], fine.inputs['Height'])
    L(bump.outputs[0], fine.inputs['Normal'])
    L(fine.outputs[0], b.inputs['Normal'])
    set_in(b, Specular_IOR_Level=0.25)
    return m


def finish(ob, mats, parent, bevel):
    for m in mats:
        ob.data.materials.append(m)
    ob.parent = parent
    if bevel:
        md = ob.modifiers.new("Bevel", 'BEVEL')
        md.width, md.segments, md.limit_method, md.angle_limit = min(bevel, 0.001), 2, 'ANGLE', math.radians(40)  # knife-cut card: 0.1 mm at most
    return ob


def boxes(name, items, mat, parent=None, bevel=0.003):
    """One mesh of many boxes; items = [(4x4 matrix, (dx, dy, dz))]."""
    V = np.concatenate([(np.array(M) @ np.c_[_CV * d, np.ones(8)].T).T[:, :3] for M, d in items])
    F = np.concatenate([_CF + 8 * i for i in range(len(items))])
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F.tolist())
    assert not me.validate(), "bad mesh " + name
    ob = link(bpy.data.objects.new(name, me))
    return finish(ob, [mat], parent if parent is not None else ROOT, bevel)


def box(name, loc, dims, mat, parent=None, bevel=0.003, rot=(0, 0, 0)):
    return boxes(name, [(Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4(), dims)], mat, parent,
                 min(bevel, 0.3 * min(dims)))


def round_ob(name, loc, scale, mat, parent=None, cyl=False):
    bm = bmesh.new()
    if cyl:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=0.5, radius2=0.5, depth=1.0)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = not cyl or abs(p.normal.z) < 0.5
    ob = link(bpy.data.objects.new(name, me))
    ob.location, ob.scale = loc, scale
    return finish(ob, [mat], parent if parent is not None else ROOT, 0.002 if cyl else 0)


def wall(name, u0, u1, openings, mats, loc, rz, gable=False, bow=0.0):
    """Card panel in local (u, 0, z), outside face towards local -y, with real cut-out openings (u0,u1,z0,z1)."""
    xs = sorted({u0, u1, *[o[0] for o in openings], *[o[1] for o in openings]} | ({round(float(x), 5) for x in np.linspace(u0, u1, 13)[1:-1]} if bow else set()))
    zs = sorted({0.0, HW, *[o[2] for o in openings], *[o[3] for o in openings]})
    vid, V, F = {}, [], []

    def v(u, z):
        k = (round(u, 5), round(z, 5))
        if k not in vid:
            vid[k] = len(V)
            V.append((u, -bow * math.sin(math.pi * (u - u0) / (u1 - u0)) * math.sin(math.pi * min(z, HW) / HW), z))
        return vid[k]

    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cu, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if not any(o[0] < cu < o[1] and o[2] < cz < o[3] for o in openings):
                F.append([v(xs[i], zs[j]), v(xs[i + 1], zs[j]), v(xs[i + 1], zs[j + 1]), v(xs[i], zs[j + 1])])
    if gable:
        F.append([v(x, HW) for x in xs] + [v(u1, HW + (HY - abs(u1)) * TANP + 1e-4), v(0, HW + HY * TANP), v(u0, HW + (HY - abs(u0)) * TANP + 1e-4)])
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    assert not me.validate(), "bad wall " + name
    ob = link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler = loc, (0, 0, rz)
    sd = ob.modifiers.new("Card", 'SOLIDIFY')
    sd.thickness, sd.offset, sd.use_even_offset, sd.material_offset, sd.material_offset_rim = T, -1, True, 1, 2  # inside = kraft, cut edges = pale core
    return finish(ob, mats, ROOT, 0.0008)


def window(w, o, M, glow=False):
    """Frame strips, glazing bars, sill and acetate set back in the opening of wall w."""
    u0, u1, z0, z1 = o
    uc, zc, W, H, fw = (u0 + u1) / 2, (z0 + z1) / 2, u1 - u0, z1 - z0, 0.014
    I = Matrix.Translation
    yf = 0.009  # frame face sits 5 mm-equivalent behind the wall face; glass at ~1.5% of wall height
    fr = [(I((u0 + fw / 2, yf, zc)), (fw, 0.008, H)), (I((u1 - fw / 2, yf, zc)), (fw, 0.008, H)),
          (I((uc, yf, z1 - fw / 2)), (W - 2 * fw, 0.008, fw)), (I((uc, yf, z0 + fw / 2)), (W - 2 * fw, 0.008, fw)),
          (I((uc + rng.normal(0, 0.0015), yf + 0.001, zc)), (0.007, 0.006, H - 2 * fw)),
          (I((uc, yf + 0.001, z0 + 0.56 * H)) @ Euler((0, rng.normal(0, 0.006), 0)).to_matrix().to_4x4(), (W - 2 * fw, 0.006, 0.007))]
    boxes("Frame", fr, M["frame"], w, 0.0015)
    box("Sill", (uc, -0.003, z0 - 0.005), (W + 0.03, 0.022, 0.010), M["frame"], w, 0.002)
    me = bpy.data.meshes.new("Glass")  # single sheet, facing out
    a, c = W / 2 + 0.002, H / 2 + 0.002
    me.from_pydata([(uc - a, 0.0155, zc - c), (uc + a, 0.0155, zc - c), (uc + a, 0.0155, zc + c), (uc - a, 0.0155, zc + c)], [], [(0, 1, 2, 3)])
    finish(link(bpy.data.objects.new("Glass", me)), [M["glass"]], w, 0)
    box("Backing", (uc, 0.15, zc - 0.03), (W + 0.24, 0.004, H + 0.1), M["glow" if glow else "dark"], w, 0)  # dark card closes the room
    WINS.append((w, o))


def shutter(w, uc, zc, H, mat):
    """Louvred card shutter glued to the wall face beside a window, never quite square."""
    I, sw = Matrix.Translation, 0.085
    R = I((uc, 0, zc)) @ Euler((0, rng.normal(0, 0.01), 0)).to_matrix().to_4x4()
    it = [(R @ I((0, -0.002, 0)), (sw, 0.004, H)),
          (R @ I((-sw / 2 + 0.006, -0.005, 0)), (0.012, 0.006, H)), (R @ I((sw / 2 - 0.006, -0.005, 0)), (0.012, 0.006, H)),
          (R @ I((0, -0.005, H / 2 - 0.006)), (sw - 0.024, 0.006, 0.012)), (R @ I((0, -0.005, -H / 2 + 0.006)), (sw - 0.024, 0.006, 0.012))]
    z = -H / 2 + 0.022
    while z < H / 2 - 0.018:
        it.append((R @ I((0, -0.0045, z)) @ Euler((math.radians(35), 0, 0)).to_matrix().to_4x4(), (sw - 0.026, 0.002, 0.013)))
        z += 0.015
    boxes("Shutter", it, mat, w, 0.0005)


def flock(name, pts, mat, parent):
    """Scenic flock: clumps of tiny lumpy balls in one mesh. pts = [((x, y, z), radius)]."""
    bm = bmesh.new()
    for p, r in pts:
        for v in bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(p))['verts']:
            v.co += Vector(rng.normal(0, 0.2 * r, 3))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    return finish(link(bpy.data.objects.new(name, me)), [mat], parent, 0)


def roof_side(k, M):
    """One pitched card slab with individually laid tiles. Local frame: x along eave, y up the slope, z out of the slab top."""
    Ls, Wd = (HY + OV) / math.cos(PITCH), 2 * (HX + OVG)
    S, Nn = Vector((0, math.cos(PITCH), math.sin(PITCH))), Vector((0, -math.sin(PITCH), math.cos(PITCH)))
    O = Vector((0, 0, Z0 + HW + GAP + HY * TANP)) - S * Ls + Nn * TH
    fr = link(bpy.data.objects.new(f"Roof{k}", None))
    fr.parent = ROOT
    fr.location = (O.x, O.y if k == 0 else -O.y, O.z)
    fr.rotation_euler = (PITCH, 0, 0 if k == 0 else math.pi)
    box("Slab", (0, Ls / 2, -TH / 2), (Wd, Ls, TH), M["board"], fr, 0.003)
    box("Fillet", (0, 0.004, 0.0045), (Wd, 0.012, 0.009), M["board"], fr, 0.002)
    pitch_x, e, tt, a0 = 0.055, 0.05, 0.006, math.atan2(0.006, 0.05)
    half = Wd / 2 + 0.004
    items, j = [], 0
    while -0.012 + j * e < Ls - 0.055:
        x = -half - (pitch_x / 2 if j % 2 else 0) + rng.normal(0, 0.002)
        while x < half - 0.004:
            xa, xb = max(x, -half), min(x + pitch_x - 0.003 + rng.normal(0, 0.0012), half)
            x += pitch_x
            if xb - xa < 0.012:
                continue
            Lt, a = 0.08 + rng.normal(0, 0.003), a0 + rng.normal(0, 0.012)
            s0 = -0.012 + j * e + rng.normal(0, 0.0022) + 0.003 * math.sin(7 * xa + 1.9 * j)  # courses wander 0.3 mm
            if rng.random() < 0.03:  # shortcut: a chipped tile is just a shorter one; model a broken corner if it ever reads wrong
                s0, Lt = s0 + 0.02, Lt - 0.02
            s = s0 + Lt / 2
            n = tt / 2 + Lt / 2 * math.sin(a) + abs(rng.normal(0, 0.0015))
            Mx = Matrix.Translation(((xa + xb) / 2, s, n)) @ Euler((-a, rng.normal(0, 0.004), rng.uniform(-0.044, 0.044))).to_matrix().to_4x4()
            items.append((Mx, (xb - xa, Lt, tt * rng.uniform(0.85, 1.2))))
        j += 1
    boxes("Tiles", items, M["tile"], fr, 0.0016)
    nb, Lr = 0.021, 0.06  # ridge: one folded strip, its two wings meet in a V over the last course
    s_top = Ls + (TH + nb + 0.007) * TANP
    boxes("Ridge", [(Matrix.Translation((0, s_top - Lr / 2, nb + 0.0035)), (Wd + 0.012, Lr, 0.006))], M["ridge"], fr, 0.001)
    return len(items), j


def build_house():
    global ROOT
    ROOT = link(bpy.data.objects.new("House", None))
    M = dict(wall=card("WallCard", "#A8A093", 0.88, 1.0, 0.05, tex=EV("WALLTEX", 1.35)), back=card("Kraft", "#6B4A2E", 0.9, 1.0, 0.08),
             board=card("GreyBoard", "#8A847A", 0.86, 0.8, 0.05), base=card("BaseCard", "#625C53", 0.9, 1.4, 0.08, tex=0.3),
             frame=card("FramePaper", "#A8A49C", 0.6, 0.5, 0.03), tile=card("ClayTile", "#86655A", 0.86, 1.3, 0.08, island=True),
             door=card("DoorPaint", os.environ.get("DOOR", "#7449F0"), 0.5, 0.6, 0.035), core=card("Core", "#F4F1EA", 0.9, 0.6, 0.02, tex=0.04),
             dark=card("DarkCard", "#6B5A4C", 0.9), glow=card("GlowCard", "#6B5A4C", 0.9), ridge=card("RidgeStrip", "#6E5046", 0.86, 1.3, 0.06),
             flock=card("Flock", "#5F7A3C", 0.95, 2.0, 0.1, island=True), bloom=card("Bloom", "#D6C8F6", 0.9))
    set_in(next(n for n in M["glow"].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), Emission_Color=(1.0, 0.62, 0.30, 1), Emission_Strength=EV("GLOW", 0.18))
    # acetate glazing: mostly see-through, weak smeared reflection
    g, nt, b = new_material("Acetate")
    N, L = nt.nodes.new, nt.links.new
    fres, tr, gl, mix, ns, fac = N('ShaderNodeFresnel'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeTexNoise'), N('ShaderNodeMath')
    fres.inputs['IOR'].default_value = 1.5
    tr.inputs['Color'].default_value = (0.93, 0.95, 0.94, 1)
    ns.inputs['Scale'].default_value = 14
    rg = N('ShaderNodeMath')
    rg.operation, rg.inputs[1].default_value, rg.inputs[2].default_value = 'MULTIPLY_ADD', 0.02, 0.04
    wn, wb = N('ShaderNodeTexNoise'), N('ShaderNodeBump')  # the sheet is never dead flat
    wn.inputs['Scale'].default_value, wn.inputs['Detail'].default_value, wb.inputs['Distance'].default_value = 2.5, 0, 0.0006
    L(wn.outputs[0], wb.inputs['Height'])
    L(wb.outputs[0], gl.inputs['Normal'])
    fac.operation, fac.inputs[1].default_value, fac.inputs[2].default_value, fac.use_clamp = 'MULTIPLY_ADD', 1.0, 0.01, True
    geo, front = N('ShaderNodeNewGeometry'), N('ShaderNodeMath')  # no mirror from the inside
    front.operation = 'SUBTRACT'
    L(fac.outputs[0], front.inputs[0])
    L(geo.outputs['Backfacing'], front.inputs[1])
    front.use_clamp = True
    out = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL')
    for a, c in ((ns.outputs[0], rg.inputs[0]), (rg.outputs[0], gl.inputs['Roughness']), (fres.outputs[0], fac.inputs[0]), (front.outputs[0], mix.inputs[0]),
                 (tr.outputs[0], mix.inputs[1]), (gl.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs['Surface'])):
        L(a, c)
    M["glass"] = g
    brass, _, bb = new_material("Brass")
    set_in(bb, Base_Color=(0.78, 0.57, 0.26, 1), Metallic=1.0, Roughness=0.32)
    glue, _, gb = new_material("Glue")
    set_in(gb, Base_Color=(0.93, 0.90, 0.82, 1), Roughness=0.2, Transmission_Weight=0.6, Coat_Weight=1.0, IOR=1.45)

    box("BaseLow", (0, 0, 0.0072), (1.596, 1.396, 0.0142), M["base"], rot=(0, 0, math.radians(0.9)))  # two greyboard layers, the lower set in: a real contact line
    plate = box("BasePlate", (0, 0, 0.0225), (1.62, 1.42, 0.015), M["base"], rot=(0, 0, math.radians(0.6)))
    WM = [M["wall"], M["back"], M["core"]]
    door = (-0.39, -0.19, 0.03, 0.45)
    f_win = [(0.09, 0.36, 0.17, 0.43), (-0.41, -0.17, 0.56, 0.80), (0.10, 0.34, 0.56, 0.80)]
    r_win = [(-0.13, 0.13, 0.17, 0.43), (-0.12, 0.12, 0.56, 0.80)]
    l_win = [(-0.12, 0.12, 0.56, 0.80)]
    ui, fx = HY - 0.45 * T, HX - 0.0015  # gables lap 55% of the front panel's cut end: a 1.35 mm strip of core shows at the corner
    wf = wall("Front", -fx, fx, f_win + [door], WM, (0, -HY, Z0), 0)
    wall("Back", -fx, fx, [], WM, (0, HY, Z0), math.pi)
    wr = wall("GableR", -ui, ui, r_win, WM, (HX, 0, Z0), math.pi / 2, gable=True, bow=0.003)
    wl = wall("GableL", -ui, ui, l_win, WM, (-HX, 0, Z0), -math.pi / 2, gable=True)
    for w, ws in ((wf, f_win), (wr, r_win), (wl, l_win)):
        for i, o in enumerate(ws):
            window(w, o, M, glow=(w is wf and i != 1) or (w is wr and i == 0))
    for o in f_win[1:]:  # signature: lilac louvred shutters on the upper front windows
        for u in (o[0] - 0.0465, o[1] + 0.0465):
            shutter(wf, u, (o[2] + o[3]) / 2, o[3] - o[2] + 0.012, M["door"])
    pu, pz = 0.225, 0.17  # window box with flock plants under the lower front window
    box("Planter", (pu, -0.026, pz - 0.045), (0.25, 0.05, 0.055), M["ridge"], wf)
    box("Soil", (pu, -0.026, pz - 0.019), (0.236, 0.038, 0.004), M["back"], wf, 0)
    flock("Plants", [((pu + rng.uniform(-0.112, 0.112), rng.uniform(-0.046, -0.017), pz - 0.012 + abs(rng.normal(0, 0.012))), rng.uniform(0.007, 0.013)) for _ in range(70)]
          + [((pu + rng.uniform(-0.11, 0.11), -0.054, pz - 0.03 - rng.uniform(0, 0.03)), rng.uniform(0.006, 0.010)) for _ in range(10)], M["flock"], wf)
    flock("Blooms", [((pu + rng.uniform(-0.105, 0.105), rng.uniform(-0.05, -0.022), pz + 0.004 + rng.uniform(0, 0.014)), rng.uniform(0.004, 0.006)) for _ in range(16)], M["bloom"], wf)
    # door: slab set back in its opening, two raised panels, frame strips, handle, step
    u0, u1, z0, z1 = door
    uc, zc = (u0 + u1) / 2, (z0 + z1) / 2
    I, W, H = Matrix.Translation, u1 - u0, z1 - z0
    box("DoorBack", (uc, 0.016, zc), (W + 0.004, 0.006, H + 0.004), M["door"], wf, 0.0005)
    sw = (W - 0.136) / 2  # stiles, rails and two panels with 0.3 mm scored gaps; face 0.8 mm behind the wall
    dp = [(I((u0 + sw / 2, 0.0105, zc)), (sw, 0.005, H)), (I((u1 - sw / 2, 0.0105, zc)), (sw, 0.005, H))]
    dp += [(I((uc, 0.0105, z0 + (a + b) / 2)), (0.134, 0.005, b - a)) for a, b in ((0, 0.042), (0.198, 0.222), (0.378, H))]
    dp += [(I((uc, 0.0128, z0 + zp)), (0.13, 0.005, 0.15)) for zp in (0.12, 0.30)]
    boxes("DoorLeaf", dp, M["door"], wf, 0.0006)
    boxes("DoorFrame", [(I((u0 - 0.004, 0.001, zc + 0.008)), (0.024, 0.014, H + 0.016)), (I((u1 + 0.004, 0.001, zc + 0.008)), (0.024, 0.014, H + 0.016)),
                        (I((uc, 0.001, z1 + 0.004)), (W - 0.016, 0.014, 0.024)),
                        (I((uc, -0.002, z1 + 0.029)) @ Euler((0, math.radians(0.7), 0)).to_matrix().to_4x4(), (W + 0.08, 0.018, 0.026))], M["frame"], wf, 0.001)  # frame 0.6 mm proud, lintel over
    round_ob("Handle", (u1 - 0.016, 0.004, z0 + 0.20), (0.012, 0.010, 0.012), brass, wf)
    box("Step", (uc, -HY - 0.05, Z0 + 0.015), (0.30, 0.10, 0.03), M["board"], bevel=0.003, rot=(0, 0, math.radians(-1.2)))
    # inside: floor card between the storeys; every window is closed behind with dark card, three of them glow faintly
    box("MidFloor", (0, 0, Z0 + 0.49), (2 * HX - 2 * T - 0.004, 2 * HY - 2 * T - 0.004, 0.02), M["back"], bevel=0)
    n_t = [roof_side(k, M) for k in (0, 1)]
    # chimney through the back slope near the right end, capped, with a clay pot
    box("Chimney", (0.30, 0.02, 1.44), (0.13, 0.13, 0.52), M["wall"], bevel=0.004, rot=(0, 0, math.radians(1.0)))
    box("ChimneyCap", (0.30, 0.02, 1.709), (0.165, 0.165, 0.018), M["board"], bevel=0.003, rot=(0, 0, math.radians(-1.5)))
    round_ob("Pot", (0.30, 0.02, 1.745), (0.058, 0.058, 0.055), M["tile"], cyl=True)
    # glue squeeze-out: one bead up the visible corner seam, beads along ~30% of the wall foot
    round_ob("Glue1", (HX, -HY + 0.014, Z0 + 0.34), (0.005, 0.006, 0.04), glue)
    for u, ln in ((0.47, 0.16), (0.02, 0.11), (-0.52, 0.09)):
        round_ob("GlueF", (u, -HY - 0.001, Z0 + 0.001), (ln, 0.008, 0.006), glue)
    round_ob("GlueG", (HX + 0.001, 0.15, Z0 + 0.001), (0.008, 0.16, 0.006), glue)
    assert len(f_win + r_win + l_win) == 6 and min(n for n, _ in n_t) > 300, "roof/window self-check"
    print("TILES", n_t)
    return plate


def stats(path, P, res):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    rgb = a.reshape(h, w, 4)[::-1, :, :3] * 255
    lum = rgb.mean(2)
    r = max(res // 200, 2)

    def pa(q, k=r, src=lum):
        return src[max(q[1] - k, 0):q[1] + k, max(q[0] - k, 0):q[0] + k]

    def med(qs):
        return [int(np.median(pa(q))) for q in qs]

    lit, gab = np.mean(med(P["lit"])), np.mean(med(P["gable"]))
    print("STATS lit", med(P["lit"]), "gable", med(P["gable"]), "ratio", round(lit / gab, 2))
    print("STATS wallSD", [round(float(pa(q, res // 60).std()), 2) for q in P["lit"][1:]], "floorSD", round(float(pa(P["far"][0], res // 60).std()), 2))
    print("STATS doorRGB", np.median(pa(P["door"], r, rgb).reshape(-1, 3), 0).round().tolist())
    print("STATS wins(mean,max)", [(int(np.mean(med(wq))), max(med(wq))) for wq in P["wins"]])
    print("STATS shadow", sorted(med(P["shadow"])), "front_near", med(P["front_near"]), "right_near", med(P["right_near"]), "far", med(P["far"]), "px/0.1u", P["scale"])
    bands = [lum[q[1] + 1:q[1] + 11, q[0] - 15:q[0] + 15].mean(1) for q in P["edge"]]  # 10 px of floor just below the plate's front edge
    print("STATS contact band_mean", [int(b.mean()) for b in bands], "darkest_row", [int(b.min()) for b in bands])
    print("STATS white%", round(100 * float((lum > 250).mean()), 3), "black%", round(100 * float((lum < 5).mean()), 3), "img_mean", int(lum.mean()))


if __name__ == "__main__":
    out, samples, res = parse_args()
    sc = setup_render(out, samples, res)
    setup_world(sc, EV("WORLD", 0.04))
    bd = make_backdrop()
    build_house()
    ROOT.rotation_euler = (0, 0, math.radians(-35))  # three-quarter: front to camera-left, right gable foreshortened
    cam = setup_camera(sc, (0.0, -6.9, 1.95), (0.12, 0, 0.78), focus=(0, -0.35, 0.7), fstop=EV("FSTOP", 3.5))
    tgt, EL, th = Vector((0, 0, 0.75)), math.radians(EV("EL", 52)), math.radians(EV("TH", 28))  # key swung left of the front: gable in shade, shadow thrown where the camera sees it
    key = tgt + 6.4 * Vector((-math.cos(EL) * math.cos(th), -math.cos(EL) * math.sin(th), math.sin(EL)))
    setup_lights(tuple(tgt), backdrop=bd, key=EV("KEY", 2080), fill=EV("FILL", 215), rim=EV("RIM", 40), key_loc=tuple(key), key_size=0.12, fill_loc=(0.6, 0.4, 7.0))  # fill is an overhead box: lifts the floor shadow, leaves the gable and the eave shadow alone
    cl = bpy.data.lights.new("PaneCard", 'AREA')  # white card off-frame left, glossy rays only: the one soft highlight in the acetate
    cl.shape, cl.size, cl.size_y, cl.energy = 'RECTANGLE', 0.45, 1.0, EV("REFL", 10)
    co = link(bpy.data.objects.new("PaneCard", cl))
    co.location, co.visible_camera, co.visible_diffuse = (-2.05, -0.75, 0.45), False, False
    look_at(co, (-0.3, -0.45, 0.55))
    co.rotation_euler.rotate_axis('Z', math.radians(25))  # a slanted glint, not a full-pane wash
    bpy.context.view_layer.update()
    bpy.data.objects["Focus"].location = ROOT.matrix_world @ Vector((-0.29, -HY, Z0 + 0.24))  # focus on the door
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view

    def px(p, M=None):
        v = world_to_camera_view(sc, cam, (ROOT.matrix_world if M is None else M) @ Vector(p))
        return int(v.x * res), int((1 - v.y) * res)

    P = dict(lit=[px((u, -HY, Z0 + z)) for u, z in ((-0.52, 0.5), (-0.05, 0.3), (0.48, 0.47))],
             gable=[px((HX, y, Z0 + 0.5)) for y in (-0.3, 0.3)], door=px((-0.29, -HY, Z0 + 0.33)),
             wins=[[px((o[0] + (o[1] - o[0]) * fu, 0.0155, o[2] + (o[3] - o[2]) * fz), w.matrix_world) for fu in (0.25, 0.75) for fz in (0.28, 0.78)]
                   for w, o in WINS if w.name != "GableL"],
             shadow=[px((x, y, 0)) for x in (0.86, 0.92, 0.98) for y in (0.0, 0.2, 0.4, 0.6)],
             front_near=[px((u, -0.735, 0)) for u in (-0.6, -0.2, 0.2, 0.6)], right_near=[px((0.835, y, 0)) for y in (-0.5, -0.2, 0.1, 0.4)],
             far=[px((u, -1.15, 0)) for u in (-0.2, 0.2)], edge=[px((u, -0.704, 0)) for u in (-0.3, 0.0, 0.3)], scale=abs(px((0.1, -0.71, 0))[0] - px((0, -0.71, 0))[0]))
    ext = [px(q) for q in ((-0.81, -0.71, 0), (0.81, -0.71, 0), (0.81, 0.71, 0), (-0.81, 0.71, 0), (0.30, 0.02, 1.78), (-0.65, 0, 1.53), (0.65, 0, 1.53))]
    print("FRAME x", min(e[0] for e in ext), max(e[0] for e in ext), "y", min(e[1] for e in ext), max(e[1] for e in ext), "of", res)
    bpy.ops.render.render(write_still=True)
    add_grain(out)
    stats(out, P, res)
