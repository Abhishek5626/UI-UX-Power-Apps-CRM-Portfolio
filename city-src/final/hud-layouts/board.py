import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
shots, out = sys.argv[1], sys.argv[2]
H = 620; names = {1: 'Map sheet', 2: 'Corner HUD', 3: 'Floating dock', 4: 'Split', 5: 'Minimal'}
order = ['p_play', 'p_menu', 'p_panel', 'p_pass', 'p_play_b', 'p_panel_c', 'd_play', 'd_panel', 'd_post_c']
try: F = ImageFont.truetype('arial.ttf', 22)
except Exception: F = ImageFont.load_default()
rows = []
for n in range(1, 6):
    ims = [(os.path.basename(f)[4:-4], Image.open(f)) for f in sorted(glob.glob(f'{out}/refs/L{n}[ab]_*.jpg'))]
    ims += [(k, Image.open(f'{shots}/L{n}_{k}.jpg')) for k in order]
    ims = [(k, i.convert('RGB').resize((round(i.width * H / i.height), H))) for k, i in ims]
    W = sum(i.width for _, i in ims) + 16 * (len(ims) + 1)
    row = Image.new('RGB', (W, H + 80), '#1e1e24'); d = ImageDraw.Draw(row); x = 16
    d.text((16, 10), f'L{n} {names[n]}', fill='white', font=F)
    for k, i in ims: row.paste(i, (x, 48)); d.text((x, H + 52), k, fill='#bbb', font=F); x += i.width + 16
    row.save(f'{out}/row_{n}.jpg', quality=86); rows.append(row)
W = max(r.width for r in rows); b = Image.new('RGB', (W, sum(r.height for r in rows)), '#1e1e24'); y = 0
for r in rows: b.paste(r, (0, y)); y += r.height
b.resize((W // 2, b.height // 2)).save(f'{out}/board.jpg', quality=85); print(b.size)
