import math, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from vid_core import *


def glow(layer, r):
    return layer.filter(ImageFilter.GaussianBlur(r))


# ---------------------------------------------------------------- backgrounds
@lru_cache(None)
def bg_stage():
    im = vgrad(W, H, [(0, '#10122e'), (0.6, '#241a46'), (1, '#1a1230')])
    d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    for _ in range(110):
        x, y, r = rnd.randrange(W), rnd.randrange(0, 420), rnd.choice([1, 1, 2])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randrange(90, 210)))
    cone = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cone)
    for cx, top, w in [(150, 0, 270), (1770, 0, 270), (960, 105, 240)]:
        cd.polygon([(cx - 30, top), (cx + 30, top), (cx + w, 840), (cx - w, 840)], fill=(255, 226, 170, 44))
    im.alpha_composite(glow(cone, 26))
    # banner
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((310, 160, 1630, 620), 26, fill=(0, 0, 0, 150))
    im.alpha_composite(glow(sh, 18))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((300, 130, 1620, 590), 26, fill=rgb('#6d0f1e'))
    inner = vgrad(1288, 428, [(0, '#e0404f'), (1, '#a81d33')])
    mk = Image.new('L', inner.size, 0)
    ImageDraw.Draw(mk).rounded_rectangle((0, 0, 1287, 427), 16, fill=255)
    im.paste(inner, (316, 146), mk)
    d = ImageDraw.Draw(im)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    pts = [(x, 138) for x in range(330, 1600, 60)] + [(x, 582) for x in range(330, 1600, 60)] + [(308, y) for y in range(190, 560, 60)] + [(1612, y) for y in range(190, 560, 60)]
    for x, y in pts:
        gd.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 214, 90, 180))
    im.alpha_composite(glow(gl, 8))
    d = ImageDraw.Draw(im)
    for x, y in pts:
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=rgb('#ffe9a0'), outline=rgb('#8a5a10'))
    # lamp
    d.polygon([(930, 128), (990, 128), (1000, 160), (920, 160)], fill=rgb('#3a3a4c'), outline=INK)
    d.rectangle((952, 160, 968, 190), fill=rgb('#4a4a5e'))
    lc = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lc).polygon([(935, 166), (985, 166), (1130, 560), (790, 560)], fill=(255, 190, 150, 70))
    im.alpha_composite(glow(lc, 6))
    # stage
    wood = vgrad(W, 200, [(0, '#a8643a'), (1, '#6e3b22')])
    im.paste(wood, (0, 640))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 140):
        d.line((x, 640, x, 840), fill=rgb('#5a2f1a'), width=3)
    d.rectangle((0, 636, W, 646), fill=rgb('#c98a56'))
    d.rectangle((0, 840, W, 915), fill=rgb('#46231a'))
    d.rectangle((0, 840, W, 848), fill=rgb('#2c150f'))
    fl = vgrad(W, H - 915, [(0, '#1f1534'), (1, '#0d0a1c')])
    im.paste(fl, (0, 915))
    return im


@lru_cache(None)
def crowd_layer():
    im = Image.new('RGBA', (W + 100, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(8)
    for row, (y0, col) in enumerate([(70, '#171232'), (130, '#0e0b20')]):
        x = -20 + row * 40
        while x < W + 100:
            r = rnd.randrange(40, 54)
            d.ellipse((x - r, y0 - r, x + r, y0 + r), fill=rgb(col))
            d.arc((x - r, y0 - r, x + r, y0 + r), 205, 300, fill=(120, 100, 190, 110), width=4)
            x += rnd.randrange(95, 130)
        d.rectangle((0, y0 + 20, W + 100, 230), fill=rgb(col))
    return im


@lru_cache(None)
def bg_city_layers():
    sky = vgrad(W, H, [(0, '#4a3a7c'), (0.40, '#c9657a'), (0.68, '#f5a35e'), (0.85, '#ffcf86'), (1, '#ffcf86')])
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((1450 - 260, 520 - 260, 1450 + 260, 520 + 260), fill=(255, 226, 150, 110))
    sky.alpha_composite(glow(g, 60))
    ImageDraw.Draw(sky).ellipse((1450 - 96, 520 - 96, 1450 + 96, 520 + 96), fill=rgb('#fff0b8'))
    cl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    for x, y, w in [(240, 220, 380), (900, 150, 300), (1500, 260, 420), (620, 330, 260)]:
        cd.ellipse((x, y, x + w, y + 60), fill=(255, 220, 200, 60))
    sky.alpha_composite(glow(cl, 12))
    rnd = random.Random(11)

    def city(width, base, hmin, hmax, wmin, wmax, col, lit, seed):
        r = random.Random(seed)
        im = Image.new('RGBA', (width, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        x = -40
        while x < width:
            w, h = r.randrange(wmin, wmax), r.randrange(hmin, hmax)
            d.rectangle((x, base - h, x + w, base), fill=rgb(col), outline=INK if lit else None, width=3)
            if lit:
                for wy in range(base - h + 26, base - 40, 46):
                    for wx in range(x + 18, x + w - 30, 40):
                        d.rectangle((wx, wy, wx + 20, wy + 26), fill=rgb(r.choice(['#ffd978', '#6c8ccd', '#4f6bb0', '#ffd978'])))
            x += w + r.randrange(0, 14)
        return im

    far = city(2500, 820, 280, 560, 90, 170, '#8a79a8', False, 5)
    far.putalpha(far.getchannel('A').point(lambda v: int(v * 0.85)))
    mid = city(2500, 820, 420, 760, 130, 230, '#3d4a86', True, 6)
    ground = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(ground)
    gd.rectangle((0, 812, W, 870), fill=rgb('#b89b84'))
    gd.rectangle((0, 806, W, 816), fill=rgb('#8b7260'))
    gd.rectangle((0, 870, W, H), fill=rgb('#34344a'))
    gd.rectangle((0, 866, W, 876), fill=rgb('#242436'))
    for x in range(20, W, 260):
        gd.rounded_rectangle((x, 965, x + 130, 980), 6, fill=(240, 240, 240, 230))
    return sky, far, mid, ground


@lru_cache(None)
def bg_wall():
    im = vgrad(W, H, [(0, '#b4aa97'), (1, '#8e8572')])
    d = ImageDraw.Draw(im)
    rnd = random.Random(2)
    bh, bw = 70, 170
    for r in range(0, 14):
        off = 0 if r % 2 == 0 else -bw // 2
        for c in range(-1, 13):
            x, y = c * bw + off, r * bh
            sh = rnd.randrange(-14, 14)
            base = np.array(rgb('#a39a88')) + sh
            d.rectangle((x + 3, y + 3, x + bw - 3, y + bh - 3), fill=tuple(int(v) for v in base))
            d.line((x + 3, y + 4, x + bw - 3, y + 4), fill=(255, 255, 255, 40), width=3)
    d.rectangle((0, 800, W, H), fill=rgb('#6c4e34'))
    for x in range(0, W, 220):
        d.line((x, 800, x - 40, H), fill=rgb('#523a26'), width=4)
    d.rectangle((0, 795, W, 807), fill=rgb('#8a6a48'))
    return im


@lru_cache(None)
def bg_paper():
    im = vgrad(W, H, [(0, '#f8efd8'), (1, '#e8d4a6')])
    d = ImageDraw.Draw(im)
    for x in range(40, W, 80):
        for y in range(40, 880, 80):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(190, 160, 110, 70))
    for x0 in (150, 1580):
        d.rounded_rectangle((x0, 150, x0 + 200, 430), 10, fill=rgb('#9cc7ee'), outline=INK, width=6)
        d.line((x0 + 100, 150, x0 + 100, 430), fill=INK, width=5)
        d.line((x0, 290, x0 + 200, 290), fill=INK, width=5)
        d.polygon([(x0 + 10, 160), (x0 + 70, 160), (x0 + 20, 260)], fill=(255, 255, 255, 80))
        d.rectangle((x0 - 14, 430, x0 + 214, 450), fill=rgb('#d9bd8a'), outline=INK, width=4)
    d.rectangle((0, 800, W, H), fill=rgb('#c9a56f'))
    d.rectangle((0, 796, W, 808), fill=rgb('#a07a46'))
    for x in range(0, W, 200):
        d.line((x, 808, x - 30, H), fill=rgb('#b0895a'), width=3)
    return im


@lru_cache(None)
def bg_castle():
    im = vgrad(W, H, [(0, '#2b1d4f'), (0.45, '#b6506f'), (0.7, '#f08a62'), (1, '#ffb067')])
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((960 - 300, 700 - 300, 960 + 300, 700 + 300), fill=(255, 220, 140, 120))
    im.alpha_composite(glow(g, 70))
    d = ImageDraw.Draw(im)
    d.ellipse((960 - 110, 700 - 110, 960 + 110, 700 + 110), fill=rgb('#fff0b8'))
    d.polygon([(0, 900), (0, 760), (400, 700), (900, 820), (1500, 720), (1920, 790), (1920, 1080), (0, 1080)], fill=rgb('#2a1c38'))
    wall = rgb('#7a6a86')
    dk = rgb('#51435f')
    d.rectangle((520, 540, 1400, 860), fill=wall, outline=INK, width=5)
    for x in range(520, 1400, 60):
        d.rectangle((x, 510, x + 36, 540), fill=wall, outline=INK, width=4)
    for tx in (440, 1330):
        d.rectangle((tx, 400, tx + 150, 880), fill=dk, outline=INK, width=5)
        for x in range(tx, tx + 150, 50):
            d.rectangle((x, 368, x + 30, 400), fill=dk, outline=INK, width=4)
        d.rectangle((tx + 55, 500, tx + 95, 570), fill=rgb('#ffd978'), outline=INK, width=4)
    d.rectangle((830, 300, 1090, 880), fill=wall, outline=INK, width=5)
    for x in range(830, 1090, 52):
        d.rectangle((x, 268, x + 32, 300), fill=wall, outline=INK, width=4)
    d.polygon([(900, 340), (1020, 340), (960, 250)], fill=dk, outline=INK)
    d.rectangle((905, 380, 1015, 450), fill=rgb('#ffd978'), outline=INK, width=4)
    d.pieslice((860, 690, 1060, 880 + 150), 180, 360, fill=rgb('#1c1228'), outline=INK, width=5)
    d.rectangle((860, 790, 1060, 880), fill=rgb('#1c1228'))
    for x in (515, 1395):
        d.line((x + 55, 400, x + 55, 300), fill=INK, width=6)
    d.rectangle((0, 860, W, 880), fill=rgb('#1d1429'))
    d.polygon([(0, 880), (W, 880), (W, H), (0, H)], fill=rgb('#1d1429'))
    return im


# ---------------------------------------------------------------- panels and icons
def _rr_mask(w, h, r):
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    return m


@lru_cache(None)
def panel_city():
    w, h = 520, 380
    im = vgrad(w, h, [(0, '#6b5aa0'), (0.6, '#f2a064'), (1, '#ffd08a')])
    d = ImageDraw.Draw(im)
    rnd = random.Random(4)
    x = 10
    while x < w:
        bw, bh = rnd.randrange(50, 90), rnd.randrange(120, 290)
        d.rectangle((x, h - 50 - bh, x + bw, h - 50), fill=rgb(rnd.choice(['#3d4a86', '#4b5a9a', '#36427a'])), outline=INK, width=3)
        for wy in range(h - 50 - bh + 14, h - 70, 30):
            for wx in range(x + 10, x + bw - 14, 24):
                d.rectangle((wx, wy, wx + 12, wy + 16), fill=rgb(rnd.choice(['#ffd978', '#7d9ad8'])))
        x += bw + 4
    d.rectangle((0, h - 50, w, h), fill=rgb('#3c3c52'))
    d.rectangle((0, h - 54, w, h - 46), fill=rgb('#b89b84'))
    out = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 8, w + 23, h + 23), 30, fill=(0, 0, 0, 90))
    out = glow(out, 8)
    ImageDraw.Draw(out).rounded_rectangle((6, 4, w + 18, h + 16), 30, fill=rgb('#2b1b17'))
    out.paste(im, (12, 10), _rr_mask(w, h, 24))
    return out


@lru_cache(None)
def panel_village():
    w, h = 520, 380
    im = vgrad(w, h, [(0, '#8fc4ee'), (0.7, '#ffe9b8'), (1, '#ffe9b8')])
    d = ImageDraw.Draw(im)
    d.ellipse((-120, 220, 360, 520), fill=rgb('#7fba5a'), outline=INK, width=3)
    d.ellipse((200, 250, 680, 560), fill=rgb('#5fa04a'), outline=INK, width=3)
    d.rectangle((0, h - 70, w, h), fill=rgb('#4f8a3c'))
    d.rectangle((150, 190, 330, 310), fill=rgb('#d9b37a'), outline=INK, width=4)
    d.polygon([(130, 196), (240, 110), (350, 196)], fill=rgb('#8a5a2a'), outline=INK)
    d.rectangle((222, 236, 260, 310), fill=rgb('#5a3a22'), outline=INK, width=3)
    d.rounded_rectangle((176, 140, 304, 178), 8, fill=rgb('#fff7e0'), outline=INK, width=3)
    d.text((240, 160), 'PB', font=fnt(26), fill=INK, anchor='mm')
    for px, ph in ((60, 250), (430, 270)):
        d.line((px, 330, px + 14, 330 - ph + 130), fill=rgb('#6b4a2a'), width=10)
        for a in range(-60, 70, 30):
            ex = px + 14 + 70 * math.sin(math.radians(a + 90))
            ey = 330 - ph + 130 - 30 * math.cos(math.radians(a + 90)) + 24
            d.line((px + 14, 330 - ph + 130, ex, ey), fill=rgb('#2f7a3a'), width=9)
    out = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 8, w + 23, h + 23), 30, fill=(0, 0, 0, 90))
    out = glow(out, 8)
    ImageDraw.Draw(out).rounded_rectangle((6, 4, w + 18, h + 16), 30, fill=rgb('#2b1b17'))
    out.paste(im, (12, 10), _rr_mask(w, h, 24))
    return out


def star_poly(cx, cy, R, r, rot=-90):
    pts = []
    for i in range(10):
        a = math.radians(rot + i * 36)
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


@lru_cache(None)
def icon_star(size=260):
    S = 2
    im = Image.new('RGBA', (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size * S / 2
    g = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((c - 110 * S, c - 110 * S, c + 110 * S, c + 110 * S), fill=(255, 220, 110, 130))
    im.alpha_composite(glow(g, 22 * S))
    d.polygon(star_poly(c, c + 4 * S, 112 * S, 50 * S), fill=rgb('#f7c948'), outline=INK)
    d.line(star_poly(c, c + 4 * S, 112 * S, 50 * S) + [star_poly(c, c + 4 * S, 112 * S, 50 * S)[0]], fill=INK, width=6 * S, joint='curve')
    d.polygon(star_poly(c, c + 4 * S, 70 * S, 32 * S), fill=rgb('#ffe58a'))
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(None)
def icon_ballot():
    S = 2
    w, h = 400, 360
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60 * S, 100 * S, 340 * S, 340 * S), 16 * S, fill=rgb('#3b6fb5'), outline=INK, width=6 * S)
    d.rounded_rectangle((70 * S, 110 * S, 330 * S, 170 * S), 10 * S, fill=rgb('#4f86d0'))
    d.rounded_rectangle((120 * S, 118 * S, 280 * S, 140 * S), 10 * S, fill=INK)
    d.rectangle((150 * S, 4 * S, 250 * S, 130 * S), fill=rgb('#fff7e0'), outline=INK, width=5 * S)
    for y in (30, 54, 78):
        d.line((166 * S, y * S, 234 * S, y * S), fill=(120, 100, 80), width=4 * S)
    d.rounded_rectangle((120 * S, 118 * S, 280 * S, 140 * S), 10 * S, outline=INK, width=4 * S)
    d.rectangle((130 * S, 230 * S, 270 * S, 300 * S), fill=rgb('#fff7e0'), outline=INK, width=4 * S)
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def icon_bulb():
    S = 2
    w, h = 300, 380
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((20 * S, 10 * S, 280 * S, 270 * S), fill=(255, 230, 120, 140))
    im.alpha_composite(glow(g, 24 * S))
    d = ImageDraw.Draw(im)
    d.ellipse((70 * S, 50 * S, 230 * S, 210 * S), fill=rgb('#ffe58a'), outline=INK, width=6 * S)
    d.polygon([(110 * S, 190 * S), (190 * S, 190 * S), (180 * S, 250 * S), (120 * S, 250 * S)], fill=rgb('#ffe58a'), outline=INK)
    d.rectangle((118 * S, 250 * S, 182 * S, 290 * S), fill=rgb('#8a8a9a'), outline=INK, width=5 * S)
    d.rectangle((126 * S, 290 * S, 174 * S, 312 * S), fill=rgb('#6a6a7a'), outline=INK, width=5 * S)
    d.arc((100 * S, 80 * S, 160 * S, 140 * S), 190, 280, fill=(255, 255, 255, 200), width=8 * S)
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def icon_chair():
    S = 2
    w, h = 340, 460
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((0, 40 * S, w * S, 420 * S), fill=(255, 215, 100, 120))
    im.alpha_composite(glow(g, 30 * S))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60 * S, 20 * S, 280 * S, 300 * S), 60 * S, fill=rgb('#c9902a'), outline=INK, width=7 * S)
    d.rounded_rectangle((84 * S, 46 * S, 256 * S, 280 * S), 44 * S, fill=rgb('#b8283c'), outline=INK, width=5 * S)
    d.rounded_rectangle((40 * S, 270 * S, 300 * S, 340 * S), 22 * S, fill=rgb('#d63a4a'), outline=INK, width=7 * S)
    d.rounded_rectangle((20 * S, 200 * S, 70 * S, 340 * S), 18 * S, fill=rgb('#e0a52f'), outline=INK, width=6 * S)
    d.rounded_rectangle((270 * S, 200 * S, 320 * S, 340 * S), 18 * S, fill=rgb('#e0a52f'), outline=INK, width=6 * S)
    for x in (50, 250):
        d.rectangle((x * S, 340 * S, (x + 30) * S, 420 * S), fill=rgb('#c9902a'), outline=INK, width=6 * S)
    d.ellipse((150 * S, 2 * S, 190 * S, 42 * S), fill=rgb('#f7c948'), outline=INK, width=5 * S)
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def crowd(col, n=24, seed=1, w=560, h=330):
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    pos = [(x + (45 if (y // 80) % 2 else 0), y) for y in (50, 130, 210) for x in range(60, w - 90, 92)]
    rnd.shuffle(pos)
    pos = sorted(pos[:n], key=lambda p: p[1])
    c = rgb(col)
    for x, y in pos:
        x += rnd.randrange(-8, 8)
        d.ellipse(((x - 30) * S, (y + 26) * S, (x + 30) * S, (y + 96) * S), fill=c, outline=INK, width=4 * S)
        d.ellipse(((x - 22) * S, (y - 22) * S, (x + 22) * S, (y + 26) * S), fill=rgb(rnd.choice(['#d79a6b', '#c98a5c', '#a86a42', '#e0a87a'])), outline=INK, width=4 * S)
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def icon_film(w=520, h=360):
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 40 * S, w * S, (h - 40) * S), 16 * S, fill=rgb('#1f1a2e'), outline=INK, width=5 * S)
    for x in range(20, w - 20, 40):
        d.rounded_rectangle((x * S, 52 * S, (x + 22) * S, 72 * S), 4 * S, fill=rgb('#fff7e0'))
        d.rounded_rectangle((x * S, (h - 72) * S, (x + 22) * S, (h - 52) * S), 4 * S, fill=rgb('#fff7e0'))
    cols = ['#f08a62', '#6c8ccd', '#8bc26a']
    for i in range(3):
        x0 = 28 + i * 160
        d.rounded_rectangle((x0 * S, 90 * S, (x0 + 140) * S, (h - 90) * S), 8 * S, fill=rgb(cols[i]), outline=rgb('#0e0a22'), width=4 * S)
        d.ellipse(((x0 + 45) * S, 120 * S, (x0 + 95) * S, 170 * S), fill=(255, 255, 255, 200))
        d.rounded_rectangle(((x0 + 20) * S, 185 * S, (x0 + 120) * S, (h - 105) * S), 14 * S, fill=(255, 255, 255, 170))
    return im.resize((w, h), Image.LANCZOS)


def icon_clap_sprout(g):
    S = 2
    w, h = 420, 560
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bx, by = 60, 400
    d.rounded_rectangle((bx * S, (by + 30) * S, (bx + 300) * S, (by + 150) * S), 10 * S, fill=rgb('#2a2a38'), outline=INK, width=6 * S)
    d.polygon([(bx * S, (by + 30) * S), ((bx + 300) * S, (by + 30) * S), ((bx + 296) * S, (by - 14) * S), ((bx + 8) * S, (by - 40) * S)], fill=rgb('#f4efe4'), outline=INK)
    for i in range(6):
        x = bx + 18 + i * 48
        d.polygon([(x * S, (by - 36 + i * 4) * S), ((x + 26) * S, (by - 32 + i * 4) * S), ((x + 6) * S, (by + 30) * S), ((x - 20) * S, (by + 30) * S)], fill=rgb('#2a2a38'))
    d.line([(bx * S, (by - 40) * S), ((bx + 296) * S, (by - 14) * S), ((bx + 300) * S, (by + 30) * S), (bx * S, (by + 30) * S), (bx * S, (by - 40) * S)], fill=INK, width=6 * S, joint='curve')
    d.ellipse(((bx + 100) * S, (by + 70) * S, (bx + 200) * S, (by + 130) * S), fill=rgb('#6b4a2a'))
    # sprout
    cx = bx + 150
    top = by - 40
    L = 30 + g * 270
    pts = [(cx + math.sin(i / 6 * 1.2) * 16 * g, top - L * i / 6) for i in range(7)]
    d.line([(x * S, y * S) for x, y in pts], fill=INK, width=17 * S, joint='curve')
    d.line([(x * S, y * S) for x, y in pts], fill=rgb('#4aa84a'), width=10 * S, joint='curve')

    def leaf(x, y, ang, sz):
        P = []
        for k in range(0, 21):
            u = k / 20
            P.append((x + math.cos(ang) * sz * u - math.sin(ang) * sz * 0.34 * math.sin(math.pi * u), y + math.sin(ang) * sz * u + math.cos(ang) * sz * 0.34 * math.sin(math.pi * u)))
        for k in range(20, -1, -1):
            u = k / 20
            P.append((x + math.cos(ang) * sz * u + math.sin(ang) * sz * 0.34 * math.sin(math.pi * u), y + math.sin(ang) * sz * u - math.cos(ang) * sz * 0.34 * math.sin(math.pi * u)))
        d.polygon([(a * S, b * S) for a, b in P], fill=rgb('#6fd16a'), outline=INK)
    if g > 0.25:
        k = clamp((g - 0.25) / 0.3)
        leaf(pts[3][0], pts[3][1], math.radians(-150), 90 * k)
    if g > 0.5:
        k = clamp((g - 0.5) / 0.3)
        leaf(pts[4][0], pts[4][1], math.radians(-30), 100 * k)
    if g > 0.85:
        k = clamp((g - 0.85) / 0.15)
        d.ellipse(((pts[-1][0] - 26 * k) * S, (pts[-1][1] - 26 * k) * S, (pts[-1][0] + 26 * k) * S, (pts[-1][1] + 26 * k) * S), fill=rgb('#f7c948'), outline=INK, width=5 * S)
    return im.resize((w, h), Image.LANCZOS)


def icon_bars(vals, dead=False):
    S = 2
    w, h = 760, 470
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S, h * S), 28 * S, fill=rgb('#fff7e0'), outline=INK, width=6 * S)
    d.line((60 * S, 390 * S, 700 * S, 390 * S), fill=INK, width=6 * S)
    hs = [150, 250, 320]
    labs = ['2005', '2006', '2011']
    for i, v in enumerate(vals):
        x0 = 100 + i * 210
        hh = hs[i] * ease_back(clamp(v)) if v > 0 else 0
        col = rgb('#9a9aa6') if (dead and i == 2) else rgb('#f7c948')
        if hh > 2:
            d.rounded_rectangle((x0 * S, (390 - hh) * S, (x0 + 150) * S, 390 * S), 10 * S, fill=col, outline=INK, width=5 * S)
        d.text(((x0 + 75) * S, 428 * S), labs[i], font=fnt(46 * S), fill=INK, anchor='mm', stroke_width=S, stroke_fill=INK)
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def icon_blueprint():
    S = 2
    w, h = 340, 280
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S, h * S), 14 * S, fill=rgb('#2f5fa8'), outline=INK, width=6 * S)
    for x in range(30, w, 40):
        d.line((x * S, 14 * S, x * S, (h - 14) * S), fill=(255, 255, 255, 50), width=2 * S)
    for y in range(30, h, 40):
        d.line((14 * S, y * S, (w - 14) * S, y * S), fill=(255, 255, 255, 50), width=2 * S)
    d.rectangle((60 * S, 70 * S, 160 * S, 200 * S), outline='white', width=5 * S)
    d.ellipse((200 * S, 70 * S, 290 * S, 160 * S), outline='white', width=5 * S)
    d.line((60 * S, 230 * S, 290 * S, 230 * S), fill='white', width=5 * S)
    d.polygon([(190 * S, 240 * S), (300 * S, 220 * S), (300 * S, 250 * S)], fill='white')
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def icon_mountain():
    S = 2
    w, h = 380, 280
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 260 * S), (110 * S, 70 * S), (200 * S, 180 * S), (270 * S, 40 * S), (w * S, 260 * S)], fill=rgb('#6f6a86'), outline=INK)
    d.line([(0, 260 * S), (110 * S, 70 * S), (200 * S, 180 * S), (270 * S, 40 * S), (w * S, 260 * S), (0, 260 * S)], fill=INK, width=6 * S, joint='curve')
    d.polygon([(90 * S, 105 * S), (110 * S, 70 * S), (132 * S, 108 * S), (112 * S, 96 * S)], fill='white')
    d.polygon([(245 * S, 84 * S), (270 * S, 40 * S), (296 * S, 90 * S), (272 * S, 74 * S)], fill='white')
    d.line((270 * S, 40 * S, 270 * S, -10 * S), fill=INK, width=6 * S)
    d.polygon([(270 * S, 0), (330 * S, 20 * S), (270 * S, 40 * S)], fill=rgb('#d63a4a'), outline=INK)
    return im.resize((w, h), Image.LANCZOS)


def icon_arrow(prog, w=260, h=120, col='#2b1b17'):
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    L = (w - 60) * clamp(prog)
    if L > 4:
        d.line((20 * S, h / 2 * S, (20 + L) * S, h / 2 * S), fill=rgb(col), width=16 * S)
        if prog > 0.9:
            x = 20 + L
            d.polygon([((x - 10) * S, (h / 2 - 34) * S), ((x + 34) * S, h / 2 * S), ((x - 10) * S, (h / 2 + 34) * S)], fill=rgb(col))
    return im.resize((w, h), Image.LANCZOS)
