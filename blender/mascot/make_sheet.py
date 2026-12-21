"""Smoke frames -> one seamless 32-frame loop sheet (8 x 4) + a peek on the site's pale ground."""
from PIL import Image; import glob, sys
d = sys.argv[1]
fs = [Image.open(f).convert('RGBA') for f in sorted(glob.glob(d + '/f*.png'))]
assert len(fs) >= 40, len(fs)
L = 8  # the last 8 frames fade into the first 8
loop = [Image.blend(fs[32 + i], fs[i], (i + 1) / (L + 1)) if i < L else fs[i] for i in range(32)]
s = Image.new('RGBA', (192 * 8, 320 * 4))
for i, f in enumerate(loop): s.paste(f, ((i % 8) * 192, (i // 8) * 320))
s.save(d + '/sheet.png')
bg = Image.new('RGBA', s.size, (250, 248, 252, 255)); bg.alpha_composite(s); bg.convert('RGB').resize((768, 640)).save(d + '/peek.png')
dk = Image.new('RGBA', s.size, (18, 16, 20, 255)); dk.alpha_composite(s); dk.convert('RGB').resize((768, 640)).save(d + '/peek-dark.png')
print('SHEET', len(fs))
