# measure.py <ours look.jpg> [ref look.jpg] : joint/slab (p3 lum / median lum) on a clean sunlit paving crop + hall-front yellow median.
# Crops fixed r9 on the 1440x900 desktop look shots: ours plaza (810,450,890,490) east of the hero, ref plaza (850,565,915,620) by the tiger. r12: ours crop moved to the 2-step zoom frame (hall grew, old crop was stale).
import sys, numpy as np; from PIL import Image
lum = lambda a: a @ [0.2126, 0.7152, 0.0722]
def js(p, c):
    im = np.asarray(Image.open(p).convert('RGB')).astype(float); x0, y0, x1, y1 = c; L = lum(im[y0:y1, x0:x1].reshape(-1, 3))
    return np.percentile(L, 3) / np.median(L), im
r, im = js(sys.argv[1], (840, 340, 930, 420)); print('ours joint/slab %.2f' % r)   # r12: crop on the desktop look frame zoomed in 2 steps (raw_kit/d_r12z/zoom2.jpg), sunlit paving right of the hero
h = im[140:250, 470:700].reshape(-1, 3); y = h[(h[:, 0] > h[:, 1]) & (h[:, 2] < 0.5 * h[:, 1]) & (h[:, 0] - h[:, 2] > 60)]
print('ours hall yellow (ochre mask) median', np.median(y, 0).round().tolist())
if len(sys.argv) > 2:
    r, im = js(sys.argv[2], (850, 565, 915, 620)); print('ref joint/slab %.2f' % r)
    h = im[170:280, 360:660].reshape(-1, 3); y = h[(h[:, 0] > h[:, 1]) & (h[:, 2] < 0.5 * h[:, 1]) & (h[:, 0] - h[:, 2] > 60)]
    print('ref palace yellow (ochre mask) median', np.median(y, 0).round().tolist())
