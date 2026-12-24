"""Story effects: mystery envelope, rubber stamp, year tag, cinema bars, confetti, party fort, moving flags, hourglass, glow, red circle."""
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from vid_core import *
from vid_info import R, el, ln, poly, S, ez, outline_num


@lru_cache(None)
def glow_img(r, c=(255, 226, 140)):
    im = Image.new('RGBA', (r * 2, r * 2), c + (0,)); ImageDraw.Draw(im).ellipse((r * .4, r * .4, r * 1.6, r * 1.6), fill=c + (170,)); return im.filter(ImageFilter.GaussianBlur(r * .2))


@lru_cache(64)
def env_img(k, reveal):
    """k = 0 closed ... 20 open"""
    p = k / 20; im = Image.new('RGBA', (520 * S, 620 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 300
    R(d, 10, y, 510, y + 300, '#e6c98c', INK, 6, 16)
    if p > .25:
        poly(d, [(14, y + 4), (506, y + 4), (260, y - 170 * clamp((p - .25) * 2.4))], '#f3dca6')
        up = 250 * ez((p - .4) / .6); R(d, 50, y + 20 - up, 470, y + 270, '#fffdf4', INK, 5, 12); ls = reveal.split('\n')
        if p > .6: [outline_num(d, (260, y + 86 - up + 96 * j), l, 100 if j == 0 else 56, '#f7a823' if j == 0 else '#fffdf4', 390) if j == 0 else txt(d, (260, y + 86 - up + 92 * j), l, 54, INK, 'mm', 345, S) for j, l in enumerate(ls[:2])]
    poly(d, [(13, y + 40), (260, y + 190), (507, y + 40), (507, y + 288), (13, y + 288)], '#f0d9a4'); ln(d, [(16, y + 290), (200, y + 152)], '#b08a48', 4); ln(d, [(504, y + 290), (320, y + 152)], '#b08a48', 4)
    if p <= .25:
        poly(d, [(14, y + 6), (506, y + 6), (260, y + 190)], '#f7e6bc'); el(d, 260, y + 176, 52, '#c8303c', INK, 6); txt(d, (260, y + 174), '?', 76, (255, 255, 255), 'mm', None, S)
    return im.resize((520, 620), Image.LANCZOS)


@lru_cache(None)
def stamp_img(text, size, c):
    w = int(tw(text, size) + 90); h = int(size * 1.7); im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, 4, 4, w - 5, h - 5, (255, 252, 240, 235), c, 9, 16); R(d, 18, 18, w - 19, h - 19, (255, 252, 240, 235), c, 4, 10); txt(d, (w / 2, h / 2), text, size, c, 'mm', None, S)
    return im.rotate(8, Image.BICUBIC, expand=True).resize((int(w * 1.0 + h * .14), int(h + w * .14)), Image.LANCZOS)


@lru_cache(None)
def fort_img(label, cols, w, h):
    im = Image.new('RGBA', (w * S, (h + 90) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rnd = random.Random(4); bh, bw = 42, 78; y0 = 56
    for k in range(int(w // 74)): R(d, 6 + k * 74 + (w % 74) / 2, 10, 50 + k * 74 + (w % 74) / 2, 70, cols[k % len(cols)], INK, 4, 4)
    y = y0; r = 0
    while y < h - 6:
        x = 6 - (r % 2) * bw / 2
        while x < w - 6: a, b = max(x, 6), min(x + bw, w - 6); R(d, a, y, b, min(y + bh, h), cols[rnd.randrange(len(cols))], INK, 3, 3); x += bw
        y += bh; r += 1
    g = w / 2; R(d, g - 52, h - 130, g + 52, h, '#3a2416', INK, 5, 44); lw = min(tw(label, 46) + 40, w); R(d, g - lw / 2, h + 14, g + lw / 2, h + 80, '#fff9ea', INK, 5, 16); txt(d, (g, h + 47), label, 46, INK, 'mm', lw - 20, S)
    return im.resize((w, h + 90), Image.LANCZOS)


@lru_cache(60)
def glass_img(k):
    p = k / 48; im = Image.new('RGBA', (260 * S, 380 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); poly(d, [(50, 40), (210, 40), (142, 190), (210, 340), (50, 340), (118, 190)], '#d5ebf2')
    a = 1 - p; t_ = 176 - 120 * a; f = lambda y: (142 + 68 * (190 - y) / 150, 118 - 68 * (190 - y) / 150)
    if a > .02: poly(d, [(f(t_)[1] + 5, t_), (f(t_)[0] - 5, t_), (134, 182), (126, 182)], '#f0b52e', None)
    if 0 < p < 1: ln(d, [(130, 184), (130, 330)], '#f0b52e', 5)
    b = 334 - 90 * p; poly(d, [(62, 334), (198, 334), (130 + 20, b), (130 - 20, b)], '#f0b52e', None)
    for y in (16, 340): R(d, 26, y, 234, y + 28, '#8a5a30', INK, 5, 8)
    for x in (34, 212): R(d, x, 42, x + 14, 342, '#a9713e', INK, 3, 4)
    return im.resize((260, 380), Image.LANCZOS)


def rec(x0, y0, x1, y1, k='item'):
    import vid_core as VC
    if VC.REC is not None: VC.REC.append((x0, y0, x1, y1, k))


def fx(fr, t, it, A):
    """returns True when it handled the item"""
    k = it[0]
    if k == 'env':                      # ('env', (x,y), t_in, t_out, open_at|None, 'NUM\nlabel', scale)
        _, pos, a, b = it[:4]; op = A(it[4]) if len(it) > 4 and it[4] is not None else None; rv = it[5] if len(it) > 5 else '?'; sc = it[6] if len(it) > 6 else 1.0
        q = int(clamp((t - op) / .9) * 20) if op is not None else 0; im = env_img(q, rv); im = im if sc == 1 else im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR); a = A(a); b = A(b)
        if t < a or (b is not None and t > b + .25): return True
        g = glow_img(int(330 * sc)); wob = 7 * math.sin(t * 2.2); fr.paste(g, (int(pos[0] - g.width / 2), int(pos[1] - g.height / 2)), g); import vid_core as VC; R0 = VC.REC; VC.REC = None
        put(fr, im, pos[0], pos[1] - 140 * sc + wob, t, a, b); VC.REC = R0
        if t > a + .4 and (b is None or t < b): top = -150 if q == 0 else -330; rec(pos[0] - 245 * sc, pos[1] + (0 + (top if q else 0)) * sc, pos[0] + 245 * sc, pos[1] + 295 * sc) if q else rec(pos[0] - 245 * sc, pos[1] - 135 * sc, pos[0] + 245 * sc, pos[1] + 150 * sc)
    elif k == 'stamp':                  # ('stamp', text, (x,y), t_in, t_out[, color, size])   may overlap other items on purpose
        _, text, pos, a, b = it[:5]; a, b = A(a), A(b); c = it[5] if len(it) > 5 else '#c8202f'; im = stamp_img(text, it[6] if len(it) > 6 else 84, c)
        if t < a or (b is not None and t > b + .2): return True
        p = clamp((t - a) / .18); z = 1 + 1.3 * (1 - p) ** 2; al = clamp(p * 1.5) * (1 if b is None or t < b else max(0, 1 - (t - b) / .2)); im = im if z < 1.01 else im.resize((int(im.width * z), int(im.height * z)), Image.BILINEAR)
        if al < .99: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
        sh = 7 * math.sin((t - a) * 60) * max(0, 1 - (t - a - .18) / .2) if t > a + .18 else 0; fr.paste(im, (int(pos[0] - im.width / 2 + sh), int(pos[1] - im.height / 2)), im)
        if p >= 1: rec(pos[0] - im.width / 2 + 10, pos[1] - im.height / 2 + 10, pos[0] + im.width / 2 - 10, pos[1] + im.height / 2 - 10, 'stamp')
    elif k == 'year':                   # ('year', '1967', t_in, t_out)   top-left corner
        im = pill(it[1], 48, 'dark'); put(fr, im, 60 + im.width / 2, 100, t, A(it[2]), A(it[3]), rise=0)
    elif k == 'cine':                   # ('cine', t_in, t_out)  black bars for flashbacks
        a, b = A(it[1]), A(it[2]); p = clamp((t - a) / .4) * (1 if b is None else clamp((b + .4 - t) / .4)); h = int(40 * p)
        if h > 0: d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, h), fill=(8, 6, 12)); d.rectangle((0, H - h, W, H), fill=(8, 6, 12))
    elif k == 'confetti':               # ('confetti', t_in[, seconds])
        a = A(it[1]); n = it[2] if len(it) > 2 else 2.6; lt = t - a
        if 0 <= lt < n:
            d = ImageDraw.Draw(fr); r = random.Random(3)
            for j in range(110): x = r.randrange(W) + 40 * math.sin(lt * 3 + j); y = -60 - r.randrange(500) + lt * r.randrange(480, 820); c = ['#f7c948', '#d63a4a', '#3f7fd0', '#3fa45f', '#ffffff'][j % 5]; w_ = 10 * abs(math.sin(lt * 7 + j)) + 3; d.rectangle((x - w_, y - 7, x + w_, y + 7), fill=rgb(c))
    elif k == 'fort':                   # ('fort', label, (c1, c2), (x,y), t_in, t_out[, crack_at, w, h])
        _, lab, cols, pos, a, b = it[:6]; cr = A(it[6]) if len(it) > 6 and it[6] is not None else None; w_, h_ = (it[7], it[8]) if len(it) > 8 else (430, 380); im = fort_img(lab, tuple(cols), w_, h_)
        if cr is not None and t > cr:
            im = im.copy(); d = ImageDraw.Draw(im); q = [(w_ * .5, 20), (w_ * .42, h_ * .22), (w_ * .57, h_ * .38), (w_ * .44, h_ * .56), (w_ * .55, h_ * .7), (w_ * .47, h_ * .97)]; kk = max(1.01, clamp((t - cr) / .8) * 5); n = int(kk); L = q[:n + 1]
            if n < 5: L = L[:-1] + [(q[n - 1][0] + (q[n][0] - q[n - 1][0]) * (kk - n + 1), q[n - 1][1] + (q[n][1] - q[n - 1][1]) * (kk - n + 1))]
            d.line(L, fill=(255, 226, 140), width=20, joint='curve'); d.line(L, fill=(18, 9, 20), width=11, joint='curve')
        sh = 6 * math.sin(t * 55) if cr is not None and 0 < t - cr < .8 else 0; put(fr, im, pos[0] + sh, pos[1], t, A(a), A(b), pop=False, rise=120)
    elif k == 'mystery': import vid_mystery; return vid_mystery.draw(fr, t, it, A)
    elif k.startswith('flag'): import vid_flags; return vid_flags.draw(fr, t, it, A)    # flag flagup flagpair flagrow flagpin
    elif k == 'glass': a, b = A(it[2]), A(it[3]); put(fr, glass_img(int(48 * clamp((t - a) / max((b or a + 6) - a, .5)))), it[1][0], it[1][1], t, a, b)    # ('glass', (x,y), t_in, t_out)
    elif k == 'glow':                   # ('glow', (x,y), radius, t_in, t_out)
        a, b = A(it[3]), A(it[4])
        if t >= a and (b is None or t < b): g = glow_img(int(it[2] * (1 + .05 * math.sin(t * 3)))); fr.paste(g, (int(it[1][0] - g.width / 2), int(it[1][1] - g.height / 2)), g)
    elif k == 'ring':                   # ('ring', (x,y), (rx,ry), t_in, t_out)  hand-drawn red circle on a key number
        a, b = A(it[3]), A(it[4])
        if t >= a and (b is None or t < b): p = ez((t - a) / .45); q = [(it[1][0] + it[2][0] * (1 + .03 * math.sin(3 * u)) * math.cos(u), it[1][1] + it[2][1] * math.sin(u)) for u in [-2 + 6.9 * p * j / 40 for j in range(41)]]; ImageDraw.Draw(fr).line(q, fill=(214, 40, 56), width=11, joint='curve')
    else: return False
    return True
