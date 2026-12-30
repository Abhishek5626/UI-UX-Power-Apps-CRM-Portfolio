# strip.py <rawdir> <name> <out.jpg> [cols] : his row(s) on top, ours below; crop round the hero (ours: projected pos; his: HIS=x,y fixed, camera follows him)
import sys, json, os, glob
from PIL import Image, ImageDraw
raw, name, out = sys.argv[1:4]; step = int(os.environ.get('STEP', 1)); R = float(os.environ.get('R', 0.2))
def row(who):
    log = json.load(open(f'{raw}/{who}_{name}.json')); fs = sorted(glob.glob(f'{raw}/{who}_{name}_[0-9]*.jpg'))
    tiles = []
    for i in range(int(os.environ.get('FROM', 0)), min(len(fs), int(os.environ.get('TO', 9999))), step):
        im = Image.open(fs[i]); W, H = im.size; r = int(H * float(os.environ.get('R_' + who.upper(), R)))
        s = log[i]['s'] if i < len(log) else None
        cx, cy = (s[3], s[4]) if s and len(s) > 4 else map(int, os.environ.get('HIS', f'{W//2},{H//2}').split(','))
        if os.environ.get('FIX_' + who.upper()): cx, cy = map(int, os.environ['FIX_' + who.upper()].split(','))
        t = im.crop((cx - r, cy - int(r * 1.15), cx + r, cy + int(r * 0.85))).resize((160, 160))
        ImageDraw.Draw(t).text((4, 2), f"{log[i]['t'] if i < len(log) else ''}", fill=(200, 0, 0)); tiles.append(t)
    return tiles
h, o = row('his'), row('ours'); n = max(len(h), len(o)); cols = int(sys.argv[4]) if len(sys.argv) > 4 else n
rows = []
for k in range(0, n, cols): rows += [h[k:k + cols], o[k:k + cols]]
img = Image.new('RGB', (160 * cols, 160 * len(rows)), 'white')
for y, rw in enumerate(rows):
    for x, t in enumerate(rw): img.paste(t, (x * 160, y * 160))
ImageDraw.Draw(img).text((2, 150), 'HIS above / OURS below', fill=(0, 0, 255)); img.save(out, quality=85); print(out, img.size)
