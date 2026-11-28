"""Prepares the 15 cloud overlays the scenes float (cropped, 1400 px wide) into ./clouds.
Source: the "Fluffy Clouds Overlay" pack in Downloads. Run once before render-all.sh."""
from pathlib import Path
from PIL import Image

SRC = Path.home() / 'Downloads' / 'fluffy-clouds-overlay-2024-10-08-02-06-20-utc' / 'PNG'
OUT = Path(__file__).parent / 'clouds'
OUT.mkdir(exist_ok=True)
for i in range(1, 16):
    im = Image.open(SRC / f'Fluffy Clouds Overlay {i}.png')
    im = im.crop(im.getbbox())
    im = im.resize((1400, int(im.height * 1400 / im.width)), Image.LANCZOS)
    im.save(OUT / f'c{i}.png', optimize=True)
print('clouds ready in', OUT)
