"""
The ticket's glow, from the Blender render itself (21 Dec): a hot warm rim right at the die-cut edge, a soft gold
bloom, and a pink-violet haze at the outside, like the Adidas pin. Also blooms the render's own highlights.
Run: python post.py <dir> <variant letters> [site_out_dir]
Writes <v>-glow.png (the card's box plus MARGIN each side, low-res: it is all blur) and <v>-front-lit.png / -back-lit.png.
With site_out_dir, also writes the site's WebP files there.
"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

MARGIN = 0.5  # glow box = card box grown by this much of the card's width, each side


def blur(a, r):
    return np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(r)), dtype=np.float32)


def glow(card):
    rgba = np.asarray(card, dtype=np.float32) / 255
    h, w = rgba.shape[:2]
    m = int(w * MARGIN)
    # work at 1/2 scale; the site shows it scaled, it's all soft
    s = 0.5
    W, H = int((w + 2 * m) * s), int((h + 2 * m) * s)
    alpha = np.zeros((H, W), np.float32)
    small = Image.fromarray((rgba[..., 3] * 255).astype(np.uint8)).resize((int(w * s), int(h * s)), Image.LANCZOS)
    alpha[int(m * s):int(m * s) + small.size[1], int(m * s):int(m * s) + small.size[0]] = np.asarray(small, np.float32) / 255
    a8 = lambda x: (np.clip(x, 0, 1) * 255).astype(np.uint8)
    k = w * s / 300  # radii tuned at a 300 px wide card
    rim = blur(a8(alpha), 5 * k) / 255
    bloom = blur(a8(alpha), 18 * k) / 255
    haze = blur(a8(alpha), 46 * k) / 255
    ys = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    layers = [  # (strength map, colour)
        (rim * 0.85, (1.0, 0.82, 0.48)),
        (bloom * 0.7, (1.0, 0.62, 0.22)),
        (haze * 0.55 * (0.55 + 0.45 * ys), (0.98, 0.5, 0.78)),  # pinker toward the bottom
        (haze * 0.35 * (1 - 0.5 * ys), (0.66, 0.56, 1.0)),      # violet up top
    ]
    rgb = np.zeros((H, W, 3), np.float32)
    for st, col in layers:
        rgb += st[..., None] * np.array(col, np.float32)
    rgb = 1 - np.exp(-rgb * 1.2)  # soft clip
    out_a = np.clip(rgb.max(axis=2), 0, 1)
    out_rgb = np.where(out_a[..., None] > 1e-4, rgb / np.maximum(out_a[..., None], 1e-4), 0)  # un-premultiply
    return Image.fromarray(np.dstack([a8(out_rgb), a8(out_a)]), 'RGBA')


def lit(card):
    """Bloom the render's own highlights a little, inside the card's shape."""
    rgba = np.asarray(card, dtype=np.float32) / 255
    rgb, a = rgba[..., :3], rgba[..., 3:]
    lum = rgb.mean(axis=2)
    hot = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None] * rgb * a
    r = card.size[0] / 300 * 3
    spill = np.dstack([blur((hot[..., i] * 255).astype(np.uint8), r) / 255 for i in range(3)])
    out = np.clip(rgb + spill * 0.6, 0, 1)
    return Image.fromarray(np.dstack([(out * 255).astype(np.uint8), (a[..., 0] * 255).astype(np.uint8)]), 'RGBA')


def export(d, k, site):
    """The site's files: front, back and glow, trimmed to the card (front and back share one box), plus where they sit."""
    import json
    fr, bk = (Image.open(os.path.join(d, f'{k}-{s}-lit.png')) for s in ('front', 'back'))
    box = [min(a, b) for a, b in zip(fr.getbbox()[:2], bk.getbbox()[:2])] + [max(a, b) for a, b in zip(fr.getbbox()[2:], bk.getbbox()[2:])]
    x0, y0, x1, y1 = box[0] - 2, box[1] - 2, box[2] + 2, box[3] + 2
    for im, name in ((fr, 'front'), (bk, 'back')):
        im.crop((x0, y0, x1, y1)).save(os.path.join(site, f'ticket-{name}.webp'), 'WEBP', quality=90, method=6)
    g = Image.open(os.path.join(d, f'{k}-glow.png'))  # the full frame grown by MARGIN*w each side, at half scale
    w, h = fr.size; m = int(w * MARGIN)
    gx0, gy0 = (x0 + m) * 0.5, (y0 + m) * 0.5
    g.save(os.path.join(site, 'ticket-glow.webp'), 'WEBP', quality=86, method=6)
    cw, ch = x1 - x0, y1 - y0
    slot = json.load(open(os.path.join(d, 'slot.json')))
    info = {
        'card_px': [cw, ch], 'aspect': cw / ch,
        # glow image placement relative to the card box, in % of the card box (CSS inset)
        'glow_inset_pct': {'top': -gy0 / 0.5 / ch * 100, 'left': -gx0 / 0.5 / cw * 100,
                            'right': -(g.size[0] / 0.5 - gx0 / 0.5 - cw) / cw * 100, 'bottom': -(g.size[1] / 0.5 - gy0 / 0.5 - ch) / ch * 100},
        'slot_pct': [[(px - x0) / cw * 100, (py - y0) / ch * 100] for px, py in slot['quad']],
    }
    json.dump(info, open(os.path.join(d, 'site.json'), 'w'), indent=1)
    print(json.dumps(info))


if __name__ == '__main__':
    d, keys = sys.argv[1], sys.argv[2]
    site = sys.argv[3] if len(sys.argv) > 3 else None
    for k in keys:
        front = Image.open(os.path.join(d, f'{k}-front.png')).convert('RGBA')
        g = glow(front); g.save(os.path.join(d, f'{k}-glow.png'))
        for side in ('front', 'back'):
            lit(Image.open(os.path.join(d, f'{k}-{side}.png')).convert('RGBA')).save(os.path.join(d, f'{k}-{side}-lit.png'))
        if site: export(d, k, site)
        print('POST', k, front.size, g.size)
