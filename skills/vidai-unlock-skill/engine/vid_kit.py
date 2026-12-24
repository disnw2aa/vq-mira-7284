"""Drawing kit for fresh backgrounds. In scenes.py:

def petrol(c):
    K.sky(c, 'day'); K.ground(c, 804, 'road'); K.building(c, 1250, 806, 420, 380, '#e8f0f6', 'PETROL'); K.pump(c, 700, 806)
newbg('petrolbunk', petrol, outdoor=True, tex='halftone')

c.p(points, fill)  c.r(x0,y0,x1,y1, fill, rad=)  c.e(cx,cy,rx,ry, fill)  c.l(points, colour, width)  c.glow(cx,cy,r)   outline: 3rd argument, None = no outline.
The ground line is at y 800-810, people stand at y 930. Keep the middle (x 600-1800, y 160-780) calm: charts go there."""
import math, random
from vid_core import *
import vid_bg as B
palm, hut, heads = B.palm, B.hut, B.heads
SKY = {'day': ('#86cdf0', '#e6f5f0'), 'morning': ('#ffc98a', '#fff1cf'), 'evening': ('#e8705a', '#ffd9a0'), 'night': ('#0d1238', '#3a2f6a'), 'cloudy': ('#8c9cb0', '#cfd8de'), 'dust': ('#e0b878', '#f6e6c0')}
GROUND = {'mud': ('#d3a467', '#bf9054', '#9c7440'), 'road': ('#8f8a86', '#7e7975', '#5f5a56'), 'grass': ('#7dba5c', '#6aa64a', '#4d8238'), 'tile': ('#d9cdb8', '#c6b99f', '#a08f72'), 'wood': ('#b98556', '#a27044', '#7a5230'), 'sand': ('#ecd09a', '#dcbc80', '#b9975c'), 'cement': ('#bfc3c6', '#adb2b6', '#858b90'), 'carpet': ('#8f2836', '#7f2230', '#c9902a')}
WALL = {'cream': ('#f8ecd0', '#ecd6a6'), 'blue': ('#d6e6f6', '#b4cee8'), 'green': ('#d9efd9', '#b9dcbc'), 'pink': ('#fadcd6', '#efc0b4'), 'grey': ('#d8dce0', '#b4bac2'), 'brown': ('#8a6242', '#6a4a30'), 'dark': ('#2c2a3c', '#1c1a2a'), 'yellow': ('#ffe9a6', '#f7d070')}


def fill(c, a, b): g = vgrad(W * B.Q, H * B.Q, [(0, a), (1, b)]).convert('RGB'); c.im.paste(g)
def sky(c, kind='day', sun=(1560, 190)):
    fill(c, *SKY[kind])
    if kind == 'night': r = random.Random(4); [c.e(r.randrange(W), r.randrange(640), q, q, (255, 255, 255, 200), None) for q in [1, 2, 2] * 50]; c.glow(*sun, 110, (230, 235, 255, 130)); c.e(*sun, 62, 62, '#f4f1d8', None)
    elif kind not in ('cloudy',): c.glow(*sun, 170, (255, 240, 170, 170)); c.e(*sun, 70, 70, '#fff0ae', None)
    else: [c.e(120 + k * 260, 60 + 26 * (k % 2), 210, 80, '#76869a' if k % 2 else '#8494a6', None) for k in range(8)]
def wall(c, kind='cream', dado=None): fill(c, *WALL[kind]); (c.r(0, 560, W, 800, dado, None), c.r(0, 552, W, 566, INK, None)) if dado else None
def ground(c, y=804, kind='mud'): a, b, l = GROUND[kind]; B.floor(c, y, a, b, l, 0 if kind in ('grass', 'sand', 'carpet') else 215)
def hills(c, y=620, col='#a9cfa2', n=1):
    for k in range(n): B.C.p(c, [(x, y + 46 * k + 50 * math.sin(x / 250 + k * 2) + 24 * math.sin(x / 110 + k)) for x in range(-20, W + 41, 20)] + [(W + 20, 830), (-20, 830)], tuple(int(v * (1 - .12 * k)) for v in rgb(col)), '#5f7f5a', 4)
def tree(c, x, y=806, s=1.0, col='#4f9a4a'): c.p([(x - 16 * s, y), (x + 16 * s, y), (x + 10 * s, y - 150 * s), (x - 10 * s, y - 150 * s)], '#7a5232'); [c.e(x + a * s, y - b * s, q * s, q * .86 * s, col) for a, b, q in ((-60, 180, 70), (60, 180, 70), (0, 235, 88))]; c.e(x - 20 * s, y - 250 * s, 44 * s, 26 * s, tuple(min(255, v + 34) for v in rgb(col)), None)
def bush(c, x, y=806, s=1.0): [c.e(x + a * s, y - b * s, 44 * s, 36 * s, '#5fa84e') for a, b in ((-50, 22), (50, 22), (0, 40))]
def rocks(c, x, y=806, s=1.0): [c.p([(x + a * s, y), (x + (a + 20) * s, y - h * s), (x + (a + 74) * s, y - h * .9 * s), (x + (a + 104) * s, y)], f) for a, h, f in ((-80, 74, '#9a958c'), (0, 110, '#aaa59b'), (74, 60, '#8d8880'))]
def board(c, x, y, w, h, text, f='#fff7e0', col='#b3202f', px=60): c.r(x - w / 2, y - h / 2, x + w / 2, y + h / 2, f, INK, 6, 10); txt(c.d, (x, y), text, px, col, 'mm', w - 30, B.Q)
def building(c, x, y=806, w=360, h=420, f='#f0dcb4', sign=None, floors=3, roof='#c8743a', door=True):
    c.r(x, y - h, x + w, y, f); c.r(x - 14, y - h - 22, x + w + 14, y - h + 10, roof); n = max(2, int(w // 110)); top = 76 if sign else 24; fh = (h - top - (120 if door else 10)) / max(1, floors - (1 if door else 0))
    for j in range(floors - (1 if door else 0)):
        for i in range(n): a = x + w * (i + .5) / n; yy = y - h + top + 8 + fh * j; c.r(a - 26, yy + 6, a + 26, yy + min(fh - 12, 82), '#8ec8ea', INK, 4, 3)
    if door: c.r(x + w / 2 - 36, y - 112, x + w / 2 + 36, y, '#7a4c28'); [c.r(a - 30, y - 96, a + 30, y - 34, '#8ec8ea', INK, 4) for a in (x + w * .17, x + w * .83)]
    if sign: board(c, x + w / 2, y - h + 44, w - 30, 58, sign, px=44)
def shop(c, x, y=806, w=340, sign='கடை', f='#f3c98c', awn='#d63a4a'):
    c.r(x, y - 330, x + w, y, f); c.r(x + 24, y - 190, x + w - 24, y - 70, '#5a3a24'); c.r(x + 10, y - 74, x + w - 10, y, '#a9713e'); [c.p([(x + w * i / 6 + 10, y - 250), (x + w * (i + 1) / 6 + 10, y - 250), (x + w * (i + 1) / 6 - 4, y - 186), (x + w * i / 6 - 4, y - 186)], awn if i % 2 == 0 else '#fff7e0', INK, 4) for i in range(6)]; [c.r(x + 40 + 44 * i, y - 130, x + 72 + 44 * i, y - 76, ['#f7c948', '#3fa45f', '#e0604a', '#3f7fd0'][i % 4], INK, 3, 4) for i in range(int((w - 70) // 44))]; board(c, x + w / 2, y - 292, w - 16, 62, sign, px=46)
def window(c, x, y, w=260, h=260, f='#a8daf0', bars=False): c.r(x, y, x + w, y + h, f, INK, 6, 6); c.l([(x + w / 2, y), (x + w / 2, y + h)]); c.l([(x, y + h / 2), (x + w, y + h / 2)]) if not bars else [c.l([(x + w * k / 6, y), (x + w * k / 6, y + h)], '#4a5060', 9) for k in range(1, 6)]
def door(c, x, y=806, w=170, h=330, f='#8a5a30'): c.r(x, y - h, x + w, y, f, INK, 6, 6); [c.r(x + 22, y - h + 24 + k * (h / 2), x + w - 22, y - h + h / 2 - 8 + k * (h / 2), tuple(int(v * .85) for v in rgb(f)), INK, 3, 4) for k in (0, 1)]; c.e(x + w - 20, y - h / 2, 8, 8, '#f7c948', INK, 3)
def shelf(c, x, y, w=560, rows=3, kind='books', seed=2):
    r = random.Random(seed); c.r(x, y, x + w, y + rows * 130 + 16, '#7a4c28', INK, 6, 6); P = ['#d63a4a', '#3f7fd0', '#f7c948', '#4f9a5f', '#efe6d2', '#8a5ac0', '#e0701f']
    for j in range(rows):
        a = x + 16; yy = y + 14 + j * 130 + 114; c.r(x + 8, y + 14 + j * 130, x + w - 8, yy, '#5a3820', None)
        while a < x + w - 50: q = r.randrange(20, 42) if kind == 'books' else r.randrange(44, 70); hh = r.randrange(66, 104); (c.r(a, yy - hh, a + q, yy, r.choice(P), INK, 3, 3) if kind == 'books' else (c.r(a, yy - hh * .8, a + q, yy, r.choice(P), INK, 3, 10), c.r(a + 6, yy - hh * .8 - 12, a + q - 6, yy - hh * .8 + 4, '#d8dde2', INK, 3, 4))); a += q + (2 if kind == 'books' else 12)
        c.r(x + 4, yy, x + w - 4, yy + 14, '#8a5a30', INK, 3)
def table(c, x, y=806, w=420, h=130, f='#a9713e'): c.r(x, y - h, x + w, y - h + 26, f, INK, 5, 6); [c.r(a, y - h + 26, a + 24, y, tuple(int(v * .85) for v in rgb(f)), INK, 4) for a in (x + 18, x + w - 42)]
def bed(c, x, y=830, w=520): c.r(x, y - 190, x + 30, y, '#7a4c28', INK, 5, 6); c.r(x + 14, y - 90, x + w, y - 24, '#ffffff', INK, 5, 14); c.r(x + 170, y - 104, x + w, y - 24, '#3f8f8a', INK, 5, 14); c.r(x + 36, y - 122, x + 150, y - 78, '#fff1c8', INK, 5, 18); [c.r(a, y - 26, a + 20, y, '#7a4c28', INK, 4) for a in (x + 10, x + w - 30)]
def lamp(c, x, y=806, h=460): c.r(x - 8, y - h, x + 8, y, '#5a6474', INK, 4); c.r(x - 60, y - h - 22, x + 60, y - h + 6, '#3a4250', INK, 4, 10); c.glow(x, y - h + 40, 90, (255, 236, 160, 130), 40)
def sea(c, y=560, bottom=806, f='#2f93b8'): c.r(0, y, W, bottom, f, None); [c.l([(x, y + 20 + k * 30 + 6 * math.sin(x / 60 + k)) for x in range(0, W + 20, 20)], (255, 255, 255, 90), 4) for k in range(int((bottom - y - 20) // 30))]
def boat(c, x, y, s=1.0, f='#d63a4a'): c.p([(x - 130 * s, y - 24 * s), (x + 140 * s, y - 34 * s), (x + 96 * s, y + 34 * s), (x - 92 * s, y + 34 * s)], f); c.l([(x, y - 28 * s), (x, y - 180 * s)], INK, 7); c.p([(x + 6, y - 172 * s), (x + 104 * s, y - 48 * s), (x + 6, y - 48 * s)], '#fff7e0')
def car(c, x, y=806, s=1.0, f='#3f7fd0'): c.p([(x - 150 * s, y - 30 * s), (x - 146 * s, y - 84 * s), (x - 84 * s, y - 94 * s), (x - 46 * s, y - 146 * s), (x + 58 * s, y - 146 * s), (x + 98 * s, y - 94 * s), (x + 150 * s, y - 82 * s), (x + 152 * s, y - 30 * s)], f); c.p([(x - 66 * s, y - 94 * s), (x - 38 * s, y - 134 * s), (x + 50 * s, y - 134 * s), (x + 80 * s, y - 94 * s)], '#cfeaf6', INK, 4); c.l([(x + 4 * s, y - 134 * s), (x + 4 * s, y - 94 * s)], INK, 5); [(c.e(x + a * s, y - 28 * s, 33 * s, 33 * s, '#26262e'), c.e(x + a * s, y - 28 * s, 14 * s, 14 * s, '#c8d2da')) for a in (-88, 92)]
def auto(c, x, y=806, s=1.0): c.p([(x - 110 * s, y - 34 * s), (x - 116 * s, y - 120 * s), (x - 84 * s, y - 196 * s), (x + 66 * s, y - 196 * s), (x + 104 * s, y - 110 * s), (x + 128 * s, y - 80 * s), (x + 126 * s, y - 34 * s)], '#f7c948'); c.p([(x - 92 * s, y - 128 * s), (x - 70 * s, y - 182 * s), (x + 56 * s, y - 182 * s), (x + 82 * s, y - 128 * s)], '#3a4250', INK, 4); c.r(x - 114 * s, y - 104 * s, x + 118 * s, y - 88 * s, '#3fa45f', INK, 3); [(c.e(x + a * s, y - 26 * s, 29 * s, 29 * s, '#26262e'), c.e(x + a * s, y - 26 * s, 12 * s, 12 * s, '#c8d2da')) for a in (-74, 86)]
def pump(c, x, y=806, f='#d63a4a'): c.r(x - 62, y - 290, x + 62, y, f, INK, 6, 14); c.r(x - 42, y - 262, x + 42, y - 184, '#eafff0', INK, 4, 6); txt(c.d, (x, y - 224), '00.00', 34, INK, 'mm', 78, B.Q); c.l([(x + 62, y - 170), (x + 104, y - 150), (x + 96, y - 60), (x + 74, y - 110)], INK, 10); c.r(x - 80, y - 14, x + 80, y + 6, '#8a949e', INK, 4)
def well(c, x, y=820, s=1.0): c.r(x - 120 * s, y - 110 * s, x + 120 * s, y, '#b5a894', INK, 6, 12); c.e(x, y - 110 * s, 120 * s, 28 * s, '#2a4a60'); [c.l([(x + a * s, y - 110 * s), (x + a * s, y - 300 * s)], '#7a5232', 14) for a in (-100, 100)]; c.l([(x - 112 * s, y - 296 * s), (x + 112 * s, y - 296 * s)], '#7a5232', 14); c.l([(x, y - 290 * s), (x, y - 160 * s)], '#d9c08a', 6); c.r(x - 24 * s, y - 170 * s, x + 24 * s, y - 126 * s, '#8a949e', INK, 4, 4)
def dam(c, y=806): c.p([(500, 300), (1500, 300), (1620, y), (380, y)], '#c8ccd0', INK, 7); [(c.r(600 + 170 * k, 420, 690 + 170 * k, y, '#4aa6cc', INK, 5), c.l([(645 + 170 * k, 430), (645 + 170 * k, y)], (255, 255, 255, 150), 16)) for k in range(5)]; c.r(470, 272, 1530, 316, '#a8aeb4', INK, 6)
def solar(c, x, y=806, n=3): [(c.l([(x + k * 210 + 80, y), (x + k * 210 + 80, y - 90)], INK, 12), c.p([(x + k * 210, y - 80), (x + k * 210 + 160, y - 80), (x + k * 210 + 190, y - 190), (x + k * 210 + 30, y - 190)], '#2a4a8a'), [c.l([(x + k * 210 + 10 + j * 40, y - 80), (x + k * 210 + 40 + j * 40, y - 190)], '#a9c8f0', 3) for j in range(4)], c.l([(x + k * 210 + 15, y - 135), (x + k * 210 + 175, y - 135)], '#a9c8f0', 3)) for k in range(n)]
def tower(c, x, y=806, h=520, f='#8a94a0'): c.l([(x - 70, y), (x - 12, y - h)], f, 11); c.l([(x + 70, y), (x + 12, y - h)], f, 11); [(c.l([(x - 70 + 58 * k / 6, y - h * k / 6), (x + 70 - 58 * (k + 1) / 6, y - h * (k + 1) / 6)], f, 6), c.l([(x + 70 - 58 * k / 6, y - h * k / 6), (x - 70 + 58 * (k + 1) / 6, y - h * (k + 1) / 6)], f, 6)) for k in range(6)]; c.e(x, y - h, 14, 14, '#d63a4a')
def bars_cell(c): [c.r(x, 0, x + 18, 806, '#5a6272', INK, 4) for x in range(560, W, 130)]; [c.r(540, y, W, y + 22, '#5a6272', INK, 4) for y in (120, 640)]
def machine(c, x, y=806, f='#5f8fb0'): c.r(x, y - 230, x + 330, y, f, INK, 6, 12); c.r(x + 30, y - 200, x + 150, y - 130, '#dff6e8', INK, 4, 6); [c.e(x + 200 + 46 * k, y - 170, 15, 15, q, INK, 4) for k, q in enumerate(('#d63a4a', '#f7c948', '#3fa45f'))]; c.e(x + 90, y - 62, 42, 42, '#c8d2da'); c.e(x + 90, y - 62, 14, 14, '#5a6474'); c.r(x + 180, y - 100, x + 300, y - 30, '#3a4a5a', INK, 4, 6)
def crates(c, x, y=806, n=4): [c.r(x + (k % 3) * 116 + (58 if k > 2 else 0), y - 100 - (k // 3) * 104, x + (k % 3) * 116 + 110 + (58 if k > 2 else 0), y - (k // 3) * 104, '#c98a4c', INK, 5, 4) or c.l([(x + (k % 3) * 116 + (58 if k > 2 else 0) + 8, y - 92 - (k // 3) * 104), (x + (k % 3) * 116 + 102 + (58 if k > 2 else 0), y - 8 - (k // 3) * 104)], '#8a5a30', 7) for k in range(n)]
