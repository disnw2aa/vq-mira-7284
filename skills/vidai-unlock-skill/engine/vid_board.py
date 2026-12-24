"""Board writing: handwritten Tamil / English and drawings that appear stroke by stroke, no hand. Boards in 12 colours.
Background:  'wb-white' 'wb-yellow' 'wb-sky' 'wb-mint' 'wb-pink' 'wb-kraft' 'wb-black' 'wb-navy' 'wb-green' 'wb-maroon' 'wb-purple' 'wb-teal'
Item:  ('write', [op, op, ...], t_in, t_out)      op = (what, value, (x, y), start_anchor[, colour, size, seconds])
  what = 'text' handwriting (value = text, \\n for lines)   'num' outlined big number   'draw' a drawing name (size = width in px)
         'line' 'arrow' (value = (x2, y2))   'circle' (value = (rx, ry))   'under' (value = width)   'box' (value = (w, h))   'cross' (value = (w, h))
colour = 'a' 'b' 'c' 'd' (the marker set of that board) or a hex colour"""
import math, os
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from vid_core import *
import vid_core as VC

#            board      frame      markers a, b, c, d
BOARDS = {'white': ('#fbfcfd', '#aeb8c4', ('#1d3f9e', '#d3202f', '#14824a', '#23262e')), 'yellow': ('#ffe48f', '#b8862e', ('#2a2f6b', '#c2203a', '#0f7a63', '#3a2a14')), 'sky': ('#cfe9ff', '#5b8ab8', ('#14387f', '#d0284a', '#0b7a4a', '#1c2430')),
          'mint': ('#d2f5df', '#4f9a74', ('#0d4f6b', '#c92a4b', '#8a4a00', '#183024')), 'pink': ('#ffdbe3', '#c26a86', ('#5b1a7a', '#c4142f', '#0f6b6b', '#3a1420')), 'kraft': ('#dcb487', '#8a5a30', ('#2b1b17', '#a3141f', '#1c4f86', '#fff8e6')),
          'black': ('#1c1e24', '#6b4a2e', ('#ffffff', '#ffd84d', '#ff8fa8', '#7fe0ff')), 'navy': ('#14264f', '#c9a34a', ('#ffffff', '#ffd84d', '#7dffc4', '#ff9d7a')), 'green': ('#1d4b3a', '#8a5a30', ('#fdfbe8', '#ffe066', '#ffb3c1', '#9be7ff')),
          'maroon': ('#5a1626', '#d9a72e', ('#fff6df', '#ffd84d', '#9ff0d0', '#ffb3a0')), 'purple': ('#3b2170', '#b79be8', ('#ffffff', '#ffe066', '#8dffd6', '#ffa6d8')), 'teal': ('#0e4f55', '#e0b060', ('#f4fffb', '#ffe066', '#ffb09a', '#b6f3ff'))}
DARK = {'black', 'navy', 'green', 'maroon', 'purple', 'teal'}
NAMES = ['wb-' + k for k in BOARDS]
HF = os.path.join(HERE, 'fonts', 'Kavivanar_400Regular.ttf'); S = 2


@lru_cache(None)
def hf(px): return ImageFont.truetype(HF, px, layout_engine=RAQM)


def board_bg(name):
    import vid_bg as B
    n = name[3:]; base, frame, mk = BOARDS[n]; b = np.float32(rgb(base)); r = np.random.default_rng(len(n)); light = b * (1.10 if n in DARK else 1.0) + (10 if n in DARK else 0); hx = lambda v: '#%02x%02x%02x' % tuple(int(q) for q in np.clip(v, 0, 255))
    room = np.float32(rgb(frame)) * .55 + b * .35; c = B.C([(0, hx(room * 1.12)), (1, hx(room * .85))]); c.r(52, 34, 1868, 846, '#000000', None, 0, 20) if False else None; c.r(40, 24, 1880, 850, frame, INK, 6, 22); c.r(66, 50, 1854, 824, hx(b), INK, 4, 10)
    c.glow(620, 330, 420, tuple(int(q) for q in np.clip(light + 22, 0, 255)) + (120,), 130)
    for _ in range(16): x, y = r.integers(120, 1500), r.integers(110, 760); w = int(r.integers(120, 380)); c.l([(int(x), int(y)), (int(x) + w, int(y) - 26)], (255, 255, 255, 7 if n in DARK else 34), 34)     # wiped marker traces
    if n == 'kraft': [c.l([(70, y), (1850, y)], (120, 70, 30, 26), 3) for y in range(60, 824, 14)]
    if n in ('yellow', 'sky', 'pink'): [c.l([(70, y), (1850, y)], (60, 60, 120, 26), 2) for y in range(120, 824, 58)]
    if n in ('navy', 'purple', 'mint'): [[c.e(x, y, 2.5, 2.5, (255, 255, 255, 40) if n in DARK else (20, 90, 60, 50), None) for x in range(100, 1850, 58)] for y in range(84, 824, 58)]
    c.r(700, 838, 1240, 866, frame, INK, 5, 8)
    for k, m in enumerate(mk): c.r(740 + k * 74, 824, 796 + k * 74, 842, m, INK, 3, 8)
    c.r(1090, 814, 1190, 842, '#5a6470', INK, 4, 6); c.r(0, 900, W, H, hx(room * .6), None); c.r(0, 894, W, 906, INK, None)
    return c.done()


def runs(t):
    """the hand font has no rupee sign: take that one letter from the main font"""
    out = []
    for ch in graphemes(t):
        k = ch in '₹≈'
        if out and out[-1][1] == k: out[-1][0] += ch
        else: out.append([ch, k])
    return out


@lru_cache(None)
def text_img(text, px, colr, big):
    ls = text.split('\n'); f = lambda k: fnt(int(px * 1.0 * S)) if k else hf(int(px * S)); w = max(sum(f(k).getlength(s) for s, k in runs(l)) for l in ls) / S + 40; lh = px * 1.32; im = Image.new('RGBA', (int(w * S), int((lh * len(ls) + 30) * S)), rgb(colr) + (0,)); d = ImageDraw.Draw(im); sw = max(2, int(px * (.05 if big else .026) * S)); boxes = []
    for j, l in enumerate(ls):
        x = 18 * S; y = (15 + lh * j + px * .98) * S
        for s, k in runs(l): d.text((x, y), s, font=f(k), fill=rgb(colr), anchor='ls', stroke_width=sw if not k else 0, stroke_fill=rgb(colr)); x += f(k).getlength(s)
        boxes.append((x / S, lh * j, lh * (j + 1) + 15))
    return im.resize((im.width // S, im.height // S), Image.LANCZOS), boxes


def wipe(im, boxes, p):
    """reveal line after line, left to right, with a slanted uneven edge like a moving marker"""
    tot = sum(b[0] for b in boxes); go = tot * p; m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    for x1, y0, y1 in boxes:
        e = min(go, x1 + 30); go -= x1
        if e <= 0: break
        z = 8 * math.sin(e * .21); d.polygon([(0, y0), (e + 14 + z, y0), (e - 14 + z, y1), (0, y1)], fill=255)
        if e < x1: break
    o = im.copy(); o.putalpha(Image.composite(im.getchannel('A'), Image.new('L', im.size, 0), m)); return o


def arc(cx, cy, rx, ry, a0=0, a1=360, n=26): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


P_ = lambda x: [(x, 38), (x, 66), (x - 8, 92)]
DRAW = {   # strokes on a 100 x 100 sheet
    'house': [[(12, 48), (50, 14), (88, 48)], [(20, 44), (20, 90), (80, 90), (80, 44)], [(42, 90), (42, 62), (58, 62), (58, 90)], [(64, 54), (74, 54), (74, 66), (64, 66), (64, 54)]],
    'person': [arc(50, 20, 13, 14, -90, 270), [(50, 34), (50, 66)], [(26, 50), (50, 42), (74, 50)], [(50, 66), (34, 94)], [(50, 66), (66, 94)]],
    'crowd': [s for x in (18, 50, 82) for s in (arc(x, 34 if x == 50 else 42, 10, 11, -90, 270, 16), arc(x, 78 if x == 50 else 84, 16, 28, 180, 360, 12))],
    'bulb': [arc(50, 38, 26, 27, 125, 415), [(36, 62), (38, 74), (62, 74), (64, 62)], [(40, 82), (60, 82)], [(44, 90), (56, 90)], [(42, 46), (47, 36), (53, 46), (58, 36)], [(8, 38), (16, 38)], [(84, 38), (92, 38)], [(20, 10), (26, 16)], [(80, 10), (74, 16)]],
    'coin': [arc(50, 50, 38, 38, -90, 270), arc(50, 50, 30, 30, -90, 270), [(38, 34), (62, 34)], [(38, 44), (62, 44)], [(42, 34), (54, 36), (54, 50), (42, 54), (58, 72)]],
    'up': [[(10, 90), (10, 8)], [(10, 90), (94, 90)], [(16, 78), (34, 60), (48, 66), (68, 36), (90, 14)], [(74, 14), (90, 14), (90, 32)]], 'down': [[(10, 90), (10, 8)], [(10, 90), (94, 90)], [(16, 18), (34, 36), (48, 30), (68, 58), (90, 80)], [(74, 80), (90, 80), (90, 62)]],
    'heart': [[(50, 88)] + [(50 + 2.5 * 16 * math.sin(a) ** 3, 46 - 2.5 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [math.pi + k * 2 * math.pi / 30 for k in range(31)]]], 'star': [[(50 + 42 * math.cos(math.radians(-90 + k * 144)), 52 + 42 * math.sin(math.radians(-90 + k * 144))) for k in range(6)]],
    'tick': [[(14, 54), (40, 82), (88, 18)]], 'x': [[(18, 18), (82, 82)], [(82, 18), (18, 82)]], 'question': [arc(50, 32, 22, 22, 190, 400) + [(52, 56), (50, 70)], [(50, 84), (50, 88)]], 'bang': [[(50, 10), (50, 66)], [(50, 84), (50, 88)]],
    'sun': [arc(50, 50, 20, 20, -90, 270)] + [[(50 + 28 * math.cos(a), 50 + 28 * math.sin(a)), (50 + 42 * math.cos(a), 50 + 42 * math.sin(a))] for a in [k * math.pi / 4 for k in range(8)]], 'rain': [arc(34, 36, 18, 16, 90, 280) + arc(56, 28, 22, 18, 200, 350) + arc(74, 40, 16, 13, 280, 450) + [(34, 52)]] + [[(x, 62), (x - 6, 80)] for x in (30, 48, 66)],
    'tree': [[(46, 94), (46, 60)], [(56, 94), (56, 60)], arc(50, 36, 34, 28, 100, 440)], 'car': [[(8, 68), (8, 50), (26, 46), (38, 26), (68, 26), (80, 46), (94, 50), (94, 68), (8, 68)], arc(28, 72, 10, 10, -90, 270, 16), arc(74, 72, 10, 10, -90, 270, 16), [(52, 26), (52, 46)], [(28, 46), (80, 46)]],
    'phone': [[(30, 8), (70, 8), (70, 92), (30, 92), (30, 8)], [(30, 20), (70, 20)], [(30, 78), (70, 78)], arc(50, 85, 3, 3, 0, 360, 8)], 'book': [[(50, 24), (50, 84)], [(50, 24), (30, 16), (8, 20), (8, 80), (30, 76), (50, 84)], [(50, 24), (70, 16), (92, 20), (92, 80), (70, 76), (50, 84)], [(18, 36), (40, 38)], [(60, 38), (82, 36)], [(18, 50), (40, 52)], [(60, 52), (82, 50)]],
    'vote': [[(14, 44), (86, 44), (86, 92), (14, 92), (14, 44)], [(34, 54), (66, 54)], [(36, 44), (36, 10), (64, 10), (64, 44)], [(42, 26), (48, 34), (58, 18)]], 'crown': [[(12, 80), (8, 28), (32, 52), (50, 16), (68, 52), (92, 28), (88, 80), (12, 80)], [(14, 68), (86, 68)]], 'clock': [arc(50, 50, 38, 38, -90, 270), [(50, 50), (50, 24)], [(50, 50), (68, 60)], [(50, 14), (50, 18)], [(50, 82), (50, 86)], [(14, 50), (18, 50)], [(82, 50), (86, 50)]],
    'pin': [[(50, 92), (24, 50)] + arc(50, 36, 27, 27, 150, 390) + [(50, 92)], arc(50, 36, 9, 9, 0, 360, 14)], 'factory': [[(8, 90), (8, 46), (32, 60), (32, 46), (56, 60), (56, 46), (80, 60), (80, 90), (8, 90)], [(84, 90), (86, 22), (94, 22), (96, 90)], arc(84, 12, 8, 5, 0, 360, 12)], 'cup': [[(20, 30), (24, 80), (64, 80), (68, 30), (20, 30)], arc(70, 50, 14, 14, -80, 100), [(34, 10), (30, 16), (36, 22)], [(50, 10), (46, 16), (52, 22)]],
    'chair': [[(28, 90), (28, 10), (66, 10), (66, 52)], [(28, 52), (76, 52), (76, 90)], [(28, 64), (76, 64)]], 'mic': [arc(50, 26, 14, 20, -90, 270), arc(50, 40, 26, 26, 0, 180), [(50, 66), (50, 88)], [(32, 90), (68, 90)]], 'flag': [[(20, 94), (20, 8)], [(20, 12), (44, 6), (62, 18), (88, 12), (88, 48), (62, 54), (44, 42), (20, 48)]], 'cap': [[(50, 20), (94, 40), (50, 60), (6, 40), (50, 20)], [(24, 50), (24, 72), (50, 82), (76, 72), (76, 50)], [(88, 42), (88, 72)]],
    'bank': [[(8, 36), (50, 10), (92, 36), (8, 36)], [(10, 88), (90, 88)]] + [[(x, 40), (x, 84)] for x in (20, 40, 60, 80)], 'lock': [[(20, 46), (80, 46), (80, 92), (20, 92), (20, 46)], [(32, 46)] + arc(50, 32, 18, 20, 180, 360) + [(68, 46)], arc(50, 64, 5, 5, 0, 360, 10), [(50, 69), (50, 80)]], 'plane': [[(6, 60), (30, 52), (60, 48), (92, 34), (94, 42), (66, 60), (44, 90), (36, 90), (46, 66), (24, 70), (14, 82), (8, 82), (12, 68), (6, 60)]],
    'temple': [[(14, 92), (22, 62), (30, 40), (38, 22), (62, 22), (70, 40), (78, 62), (86, 92), (14, 92)], [(22, 62), (78, 62)], [(30, 40), (70, 40)], [(42, 92), (42, 74), (58, 74), (58, 92)], [(50, 22), (50, 8)]], 'bus': [[(6, 74), (6, 24), (94, 24), (94, 74), (6, 74)], [(6, 50), (94, 50)], [(28, 24), (28, 50)], [(50, 24), (50, 50)], [(72, 24), (72, 50)], arc(26, 78, 9, 9, -90, 270, 14), arc(74, 78, 9, 9, -90, 270, 14)]}


def smooth(q, seed):
    """split into short steps with a tiny hand wobble"""
    out = []
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        n = max(1, int(math.dist((x0, y0), (x1, y1)) / 9))
        for k in range(n): out.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
    out.append(q[-1]); return [(x + 1.7 * math.sin(k * .9 + seed), y + 1.7 * math.cos(k * .7 + seed * 2)) for k, (x, y) in enumerate(out)]


@lru_cache(700)
def strokes_img(key, w, h, colr, q, th, fill=False):
    """key = tuple of strokes in px inside a w x h box, q = 0..40 progress"""
    m = 24; im = Image.new('RGBA', (int((w + 2 * m) * S), int((h + 2 * m) * S)), rgb(colr) + (0,)); d = ImageDraw.Draw(im); st = [smooth(s, i) for i, s in enumerate(key)]; L = [len(s) for s in st]; go = sum(L) * q / 40
    if q == 40 and fill:
        for s in st:
            if len(s) > 6 and math.dist(s[0], s[-1]) < 9: d.polygon([((x + m) * S, (y + m) * S) for x, y in s], fill=rgb(colr) + (64,))
    for s, n in zip(st, L):
        if go <= 0: break
        z = [((x + m) * S, (y + m) * S) for x, y in s[:max(2, int(go) + 1)]]; d.line(z, fill=rgb(colr), width=int(th * S), joint='curve'); rr = th * S / 2; [d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=rgb(colr)) for x, y in (z[0], z[-1])]; go -= n
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def write(fr, t, it, A, bg):
    import vid_main as V
    ops, a, b = it[1], A(it[2]), A(it[3]); mk = BOARDS[bg[3:]][2] if bg.startswith('wb-') else BOARDS['green'][2] if bg.split('@')[0] in ('board', 'class') else BOARDS['white'][2]
    if t < a or (b is not None and t > b + .3): return
    fade = 1 if b is None or t < b else max(0, 1 - (t - b) / .3)
    for op in ops:
        what, val, (x, y), s0 = op[:4]; s0 = A(s0); c = op[4] if len(op) > 4 and op[4] else 'a'; c = mk['abcd'.index(c)] if c in 'abcd' else c; sz = op[5] if len(op) > 5 and op[5] else (150 if what == 'num' else 72 if what == 'text' else 220)
        if t < s0: continue
        if what in ('text', 'num'):
            im, bx = text_img(val, sz, c, what == 'num'); note(val, sz * .8); dur = op[6] if len(op) > 6 else min(1.6, .25 + .075 * len(graphemes(val))); p = clamp((t - s0) / dur); im = im if p >= 1 else wipe(im, bx, p); box = (x - im.width / 2 + 12, y - im.height / 2 + 12, x + im.width / 2 - 12, y + im.height / 2 - 12); rec_ = 'item'
        else:
            rec_ = None
            if what == 'draw':
                if val not in DRAW: raise ValueError(f'unknown drawing {val!r}. Use: {" ".join(DRAW)}')
                k = sz / 100; st = tuple(tuple((u * k, v * k) for u, v in s) for s in DRAW[val]); w = h = sz; ox, oy = x - w / 2, y - h / 2; rec_ = 'item'
            elif what in ('line', 'arrow'):
                x2, y2 = val; ox, oy = min(x, x2), min(y, y2); w, h = abs(x2 - x), abs(y2 - y); p0, p1 = (x - ox, y - oy), (x2 - ox, y2 - oy); st = [(p0, p1)]
                if what == 'arrow': g = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); f = lambda e: (p1[0] - 34 * math.cos(g + e), p1[1] - 34 * math.sin(g + e)); st.append((f(.5), p1, f(-.5)))
                st = tuple(st)
            elif what == 'circle': w, h = 2 * val[0], 2 * val[1]; ox, oy = x - val[0], y - val[1]; st = (tuple((u + (3 if i > 26 else 0), v) for i, (u, v) in enumerate(arc(val[0], val[1], val[0], val[1], -100, 285, 36))),)
            elif what == 'under': w, h = val, 14; ox, oy = x - val / 2, y; st = (((0, 6), (val * .5, 0), (val, 5)), ((val * .9, 13), (val * .3, 14)))
            elif what == 'box': w, h = val; ox, oy = x - w / 2, y - h / 2; st = (((0, 0), (w, 2), (w - 2, h), (2, h - 2), (0, -4)),)
            elif what == 'cross': w, h = val; ox, oy = x - w / 2, y - h / 2; st = (((0, 0), (w, h)), ((w, 0), (0, h)))
            else: raise ValueError(f'unknown board op {what!r}')
            n = sum(len(smooth(s, 0)) for s in st); dur = op[6] if len(op) > 6 else min(1.5, .3 + n * .012); q = int(40 * clamp((t - s0) / dur)); im = strokes_img(st, int(w), int(h), c, q, 12 if what == 'draw' else 10, what == 'draw'); p = q / 40; x, y = ox + w / 2, oy + h / 2; box = (ox, oy, ox + w, oy + h)
        if fade < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * fade)))
        fr.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)
        if VC.REC is not None and rec_ and fade == 1 and p > .3: VC.REC.append(box + (rec_,))
    if fade == 1: V.VISIBLE.add('info')
