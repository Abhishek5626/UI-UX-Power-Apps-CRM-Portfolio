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
POLY = None   # --poly <overview json>: take block / land polygons from another render of the same camera (older renders lack them)
if __name__ == '__main__' and '--poly' in sys.argv:
    i = sys.argv.index('--poly'); POLY = json.load(open(sys.argv[i + 1])); del sys.argv[i:i + 2]


def tile_std(Lm, mask, t):
    """Luma std of every t x t tile fully inside mask (local texture at a fixed fraction of the frame width)."""
    out = []
    for y in range(0, Lm.shape[0] - t + 1, t):
        for x in range(0, Lm.shape[1] - t + 1, t):
            if mask[y:y + t, x:x + t].all():
                out.append(Lm[y:y + t, x:x + t].std())
    return np.array(out)


def poly_mask(shape, poly):
    from PIL import ImageDraw
    m = Image.new('L', (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in poly], fill=1)
    return np.asarray(m).astype(bool)


def ground_texture(img, d):
    src = d if 'blocks' in d else POLY
    if not src or 'blocks' not in src:
        return
    k = img.shape[1] / src['size'][0]
    Lm, t = luma(img), max(8, round(img.shape[1] / 133))   # 12 px tiles at 1600 wide
    for c, pl in src['blocks']:
        ts = tile_std(Lm, poly_mask(img.shape, [(u * k, v * k) for u, v in pl]), t)
        print('  block %-12s tiles %3d | tile luma std median %.1f p25 %.1f p75 %.1f | flat (<3) %.0f%%' % (
            c, len(ts), np.median(ts), np.percentile(ts, 25), np.percentile(ts, 75), 100 * (ts < 3).mean()))
    ts = tile_std(Lm, np.ones(img.shape[:2], bool), t)
    tl = tile_std(Lm, poly_mask(img.shape, [(u * k, v * k) for u, v in src['land']]), t)
    print('  flat tiles (std < 3): whole frame %.0f%% | land only %.0f%% (n=%d) | land tile std median %.1f' % (
        100 * (ts < 3).mean(), 100 * (tl < 3).mean(), len(tl), np.median(tl)))


for f in (sys.argv[1:] if __name__ == '__main__' else []):
    img = np.asarray(Image.open(f).convert('RGB')).astype(float)
    d = json.load(open(f + '.json'))
    print('==', f, img.shape[1], 'x', img.shape[0], '| px/m %.1f | border misses %d' % (d['px_per_m'], len(d['misses'])))
    ground_texture(img, d)
    P = d.get('place')
    if P:
        if 'blossom' in P:
            for k in ('blossom', 'lawn_lit', 'lawn_shade', 'pool', 'pool_surround', 'lamp'):
                print('  %-13s %s' % (k, desc(stats(img, P[k]))))
            pool, sur, lamp = (np.median(stats(img, P[k]), 0) for k in ('pool', 'pool_surround', 'lamp'))
            hue = lambda m: colorsys.rgb_to_hsv(*(m / 255))[0] * 360
            print('  pool - surround L %+.1f | pool hue %.0f vs lamp hue %.0f (pool must not be redder = lower)' % (luma(pool) - luma(sur), hue(pool), hue(lamp)))
        for k in sorted(k for k in P if k.startswith('mat_')):
            print('  %-26s %s' % (k[4:], desc(stats(img, P[k]))))
        by = {}
        for side, gname, pi, pe, po in P.get('seam3', []):   # plot -> edging -> city ground
            a, e, b = stats(img, [pi], 1), stats(img, [pe], 1), stats(img, [po], 1)
            if len(a) and len(e) and len(b):
                by.setdefault((side, gname), []).append((luma(a[0]), luma(e[0]), luma(b[0])))
        for (side, g), v in sorted(by.items()):
            v = np.array(v)
            print('  seam %s %-24s n=%3d  L plot %.0f edging %.0f ground %.0f | |plot-edging| med %.1f p90 %.1f | |edging-ground| med %.1f p90 %.1f' % (
                side, g, len(v), *np.median(v, 0), np.median(abs(v[:, 0] - v[:, 1])), np.percentile(abs(v[:, 0] - v[:, 1]), 90),
                np.median(abs(v[:, 1] - v[:, 2])), np.percentile(abs(v[:, 1] - v[:, 2]), 90)))
        allp = [pe for side, g, pi, pe, po in P.get('seam3', [])]
        if allp:
            print('  edging all sides %s' % desc(stats(img, allp, 1)))
        r = P.get('edging_ring')
        if r:
            print('  edging ring down-rays: edging %d, place on top %d, GAPS %d %s | coplanar place geometry (mm) %s' % (
                r['edging'], r['place_on_top'], len(r['gap']), r['gap'][:6], P.get('coplanar_with_edging_mm')))
        if 'pin' in P:
            x0, y0, x1, y1 = (int(round(v)) for v in P['pin']['box'])
            crop = img[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1]
            print('  close-up pin %s h %d px, clearance %.0f px (roofline set by %s), coral px %d' % (P['pin']['theme'], y1 - y0, P['pin']['clear_px'], P['pin'].get('roof_ob'),
                  int(((crop[..., 0] > 180) & (crop[..., 0] - crop[..., 2] > 50)).sum())))
        if 'tree_cover' in P:
            print('  tree cover (camera rays on the side glass): %s  (target each <= 0.10)' % P['tree_cover'])
        if P.get('lamp_box'):
            x0, y0, x1, y1 = P['lamp_box']
            lb = np.array([img[y, x] for x, y, o, m in P.get('grid', []) if m == 'clay_front' and x0 <= x <= x1 and y0 <= y <= y1])
            print('  lamp brick (clay_front in the wash box) %s  (target L <= 205)' % desc(lb))
        if P.get('grid'):   # s4 building mask: first-hit grid minus people, trees, plot, pins, planters
            NOT_B = ('plot', 'pin', 'tree', 'person', 'bagman', 'dad', 'kid', 'walkA', 'in_browse', 'bench', 'shopbag', 'planter', 'core',
                     'leaves', 'step', 'riser', 'landing', 'easel', 'canvas', 'paint', 'art_disc', 'stackbox', 'box', 'board', 'cutter')
            G = [(x, y, o, m) for x, y, o, m in P['grid'] if not o.startswith(NOT_B) and o not in ('C', 'D')]
            Lg = np.array([luma(img[y, x]) for x, y, o, m in G])
            print('  building mask n=%d luma p1 %.1f p5 %.1f median %.0f' % (len(G), np.percentile(Lg, 1), np.percentile(Lg, 5), np.median(Lg)))
            from collections import Counter
            dk = Counter('%s|%s' % (o, m) for (x, y, o, m), l in zip(G, Lg) if l < 21)
            print('  pixels L<21 by object|material: %s' % dk.most_common(6))
            for mm in ('roof_fascia', 'roof_zinc', 'swoosh_side', 'charcoal_shade', 'shoebox_dark', 'band_green', 'green_panel', 'roof_rim'):
                a = np.array([img[y, x] for x, y, o, m in P['grid'] if m == mm])
                if len(a):
                    print('  grid %-18s %s | L p10 %.0f' % (mm, desc(a), np.percentile(luma(a), 10)))
            sw = [img[y, x] for x, y, o, m in P['grid'] if m == 'swoosh_side']
            if sw:
                hs = [colorsys.rgb_to_hsv(*(c / 255)) for c in sw]
                print('  swoosh_side grid n=%d green px (hue 70-170, sat>.2) %d | %s' % (len(sw), sum(70 <= h * 360 <= 170 and s_ > 0.2 for h, s_, v in hs), desc(np.array(sw))))
        print('  leftover plate/plinth/backdrop objects: %s' % P['leftover_plate'])
        print('  plot top %.4f m, block ground %.4f m (step %.1f mm) | root pure translation %s' % (
            P['plot_z_m'], P['block_top_m'], (P['plot_z_m'] - P['block_top_m']) * 1000, P['root_matrix_pure_translation']))
        b = P.get('building_px_box', (0, 0, 1, 1))
        print('  building box px w %.0f h %.0f (w/h %.3f) | over 3 cm gaps: %s' % (b[2] - b[0], b[3] - b[1], (b[2] - b[0]) / (b[3] - b[1]), P['floating_over_3cm']))
    for p in d.get('pins', []):
        x0, y0, x1, y1 = (int(round(v)) for v in p['box'])
        crop = img[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1]
        body = (crop.min(2) > 215) & (crop[..., 2] - crop[..., 0] >= 3)   # the pin's cool white body (plots and paving are warm)
        rows = np.where(body.any(1))[0]
        print('  pin %s scale x%.2f geom h %.1f px w %.1f | clearance %.1f px | white-body rows in image %d' % (
            p['pin'], p['scale_x'], p['h_px'], p['w_px'], p['clear_px'], np.ptp(rows) + 1 if len(rows) else 0))
