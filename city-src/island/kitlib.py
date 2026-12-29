# Kit pieces for island.py: import a CC0 kit glb once, bake its texture-atlas colour per face into a flat-colour 'alb' corner attribute
# (same contract as write_albedo), then place linked copies on the 1 m kit grid. Data only: models are imported, nothing from kits/ runs.
import bpy, os, math
import numpy as np
from mathutils import Matrix
KITS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kits')
_CACHE = {}
FT = 'kenney-fantasy-town-kit/x/Models/GLB format/'
NK = 'kenney-nature-kit/x/Models/GLTF format/'


def _lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _hex(c):   # linear rgb -> '#rrggbb' (sRGB)
    s = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.clip(c, 0, 1), 1 / 2.4) - 0.055)
    return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in s[:3])


def load(rel):
    """-> mesh datablock (kit metres, Blender axes) with an 'alb' FLOAT_COLOR corner attribute (linear)."""
    if rel in _CACHE:
        return _CACHE[rel]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(KITS, rel))
    new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == 'MESH']
    datas = []
    for o in ms:
        me = o.data.copy(); me.transform(o.matrix_world); datas.append((me, o.material_slots))
    import bmesh
    bm = bmesh.new(); cols = []
    for me, slots in datas:
        uv = me.uv_layers.active
        pix = {}
        for i, m in enumerate(me.materials):
            img = next((n.image for n in (m.node_tree.nodes if m and m.node_tree else []) if n.type == 'TEX_IMAGE' and n.image), None)
            if img is not None:
                a = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], img.channels); pix[i] = (a, img.colorspace_settings.name)
            else:
                bc = m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value if m and m.node_tree and 'Principled BSDF' in m.node_tree.nodes else (0.8, 0.8, 0.8, 1)
                pix[i] = (np.array(bc[:3], np.float32), 'lin')
        for p in me.polygons:
            src, cs = pix.get(p.material_index, (np.array([0.8] * 3, np.float32), 'lin'))
            if src.ndim == 1:
                c = src
            else:
                u = sum(uv.data[li].uv[0] for li in p.loop_indices) / p.loop_total; v = sum(uv.data[li].uv[1] for li in p.loop_indices) / p.loop_total
                h, w_ = src.shape[:2]; c = src[min(h - 1, max(0, int(v * h))), min(w_ - 1, max(0, int(u % 1.0 * w_)))][:3]
                c = _lin(np.array(c, np.float32))   # byte PNG pixels come back sRGB-encoded: linearise like hexc()
            cols.append(np.array(c, np.float32))
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    for o in new:
        bpy.data.objects.remove(o)
    out = bpy.data.meshes.new('kit_' + os.path.basename(rel)); bm.to_mesh(out); bm.free()
    cols = np.array(cols, np.float32).reshape(-1, 3)
    lt = np.empty(len(out.polygons), np.int32); out.polygons.foreach_get('loop_total', lt)
    corner = np.ones((len(out.loops), 4), np.float32); corner[:, :3] = np.repeat(cols, lt, axis=0)
    a = out.color_attributes.new('alb', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', corner.ravel())
    out.materials.clear()
    lo = np.array([min(v.co[i] for v in out.vertices) for i in range(3)]); hi = np.array([max(v.co[i] for v in out.vertices) for i in range(3)])
    uniq = {}
    for c, n in zip(*np.unique(np.round(cols, 3), axis=0, return_counts=True)):
        uniq[_hex(c)] = int(n)
    print('KIT', os.path.basename(rel), 'faces', len(out.polygons), 'bbox', np.round(lo, 2).tolist(), np.round(hi, 2).tolist(), 'colours', uniq, flush=True)
    out['lo'] = lo.tolist(); out['hi'] = hi.tolist()
    _CACHE[rel] = out
    return out


def place(rel, x, y, z, rz=0.0, s=1.0, sz=None, recol=None, name='kit'):
    """Copy of a kit piece at (x, y, z), rotated rz about z, scaled s (sz: separate z scale). recol: {'#src': '#dst'} nearest-colour swaps (tolerance 0.06 linear)."""
    me = load(rel).copy()
    me.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((s, s, sz or s, 1)))
    if recol:   # each corner joins its nearest source family (sRGB distance < 0.22) and takes the target hue, keeping the kit's shading ratio
        a = me.color_attributes['alb']; buf = np.empty(len(me.loops) * 4, np.float32); a.data.foreach_get('color', buf); buf = buf.reshape(-1, 4)
        h2l = lambda h: _lin(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32))
        src = np.array([h2l(k) for k in recol]); dst = np.array([h2l(v) for v in recol.values()])
        enc = lambda c: np.power(np.clip(c, 0, 1), 1 / 2.2)
        d = np.linalg.norm(enc(buf[:, None, :3]) - enc(src[None]), axis=2); k = d.argmin(1); ok = d[np.arange(len(k)), k] < 0.22
        lum = lambda c: c @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        ratio = np.clip(lum(buf[:, :3]) / np.maximum(lum(src[k]), 1e-4), 0.6, 1.4)
        buf[ok, :3] = np.clip(dst[k[ok]] * ratio[ok, None], 0, 1)
        a.data.foreach_set('color', buf.ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o['kit'] = 1
    return o


# kit colour families (true sRGB of the Kenney colormap swatches)
TEAL, RED, WOOD, WOOD_DK, STONE_K, LEAF_K = '#52B39A', '#D84E5B', '#C4805E', '#8D5541', '#7D829C', '#48AD7F'


def ring(rel_edge, rel_corner, cx, cy, n, m, z, t, sz=None, recol=None, edge_out=math.pi, corner_out=-0.75 * math.pi, pick=None):
    """Kit pieces on the outer ring of an n x m tile grid (tile t m) centred at (cx, cy). edge_out / corner_out = the piece's own outward
    direction in its local frame (Kenney roofs overhang -x / (-x,-y); walls sit on +x). pick(i, j, side) may swap the edge piece."""
    out = []
    x0, y0 = cx - (n - 1) * t / 2, cy - (m - 1) * t / 2
    for i in range(n):
        for j in range(m):
            sx = -1 if i == 0 else 1 if i == n - 1 else 0; sy = -1 if j == 0 else 1 if j == m - 1 else 0
            if not (sx or sy):
                continue
            x, y = x0 + i * t, y0 + j * t
            if sx and sy and rel_corner:
                out.append(place(rel_corner, x, y, z, math.atan2(sy, sx) - corner_out, t, sz, recol))
                continue
            for a in ([math.atan2(0, sx)] if sx else []) + ([math.atan2(sy, 0)] if sy else []):
                if sx and sy and not rel_corner or not (sx and sy):
                    rel = pick(i, j, a) if pick else rel_edge
                    out.append(place(rel, x, y, z, a - edge_out, t, sz, recol))
    return out
