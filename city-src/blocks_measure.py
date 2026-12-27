# Step 5 measure: luma texture inside 5 block interiors of an overview render (same camera as the s5 json).
# python blocks_measure.py <overview json with 'land'> <png> [<png>..]   (block geometry copied from city.py islands)
import sys, json
import numpy as np
from PIL import Image
import layout_plan as L
from city_measure import tile_std, poly_mask, luma

BX0, BX1, BY0, COAST = -170.0, 120.0, -100.0, L.COAST_Y
XS = [s for s in L.STREETS if s[1] == 'x']; YS = [s for s in L.STREETS if s[1] == 'y']
MAIN_S = next(s for s in XS if s[0] == 'Main Street'); MAIN_S = MAIN_S[2] - MAIN_S[5] / 2
ys_span = lambda s: (BY0 if s[3] <= -70 else s[3], MAIN_S if s[0] == 'Centre Avenue' else s[4])
xs = sorted(XS, key=lambda s: s[2])
edges = [(BY0, None)] + [e for s in xs for e in ((s[2] - s[5] / 2, s), (s[2] + s[5] / 2, s))] + [(COAST, None)]
inners = []
for k in range(0, len(edges), 2):
    y0, y1, ss, sn = edges[k][0], edges[k + 1][0], edges[k][1], edges[k + 1][1]
    cut = sorted((s for s in YS if ys_span(s)[0] < (y0 + y1) / 2 < ys_span(s)[1]), key=lambda s: s[2])
    xe = [(BX0, None)] + [e for s in cut for e in ((s[2] - s[5] / 2, s), (s[2] + s[5] / 2, s))] + [(BX1, None)]
    for j in range(0, len(xe), 2):
        st = [ss, xe[j + 1][1], sn, xe[j][1]]
        pw = [t[6] if t else 0.0 for t in st]
        inners.append((xe[j][0] + pw[3], y0 + pw[0], xe[j + 1][0] - pw[1], y1 - pw[2]))
assert len(inners) == 15
d = json.load(open(sys.argv[1]))
P = np.array(d['land'], float); W0 = d['size'][0]
px = lambda x, y: P[0] + (x - BX0) / (BX1 - BX0) * (P[1] - P[0]) + (y - BY0) / (COAST - BY0) * (P[3] - P[0])
smp = []
for a0, b0, a1, b1 in inners:
    r = (a0 + (a1 - a0) / 4, b0 + (b1 - b0) / 4, a1 - (a1 - a0) / 4, b1 - (b1 - b0) / 4)
    if any(r[0] < z[2] and z[0] < r[2] and r[1] < z[3] and z[1] < r[3] for z in (L.PARK, L.SQUARE)):
        continue
    poly = [px(x, y) for x, y in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))]
    m = poly_mask((d['size'][1], W0), poly)
    if m.sum() > 20000:
        smp.append((m.sum(), (round(a0), round(b0)), poly))
smp = sorted(smp, key=lambda t: -t[0])[:5]
for f in sys.argv[2:]:
    img = np.asarray(Image.open(f).convert('RGB')).astype(float)
    k, t = img.shape[1] / W0, max(8, round(img.shape[1] / 133))
    print('==', f)
    for n, c, poly in smp:
        ts = tile_std(luma(img), poly_mask(img.shape, [(u * k, v * k) for u, v in poly]), t)
        print('  block at %-12s tiles %3d | tile std median %.1f | flat (<3) %.0f%%' % (c, len(ts), np.median(ts), 100 * (ts < 3).mean()))
