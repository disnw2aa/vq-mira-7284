"""Animated infographics. Each one is   ('info', kind, {params}, (x, y), t_in, t_out[, scale])
Any param called 'at' is a list of anchors: element k appears on the spoken word at[k]. Without 'at' they appear 0.35 s apart."""
import json, math, os
from functools import lru_cache
from PIL import Image, ImageDraw
from vid_core import *
from vid_icons2 import icon

S = 2
PAL = ['#f7a823', '#3f7fd0', '#d63a4a', '#3fa45f', '#8a5ac0', '#1f9a95', '#e0701f', '#7a8698']
CREAM, GREY = '#fff9ea', '#e2d8c2'


def canvas(w, h, card=True):
    im = Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if card:
        d.rounded_rectangle((4 * S, 12 * S, w * S - 5 * S, h * S - 1), 30 * S, fill=(0, 0, 0, 70))
        d.rounded_rectangle((2 * S, 2 * S, (w - 4) * S, (h - 12) * S), 30 * S, fill=rgb(CREAM), outline=INK, width=6 * S)
    return im, d


def R(d, x0, y0, x1, y1, f, o=INK, w=4, r=10):
    if x1 - x0 < 1 or y1 - y0 < 1: return
    d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), min(r, (x1 - x0) / 2, (y1 - y0) / 2) * S, fill=rgb(f) if isinstance(f, str) else f, outline=rgb(o) if isinstance(o, str) else o, width=w * S)


def el(d, x, y, r, f, o=INK, w=4): d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=rgb(f) if isinstance(f, str) else f, outline=rgb(o) if isinstance(o, str) else o, width=w * S)
def ln(d, pts, f=INK, w=5): d.line([(x * S, y * S) for x, y in pts], fill=rgb(f) if isinstance(f, str) else f, width=int(w * S), joint='curve')
def poly(d, pts, f, o=INK, w=4):
    q = [(x * S, y * S) for x, y in pts]; d.polygon(q, fill=rgb(f) if isinstance(f, str) else f)
    if o: d.line(q + q[:2], fill=rgb(o) if isinstance(o, str) else o, width=int(w * S), joint='curve')


def ez(p): p = clamp(p); return 1 - (1 - p) ** 3
def pr(lt, a, d=.7): return ez((lt - a) / d)
def on(lt, a, d=.25): return clamp((lt - a) / d)


def num(v, dec=0, ind=True):
    """Indian grouping: 6,32,000"""
    neg = '-' if v < 0 else ''; v = abs(v); t = f'{v:.{dec}f}'; a, _, b = t.partition('.')
    if ind and len(a) > 3:
        h, l = a[:-3], a[-3:]; g = []
        while len(h) > 2: g.insert(0, h[-2:]); h = h[:-2]
        a = ','.join(([h] if h else []) + g + [l])
    return neg + a + ('.' + b if b else '')


def lay(im, sub, a, dy=0):
    """fade a sub layer in"""
    if a <= 0: return
    if a < 1: sub.putalpha(sub.getchannel('A').point(lambda v: int(v * a)))
    im.alpha_composite(sub, (0, 0)) if not dy else im.alpha_composite(ImageChops.offset(sub, 0, int(dy * S)))


def title(d, w, t, y=46):
    if t: txt(d, (w / 2, y), t, 50, INK, 'mm', w - 60, S)
    return 84 if t else 24


def outline_num(d, xy, s, px, f, maxw=None, anchor='mm'): txt(d, xy, s, px, f, anchor, maxw, S, stroke=max(4, px * .06), sfill=INK)


# ------------------------------------------------------------------ the infographics
def g_count(P, lt, at):
    """counting number. to, frm, dec, pre, suf, label, color"""
    v = P.get('frm', 0) + (P['to'] - P.get('frm', 0)) * ez(lt / P.get('dur', 1.2)); full = P.get('pre', '') + num(P['to'], P.get('dec', 0)) + P.get('suf', '')
    px = P.get('size', 170); w = max(tw(full, px) + 60, tw(P.get('label', ''), 50) + 80, 320); w = min(w, 900); h = px * 1.25 + (96 if P.get('label') else 10)
    im, d = canvas(w, h, False); outline_num(d, (w / 2, px * .6), P.get('pre', '') + num(v, P.get('dec', 0)) + P.get('suf', ''), px, P.get('color', PAL[0]), w - 40)
    if P.get('label'): R(d, 10, px * 1.25, w - 10, h - 8, CREAM, INK, 5, 20); txt(d, (w / 2, px * 1.25 + 43), P['label'], 48, INK, 'mm', w - 50, S)
    return im


def g_bars(P, lt, at):
    """horizontal bars. title, rows=[(label, value, color)], max, suf, dec"""
    rows = P['rows']; mx = P.get('max') or max(r[1] for r in rows) * 1.12; w = P.get('w', 880); y = title(None, w, None)
    h = (84 if P.get('title') else 24) + 104 * len(rows) + 34; im, d = canvas(w, h); y = title(d, w, P.get('title'))
    lw = min(max(tw(r[0], 48) for r in rows) + 16, w * .34); x0 = 36 + lw; vs = [num(r[1], P.get('dec', 0)) + P.get('suf', '') for r in rows]; vw = max(tw(v, 62) for v in vs) + 24; x1 = w - 40 - vw
    for k, r in enumerate(rows):
        a = at[k]
        if lt < a: continue
        cy = y + 104 * k + 50; txt(d, (x0 - 14, cy), r[0], 48, INK, 'rm', lw - 14, S); R(d, x0, cy - 32, x1, cy + 32, GREY, INK, 4, 14)
        p = pr(lt, a); e = x0 + (x1 - x0) * r[1] / mx * p; R(d, x0, cy - 32, max(e, x0 + 12), cy + 32, r[2] if len(r) > 2 and r[2] else PAL[k % 8], INK, 4, 14)
        txt(d, (x1 + 14, cy), num(r[1] * p, P.get('dec', 0)) + P.get('suf', ''), 62, INK, 'lm', vw, S)
    return im


def g_cols(P, lt, at):
    """vertical columns. title, rows=[(label, value, color)], line=(value, label) optional target line"""
    rows = P['rows']; w = P.get('w', max(560, 210 * len(rows) + 90)); h = P.get('h', 600); im, d = canvas(w, h); y = title(d, w, P.get('title')) + 80 + (54 if P.get('line') else 0); b = h - 98
    mx = P.get('max') or max([r[1] for r in rows] + [P['line'][0] if P.get('line') else 0]) * 1.05; st = (w - 80) / len(rows); bw = min(150, st * .66)
    for k, r in enumerate(rows):
        a = at[k]
        if lt < a: continue
        cx = 40 + st * (k + .5); p = ease_back(clamp((lt - a) / .7)); t_ = b - (b - y) * r[1] / mx * p; R(d, cx - bw / 2, min(t_, b - 6), cx + bw / 2, b, r[2] if len(r) > 2 and r[2] else PAL[k % 8], INK, 5, 12)
        txt(d, (cx, b + 42), r[0], 48, INK, 'mm', st - 12, S)
    ln(d, [(34, b), (w - 38, b)], INK, 6)
    if P.get('line'):
        v, lab = P['line']; ly = b - (b - y) * v / mx; p = pr(lt, .2)
        for k in range(int((w - 80) / 30 * p)): ln(d, [(40 + k * 30, ly), (58 + k * 30, ly)], '#d63a4a', 6)
        lw = min(tw(lab, 46), w - 170); lx = (w - lw - 70) / 2; ly2 = (84 if P.get('title') else 24) + 26; ln(d, [(lx, ly2), (lx + 22, ly2)], '#d63a4a', 6); ln(d, [(lx + 32, ly2), (lx + 54, ly2)], '#d63a4a', 6); txt(d, (lx + 70, ly2), lab, 46, '#b3202f', 'lm', lw, S)
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        p = ease_back(clamp((lt - at[k]) / .7)); t_ = b - (b - y) * r[1] / mx * p; txt(d, (40 + st * (k + .5), t_ - 40), P.get('pre', '') + num(r[1] * clamp(p), P.get('dec', 0)) + P.get('suf', ''), 68, INK, 'mm', st - 6, S, 7, CREAM)
    return im


def g_line(P, lt, at):
    """line graph. title, pts=[(label, value)], color, suf"""
    pts = P['pts']; w, h = P.get('w', 900), P.get('h', 560); im, d = canvas(w, h); y = title(d, w, P.get('title')) + 78; b = h - 96; vals = [p[1] for p in pts]; lo, hi = min(vals + [0] if P.get('zero', True) else vals), max(vals); c = P.get('color', PAL[2])
    X = [96 + (w - 192) * k / (len(pts) - 1) for k in range(len(pts))]; Y = [b - (b - y) * (v - lo) / (hi - lo or 1) for v in vals]
    for k in range(4): ln(d, [(44, y + (b - y) * k / 3), (w - 48, y + (b - y) * k / 3)], '#dccfb2', 3)
    ln(d, [(44, b), (w - 48, b)], INK, 5); q = []
    for k in range(len(pts)):
        if lt < at[k]: break
        if k:
            p = pr(lt, at[k], .5); q.append((X[k - 1] + (X[k] - X[k - 1]) * p, Y[k - 1] + (Y[k] - Y[k - 1]) * p))
        else: q.append((X[0], Y[0]))
    if len(q) > 1: ln(d, q, INK, 15); ln(d, q, c, 9)
    for k in range(len(q)):
        if lt < at[k] + (.4 if k else 0): continue
        el(d, X[k], Y[k], 13, c); st = X[1] - X[0]; txt(d, (X[k], Y[k] - 48), P.get('pre', '') + num(vals[k], P.get('dec', 0)) + P.get('suf', ''), 62, INK, 'mm', st - 8, S); txt(d, (X[k], b + 40), pts[k][0], 46, INK, 'mm', st - 10, S)
    return im


def g_pie(P, lt, at):
    """pie with legend. title, rows=[(label, percent, color)], center"""
    rows = P['rows']; w = P.get('w', 900); h = max(470, 84 + 96 * len(rows) + 40) if P.get('title') else max(420, 96 * len(rows) + 60); im, d = canvas(w, h); y = title(d, w, P.get('title')); r = min((h - y - 50) / 2, 190); cx, cy = 50 + r, y + (h - y - 14) / 2; tot = sum(x[1] for x in rows); a0 = -90
    el(d, cx, cy, r, GREY)
    for k, x in enumerate(rows):
        p = pr(lt, at[k]); sw = 360 * x[1] / tot; c = x[2] if len(x) > 2 and x[2] else PAL[k % 8]
        if p > 0:
            d.pieslice(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), a0, a0 + sw * p, fill=rgb(c), outline=INK, width=4 * S); ly = cy + (k - (len(rows) - 1) / 2) * 92; lx = cx + r + 46; R(d, lx, ly - 22, lx + 44, ly + 22, c); vv = num(x[1], P.get('dec', 0)) + P.get('suf', '%'); vw = tw(vv, 64)
            txt(d, (lx + 60, ly), x[0], 50, INK, 'lm', w - lx - 60 - vw - 56, S); txt(d, (w - 38, ly), vv, 64, INK, 'rm', None, S)
        a0 += sw
    if P.get('center'): el(d, cx, cy, r * .56, CREAM); txt(d, (cx, cy), P['center'], 54, INK, 'mm', r * .95, S)
    return im


def g_timeline(P, lt, at):
    """timeline. rows=[(year, label)] max 5"""
    rows = P['rows']; n = len(rows); w = P.get('w', min(1000, 230 * n + 60)); h = 330; im, d = canvas(w, h); st = (w - 60) / n; X = [30 + st * (k + .5) for k in range(n)]; cy = 150
    ln(d, [(X[0], cy), (X[-1], cy)], GREY, 12); last = [k for k in range(n) if lt >= at[k]]
    for k in range(1, n):
        p = pr(lt, at[k] - .25, .4)
        if p > 0: ln(d, [(X[k - 1], cy), (X[k - 1] + (X[k] - X[k - 1]) * p, cy)], '#d63a4a', 12)
    for k in last:
        hot = k == last[-1]; el(d, X[k], cy, 28 if hot else 20, PAL[0] if hot else '#d63a4a', INK, 5); txt(d, (X[k], 78), rows[k][0], 54, '#b3202f' if hot else INK, 'mm', st - 14, S)
        for j, l in enumerate(rows[k][1].split('\n')[:2]): txt(d, (X[k], 216 + 48 * j), l, 46, INK, 'mm', st - 14, S)
    return im


def g_flow(P, lt, at):
    """steps joined with arrows. rows=[label or (label, icon)]; dir='v' for a vertical flow"""
    rows = [r if isinstance(r, (list, tuple)) else (r, None) for r in P['rows']]; n = len(rows)
    if P.get('dir') == 'v':
        w = P.get('w', 640); h = 136 * n; im, d = canvas(w, h, False)
        for k, r in enumerate(rows):
            if lt < at[k]: continue
            y = 136 * k + 4; R(d, 6, y, w - 6, y + 88, PAL[k % 8], INK, 5, 22); el(d, 58, y + 44, 30, CREAM); txt(d, (58, y + 43), k + 1, 50, INK, 'mm', 44, S); txt(d, (104, y + 44), r[0], 46, (255, 255, 255), 'lm', w - 130, S, 2, INK)
            if k + 1 < n and lt >= at[k + 1] - .2: poly(d, [(w / 2 - 12, y + 92), (w / 2 + 12, y + 92), (w / 2 + 12, y + 108), (w / 2 + 28, y + 108), (w / 2, y + 132), (w / 2 - 28, y + 108), (w / 2 - 12, y + 108)], '#d63a4a')
        return im
    bw = P.get('bw', 250); g = 62; w = n * bw + (n - 1) * g + 12; h = 270; im, d = canvas(w, h, False)
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        x = 6 + k * (bw + g); R(d, x, 6, x + bw, h - 8, CREAM, INK, 6, 24); R(d, x + 4, 10, x + bw - 4, 62, PAL[k % 8], None, 0, 20); txt(d, (x + bw / 2, 36), k + 1, 40, (255, 255, 255), 'mm', None, S, 2, INK); ls = r[0].split('\n')
        if r[1]:
            ic = icon(r[1]); q = min(110 / ic.height, 150 / ic.width); ic = ic.resize((int(ic.width * q * S), int(ic.height * q * S)), Image.LANCZOS); im.alpha_composite(ic, (int((x + bw / 2) * S - ic.width / 2), 72 * S)); y0 = 218
        else: y0 = 160 - (len(ls) - 1) * 27
        for j, l in enumerate(ls[:1] if r[1] else ls[:3]): txt(d, (x + bw / 2, y0 + 54 * j), l, 50, INK, 'mm', bw - 24, S)
        if k + 1 < n:
            p = pr(lt, at[k + 1] - .3, .3); x2 = x + bw + 6
            if p > 0: poly(d, [(x2, 122), (x2 + 26 * p, 122), (x2 + 26 * p, 104), (x2 + 26 * p + 24, 134), (x2 + 26 * p, 164), (x2 + 26 * p, 146), (x2, 146)], '#d63a4a')
    return im


def g_vs(P, lt, at):
    """A vs B table. a, b, rows=[(what, a_value, b_value)], ca, cb"""
    rows = P['rows']; w = P.get('w', 900); h = 124 + 88 * len(rows) + 24; im, d = canvas(w, h); m = w * .34; cw = (w - m - 40) / 2; ca, cb = P.get('ca', PAL[1]), P.get('cb', PAL[2])
    for x, t, c in ((20 + m, P['a'], ca), (20 + m + cw, P['b'], cb)): R(d, x + 6, 20, x + cw - 6, 102, c, INK, 5, 18); txt(d, (x + cw / 2, 61), t, 46, (255, 255, 255), 'mm', cw - 34, S, 2, INK)
    for k, r in enumerate(rows):
        a = on(lt, at[k])
        if a <= 0: continue
        y = 118 + 88 * k; R(d, 20, y, w - 24, y + 78, '#f3e7c8' if k % 2 == 0 else '#fbf2dc', None, 0, 12); txt(d, (38, y + 39), r[0], 48, INK, 'lm', m - 34, S)
        for x, v, c in ((20 + m, r[1], ca), (20 + m + cw, r[2], cb)):
            cx, cy = x + cw / 2, y + 39
            if v is True: ln(d, [(cx - 20, cy), (cx - 5, cy + 17), (cx + 22, cy - 18)], '#2c9a4b', 12)
            elif v is False: ln(d, [(cx - 17, cy - 17), (cx + 17, cy + 17)], '#d63a4a', 12); ln(d, [(cx - 17, cy + 17), (cx + 17, cy - 17)], '#d63a4a', 12)
            else: txt(d, (cx, cy), v, 48, INK, 'mm', cw - 20, S)
    return im


def g_rank(P, lt, at):
    """ranking list, reveals from the last place to the first. title, rows=[(label, value_text)]"""
    rows = P['rows']; n = len(rows); w = P.get('w', 820); h = (84 if P.get('title') else 24) + 92 * n + 24; im, d = canvas(w, h); y0 = title(d, w, P.get('title')); up = P.get('reverse', True)
    for k, r in enumerate(rows):
        a = at[n - 1 - k] if up else at[k]
        if lt < a: continue
        y = y0 + 92 * k; p = pr(lt, a, .35); c = ['#f7c948', '#c9d2dc', '#d99a5a'][k] if k < 3 else '#efe2c0'; x1 = 24 + (w - 52) * p; R(d, 24, y, x1, y + 80, c, INK, 4, 16)
        if p > .8: el(d, 74, y + 40, 29, INK, None); txt(d, (74, y + 39), k + 1, 50, (255, 255, 255), 'mm', None, S); vw = tw(r[1], 46); txt(d, (120, y + 40), r[0], 46, INK, 'lm', w - 180 - vw, S); txt(d, (w - 48, y + 40), r[1], 46, INK, 'rm', None, S)
    return im


def g_people(P, lt, at):
    """n out of total people. n, total (max 50), label, color"""
    n, tot = P['n'], P.get('total', 10); per = P.get('per', 10); rows = math.ceil(tot / per); w = P.get('w', 60 + per * 72); h = 40 + rows * 128 + (86 if P.get('label') else 10); im, d = canvas(w, h); st = (w - 60) / per
    for k in range(tot):
        x, y = 30 + st * (k % per + .5), 26 + 128 * (k // per); f = k < n and lt > .3 + k * min(.09, 1.6 / max(n, 1)); c = P.get('color', PAL[2]) if f else '#d5cab0'
        el(d, x, y + 28, 20, c); R(d, x - 26, y + 52, x + 26, y + 112, c, INK, 4, 22)
    if P.get('label'): txt(d, (w / 2, h - 56), P['label'], 46, INK, 'mm', w - 60, S)
    return im


def g_assembly(P, lt, at):
    """seat half circle. total, rows=[(label, seats, color)], need=(118, 'பெரும்பான்மை')"""
    tot = P['total']; rows = P['rows']; w = P.get('w', 900); im, d = canvas(w, 640); nr = 8 if tot > 150 else 6 if tot > 60 else 4; cx, cy, r0, r1 = w / 2, 440, 170, 390
    rad = [r0 + (r1 - r0) * k / (nr - 1) for k in range(nr)]; cnt = [round(tot * r / sum(rad)) for r in rad]; cnt[-1] += tot - sum(cnt); pts = []
    for r, c in zip(rad, cnt): pts += [(math.pi * (1 - k / (c - 1)), r) for k in range(c)]
    pts.sort(key=lambda q: -q[0]); cum = 0; done = 0; rr = min(15, 1.25 * r1 / cnt[-1]); cols = ['#d8cdb4'] * tot
    for k, g in enumerate(rows):
        m = int(round(g[1] * pr(lt, at[k], 1.0))); c = g[2] if len(g) > 2 and g[2] else PAL[k % 8]
        for j in range(cum, min(cum + m, tot)): cols[j] = c
        if lt >= at[k]: done = k
        cum += g[1]
    for (a, r), c in zip(pts, cols): el(d, cx + math.cos(a) * r, cy - math.sin(a) * r, rr, c, INK, 2)
    if P.get('need'):
        f = P['need'][0] / tot; a = math.pi * (1 - f); ln(d, [(cx + math.cos(a) * (r0 - 24), cy - math.sin(a) * (r0 - 24)), (cx + math.cos(a) * (r1 + 26), cy - math.sin(a) * (r1 + 26))], '#d63a4a', 7)
    if P.get('focus') is not None: done = P['focus']
    if lt >= at[done]: g = rows[done]; outline_num(d, (cx, cy - 66), num(g[1] * pr(lt, at[done], 1.0)), 120, g[2] if len(g) > 2 and g[2] else PAL[done % 8], 290)
    if P.get('need'): txt(d, (cx, cy + 40), f"{P['need'][1]} {P['need'][0]}", 48, '#b3202f', 'mm', 560, S)
    st = (w - 60) / len(rows)
    for k, g in enumerate(rows):
        if lt >= at[k]: x = 30 + st * k; vw = tw(num(g[1]), 58); lw = min(tw(g[0], 48), st - 74 - vw); x += (st - 60 - lw - vw) / 2; R(d, x, 526, x + 38, 564, g[2] if len(g) > 2 and g[2] else PAL[k % 8]); txt(d, (x + 48, 545), g[0], 48, INK, 'lm', lw, S); txt(d, (x + 60 + lw, 545), num(g[1]), 58, INK, 'lm', None, S)
    return im


def g_table(P, lt, at):
    """result table. title, rows=[(label, value_text, color)]"""
    rows = P['rows']; w = P.get('w', 760); h = 100 + 86 * len(rows) + 26; im, d = canvas(w, h); R(d, 6, 6, w - 8, 88, P.get('head', '#241a46'), None, 0, 26); txt(d, (w / 2, 47), P['title'], 46, '#ffe9a8', 'mm', w - 50, S)
    for k, r in enumerate(rows):
        a = on(lt, at[k])
        if a <= 0: continue
        y = 100 + 86 * k; dx = (1 - ez(a)) * 60
        if k: ln(d, [(28, y - 2), (w - 32, y - 2)], '#dccfb2', 3)
        R(d, 32 + dx, y + 18, 76 + dx, y + 62, r[2] if len(r) > 2 and r[2] else PAL[k % 8]); vw = tw(r[1], 54); txt(d, (94 + dx, y + 40), r[0], 46, INK, 'lm', w - 160 - vw, S); txt(d, (w - 38, y + 40), r[1], 54, INK, 'rm', None, S)
    return im


def g_cards(P, lt, at):
    """year cards with tick / cross. rows=[(top, big, small, True|False|None)] max 4"""
    rows = P['rows']; n = len(rows); cw = P.get('cw', 226); w = n * (cw + 18) + 10; h = 340; im, d = canvas(w, h, False)
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        p = ease_back(clamp((lt - at[k]) / .35)); x = 8 + k * (cw + 18); y = 8 + (1 - p) * 40; hot = r[3] is True; R(d, x, y, x + cw, y + 290, CREAM, INK, 6, 22); R(d, x + 5, y + 5, x + cw - 5, y + 66, '#2c9a4b' if hot else '#d63a4a' if r[3] is False else '#3f6fb5', None, 0, 18)
        txt(d, (x + cw / 2, y + 35), r[0], 50, (255, 255, 255), 'mm', cw - 24, S); txt(d, (x + cw / 2, y + 126), r[1], 96, INK, 'mm', cw - 24, S); txt(d, (x + cw / 2, y + 206), r[2], 46, INK, 'mm', cw - 20, S)
        if r[3] is not None and lt > at[k] + .35:
            cx, cy = x + cw / 2, y + 288; el(d, cx, cy - 8, 32, '#2c9a4b' if hot else '#d63a4a')
            if hot: ln(d, [(cx - 14, cy - 8), (cx - 3, cy + 4), (cx + 15, cy - 20)], (255, 255, 255), 8)
            else: ln(d, [(cx - 12, cy - 20), (cx + 12, cy + 4)], (255, 255, 255), 8); ln(d, [(cx - 12, cy + 4), (cx + 12, cy - 20)], (255, 255, 255), 8)
    return im


def g_range(P, lt, at):
    """slider from a to b (age, distance, target). a, b labels, frm, to (0..1), value (text over the dot)"""
    w = P.get('w', 860); h = 260; im, d = canvas(w, h); x0, x1 = 70, w - 74; f = P.get('frm', 0) + (P['to'] - P.get('frm', 0)) * ez((lt - .2) / 1.3); x = x0 + (x1 - x0) * f; R(d, x0, 134, x1, 162, GREY, INK, 4, 14); R(d, x0, 134, max(x, x0 + 10), 162, P.get('color', PAL[3]), INK, 4, 14); el(d, x, 148, 30, PAL[0], INK, 5)
    vw = tw(str(P['value']), 52); vx = min(max(x, 30 + vw / 2), w - 34 - vw / 2); txt(d, (vx, 76), P['value'], 52, '#b3202f', 'mm', w - 60, S); txt(d, (34, 208), P['a'], 48, INK, 'lm', w * .42, S); txt(d, (w - 38, 208), P['b'], 48, INK, 'rm', w * .42, S)
    return im


def g_coming(P, lt, at):
    """'coming up' circles. rows=[(icon_name or short text, label)] max 4"""
    rows = P['rows']; n = len(rows); st = P.get('step', 250); w = st * n; h = 300; im, d = canvas(w, h, False)
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        p = ease_back(clamp((lt - at[k]) / .4)); cx = st * (k + .5); q = 92 * max(p, .1); el(d, cx, 104, q, PAL[k % 8], INK, 6); el(d, cx, 104, q * .84, CREAM, None)
        if p > .9:
            try: ic = icon(r[0])
            except KeyError: ic = None
            if ic: m = min(112 / ic.width, 112 / ic.height); ic = ic.resize((int(ic.width * m * S), int(ic.height * m * S)), Image.LANCZOS); im.alpha_composite(ic, (int(cx * S - ic.width / 2), int(104 * S - ic.height / 2)))
            else: txt(d, (cx, 103), r[0], 72, '#b3202f', 'mm', 138, S)
            lw = min(tw(r[1], 46) + 34, st - 8); R(d, cx - lw / 2, 214, cx + lw / 2, 280, CREAM, INK, 5, 16); txt(d, (cx, 247), r[1], 46, INK, 'mm', lw - 18, S)
    return im


def g_cal(P, lt, at):
    """calendar page that flips to the date. top (month), big (day or year), label"""
    w = 330; h = 400 if P.get('label') else 330; im, d = canvas(w, h, False); f = clamp(lt / .5); R(d, 14, 30, w - 14, 316, CREAM, INK, 6, 24); R(d, 17, 33, w - 17, 122, '#d63a4a', None, 0, 20); txt(d, (w / 2, 78), P['top'], 56, (255, 255, 255), 'mm', w - 60, S)
    for x in (90, w - 90): R(d, x - 10, 8, x + 10, 58, '#8a94a0', INK, 4, 9)
    txt(d, (w / 2, 216), P['big'], 128, INK, 'mm', w - 60, S)
    if f < 1: R(d, 17, 122, w - 17, 122 + 190 * (1 - ez(f)), '#efe2c0', INK, 4, 4)
    if P.get('label'): R(d, 4, 330, w - 4, 392, PAL[0], INK, 5, 16); txt(d, (w / 2, 361), P['label'], 48, INK, 'mm', w - 30, S)
    return im


MAPS = json.load(open(os.path.join(HERE, 'maps.json'), encoding='utf8'))
TOWN = {'Chennai': (80.27, 13.08), 'Coimbatore': (76.96, 11.02), 'Madurai': (78.12, 9.93), 'Trichy': (78.70, 10.79), 'Salem': (78.15, 11.66), 'Tiruppur': (77.34, 11.11), 'Vellakoil': (77.72, 10.94), 'Erode': (77.72, 11.34),
        'Vellore': (79.13, 12.92), 'Thoothukudi': (78.13, 8.76), 'Tirunelveli': (77.70, 8.71), 'Kanniyakumari': (77.54, 8.09), 'Nagercoil': (77.43, 8.18), 'Thanjavur': (79.14, 10.79), 'Dindigul': (77.98, 10.37), 'Karur': (78.08, 10.96),
        'Ooty': (76.70, 11.41), 'Hosur': (77.83, 12.74), 'Kanchipuram': (79.70, 12.84), 'Rameswaram': (79.31, 9.29), 'Vikravandi': (79.55, 12.04), 'Villupuram': (79.49, 11.94), 'Sivakasi': (77.80, 9.45), 'Virudhunagar': (77.95, 9.58),
        'Cuddalore': (79.76, 11.75), 'Nagapattinam': (79.84, 10.77), 'Kumbakonam': (79.38, 10.96), 'Theni': (77.48, 10.01), 'Tenkasi': (77.32, 8.96), 'Tiruvannamalai': (79.07, 12.23), 'Dharmapuri': (78.16, 12.13), 'Namakkal': (78.17, 11.22),
        'Mayiladuthurai': (79.65, 11.10), 'Chengalpattu': (79.98, 12.69), 'Pudukkottai': (78.82, 10.38), 'Mettur': (77.80, 11.79), 'Neyveli': (79.48, 11.54),
        'Delhi': (77.21, 28.61), 'Mumbai': (72.88, 19.08), 'Kolkata': (88.36, 22.57), 'Bengaluru': (77.59, 12.97), 'Hyderabad': (78.49, 17.39), 'Thiruvananthapuram': (76.94, 8.52), 'Kochi': (76.27, 9.93), 'Ahmedabad': (72.57, 23.02),
        'Jaipur': (75.79, 26.91), 'Lucknow': (80.95, 26.85), 'Patna': (85.14, 25.59), 'Bhopal': (77.41, 23.26), 'Guwahati': (91.74, 26.14), 'Srinagar': (74.80, 34.08), 'Puducherry': (79.83, 11.94), 'Tirupati': (79.42, 13.63)}
SEA = (0, 0, 0, 0)


@lru_cache(8)
def _map_base(which, hl, h):
    """returns image and projection. which = 'tn' | 'india' | a state name"""
    if which == 'tn': ps = MAPS['tn_outline']
    elif which == 'india': ps = MAPS['india']
    else: ps = MAPS['states'][which]
    xs = [x for p in ps for x, _ in p]; ys = [y for p in ps for _, y in p]
    if which == 'india': xs = [x for x in xs if x < 97.6]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); k = math.cos(math.radians((y0 + y1) / 2)); sc = (h - 40) / (y1 - y0); w = int((x1 - x0) * k * sc + 40)
    pj = lambda x, y: (20 + (x - x0) * k * sc, 20 + (y1 - y) * sc)
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for p in ps: d.polygon([(a * S + 6 * S, b * S + 9 * S) for a, b in (pj(*q) for q in p)], fill=(0, 0, 0, 90))
    for p in ps: poly(d, [pj(*q) for q in p], '#ffe9b8', INK, 7)
    subs = MAPS['tn'] if which == 'tn' else ({n: {'p': v} for n, v in MAPS['states'].items()} if which == 'india' else {}); hd = dict(hl)
    for n, v in subs.items():
        for p in v['p']: poly(d, [pj(*q) for q in p], hd.get(n, '#ffe9b8'), '#c9a566' if n not in hd else INK, 2 if n not in hd else 4)
    for p in ps: ln(d, [pj(*q) for q in p] + [pj(*p[1])], INK, 6)
    return im, pj, w


def g_map(P, lt, at):
    """map. which='tn'|'india'|state, h, hl={district or state: color} (all at once, on at[0]), pins=[(town or (lon,lat), label)] (at[1:], one each),
    route=[towns] dashed line, dots=n small dots spread inside, flagcols=(c1, c2) for the dots"""
    h = P.get('h', 700); base, pj, w = _map_base(P['which'], (), h); im = base.copy(); padw = P.get('pad', 200)
    if P.get('hl') and lt >= at[0]: b2 = _map_base(P['which'], tuple(sorted(P['hl'].items())), h)[0]; a = on(lt, at[0], .4); im = b2.copy() if a >= 1 else Image.blend(im, b2, a)
    W2 = w + 2 * padw; out = Image.new('RGBA', (int(W2 * S), h * S), (0, 0, 0, 0)); out.alpha_composite(im, (padw * S, 0)); d = ImageDraw.Draw(out); g = lambda q: (lambda a: (a[0] + padw, a[1]))(pj(*(TOWN[q] if isinstance(q, str) else q)))
    if P.get('dots'):
        n = P['dots']; rnd = random.Random(P.get('seed', 3)); al = im.getchannel('A'); q = []; t0 = at[0]; cs = P.get('flagcols', (PAL[2],)); r0 = P.get('r', 9)
        while len(q) < n:
            x, y = rnd.randrange(30, w - 30), rnd.randrange(30, h - 30)
            if all(al.getpixel((int((x + a) * S), int((y + b) * S))) > 250 for a, b in ((0, 0), (14, 0), (-14, 0), (0, 14), (0, -14))) and all((x - a) ** 2 + (y - b) ** 2 > (2.1 * r0) ** 2 for a, b in q[-60:]): q.append((x, y))
        for k, (x, y) in enumerate(q):
            if lt > t0 + 1.4 * k / n: el(d, x + padw, y, r0, cs[k % len(cs)], INK, 3)
    if P.get('route'):
        R_ = [g(q) for q in P['route']]; L = [math.dist(a, b) for a, b in zip(R_, R_[1:])]; go = sum(L) * ez((lt - at[0]) / P.get('dur', 2.0)); s_ = 0
        for (a, b), l in zip(zip(R_, R_[1:]), L):
            u = 0
            while u < l and s_ + u < go: v = min(u + 15, l); f = lambda z: (a[0] + (b[0] - a[0]) * z / l, a[1] + (b[1] - a[1]) * z / l); ln(d, [f(u), f(v)], '#d63a4a', 8); u += 26
            s_ += l
        for q in R_: el(d, *q, 9, '#d63a4a')
    off = 1 if P.get('hl') or P.get('dots') or P.get('route') else 0
    for k, pin in enumerate(P.get('pins', [])):
        a = at[min(k + off, len(at) - 1)]
        if lt < a: continue
        x, y = g(pin[0]); p = ease_back(clamp((lt - a) / .4)); y2 = y - (1 - p) * 60; c = pin[2] if len(pin) > 2 else '#d63a4a'; poly(d, [(x, y2), (x - 21, y2 - 38), (x + 21, y2 - 38)], c); el(d, x, y2 - 48, 25, c); el(d, x, y2 - 48, 9, CREAM, INK, 3)
        lw = tw(pin[1], 48) + 34; right = x < W2 / 2 if P.get('side') is None else P['side'] == 'r'
        if P.get('alt') and k % 2: right = not right
        room = (W2 - x - 34) if right else (x - 34); lw = min(lw, room - 4); lx = x + 32 if right else x - 32 - lw; R(d, lx, y2 - 82, lx + lw, y2 - 18, CREAM, INK, 5, 14); txt(d, (lx + lw / 2, y2 - 50), pin[1], 48, INK, 'mm', lw - 18, S)
    return out


KIND = {k[2:]: v for k, v in list(globals().items()) if k.startswith('g_')}
_REG = {}
STYLE = None


def nsteps(kind, P):
    if kind == 'map': return max(1, (1 if P.get('hl') or P.get('dots') or P.get('route') else 0) + len(P.get('pins', [])))
    return len(P.get('rows') or P.get('pts') or [0])


TAIL = {'map': 2.6, 'assembly': 1.2, 'people': 2.2, 'count': 1.4, 'range': 1.7}


@lru_cache(90)
def _img(key, q):
    kind, P, at = _REG[key]
    if STYLE: PAL[:] = STYLE['pals'][P.get('pal', 'classic')]
    im = KIND[kind](P, q / FPS, at)
    if STYLE and P.get('theme'): im = STYLE['recolor'](im, P['theme'])
    return im.resize((im.width // S, im.height // S), Image.BOX)


def info_img(kind, P, a, t, resolve):
    """image of infographic at time t. a = resolved t_in"""
    key = kind + repr(P) + f'{a:.3f}'
    if key not in _REG:
        n = nsteps(kind, P); at = [resolve(x) - a for x in P['at']] if P.get('at') else [.1 + .35 * k for k in range(n)]
        if len(at) < n: WARN.add(f"INFO {kind}: 'at' has {len(at)} anchors but needs {n}"); at += [at[-1] + .35 * (k + 1) for k in range(n - len(at))]
        _REG[key] = (kind, P, at)
    at = _REG[key][2]; end = max(at + [0]) + max(TAIL.get(kind, 1.1), P.get('dur', 0) + .1)
    return _img(key, int(round(min(max(t - a, 0), end) * FPS)))
