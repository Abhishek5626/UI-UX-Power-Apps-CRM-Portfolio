# City mode for the diorama scripts (studio, travel, work, hello, shop, mcd, nike).
#   blender -b -P diorama_x.py -- --city <abs out.blend>
# The script builds exactly as for its audit render, then finish() (called just before its self-check) turns the scene into a
# place for city.py: drops the plate, plinth and backdrop floor, the rig lights (both suns + shade fill), the world and the
# camera; lays a flush plot (top at z 0) in the shared street colour; adds a coral pin for brand stores; parents everything
# under one empty named after the place at the origin, in a collection of the same name; saves the .blend and quits.
# The door/deck spill AREA lights, lamps, pools and interior lights are the place's own and stay.
# Without --city nothing here runs: the audit render is unchanged.
import sys, os, math
import bpy
from mathutils import Vector

CITY = None
if '--city' in sys.argv:
    _i = sys.argv.index('--city')
    CITY = sys.argv[_i + 1]
    assert os.path.isabs(CITY) and CITY.endswith('.blend'), 'usage: -- --city <absolute out.blend>'
    del sys.argv[_i:_i + 2]
    if sys.argv[-1] == '--':   # the scripts want <out.png> [samples]: samples 0 never renders; size stays 1200 (audit px)
        sys.argv += [os.path.splitext(CITY)[0] + '.png', '0']

PLOT_HALF = 1.1        # the plate's footprint (2.2 units square)
PIN_CLEAR_PX = 50      # brand pins: tip at least this far over the roofline at the 1200 px audit camera (user places' rule)
PIN_RES = 1200


def theme(t):
    """The pin theme a script asked for, or coral in city mode (27 Dec: one coral pin on every place)."""
    return 'coral' if CITY else t


def _px(sc, cam, p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(sc, cam, Vector(p))
    return v.x * PIN_RES, (1 - v.y) * PIN_RES


def pin_clearance(sc, cam):
    """Rows (px at 1200) between the pin's lowest point and the highest non-pin geometry in the pin's screen columns."""
    dg = bpy.context.evaluated_depsgraph_get()
    pins = [o for o in sc.objects if o.get('pin_part') and o.type == 'MESH' and not o.name.startswith('pin.halo')]
    pp = [_px(sc, cam, o.matrix_world @ v.co) for o in pins for v in o.evaluated_get(dg).data.vertices]
    u0, u1, tip = min(p[0] for p in pp), max(p[0] for p in pp), max(p[1] for p in pp)
    roof = PIN_RES
    for o in sc.objects:
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.get('pin_part') or o.hide_render or o.name in ('floor', 'plate', 'plinth'):
            continue
        bb = [_px(sc, cam, o.matrix_world @ Vector(c)) for c in o.bound_box]
        if max(b[0] for b in bb) < u0 or min(b[0] for b in bb) > u1 or min(b[1] for b in bb) >= roof:
            continue
        me = o.evaluated_get(dg).to_mesh()
        for v in me.vertices:
            x, y = _px(sc, cam, o.matrix_world @ v.co)
            if u0 <= x <= u1 and y < roof:
                roof = y
        o.evaluated_get(dg).to_mesh_clear()
    return roof - tip


def _brand_pin(sc, cam, xy):
    """Coral pin over a brand store's roof centre: same build as Travel / My Work / Say Hello (hover 0.75, no blob, warm halo)."""
    from pin import make_pin, link_pins
    from trees import lin
    root = make_pin((xy[0], xy[1], 0.0), 'coral', hover=0.75, blob=False)
    for n in bpy.data.objects[root['halo']].data.materials[0].node_tree.nodes:   # Travel r2: warm, faint halo
        if n.type == 'EMISSION':
            n.inputs['Color'].default_value = lin('#78543C')
        if n.type == 'MATH':
            n.inputs[1].default_value = 0.36 * 0.09 / 0.12
    link_pins(sc)
    anchor = bpy.data.objects[root['anchor_ob']]
    pz = _px(sc, cam, (0, 0, 0))[1] - _px(sc, cam, (0, 0, 1))[1]   # px per unit of height
    for _ in range(3):   # lift to the clearance (+2 px), measured on the real geometry
        bpy.context.view_layer.update()
        dz = (PIN_CLEAR_PX + 2 - pin_clearance(sc, cam)) / pz
        root.location.z += dz
        anchor.location.z += dz
    bpy.context.view_layer.update()


def finish(sc, name, pin_xy=None):
    if not CITY:
        return
    cam = sc.camera
    if pin_xy:
        _brand_pin(sc, cam, pin_xy)
    bpy.context.view_layer.update()
    clear = pin_clearance(sc, cam)
    themes = sorted({o['theme'] for o in sc.objects if 'theme' in o and o.get('halo')})
    gone = [o for o in sc.objects if o.name in ('plate', 'plinth', 'floor') or o.type == 'CAMERA'
            or (o.type == 'LIGHT' and (o.data.type == 'SUN' or o.name.startswith('shade_fill')))]
    gone_names = sorted(o.name for o in gone)
    for o in gone:
        bpy.data.objects.remove(o, do_unlink=True)
    if sc.world:
        bpy.data.worlds.remove(sc.world)
    from trees import mat, shades
    m = mat('plot_street', rand=shades('#C1C1C0', 0.03), rough=0.8, bump=0.4, bscale=140, drift=0.06, dscale=9, fine=0.12,
            pores=0.3, pscale=40, bevel=0.004)   # Travel r5 paving recipe: renders the shared street colour (228,215,203)
    me = bpy.data.meshes.new('plot')
    h = PLOT_HALF
    me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    plot = bpy.data.objects.new('plot', me)
    sc.collection.objects.link(plot)
    col = bpy.data.collections.new(name)
    sc.collection.children.link(col)
    root = bpy.data.objects.new(name, None)
    col.objects.link(root)
    for o in list(sc.collection.objects):
        col.objects.link(o)
        sc.collection.objects.unlink(o)
    for o in col.objects:
        if o.parent is None and o is not root:
            o.parent = root   # root sits at the origin with no rotation or scale: world transforms are unchanged
    bpy.ops.wm.save_as_mainfile(filepath=CITY)
    print('CITY %s saved %s | removed %d (%s) | pins %s | pin clearance %.0f px at 1200 | objects %d' % (
        name, CITY, len(gone_names), ', '.join(gone_names), themes, clear, len(col.objects)))
    sys.exit(0)
