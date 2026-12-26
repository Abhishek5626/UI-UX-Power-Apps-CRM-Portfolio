# Reusable floating MAP PIN for the portfolio city (clay / vinyl diorama style): marks every place a visitor can enter.
# The pin is a UI MARKER, not a sunlit object: it faces the camera, glows evenly with its form painted on, and looks the same anywhere.
#
# Import (no side effects):
#   sys.path.insert(0, elements_dir); from pin import make_pin, link_pins, TOWN_SCALE
#   root = make_pin((x, y, roof_or_sign_top_z), theme='coral', scale=TOWN_SCALE, hover=0.5)
# origin = the ANCHOR (roof / sign top / ground) in world units; hover = metres between the anchor and the pin's tip
# (capped at 0.5 of the pin height). The root empty sits AT THE TIP (anchor + hover): move or animate root.location.z to bob
# the pin. root['anchor'] keeps the anchor point; root['anchor_ob'] names an empty AT the anchor that carries the contact blob.
# theme: 'coral' | 'teal' | 'lilac' | 'butter' (DEFAULT_THEMES; 'charcoal' still callable). dot=True adds a white circle in the disc.
# scale: world height of a standing 1.75 m ADULT (the number you give make_person). The pin is PIN_H = 2.4 m tall.
# face_camera=True (default): heading and elevation are read from scene.camera (no camera: the shared town camera, azimuth -45,
# elevation 35). The pin turns square to the camera in plan and is stretched 1 / cos(elevation) in Z, so the camera sees the true
# face-on outline (round head, round disc). heading_deg, when given, overrides the heading (0 = front disc faces -Y, as people.py).
# blob=True adds the contact blob: a flat feathered dark ellipse on the surface under the tip (a transparent darkening seen by the
# camera only, never a light), child of the anchor empty so the page can scale it: root['blob'] is its name.
#
# PAINTED FORM (the materials know nothing about any light):
#  - body, disc and dot are emission only. The body's colour is a picture painted in the pin's own face space (as the camera
#    sees it): base, a soft highlight oval at the upper left, a rim falloff that is darker at the lower right. The disc carries
#    a painted inner shadow crescent on its upper inner edge and a faint light lip on the lower one. Same everywhere, any light.
#  - a soft halo (a transparent tint the camera alone sees, never a light) sits behind the pin: root['halo'] is its name.
#  - link_pins(scene) excludes every pin from all lights (no sun shadow from it). make_pin calls it; call link_pins() once
#    more if you add lights AFTER the last pin.
#  - pins are invisible to diffuse / glossy rays, so their glow never lights the town.
# Returns the root; root['parts'] = {'body', 'disc'[, 'dot']} object names, root['height_m'], root['head_m'], root['head_centre_m'].
#
# Run: blender -b -P pin.py -- <absolute out.png> <samples> [size] [mode]
# mode: 'scene' (default: plate, paving, cream stand-in boxes, four pins, adult 'A') | 'close' (two of those pins, tighter frame) |
# 'sprite:<theme>' (pin + halo, cropped to 0.08 of the pin height of padding, tip on the centre column) | 'sprite:blob' (the blob
# alone, painted at page opacity, same scale, centred on the anchor). Writes <out>.json with measured pixels; sprite modes also
# update pin_sprites.json beside the sprite (sizes, pivots, metres per pixel, bob spec).
# Shared rig (render, grade, camera, backdrop, sun, fill, world, plate, plinth, paving) is copied unchanged from diorama_nike.py
# (through lamp.py's copy); in close and sprite modes only the camera's aim and ortho scale change, never its angle.
import sys, os, math
import bpy, bmesh
import numpy as np
from mathutils import Vector

R = math.radians
TOWN_SCALE = 0.37   # as people.py: world height of a standing adult
ADULT_M = 1.75
CAM_HEADING, CAM_ELEV = 45.0, 35.0   # the shared town camera (azimuth -45, elevation 35), used when the scene has no camera
PIN_H = 2.4         # metres, tip to top
HOVER = 0.5         # default metres between anchor and tip (capped at 0.5 * PIN_H)
# model units below; make_pin scales the model so its height is PIN_H
HEAD_R = 0.60
HEAD_C = 1.31       # head centre above the cone apex: face-on width / height 0.646
TIP_R = 0.085       # soft point; with HEAD_C sets the taper: width at 25% of the height = 0.48 of the head width
SQUASH = 0.28       # thickness / head width: a plump disc
DISC_R = 0.33       # disc / head 0.55 (reference pins: 0.50 to 0.68, median 0.57)
DISC_DZ = 0.05      # disc sits a little above the head centre: seen from above, the front face reads lower
RECESS_Y = 0.105    # recess floor, from the mid plane
DISC_T = 0.02
BLOB_W, BLOB_D = 0.70, 0.35   # contact blob: half-alpha footprint as the camera sees it, metres (width, depth on screen)
BLOB_A = 0.48                 # its opacity at the centre in the render (scene-linear mix); with BLOB_TINT: minus 18 L on roof AND paving
BLOB_SPRITE_A = 0.117         # peak alpha of the blob SPRITE: the page blends in display space, where this gives minus 18 L
BLOB_RGB, HALO_RGB = (70, 58, 66), (60, 50, 70)   # display colours of the two tints
HALO_A, HALO_R = 0.12, 0.10   # halo: opacity at the pin's edge (sprite, display blend) and reach as a fraction of the pin height
HALO_A_RENDER = 0.36          # the same halo in a render (scene-linear mix under the grade needs more to read the same)
RIM_W = 0.08 * 2 * HEAD_R     # rim falloff: outer 8% of the head width
HI_C, HI_AX = (0.30, 0.10), (0.22, 0.10)   # highlight oval: centre from the head's top-left bounding corner, full axes, of the head width
# scene-linear values, solved through the shared grade (AgX very high contrast, exposure -0.12) so they RENDER as the comment says
BODY_BASE = (2.0383, 2.1428, 2.5604)   # (244,245,249)
RIM_LR = (1.1128, 1.2102, 1.6819)      # (226,229,238) rim at the lower right
RIM_UL = (1.5072, 1.6181, 2.1056)      # (236,238,244) rim at the upper left
HI_PEAK = (4.0, 4.0, 4.0)              # 255
HALO_TINT = (0.0935, 0.0687, 0.1108)   # (60,50,70)
# the blob in a render: the hue of (70,58,66) = (0.1101, 0.0845, 0.1009), lifted x 2.7. Under the grade a darker tint takes
# 24 to 30 L off paving for 18 off a sunlit roof; this lift (with BLOB_A) makes both lose the same 18.
BLOB_TINT = (0.297, 0.228, 0.272)
THEMES = {'coral': (0.7766, 0.2589, 0.1933),    # renders (216,146,130)
          'teal': (0.1332, 0.3984, 0.3799),     # (112,172,170)
          'lilac': (0.3531, 0.2118, 0.6029),    # (160,142,198)
          'butter': (0.9530, 0.6656, 0.0699),   # (224,194,116)
          'charcoal': (0.044, 0.07, 0.127)}     # not in the default set
DISC_SHADE = {'coral': (0.5604, 0.2250, 0.1796), 'teal': (0.1344, 0.3186, 0.3071), 'lilac': (0.2922, 0.1900, 0.4510),
              'butter': (0.6317, 0.4685, 0.1105), 'charcoal': (0.035, 0.056, 0.10)}   # disc x 0.91 in the render (upper inner crescent)
DISC_LIP = {'coral': (0.9106, 0.2746, 0.1961), 'teal': (0.1296, 0.4386, 0.4144), 'lilac': (0.3896, 0.2165, 0.6915),
            'butter': (1.1599, 0.7744, 0.0148), 'charcoal': (0.05, 0.08, 0.145)}      # disc x 1.04 (lower inner lip)
DEFAULT_THEMES = ('coral', 'teal', 'lilac', 'butter')


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _sdf(u, v, zc):
    """Signed distance (model units, negative inside) to the pin's face-on outline: head circle + tip circle + their tangents."""
    px, py, h = np.abs(u), v - TIP_R, zc - TIP_R
    b = (TIP_R - HEAD_R) / h
    a = math.sqrt(1 - b * b)
    k = -b * px + a * py
    return np.where(k < 0, np.hypot(px, py) - TIP_R, np.where(k > a * h, np.hypot(px, py - h) - HEAD_R, px * a + py * b - TIP_R))


def _halo(d, H):
    """Halo strength 1..0 at distance d outside the outline."""
    return 1 - _ss(0.0, HALO_R * H, d)


def _image(name, arr):
    im = bpy.data.images.new(name, arr.shape[1], arr.shape[0], alpha=True, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'   # the numbers ARE scene-linear
    im.alpha_mode = 'CHANNEL_PACKED'
    im.pixels.foreach_set(arr.astype(np.float32).ravel())
    try:
        im.pack()
    except Exception:
        pass
    return im


def _body_box(H):
    m = HALO_R * H + 0.03
    return -HEAD_R - m, -m, 2 * (HEAD_R + m), H + 2 * m   # u0, v0, width, height (model units)


def _body_paint(H, zc):
    """RGB: the body's painted form. A: the halo strength around it. Rows run bottom to top."""
    u0, v0, w, h = _body_box(H)
    n = 420   # px per model unit
    u, v = np.meshgrid(u0 + (np.arange(int(w * n)) + 0.5) / n, v0 + (np.arange(int(h * n)) + 0.5) / n)
    d = _sdf(u, v, zc)
    rim = (1 - _ss(0.55 * RIM_W, RIM_W, -d))[..., None]
    r = np.maximum(np.hypot(u, v - zc), 1e-6)
    t = np.clip(0.5 + 0.5 * (u - (v - zc)) / r / math.sqrt(2), 0, 1)[..., None]   # 0 upper left .. 1 lower right
    col = np.array(BODY_BASE) * (1 - rim) + (np.array(RIM_UL) * (1 - t) + np.array(RIM_LR) * t) * rim
    hu, hv = -HEAD_R + HI_C[0] * 2 * HEAD_R, zc + HEAD_R - HI_C[1] * 2 * HEAD_R   # highlight centre; the oval lies along the outline
    rr = math.hypot(hu, hv - zc)
    tx, ty = -(hv - zc) / rr, hu / rr
    al, ac = (u - hu) * tx + (v - hv) * ty, (u - hu) * ty - (v - hv) * tx
    hi = (1 - _ss(0.35, 1.25, np.hypot(al / (1.35 * HI_AX[0] * HEAD_R), ac / (0.95 * HI_AX[1] * HEAD_R))))[..., None]
    col = col * (1 - hi) + np.array(HI_PEAK) * hi
    return np.dstack([col, np.where(d > 0, _halo(d, H), 1.0)])


def _disc_paint(theme):
    n, e = 256, DISC_R + 0.012
    u, v = np.meshgrid((np.arange(n) + 0.5) / n * 2 * e - e, (np.arange(n) + 0.5) / n * 2 * e - e)
    w = 0.06 * 2 * DISC_R
    sh = _ss(-0.35 * w, 0.35 * w, np.hypot(u, v + w) - DISC_R)[..., None]            # upper inner crescent, w wide at the top
    lip = 0.8 * _ss(-0.3 * w, 0.3 * w, np.hypot(u, v - 0.8 * w) - DISC_R)[..., None]   # faint light lip, lower inner edge
    col = np.array(THEMES[theme]) * (1 - sh) + np.array(DISC_SHADE[theme]) * sh
    col = col * (1 - lip) + np.array(DISC_LIP[theme]) * lip
    return np.dstack([col, np.ones((n, n))])


def _paint_mat(name, paint, box, sin_e, halo=False, img=None):
    """Emission-only material showing a painted picture in the pin's face space: u = x, v = z + y * sin(elevation)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    xyz = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeTexCoord').outputs['Object'], xyz.inputs[0])
    vv = N.new('ShaderNodeMath')
    vv.operation = 'MULTIPLY_ADD'
    L.new(xyz.outputs['Y'], vv.inputs[0])
    vv.inputs[1].default_value = sin_e
    L.new(xyz.outputs['Z'], vv.inputs[2])
    uv = N.new('ShaderNodeCombineXYZ')
    for sock, src, lo, size in ((0, xyz.outputs['X'], box[0], box[2]), (1, vv.outputs[0], box[1], box[3])):
        mr = N.new('ShaderNodeMapRange')
        mr.clamp = False
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = lo, lo + size
        L.new(src, mr.inputs['Value'])
        L.new(mr.outputs['Result'], uv.inputs[sock])
    tex = N.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.get(img or name) or _image(img or name, paint())
    tex.extension = 'EXTEND'
    L.new(uv.outputs[0], tex.inputs['Vector'])
    em, out = N.new('ShaderNodeEmission'), N.new('ShaderNodeOutputMaterial')
    if not halo:
        L.new(tex.outputs['Color'], em.inputs['Color'])
        L.new(em.outputs[0], out.inputs['Surface'])
    else:   # a transparent tint: nothing but the camera sees it
        em.inputs['Color'].default_value = HALO_TINT + (1,)
        mix, tr, mul = N.new('ShaderNodeMixShader'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'
        L.new(tex.outputs['Alpha'], mul.inputs[0])
        mul.inputs[1].default_value = HALO_A_RENDER
        L.new(mul.outputs[0], mix.inputs['Fac'])
        L.new(tr.outputs[0], mix.inputs[1])
        L.new(em.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], out.inputs['Surface'])
    try:
        m.cycles.emission_sampling = 'NONE'   # a marker glow is never a light source
    except Exception:
        pass
    return m


def _blob_mat():
    m = bpy.data.materials.get('pin_blob')
    if m:
        return m
    m = bpy.data.materials.new('pin_blob')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    out, mix, tr, em = (N.new('ShaderNode' + t) for t in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'Emission'))
    em.inputs['Color'].default_value, em.inputs['Strength'].default_value = BLOB_TINT + (1,), 1.0
    ln = N.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    L.new(N.new('ShaderNodeTexCoord').outputs['Object'], ln.inputs[0])
    mr = N.new('ShaderNodeMapRange')   # radius 0..1 -> opacity BLOB_A..0, feathered, half at radius 0.5
    mr.interpolation_type = 'SMOOTHERSTEP'
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.1, 0.9
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = BLOB_A, 0.0
    L.new(ln.outputs['Value'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], mix.inputs['Fac'])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs['Surface'])
    try:
        m.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    return m


def _profile():
    a = math.asin(HEAD_R / HEAD_C)
    zt = TIP_R / math.sin(a)
    pts = [(TIP_R * math.cos(f), zt + TIP_R * math.sin(f)) for f in (-math.pi / 2 + (math.pi / 2 - a) * i / 6 for i in range(1, 7))]
    pts += [(HEAD_R * math.cos(f), HEAD_C + HEAD_R * math.sin(f)) for f in (-a + (math.pi / 2 + a) * i / 28 for i in range(28))]
    z0 = zt - TIP_R
    return [(r, z - z0) for r, z in pts], HEAD_C + HEAD_R - z0, HEAD_C - z0


def _obj(name, bm, m, parent):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.parent = parent
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _cyl(bm, r, y0, y1, seg=64):
    """Cylinder along Y (axis through x = 0, z = 0)."""
    geo = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=abs(y1 - y0))['verts']
    for v in geo:
        v.co = Vector((v.co.x, (y0 + y1) / 2 + v.co.z, v.co.y))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # the axis swap mirrors the mesh


def _camera_angles():
    """(heading, elevation) in degrees that face the scene camera; the shared town camera when the scene has none."""
    cam = bpy.context.scene.camera
    if not cam:
        return CAM_HEADING, CAM_ELEV
    bpy.context.view_layer.update()
    d = (cam.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()   # towards the camera
    return math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(max(-1.0, min(1.0, d.z))))


def link_pins(scene=None):
    """Exclude every pin from all lights (no sun light on it, no shadow from it). Safe to call again."""
    sc = scene or bpy.context.scene
    parts = [o for o in sc.objects if o.get('pin_part')]
    ex = bpy.data.collections.get('pin_excluded') or bpy.data.collections.new('pin_excluded')
    for l in sc.objects:
        if l.type != 'LIGHT':
            continue
        for attr in ('receiver_collection', 'blocker_collection'):
            c = getattr(l.light_linking, attr)
            if c is None:   # a light that already has its own linking keeps it; the pins are added to it as excluded
                c = ex
                setattr(l.light_linking, attr, ex)
            for o in parts:
                if o.name not in c.objects:
                    c.objects.link(o)
            for o, co in zip(c.objects, c.collection_objects):
                if o.get('pin_part'):
                    co.light_linking.link_state = 'EXCLUDE'


def make_pin(origin=(0, 0, 0), theme='coral', scale=TOWN_SCALE, hover=HOVER, heading_deg=None, dot=False, face_camera=True, blob=True):
    """Build one floating map pin; returns the root empty, which sits at the pin's TIP (origin + hover metres)."""
    assert theme in THEMES, theme
    k = scale / ADULT_M
    cam_h, cam_e = _camera_angles()
    ch, ce = (cam_h, cam_e) if face_camera else (0.0, 0.0)
    sin_e, tag = math.sin(R(ce)), '_e%.1f' % ce
    zs = 1 / max(math.cos(R(ce)), 0.5)   # taller in Z by what the camera's elevation foreshortens
    prof, H, zc = _profile()
    ps = PIN_H / (H * zs)
    geo = (ps, ps, ps * zs)
    hover = min(hover, 0.5 * PIN_H)
    root = bpy.data.objects.new('pin_%s' % theme, None)
    root.empty_display_size = 0.2
    root.location = Vector(origin) + Vector((0, 0, hover * k))
    root.rotation_euler = (0, 0, R(ch if heading_deg is None else heading_deg))
    root.scale = (k, k, k)
    bpy.context.scene.collection.objects.link(root)
    anchor = bpy.data.objects.new('pin_anchor', None)
    anchor.empty_display_size = 0.2
    anchor.location, anchor.scale = origin, (k, k, k)
    bpy.context.scene.collection.objects.link(anchor)

    # body: a lathed drop squashed to a plump disc, then a round recess cut into both faces
    SEG = 64
    bm = bmesh.new()
    bot, top = bm.verts.new((0, 0, 0)), bm.verts.new((0, 0, H))
    rings = [[bm.verts.new((r * math.cos(t), r * math.sin(t) * SQUASH, z)) for t in (2 * math.pi * i / SEG for i in range(SEG))] for r, z in prof]
    for i in range(SEG):
        j = (i + 1) % SEG
        bm.faces.new((bot, rings[0][j], rings[0][i]))
        bm.faces.new((top, rings[-1][i], rings[-1][j]))
        for a, b in zip(rings, rings[1:]):
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    M_BODY = _paint_mat('pin_body' + tag, lambda: _body_paint(H, zc), _body_box(H), sin_e)
    body = _obj('pin.body', bm, M_BODY, root)
    body.scale = geo
    cb = bmesh.new()
    for s in (-1, 1):
        _cyl(cb, DISC_R + 0.012, s * RECESS_Y, s * 1.0)
    for v in cb.verts:
        v.co.z += zc + DISC_DZ
    cutter = bpy.data.objects.new('pin.cut', bpy.data.meshes.new('pin.cut'))
    cb.to_mesh(cutter.data)
    cb.free()
    md = body.modifiers.new('recess', 'BOOLEAN')
    md.operation, md.object, md.solver = 'DIFFERENCE', cutter, 'EXACT'
    cutter.parent, cutter.scale = root, geo   # same space as the body
    bpy.context.scene.collection.objects.link(cutter)
    bpy.context.view_layer.update()
    cut = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    body.modifiers.remove(md)
    bpy.data.objects.remove(cutter)
    old, body.data = body.data, cut
    assert len(cut.polygons) != len(old.polygons), 'recess cut failed'
    bpy.data.meshes.remove(old)
    bm = bmesh.new()
    bm.from_mesh(cut)
    for e in bm.edges:   # only the recess rim and floor corner stay hard, then get a soft bevel
        e.smooth = len(e.link_faces) != 2 or e.calc_face_angle() < R(35)
    bm.to_mesh(cut)
    bm.free()
    bv = body.modifiers.new('bevel', 'BEVEL')
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.012, 3, 'ANGLE', R(35)

    # theme discs, front and back, sitting just below the recess rim: painted colour with the well's inner shadow
    bm = bmesh.new()
    for s in (-1, 1):
        _cyl(bm, DISC_R, s * (RECESS_Y - 0.005), s * (RECESS_Y + DISC_T))
    for v in bm.verts:
        v.co.z += zc + DISC_DZ
    e_ = DISC_R + 0.012   # the picture is centred where the camera sees the front disc's face
    disc = _obj('pin.disc', bm, _paint_mat('pin_disc_%s%s' % (theme, tag), lambda: _disc_paint(theme),
                                           (-e_, zc + DISC_DZ - (RECESS_Y + DISC_T) * sin_e - e_, 2 * e_, 2 * e_), sin_e), root)
    disc.scale = geo
    bv = disc.modifiers.new('bevel', 'BEVEL')
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.006, 2, 'ANGLE', R(35)
    obs = [body, disc]
    parts = {'body': body.name, 'disc': disc.name}
    if dot:
        bm = bmesh.new()
        for s in (-1, 1):
            _cyl(bm, 0.09, s * (RECESS_Y + DISC_T - 0.002), s * (RECESS_Y + DISC_T + 0.012), 32)
        for v in bm.verts:
            v.co.z += zc + DISC_DZ
        d = _obj('pin.dot', bm, M_BODY, root)
        d.scale = geo
        obs.append(d)
        parts['dot'] = d.name

    for o in obs:
        o['pin_part'] = 1
        o.visible_diffuse = o.visible_glossy = False   # the glow never lights the town
    link_pins()
    # halo: a flat sheet in the pin's mid plane, wider than the outline; the body hides its middle
    u0, v0, w_, h_ = _body_box(H)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, 0, z)) for x, z in ((u0, v0), (u0 + w_, v0), (u0 + w_, v0 + h_), (u0, v0 + h_))])
    hl = _obj('pin.halo', bm, _paint_mat('pin_halo' + tag, lambda: _body_paint(H, zc), _body_box(H), sin_e, halo=True, img='pin_body' + tag), root)
    hl.scale = geo
    hl.visible_shadow = hl.visible_diffuse = hl.visible_glossy = hl.visible_transmission = False
    root['halo'] = hl.name

    root['parts'], root['theme'], root['height_m'], root['head_m'], root['head_centre_m'] = parts, theme, PIN_H, 2 * HEAD_R * ps, zc * ps * zs
    root['anchor'], root['anchor_ob'], root['hover_m'] = tuple(origin), anchor.name, hover
    if blob:   # contact blob on the surface under the tip: a darkening the camera sees, nothing else does
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=True, segments=48, radius=1.0)
        bl = _obj('pin.blob', bm, _blob_mat(), anchor)
        bl.scale, bl.location = (BLOB_W, BLOB_D / max(math.sin(R(cam_e)), 0.3), 1), (0, 0, 0.006)
        bl.rotation_euler = (0, 0, R(cam_h))
        bl.visible_shadow = bl.visible_diffuse = bl.visible_glossy = bl.visible_transmission = False
        root['blob'] = bl.name
    return root


if __name__ == '__main__':
    import json, random, colorsys
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    assert a and os.path.isabs(a[0]), "usage: -- <absolute out.png> <samples> [size] [mode]"
    OUT, SAMPLES, RES = a[0], int(a[1]) if len(a) > 1 else 64, int(a[2]) if len(a) > 2 else 1200
    MODE = a[3] if len(a) > 3 else 'scene'
    SPRITE = MODE.split(':')[1] if MODE.startswith('sprite:') else None
    assert MODE in ('scene', 'close') or SPRITE in THEMES or SPRITE == 'blob', MODE
    CROP = None
    random.seed(7)
    from lamp import mat, lin, shades   # read-only import: the rig's stone / brick materials
    from people import make_person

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

    # ---------------- scene (metres -> world units; sun shadows travel towards +x +y; the camera sees -y and +x faces)
    U = TOWN_SCALE / ADULT_M
    M_WALL = mat('standin_cream', lin('#E8E0D0'), 0.8, bevel=0.004)
    RIGHT = Vector((-math.sin(AZ), math.cos(AZ), 0))
    SUN_DIR = SUN_POS.normalized()
    BH = 3.2

    def building(cx, cy, w, d, h):
        return box((cx * U, cy * U, GND + h * U / 2), (w * U, d * U, h * U), M_WALL, name='standin')

    def P(x, y, z=0.0):
        return Vector((x * U, y * U, GND + z * U))

    pins, adult, frame, walls = [], None, None, {}
    building(-2.05, 3.45, 6.0, 3.0, BH)        # box 1: its pin's head is seen against the sky (backdrop)
    building(2.5, 2.0, 3.0, 2.0, 5.5)          # tall box: its sunlit -y wall is behind the coral pin
    building(3.5, -0.5, 3.0, 3.0, 2.2)         # box 2, in front of the tall box
    building(-3.0, -2.5, 2.0, 2.0, 1.2)        # low box
    walls = dict(lit_wall=P(1.3, 1.0, 4.2), lit_wall_low=P(1.5, 1.0, 1.5), shaded_wall=P(4.0, 2.0, 3.6), roof=P(-4.2, 3.0, BH), paving=P(-0.8, -4.2))
    if SPRITE:
        r = make_pin(P(-2.05, 3.45, BH), SPRITE if SPRITE != 'blob' else 'coral', blob=SPRITE == 'blob')
        pins.append(('sprite', r))
        FR = 2.6   # the render frame is 2.6 m square; the saved sprite is cropped from it
        frame = (r.location + Vector((0, 0, 1.2 * U)) if SPRITE != 'blob' else Vector(r['anchor']), FR * U)
        sc.render.film_transparent = True
        keep = [bpy.data.objects[r['blob']]] if SPRITE == 'blob' else [bpy.data.objects[n] for n in r['parts'].values()]
        for ob in sc.objects:
            if ob.type == 'MESH' and ob not in keep:
                ob.visible_camera = False
    else:
        pins.append(('roof, head against sky', make_pin(P(-2.05, 3.45, BH), 'teal')))
        pins.append(('roof, against sunlit wall', make_pin(P(3.5, -0.5, 2.2), 'coral')))
        pins.append(('low 1.2 m box', make_pin(P(-3.0, -2.5, 1.2), 'butter')))
        lp = (1.0, -2.6) if MODE == 'close' else (0.3, -3.2)
        pins.append(('bare paving', make_pin(P(*lp), 'lilac')))
        if MODE == 'scene':
            adult = make_person('A', P(3.2, -4.0), 30, TOWN_SCALE)
        else:
            frame = (P(2.25, -1.55, 2.9), 6.6 * U)
    if frame:
        cd.ortho_scale = frame[1]
        cam.location = frame[0] + VIEW * 14
    bpy.context.view_layer.update()
    if SPRITE != 'blob':   # the blob sprite is painted, not rendered
        bpy.ops.render.render(write_still=True)

    # ---------------- measurements on the saved PNG at projected points
    px = np.zeros((RES, RES, 4))
    if SPRITE != 'blob':
        img = bpy.data.images.load(OUT)
        px = (np.array(img.pixels[:]).reshape(RES, RES, 4)[::-1] * 255)
    UPV = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
    RV = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    LW = np.array((0.2126, 0.7152, 0.0722))
    PPM = RES / cd.ortho_scale * U   # px per metre across the screen

    def xy(w_):
        c = world_to_camera_view(sc, cam, w_)
        return c.x * RES, (1 - c.y) * RES

    def samp(w_, k=1):
        x, y = xy(w_)
        p = px[max(int(y) - k, 0):int(y) + k + 1, max(int(x) - k, 0):int(x) + k + 1, :3].reshape(-1, 3)
        return np.median(p, 0) if len(p) else np.zeros(3)

    def lab(c):
        v = np.array(c, float) / 255
        v = np.where(v > 0.04045, ((v + 0.055) / 1.055) ** 2.4, v / 12.92)
        xyz = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]) @ v / (0.9505, 1.0, 1.089)
        f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
        return np.array((116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])))

    dE = lambda a_, b_: round(float(np.linalg.norm(lab(a_) - lab(b_))), 1)
    I3 = lambda c: [int(round(float(x))) for x in c]
    sat = lambda c: round(float((max(c) - min(c)) / max(max(c), 1) * 100))
    prof, Hm, zc = _profile()
    dz = zc + DISC_DZ
    info = dict(mode=MODE, res=RES, px_per_m=round(PPM, 2), walls={k_: I3(samp(v, 3)) for k_, v in walls.items()}, pins=[])
    for label, r in (pins if SPRITE != 'blob' else []):
        G = bpy.data.objects[r['parts']['body']].matrix_world
        front = lambda x, z, rr: G @ Vector((x, -SQUASH * math.sqrt(max(rr * rr - x * x - (z - zc) ** 2, 0.0)), z))
        head = [front(rho * math.cos(t), zc + rho * math.sin(t), HEAD_R) for rho in (0.45, 0.51, 0.56) for t in (R(15 + 30 * i) for i in range(12))]
        cone = [G @ Vector((0, -SQUASH * float(np.interp(z, [p[1] for p in prof], [p[0] for p in prof])), z)) for z in np.linspace(0.12, 0.62, 6) * zc]
        b = np.array([samp(p) for p in head + cone])
        bL = b @ LW
        ring = lambda f: [G @ Vector((f * DISC_R * math.cos(t), -(RECESS_Y + DISC_T), dz + f * DISC_R * math.sin(t))) for t in (R(22.5 * i) for i in range(16))]
        dc = np.median([samp(p) for f in (0.3, 0.6) for p in ring(f)], 0)
        tipp, topp, cp = G @ Vector((0, 0, 0)), G @ Vector((0, 0, Hm)), G @ Vector((0, 0, zc))
        km = TOWN_SCALE / ADULT_M
        behind = np.median([samp(cp + RV * s * 0.85 * km + UPV * t * km) for s, t in ((-1, 0.1), (1, 0.1), (-0.85, 0.55), (0.85, 0.55))], 0)
        bb = [G @ Vector(c) for c in bpy.data.objects[r['parts']['body']].bound_box]
        d = dict(label=label, theme=r['theme'], facing_cam=round(float((G.to_3x3() @ Vector((0, -1, 0))).normalized().dot(VIEW)), 3),
                 px_tall=round(xy(tipp)[1] - xy(topp)[1], 1), height_m=round((topp - tipp).length / km, 3),
                 thickness_ratio=round(G.to_scale().y * 2 * HEAD_R * SQUASH / (G.to_scale().x * 2 * HEAD_R), 3),
                 body_max=I3(b.max(0)), body_med=I3(np.median(b, 0)), body_min=I3(b.min(0)), body_L_top_minus_bottom=round(float(bL[:36].max() - bL[36:].min())),
                 r_minus_b=int(round(float(np.median(b, 0)[0] - np.median(b, 0)[2]))), disc=I3(dc), disc_sat=sat(dc),
                 behind=I3(behind), dE_behind=dE(np.median(b, 0), behind),
                 anchor_px=[round(v) for v in xy(Vector(r['anchor']))], tip_px=[round(v) for v in xy(tipp)])
        for k_, v in walls.items():
            d['dE_' + k_] = dE(np.median(b, 0), samp(v, 3))
        tx_, ty_ = xy(tipp)
        s_ = (ty_ - xy(topp)[1]) / Hm   # px per model unit on screen

        def face(u, v, k=0, f=np.median):   # colour at a point of the face picture (u across, v up from the tip)
            x, y = int(tx_ + u * s_), int(ty_ - v * s_)
            return f(px[max(y - k, 0):y + k + 1, max(x - k, 0):x + k + 1, :3].reshape(-1, 3), 0)

        q = math.sqrt(0.5)
        d['body_base'] = I3(face(0.0, zc - 0.47, 1))
        d['hi_peak'] = I3(face(-HEAD_R + HI_C[0] * 2 * HEAD_R, zc + HEAD_R - HI_C[1] * 2 * HEAD_R, 1, np.max))
        d['rim_lower_right'] = I3(face(q * (HEAD_R - 0.024), zc - q * (HEAD_R - 0.024)))
        d['rim_upper_left'] = I3(face(-q * (HEAD_R - 0.024), zc + q * (HEAD_R - 0.024)))
        dv = dz - (RECESS_Y + DISC_T) * math.sin(EL)
        d['disc_centre'], d['disc_top_inner'], d['disc_low_inner'] = I3(face(0, dv, 1)), I3(face(0, dv + DISC_R - 0.022)), I3(face(0, dv - DISC_R + 0.02))
        d['crescent_dL'] = round(float((face(0, dv, 1) - face(0, dv + DISC_R - 0.022)) @ LW), 1)
        # edge zone against what is right behind it: rim (just inside) vs the background beyond the halo, and inside the halo
        ez = []
        for t_ in (R(a_) for a_ in (-30, 0, 30, 60, 165, 195)):
            c_, s2 = math.cos(t_), math.sin(t_)
            at = lambda rr: face(rr * c_, zc + rr * s2)
            ez.append((dE(at(HEAD_R - 0.024), at(HEAD_R + HALO_R * Hm + 0.08)), dE(at(HEAD_R - 0.024), at(HEAD_R + 0.04)), I3(at(HEAD_R + HALO_R * Hm + 0.08)), I3(at(HEAD_R + 0.04))))
        d['edge_dE_vs_plain'], d['edge_dE_vs_halo'] = [e[0] for e in ez], [e[1] for e in ez]
        d['bg_plain'], d['bg_in_halo'] = ez[1][2], ez[1][3]
        if r.get('blob') and not SPRITE:
            a0 = Vector(r['anchor'])
            off = lambda m_: float(samp(a0 + RV * m_ * km, 3) @ LW)
            ref = (off(0.8) + off(-0.8)) / 2
            d['blob_ref_L'] = [round(off(0.8)), round(off(-0.8))]
            d['blob_dL'] = {m_: round(ref - off(m_), 1) for m_ in (0, 0.175, 0.35, 0.5)}
            d['blob_dL_depth'] = {m_: round(ref - float(samp(a0 + UPV * m_ * km, 1) @ LW), 1) for m_ in (-0.0875, -0.175, -0.25)}   # screen metres up
            d['surface_L'] = round(ref)
            # where the lower cone (1.3 m above the anchor + hover) would throw a sun shadow, against a point beside it
            t_ = (r['hover_m'] + 1.3) * km / SUN_DIR.z
            sh = a0 + Vector((0, 0, t_ * SUN_DIR.z)) - SUN_DIR * t_
            d['sun_shadow_spot_L'], d['beside_L'] = round(float(samp(sh, 2) @ LW)), round(float(samp(sh + RIGHT * 0.5 * km, 2) @ LW))
        info['pins'].append(d)
    if SPRITE:
        SJ = os.path.join(os.path.dirname(OUT), 'pin_sprites.json')
        J = json.load(open(SJ)) if os.path.exists(SJ) else {}
        COS = math.cos(EL)
        if SPRITE == 'blob':   # painted at page opacity: half-alpha footprint BLOB_W x BLOB_D, tint BLOB_RGB, centred
            hw, hh = math.ceil(0.92 * BLOB_W * PPM), math.ceil(0.92 * BLOB_D * PPM)
            X, Y = np.meshgrid((np.arange(2 * hw) + 0.5 - hw) / PPM, (np.arange(2 * hh) + 0.5 - hh) / PPM)
            t = np.clip((np.hypot(X / BLOB_W, Y / BLOB_D) - 0.1) / 0.8, 0, 1)
            al = BLOB_SPRITE_A * (1 - t * t * t * (t * (6 * t - 15) + 10))
            spr = np.dstack([np.ones_like(al)[..., None] * np.array(BLOB_RGB), al * 255])
            info.update(blob_peak_alpha=round(float(al.max()), 3))
            J['blob'] = dict(file=os.path.basename(OUT), size=[2 * hw, 2 * hh], pivot=[0.5, 0.5], px_per_m=round(PPM, 2), m_per_px=round(1 / PPM, 5),
                             peak_alpha=round(float(al.max()), 3), tint=list(BLOB_RGB), half_alpha_m=[BLOB_W, BLOB_D],
                             note='composite as-is at 100% under the pin, pivot on the anchor point (surface under the tip)')
        else:
            al = px[:, :, 3] > 128
            ys, xs = np.nonzero(al)
            y0b, y1b, hh = int(ys.min()), int(ys.max()) + 1, int(ys.max() + 1 - ys.min())
            wid = al.sum(1)
            info['pin_bbox_px'] = [int(xs.min()), y0b, int(xs.max()) + 1, y1b]
            info['pin_w_over_h'] = round((xs.max() + 1 - xs.min()) / hh, 3)
            info['width_at_25pct_over_head'] = round(float(wid[y1b - 1 - int(0.25 * hh)] / max(wid.max(), 1)), 3)
            # halo under the pin (display blend, as the page will do it), then crop: 0.08 of the pin height on each side
            Hm_, zc_ = _profile()[1:]
            s_ = hh / (Hm_ * 1.004)   # px per model unit (the squashed head shows about 0.4% taller than its outline)
            X, Y = np.meshgrid((np.arange(RES) + 0.5 - RES / 2) / s_, (y1b - np.arange(RES) - 0.5) / s_)
            dd = _sdf(X, Y, zc_)
            ha = HALO_A * np.where(dd > 0, _halo(dd, Hm_), 1.0)
            pa = px[:, :, 3] / 255
            oa = pa + ha * (1 - pa)
            rgb = (px[:, :, :3] * pa[..., None] + np.array(HALO_RGB) * (ha * (1 - pa))[..., None]) / oa[..., None]
            full = np.dstack([rgb, oa * 255])
            pad = int(round(0.08 * hh))
            hw = int(math.ceil(max(RES / 2 - xs.min(), xs.max() + 1 - RES / 2))) + pad
            x0, x1, y0, y1 = RES // 2 - hw, RES // 2 + hw, y0b - pad, y1b + pad
            assert x0 >= 0 and y0 >= 0 and y1 <= RES, 'sprite frame too small'
            spr = full[y0:y1, x0:x1]
            info.update(sprite_size=[x1 - x0, y1 - y0], pad_px=pad, pin_px=[int(xs.max() + 1 - xs.min()), hh], alpha_max=int(spr[..., 3].max()),
                        alpha_on_border_max=int(max(spr[0, :, 3].max(), spr[-1, :, 3].max(), spr[:, 0, 3].max(), spr[:, -1, 3].max())))
            J['pin'] = dict(files={t_: 'pin_sprite_%s.png' % t_ for t_ in DEFAULT_THEMES}, size=[x1 - x0, y1 - y0],
                            tip_pivot=[0.5, round((y1b - y0) / (y1 - y0), 4)], px_per_m=round(PPM, 2), m_per_px=round(1 / PPM, 5),
                            pin_height_px=hh, pin_height_m=PIN_H, padding_px=pad,
                            note='metres are world metres as the town camera shows them across the screen; a height of h m above a surface is h * %.4f m up the screen (elevation 35)' % COS)
        J['bob'] = dict(duration_s=2.4, easing='ease-in-out', loop='alternate', tip_height_m=[0.5, 0.7],
                        tip_above_blob_pivot_px=[round(0.5 * COS * PPM, 1), round(0.7 * COS * PPM, 1)],
                        blob_at_top=dict(scale=0.85, alpha_mult=0.7), phase='offset per pin (for example index * 0.37 of the period)')
        json.dump(J, open(SJ, 'w'), indent=1)
        o8 = bpy.data.images.new('sprite_out', spr.shape[1], spr.shape[0], alpha=True)
        o8.alpha_mode = 'STRAIGHT'
        o8.pixels.foreach_set((np.clip(spr[::-1], 0, 255) / 255).astype(np.float32).ravel())
        o8.filepath_raw, o8.file_format = OUT, 'PNG'
        o8.save()
    if adult:
        hp = [xy(Vector((adult.location.x, adult.location.y, GND + z))) for z in (0, TOWN_SCALE)]
        info['adult_px_tall'] = round(hp[0][1] - hp[1][1], 1)
    json.dump(info, open(OUT + '.json', 'w'), indent=1)
    print('WALLS', info['walls'])
    for p in info['pins']:
        print('PIN', {k_: v for k_, v in p.items() if k_ not in ('anchor_px', 'tip_px')})
    print('INFO', {k_: v for k_, v in info.items() if k_ not in ('pins', 'walls')})
