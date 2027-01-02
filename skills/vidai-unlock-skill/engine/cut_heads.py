"""Face pictures of a NEW main leader: cut a green sheet of 8 heads (4 x 2) into engine/heads/<who>_<face>.png
   python3 engine/cut_heads.py SHEET who                         the 8 faces in the order of the prompt (guide section 3c)
   python3 engine/cut_heads.py SHEET who --grid 3x2 --faces normal,soft,happy,proud,worried,angry
   ... --eyes angry=115,212,209,206                              a head that is tilted: left eye x,y and right eye x,y in the saved picture; it is turned until the eyes are level
Then look at heads_<who>.jpg: face straight, in the middle, no green edge, no neck. The pictures are private: never upload them to GitHub."""
import argparse, math, os
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); FACES = 'normal soft happy proud worried angry shocked blink'.split()
def key(im):
    """green away, soft edge, no green shine on the edge"""
    a = np.asarray(im.convert('RGB')).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; al = 1 - np.clip((g - np.maximum(r, b) - 8) / 110, 0, 1); o = np.dstack([a, al * 255])
    for c, v in enumerate((43, 22, 18)): o[..., c] = np.where(al < .98, v, o[..., c])
    return Image.fromarray(o.astype('uint8'), 'RGBA')
def biggest(t):
    """only the head stays: small loose pieces go away"""
    import cv2; m = (np.asarray(t)[..., 3] > 128).astype('uint8'); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: raise SystemExit('a box of the sheet is empty: wrong grid or the background is not green')
    k = 1 + int(np.argmax(st[1:, 4])); keep = cv2.dilate((lab == k).astype('uint8'), np.ones((5, 5), 'uint8')); z = np.asarray(t).copy(); z[..., 3] = np.where(keep, z[..., 3], 0); x, y, w, h = (int(v) for v in st[k][:4]); return Image.fromarray(z), (x, y, x + w, y + h)
def straight(im, e):
    x1, y1, x2, y2 = e; w, h = im.size; C = Image.new('RGBA', (w + 200, h + 200)); C.paste(im, (100, 100)); return C.rotate(math.degrees(math.atan2(y2 - y1, x2 - x1)), Image.BICUBIC)
def place(im, k):
    """same scale for all heads, the head in the middle of a 350 wide picture, chin at the bottom"""
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); b = im.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox(); m = (b[0] + b[2]) // 2; return im.crop((m - 175, b[1] - 2, m + 175, b[3] + 1))
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('sheet'); p.add_argument('who'); p.add_argument('--grid', default='4x2'); p.add_argument('--faces', default=','.join(FACES)); p.add_argument('--eyes', nargs='*', default=[]); a = p.parse_args()
    gx, gy = (int(v) for v in a.grid.split('x')); F = a.faces.split(','); E = {q.split('=')[0]: [float(v) for v in q.split('=')[1].split(',')] for q in a.eyes}; D = os.path.join(HERE, 'heads'); os.makedirs(D, exist_ok=True); O = key(Image.open(a.sheet)); W, H = O.size; cut = []
    if len(F) != gx * gy: raise SystemExit(f'{len(F)} faces but {gx * gy} boxes')
    for i, f in enumerate(F):
        t, b = biggest(O.crop((i % gx * W // gx, i // gx * H // gy, (i % gx + 1) * W // gx, (i // gx + 1) * H // gy)))
        if b[0] <= 2 or b[1] <= 2 or b[2] >= W // gx - 2 or b[3] >= H // gy - 2: print(f'WARNING {f}: the head touches the edge of its box, a part may be missing')
        cut.append((f, t.crop((max(0, b[0] - 4), max(0, b[1] - 4), b[2] + 4, b[3] + 4)), b[2] - b[0]))
    k = 310 / float(np.median([c[2] for c in cut])); S = Image.new('RGB', (gx * 370, gy * 430), (200, 215, 230)); d = ImageDraw.Draw(S)
    for i, (f, im, _) in enumerate(cut):
        q = place(im, k); q = place(straight(q, E[f]), 1) if f in E else q; q.save(f'{D}/{a.who}_{f}.png'); x, y = i % gx * 370 + 10, i // gx * 430 + 10; S.paste(q, (x, y), q); d.line([(x + 175, y), (x + 175, y + 410)], fill=(230, 40, 40)); print(f'{a.who}_{f}.png', q.size)
        if q.height > 430: print(f'WARNING {f}: very tall, is there a neck on it? Ask for the sheet again with "head only"')
    S.save(f'heads_{a.who}.jpg', quality=92); print(f'look at heads_{a.who}.jpg')
