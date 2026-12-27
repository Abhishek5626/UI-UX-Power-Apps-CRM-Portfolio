# Road / pavement texture on a city overview: python street_measure.py <mask_src.png> <png> [<png>..]
# Masks come from <mask_src.png> by colour (same camera + geometry, so they hold for later renders), eroded 4 px so kerbs,
# gutters, marks and pavement edges stay out. hp = luma - gaussian(luma, sigma); reported std of hp inside each mask + mean L.
import sys
import numpy as np
from PIL import Image

luma = lambda a: 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def blur(a, s):
    r = int(3 * s)
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum()
    a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, 'valid'), 1, a)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, 'valid'), 0, a)


def erode(m, n):
    for _ in range(n):
        m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    return m


def masks(img):
    Lm, mx, mn = luma(img), img.max(2), img.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    road = (Lm > 85) & (Lm < 140) & (sat < 0.16) & (img[..., 2] >= img[..., 0])   # cool grey asphalt
    pave = (Lm > 165) & (Lm < 215) & (sat > 0.06) & (sat < 0.22) & (img[..., 0] > img[..., 2])   # warm pale flags
    return erode(road, 4), erode(pave, 4)


if __name__ == '__main__':
    src = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
    road, pave = masks(src)
    # a mask must be the big connected surface, not stray pixels on buildings: keep only 24 px tiles that are >= 90 % in the mask
    def tiles(m, t=24):
        out = np.zeros_like(m)
        for y in range(0, m.shape[0] - t + 1, t):
            for x in range(0, m.shape[1] - t + 1, t):
                if m[y:y + t, x:x + t].mean() >= 0.9:
                    out[y:y + t, x:x + t] = m[y:y + t, x:x + t]
        return out
    road, pave = tiles(road), tiles(pave)
    import json, os
    mp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'city_blends', 'street_map.npy')
    if os.path.exists(mp):   # geometric bands from the street map (city.py writes it): pavement 0.52 m off the kerb line and
        # 0.28 m off the building side, road 0.3 m off the kerb line; ortho camera = affine metres <-> px from the json land corners
        sm, land = np.load(mp), json.load(open(sys.argv[1] + '.json'))['land']
        BX0, BX1, BY0, COAST = -170.0, 120.0, -100.0, 66.0
        P = np.array(land[:2] + land[3:4], float)                           # px of (BX0,BY0), (BX1,BY0), (BX0,COAST)
        A = np.array([[P[1, 0] - P[0, 0], P[2, 0] - P[0, 0]], [P[1, 1] - P[0, 1], P[2, 1] - P[0, 1]]])
        vv, uu = np.mgrid[0:src.shape[0], 0:src.shape[1]]
        st = np.linalg.solve(A, np.stack([uu.ravel() - P[0, 0], vv.ravel() - P[0, 1]]))
        X, Y = BX0 + st[0] * (BX1 - BX0), BY0 + st[1] * (COAST - BY0)
        i = np.clip(((X - BX0) / 0.1).astype(int), 0, sm.shape[1] - 1); j = np.clip(((Y - BY0) / 0.1).astype(int), 0, sm.shape[0] - 1)
        d_isl, d_inn = sm[j, i, 0].reshape(src.shape[:2]), sm[j, i, 1].reshape(src.shape[:2])
        road &= d_isl < -0.3
        pave &= (d_isl > 0.52) & (d_inn < -0.28) & (Y.reshape(src.shape[:2]) < COAST)
    print('mask px road %d pave %d' % (road.sum(), pave.sum()))
    for f in sys.argv[2:]:
        Lm = luma(np.asarray(Image.open(f).convert('RGB')).astype(float))
        for s in (1.5, 3.0):
            hp = Lm - blur(Lm, s)
            print('%s sigma %.1f | road hp std %.2f mean L %.1f | pave hp std %.2f mean L %.1f' % (
                f, s, hp[road].std(), Lm[road].mean(), hp[pave].std(), Lm[pave].mean()))
        # repetition check: hp std per 120 px region of the road mask (a tiled pattern gives near-equal values everywhere)
        hp = Lm - blur(Lm, 3.0)
        reg = [hp[y:y + 120, x:x + 120][road[y:y + 120, x:x + 120]].std() for y in range(0, Lm.shape[0], 120) for x in range(0, Lm.shape[1], 120)
               if road[y:y + 120, x:x + 120].sum() > 2000]
        print('  road region hp std p10 %.2f p50 %.2f p90 %.2f (n=%d)' % (*np.percentile(reg, (10, 50, 90)), len(reg)))
