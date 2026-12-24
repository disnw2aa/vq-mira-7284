"""Election symbols as our own simple cartoon objects (sun, leaves, whistle ...), never a copy of a party's artwork. sym('DMK', 100) = round badge. Same size and style for every party."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw
K = '#17120f'; Z = 4
def arc(cx, cy, rx, ry, a, b, n=40): return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def rot(p, a, cx=0, cy=0): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in p]
class P:
    def __init__(s, d): s.d = d
    def poly(s, p, c, w=5):
        q = [(x * Z, y * Z) for x, y in p]; s.d.polygon(q, fill=c)
        if w: s.line(p + p[:2], K, w)
    def line(s, p, c=K, w=5):
        s.d.line([(x * Z, y * Z) for x, y in p], fill=c, width=int(w * Z), joint='curve')
        for x, y in (p[0], p[-1]): s.d.ellipse([(x - w / 2) * Z, (y - w / 2) * Z, (x + w / 2) * Z, (y + w / 2) * Z], fill=c)
    def el(s, x, y, rx, ry, c, w=5): s.poly(arc(x, y, rx, ry, 0, 360, 60), c, w)
def leaf(l, w): return [(l * i / 24, -w * math.sin(math.pi * (i / 24) ** .8)) for i in range(25)] + [(l * i / 24, w * math.sin(math.pi * (i / 24) ** .8)) for i in range(24, -1, -1)]
def sun(p):
    for a in range(200, 341, 20): p.line([(100 + 58 * math.cos(math.radians(a)), 122 + 58 * math.sin(math.radians(a))), (100 + 80 * math.cos(math.radians(a)), 122 + 80 * math.sin(math.radians(a)))], '#e8641b', 8)
    p.poly(arc(100, 122, 45, 45, 180, 360), '#ffb51f'); p.poly([(28, 150), (62, 112), (100, 150)], '#3f9a4d'); p.poly([(90, 150), (134, 106), (174, 150)], '#2f7f3f')
def leaves(p):
    p.line([(100, 160), (100, 118)], '#6b4a22', 9)
    for a in (-142, -38): q = rot(leaf(84, 25), a, 100, 122); p.poly(q, '#3fae49'); p.line(rot([(6, 0), (70, 0)], a, 100, 122), '#1f6e2b', 4)
def whistle(p):
    p.poly([(84, 66), (166, 66), (166, 96), (122, 96)] + arc(84, 108, 42, 42, -18, 270), '#ffc62b'); p.el(84, 108, 17, 17, '#5b2a10'); p.poly([(108, 66), (126, 66), (120, 80), (108, 80)], '#5b2a10', 3); p.line(arc(40, 72, 14, 14, 60, 330), '#c32030', 6)
    for a, b in (((140, 50), (146, 36)), ((158, 52), (170, 40))): p.line([a, b], '#c32030', 6)
def drum(p):
    p.poly([(44, 82)] + arc(100, 84, 56, 76, 180, 0) + [(156, 82)], '#b5562a'); [p.line([(x, 92), (100 + (x - 100) * .45, 146)], '#f6e3bd', 4) for x in (58, 79, 100, 121, 142)]; p.el(100, 82, 58, 20, '#fbe9c8')
    p.line([(60, 38), (92, 78)], '#7a4a1e', 7); p.line([(140, 38), (110, 78)], '#7a4a1e', 7)
def pot(p): p.el(100, 116, 54, 46, '#c8622d'); p.poly([(78, 78), (74, 58), (126, 58), (122, 78)], '#c8622d'); p.el(100, 56, 34, 9, '#8e3f18'); p.line(arc(100, 100, 47, 14, 15, 165), '#f6d9a8', 5)
def corn(p):
    for x, a in ((74, -8), (102, 6)):
        t = rot([(0, -58)], a, x, 104)[0]; p.line([(x, 160), t], '#7a8f2a', 5)
        for i in range(5):
            for s in (-1, 1): c = rot([(s * 9, -52 + i * 15)], a, x, 104)[0]; p.poly([(c[0] + u, c[1] + v) for u, v in rot(arc(0, 0, 6, 11, 0, 360, 20), a + s * 24)], '#f3b92a', 2.5)
    p.poly(arc(112, 96, 56, 56, -70, 92) + arc(102, 92, 48, 50, 88, -62), '#c9d0d8', 4); p.line([(110, 152), (92, 170)], '#7a4a1e', 11)
def ladder(p):
    for y in range(52, 160, 22): p.line([(74, y), (126, y)], K, 13); p.line([(74, y), (126, y)], '#d99a4a', 6)
    for x in (72, 128): p.line([(x, 36), (x, 166)], K, 17); p.line([(x, 36), (x, 166)], '#c17f35', 9)
def hand(p):
    c = '#f0b98d'; F = [((74, 100), (68, 52)), ((92, 96), (91, 40)), ((110, 96), (114, 44)), ((127, 104), (136, 62)), ((72, 134), (44, 104))]
    for a, b in F: p.line([a, b], K, 25)
    p.el(100, 126, 36, 36, c); p.poly([(80, 152), (120, 152), (122, 176), (78, 176)], c)
    for a, b in F: p.line([a, b], c, 16)
    p.el(100, 126, 31, 31, c, 0); p.line([(82, 120), (118, 114)], '#a8683f', 3); p.line([(84, 134), (112, 128)], '#a8683f', 3)
def lotus(p):
    for a, l, w, c in ((-165, 72, 17, '#e76b9b'), (-15, 72, 17, '#e76b9b'), (-140, 78, 20, '#f084ae'), (-40, 78, 20, '#f084ae'), (-115, 84, 21, '#f7a3c4'), (-65, 84, 21, '#f7a3c4'), (-90, 88, 21, '#fcc4d9')): p.poly(rot(leaf(l, w), a, 100, 134), c, 4)
    p.line(arc(100, 140, 52, 12, 10, 170), '#2f8f45', 9)
SYM = {'DMK': sun, 'ADMK': leaves, 'AIADMK': leaves, 'TVK': whistle, 'DMDK': drum, 'VCK': pot, 'CPI': corn, 'IUML': ladder, 'CONGRESS': hand, 'INC': hand, 'BJP': lotus}
# when each symbol was last looked up on the web ('well known' = not looked up yet)
CHECKED = {'DMK': '2026-12-23', 'TVK': '2026-12-23', 'DMDK': '2026-12-23', 'VCK': '2026-12-23', 'CPI': '2026-12-23', 'ADMK': 'well known', 'CONGRESS': 'well known', 'BJP': 'well known', 'IUML': 'well known'}
def newsym(name, fn, checked):
    """a symbol that is not here: fn(p) draws on a 200x200 sheet with p.poly(points, colour[, line]) p.line(points, colour, width) p.el(x, y, rx, ry, colour). checked = date you looked it up. Helpers: arc rot leaf"""
    SYM[name] = fn; CHECKED[name] = checked; sym.cache_clear()
@lru_cache(None)
def sym(k, dia=110):
    im = Image.new('RGBA', (200 * Z, 200 * Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((3 * Z, 3 * Z, 197 * Z, 197 * Z), fill='#fffaf0', outline=K, width=7 * Z)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); SYM[k](P(ImageDraw.Draw(g))); s = 168 * Z; b = g.getbbox(); g = g.crop(b); q = 132 * Z / max(g.size); g = g.resize((int(g.width * q), int(g.height * q)), Image.LANCZOS)
    im.alpha_composite(g, ((im.width - g.width) // 2, (im.height - g.height) // 2)); return im.resize((dia, dia), Image.LANCZOS)
