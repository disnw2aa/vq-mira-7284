"""Cut picture sets (5 x 2 grids with white gutters) into tiles.   python3 cut_tiles.py OUTDIR a=setA.png b=setB.png n1=single.jpg
A one-letter name = a set. w = the wide set (2 x 2 grid of 4 landscape pictures for full screen): w00 w01 w10 w11. Any other name = one single picture. Also writes tiles_sheet.jpg to look at."""
import sys, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
out = sys.argv[1]; os.makedirs(out, exist_ok=True); made = []; bad = 0
def fit(im):
    mw, mh = (1920, 1080) if im.width > im.height else (640, 900); k = min(mw / im.width, mh / im.height)
    if k < .999: im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(1.0, 75, 2)), k
def runs(m, least):
    r = []; i = 0
    while i < len(m):
        j = i
        while j < len(m) and m[j] == m[i]: j += 1
        if not m[i] and j - i >= least: r.append((i, j))
        i = j
    return r
for a in sys.argv[2:]:
    n, p = a.split('=', 1); im = ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    if len(n) > 1: t, k = fit(im); t.save(f'{out}/{n}.png'); made.append((n, t, k)); continue
    g = np.asarray(im.convert('L')) > 235; rows = runs(g.mean(1) > .9, im.height * .2); tiles = [(x0, y0, x1, y1) for y0, y1 in rows for x0, x1 in runs(g[y0:y1].mean(0) > .9, im.width * .08)]
    need = 4 if n == 'w' else 10
    if len(rows) != 2 or len(tiles) != need: print(f'ERROR set {n}: found {len(rows)} rows and {len(tiles)} pictures, need 2 rows and {need} pictures'); bad = 1; continue
    for k, (x0, y0, x1, y1) in enumerate(tiles): t, q = fit(im.crop((x0 + 3, y0 + 3, x1 - 3, y1 - 3))); t.save(f'{out}/{n}{k // (need // 2)}{k % (need // 2)}.png'); made.append((f'{n}{k // (need // 2)}{k % (need // 2)}', t, q))
S = Image.new('RGB', (5 * 260, ((len(made) + 4) // 5) * 380 or 1), 'white'); d = ImageDraw.Draw(S)
for i, (n, t, k) in enumerate(made):
    q = t.copy(); q.thumbnail((245, 335)); S.paste(q, (i % 5 * 260 + 5, i // 5 * 380 + 30)); d.text((i % 5 * 260 + 8, i // 5 * 380 + 8), n + ('  SMALL SOURCE, will look soft' if k > (1.7 if t.width > t.height else 1.75) else ''), fill='red' if k > (1.7 if t.width > t.height else 1.75) else 'black')
S.save('tiles_sheet.jpg', quality=88); print(len(made), 'pictures ready'); sys.exit(bad)
