# Measure a city.py render with its <png>.json (place probes, overview pins). python city_measure.py <png> [<png>..]
# L = Rec.601 luma, sat = HSV saturation (the units of the QUEUE / LESSONS targets).
import sys, json, colorsys
import numpy as np
from PIL import Image


def stats(img, pts, r=1):
    a = np.array([img[int(y) - r:int(y) + r + 1, int(x) - r:int(x) + r + 1].reshape(-1, 3).mean(0) for x, y in pts
                  if r <= x < img.shape[1] - r and r <= y < img.shape[0] - r])
    return a


def desc(a):
    if not len(a):
        return 'n=0'
    m = np.median(a, 0)
    L = 0.299 * m[0] + 0.587 * m[1] + 0.114 * m[2]
    h, s, v = colorsys.rgb_to_hsv(*(m / 255))
    return 'n=%d median (%d,%d,%d) L %.0f sat %.2f hue %.0f' % (len(a), *m, L, s, h * 360)


luma = lambda a: 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
for f in sys.argv[1:]:
    img = np.asarray(Image.open(f).convert('RGB')).astype(float)
    d = json.load(open(f + '.json'))
    print('==', f, img.shape[1], 'x', img.shape[0], '| px/m %.1f | border misses %d' % (d['px_per_m'], len(d['misses'])))
    P = d.get('place')
    if P:
        for k in ('blossom', 'lawn_lit', 'lawn_shade', 'pool', 'pool_surround', 'lamp'):
            print('  %-13s %s' % (k, desc(stats(img, P[k]))))
        pool, sur, lamp = (np.median(stats(img, P[k]), 0) for k in ('pool', 'pool_surround', 'lamp'))
        hue = lambda m: colorsys.rgb_to_hsv(*(m / 255))[0] * 360
        print('  pool - surround L %+.1f | pool hue %.0f vs lamp hue %.0f (pool must not be redder = lower)' % (luma(pool) - luma(sur), hue(pool), hue(lamp)))
        by = {}
        for side, gname, pi, po in P['seam']:
            a, b = stats(img, [pi], 1), stats(img, [po], 1)
            if len(a) and len(b):
                by.setdefault((side, gname), []).append(abs(luma(a[0]) - luma(b[0])))
        for (side, g), v in sorted(by.items()):
            print('  seam %s %-26s n=%3d  |dL| median %.1f  p90 %.1f' % (side, g, len(v), np.median(v), np.percentile(v, 90)))
        print('  leftover plate/plinth/backdrop objects: %s' % P['leftover_plate'])
        print('  plot top %.4f m, block ground %.4f m (step %.1f mm) | root pure translation %s' % (
            P['plot_z_m'], P['block_top_m'], (P['plot_z_m'] - P['block_top_m']) * 1000, P['root_matrix_pure_translation']))
        b = P['building_px_box']
        print('  building box px w %.0f h %.0f (w/h %.3f) | over 3 cm gaps: %s' % (b[2] - b[0], b[3] - b[1], (b[2] - b[0]) / (b[3] - b[1]), P['floating_over_3cm']))
    for p in d.get('pins', []):
        x0, y0, x1, y1 = (int(round(v)) for v in p['box'])
        crop = img[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1]
        body = (crop.min(2) > 215) & (crop[..., 2] - crop[..., 0] >= 3)   # the pin's cool white body (plots and paving are warm)
        rows = np.where(body.any(1))[0]
        print('  pin %s scale x%.2f geom h %.1f px w %.1f | clearance %.1f px | white-body rows in image %d' % (
            p['pin'], p['scale_x'], p['h_px'], p['w_px'], p['clear_px'], np.ptp(rows) + 1 if len(rows) else 0))
