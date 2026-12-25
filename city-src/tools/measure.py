# measure a diorama render: python m.py <png>  (reads <png>.json sample points)
import sys, json, colorsys
import numpy as np
from PIL import Image, ImageFilter
f = sys.argv[1]
im = Image.open(f).convert('RGB'); W = im.size[0]; s = W / 1200
A = np.asarray(im).astype(float)
P = json.load(open(f + '.json'))
def patch(k, r=9):
    x, y = P[k]; r = max(2, int(r * s))
    return A[max(0,y - r):y + r + 1, max(0,x - r):x + r + 1].reshape(-1, 3)
def stat(k, r=9):
    m = np.median(patch(k, r), 0)
    h, sv, v = colorsys.rgb_to_hsv(*(m / 255))
    return m @ [.299, .587, .114], sv * 100, h * 360, m
R = {}
for k in P:
    if k.startswith('pen'): continue
    L, S, H, m = stat(k); R[k] = (L, S, H)
    print('%-14s L%5.1f S%5.1f H%5.0f  #%02X%02X%02X' % ((k, L, S, H) + tuple(int(c) for c in m)))
g = lambda k: R[k][0]
fl = (g('floor_lit') + g('floor_right')) / 2
print('lit/shade wall %.2f | win_side/shade %.2f win_front/shade %.2f | shadow/floor %.2f %.2f | contact %.2f %.2f' % (
    g('wall_lit3') / g('wall_shade2'), g('win_side_glow') / g('wall_shade2'), g('win_front_glow') / g('wall_shade2'),
    g('shadow_a') / fl, g('shadow_b') / fl, g('contact_shade') / fl, g('contact_lit') / fl))
print('spill sat gain gravel near-far %.1f' % (R['gravel_near'][1] - R['gravel_far'][1]))
# plaster texture: high-pass SD at full size and after 4x downsample
for k in ('wall_lit3', 'wall_shade2'):
    x, y = P[k]; r = int(10 * s)
    c = im.crop((x - 3 * r, y - 3 * r, x + 3 * r, y + 3 * r)).convert('L')
    def hp(c, br, r):
        a = np.asarray(c).astype(float) - np.asarray(c.filter(ImageFilter.GaussianBlur(br))).astype(float)
        n = a.shape[0] // 2
        return a[n - r:n + r, n - r:n + r].std()
    c4 = c.resize((c.size[0] // 4, c.size[1] // 4), Image.BOX)
    print('%s plaster SD full %.1f  4x-down %.1f' % (k, hp(c, 6, r), hp(c4, 2, max(2, r // 4))))
# penumbra: profile pen0 (lit) -> pen1 (shadow)
(x0, y0), (x1, y1) = P['pen0'], P['pen1']
n = int(np.hypot(x1 - x0, y1 - y0))
Lm = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(3 * s))).astype(float)
pr = np.array([Lm[min(W-1,int(y0 + (y1 - y0) * i / n)), min(W-1,int(x0 + (x1 - x0) * i / n))] for i in range(n)])
hi, lo = pr[:5].mean(), pr.min()
a = np.argmax(pr < hi - .1 * (hi - lo)); b = np.argmax(pr < hi - .9 * (hi - lo))
print('penumbra 10-90%% width %d px (x%.2f to 1200) hi %.0f lo %.0f' % (b - a, 1 / s, hi, lo))
print('clip>=254 %.2f%%  p5 %.0f p95 %.0f' % ((A.max(2) >= 254).mean() * 100, *np.percentile(A @ [.299, .587, .114], [5, 95])))
