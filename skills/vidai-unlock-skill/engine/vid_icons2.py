import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from vid_core import *
import vid_assets as A

S2 = 2
def cv(w, h):
    im = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def fin(im): return im.resize((im.width // S2, im.height // S2), Image.LANCZOS)
def sc(v): return [(x * S2, y * S2) for x, y in v]
def bx(*b): return tuple(v * S2 for v in b)
def ot(): return 6 * S2

@lru_cache(None)
def make(name):
    kind, _, arg = name.partition(':')
    if kind == 'drop':
        im, d = cv(300, 340)
        pts = [(150, 20)] + [(150 + 95 * math.sin(a / 20 * math.pi), 200 + 95 * -math.cos(a / 20 * math.pi)) for a in range(0, 21)]
        d.polygon(sc([(150, 20), (232, 170), (240, 210)] + [(150 + 92 * math.cos(math.radians(a)), 220 + 92 * math.sin(math.radians(a))) for a in range(0, 181, 10)] + [(60, 210), (68, 170)]), fill=rgb('#4aa3e8'), outline=INK)
        d.line(sc([(150, 20), (232, 170), (240, 210)] + [(150 + 92 * math.cos(math.radians(a)), 220 + 92 * math.sin(math.radians(a))) for a in range(0, 181, 10)] + [(60, 210), (68, 170), (150, 20)]), fill=INK, width=ot(), joint='curve')
        d.arc(bx(90, 150, 150, 230), 150, 230, fill=(255, 255, 255, 220), width=10 * S2)
        return fin(im)
    if kind == 'factory':
        im, d = cv(340, 300)
        d.rectangle(bx(30, 130, 310, 270), fill=rgb('#6f6a86'), outline=INK, width=ot())
        for x in (240, 275):
            d.rectangle(bx(x, 50, x + 28, 130), fill=rgb('#8a8aa0'), outline=INK, width=ot())
        for x in (60, 130, 200):
            d.rectangle(bx(x, 170, x + 44, 210), fill=rgb('#ffd978'), outline=INK, width=4 * S2)
        for i, (x, y, r) in enumerate([(250, 36, 22), (276, 14, 26), (300, -6, 30)]):
            d.ellipse(bx(x - r, y - r + 20, x + r, y + r + 20), fill=(190, 190, 205, 200))
        return fin(im)
    if kind == 'shield':
        im, d = cv(300, 340)
        d.polygon(sc([(150, 20), (270, 60), (260, 190), (150, 320), (40, 190), (30, 60)]), fill=rgb('#3b5b92'), outline=INK)
        d.line(sc([(150, 20), (270, 60), (260, 190), (150, 320), (40, 190), (30, 60), (150, 20)]), fill=INK, width=ot(), joint='curve')
        d.polygon(A.star_poly(150 * S2, 150 * S2, 70 * S2, 30 * S2), fill=rgb('#f7c948'), outline=INK)
        return fin(im)
    if kind == 'med':
        im, d = cv(320, 320)
        d.rounded_rectangle(bx(20, 20, 300, 300), 50 * S2, fill=rgb('#fff7e0'), outline=INK, width=ot())
        d.rounded_rectangle(bx(130, 60, 190, 260), 14 * S2, fill=rgb('#d63a4a'), outline=INK, width=5 * S2)
        d.rounded_rectangle(bx(60, 130, 260, 190), 14 * S2, fill=rgb('#d63a4a'), outline=INK, width=5 * S2)
        d.rectangle(bx(136, 136, 184, 184), fill=rgb('#d63a4a'))
        return fin(im)
    if kind == 'ball':
        im, d = cv(320, 320)
        d.ellipse(bx(20, 20, 300, 300), fill=rgb('#fff7e0'), outline=INK, width=ot())
        d.polygon(A.star_poly(160 * S2, 160 * S2, 60 * S2, 60 * S2, rot=-90)[::2], fill=INK)
        for a in range(0, 360, 72):
            x, y = 160 + 110 * math.cos(math.radians(a - 90)), 160 + 110 * math.sin(math.radians(a - 90))
            d.polygon(sc([(x + 30 * math.cos(math.radians(a - 90 + k * 72)), y + 30 * math.sin(math.radians(a - 90 + k * 72))) for k in range(5)]), fill=INK)
            d.line(sc([(160 + 60 * math.cos(math.radians(a - 90)), 160 + 60 * math.sin(math.radians(a - 90))), (x, y)]), fill=INK, width=5 * S2)
        return fin(im)
    if kind == 'bottle':
        im, d = cv(300, 340)
        d.rounded_rectangle(bx(105, 20, 195, 70), 10 * S2, fill=rgb('#6f4a2a'), outline=INK, width=5 * S2)
        d.polygon(sc([(115, 70), (185, 70), (185, 120), (230, 190), (230, 310), (70, 310), (70, 190), (115, 120)]), fill=rgb('#3a8a4f'), outline=INK)
        d.line(sc([(115, 70), (185, 70), (185, 120), (230, 190), (230, 310), (70, 310), (70, 190), (115, 120), (115, 70)]), fill=INK, width=ot(), joint='curve')
        d.rectangle(bx(78, 210, 222, 270), fill=rgb('#fff7e0'), outline=INK, width=4 * S2)
        d.line(bx(30, 30, 270, 320), fill=rgb('#d63a4a'), width=18 * S2)
        d.line(bx(270, 30, 30, 320), fill=rgb('#d63a4a'), width=18 * S2)
        return fin(im)
    if kind == 'cal':
        mo, _, day = arg.partition('|')
        im, d = cv(340, 360)
        d.rounded_rectangle(bx(20, 30, 320, 340), 24 * S2, fill=rgb('#fff7e0'), outline=INK, width=ot())
        d.rounded_rectangle(bx(20, 30, 320, 120), 24 * S2, fill=rgb('#d63a4a'), outline=INK, width=ot())
        d.rectangle(bx(26, 90, 314, 120), fill=rgb('#d63a4a'))
        for x in (90, 250):
            d.rounded_rectangle(bx(x - 10, 6, x + 10, 56), 8 * S2, fill=rgb('#8a8a9a'), outline=INK, width=4 * S2)
        txt(d, (170, 76), mo, 60, (255, 255, 255), 'mm', 260, S2)
        txt(d, (170, 235), day, 140, INK, 'mm', 260, S2)
        return fin(im)
    if kind == 'house':
        im, d = cv(420, 340)
        d.polygon(sc([(60, 150), (200, 30), (340, 150)]), fill=rgb('#c0503c'), outline=INK)
        d.rectangle(bx(90, 150, 310, 310), fill=rgb('#f2dcae'), outline=INK, width=ot())
        d.rectangle(bx(120, 190, 170, 310), fill=rgb('#6b4a2a'), outline=INK, width=5 * S2)
        d.rounded_rectangle(bx(200, 190, 290, 250), 6 * S2, fill=rgb('#2b2f55'), outline=INK, width=5 * S2)
        d.rounded_rectangle(bx(205, 195, 285, 245), 4 * S2, fill=rgb('#6fb0f0'))
        d.polygon(sc([(190, 252), (300, 252), (312, 272), (178, 272)]), fill=rgb('#9a9aac'), outline=INK)
        return fin(im)
    if kind == 'ribbon':
        im, d = cv(260, 360)
        d.polygon(sc([(130, 40), (200, 120), (150, 200), (200, 330), (150, 300), (130, 330), (110, 300), (60, 330), (110, 200), (60, 120)]), fill=(25, 25, 32), outline=(120, 120, 130))
        d.ellipse(bx(95, 20, 165, 90), fill=(25, 25, 32), outline=(120, 120, 130), width=4 * S2)
        return fin(im)
    if kind == 'books':
        im, d = cv(360, 300)
        for i, (c, w, y) in enumerate([('#b8433f', 280, 200), ('#3f6fb5', 250, 130), ('#4f9a5f', 270, 60)]):
            d.rounded_rectangle(bx(40 + i * 12, y, 40 + i * 12 + w, y + 62), 8 * S2, fill=rgb(c), outline=INK, width=ot())
            d.line(bx(60 + i * 12, y + 14, 60 + i * 12 + w - 40, y + 14), fill=(255, 255, 255, 150), width=4 * S2)
        return fin(im)
    if kind == 'bell':
        im, d = cv(300, 320)
        d.polygon(sc([(150, 30), (230, 90), (240, 200), (270, 240), (30, 240), (60, 200), (70, 90)]), fill=rgb('#f7c948'), outline=INK)
        d.line(sc([(150, 30), (230, 90), (240, 200), (270, 240), (30, 240), (60, 200), (70, 90), (150, 30)]), fill=INK, width=ot(), joint='curve')
        d.ellipse(bx(125, 245, 175, 290), fill=rgb('#d9962a'), outline=INK, width=5 * S2)
        return fin(im)
    if kind == 'thumb':
        im, d = cv(320, 320)
        d.rounded_rectangle(bx(30, 140, 100, 290), 14 * S2, fill=rgb('#3f6fb5'), outline=INK, width=ot())
        d.polygon(sc([(110, 150), (170, 40), (210, 50), (200, 120), (290, 120), (300, 150), (285, 280), (110, 285)]), fill=rgb('#f7c948'), outline=INK)
        d.line(sc([(110, 150), (170, 40), (210, 50), (200, 120), (290, 120), (300, 150), (285, 280), (110, 285), (110, 150)]), fill=INK, width=ot(), joint='curve')
        return fin(im)
    if kind == 'bubble':
        im, d = cv(380, 320)
        d.rounded_rectangle(bx(20, 20, 360, 240), 50 * S2, fill=rgb('#fff7e0'), outline=INK, width=ot())
        d.polygon(sc([(90, 230), (80, 300), (160, 238)]), fill=rgb('#fff7e0'), outline=INK)
        for x in (110, 190, 270):
            d.ellipse(bx(x - 16, 112, x + 16, 144), fill=INK)
        return fin(im)
    if kind == 'play':
        im, d = cv(400, 260)
        d.rounded_rectangle(bx(20, 30, 380, 230), 60 * S2, fill=rgb('#e0303c'), outline=INK, width=ot())
        d.polygon(sc([(160, 80), (160, 180), (250, 130)]), fill='white')
        return fin(im)
    if kind == 'pin':
        im, d = cv(240, 340)
        d.polygon(sc([(120, 320), (30, 150), (40, 90)] + [(120 + 90 * math.cos(math.radians(a)), 110 + 90 * math.sin(math.radians(a))) for a in range(180, 361, 15)] + [(200, 90), (210, 150)]), fill=rgb('#d63a4a'), outline=INK)
        d.ellipse(bx(80, 70, 160, 150), fill=rgb('#fff7e0'), outline=INK, width=5 * S2)
        return fin(im)
    if kind == 'donut':
        pct = float(arg)
        im, d = cv(360, 360)
        d.ellipse(bx(20, 20, 340, 340), fill=rgb('#fff7e0'), outline=INK, width=ot())
        d.pieslice(bx(30, 30, 330, 330), -90, -90 + 360 * pct / 100, fill=rgb('#f7c948'), outline=INK, width=5 * S2)
        d.ellipse(bx(95, 95, 265, 265), fill=rgb('#fff7e0'), outline=INK, width=5 * S2)
        txt(d, (180, 182), f'{pct:g}%', 74, INK, 'mm', 150, S2)
        return fin(im)
    if kind == 'heart':
        im, d = cv(300, 280)
        pts = []
        for a in range(0, 360, 6):
            t = math.radians(a)
            pts.append((150 + 9.5 * 16 * math.sin(t) ** 3, 130 - 9.5 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
        d.polygon(sc(pts), fill=rgb('#e0404f'), outline=INK)
        d.line(sc(pts + [pts[0]]), fill=INK, width=ot(), joint='curve')
        return fin(im)
    if kind == 'flag':
        im, d = cv(300, 340)
        d.line(bx(60, 20, 60, 320), fill=INK, width=14 * S2)
        d.polygon(sc([(66, 30), (260, 60), (66, 150)]), fill=rgb('#d63a4a'), outline=INK)
        return fin(im)
    if kind == 'megaphone':
        im, d = cv(380, 300)
        d.polygon(sc([(60, 110), (200, 110), (320, 30), (320, 250), (200, 190), (60, 190)]), fill=rgb('#f7c948'), outline=INK)
        d.line(sc([(60, 110), (200, 110), (320, 30), (320, 250), (200, 190), (60, 190), (60, 110)]), fill=INK, width=ot(), joint='curve')
        d.rounded_rectangle(bx(90, 190, 140, 260), 10 * S2, fill=rgb('#8a5a2a'), outline=INK, width=5 * S2)
        return fin(im)
    raise KeyError(name)

CUSTOM = {}


def custom(name):
    import vid_bg as B
    fn, w, h = CUSTOM[name]; c = B.C.__new__(B.C); c.im = Image.new('RGBA', (w * B.Q, h * B.Q), (0, 0, 0, 0)); c.d = ImageDraw.Draw(c.im); fn(c); return c.im.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def icon(name):
    if name.startswith('flip:'): return icon(name[5:]).transpose(Image.FLIP_LEFT_RIGHT)      # 'flip:lorry' looks to the left
    if name in CUSTOM: return custom(name)
    simple = {'star': lambda: A.icon_star(300), 'ballot': A.icon_ballot, 'bulb': A.icon_bulb, 'chair': A.icon_chair,
              'film': A.icon_film, 'blueprint': A.icon_blueprint, 'mountain': A.icon_mountain,
              'panelc': A.panel_city, 'panelv': A.panel_village}
    if name in simple: return simple[name]()
    if name.startswith('crowd:'):
        c, n = name[6:].split('|'); return A.crowd(c, int(n), 3)
    return make(name)

