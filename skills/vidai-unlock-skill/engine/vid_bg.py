"""Backgrounds. Use in Sc() as 'name' or 'name@time' (time = morning | day | evening | night).
Old: stage city wall paper castle. New: village news board assembly temple market class office night maptable
kitchen rally counting stadium court home. More in vid_bg2.py"""
import math, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from vid_core import *
import vid_assets as VA
try:
    import cv2
    cv2.setNumThreads(1)
except ImportError:
    cv2 = None

Q = 2
OUTDOOR = {'teahills', 'palace', 'harbour', 'desert', 'busstand', 'beach', 'bank', 'railway', 'village', 'temple', 'market', 'city', 'castle', 'counting', 'court'}
FEET = {'stage': 805, 'castle': 905, 'paper': 905, 'wall': 905, 'city': 930, 'rally': 700, 'theatre': 786}


class C:
    """2x canvas with 1x coordinates"""
    def __init__(s, stops): s.im = vgrad(W * Q, H * Q, stops).convert('RGB'); s.d = ImageDraw.Draw(s.im, 'RGBA')
    def p(s, pts, f, o=INK, w=5):
        q = [(x * Q, y * Q) for x, y in pts]; s.d.polygon(q, fill=col(f))
        if o: s.d.line(q + q[:2], fill=col(o), width=w * Q, joint='curve')
    def r(s, x0, y0, x1, y1, f, o=INK, w=5, rad=0):
        s.d.rounded_rectangle((x0 * Q, y0 * Q, x1 * Q, y1 * Q), rad * Q, fill=col(f), outline=col(o) if o else None, width=w * Q)
    def e(s, cx, cy, rx, ry, f, o=INK, w=5):
        s.d.ellipse(((cx - rx) * Q, (cy - ry) * Q, (cx + rx) * Q, (cy + ry) * Q), fill=col(f), outline=col(o) if o else None, width=w * Q)
    def l(s, pts, f=INK, w=5): s.d.line([(x * Q, y * Q) for x, y in pts], fill=col(f), width=int(w * Q), joint='curve')
    def glow(s, cx, cy, r, c=(255, 230, 160, 120), b=50):
        k = 8; g = Image.new('RGBA', (W * Q // k, H * Q // k), c[:3] + (0,))
        ImageDraw.Draw(g).ellipse(((cx - r) * Q / k, (cy - r) * Q / k, (cx + r) * Q / k, (cy + r) * Q / k), fill=c)
        g = g.filter(ImageFilter.GaussianBlur(b * Q / k)).resize(s.im.size, Image.BILINEAR); s.im.paste(g.convert('RGB'), (0, 0), g.getchannel('A')); s.d = ImageDraw.Draw(s.im, 'RGBA')
    def done(s): return s.im.resize((W, H), Image.LANCZOS)


def col(c): return rgb(c) if isinstance(c, str) else c


def floor(c, y, a, b, line='#8a6a48', step=0):
    c.r(0, y, W, H, a, None); c.r(0, y - 4, W, y + 7, line, None)
    if step:
        for x in range(-200, W + 400, step): c.l([(x, y + 8), (x + (x - 960) * .35, H)], b, 3)


def palm(c, x, y, h=420, s=1.0, lean=20):
    c.p([(x - 13 * s, y), (x + 13 * s, y), (x + lean + 8 * s, y - h), (x + lean - 8 * s, y - h)], '#8a6238')
    for k in range(1, 9): yy = y - h * k / 9; c.l([(x + lean * k / 9 - 9 * s, yy), (x + lean * k / 9 + 9 * s, yy - 4)], '#5f4126', 3)
    tx, ty = x + lean, y - h
    for a in (-170, -140, -112, -80, -50, -22, 8):
        r = 165 * s; ex, ey = tx + math.cos(math.radians(a)) * r, ty + math.sin(math.radians(a)) * r * .62 + 46 * s
        mx, my = tx + math.cos(math.radians(a)) * r * .55, ty + math.sin(math.radians(a)) * r * .75 - 8 * s
        c.p([(tx, ty - 6), (mx, my - 16 * s), (ex, ey), (mx, my + 14 * s)], '#4f9a4a', '#22481f', 4)


def hut(c, x, y, w=230, h=120, wall='#e9c48e', roof='#a8482c'):
    c.r(x, y - h, x + w, y, wall)
    c.p([(x - 28, y - h + 8), (x + w + 28, y - h + 8), (x + w * .72, y - h - 92), (x + w * .28, y - h - 92)], roof)
    for k in range(1, 5): c.l([(x - 28 + (w + 56) * k / 5, y - h + 6), (x + w * (.28 + .44 * k / 5), y - h - 90)], '#7c3019', 3)
    c.r(x + w * .4, y - 82, x + w * .6, y, '#6b3f24'); c.r(x + w * .1, y - 84, x + w * .28, y - 44, '#7fc0d8'); c.r(x + w * .72, y - 84, x + w * .9, y - 44, '#7fc0d8')


def heads(c, y0, rows, seed=4, dark=True, step=74, sz=30):
    rnd = random.Random(seed)
    for k in range(rows):
        x = -30 + (k % 2) * step / 2; y = y0 + k * sz * 1.55
        while x < W + 40:
            f = '#2a2148' if dark else rnd.choice(['#c8553d', '#3f6fb5', '#e0a52f', '#4f9a5f', '#a05aa0', '#e9dfc4'])
            c.e(x, y + sz * 1.7, sz * 1.25, sz * 1.3, f, '#14102a' if dark else INK, 4)
            c.e(x, y, sz * .8, sz * .92, '#33285a' if dark else rnd.choice(['#8f5936', '#b97a4e', '#d79a6b']), '#14102a' if dark else INK, 4)
            if not dark: c.d.pieslice(((x - sz * .84) * Q, (y - sz) * Q, (x + sz * .84) * Q, (y + sz * .75) * Q), 180, 360, fill=rgb('#1c1411'))
            x += step + rnd.randrange(-8, 8)


CUSTOM = {}


@lru_cache(None)
def make_bg(n):
    if n in CUSTOM: c = C([(0, '#dfe9ee'), (1, '#dfe9ee')]); CUSTOM[n](c); return c.done()
    if n == 'village':
        c = C([(0, '#8fd0ee'), (.55, '#e4f3e4'), (1, '#e4f3e4')]); c.glow(1560, 190, 170, (255, 240, 170, 190)); c.e(1560, 190, 74, 74, '#ffe48a', None)
        c.p([(-50, 700), (250, 500), (560, 640), (900, 470), (1300, 650), (1660, 500), (2000, 690), (2000, 800), (-50, 800)], '#a9cfa2', '#7fae7a', 4)
        c.r(0, 690, W, 800, '#7dbb58', None)
        for y in (706, 728, 756): c.l([(0, y), (W, y)], '#5d9c40', 4)
        for k in range(26): c.l([(k * 80 - 40 + (k * 80 - 960) * .3, 800), (k * 80 - 40, 694)], '#5d9c40', 3)
        hut(c, 90, 806); hut(c, 1180, 806, 250, 126, '#f0d6a4'); hut(c, 1560, 806, 220, 116, '#dfe6d0', '#8f5a34')
        palm(c, 400, 806, 420); palm(c, 1850, 806, 460, 1.1, -30); palm(c, 1080, 806, 330, .8, 14)
        floor(c, 804, '#d8a766', '#c09050', '#9c6d38')
        for x in (200, 700, 1250, 1700): c.e(x, 990, 90, 9, '#c4914f', None)
        return c.done()
    if n == 'news':
        c = C([(0, '#0e2350'), (.7, '#1d4a86'), (1, '#0e2350')])
        for x in range(0, W, 120): c.l([(x, 0), (x, 800)], (255, 255, 255, 16), 2)
        for y in range(40, 800, 120): c.l([(0, y), (W, y)], (255, 255, 255, 16), 2)
        c.e(960, 420, 330, 330, (120, 180, 255, 36), None)
        for r in (330, 220, 100): c.e(960, 420, r, 330, (0, 0, 0, 0), (170, 210, 255, 70), 3)
        for y in (260, 420, 580): c.l([(630 + abs(y - 420) * .35, y), (1290 - abs(y - 420) * .35, y)], (170, 210, 255, 70), 3)
        for x0 in (0, 1800): c.r(x0, 0, x0 + 120, 800, '#c8303c', '#0a1836', 6); c.r(x0 + 48, 0, x0 + 72, 800, '#ffcf5e', None)
        c.glow(960, 60, 520, (150, 200, 255, 60), 90); floor(c, 800, '#16284a', '#24406e', '#6fa8f0', 200); c.glow(960, 880, 420, (120, 180, 255, 70), 60)
        return c.done()
    if n == 'board':
        c = C([(0, '#e8d7b0'), (1, '#d6bd8a')]); c.r(120, 60, 1800, 770, '#7a4c28', INK, 7, 14); c.r(150, 90, 1770, 740, '#1f4a3a', '#123026', 5, 6)
        rnd = random.Random(5)
        for _ in range(26): x, y = rnd.randrange(200, 1500), rnd.randrange(120, 700); c.l([(x, y), (x + rnd.randrange(80, 260), y - 20)], (255, 255, 255, 9), 16)
        c.r(300, 756, 1620, 786, '#5f3a1e'); c.r(420, 742, 480, 757, '#ffffff', INK, 3); c.r(500, 742, 550, 757, '#f7c948', INK, 3); c.r(1380, 730, 1500, 757, '#c8553d', INK, 3)
        floor(c, 830, '#b98a56', '#a07444', '#7a5530', 190); return c.done()
    if n == 'assembly':
        c = C([(0, '#cdbfa6'), (1, '#a8977c')])
        c.r(0, 0, W, 90, '#7a4c28')
        for x in range(60, W, 225): c.r(x, 90, x + 62, 690, '#efe6d2', '#8a7a60', 5, 6); c.r(x - 14, 90, x + 76, 124, '#d8caac', '#8a7a60', 5); c.l([(x + 20, 130), (x + 20, 680)], '#d4c6a8', 4); c.l([(x + 42, 130), (x + 42, 680)], '#d4c6a8', 4)
        c.r(0, 690, W, H, '#7c1f2b', None)
        for k, y in enumerate((700, 752, 812)): c.r(-20, y, W + 20, y + 34 + k * 6, '#8a5a30', INK, 5, 8)
        c.r(0, 860, W, H, '#8f2836', None); c.r(0, 856, W, 868, '#c9902a', None)
        c.e(960, 1180, 1000, 260, '#a3323f', '#c9902a', 5); return c.done()
    if n == 'temple':
        c = C([(0, '#f6b26b'), (.5, '#fbe0a6'), (1, '#fbe0a6')]); c.glow(960, 520, 420, (255, 236, 160, 150), 80)
        pal = ['#e07a3a', '#3f8f8a', '#d9a72e', '#b8485a', '#4f7fc0']
        for cx, sc_ in ((330, .72), (1500, 1.0)):
            y = 806; w = 420 * sc_
            c.r(cx - w / 2, y - 150 * sc_, cx + w / 2, y, '#d8b27a'); c.r(cx - 46 * sc_, y - 118 * sc_, cx + 46 * sc_, y, '#5a3420'); y -= 150 * sc_
            for k in range(6):
                hh = 72 * sc_; w2 = w * .85; c.p([(cx - w / 2, y), (cx + w / 2, y), (cx + w2 / 2, y - hh), (cx - w2 / 2, y - hh)], pal[k % 5])
                m = max(2, int(w / 62 / sc_))
                for j in range(m): x = cx - w * .4 + w * .8 * j / max(1, m - 1); c.r(x - 13 * sc_, y - hh * .8, x + 13 * sc_, y - 8, '#fbe9c2', INK, 3, 8)
                w = w2; y -= hh
            c.r(cx - w / 2, y - 26 * sc_, cx + w / 2, y, '#d9a72e', INK, 5, 12)
            for j in (-1, 0, 1): c.p([(cx + j * w * .3 - 9 * sc_, y - 26 * sc_), (cx + j * w * .3 + 9 * sc_, y - 26 * sc_), (cx + j * w * .3, y - 64 * sc_)], '#f7c948', INK, 3)
        for x in range(620, 1240, 150): c.r(x, 640, x + 26, 806, '#d9bb88'); 
        c.r(596, 612, 1270, 646, '#c49a5c'); floor(c, 804, '#cfa873', '#b98f5a', '#93693a', 220); return c.done()
    if n == 'market':
        c = C([(0, '#a9dcf2'), (.6, '#fdf0cf'), (1, '#fdf0cf')])
        rnd = random.Random(9)
        x = -20
        while x < W: w, h = rnd.randrange(190, 280), rnd.randrange(330, 470); c.r(x, 806 - h, x + w, 806, rnd.choice(['#f0c08c', '#b9d6c2', '#e8a99a', '#c9bfe0', '#f3dc9c'])); [c.r(x + 26 + i * 74, 806 - h + 34, x + 68 + i * 74, 806 - h + 100, '#7fb0cc') for i in range(int((w - 30) // 74))]; x += w
        for i, x in enumerate(range(-30, W, 330)):
            a, b = [('#d63a4a', '#fff7e0'), ('#2f8f6a', '#fff7e0'), ('#e0a52f', '#fff7e0')][i % 3]
            for j in range(6): x0 = x + j * 50; c.p([(x0 + 14, 560), (x0 + 64, 560), (x0 + 50, 640), (x0, 640)], a if j % 2 == 0 else b, INK, 4)
            c.r(x + 6, 716, x + 296, 806, '#a9713e'); c.l([(x + 16, 640), (x + 16, 716)], INK, 8); c.l([(x + 288, 640), (x + 288, 716)], INK, 8)
            for j in range(9): c.e(x + 34 + j * 29, 706, 16, 16, ['#e0483c', '#f7b52e', '#5fa84a'][(j // 3 + i) % 3], INK, 3)
        floor(c, 804, '#c9b08a', '#b39a74', '#8a7050', 230); return c.done()
    if n == 'class':
        c = C([(0, '#dbeedd'), (1, '#bfdcc6')]); c.r(480, 90, 1440, 560, '#8a5a30', INK, 6, 10); c.r(504, 114, 1416, 536, '#24503f', '#163527', 4)
        for x in (90, 1560): c.r(x, 130, x + 270, 480, '#a8daf0', INK, 6, 6); c.l([(x + 135, 130), (x + 135, 480)]); c.l([(x, 305), (x + 270, 305)]); c.p([(x + 16, 146), (x + 100, 146), (x + 30, 290)], (255, 255, 255, 90), None)
        floor(c, 780, '#d2a469', '#ba8c52', '#8f6636', 210)
        for x in range(40, W, 390): c.r(x, 1012, x + 300, 1044, '#b5763c', INK, 5, 6); c.r(x + 20, 1044, x + 40, H, '#8a5a30', INK, 4); c.r(x + 260, 1044, x + 280, H, '#8a5a30', INK, 4)
        return c.done()
    if n == 'office':
        c = C([(0, '#dfe7f2'), (1, '#bccbe0')])
        c.r(120, 90, 900, 560, '#8ec8ea', INK, 6, 8); rnd = random.Random(3); x = 126
        while x < 860: w, h = rnd.randrange(60, 110), rnd.randrange(110, 330); w = min(w, 894 - x); c.r(x, 554 - h, x + w, 556, rnd.choice(['#6f8fc0', '#86a5d0', '#5b7ab0']), None); x += w + 8
        for x in (315, 510, 705): c.l([(x, 90), (x, 560)], INK, 6)
        c.r(1130, 110, 1720, 700, '#a9713e', INK, 6, 8)
        for k in range(4):
            y = 130 + k * 142; c.r(1150, y, 1700, y + 122, '#7a4c28', INK, 4); x = 1160
            while x < 1660: w = rnd.randrange(18, 40); h = rnd.randrange(70, 108); c.r(x, y + 122 - h, x + w, y + 120, rnd.choice(['#d63a4a', '#3f6fb5', '#f7c948', '#4f9a5f', '#efe6d2']), INK, 3); x += w + rnd.randrange(0, 26)
        floor(c, 790, '#8d7358', '#7a6148', '#5c4632', 200); return c.done()
    if n == 'night':
        c = C([(0, '#0b1033'), (.7, '#2a2560'), (1, '#4a3570')]); rnd = random.Random(12)
        for _ in range(210): x, y, r = rnd.randrange(W), rnd.randrange(760), rnd.choice([1, 1, 2, 3]); c.e(x, y, r, r, (255, 255, 255, rnd.randrange(110, 240)), None)
        c.glow(1600, 190, 130, (230, 235, 255, 130), 60); c.e(1600, 190, 78, 78, '#f4f1d8', None); c.e(1630, 172, 70, 70, '#181a48', None)
        c.p([(-20, 830), (300, 700), (640, 800), (1000, 690), (1400, 810), (1700, 720), (1960, 800), (1960, 900), (-20, 900)], '#1c1a48', None)
        c.r(0, 830, W, H, '#141338', None); c.r(0, 826, W, 834, '#3a3478', None); return c.done()
    if n == 'maptable':
        c = C([(0, '#3a2a20'), (1, '#1f1610')])
        for y in range(0, H, 135): c.r(0, y, W, y + 131, ['#5f4028', '#694830', '#573a24'][y // 135 % 3], '#3a2616', 4)
        c.glow(960, 420, 560, (255, 214, 140, 80), 110)
        c.p([(210, 70), (1740, 50), (1770, 800), (180, 820)], '#f0deb0', '#8a6a3a', 6)
        for k in range(1, 8): c.l([(210 + k * 191 - k * .5, 66), (180 + k * 198, 814)], (150, 110, 50, 46), 3)
        for k in range(1, 5): c.l([(205 - k * 5, 70 + k * 149), (1744 + k * 5, 52 + k * 150)], (150, 110, 50, 46), 3)
        c.e(1630, 690, 66, 66, '#e2c98c', '#8a6a3a', 4); c.p([(1630, 632), (1642, 690), (1630, 748), (1618, 690)], '#c8303c', '#8a6a3a', 3); return c.done()
    if n == 'kitchen':
        c = C([(0, '#ffeccb'), (1, '#f6d7a2')])
        for x in range(0, W, 96): c.l([(x, 420), (x, 700)], '#e5c48a', 3)
        for y in range(420, 701, 70): c.l([(0, y), (W, y)], '#e5c48a', 3)
        c.r(110, 90, 520, 400, '#bfe6f2', INK, 6, 6); c.glow(320, 240, 130, (255, 246, 190, 150), 50); c.l([(315, 90), (315, 400)]); c.l([(110, 245), (520, 245)])
        c.r(1040, 230, 1780, 256, '#8a5a30')
        for i, x in enumerate(range(1090, 1760, 112)): c.r(x - 34, 142, x + 34, 230, ['#d9dfe6', '#c87a3a', '#d9dfe6', '#e0a52f', '#d9dfe6', '#c87a3a'][i % 6], INK, 5, 16); c.r(x - 40, 128, x + 40, 148, '#aab4c0', INK, 4, 8)
        c.r(0, 700, W, 736, '#7c8790', INK, 5); c.r(0, 736, W, 850, '#b5763c', None)
        for x in range(0, W, 240): c.r(x + 12, 746, x + 228, 846, '#c98a4c', INK, 4, 6); c.e(x + 205, 796, 7, 7, '#5f3a1e', None)
        c.r(1220, 660, 1500, 702, '#4a5058', INK, 5, 8); c.e(1360, 610, 100, 58, '#a8b2bc'); c.r(1252, 590, 1468, 612, '#8a949e', INK, 4, 8)
        floor(c, 850, '#d9a86c', '#c0905a', '#8f6636', 200); return c.done()
    if n == 'rally':
        c = C([(0, '#231347'), (.6, '#7a2f63'), (1, '#1a1030')])
        for x in (180, 640, 1280, 1740): c.p([(x - 14, 0), (x + 14, 0), (x + (960 - x) * .5 + 190, 800), (x + (960 - x) * .5 - 190, 800)], (255, 226, 160, 26), None)
        c.r(110, 640, 1810, 780, '#a3283a', INK, 6); c.r(110, 640, 1810, 712, '#7a4a30', INK, 4); c.r(110, 712, 1810, 730, '#f7c948', INK, 4)
        c.r(380, 70, 1540, 640, '#1c2a63', INK, 7, 10); c.r(400, 90, 1520, 620, '#26398a', None, 0, 6); c.glow(960, 330, 300, (150, 180, 255, 70), 90)
        for x in (300, 1620): c.r(x - 12, 60, x + 12, 760, '#4a4468', INK, 4); [c.l([(x - 12, y), (x + 12, y + 60)], '#8a84a8', 3) for y in range(70, 700, 70)]
        for x in range(60, W, 130):
            if 320 < x < 1600: continue
            c.l([(x, 770), (x, 610)], '#d8caa0', 6); c.p([(x + 3, 612), (x + 74, 624), (x + 3, 664)], ['#f7c948', '#3f8f8a', '#e0604a'][x % 3], INK, 3)
        heads(c, 800, 6); return c.done()
    if n == 'counting':
        c = C([(0, '#bfe0ee'), (.6, '#f3ecd6'), (1, '#f3ecd6')]); c.r(180, 170, 1740, 806, '#f2e4c4', INK, 6); c.r(150, 130, 1770, 190, '#c8a468', INK, 6)
        for x in range(240, 1700, 210): c.r(x, 260, x + 130, 430, '#7fb0cc', INK, 5); c.l([(x + 65, 260), (x + 65, 430)], INK, 4)
        for x in range(240, 1700, 210): c.r(x, 520, x + 130, 640, '#9cc4d8', INK, 5)
        c.r(870, 540, 1050, 806, '#7a4c28'); floor(c, 804, '#cdb68e', '#b89f76', '#8a7050', 230)
        for x in range(-20, W, 190): c.r(x, 742, x + 16, 850, '#8a949e', INK, 3); c.r(x, 764, x + 190, 782, '#f7c948', INK, 3); [c.p([(x + j, 766), (x + j + 14, 766), (x + j + 4, 780), (x + j - 10, 780)], '#2b1b17', None) for j in range(24, 180, 40)]
        return c.done()
    if n == 'stadium':
        c = C([(0, '#7cc2ea'), (.45, '#d9f0f5'), (1, '#d9f0f5')])
        for k in range(4): c.r(-10, 330 + k * 92, W + 10, 430 + k * 92, ['#5878b0', '#4c6aa2'][k % 2], INK, 4)
        rnd = random.Random(2)
        for _ in range(1500): x, y = rnd.randrange(W), rnd.randrange(340, 690); c.e(x, y, 9, 10, rnd.choice(['#e0483c', '#f7c948', '#fff7e0', '#3f8f6a', '#b97a4e', '#8f5936']), None)
        for x in (110, 1810): c.r(x - 12, 120, x + 12, 700, '#8a949e', INK, 4); c.r(x - 90, 60, x + 90, 150, '#dfe6ee', INK, 5, 8); [c.e(x - 62 + 41 * (j % 4), 86 + 38 * (j // 4), 15, 15, '#fff3b0', INK, 3) for j in range(8)]
        c.r(0, 700, W, 760, '#efe6d2', INK, 5); c.r(0, 760, W, H, '#4f9a4a', None)
        for k in range(0, 8, 2): c.p([(k * 240, 760), (k * 240 + 240, 760), (k * 240 + 240 + (k * 240 - 840) * .4, H), (k * 240 + (k * 240 - 960) * .4, H)], '#5bab54', None)
        c.l([(0, 800), (W, 800)], (255, 255, 255, 190), 7); return c.done()
    if n == 'court':
        c = C([(0, '#a8d4ee'), (.6, '#eef4ea'), (1, '#eef4ea')]); c.r(300, 380, 1620, 760, '#f3e6cb', INK, 6)
        c.p([(250, 384), (1670, 384), (960, 150)], '#e2cc9e', INK, 7); c.e(960, 300, 52, 52, '#c9902a'); c.l([(925, 292), (995, 292)], INK, 6); c.l([(960, 268), (960, 332)], INK, 6)
        for x in range(350, 1600, 155): c.r(x, 420, x + 56, 742, '#fffaf0', '#8a7a60', 5, 6); c.r(x - 10, 400, x + 66, 426, '#e2cc9e', '#8a7a60', 4); c.r(x - 10, 738, x + 66, 762, '#e2cc9e', '#8a7a60', 4)
        for k in range(3): c.r(260 - k * 36, 760 + k * 20, 1660 + k * 36, 784 + k * 20, '#dcc698', INK, 4)
        palm(c, 120, 812, 360); palm(c, 1800, 812, 380, 1, -26); floor(c, 818, '#b9c48a', '#a3ae74', '#7a8a50'); return c.done()
    if n == 'home':
        c = C([(0, '#f7dcd0'), (1, '#eec1ae')])
        for x in range(30, W, 110): [c.e(x + (y // 110 % 2) * 55, y, 5, 5, (190, 110, 90, 60), None) for y in range(30, 780, 110)]
        c.r(140, 110, 520, 430, '#a8daf0', INK, 6, 6); c.p([(120, 96), (250, 96), (170, 470), (120, 470)], '#e0a52f'); c.p([(540, 96), (410, 96), (490, 470), (540, 470)], '#e0a52f')
        c.r(1440, 130, 1620, 330, '#8a5a30', INK, 6); c.r(1458, 148, 1602, 312, '#dfeecb', INK, 3); c.e(1720, 220, 58, 58, '#fff7e0'); c.l([(1720, 220), (1720, 182)], INK, 6); c.l([(1720, 220), (1750, 230)], INK, 6)
        c.r(1180, 640, 1800, 800, '#3f8f8a', INK, 6, 30); c.r(1140, 690, 1230, 836, '#347873', INK, 6, 26); c.r(1750, 690, 1840, 836, '#347873', INK, 6, 26); c.r(1220, 730, 1760, 820, '#4fa8a2', INK, 5, 18)
        floor(c, 800, '#b98556', '#a27044', '#7a5230', 210)
        c.r(1180, 700, 1800, 800, '#3f8f8a', INK, 6, 24); c.r(1220, 745, 1760, 836, '#4fa8a2', INK, 5, 18); return c.done()
    import vid_bg2, vid_bg3, vid_board
    if n in vid_board.NAMES: return vid_board.board_bg(n)
    if n in vid_bg3.NAMES: return vid_bg3.draw(n)
    if n in vid_bg2.NAMES: return vid_bg2.draw(n)
    if n not in ('stage', 'wall', 'paper', 'castle'): raise ValueError(f'background {n!r} does not exist yet. Make it in scenes.py with newbg({n!r}, fn)')
    return {'stage': VA.bg_stage, 'wall': VA.bg_wall, 'paper': VA.bg_paper, 'castle': VA.bg_castle}[n]()


NEW = ['village', 'news', 'board', 'assembly', 'temple', 'market', 'class', 'office', 'night', 'maptable', 'kitchen', 'rally', 'counting', 'stadium', 'court', 'home']
OLD = ['stage', 'city', 'wall', 'paper', 'castle']
TINT = {'morning': ((1.0, .95, .86), (255, 236, 190), .10), 'day': None, 'evening': ((1.0, .80, .66), (255, 130, 70), .16), 'night': ((.42, .48, .80), (20, 24, 80), .20)}


def tint(a, mode):
    t = TINT.get(mode)
    if not t: return a
    m, c, k = t; lut = np.stack([np.clip((np.arange(256) * m[i]) * (1 - k) + c[i] * k, 0, 255).astype(np.uint8) for i in range(3)], 1)
    return np.stack([lut[a[:, :, i], i] for i in range(3)], 2)


@lru_cache(8)
def bg_arr(spec):
    n, _, mode = spec.partition('@')
    import vid_bg3
    return tint(vid_bg3.texture(np.asarray(make_bg(n).convert('RGB')), n), mode)


@lru_cache(4)
def _city(mode):
    sky, far, mid, ground = VA.bg_city_layers()
    return sky.convert('RGB'), far, mid, ground


def zoom(a, z, cx, cy):
    """sub-pixel smooth zoom of an array (or image) around cx, cy (0..1)"""
    w, h = W / z, H / z
    x0 = clamp(cx * W - w / 2, 0, W - w); y0 = clamp(cy * H - h / 2, 0, H - h)
    if cv2 is None: return Image.fromarray(np.asarray(a)).resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return Image.fromarray(cv2.warpAffine(np.asarray(a), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))


@lru_cache(None)
def cloud(seed):
    r = random.Random(seed); im = Image.new('RGBA', (420, 150), (255, 255, 255, 0)); d = ImageDraw.Draw(im)
    for _ in range(9): x, y, s = r.randrange(60, 330), r.randrange(50, 90), r.randrange(28, 52); d.ellipse((x - s, y - s * .7, x + s, y + s * .7), fill=(255, 255, 255, 190))
    return im.filter(ImageFilter.GaussianBlur(3))


def background(spec, lt, p, z0, z1, cx):
    n, _, mode = spec.partition('@')
    if n == 'city':
        sky, far, mid, gr = _city(mode); fr = sky.copy(); fo, mo = int(lt * 7) % 560, int(lt * 16) % 560
        for lay, o in ((far, fo), (mid, mo)): k = lay.crop((o, 0, o + W, H)); fr.paste(k, (0, 0), k)
        fr.paste(gr, (0, 0), gr)
        return Image.fromarray(tint(np.asarray(fr), mode)) if TINT.get(mode) else fr
    fr = zoom(bg_arr(spec), z0 + (z1 - z0) * clamp(p), cx, .5)
    if n in OUTDOOR and mode != 'night':
        for k in range(2 if n in ('village', 'temple', 'market') else 0): c = cloud(k + 1); fr.paste(c, (int((k * 1050 + 150 + lt * (12 + k * 5)) % (W + 500) - 450), 40 + k * 80), c)
        if n in ('village', 'temple', 'court'):
            d = ImageDraw.Draw(fr)
            for k in range(4): x = (300 + k * 60 + lt * 55) % (W + 200) - 100; y = 180 + 22 * (k % 2) + 10 * math.sin(lt + k); f = 9 * math.sin(lt * 8 + k); d.line([(x - 15, y - f), (x, y), (x + 15, y - f)], fill=(50, 40, 60), width=4, joint='curve')
    elif n in ('rally', 'stadium'):
        r = random.Random(int(lt * 3)); d = ImageDraw.Draw(fr, 'RGBA'); k = (lt * 3) % 1
        for _ in range(3): x, y = r.randrange(80, W - 80), r.randrange(820, 1000) if n == 'rally' else r.randrange(350, 680); s = 16 * (1 - k); d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 240, int(200 * (1 - k))))
    elif n == 'rain':
        d = ImageDraw.Draw(fr, 'RGBA'); r = random.Random(3)
        for k in range(120): x = r.randrange(W + 200); y = (r.randrange(H) + lt * r.randrange(1100, 1500)) % (H + 80) - 60; d.line((x - 60, y, x - 72, y + 44), fill=(210, 230, 255, 110), width=3)
    elif n == 'tech':
        d = ImageDraw.Draw(fr, 'RGBA')
        for k in range(9): y = 90 + k * 78; x = (lt * (150 + 23 * k) + k * 400) % (W + 200) - 100; d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(140, 255, 240, 220)); d.line((x - 70, y, x, y), fill=(140, 255, 240, 90), width=4)
    elif n == 'underwater':
        d = ImageDraw.Draw(fr, 'RGBA'); r = random.Random(2)
        for k in range(26): x = r.randrange(W); y = (r.randrange(H) - lt * r.randrange(60, 140)) % (H + 60) - 30; q = 5 + k % 9; d.ellipse((x - q, y - q, x + q, y + q), outline=(255, 255, 255, 170), width=3)
    elif n == 'waterfall':
        d = ImageDraw.Draw(fr, 'RGBA'); r = random.Random(2)
        for k in range(34): x = r.randrange(715, 1185); y = 130 + (r.randrange(640) + lt * 620) % 640; d.line((x, y, x, y + 60), fill=(255, 255, 255, 170), width=6)
    elif n in ('night', 'space', 'festival') or mode == 'night':
        d = ImageDraw.Draw(fr, 'RGBA'); r = random.Random(5)
        for k in range(14): x, y = r.randrange(W), r.randrange(40, 420); a = int(120 + 120 * math.sin(lt * 2 + k)); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 255, 230, max(0, a)))
    else:
        d = ImageDraw.Draw(fr, 'RGBA'); r = random.Random(7)
        for k in range(12): x = (r.randrange(W) + lt * 9 * (1 + k % 3)) % W; y = r.randrange(100, 760) + 16 * math.sin(lt * .7 + k); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 250, 220, 90))
    return fr
