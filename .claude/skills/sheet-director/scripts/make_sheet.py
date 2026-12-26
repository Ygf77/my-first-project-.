#!/usr/bin/env python3
"""Put pictures on one dark numbered sheet.
make_sheet.py OUT.png [--size 1080x1920] [--cols N] img1 img2 ...   (panel numbers follow the order given)"""
import argparse
from itertools import combinations
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('images', nargs='+')
ap.add_argument('--size', default='2520x1080'); ap.add_argument('--cols', type=int, default=0)
a = ap.parse_args()
W, H = map(int, a.size.lower().split('x'))
P = [Image.open(p).convert('RGB') for p in a.images]
G = 14

def layout(cuts):
    """Rows split at the given places, scaled together to fit the sheet."""
    e = [0, *cuts, len(P)]
    rows = [P[i:j] for i, j in zip(e, e[1:])]
    hs = [(W - G * (len(r) + 1)) / sum(p.width / p.height for p in r) for r in rows]
    k = min(1, (H - G * (len(rows) + 1)) / sum(hs))
    return rows, [h * k for h in hs]

if a.cols:
    rows, hs = layout(range(a.cols, len(P), a.cols))
else:  # of every split into up to 5 rows, the one whose smallest panel is largest
    every = (layout(c) for k in range(min(5, len(P))) for c in combinations(range(1, len(P)), k))
    rows, hs = max(every, key=lambda t: min(h * h * p.width / p.height for r, h in zip(*t) for p in r))
sheet = Image.new('RGB', (W, H), (14, 15, 19)); d = ImageDraw.Draw(sheet)
s = max(26, min(W, H) // 28)
font = ImageFont.load_default(s)
y = (H - sum(hs) - G * (len(rows) - 1)) / 2; n = 1
for r, h in zip(rows, hs):
    w = [h * p.width / p.height for p in r]; x = (W - sum(w) - G * (len(r) - 1)) / 2
    for p, pw in zip(r, w):
        sheet.paste(p.resize((round(pw), round(h)), Image.LANCZOS), (round(x), round(y)))
        d.rectangle([x, y, x + s * (1.1 + .5 * (n > 9)), y + s * 1.3], fill=(0, 0, 0)); d.text((x + s * .28, y + s * .08), str(n), font=font, fill=(255, 255, 255))
        x += pw + G; n += 1
    y += h + G
sheet.save(a.out); print(a.out, sheet.size, n - 1, 'panels')
