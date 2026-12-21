"""
The ticket's two textures, shared by the Blender test render and the site (user, 20 Dec, after the Adidas
"Confirmed" Golden Ticket pin): the print (dark ink: a serif title, small caps, his flower, a fine frame, side
seals, the stub) as an alpha mask, and crinkled-foil normals.
Run: python assets.py <outdir>
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'tex')
os.makedirs(OUT, exist_ok=True)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
W, H = 2.72, 4.28
STUB = -H / 2 + 0.92
PX = 500  # px per unit
SW, SH = int(W * PX), int(H * PX)
P = lambda x, y: ((x + W / 2) * PX, (H / 2 - y) * PX)


def font(name, size, var=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if var:
        f.set_variation_by_name(var)
    return f


def spaced(d, text, cx, cy, f, track):
    widths = [d.textlength(c, font=f) for c in text]
    x = cx - (sum(widths) + track * (len(text) - 1)) / 2
    for c, w in zip(text, widths):
        d.text((x, cy), c, font=f, fill=255, anchor='lm')
        x += w + track


def flower_pts(cx, cy, r, n=200):
    return [(cx + r * (0.86 + 0.14 * abs(math.cos(4 * a)) ** 0.6) * math.cos(a), cy + r * (0.86 + 0.14 * abs(math.cos(4 * a)) ** 0.6) * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))]


def print_mask(number=None):
    S = 2  # draw at 2x, then downsample: crisp, smooth edges
    im = Image.new('L', (SW * S, SH * S), 0)
    d = ImageDraw.Draw(im)
    Q = lambda x, y: tuple(v * S for v in P(x, y))
    # fine double frame
    for inset, wpx in ((0.17, 5), (0.23, 2)):
        x0, y0 = Q(-W / 2 + inset, H / 2 - inset)
        x1, y1 = Q(W / 2 - inset, -H / 2 + inset)
        d.rounded_rectangle((x0, y0, x1, y1), radius=0.07 * PX * S, outline=255, width=wpx * S)
    # his flower, the mark at the top, with a face cut out (two eyes, a smile)
    cx, cy = Q(0, 1.36)
    r = 0.26 * PX * S
    d.polygon(flower_pts(cx, cy, r), fill=255)
    for ex in (-0.32, 0.32):
        d.ellipse((cx + ex * r - 0.09 * r, cy - 0.14 * r - 0.13 * r, cx + ex * r + 0.09 * r, cy - 0.14 * r + 0.13 * r), fill=0)
    d.arc((cx - 0.26 * r, cy - 0.12 * r, cx + 0.26 * r, cy + 0.32 * r), 20, 160, fill=0, width=int(0.07 * r))
    # the words
    spaced(d, 'ADMIT ONE', *Q(0, 0.86), font('Inter-SemiBold.ttf', 58 * S), 26 * S)
    title = font('PlayfairDisplay.ttf', 250 * S, 'Bold')
    d.text(Q(0, 0.3), 'Golden', font=title, fill=255, anchor='mm')
    d.text(Q(0, -0.3), 'Ticket', font=title, fill=255, anchor='mm')
    sub = font('PlayfairDisplay.ttf', 64 * S, 'Medium')
    d.text(Q(0, -0.84), 'For you, for making it this far.', font=sub, fill=255, anchor='mm')
    # side seals: a small flower ring at mid-height on each side
    for sx in (-1, 1):
        scx, scy = Q(sx * (W / 2 - 0.42), 0.0)
        rr = 0.085 * PX * S
        d.polygon(flower_pts(scx, scy, rr, 120), outline=255, width=int(3 * S))
        d.ellipse((scx - rr * 0.28, scy - rr * 0.28, scx + rr * 0.28, scy + rr * 0.28), fill=255)
    # the stub: a perforation line, then its two lines (the first one live on the site)
    y = Q(0, STUB)[1]
    x = Q(-W / 2 + 0.3, 0)[0]
    while x < Q(W / 2 - 0.3, 0)[0]:
        d.ellipse((x - 6 * S, y - 6 * S, x + 6 * S, y + 6 * S), fill=255)
        x += 30 * S
    if number is not None:
        spaced(d, number, *Q(0, STUB - 0.33), font('Inter-SemiBold.ttf', 62 * S), 22 * S)
    spaced(d, 'GOOD FOR ONE PERSONAL REPLY', *Q(0, STUB - 0.55), font('Inter-Medium.ttf', 38 * S), 10 * S)
    return im.resize((SW, SH), Image.LANCZOS)


def back_mask():
    """The back: his note, in the same serif and ink, inside the same frame."""
    S = 2
    im = Image.new('L', (SW * S, SH * S), 0)
    d = ImageDraw.Draw(im)
    Q = lambda x, y: tuple(v * S for v in P(x, y))
    for inset, wpx in ((0.17, 5), (0.23, 2)):
        x0, y0 = Q(-W / 2 + inset, H / 2 - inset)
        x1, y1 = Q(W / 2 - inset, -H / 2 + inset)
        d.rounded_rectangle((x0, y0, x1, y1), radius=0.07 * PX * S, outline=255, width=wpx * S)
    def lines(text, f, y, max_w, lh):
        words, line, out = text.split(' '), '', []
        for w in words:
            nxt = f'{line} {w}'.strip()
            if d.textlength(nxt, font=f) > max_w and line: out.append(line); line = w
            else: line = nxt
        out.append(line)
        for i, l in enumerate(out): d.text(Q(0, y - i * lh), l, font=f, fill=255, anchor='mm')
        return y - len(out) * lh
    title = font('PlayfairDisplay.ttf', 128 * S, 'Bold')
    y = lines('Thank you for checking out my work.', title, 1.05, 1.95 * PX * S, 0.33)
    body = font('Inter-Medium.ttf', 60 * S)
    y = lines('I design and build websites, dashboards and SaaS apps, from the first Figma frame to shipped code. If you liked what you saw, let\u2019s connect.', body, y - 0.18, 2.0 * PX * S, 0.19)
    sign = font('PlayfairDisplay.ttf', 120 * S, 'SemiBold')
    d.text(Q(0, y - 0.38), 'Abhishek', font=sign, fill=255, anchor='mm')
    return im.resize((SW, SH), Image.LANCZOS)


def value_noise(w, h, cells, rng):
    g = rng.random((cells + 3, int(cells * h / w) + 3)).astype(np.float32)
    img = Image.fromarray((g * 255).astype(np.uint8).T).resize((w, h), Image.BICUBIC)
    return np.asarray(img, np.float32) / 255


def foil_normals(w=768, h=1208, strength=2.0, seed=7):
    """Crinkled foil: ridged noise at a few scales (the creases) over a fine grain, as tangent-space normals."""
    rng = np.random.default_rng(seed)
    hgt = np.zeros((h, w), np.float32)
    for cells, amp in ((9, 0.45), (20, 0.6), (44, 0.4), (96, 0.16)):
        v = value_noise(w, h, cells, rng)
        hgt += amp * (1 - np.abs(2 * v - 1)) ** 1.6
    hgt += 0.025 * rng.random((h, w)).astype(np.float32)
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * strength * w / 100, gy * strength * w / 100, np.ones_like(hgt)  # +Y up (OpenGL), image rows go down
    n = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    rgb = np.stack([nx / n, ny / n, nz / n], -1) * 0.5 + 0.5
    return Image.fromarray((rgb * 255).astype(np.uint8), 'RGB')


if __name__ == '__main__':
    print_mask().save(os.path.join(OUT, 'ticket-print.png'), optimize=True)
    back_mask().save(os.path.join(OUT, 'ticket-back.png'), optimize=True)
    print_mask('NO. 0042').save(os.path.join(OUT, 'ticket-print-sample.png'), optimize=True)
    foil_normals().save(os.path.join(OUT, 'ticket-foil.jpg'), quality=80)
    print('ok', SW, SH)
