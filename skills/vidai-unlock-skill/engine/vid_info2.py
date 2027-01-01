"""18 creative infographics. Same use as vid_info: ('info', kind, {...}, (x,y), t_in, t_out)"""
import math
from vid_info import *


def label(d, cx, cy, s, px=42, maxw=300, f=CREAM, c=INK): lw = min(tw(s, px) + 34, maxw); R(d, cx - lw / 2, cy - px * .8, cx + lw / 2, cy + px * .8, f, INK, 5, 16); txt(d, (cx, cy), s, px, c, 'mm', lw - 18, S)


def g_scale(P, lt, at):
    """weighing scale. rows=[(label, weight), (label, weight)]: the heavier side goes down on the 2nd anchor"""
    (a, wa), (b, wb) = P['rows'][0][:2], P['rows'][1][:2]; im, d = canvas(840, 600, False); p = pr(lt, at[1], .9); sw = math.sin(lt * 5) * .03 * max(0, 1 - max(0, lt - at[1]) / 2)
    ang = (.12 if lt >= at[0] else 0) * -1 * (1 - p) + p * max(-.24, min(.24, (wb - wa) / max(wa, wb) * .5)) + sw; cx, cy = 420, 90; R(d, 400, 90, 440, 540, '#c9902a', INK, 6, 8); R(d, 270, 530, 570, 580, '#8a5a30', INK, 6, 16); q = [(cx - 270 * math.cos(ang), cy - 270 * math.sin(ang)), (cx + 270 * math.cos(ang), cy + 270 * math.sin(ang))]; ln(d, q, INK, 24); ln(d, q, '#f7c948', 13); el(d, cx, cy, 26, '#d63a4a', INK, 6)
    for k, ((x, y), s, c) in enumerate(zip(q, (a, b), (P.get('ca', PAL[1]), P.get('cb', PAL[2])))):
        ln(d, [(x, y), (x - 110, y + 230)], INK, 4); ln(d, [(x, y), (x + 110, y + 230)], INK, 4)
        if lt >= at[k]: z = 86 * ease_back(clamp((lt - at[k]) / .35)); R(d, x - z, y + 228 - z * 1.2, x + z, y + 230, c, INK, 6, 14); len(P['rows'][k]) > 2 and txt(d, (x, y + 180), P['rows'][k][2], 60, (255, 255, 255), 'mm', 150, S, 3, INK)      # a bare weight means nothing to the viewer: it is not written
        d.pieslice(((x - 124) * S, (y + 176) * S, (x + 124) * S, (y + 284) * S), 0, 180, fill=rgb('#e0a52f'), outline=INK, width=6 * S)
        if lt >= at[k]: label(d, min(max(x, 145), 695), y + 330, s, 50, 280)
    return im


def g_gauge(P, lt, at):
    """speed meter. value 0..1, text, label, low, high"""
    im, d = canvas(620, 470); cx, cy, r = 310, 310, 230; v = P['value'] * ez(lt / 1.3) + .012 * math.sin(lt * 14) * max(0, 1 - lt / 2.4)
    for k, c in enumerate(['#3fa45f', '#9bbf3f', '#f7c948', '#f0902e', '#d63a4a']): d.pieslice(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), 180 + 36 * k, 216 + 36 * k, fill=rgb(c), outline=INK, width=5 * S)
    d.pieslice(((cx - 140) * S, (cy - 140) * S, (cx + 140) * S, (cy + 140) * S), 180, 360, fill=rgb(CREAM), outline=INK, width=5 * S); a = math.pi * (1 - v); x, y = cx + 196 * math.cos(a), cy - 196 * math.sin(a); u = (math.sin(a) * 11, math.cos(a) * 11); poly(d, [(cx - u[0], cy - u[1]), (x, y), (cx + u[0], cy + u[1])], '#2b1b17'); el(d, cx, cy, 24, '#d63a4a', INK, 5)
    txt(d, (84, 350), P.get('low', ''), 46, INK, 'lm', 170, S); txt(d, (536, 350), P.get('high', ''), 46, INK, 'rm', 170, S); txt(d, (310, 412), P['text'], 60, '#b3202f', 'mm', 540, S); return im


def g_thermo(P, lt, at):
    """thermometer that fills to a goal. value 0..1, text, label, color"""
    im, d = canvas(520, 640); p = P['value'] * ez(lt / 1.4); c = P.get('color', PAL[2]); R(d, 70, 40, 150, 500, '#f0e4c8', INK, 6, 40); el(d, 110, 530, 66, c, INK, 6); y = 480 - 410 * p; R(d, 88, y, 132, 510, c, None, 0, 20)
    for k in range(6): ln(d, [(154, 80 + 78 * k), (184 if k % 2 == 0 else 172, 80 + 78 * k)], INK, 5)
    yy = min(max(y, 100), 420); poly(d, [(196, yy), (226, yy - 26), (226, yy + 26)], INK, None); txt(d, (240, yy), P['text'], 72, '#b3202f', 'lm', 250, S); txt(d, (350, 540), P['label'], 50, INK, 'mm', 290, S); return im


def g_coins(P, lt, at):
    """coin stacks grow. rows=[(label, value_text, number_of_coins max 12)]"""
    rows = P['rows']; st = 250; w = st * len(rows) + 30; im, d = canvas(w, 560); ln(d, [(28, 444), (w - 32, 444)], INK, 6)
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        cx = 15 + st * (k + .5); n = r[2]; m = min(n, int((lt - at[k]) / .06) + 1)
        for j in range(m): y = 424 - j * 25; dy = -40 * (1 - clamp((lt - at[k] - j * .06) / .12)); R(d, cx - 74, y - 13 + dy, cx + 74, y + 17 + dy, '#f7c948' if j % 2 else '#f0b52e', INK, 4, 14)
        yt = 424 - m * 25; txt(d, (cx, yt - 34), r[1], 52, '#b3202f', 'mm', st - 14, S); txt(d, (cx, 496), r[0], 50, INK, 'mm', st - 16, S)
    return im


def g_stairs(P, lt, at):
    """steps up to a goal with a flag. rows=[labels] 3 to 5"""
    rows = P['rows']; n = len(rows); w = P.get('w', 900); h = 620; im, d = canvas(w, h, False); st = (w - 20) / n; last = max([k for k in range(n) if lt >= at[k]] or [-1])
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        p = ez((lt - at[k]) / .35); top = h - 20 - (150 + 74 * k) * p; R(d, 10 + st * k, top, 10 + st * (k + 1) - 6, h - 14, PAL[k % 8], INK, 6, 10)
        if p > .9:
            ls = (r[0] if isinstance(r, tuple) else r).split('\n')[:2]; big = len(ls) == 1 and len(ls[0]) <= 7; px = 92 if big else 54      # a number is big and in the middle of its step
            [txt(d, (10 + st * (k + .5) - 3, (top + h - 14) / 2 + 60 * (j - (len(ls) - 1) / 2)), l, px, (255, 255, 255), 'mm', st - 24, S, 4, INK) for j, l in enumerate(ls)]
            if k == last: x = 10 + st * (k + .5); ln(d, [(x, top), (x, top - 124)], INK, 8); poly(d, [(x + 3, top - 122), (x + 84, top - 98 + 6 * math.sin(lt * 6)), (x + 3, top - 72)], '#d63a4a')
    return im


def g_iceberg(P, lt, at):
    """what people see / what is hidden. top, rows=[hidden labels] (at[0] = top, then one each)"""
    rows = P['rows'][1:]; im, d = canvas(820, 760, False); R(d, 0, 220, 818, 756, '#2f83b0', INK, 6, 30); poly(d, [(290, 226), (350, 90), (420, 40), (480, 110), (540, 226)], '#f4fbff', INK, 6); poly(d, [(170, 230), (650, 230), (690, 420), (560, 660), (400, 736), (230, 620), (130, 400)], '#a9d8ee', INK, 6); poly(d, [(170, 230), (300, 230), (260, 600), (130, 400)], '#c7e8f6', None)
    ln(d, [(6 + x, 222 + 6 * math.sin(x / 40 + lt * 2)) for x in range(0, 808, 12)], '#ffffff', 8)
    if lt >= at[0]: label(d, 415, 160, P['rows'][0], 46, 420, '#f7c948')
    for k, r in enumerate(rows):
        if lt >= at[k + 1]: label(d, 410, 300 + 96 * k, r, 50, 470)
    return im


def g_funnel(P, lt, at):
    """many -> few. rows=[(label, value_text)] 3 or 4"""
    rows = P['rows']; n = len(rows); w = 820; im, d = canvas(w, 130 * n + 20, False)
    for k, r in enumerate(rows):
        if lt < at[k]: continue
        f = lambda j: 400 - 230 * j / n; a, b = f(k), f(k + 1); y = 6 + 130 * k; p = ez((lt - at[k]) / .3); a *= p; b *= p; poly(d, [(410 - a, y), (410 + a, y), (410 + b, y + 118), (410 - b, y + 118)], PAL[k % 8], INK, 6)
        if p > .9: txt(d, (410, y + 32), r[1], 58, (255, 255, 255), 'mm', b * 1.8, S, 3, INK); txt(d, (410, y + 90), r[0], 46, (255, 255, 255), 'mm', b * 1.75, S, 2, INK)
    return im


def g_puzzle(P, lt, at):
    """pieces of one answer lock together. rows=[4 labels]"""
    im, d = canvas(800, 560, False)
    for k, r in enumerate(P['rows'][:4]):
        if lt < at[k]: continue
        i, j = k % 2, k // 2; p = ez((lt - at[k]) / .45); dx, dy = (1 - p) * (-90 if i == 0 else 90), (1 - p) * (-70 if j == 0 else 70); x, y = 30 + 370 * i + dx, 20 + 260 * j + dy; c = PAL[k]; R(d, x, y, x + 366, y + 256, c, INK, 6, 12)
        if i == 0: el(d, x + 366, y + 128, 36, c, INK, 6); R(d, x + 300, y + 86, x + 362, y + 170, c, None)
        if j == 0: el(d, x + 183, y + 256, 36, c, INK, 6); R(d, x + 141, y + 200, x + 225, y + 252, c, None)
        r = r[0] if isinstance(r, tuple) else r; ls = r.split('\n'); [txt(d, (x + 176, y + 118 + 56 * (m - (len(ls) - 1) / 2)), l, 50, (255, 255, 255), 'mm', 280, S, 3, INK) for m, l in enumerate(ls[:2])]
    for k in range(4):          # tabs again on top so neighbours do not hide them
        if lt >= at[k] + .45:
            i, j = k % 2, k // 2; x, y = 30 + 370 * i, 20 + 260 * j
            if i == 0: d.pieslice(((x + 332) * S, (y + 92) * S, (x + 404) * S, (y + 164) * S), -92, 92, fill=rgb(PAL[k]), outline=INK, width=6 * S); R(d, x + 340, y + 98, x + 372, y + 158, PAL[k], None)
            if j == 0: d.pieslice(((x + 147) * S, (y + 222) * S, (x + 219) * S, (y + 294) * S), -2, 182, fill=rgb(PAL[k]), outline=INK, width=6 * S); R(d, x + 153, y + 230, x + 213, y + 262, PAL[k], None)
    return im


def g_tug(P, lt, at):
    """tug of war. a, b names, win = -1..1 (right side wins = 1), ca, cb"""
    im, d = canvas(980, 380, False); p = pr(lt, .5, 1.2) * P['win']; off = 130 * p + 6 * math.sin(lt * 9); ca, cb = P.get('ca', PAL[1]), P.get('cb', PAL[2]); ln(d, [(150 + off * .6, 200), (830 + off * .6, 200)], INK, 15); ln(d, [(150 + off * .6, 200), (830 + off * .6, 200)], '#c98a4c', 8); mx = 490 + off; poly(d, [(mx - 18, 204), (mx + 18, 204), (mx, 262)], '#d63a4a')
    ln(d, [(490, 90), (490, 330)], (43, 27, 23, 120), 4)
    for s, c, base in ((-1, ca, 180), (1, cb, 800)):
        for j in range(3): x = base + s * 0 + (j - 1) * 74 + off * .6; tilt = -s * 16 * (1 if s * P['win'] < 0 else -.6); el(d, x + tilt * -1, 142, 24, '#b97a4e'); poly(d, [(x - 22 - tilt, 168), (x + 22 - tilt, 168), (x + 20 + tilt, 262), (x - 20 + tilt, 262)], c); ln(d, [(x - 8 + tilt, 262), (x - 14 + tilt * 1.8, 316)], INK, 12); ln(d, [(x + 10 + tilt, 262), (x + 14 + tilt * 1.8, 316)], INK, 12)
    label(d, 180, 48, P['a'], 48, 330, ca, (255, 255, 255)); label(d, 800, 48, P['b'], 48, 330, cb, (255, 255, 255)); return im


def g_race(P, lt, at):
    """race track. rows=[(name, finish 0..1, value_text)]"""
    rows = P['rows']; w = 940; h = 120 * len(rows) + 40; im, d = canvas(w, h); p = ez(lt / P.get('dur', 2.2)); d.rounded_rectangle((14 * S, 16 * S, (w - 18) * S, (h - 26) * S), 20 * S, fill=rgb('#c8664a'))
    for j in range(int((h - 44) / 20)): [R(d, w - 92 + 20 * i, 18 + 20 * j, w - 72 + 20 * i, 38 + 20 * j, '#ffffff' if (i + j) % 2 else '#2b1b17', None, 0, 0) for i in range(3)]
    for k, r in enumerate(rows):
        y = 70 + 120 * k
        if k: ln(d, [(16, y - 60), (w - 20, y - 60)], '#ffffff', 5)
        x = 60 + (w - 185) * r[1] * p; c = PAL[k % 8]; leg = 12 * math.sin(lt * 16 + k) * (1 if p < .99 else .2); ln(d, [(x, y + 16), (x - 16 - leg, y + 44)], INK, 9); ln(d, [(x, y + 16), (x + 16 + leg, y + 44)], INK, 9); R(d, x - 18, y - 16, x + 18, y + 22, c, INK, 4, 10); el(d, x + 4, y - 32, 18, '#b97a4e'); nw = min(tw(r[0], 48) + 28, 330)
        tx = x + 34 if x < w / 2 else x - 34 - nw; R(d, tx, y - 32, tx + nw, y + 26, CREAM, INK, 4, 12); txt(d, (tx + nw / 2, y - 3), r[0], 48, INK, 'mm', nw - 14, S)
        if len(r) > 2 and p > .97: txt(d, (tx + nw + 18, y - 3) if x < w / 2 else (tx - 18, y - 3), r[2], 50, (255, 255, 255), 'lm' if x < w / 2 else 'rm', 220, S, 3, INK)
    return im


def g_paper(P, lt, at):
    """newspaper clipping with OUR summary line (never a real paper's name or a fake quote). top, rows=[big line, second line]"""
    im, d = canvas(860, 520, False); poly(d, [(16, 20), (846, 8), (836, 500), (28, 512)], '#f6f0e0', INK, 6); txt(d, (430, 62), P.get('top', 'செய்தி சுருக்கம்'), 48, '#7a6a50', 'mm', 700, S); ln(d, [(50, 96), (810, 92)], INK, 6); ln(d, [(50, 106), (810, 102)], INK, 2)
    for k, r in enumerate(P['rows'][:2]):
        if lt >= at[k]: txt(d, (430, 172 + 84 * k), r, 72 if k == 0 else 50, '#b3202f' if k == 0 else INK, 'mm', 760, S)
    R(d, 60, 318, 330, 470, '#cfc4a8', '#8c8472', 4, 4); poly(d, [(80, 460), (160, 370), (220, 430), (260, 390), (316, 460)], '#a59c86', None); [ln(d, [(360, 330 + 28 * j), (800 - 60 * (j % 3), 330 + 28 * j)], '#c2b79a', 8) for j in range(5)]; return im


def g_breaking(P, lt, at):
    """news strip that slides in. head, text"""
    w = P.get('w', 1240); im, d = canvas(w, 170, False); x = -w * (1 - ez(lt / .45)); hw = tw(P['head'], 54) + 64; R(d, x + 4, 14, x + w - 6, 156, '#1c2a63', INK, 6, 12); R(d, x + 4, 14, x + hw, 156, '#d6283a' if int(lt * 2.5) % 2 or lt > 2 else '#b01c2c', INK, 6, 12); txt(d, (x + hw / 2, 84), P['head'], 54, (255, 255, 255), 'mm', None, S); txt(d, (x + hw + 34, 84), P['text'], 60, (255, 255, 255), 'lm', w - hw - 70, S); return im


def g_split(P, lt, at):
    """a 100-rupee style strip cut into parts. rows=[(label, percent, color)], text (whole value)"""
    rows = P['rows']; w = P.get('w', 980); im, d = canvas(w, 420, False); tot = sum(r[1] for r in rows); label(d, w / 2, 48, P['text'], 56, 520, '#f7c948'); x = 20; cut = pr(lt, at[0] - .05, .4); gap = 14 * cut; W0 = w - 40 - gap * (len(rows) - 1)
    for k, r in enumerate(rows):
        q = W0 * r[1] / tot; o = lt >= at[k]; c = (r[2] if len(r) > 2 else PAL[k % 8]) if o else '#a9c9a0'; R(d, x, 120, x + q, 280, c, INK, 6, 12)
        if o: txt(d, (x + q / 2, 200), f'{r[1]}%', 62, (255, 255, 255), 'mm', q - 20, S, 3, INK); lw = min(max(q, 170), 330); lx = min(max(x + q / 2, lw / 2 + 4), w - lw / 2 - 4); ly = 332 + (k % 2) * 0; txt(d, (lx, ly), r[0], 50, (255, 255, 255), 'mm', lw - 8, S, 6, INK)
        x += q + gap
    return im


def g_domino(P, lt, at):
    """one thing knocks down the next. rows=[labels] 3 to 5: each falls on its anchor"""
    rows = P['rows']; n = len(rows); st = 230; w = st * n + 260; im, d = canvas(w, 500, False); ln(d, [(10, 420), (w - 10, 420)], INK, 10)
    for k in reversed(range(n)):
        p = clamp((lt - at[k]) / .4) ** 2; a = math.radians((58 if k + 1 < n else 78) * p); bx_, by = 70 + st * k + 50, 414; f = lambda u, v: (bx_ + u * math.cos(a) + v * math.sin(a), by + u * math.sin(a) - v * math.cos(a)); poly(d, [f(-50, 0), f(0, 0), f(0, 300), f(-50, 300)], PAL[k % 8] if lt >= at[k] else '#d8cdb4', INK, 6); [el(d, *f(-25, v), 9, CREAM, None) for v in (80, 150, 220)]
        if lt >= at[k]: r = rows[k]; txt(d, (70 + st * k + 60, 462), r[0] if isinstance(r, tuple) else r, 48, (255, 255, 255), 'mm', st - 10, S, 6, INK)
    return im


def g_clip(P, lt, at):
    """clipboard check list. title, rows=[label or (label, True|False)]"""
    rows = [r if isinstance(r, tuple) else (r, True) for r in P['rows']]; w = P.get('w', 760); h = 206 + 92 * len(rows); im, d = canvas(w, h, False); R(d, 6, 36, w - 8, h - 8, '#a9713e', INK, 7, 26); R(d, 32, 74, w - 34, h - 32, '#fffdf4', INK, 4, 10); R(d, w / 2 - 110, 8, w / 2 + 110, 84, '#aab4c0', INK, 6, 18); txt(d, (w / 2, 122), P['title'], 48, '#b3202f', 'mm', w - 120, S)
    for k, (r, ok) in enumerate(rows):
        y = 196 + 92 * k; R(d, 62, y - 30, 122, y + 30, '#f0e4c8', INK, 5, 10)
        if lt >= at[k]:
            p = clamp((lt - at[k]) / .25); txt(d, (146, y), r, 48, INK, 'lm', w - 210, S)
            if ok: ln(d, [(74, y), (74 + 16 * min(1, p * 2), y + 18 * min(1, p * 2))] + ([(90 + 36 * (p * 2 - 1), y + 18 - 48 * (p * 2 - 1))] if p > .5 else []), '#2c9a4b', 12)
            else: ln(d, [(76, y - 16), (76 + 32 * p, y - 16 + 32 * p)], '#d63a4a', 11); ln(d, [(108, y - 16), (108 - 32 * p, y - 16 + 32 * p)], '#d63a4a', 11)
    return im


def g_cycle(P, lt, at):
    """a loop that feeds itself. rows=[labels] 3 or 4, center"""
    rows = P['rows']; n = len(rows); im, d = canvas(820, 700, False); cx, cy, r = 410, 350, 235; done = sum(lt >= a for a in at[:n]); sp = 360 / n
    d.arc(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), 0, 360, fill=rgb('#efe2c0'), width=30 * S)
    if done: a1 = -90 + sp * (done - 1) + (sp * .82 * pr(lt, at[done - 1] + .3, .5) if done == n else sp * pr(lt, at[done - 1] + .3, .5) * .5); d.arc(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), -90, a1, fill=rgb('#d63a4a'), width=30 * S); a = math.radians(a1); x, y = cx + (r - 15) * math.cos(a), cy + (r - 15) * math.sin(a); u, v = -math.sin(a), math.cos(a); poly(d, [(x + u * 40, y + v * 40), (x + math.cos(a) * 36, y + math.sin(a) * 36), (x - math.cos(a) * 36, y - math.sin(a) * 36)], '#d63a4a', INK, 5)
    for k, t_ in enumerate(rows):
        if lt >= at[k]: a = math.radians(-90 + sp * k); label(d, min(max(cx + r * math.cos(a), 165), 655), cy + r * math.sin(a), t_[0] if isinstance(t_, tuple) else t_, 50, 320, PAL[k % 8], (255, 255, 255))
    if P.get('center'): el(d, cx, cy, 104, CREAM, INK, 6); [txt(d, (cx, cy + 50 * (j - (len(P['center'].split('\n')) - 1) / 2)), l, 46, '#b3202f', 'mm', 176, S) for j, l in enumerate(P['center'].split('\n')[:3])]
    return im


def g_battery(P, lt, at):
    """battery (energy, support, time left). value 0..1, frm, text, label"""
    im, d = canvas(720, 400, False); a, b = P.get('frm', 0), P['value']; v = a + (b - a) * ez(lt / 1.4); c = '#d63a4a' if v < .25 else '#f0a52e' if v < .55 else '#3fa45f'; R(d, 650, 110, 700, 190, '#8a94a0', INK, 6, 10); R(d, 10, 40, 660, 262, '#2b3038', INK, 8, 34); R(d, 34, 64, 34 + 602 * max(v, .02), 238, c, None, 0, 18); [ln(d, [(34 + 602 * k / 5, 64), (34 + 602 * k / 5, 238)], '#2b3038', 8) for k in range(1, 5)]; outline_num(d, (335, 150), P['text'], 110, (255, 255, 255), 560); label(d, 335, 336, P['label'], 48, 640); return im


def g_beforeafter(P, lt, at):
    """old -> new with a sliding door. rows=[(year, value, label), (year, value, label)]"""
    im, d = canvas(940, 480, False); a, b = P['rows'][:2]; p = pr(lt, at[1], .6); w = 440
    for k, (x, r, c, f) in enumerate(((10, a, '#8a94a0', '#e6e2d8'), (490, b, PAL[0], CREAM))):
        if lt < at[k]: continue
        x += (1 - p) * 60 if k else 0; R(d, x, 10, x + w, 466, f, INK, 7, 28); R(d, x + 4, 14, x + w - 4, 104, c, None, 0, 24); txt(d, (x + w / 2, 58), r[0], 60, (255, 255, 255), 'mm', w - 40, S, 3, INK); txt(d, (x + w / 2, 236), r[1], 130, '#6a6f78' if k == 0 else '#b3202f', 'mm', w - 50, S); txt(d, (x + w / 2, 394), r[2], 46, INK, 'mm', w - 40, S)
    if p > .5: el(d, 470, 236, 48, '#d63a4a', INK, 6); poly(d, [(452, 212), (496, 236), (452, 260)], '#ffffff', None)
    return im


import vid_info
for _k, _v in list(globals().items()):
    if _k.startswith('g_') and _k[2:] not in vid_info.KIND: vid_info.KIND[_k[2:]] = _v
vid_info.TAIL.update(scale=2.2, gauge=2.5, thermo=1.6, battery=1.6, race=2.4, tug=3.0, coins=1.4, breaking=2.2, cycle=1.2)
