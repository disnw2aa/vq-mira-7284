"""New infographics 2027-01-02: torch (light beams, longer = more) and towers (columns with depth, like 3D blocks)."""
import math
import vid_info as VI
from vid_info import *
from vid_core import *
from PIL import Image, ImageDraw


def g_torch(P, lt, at):
    """torch lights: the longer the beam, the more. title, rows=[(label, value_text, 0..1)]"""
    rows = P['rows']; w = P.get('w', 1000); y0 = title(ImageDraw.Draw(Image.new('L', (4, 4))), w, P.get('title')) if False else (96 if P.get('title') else 30); rh = 200; h = y0 + rh * len(rows) + 16; im, d = canvas(w, h); title(d, w, P.get('title'))
    for k, (lab, val, f) in enumerate(rows):
        if lt < at[k]: continue
        cy = y0 + rh * k + 118; a = pr(lt, at[k] + .25, 1.0); x0 = 250; L = (w - x0 - 210) * f * a; e = 24 + 62 * f * a
        txt(d, (36, cy - 84), lab, 60, INK, 'lm', 420, S)
        if L > 4: poly(d, [(x0, cy - 30), (x0 + L, cy - e), (x0 + L, cy + e), (x0, cy + 30)], '#ffd23f' if f > .6 else '#ffe08a', '#e0a020', 4)
        R(d, 40, cy - 24, 170, cy + 24, '#d23a3a', INK, 5, 10); [R(d, 56 + 22 * j, cy - 24, 64 + 22 * j, cy + 24, '#8e1f26', None, 0, 2) for j in range(3)]; poly(d, [(170, cy - 24), (222, cy - 44), (222, cy + 44), (170, cy + 24)], '#c9d0d8', INK, 5); R(d, 222, cy - 46, 244, cy + 46, '#fff3c4', INK, 5, 6)
        if a > .3: outline_num(d, (x0 + L + 100, cy), val, 74, '#e8590c', 190)
    return im


def g_towers(P, lt, at):
    """columns with depth. title, rows=[(label, value, color)], max, suf"""
    rows = P['rows']; n = len(rows); w = P.get('w', 260 + 250 * n); hh = P.get('h', 400); y0 = 96 if P.get('title') else 40; h = y0 + hh + 170; im, d = canvas(w, h); title(d, w, P.get('title')); mx = P.get('max') or max(r[1] for r in rows); base = y0 + hh + 74; cw = min(170, (w - 120) / n * .56); dp = 34
    ln(d, [(46, base), (w - 46, base)], INK, 6)
    for k, (lab, v, c) in enumerate(rows):
        x = 60 + (w - 120) * (k + .5) / n - dp / 2; txt(d, (x + dp / 2, base + 44), lab, 46, INK, 'mm', (w - 120) / n - 16, S)
        if lt < at[k]: continue
        a = pr(lt, at[k], .9); H_ = max(10, (hh - 70) * v / mx) * a; l, r, t = x - cw / 2, x + cw / 2, base - H_; rgbc = rgb(c); dk = tuple(int(q * .68) for q in rgbc); lt_ = tuple(int(q + (255 - q) * .42) for q in rgbc)
        poly(d, [(r, t), (r + dp, t - dp * .6), (r + dp, base - dp * .6), (r, base)], dk, INK, 5); poly(d, [(l, t), (l + dp, t - dp * .6), (r + dp, t - dp * .6), (r, t)], lt_, INK, 5); R(d, l, t, r, base, c, INK, 5, 0)
        y = t + 46
        while y < base - 8: ln(d, [(l + 4, y), (r - 4, y)], dk, 2); y += 46
        outline_num(d, (x + dp / 2, t - dp - 34), P.get('pre', '') + num(v * a, P.get('dec', 0)) + P.get('suf', ''), 84, c, cw + 130)
    return im


VI.KIND.update(torch=g_torch, towers=g_towers)
