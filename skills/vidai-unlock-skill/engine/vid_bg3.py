"""14 more backgrounds + the texture layer. teahills waterfall palace festival harbour airport lab underwater desert forest road sunburst corkboard blueprint"""
import math, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageFilter
from vid_core import *
import vid_bg as B
NAMES = ['teahills', 'waterfall', 'palace', 'festival', 'harbour', 'airport', 'lab', 'underwater', 'desert', 'forest', 'road', 'sunburst', 'corkboard', 'blueprint']
TEX = {'canvas': 'village teahills beach palace temple harbour desert villagehall court', 'grain': 'paper newspaper maptable corkboard kitchen home class library courtroom office bank', 'halftone': 'sunburst market festival busstand railway stadium airport', 'brush': 'forest waterfall underwater rain factory castle road wall'}
KIND = {n: k for k, v in TEX.items() for n in v.split()}


@lru_cache(None)
def _tex(kind):
    r = np.random.default_rng(3); up = lambda a, m=Image.BICUBIC: np.asarray(Image.fromarray(a).resize((W, H), m), np.float32)
    n = lambda h, w: r.integers(0, 256, (h, w), np.uint8)
    if kind == 'grain': a = (up(n(H // 2, W // 2)) - 128) * .10 + (up(n(27, 48)) - 128) * .06
    elif kind == 'canvas': y, x = np.mgrid[0:H, 0:W]; a = 6 * np.sin(x * 1.05) + 6 * np.sin(y * 1.05) + (up(n(H // 3, W // 3)) - 128) * .06
    elif kind == 'halftone': y, x = np.mgrid[0:H, 0:W]; g = .25 + .75 * (y / H); a = -15 * ((np.cos((x + y) * .35) + np.cos((x - y) * .35)) > 2 - 1.3 * g)
    else: a = (up(n(H // 5, 24)) - 128) * .06 + (up(n(20, W // 9)) - 128) * .07 + (up(n(H // 2, W // 2)) - 128) * .04
    return a.astype(np.int16)[:, :, None]


def texture(arr, name): k = KIND.get(name); return arr if not k else np.clip(arr.astype(np.int16) + _tex(k), 0, 255).astype(np.uint8)


def hill(c, y, amp, f, seed, o=None):
    q = [(x, y + amp * math.sin(x / 260 + seed) + amp * .5 * math.sin(x / 110 + seed * 2)) for x in range(-20, W + 41, 20)]; c.p(q + [(W + 20, H), (-20, H)], f, o, 5); return q


def draw(n):
    C, floor, palm = B.C, B.floor, B.palm; r = random.Random(11)
    if n == 'teahills':
        c = C([(0, '#ffd9a0'), (.4, '#fdf0d2'), (1, '#d9efc8')]); c.glow(1380, 230, 190, (255, 240, 170, 200), 70); c.e(1380, 230, 70, 70, '#fff3bd', None); hill(c, 400, 60, '#b9d4c9', 1); hill(c, 480, 60, '#8fbf9a', 3)
        for j, (y, f, l) in enumerate(((580, '#6cab5c', '#558f47'), (680, '#529a48', '#3f7d38'), (780, '#3f8440', '#306b33'))):
            q = hill(c, y, 44, f, 5 + j * 1.7)
            for m in range(1, 7): c.l([(x, yy + m * 17) for x, yy in q], l, 6)
        for x, y in ((330, 560), (1220, 640), (1700, 560)): c.r(x - 7, y, x + 7, y + 70, '#6a4528', INK, 3); c.e(x, y - 26, 46, 52, '#4d8a42')
        c.r(0, 890, W, H, '#c79a62', None); c.p([(x, 890 + 10 * math.sin(x / 90)) for x in range(0, W + 30, 30)] + [(W, 850), (0, 850)], '#357038', None); return c.done()
    if n == 'waterfall':
        c = C([(0, '#8fd3e8'), (1, '#cfeee6')]); c.p([(0, 160), (640, 120), (700, 760), (0, 800)], '#7a7f6a', INK, 6); c.p([(W, 130), (1240, 110), (1180, 760), (W, 800)], '#6d735f', INK, 6)
        for _ in range(36): x, y = r.choice([(r.randrange(20, 600), r.randrange(190, 720)), (r.randrange(1290, 1880), r.randrange(180, 720))]); c.p([(x, y), (x + 60, y - 20), (x + 90, y + 24), (x + 26, y + 44)], r.choice(['#8d927b', '#666b58']), None)
        c.p([(640, 118), (1240, 108), (1190, 780), (700, 780)], '#dff6fb', '#8cc6d8', 6); [c.l([(660 + k * 40, 122), (712 + k * 34, 776)], ['#a9dcea', '#ffffff', '#bfe6f0'][k % 3], 12) for k in range(14)]
        for x in range(0, W, 120):
            if not 560 < x < 1260: c.e(x + 50, 130, 110, 60, r.choice(['#3f8a45', '#4f9c50']), INK, 4)
        c.r(0, 780, W, H, '#3f9fb5', None); [c.e(960 + r.randrange(-340, 340), 784 + r.randrange(-8, 24), 60, 24, '#ffffff', None) for _ in range(20)]; c.p([(0, 860), (700, 900), (W, 850), (W, H), (0, H)], '#6da35a', INK, 5); return c.done()
    if n == 'palace':
        c = C([(0, '#f7b8a0'), (.6, '#fdebc8'), (1, '#fdebc8')]); c.r(160, 380, 1760, 806, '#e8a76a', INK, 7); c.r(140, 350, 1780, 396, '#c97a45', INK, 6)
        for cx, w, y in ((300, 190, 260), (1620, 190, 260), (960, 330, 160)):
            c.r(cx - w / 2, y + 60, cx + w / 2, 806, '#f0ba7c', INK, 6); c.e(cx, y + 60, w * .56, w * .48, '#d9a72e'); c.r(cx - w * .62, y + 60, cx + w * .62, y + 92, '#c97a45', INK, 5, 8); c.l([(cx, y + 60 - w * .48), (cx, y - w * .7 + 40)], INK, 7); c.e(cx, y - w * .7 + 40, 9, 9, '#f7c948')
        for x in range(430, 1500, 118):
            if abs(x + 40 - 960) < 180: continue
            c.r(x, 470, x + 80, 806, '#8a4a35', INK, 5); c.e(x + 40, 470, 40, 44, '#8a4a35', INK, 5); c.r(x + 3, 472, x + 77, 520, '#8a4a35', None)
        c.r(870, 420, 1050, 806, '#6a3428', INK, 6); c.e(960, 420, 90, 92, '#6a3428', INK, 6); c.r(873, 424, 1047, 524, '#6a3428', None); floor(c, 804, '#d8b384', '#c49d6c', '#9a7446', 200); return c.done()
    if n == 'festival':
        c = C([(0, '#3a1458'), (.6, '#a83268'), (1, '#5a1a4a')]); cols = ['#f7c948', '#ff6b5e', '#4fd6a8', '#5fb4ff', '#ff9adf']
        for j in range(4):
            q = [(x, 60 + j * 74 + 60 * abs(math.sin(x / 300 + j))) for x in range(0, W + 20, 20)]; c.l(q, (255, 230, 170, 130), 4)
            for k in range(j * 2, len(q), 6): x, y = q[k]; c.glow(x, y + 14, 20, rgb(cols[(k + j) % 5]) + (110,), 12) if k % 18 == 0 else None; c.e(x, y + 14, 12, 15, cols[(k // 6 + j) % 5], None)
        for x, h, f in ((180, 330, '#f7c948'), (1740, 330, '#4fd6a8')): c.r(x - 90, 806 - h, x + 90, 806, '#7a2a5c', INK, 6, 10); c.e(x, 806 - h, 70, 70, f); [c.l([(x + 82 * math.cos(a), 806 - h + 82 * math.sin(a)), (x + 112 * math.cos(a), 806 - h + 112 * math.sin(a))], f, 9) for a in [i * math.pi / 6 for i in range(12)]]
        floor(c, 804, '#6a2a50', '#7a3560', '#f7c948', 0)
        for k in range(12): a = k * math.pi / 6; c.e(960 + 250 * math.cos(a), 940 + 70 * math.sin(a), 64, 22, cols[k % 5], '#fff7e0', 4)
        c.e(960, 940, 150, 44, '#f7c948', '#fff7e0', 5); c.e(960, 940, 80, 24, '#ff6b5e', '#fff7e0', 4); return c.done()
    if n == 'harbour':
        c = C([(0, '#f2a97c'), (.5, '#fbe0b8'), (1, '#fbe0b8')]); c.r(0, 560, W, 830, '#2c7a94', None); [c.l([(x, 590 + k * 34 + 5 * math.sin(x / 50 + k)) for x in range(0, W + 20, 20)], (255, 255, 255, 70), 4) for k in range(7)]
        c.p([(260, 640), (1420, 640), (1330, 770), (380, 770)], '#a8323e', INK, 7); c.r(380, 700, 1340, 716, '#fff1dc', None)
        for j in range(3):
            for i in range(7 - j): c.r(420 + i * 116, 566 - j * 74, 530 + i * 116, 638 - j * 74, r.choice(['#e0a52f', '#3f7fd0', '#3fa45f', '#d9603f', '#8a5ac0']), INK, 5); [c.l([(440 + i * 116 + q * 24, 574 - j * 74), (440 + i * 116 + q * 24, 630 - j * 74)], (0, 0, 0, 50), 3) for q in range(4)]
        c.r(1250, 470, 1370, 638, '#f4efe4', INK, 6); c.r(1270, 496, 1350, 530, '#8ec8ea', INK, 4)
        for x in (1600, 1800): c.l([(x, 806), (x, 140)], '#d9603f', 20); c.l([(x - 300, 200), (x + 90, 140)], '#d9603f', 14); c.l([(x - 280, 206), (x - 280, 420)], INK, 4); c.r(x - 320, 420, x - 240, 470, '#f7c948', INK, 5)
        floor(c, 820, '#a89c8c', '#968a7a', '#5f564f', 200); return c.done()
    if n == 'airport':
        c = C([(0, '#6db4e8'), (.7, '#dff1fa'), (1, '#dff1fa')]); [c.e(x, y, w, 26, (255, 255, 255, 190), None) for x, y, w in ((300, 160, 150), (420, 190, 120), (1400, 110, 170), (1540, 140, 120))]
        c.r(0, 560, W, 806, '#8a94a0', None); c.r(0, 555, W, 566, '#6fa858', None); [c.r(x, 690, x + 130, 704, '#ffffff', None) for x in range(0, W, 240)]
        c.p([(420, 470), (1380, 470), (1500, 530), (1380, 596), (420, 596), (330, 520)], '#ffffff', INK, 7); c.p([(340, 520), (270, 330), (370, 330), (500, 474)], '#d63a4a', INK, 6); c.p([(800, 560), (1000, 560), (820, 740), (720, 740)], '#dfe6ee', INK, 6); c.r(380, 556, 1420, 572, '#d63a4a', None); [c.r(x, 500, x + 34, 536, '#7fc0e4', INK, 4, 10) for x in range(560, 1290, 66)]; c.p([(1390, 488), (1448, 510), (1390, 516)], '#7fc0e4', INK, 4); [c.e(x, 620, 24, 24, '#2b3038') for x in (620, 1220)]
        c.r(1660, 260, 1760, 560, '#e8e0cf', INK, 6); c.p([(1610, 260), (1810, 260), (1780, 170), (1640, 170)], '#8ec8ea', INK, 6); floor(c, 804, '#c5cbd2', '#b2b9c2', '#7a8490', 220); return c.done()
    if n == 'lab':
        c = C([(0, '#eaf2fb'), (1, '#c5d8ee')]); [c.l([(x, 0), (x, 800)], (120, 160, 210, 40), 3) for x in range(0, W, 80)]; [c.l([(0, y), (W, y)], (120, 160, 210, 40), 3) for y in range(0, 800, 80)]
        for y in (200, 380):
            c.r(1080, y, 1820, y + 22, '#8a9ab0', INK, 5)
            for i in range(6): x = 1130 + i * 116; f = ['#d63a4a', '#3fa45f', '#f7a823', '#3f7fd0', '#8a5ac0', '#1f9a95'][(i + y // 100) % 6]; c.p([(x - 16, y - 110), (x + 16, y - 110), (x + 16, y - 74), (x + 42, y - 4), (x - 42, y - 4), (x - 16, y - 74)], '#f4fbff', INK, 5); c.p([(x - 28, y - 42), (x + 28, y - 42), (x + 40, y - 6), (x - 40, y - 6)], f, None)
        c.r(0, 660, W, 700, '#ffffff', INK, 6); c.r(0, 700, W, 830, '#8fb0d4', None); [c.r(x + 16, 716, x + 284, 820, '#a9c4e2', INK, 5, 8) for x in range(0, W, 300)]
        c.r(180, 610, 380, 660, '#3a4560', INK, 5, 10); c.p([(250, 610), (300, 610), (360, 440), (310, 420)], '#5a6a8a'); c.e(338, 420, 26, 26, '#f7c948'); floor(c, 830, '#dfe6ee', '#cad4df', '#8a9ab0', 180); return c.done()
    if n == 'underwater':
        c = C([(0, '#3fc0d8'), (.6, '#0f6a96'), (1, '#073a5e')]); [c.p([(x, -10), (x + 120, -10), (x - 120 + 200, 800), (x - 360, 800)], (255, 255, 255, 16), None) for x in range(300, 1900, 330)]
        for x, f in ((140, '#e0604a'), (1700, '#f0902e'), (460, '#c85aa0'), (1420, '#e0604a')):
            for a in range(-3, 4): c.l([(x, 900), (x + a * 26, 800), (x + a * 48, 700 - 30 * (3 - abs(a)))], INK, 26); c.l([(x, 900), (x + a * 26, 800), (x + a * 48, 700 - 30 * (3 - abs(a)))], f, 17)
        for x, y, s, f in ((420, 260, 1, '#f7c948'), (1560, 330, -1, '#ff8a5e'), (1300, 170, 1, '#7fe0c0'), (760, 420, -1, '#ff9adf')): c.p([(x - 60 * s, y), (x - 110 * s, y - 36), (x - 110 * s, y + 36)], f); c.e(x, y, 66, 38, f); c.e(x + 34 * s, y - 8, 7, 7, INK, None)
        [c.e(r.randrange(W), r.randrange(60, 780), q, q, (255, 255, 255, 40), (255, 255, 255, 130), 3) for q in [8, 14, 20] * 14]; hill(c, 900, 20, '#d9c08a', 2, '#a98f58'); return c.done()
    if n == 'desert':
        c = C([(0, '#ff9e5e'), (.6, '#ffe0a0'), (1, '#ffe0a0')]); c.glow(960, 380, 230, (255, 240, 170, 200), 70); c.e(960, 380, 110, 110, '#fff0a8', None); hill(c, 620, 60, '#e8b06a', 1); hill(c, 700, 50, '#d9964f', 4); hill(c, 800, 34, '#c98344', 7)
        for x, h in ((240, 330), (1660, 380)): c.r(x - 34, 860 - h, x + 34, 870, '#4f9a5f', INK, 6, 34); c.r(x - 130, 860 - h * .7, x - 84, 860 - h * .36, '#4f9a5f', INK, 6, 22); c.r(x - 126, 860 - h * .42, x - 30, 860 - h * .3, '#4f9a5f', INK, 6, 14); c.r(x + 84, 860 - h * .85, x + 130, 860 - h * .5, '#4f9a5f', INK, 6, 22); c.r(x + 30, 860 - h * .56, x + 126, 860 - h * .44, '#4f9a5f', INK, 6, 14)
        return c.done()
    if n == 'forest':
        c = C([(0, '#cfe8b8'), (.6, '#7fb86a'), (1, '#4f8a48')]); c.glow(960, 260, 380, (255, 255, 200, 150), 110)
        for j, (f, g, s) in enumerate((('#9cc88a', '#8a9a70', .7), ('#5fa055', '#6f5a3c', .9), ('#3a7a40', '#5a3e26', 1.15))):
            for x in range(-60 + j * 90, W + 100, 330 - j * 20):
                if j == 2 and 420 < x < 1560: continue
                y = 700 + j * 50; c.r(x - 22 * s, y - 330 * s, x + 22 * s, y, g, INK if j else None, 5); [c.p([(x - q * s, y - h * s), (x + q * s, y - h * s), (x, y - (h + 210) * s)], f, INK if j else None, 5) for q, h in ((170, 130), (140, 240), (104, 350))]
        c.r(0, 790, W, H, '#6da04e', None); [c.p([(x, 800), (x + 8, 760 - r.randrange(24)), (x + 16, 800)], '#4f8a3f', None) for x in range(0, W, 22)]; c.p([(700, 800), (1200, 800), (1560, H), (340, H)], '#d9b27a', None); return c.done()
    if n == 'road':
        c = C([(0, '#5a3f8a'), (.45, '#f2785e'), (.62, '#ffd28a'), (1, '#ffd28a')]); c.glow(960, 600, 260, (255, 236, 160, 200), 80); c.e(960, 600, 120, 120, '#fff0b0', None); hill(c, 610, 34, '#8a4a78', 2); hill(c, 660, 24, '#5f3566', 5); c.r(0, 680, W, H, '#6a8a4a', None); c.p([(920, 680), (1000, 680), (1720, H), (200, H)], '#3e3e4e', INK, 5)
        y = 700
        while y < H: h = (y - 680) * .22 + 8; q = (y - 680) * .03 + 2; c.p([(960 - q, y), (960 + q, y), (960 + q * 1.3, y + h), (960 - q * 1.3, y + h)], '#ffe48a', None); y += h * 2.1
        for k in range(6): u = 1 / (1 + k * .8); [c.l([(960 + s * (60 + 900 * u), 690 + 210 * u), (960 + s * (60 + 900 * u), 690 + 210 * u - 330 * u)], INK, 12 * u + 2) for s in (-1, 1)]
        return c.done()
    if n == 'sunburst':
        c = C([(0, '#f7a823'), (1, '#f7a823')]); [c.p([(960, 470), (960 + 1500 * math.cos(a), 470 + 1500 * math.sin(a)), (960 + 1500 * math.cos(a + .131), 470 + 1500 * math.sin(a + .131))], '#ffd45e', None) for a in [k * math.pi / 12 for k in range(24)]]; c.glow(960, 470, 330, (255, 250, 210, 190), 110)
        floor(c, 850, '#d6483a', '#c23a30', '#7a1f1a', 0); [c.e(x, 1010, 14, 14, (255, 255, 255, 60), None) for x in range(30, W, 70)]; return c.done()
    if n == 'corkboard':
        c = C([(0, '#c98f56'), (1, '#b87c46')]); [c.e(r.randrange(W), r.randrange(H), q, q * .8, r.choice([(120, 70, 30, 90), (240, 200, 140, 90)]), None) for q in [2, 3, 5] * 500]; c.r(-10, -10, W + 10, 46, '#7a4c28', INK, 6); c.r(-10, 850, W + 10, 900, '#7a4c28', INK, 6); c.r(0, 900, W, H, '#5a4030', None)
        for x, y, w, h, f in ((70, 90, 230, 170, '#fff7e0'), (1640, 100, 220, 190, '#ffe08a'), (90, 640, 210, 170, '#cfe8f6'), (1650, 640, 210, 170, '#ffd0d0')): c.r(x + 8, y + 10, x + w + 8, y + h + 10, (0, 0, 0, 60), None); c.r(x, y, x + w, y + h, f, '#8a6a48', 3); [c.l([(x + 24, y + 54 + k * 30), (x + w - 30 - 20 * (k % 2), y + 54 + k * 30)], (90, 70, 60, 110), 6) for k in range(4)]; c.e(x + w / 2, y + 12, 13, 13, '#d63a4a', INK, 3)
        c.l([(185, 102), (960, 60), (1750, 112)], (200, 30, 40, 170), 5); c.l([(195, 652), (185, 102)], (200, 30, 40, 170), 5); c.l([(1755, 652), (1750, 112)], (200, 30, 40, 170), 5); return c.done()
    c = C([(0, '#1f4f94'), (1, '#173f7a')])        # blueprint
    for k in range(0, W, 40): c.l([(k, 0), (k, H)], (255, 255, 255, 40 if k % 200 == 0 else 16), 2)
    for k in range(0, H, 40): c.l([(0, k), (W, k)], (255, 255, 255, 40 if k % 200 == 0 else 16), 2)
    for x, y, q in ((1700, 180, 110), (160, 160, 80), (1760, 720, 70)): c.e(x, y, q, q, (0, 0, 0, 0), (255, 255, 255, 90), 4); c.l([(x - q - 24, y), (x + q + 24, y)], (255, 255, 255, 90), 3); c.l([(x, y - q - 24), (x, y + q + 24)], (255, 255, 255, 90), 3)
    c.r(40, 40, W - 40, 830, (0, 0, 0, 0), (255, 255, 255, 130), 5); c.r(0, 860, W, H, '#8a5a34', None); c.r(0, 854, W, 868, '#5a381e', None); return c.done()
