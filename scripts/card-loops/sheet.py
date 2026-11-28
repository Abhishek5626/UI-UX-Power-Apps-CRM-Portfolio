"""Contact sheet: given scenes at given frames. usage: python sheet.py out.jpg "75,165" scene ..."""
import sys
from PIL import Image

out, frames, names = sys.argv[1], [int(f) for f in sys.argv[2].split(',')], sys.argv[3:]
cols = 3
w, h = 400, 341
rows = -(-len(names) // cols) * len(frames)
sheet = Image.new('RGB', (cols * w, rows * h))
for i, n in enumerate(names):
    for j, f in enumerate(frames):
        im = Image.open(f'frames/{n}/{f:04d}.jpg').resize((w, h))
        sheet.paste(im, ((i % cols) * w, ((i // cols) * len(frames) + j) * h))
sheet.save(out, quality=85)
