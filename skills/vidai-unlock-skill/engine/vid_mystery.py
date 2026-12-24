"""One secret carried through the video: box envelope photo door jigsaw. It comes in closed, returns with hints, and opens at the end.
('mystery', kind, (x,y), t_in, t_out[, {'shake':'S4', 'hint':'text', 'hint_at':'S5', 'open':'S9', 'reveal':'NUM\\nlabel', 'pieces':(3,5), 'scale':1}])"""
import math
from functools import lru_cache
from PIL import Image, ImageDraw
from vid_core import *
import vid_core as VC
from vid_info import R, el, ln, poly, S, ez, outline_num
from vid_fx import glow_img, env_img, rec

KINDS = ('box', 'envelope', 'photo', 'door', 'jigsaw'); BW, BH = 560, 620      # sheet size, the closed object sits in the lower part
ORDER = (0, 8, 2, 6, 1, 7, 3, 5, 4); COL = ('#f2a33a', '#3f8fd6', '#e0525e', '#46a868', '#8a63c9', '#f7c948', '#2f9f9a', '#e57a34', '#d9487f')


def words(d, cx, cy, text, w, big=104):
    ls = text.split('\n')[:2]; num = any(c.isdigit() for c in ls[0])
    if num: outline_num(d, (cx, cy - (38 if len(ls) > 1 else 0)), ls[0], big, '#f7a823', w)
    else: txt(d, (cx, cy - (38 if len(ls) > 1 else 0)), ls[0], int(big * .62), INK, 'mm', w, S)
    if len(ls) > 1: txt(d, (cx, cy + 48), ls[1], 52, INK, 'mm', w, S)


def ask(d, x, y, r, c='#c8303c'): el(d, x, y, r, c, INK, 6); txt(d, (x, y - 2), '?', int(r * 1.5), (255, 255, 255), 'mm', None, S)


@lru_cache(120)
def sheet(kind, k, text, n):
    """k = 0 closed ... 20 open, n = jigsaw pieces in place (0..9)"""
    p = k / 20; im = Image.new('RGBA', (BW * S, BH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == 'box':
        up = ez(p * 1.6); rise = 235 * ez((p - .3) / .7)
        if p > 0:      # lid open behind
            R(d, 40, 300 - 74 * up, 520, 330, '#7c4a24', INK, 6, 16); R(d, 62, 312 - 66 * up, 498, 332, '#3d2412', None, 0, 8)
            if p > .3: R(d, 90, 330 - rise, 470, 560, '#fffdf4', INK, 5, 14); words(d, 280, 432 - rise, text, 350)
        R(d, 30, 330, 530, 600, '#a5672f', INK, 7, 14)
        for y in (418, 508): ln(d, [(36, y), (524, y)], '#84501f', 5)
        for x in (70, 446): R(d, x, 330, x + 44, 600, '#f2bd3c', INK, 5, 3); [el(d, x + 22, y, 6, '#8a5a1c', None, 0) for y in (356, 465, 574)]
        if p == 0: poly(d, [(30, 340), (30, 270), (70, 222), (490, 222), (530, 270), (530, 340)], '#b9763a', INK, 7); ln(d, [(36, 284), (524, 284)], '#93592a', 5); [R(d, x, 224, x + 44, 340, '#f2bd3c', INK, 5, 3) for x in (70, 446)]; R(d, 20, 326, 540, 352, '#f2bd3c', INK, 5, 6)
        R(d, 222, 350, 338, 470, '#ffd24a', INK, 6, 16)
        if p == 0: ln(d, [(246, 350), (246, 326), (262, 306), (298, 306), (314, 326), (314, 350)], INK, 22); ln(d, [(246, 350), (246, 326), (262, 306), (298, 306), (314, 326), (314, 350)], '#cfd6de', 11)
        if p == 0: txt(d, (280, 406), '?', 92, rgb('#8a1020'), 'mm', None, S)
        else: el(d, 280, 398, 15, '#5a3a10', None, 0); poly(d, [(272, 402), (288, 402), (294, 440), (266, 440)], '#5a3a10', None)
    elif kind == 'photo':
        R(d, 40, 150, 520, 600, '#c98a2b', INK, 7, 10); R(d, 76, 186, 484, 564, '#fffdf4', INK, 5, 4)
        if p > 0: words(d, 280, 378, text, 370)
        if p < 1:
            o = 470 * ez(p); top = 126 + o; q = [(20, top)] + [(20 + i * 52, top + 9 * (i % 2)) for i in range(11)] + [(544, top)]
            if top < 600:
                b = min(612, 612); poly(d, q + [(548, b)] + [(548 - i * 53, b - 14 * (i % 2)) for i in range(11)] + [(16, b)], '#b3263f', INK, 6)
                for i in range(1, 9): ln(d, [(20 + i * 58, top + 26), (20 + i * 58 + (8 if i % 2 else -8), b - 22)], '#8d1a30', 6)
                if p == 0: ask(d, 280, 370, 74, '#f0b52e')
    elif kind == 'door':
        R(d, 40, 110, 520, 606, '#8c8f9b', INK, 7, 12); R(d, 84, 156, 476, 606, '#fff3c4', INK, 6, 4)
        if p > .35: words(d, 280, 370, text, 290)
        w = 196 * (1 - .84 * ez(p)); s = 26 * ez(p)
        for x0, x1, sg in ((84, 84 + w, 1), (476, 476 - w, -1)):
            poly(d, [(x0, 156), (x1, 156 + s), (x1, 606 - s * .2), (x0, 606)], '#7a3f22', INK, 6)
            if p < .5:
                m = lambda u: x0 + (x1 - x0) * u
                for ya, yb in ((186, 350), (386, 576)): poly(d, [(m(.14), ya), (m(.84), ya + s * .8), (m(.84), yb), (m(.14), yb)], '#955330', '#4d2411', 4)
                el(d, m(.92), 376, 9, '#ffd24a', INK, 3)
        if p == 0: ask(d, 280, 290, 62)
        R(d, 24, 92, 536, 128, '#6b6e7a', INK, 6, 8)
    elif kind == 'jigsaw':
        R(d, 26, 106, 534, 608, '#5a3820', INK, 7, 14); a = 160; x0, y0 = 40, 118; full = p > 0
        for j in range(9):
            r, c = divmod(j, 3); x, y = x0 + c * a, y0 + r * a; on = full or j in ORDER[:n]; R(d, x, y, x + a, y + a, COL[j] if on else '#d9cdb4', INK if on else '#b7a98b', 5 if on else 3, 3)
        for j in range(9):      # knobs
            r, c = divmod(j, 3); x, y = x0 + c * a, y0 + r * a; on = full or j in ORDER[:n]
            if on and c < 2: el(d, x + a, y + a / 2, 19, COL[j], INK, 4); R(d, x + a - 24, y + a / 2 - 15, x + a - 4, y + a / 2 + 15, COL[j], None, 0, 1)
            if on and r < 2: el(d, x + a / 2, y + a, 19, COL[j], INK, 4); R(d, x + a / 2 - 15, y + a - 24, x + a / 2 + 15, y + a - 4, COL[j], None, 0, 1)
            if not on: txt(d, (x + a / 2, y + a / 2), '?', 74, rgb('#a8977a'), 'mm', None, S)
        if full: h = 100 * ez(p * 1.4); R(d, 52, 357 - h, 508, 357 + h, '#fffdf4', INK, 6, 16); (words(d, 280, 357, text, 420) if p > .6 else None)
    else: raise ValueError(f'mystery object {kind!r}: use {" ".join(KINDS)}')
    return im.resize((BW, BH), Image.LANCZOS)


def draw(fr, t, it, A):
    _, kind, pos, a, b = it[:5]; o = it[5] if len(it) > 5 else {}; a, b = A(a), A(b)
    if kind not in KINDS: raise ValueError(f'mystery object {kind!r}: use {" ".join(KINDS)}')
    if t < a or (b is not None and t > b + .25): return True
    sc = o.get('scale', 1); op = A(o.get('open')); q = int(clamp((t - op) / .9) * 20) if op is not None else 0; ha = A(o.get('hint_at')); n0, n1 = (o.get('pieces', (0, 0)) + (0,))[:2] if isinstance(o.get('pieces', 0), tuple) else (o['pieces'],) * 2 if 'pieces' in o else (0, 0)
    n = n0 if ha is None or t < ha else min(n1, n0 + 1 + int((t - ha) / .35)) if n1 > n0 else n0
    if kind == 'envelope': im = env_img(q, o.get('reveal', '?')); off, top = -140, (300 if q == 0 else 60)
    else: im = sheet(kind, q, o.get('reveal', '?'), n); off, top = -150, {'box': 222 if q == 0 else 95, 'photo': 126, 'door': 92, 'jigsaw': 106}[kind]
    im = im if sc == 1 else im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR); sh = A(o.get('shake')); u = t - sh if sh is not None else -1; dx = 0; keep = VC.REC; VC.REC = None
    if 0 <= u < 1.1: k = 1 - u / 1.1; im = im.rotate(7 * k * math.sin(u * 34), Image.BICUBIC, expand=True); dx = 10 * k * math.sin(u * 41)
    g = glow_img(int((330 + (90 * ez((t - op) / .8) if op is not None else 0)) * sc)); fr.paste(g, (int(pos[0] - g.width / 2), int(pos[1] - g.height / 2)), g)
    put(fr, im, pos[0] + dx, pos[1] + off * sc + (6 * math.sin(t * 2.1) if kind in ('envelope',) else 0), t, a, b); VC.REC = keep
    if t > a + .4 and (b is None or t < b): y0 = pos[1] + off * sc - im.height / 2; hw = (260 if kind != 'envelope' else 245) * sc; h0 = 620 * sc; y0 = pos[1] + off * sc - h0 / 2; rec(pos[0] - hw, y0 + top * sc, pos[0] + hw, y0 + h0 - 16 * sc)
    if o.get('hint'): put(fr, pill(o['hint'], 48, 'gold'), pos[0], pos[1] + 212 * sc + 10, t, ha if ha is not None else a + .4, b)
    return True
