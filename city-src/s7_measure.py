# s7 checks on city.py renders. python s7_measure.py street <png> [..] | place <png> [--names]
#  street: asphalt grain bands in the street close-up road mask: fine (< 2 px), blotch (4-12 px band-pass), drift (> 12 px).
#  place: pixel gaps between named object groups from the <png>.json first-hit grid (2 px step), kerb distance, glow/pool stats.
import sys, json, colorsys
import numpy as np
from PIL import Image
from street_measure import blur, erode, masks, luma

GROUPS = {   # place key (from json grid object names) -> group: object base-name prefixes
    'travel': {'globe': ('sglobe',), 'shutter': ('shutter',), 'finger': ('finger_', 'coral_arrow'), 'bench': ('bench_',)},
}


def street(f):
    img = np.asarray(Image.open(f).convert('RGB')).astype(float)
    road, _ = masks(img)
    Lm = luma(img)
    b1, b4, b12 = blur(Lm, 1.0), blur(Lm, 4.0), blur(Lm, 12.0)
    m = erode(road, 8)
    print('%s road px %d | fine std %.2f | blotch(1-4 px band) std %.2f | mid(4-12) std %.2f | mean L %.1f' % (
        f, m.sum(), (Lm - b1)[m].std(), (b1 - b4)[m].std(), (b4 - b12)[m].std(), Lm[m].mean()))


def grid_groups(d):
    g = d['place'].get('grid', [])
    return g


def place(f, names=False):
    img = np.asarray(Image.open(f).convert('RGB')).astype(float)
    d = json.load(open(f + '.json'))
    g = d['place'].get('grid', [])
    k = img.shape[1] / d['size'][0]
    from collections import defaultdict
    by = defaultdict(list)
    for x, y, o, m in g:
        by[o].append((x * k, y * k))
    if names:
        for o, pts in sorted(by.items(), key=lambda t: -len(t[1]))[:60]:
            a = np.array(pts)
            print('  %-22s n %5d  centre (%4.0f,%4.0f) box x %4.0f-%4.0f y %4.0f-%4.0f' % (o, len(a), *a.mean(0), a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()))
    return img, d, by


def gap(by, a, b):
    A = np.array([p for o, v in by.items() if o.startswith(a) for p in v])
    B = np.array([p for o, v in by.items() if o.startswith(b) for p in v])
    if not len(A) or not len(B):
        return None
    dd = np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)) if len(A) * len(B) < 4e7 else None
    return round(float(dd.min()), 1)


if __name__ == '__main__' and sys.argv[1] != 'report':
    mode, files = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith('--')]
    for f in files:
        if mode == 'street':
            street(f)
        else:
            place(f, '--names' in sys.argv)


def mind(A, B):
    """Min distance (px) between two point sets, chunked (no scipy here)."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    if not len(A) or not len(B):
        return None
    best = 1e9
    for i in range(0, len(A), 2000):
        a = A[i:i + 2000]
        best = min(best, float(np.sqrt(((a[:, None, :] - B[None, :, :]) ** 2).sum(-1)).min()))
    return round(best, 1)


def report(f, key):
    img = np.asarray(Image.open(f).convert('RGB')).astype(float)
    d = json.load(open(f + '.json'))
    P = d['place']
    pts = P.get('pts', {})
    kerb = pts.get('kerb', [])
    print('%s n %s | min prop->kerb px %s' % (f, {k: len(v) for k, v in pts.items()}, mind(pts.get('props', []) + sum((pts.get(g, []) for g in ('tree_ring', 'tree_soil')), []), kerb) if kerb else 'no kerb in 14 m'))
    if key == 'travel':
        for a, b in (('sglobe', 'shutter'), ('sglobe', 'finger_'), ('sglobe', 'bench_')):
            print('  gap %s-%s px %s' % (a, b, mind(pts.get(a, []), pts.get(b, []))))
        g = [img[int(y), int(x)] for x, y in pts.get('glow', []) if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]]
        if g:
            print('  win_glow_travel n %d median L %.0f' % (len(g), np.median(luma(np.array(g)))))
    if key == 'say_hello':
        for a in ('tree_ring', 'tree_soil'):
            print('  %s -> kerb px %s' % (a, mind(pts.get(a, []), kerb) if kerb else '-'))
    if 'pool' in P:
        from city_measure import stats, desc
        pool, sur = stats(img, P['pool']), stats(img, P['pool_surround'])
        print('  pool %s | surround %s | pool-surround L %+.1f' % (desc(pool), desc(sur), luma(np.median(pool, 0)) - luma(np.median(sur, 0))))


if __name__ == '__main__' and sys.argv[1] == 'report':
    for f, k in zip(sys.argv[2::2], sys.argv[3::2]):
        report(f, k)
