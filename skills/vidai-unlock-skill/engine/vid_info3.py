"""14 more infographics + colour themes and textures for every card.
theme = 'cream' 'kraft' 'mint' 'sky' 'rose' 'night' 'blueprint' 'green' (left out = changes by itself), pal = 'classic' 'sunset' 'sea' 'temple' 'festival'"""
import math
import numpy as np
from vid_info import *
from vid_info2 import label
import vid_info as VI


def T0(r): return r[0] if isinstance(r, (tuple, list)) else r


def g_evidence(P, lt, at):
    """detective board: notes joined with red string. rows=[(label, icon|None)] 3 to 5"""
    rows = P['rows']; n = len(rows); im, d = canvas(1040, 640, False); pos = {3: [(180, 150), (520, 420), (860, 160)], 4: [(180, 150), (420, 450), (660, 160), (880, 450)], 5: [(160, 140), (340, 450), (530, 150), (710, 450), (890, 150)]}[n]
    for k in range(1, n):
        p = pr(lt, at[k] + .1, .4)
        if p > 0: a, b = (pos[k - 1][0], pos[k - 1][1] - 100), (pos[k][0], pos[k][1] - 100); ln(d, [a, (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p)], '#c8202f', 7)
    for k, (r, (x, y)) in enumerate(zip(rows, pos)):
        if lt < at[k]: continue
        q = ease_back(clamp((lt - at[k]) / .3)); a = math.radians([-5, 4, -3, 5, -4][k]); w, h = 118 * q, 116 * q; f = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); poly(d, [f(-w + 8, -h + 10), f(w + 8, -h + 10), f(w + 8, h + 10), f(-w + 8, h + 10)], (0, 0, 0, 80), None); poly(d, [f(-w, -h), f(w, -h), f(w, h), f(-w, h)], ['#fff7e0', '#ffe08a', '#cfe8f6', '#ffd0d0', '#d6f2cf'][k], INK, 5)
        if q > .9:
            if isinstance(r, tuple) and r[1]: ic = icon(r[1]); m = min(130 / ic.width, 110 / ic.height); ic = ic.resize((int(ic.width * m * S), int(ic.height * m * S)), Image.LANCZOS); im.alpha_composite(ic, (int(x * S - ic.width / 2), int((y - 26) * S - ic.height / 2))); txt(d, (x, y + 68), r[0], 50, INK, 'mm', 208, S)
            else: ls = T0(r).split('\n'); [txt(d, (x, y + 8 + 50 * (j - (len(ls) - 1) / 2)), l, 46, INK, 'mm', 206, S) for j, l in enumerate(ls[:3])]
    [el(d, x, y - 100, 14, '#d63a4a', INK, 4) for k, (x, y) in enumerate(pos) if lt >= at[k]]; return im


def g_podium(P, lt, at):
    """winners stand. rows=[(name, value) 1st, 2nd, 3rd]; appears 3rd, 2nd, 1st"""
    im, d = canvas(840, 600, False)
    for k, (cx, hh, c) in enumerate(((420, 330, '#f7c948'), (150, 230, '#c9d2dc'), (690, 160, '#d99a5a'))):
        a = at[2 - k]
        if lt < a or k >= len(P['rows']): continue
        p = ease_back(clamp((lt - a) / .5)); y = 590 - hh * p; R(d, cx - 130, y, cx + 130, 592, c, INK, 7, 14); txt(d, (cx, y + 66), k + 1, 92, INK, 'mm', None, S); r = P['rows'][k]; label(d, cx, y - 50, r[0], 50, 268)
        if hh > 200: txt(d, (cx, y + 160), r[1], 60, INK, 'mm', 230, S)
        else: txt(d, (cx, y + 130), r[1], 58, INK, 'mm', 230, S)
        if k == 0 and p > .95: poly(d, [(cx - 60, y - 96), (cx - 66, y - 166), (cx - 28, y - 132), (cx, y - 182), (cx + 28, y - 132), (cx + 66, y - 166), (cx + 60, y - 96)], '#f7a823', INK, 6)
    return im


def g_bubbles(P, lt, at):
    """bubbles, bigger = more. rows=[(label, value, text)] 2 to 4"""
    rows = P['rows']; mx = max(r[1] for r in rows); q = [max(90, 185 * math.sqrt(r[1] / mx)) for r in rows]; w = int(sum(2 * a for a in q) + 18 * len(q)); im, d = canvas(w, 400, False); x = 6
    for k, r in enumerate(rows):
        a = q[k] * ease_back(clamp((lt - at[k]) / .5)) if lt >= at[k] else 0; cx = x + q[k]; cy = 200 + 6 * math.sin(lt * 1.6 + k); x += 2 * q[k] + 18
        if a > 8: el(d, cx, cy, a, PAL[k % 8], INK, 7); d.arc(((cx - a * .8) * S, (cy - a * .8) * S, (cx + a * .8) * S, (cy + a * .8) * S), 200, 260, fill=(255, 255, 255), width=8 * S)
        if a > q[k] * .9: txt(d, (cx, cy - a * .14), r[2], min(100, a * .56), (255, 255, 255), 'mm', a * 1.6, S, 4, INK); txt(d, (cx, cy + a * .36), r[0], 50, (255, 255, 255), 'mm', a * 1.45, S, 3, INK)
    return im


def g_clock(P, lt, at):
    """24 hours or any whole cut into slices around a clock. rows=[(label, hours)], total (24), center"""
    rows = P['rows']; tot = P.get('total', 24); im, d = canvas(940, 520); cx, cy, r = 255, 252, 205; el(d, cx, cy, r + 16, INK, None); el(d, cx, cy, r, GREY, None); a0 = -90; ang = -90
    for k, x in enumerate(rows):
        p = pr(lt, at[k], .6); s = 360 * x[1] / tot
        if p > 0: d.pieslice(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), a0, a0 + s * p, fill=rgb(PAL[k % 8]), outline=INK, width=4 * S); ang = a0 + s * p; ly = 250 + (k - (len(rows) - 1) / 2) * 84; R(d, 508, ly - 24, 556, ly + 24, PAL[k % 8]); v = f'{x[1]}{P.get("suf", " மணி")}'; txt(d, (572, ly), x[0], 50, INK, 'lm', 320 - tw(v, 50), S); txt(d, (904, ly), v, 50, INK, 'rm', None, S)
        a0 += s
    [ln(d, [(cx + (r - 20) * math.cos(a), cy + (r - 20) * math.sin(a)), (cx + (r - 3) * math.cos(a), cy + (r - 3) * math.sin(a))], INK, 6) for a in [i * math.pi / 6 for i in range(12)]]; a = math.radians(ang); ln(d, [(cx, cy), (cx + r * .82 * math.cos(a), cy + r * .82 * math.sin(a))], INK, 13); el(d, cx, cy, 20, '#d63a4a', INK, 5); return im


def g_equation(P, lt, at):
    """A + B = C with icons. rows=[(label, icon|text)], ops=['+', '='] """
    rows = P['rows']; n = len(rows); ops = P.get('ops') or ['+'] * (n - 2) + ['=']; bw = 250; g = 84; w = n * bw + (n - 1) * g + 12; im, d = canvas(w, 340, False)
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        x = 6 + k * (bw + g); q = ease_back(clamp((lt - at[k]) / .35)); last = k == n - 1; R(d, x + bw / 2 * (1 - q), 8 + 120 * (1 - q), x + bw - bw / 2 * (1 - q), 236 + 8 - 120 * (1 - q), '#f7c948' if last else CREAM, INK, 7, 28)
        if q > .95:
            try: ic = icon(r[1]); m = min(190 / ic.width, 180 / ic.height); ic = ic.resize((int(ic.width * m * S), int(ic.height * m * S)), Image.LANCZOS); im.alpha_composite(ic, (int((x + bw / 2) * S - ic.width / 2), int(126 * S - ic.height / 2)))
            except KeyError: txt(d, (x + bw / 2, 126), r[1], 96, '#b3202f', 'mm', bw - 40, S)
            label(d, x + bw / 2, 296, r[0], 44, bw + 60)
        if k: el(d, x - g / 2, 126, 37, '#d63a4a', INK, 5); txt(d, (x - g / 2, 122), ops[k - 1], 64, (255, 255, 255), 'mm', None, S)
    return im


def g_tree(P, lt, at):
    """one root, many branches. rows=[root, child, child, ...] up to 4 children"""
    rows = P['rows']; ch = rows[1:]; n = len(ch); st = 250; w = max(st * n + 20, 460); im, d = canvas(w, 420, False); X = [w / 2 + (k - (n - 1) / 2) * st for k in range(n)]
    for k, x in enumerate(X):
        p = pr(lt, at[k + 1] - .15, .35)
        if p > 0: q = [(w / 2, 110), (w / 2, 200), (x, 200), (x, 290)]; L = [90, abs(x - w / 2), 90]; go = sum(L) * p; pts = [q[0]]; [pts.append((a[0] + (b[0] - a[0]) * clamp((go - sum(L[:i])) / max(L[i], 1)), a[1] + (b[1] - a[1]) * clamp((go - sum(L[:i])) / max(L[i], 1)))) for i, (a, b) in enumerate(zip(q, q[1:])) if go > sum(L[:i])]; ln(d, pts, INK, 11)
    if lt >= at[0]: c = min(tw(T0(rows[0]), 58) + 60, w - 10); R(d, w / 2 - c / 2, 8, w / 2 + c / 2, 118, '#d63a4a', INK, 7, 30); txt(d, (w / 2, 62), T0(rows[0]), 58, (255, 255, 255), 'mm', c - 30, S)
    for k, x in enumerate(X):
        if lt >= at[k + 1] + .15: R(d, x - 116, 286, x + 116, 410, PAL[(k + 1) % 8], INK, 6, 22); ls = T0(ch[k]).split('\n'); [txt(d, (x, 348 + 48 * (j - (len(ls) - 1) / 2)), l, 44, (255, 255, 255), 'mm', 208, S, 3, INK) for j, l in enumerate(ls[:2])]
    return im


def g_chat(P, lt, at):
    """phone chat. name, rows=[(text, 'in'|'out')] up to 4 (imagined talk, never a real person's words)"""
    rows = P['rows']; im, d = canvas(560, 760, False); R(d, 6, 6, 552, 752, '#22252e', INK, 8, 56); R(d, 28, 40, 530, 716, '#e6ddcf', None, 0, 26); R(d, 28, 40, 530, 124, '#1f7a6d', None, 0, 26); el(d, 78, 82, 28, '#f7c948', INK, 4); txt(d, (124, 82), P.get('name', 'நண்பன்'), 50, (255, 255, 255), 'lm', 380, S); y = 150
    for k, (t, s) in enumerate(rows):
        ls = []
        for q in t.split('\n'):      # long words go to the next line, the letters never get smaller
            for z in q.split():
                if ls and ls[-1] and tw(ls[-1] + ' ' + z, 50) <= 360: ls[-1] += ' ' + z
                else: ls.append(z)
            ls.append('')
        ls = [q for q in ls if q]; h = 34 + 50 * len(ls); w = min(max(tw(l, 50) for l in ls) + 50, 410)
        if lt >= at[k]: x = 46 if s == 'in' else 512 - w; R(d, x, y, x + w, y + h, '#ffffff' if s == 'in' else '#c9f2b0', INK, 4, 22); [txt(d, (x + 24, y + 42 + 50 * j), l, 50, INK, 'lm', w - 40, S) for j, l in enumerate(ls)]
        elif k and lt >= at[k] - .7 and s == 'in': R(d, 46, y, 150, y + 60, '#ffffff', INK, 4, 26); [el(d, 72 + 26 * j, y + 30 - 6 * max(0, math.sin(lt * 9 - j)), 7, '#7a8698', None) for j in range(3)]
        y += h + 24
    return im


def g_bill(P, lt, at):
    """shop bill that prints line by line. title, rows=[(item, amount text)], total (text)"""
    rows = P['rows']; w = 600; h = 250 + 74 * len(rows); im, d = canvas(w, h, False); z = [(12 + k * 24, h - 14 - 16 * (k % 2)) for k in range(25)]; poly(d, [(12, 10), (588, 10)] + z[::-1], '#fffdf4', INK, 5); txt(d, (300, 62), P['title'], 52, '#b3202f', 'mm', 520, S); [ln(d, [(36 + 24 * k, 104), (50 + 24 * k, 104)], INK, 4) for k in range(22)]
    for k, r in enumerate(rows):
        if lt >= at[k]: y = 148 + 74 * k; v = tw(r[1], 56); txt(d, (40, y), r[0], 50, INK, 'lm', 500 - v, S); txt(d, (560, y), r[1], 56, INK, 'rm', None, S)
    y = 130 + 74 * len(rows); ln(d, [(36, y), (564, y)], INK, 5)
    if lt >= at[-1] + .4: txt(d, (40, y + 50), P.get('tl', 'மொத்தம்'), 52, INK, 'lm', 250, S); txt(d, (560, y + 50), P['total'], 62, '#b3202f', 'rm', 300, S)
    return im


def g_target(P, lt, at):
    """arrows hit the target. rows=[labels] up to 3, last one hits the centre"""
    rows = P['rows']; n = len(rows); im, d = canvas(900, 560, False); cx, cy = 280, 280; [el(d, cx, cy, q, c, INK, 5) for q, c in ((262, '#d63a4a'), (205, '#fff7e0'), (150, '#d63a4a'), (94, '#fff7e0'), (44, '#f7c948'))]
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        q = clamp((lt - at[k]) / .18); hx, hy = [(cx - 60, cy + 170), (cx + 110, cy - 96), (cx, cy)][k + 3 - n]; o = 420 * (1 - q); x, y = hx + o, hy - o * .35; ln(d, [(x, y), (x + 190, y - 66)], INK, 15); ln(d, [(x, y), (x + 190, y - 66)], '#8a5a30', 8); poly(d, [(x + 170, y - 80), (x + 222, y - 104), (x + 232, y - 74), (x + 184, y - 42)], PAL[k % 8], INK, 4)
        if q >= 1: label(d, 720, [430, 150, 290][k + 3 - n], T0(r), 46, 340, PAL[k % 8], (255, 255, 255))
    return im


def g_venn(P, lt, at):
    """two groups and what they share. rows=[left, right, middle]"""
    im, d = canvas(860, 500, False); r = P['rows']; o = 60 * (1 - pr(lt, at[2] - .1, .6)); a, b = (290 - o, 250), (570 + o, 250); lay_ = Image.new('RGBA', im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(lay_)
    if lt >= at[0]: el(e, *a, 225, PAL[0], INK, 7)
    if lt >= at[1]: l2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); el(ImageDraw.Draw(l2), *b, 225, rgb(PAL[1]) + (190,), INK, 7); lay_.alpha_composite(l2)
    im.alpha_composite(lay_); d = ImageDraw.Draw(im)
    for k, x in ((0, a[0] - 82), (1, b[0] + 82)):
        if lt >= at[k]: ls = T0(r[k]).split('\n'); [txt(d, (x, 190 + 54 * (j - (len(ls) - 1) / 2)), l, 48, (255, 255, 255), 'mm', 250, S, 4, INK) for j, l in enumerate(ls)]
    if lt >= at[2] + .3: label(d, 430, 330, T0(r[2]), 48, 300, '#f7c948')
    return im


def g_rocket(P, lt, at):
    """growth with a rocket on the curve. a, b labels, frm, to texts"""
    im, d = canvas(900, 560); ln(d, [(70, 60), (70, 470), (840, 470)], INK, 8); p = ez(lt / 1.8); f = lambda u: (90 + 620 * u, 450 - 330 * u ** 2.3); q = [f(p * k / 50) for k in range(51)]; ln(d, q, INK, 18) if p > .02 else None; ln(d, q, '#f7a823', 11) if p > .02 else None; x, y = f(p); x1, y1 = f(max(p - .02, 0)); a = math.atan2(y - y1, x - x1) if p > .02 else 0; g = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
    poly(d, [g(-40, -15), g(-84 - 16 * math.sin(lt * 30), 0), g(-40, 15)], '#ff7a2e', None); poly(d, [g(-44, -24), g(20, -24), g(74, 0), g(20, 24), g(-44, 24)], '#ffffff', INK, 5); poly(d, [g(-44, -24), g(-66, -48), g(-14, -24)], '#d63a4a', INK, 4); poly(d, [g(-44, 24), g(-66, 48), g(-14, 24)], '#d63a4a', INK, 4); el(d, *g(14, 0), 11, '#3f7fd0', INK, 4)
    txt(d, (90, 400), P['frm'], 60, INK, 'lm', 280, S); txt(d, (110, 508), P['a'], 48, INK, 'lm', 280, S); txt(d, (820, 508), P['b'], 48, INK, 'rm', 280, S)
    if p > .97: label(d, 300, 110, P['to'], 76, 440, '#f7c948', '#b3202f')
    return im


def g_waffle(P, lt, at):
    """100 squares, n are coloured. n, text, label"""
    im, d = canvas(820, 480); m = int(P['n'] * ez(lt / 1.4) + .5)
    for k in range(100): x, y = 34 + (k // 10) * 40, 34 + (9 - k % 10) * 40; R(d, x, y, x + 34, y + 34, P.get('color', PAL[2]) if k < m else GREY, INK, 3, 7)
    txt(d, (620, 180), P.get('text', f"{P['n']}%"), 130, P.get('color', '#b3202f'), 'mm', 340, S); ls = P['label'].split('\n'); [txt(d, (620, 300 + 56 * j), l, 48, INK, 'mm', 340, S) for j, l in enumerate(ls[:2])]; return im


def g_road(P, lt, at):
    """winding journey with milestones. rows=[(small, label)] 3 to 5"""
    rows = P['rows']; n = len(rows); w = 1060; im, d = canvas(w, 640, False); f = lambda u: (70 + (w - 140) * u, 320 + 110 * math.sin(u * math.pi * (n - 1) + math.pi / 2)); q = [f(k / 80) for k in range(81)]; ln(d, q, INK, 76); ln(d, q, '#4a4a5c', 64); [ln(d, [f(k / 40), f((k + .5) / 40)], '#ffe48a', 6) for k in range(40)]; last = max([k for k in range(n) if lt >= at[k]] or [0])
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        x, y = f(k / (n - 1)); p = ease_back(clamp((lt - at[k]) / .35)); el(d, x, y, 34 * p, PAL[k % 8], INK, 6); txt(d, (x, y - 1), k + 1, 40, (255, 255, 255), 'mm', None, S, 3, INK); lx = min(max(x, 135), w - 135)
        if p > .9: ty = min(max(y - 142 if y < 320 else y + 142, 88), 552); label(d, lx, ty - 42, r[0], 50, 260, '#f7c948'); label(d, lx, ty + 42, r[1], 48, 290)
    return im


def g_radar(P, lt, at):
    """strength web. rows=[(label, 0..1)] 5 or 6"""
    rows = P['rows']; n = len(rows); im, d = canvas(1020, 640); cx, cy, r = 510, 322, 205; g = lambda k, q: (cx + r * q * math.cos(2 * math.pi * k / n - math.pi / 2), cy + r * q * math.sin(2 * math.pi * k / n - math.pi / 2)); p = ez(lt / 1.2)
    for q in (1, .75, .5, .25): poly(d, [g(k, q) for k in range(n)], '#f3e7c8' if q in (1, .5) else CREAM, '#b8a47c', 3)
    [ln(d, [(cx, cy), g(k, 1)], '#b8a47c', 3) for k in range(n)]; L = Image.new('RGBA', im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(L); poly(e, [g(k, x[1] * p) for k, x in enumerate(rows)], rgb(PAL[2]) + (150,), PAL[2], 8); im.alpha_composite(L); d = ImageDraw.Draw(im); [el(d, *g(k, x[1] * p), 12, '#f7c948') for k, x in enumerate(rows)]
    for k, x in enumerate(rows): u, v = g(k, 1.19); an = 'mm' if abs(u - cx) < 40 else 'lm' if u > cx else 'rm'; txt(d, (u, v), x[0], 50, INK, an, 255, S)
    return im


for _k, _v in list(globals().items()):
    if _k.startswith('g_') and _k[2:] not in VI.KIND: VI.KIND[_k[2:]] = _v
VI.TAIL.update(rocket=2.2, waffle=1.6, radar=1.4, bubbles=1.2, clock=1.2)

# ------------------------------------------------------------------ colour themes: card colour, ink colour, accent text, texture
THEME = {'cream': None, 'kraft': ('#e9c795', '#2b1b17', '#9c1826', 'grain'), 'mint': ('#dcf5e4', '#14342a', '#b3202f', 'dots'), 'sky': ('#dcecff', '#13264a', '#b3202f', 'dots'), 'rose': ('#ffe2e0', '#40141c', '#a81830', 'lines'),
         'night': ('#251c4a', '#fff3d0', '#ffd45e', 'dots'), 'blueprint': ('#1f4f94', '#ffffff', '#ffe08a', 'grid'), 'green': ('#1f4a3a', '#f6f3dc', '#ffe08a', 'grain')}
PALS = {'classic': list(PAL), 'sunset': ['#ff7a4d', '#ffb52e', '#d6336c', '#8a3ab9', '#ff9f8a', '#e8590c', '#5f3dc4', '#c2255c'], 'sea': ['#1098ad', '#f59f00', '#e8590c', '#37b24d', '#1c7ed6', '#ae3ec9', '#0ca678', '#5c7cfa'],
        'temple': ['#e07a3a', '#2f8f86', '#b8324a', '#d9a72e', '#4a6fb5', '#8a4a9c', '#5f9a3f', '#c2542e'], 'festival': ['#f7b500', '#e0318c', '#12b5a6', '#7a4de8', '#ff6b35', '#2f9e44', '#1c7ed6', '#c92a2a']}
ORDER = ['cream', 'sky', 'kraft', 'mint', 'rose', 'cream', 'night', 'sky', 'kraft', 'blueprint', 'mint', 'green']; PORD = list(PALS)
OWN = {'map', 'iceberg', 'breaking', 'chat', 'battery', 'evidence', 'puzzle', 'funnel', 'target', 'cal'}

DARKOK = {'bars', 'cols', 'line', 'pie', 'timeline', 'people', 'assembly', 'range', 'gauge', 'thermo', 'coins', 'clock', 'waffle', 'radar'}


def assign(specs):
    """give every infographic its own look, in scene order, so two in a row never match"""
    k = 0
    for s in specs:
        for q in s['items']:
            if q[0] != 'info': continue
            P = q[2]; k += 1; P.setdefault('pal', PORD[k % 5])
            if q[1] in OWN: P['theme'] = 'cream'; continue
            if 'theme' not in P: t = ORDER[k % len(ORDER)]; P['theme'] = t if q[1] in DARKOK or t not in ('night', 'blueprint', 'green') else ('rose' if k % 2 else 'sky')


def _pattern(h, w, k):
    y, x = np.mgrid[0:h, 0:w]
    if k == 'dots': return np.where((x % 44 - 22) ** 2 + (y % 44 - 22) ** 2 < 24, 1.0, 0) * 16
    if k == 'lines': return np.where((x + y) % 40 < 5, 1.0, 0) * 12
    if k == 'grid': return np.where((x % 60 < 3) | (y % 60 < 3), 1.0, 0) * 22
    r = np.random.default_rng(1).integers(-9, 10, (h // 2 + 1, w // 2 + 1)); return np.repeat(np.repeat(r, 2, 0), 2, 1)[:h, :w].astype(float)


def recolor(im, theme):
    """swap card / ink colours and add the texture, keeps every other colour"""
    t = THEME.get(theme)
    if not t: return im
    a = np.asarray(im).copy(); c = a[:, :, :3].astype(np.float32); c0, c1 = np.float32(rgb(CREAM)), np.float32(INK); v = c1 - c0; u = np.clip(((c - c0) @ v) / (v @ v), 0, 1)[..., None]; dist = np.abs(c - (c0 + u * v)).max(2)
    n0, n1 = np.float32(rgb(t[0])), np.float32(rgb(t[1])); dark = n0.sum() < 380; pat = _pattern(*dist.shape, t[3])[..., None] * (1 if dark else -1) * (1 - u); k = np.clip((16 - dist) / 8, 0, 1)[..., None]; out = c * (1 - k) + (n0 + u * (n1 - n0) + pat) * k
    red = np.float32(rgb('#b3202f')); vr = red - c0; ur = np.clip(((c - c0) @ vr) / (vr @ vr), 0, 1)[..., None]; dr = np.abs(c - (c0 + ur * vr)).max(2); kr = (np.clip((14 - dr) / 7, 0, 1) * (ur[..., 0] > .25))[..., None] * (1 - k); out = out * (1 - kr) + (n0 + ur * (np.float32(rgb(t[2])) - n0)) * kr
    if dark:
        for g in (GREY, '#f3e7c8', '#fbf2dc', '#dccfb2'): kg = (np.abs(c - np.float32(rgb(g))).max(2) < 5)[..., None] * (1 - k); out = out * (1 - kg) + (n0 + .16 * (255 - n0)) * kg
    a[:, :, :3] = np.clip(out, 0, 255); return Image.fromarray(a, 'RGBA')


VI.STYLE = dict(recolor=recolor, pals=PALS)
