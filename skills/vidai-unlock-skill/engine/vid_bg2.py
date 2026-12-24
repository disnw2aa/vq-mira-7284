"""16 more backgrounds: hospital factory busstand beach courtroom library space bank jewel theatre newspaper tech chess rain railway villagehall"""
import math, random
from vid_core import *
import vid_bg as B
NAMES = ['hospital', 'factory', 'busstand', 'beach', 'courtroom', 'library', 'space', 'bank', 'jewel', 'theatre', 'newspaper', 'tech', 'chess', 'rain', 'railway', 'villagehall']


def person(c, x, y, s, f):
    c.e(x, y - 84 * s, 20 * s, 22 * s, '#a86a42', INK, 3); c.r(x - 24 * s, y - 62 * s, x + 24 * s, y, f, INK, 3, 12)


def draw(n):
    C, floor, palm = B.C, B.floor, B.palm; r = random.Random(6)
    if n == 'hospital':
        c = C([(0, '#e6f5f3'), (1, '#c9e6e4')]); c.r(0, 560, W, 580, '#7cc4bd', None)
        c.r(140, 110, 560, 420, '#bfe3f5', INK, 6, 6); c.l([(350, 110), (350, 420)]); c.r(860, 110, 1060, 310, '#ffffff', INK, 6, 24); c.r(935, 140, 985, 280, '#d63a4a', None); c.r(890, 185, 1030, 235, '#d63a4a', None)
        for x in (1360, 1660): c.l([(x, 90), (x, 560)], '#8aa4a8', 8); c.p([(x + 6, 110), (x + 210, 110), (x + 196, 540), (x + 6, 560)], '#8fd0cc', INK, 4); [c.l([(x + 6 + k * 40, 112), (x + 4 + k * 39, 548)], '#6fb5b0', 3) for k in range(1, 5)]
        floor(c, 800, '#d5dfe0', '#bccaca', '#8aa4a8', 180); c.r(1290, 660, 1800, 720, '#ffffff', INK, 6, 14); c.r(1290, 712, 1800, 760, '#8aa4a8', INK, 5, 8); c.r(1310, 620, 1430, 676, '#dff0ff', INK, 5, 18)
        for x in (1330, 1760): c.l([(x, 760), (x, 820)], INK, 10); c.e(x, 832, 16, 16, '#555555')
        return c.done()
    if n == 'factory':
        c = C([(0, '#e9b98a'), (.6, '#f6dcb2'), (1, '#f6dcb2')])
        for x, h in ((220, 560), (420, 470), (1660, 600)):
            c.p([(x - 34, 700), (x + 34, 700), (x + 22, 700 - h), (x - 22, 700 - h)], '#b5684a'); c.r(x - 26, 716 - h, x + 26, 746 - h, '#fff1dc', None)
            for k in range(4): c.e(x + 34 * k, 670 - h - 22 * k, 34 + 13 * k, 24 + 9 * k, (120, 110, 110, 90 - 15 * k), None)
        for k in range(6): x = 90 + k * 290; c.p([(x, 560), (x, 440), (x + 290, 560)], '#8fa3b5'); c.r(x, 556, x + 290, 806, '#aebfce'); c.r(x + 50, 610, x + 240, 700, '#ffe08a', INK, 5); c.l([(x + 145, 610), (x + 145, 700)], INK, 4)
        floor(c, 804, '#9a8f86', '#857a72', '#5f564f', 210); return c.done()
    if n == 'busstand':
        c = C([(0, '#a9daf0'), (1, '#eef6ee')]); c.r(60, 250, 1860, 330, '#2f7fa8', INK, 6, 8); c.r(60, 318, 1860, 340, '#f7c948', INK, 4)
        for x in (130, 700, 1220, 1770): c.r(x, 340, x + 32, 806, '#c8d2da', INK, 5)
        for x, f in ((210, '#d63a4a'), (1290, '#2f8f6a')):
            c.r(x, 470, x + 460, 770, f, INK, 7, 26); c.r(x + 22, 498, x + 438, 610, '#cfeaf6', INK, 5, 12); [c.l([(x + k, 498), (x + k, 610)], INK, 4) for k in (126, 230, 334)]; c.r(x, 640, x + 460, 664, '#fff1c8', INK, 3); [(c.e(x + k, 776, 42, 42, '#26262e'), c.e(x + k, 776, 18, 18, '#c8d2da')) for k in (100, 360)]
        floor(c, 804, '#b9b2a6', '#a49d92', '#7a746b', 230); return c.done()
    if n == 'beach':
        c = C([(0, '#7fcdf0'), (.5, '#d6f1f5'), (1, '#d6f1f5')]); c.glow(420, 200, 150, (255, 244, 180, 180)); c.e(420, 200, 66, 66, '#ffe48a', None); c.r(0, 540, W, 800, '#2f93b8', None)
        for k in range(9): c.l([(x, 560 + k * 26 + 6 * math.sin(x / 60 + k)) for x in range(0, W + 20, 20)], (255, 255, 255, 90), 4)
        for x, y, f in ((1280, 610, '#d63a4a'), (760, 580, '#f0a52e')): c.p([(x - 130, y - 20), (x + 140, y - 30), (x + 96, y + 34), (x - 92, y + 34)], f); c.l([(x, y - 24), (x, y - 170)], INK, 7); c.p([(x + 6, y - 164), (x + 100, y - 44), (x + 6, y - 44)], '#fff7e0')
        c.p([(0, 790)] + [(x, 780 + 12 * math.sin(x / 130)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], '#f2d79a', '#d9b56c', 5); palm(c, 1770, 830, 500, 1.15, -60); palm(c, 1610, 830, 390, .95, -20); return c.done()
    if n == 'courtroom':
        c = C([(0, '#8a5c38'), (1, '#6d4527')])
        for x in range(0, W, 240): c.r(x + 14, 60, x + 226, 560, '#9c6a42', '#5a3820', 5, 6); c.r(x + 40, 90, x + 200, 530, '#8f5f3a', '#5a3820', 3, 4)
        c.e(960, 210, 96, 96, '#d9a72e'); c.l([(960, 146), (960, 270)], INK, 9); c.l([(905, 176), (1015, 176)], INK, 8)
        for x in (905, 1015): c.p([(x, 178), (x - 26, 232), (x + 26, 232)], '#ffe9a8', INK, 4)
        c.r(540, 430, 1380, 640, '#a8713f', INK, 7, 10); c.r(500, 410, 1420, 452, '#c08a52', INK, 6, 8); c.r(700, 480, 1220, 610, '#96623a', INK, 4, 6); c.r(420, 600, 1500, 800, '#7c4e2c', INK, 7, 8)
        for x in range(470, 1480, 130): c.r(x, 630, x + 90, 780, '#8f5f3a', '#5a3820', 4, 4)
        floor(c, 800, '#7a2632', '#6a1f2a', '#c9902a', 0); return c.done()
    if n == 'library':
        c = C([(0, '#5f4028'), (1, '#4a301d')])
        for j in range(5):
            y = 20 + j * 156; c.r(0, y + 136, W, y + 156, '#8a5a30', INK, 4); x = 6
            while x < W: w = r.randrange(24, 54); h = r.randrange(84, 128); c.r(x, y + 136 - h, x + w, y + 136, r.choice(['#a83a42', '#3a5f94', '#c2982f', '#3f7d53', '#d8c9a4', '#7a4c86', '#b5652f']), INK, 3, 3); c.r(x + 5, y + 150 - h, x + w - 5, y + 158 - h, (255, 240, 200, 150), None); x += w + (0 if r.random() < .85 else 40)
        for x in (480, 960, 1440): c.r(x - 13, 0, x + 13, 800, '#7a4c28', INK, 4)
        c.glow(1200, 380, 420, (255, 214, 140, 70), 90); floor(c, 800, '#8a5a34', '#784c2a', '#5a381e', 200); return c.done()
    if n == 'space':
        c = C([(0, '#080a22'), (.6, '#1c1450'), (1, '#0c0a26')]); [c.e(r.randrange(W), r.randrange(H), q, q, (255, 255, 255, r.randrange(90, 240)), None) for q in [1, 1, 2, 2, 3] * 60]
        c.glow(500, 300, 260, (170, 70, 200, 70), 120); c.glow(1500, 700, 280, (60, 130, 220, 70), 120); c.e(1580, 250, 130, 130, '#e0a05e', INK, 5); [c.l([(1580 - math.sqrt(max(0, 128 ** 2 - k * k)), 250 + k), (1580 + math.sqrt(max(0, 128 ** 2 - k * k)), 250 + k)], '#c9813f', 12) for k in (-60, -10, 50)]
        q = [(1580 + 235 * math.cos(a / 30 * math.pi), 250 + 56 * math.sin(a / 30 * math.pi)) for a in range(-1, 32)]; c.l(q, '#f7dba4', 14)
        c.e(960, 1720, 1500, 860, '#2f6fae', '#9fd0ff', 8); c.p([(300, 960), (520, 920), (690, 970), (640, H), (260, H)], '#4f9a5f', None); c.p([(1100, 900), (1400, 910), (1500, 990), (1300, H), (1060, H)], '#4f9a5f', None); return c.done()
    if n == 'bank':
        c = C([(0, '#a7d6ee'), (.7, '#f0f6ec'), (1, '#f0f6ec')]); c.r(240, 210, 1680, 806, '#dce4ee', INK, 7); c.r(200, 170, 1720, 230, '#2f5fa0', INK, 6, 6); c.r(240, 250, 1680, 340, '#fff7e0', INK, 5); c.e(960, 295, 34, 34, '#f7c948'); txt(c.d, (960, 294), '₹', 46, INK, 'mm', None, B.Q)
        for x in (300, 560, 1220, 1480): c.r(x, 400, x + 150, 640, '#9cc9e4', INK, 5, 4); c.l([(x + 75, 400), (x + 75, 640)], INK, 4)
        c.r(820, 420, 1100, 806, '#7fb4d6', INK, 6); c.l([(960, 420), (960, 806)], INK, 5); c.r(930, 600, 945, 660, '#f7c948', INK, 3); c.r(975, 600, 990, 660, '#f7c948', INK, 3); floor(c, 804, '#c9c2b4', '#b4ad9f', '#8a8478', 230); return c.done()
    if n == 'jewel':
        c = C([(0, '#6d1530'), (1, '#4a0d22')]); c.glow(960, 200, 500, (255, 210, 120, 80), 110)
        for x in (110, 720, 1330):
            c.r(x, 90, x + 480, 640, '#3a0a1a', '#d9a72e', 7, 60); c.glow(x + 240, 330, 130, (255, 220, 140, 80), 60)
            for k, rr in enumerate((130, 100, 70)): c.l([(x + 240 + rr * math.cos(a), 190 + rr * 1.5 * math.sin(a)) for a in [math.pi * j / 24 for j in range(25)]], '#f2c14a', 9 - k * 2); c.e(x + 240, 190 + rr * 1.5, 15 - k * 2, 17 - k * 2, ['#d63a4a', '#3fa45f', '#5fa8e0'][k], INK, 3)
            [c.e(x + 90 + j * 100, 540, 34, 34, (0, 0, 0, 0), '#f2c14a', 9) for j in range(4)]
        c.r(-10, 690, W + 10, 806, '#d9a72e', INK, 6); c.r(-10, 712, W + 10, 790, '#8a1c3c', INK, 4); floor(c, 804, '#8a6a4a', '#785a3c', '#5a432c', 200); return c.done()
    if n == 'theatre':
        c = C([(0, '#1c1026'), (1, '#120a1a')]); c.r(330, 90, 1590, 640, '#f4f1e6', INK, 8); c.glow(960, 360, 520, (255, 246, 220, 60), 90)
        for x0, x1, s in ((0, 330, 1), (1590, 1920, -1)):
            c.r(x0, 0, x1, 760, '#8f1c2e', None); [c.r(x0 + k * 55, 0, x0 + k * 55 + 22, 760, '#741524', None) for k in range(6)]
        for k in range(7): x = -60 + k * 300; c.e(x + 150, 10, 170, 90, '#a8243a', '#5a0f1c', 5)
        for j, y in enumerate((800, 890, 990)): [c.r(-40 + (j % 2) * 60 + k * 128, y, 70 + (j % 2) * 60 + k * 128, y + 150, ['#7a1a2c', '#661425', '#52101d'][j], '#2a0810', 5, 30) for k in range(17)]
        return c.done()
    if n == 'newspaper':
        c = C([(0, '#d9d2c2'), (1, '#c4bca9')])
        for j in range(3):
            for i in range(5):
                x, y = i * 400 - 40 + j * 40, j * 330 - 20; c.r(x, y, x + 380, y + 312, ['#f4efe2', '#ece5d3', '#f7f3e8'][(i + j) % 3], '#a59c86', 4); c.r(x + 20, y + 20, x + 360, y + 54, '#8c8472', None); c.r(x + 20, y + 72, x + 180, y + 190, '#c2b9a4', '#a59c86', 3)
                for k in range(8): c.l([(x + (200 if k < 5 else 20), y + 82 + k * 26), (x + 356 - r.randrange(0, 60), y + 82 + k * 26)], '#b3aa95', 6)
        c.r(0, 0, W, H, (255, 250, 235, 70), None); floor(c, 860, '#8a6a48', '#77593a', '#5a432c', 210); return c.done()
    if n == 'tech':
        c = C([(0, '#071a26'), (1, '#0b2f3a')])
        for k in range(30):
            x, y = r.randrange(0, W, 60), r.randrange(0, 780, 40); q = [(x, y)]
            for _ in range(4): x += r.choice([-1, 1, 1]) * r.randrange(60, 200); q.append((x, y)); y += r.choice([-80, 80, 40, -40]); q.append((x, y))
            c.l(q, (60, 200, 200, 70), 4); c.e(q[0][0], q[0][1], 8, 8, '#0b2f3a', (90, 230, 220, 160), 4); c.e(q[-1][0], q[-1][1], 8, 8, (90, 230, 220, 160), None)
        c.r(790, 230, 1130, 570, '#0e3d4a', '#4fd6cc', 7, 24); c.r(840, 280, 1080, 520, '#0b2f3a', '#4fd6cc', 5, 14); [(c.r(810 + k * 44, 190, 826 + k * 44, 230, '#4fd6cc', None), c.r(810 + k * 44, 570, 826 + k * 44, 610, '#4fd6cc', None)) for k in range(7)]
        c.glow(960, 400, 260, (80, 230, 220, 60), 90); floor(c, 810, '#0a2630', '#17505c', '#4fd6cc', 160); return c.done()
    if n == 'chess':
        c = C([(0, '#24303f'), (1, '#3f5266')]); c.glow(960, 380, 460, (255, 230, 170, 70), 120)
        for j in range(5):
            y0, y1 = 800 + 56 * j + 4 * j * j, 800 + 56 * (j + 1) + 4 * (j + 1) ** 2; w0, w1 = 170 + 26 * j, 170 + 26 * (j + 1)
            for i in range(-7, 7): c.p([(960 + i * w0, y0), (960 + (i + 1) * w0, y0), (960 + (i + 1) * w1, y1), (960 + i * w1, y1)], '#f0dfb8' if (i + j) % 2 else '#7a4c2c', None)
        c.r(0, 792, W, 804, '#4a2e1a', None)
        for x, h, f in ((140, 420, '#1c222c'), (1780, 420, '#f0e6cc'), (1610, 320, '#f0e6cc')):
            y = 800; c.r(x - 78, y - 36, x + 78, y, f, INK, 5, 14); c.p([(x - 58, y - 36), (x + 58, y - 36), (x + 26, y - h * .62), (x - 26, y - h * .62)], f); c.r(x - 46, y - h * .66, x + 46, y - h * .6, f, INK, 5, 8); c.e(x, y - h * .75, 40, 44, f); c.r(x - 7, y - h, x + 7, y - h * .84, f, INK, 4); c.r(x - 24, y - h * .95, x + 24, y - h * .91, f, INK, 4)
        return c.done()
    if n == 'rain':
        c = C([(0, '#4c5c74'), (.6, '#8394a6'), (1, '#8394a6')])
        for k in range(9): c.e(k * 240, 40 + 20 * (k % 2), 210, 90, '#5d6d84' if k % 2 else '#52627a', None)
        x = -20
        while x < W: w, h = r.randrange(200, 300), r.randrange(260, 430); c.r(x, 806 - h, x + w, 806, r.choice(['#6a7a8e', '#74859a', '#5f6f84']), '#3a4658', 5); [c.r(x + 28 + i * 70, 836 - h, x + 64 + i * 70, 890 - h, r.choice(['#ffd978', '#4a586c', '#ffd978']), '#3a4658', 4) for i in range(int((w - 40) // 70))]; x += w
        floor(c, 804, '#56626f', '#4a5561', '#3a4450', 240); [c.e(x, y, q, 13, (170, 195, 220, 90), (200, 220, 240, 90), 3) for x, y, q in ((300, 960, 150), (980, 1010, 190), (1560, 940, 130))]; return c.done()
    if n == 'railway':
        c = C([(0, '#9fd3ec'), (1, '#f5ecd2')]); c.r(-10, 330, 1930, 700, '#2f6fae', INK, 7, 0); c.r(-10, 560, 1930, 600, '#f7c948', INK, 4)
        for x in range(40, W, 210): c.r(x, 390, x + 150, 500, '#cfeaf6', INK, 5, 14)
        for x in range(60, W, 330): c.e(x, 724, 40, 40, '#3a3f4a'); c.e(x + 110, 724, 40, 40, '#3a3f4a')
        c.r(0, 756, W, 806, '#d8cbb0', INK, 5); c.r(0, 756, W, 772, '#f7c948', None); c.p([(-10, 120), (1930, 120), (1930, 200), (-10, 230)], '#b5483a')
        for x in (260, 960, 1660): c.r(x, 200, x + 26, 806, '#e2d5bb', INK, 5)
        c.r(1040, 236, 1420, 312, '#f7d64a', INK, 5, 8); [c.r(1064, 254 + k * 20, 1396 - k * 60, 262 + k * 20, '#2b1b17', None) for k in range(2)]; floor(c, 804, '#c4b596', '#b0a184', '#8a7c62', 220); return c.done()
    if n == 'villagehall':      # panchayat under a banyan tree
        c = C([(0, '#a4dbe8'), (.6, '#f3f1cf'), (1, '#f3f1cf')]); c.r(0, 640, W, 806, '#8fc06a', None)
        c.p([(870, 830), (900, 480), (820, 330), (1100, 330), (1020, 480), (1060, 830)], '#7a5232', INK, 7); [c.l([(960 + q, 380), (960 + q * 1.15, 800)], '#6a4528', 9) for q in (-250, -170, 180, 260)]
        for q, y, rr in ((-420, 300, 170), (-250, 200, 200), (0, 150, 230), (250, 200, 200), (420, 300, 170), (-130, 330, 160), (150, 330, 160)): c.e(960 + q, y, rr * 1.15, rr * .8, '#4f8f45', '#2f5f2a', 5)
        for q, y, rr in ((-300, 210, 110), (60, 130, 130), (330, 220, 100)): c.e(960 + q, y, rr, rr * .6, '#66a858', None)
        floor(c, 804, '#d3a467', '#bf9054', '#9c7440'); c.r(560, 760, 1360, 836, '#c9bfae', INK, 6, 14); c.r(540, 746, 1380, 780, '#ddd3c0', INK, 6, 10); return c.done()
B.NEW += NAMES
