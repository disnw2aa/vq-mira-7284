"""New people: every body, age, hair, dress, face and pose from parameters. person(look, pose, mouth, blink, face) -> RGBA sprite
Space: x = 0 is the middle of the body, y = 0 the ground, up is negative."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from vid_core import *

PW, PH_, PX, PY, Z = 440, 640, 220, 610, 3
PEOPLE = {}


def folk(name, **kw): PEOPLE[name] = {**dict(skin='#c98a5c', hair='#1c1411', style='plait', dress='saree', c1='#b8285c', c2='#e0a52f', c3='#f7c948', leg=176, tor=138, w=1.0, head=1.0, female=1), **kw}


def curve(q, closed=True, n=9):
    """smooth line through the points"""
    m = len(q); out = []
    for i in range(m if closed else m - 1):
        p0, p1, p2, p3 = (q[(i - 1) % m], q[i], q[(i + 1) % m], q[(i + 2) % m]) if closed else (q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, m - 1)])
        for k in range(n): t = k / n; out.append(tuple(.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    return out + ([] if closed else [q[-1]])


class Pen:
    def __init__(s): s.im = Image.new('RGBA', (PW * Z, PH_ * Z), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def P(s, q): return [((x + PX) * Z, (y + PY) * Z) for x, y in q]
    def poly(s, q, f, o=INK, w=4.5, smooth=True):
        z = s.P(curve(q) if smooth else q); s.d.polygon(z, fill=c_(f))
        if o: s.d.line(z + z[:2], fill=c_(o), width=int(w * Z), joint='curve')
    def line(s, q, f=INK, w=4, smooth=True):
        z = s.P(curve(q, False) if smooth and len(q) > 2 else q); s.d.line(z, fill=c_(f), width=int(w * Z), joint='curve'); r = w * Z / 2
        for x, y in (z[0], z[-1]): s.d.ellipse((x - r, y - r, x + r, y + r), fill=c_(f))
    def el(s, x, y, rx, ry, f, o=INK, w=4.5): (x0, y0), = s.P([(x, y)]); s.d.ellipse((x0 - rx * Z, y0 - ry * Z, x0 + rx * Z, y0 + ry * Z), fill=c_(f) if f else None, outline=c_(o) if o else None, width=int(w * Z))
    def over(s, fn):
        """soft see-through layer, only where something is already drawn"""
        l = Pen(); fn(l); l.im.putalpha(ImageChops.multiply(l.im.getchannel('A'), s.im.getchannel('A').point(lambda v: 255 if v > 200 else 0))); s.im.alpha_composite(l.im); s.d = ImageDraw.Draw(s.im)


def c_(c): return rgb(c) if isinstance(c, str) else c
def mul(c, k): return tuple(int(min(255, max(0, v * k))) for v in rgb(c))


# hand and elbow relative to the shoulder: (elbow dx, dy, hand dx, dy) for left and right (right mirrored by hand)
ARMS = {'down': ((-20, 62, -14, 124), (20, 62, 14, 124)), 'talk': ((-28, 58, 14, 76), (28, 58, -14, 76)), 'talkR': ((-20, 62, -14, 124), (34, 48, 40, -8)), 'point': ((-20, 62, -14, 124), (44, 10, 96, -28)), 'up': ((-38, -20, -36, -88), (38, -20, 36, -88)),
        'think': ((-26, 60, 22, 70), (26, 58, -30, -4)), 'wave': ((-20, 62, -14, 124), (42, 14, 56, -52)), 'namaste': ((-30, 56, 46, 26), (30, 56, -46, 26)), 'hip': ((-44, 48, -6, 92), (20, 62, 14, 124)), 'book': ((-26, 60, 26, 58), (26, 60, -26, 58)), 'stick': ((-20, 62, -14, 124), (32, 50, 44, 92)), 'clapA': ((-34, 50, 26, 18), (34, 50, -26, 18)), 'clapB': ((-44, 40, -14, 10), (44, 40, 14, 10)), 'phone': ((-20, 62, -14, 124), (46, 38, 20, -52)), 'give': ((-20, 62, -14, 124), (36, 44, 88, 22)), 'vote': ((-20, 62, -14, 124), (34, 50, 84, 60)), 'hold': ((-32, 56, 34, 62), (32, 56, -20, 84)), 'cry': ((-34, 44, 26, -34), (20, 62, 14, 124)), 'walkA': ((-26, 58, -34, 112), (16, 60, -6, 116)), 'walkB': ((-16, 60, 6, 116), (26, 58, 34, 112)), 'lap': ((-26, 56, 8, 92), (26, 56, -8, 92)),
        'bag': ((-20, 62, -14, 124), (26, 50, -14, 34))}
ITEM = {'phone': 'phone', 'give': 'money', 'vote': 'paper'}      # what the right hand holds in that pose


def arms_of(pose):
    """'talk' or a mix 'talk>point:3' (0..6)"""
    if '>' not in pose: return ARMS[pose]
    a, b = pose.split('>'); b, k = b.split(':'); k = int(k) / 6; k = k * k * (3 - 2 * k); return tuple(tuple(u + (v - u) * k for u, v in zip(p, q)) for p, q in zip(ARMS[a], ARMS[b]))


FACES = ('normal', 'happy', 'sad', 'angry', 'shocked', 'worried', 'crying')


def hand(p, x, y, skin, a=0):
    p.el(x, y, 14.5, 14.5, skin, INK, 4); p.line([(x - 6 * math.cos(a), y - 7), (x + 3 * math.cos(a), y - 1)], mul(skin, .72), 2.6)


def arm(p, L, sx, sy, d, side, front=True):
    ex, ey, hx, hy = d; k = (L['leg'] + L['tor']) / 314; k = max(k, .62); ex, ey, hx, hy = [v * k for v in (ex, ey, hx, hy)]; e, h = (sx + ex, sy + ey), (sx + hx, sy + hy); w = 27 * (1 if L['female'] else 1.12) * max(.8, k) * (.94 + .06 * L['w']); sk = L['skin']; sl = L.get('sleeve', 'short'); sc = L.get('sc', L['c2'])
    p.line([(sx, sy), e, h], INK, w + 8, False); p.line([(sx, sy), e, h], sk if sl == 'short' else sc, w, False)
    if sl == 'short': m = (sx + (e[0] - sx) * .62, sy + (e[1] - sy) * .62); p.line([(sx, sy), m], INK, w + 13, False); p.line([(sx, sy), m], sc, w + 5, False); u = math.atan2(e[1] - sy, e[0] - sx) + math.pi / 2; p.line([(m[0] + math.cos(u) * (w / 2 + 2), m[1] + math.sin(u) * (w / 2 + 2)), (m[0] - math.cos(u) * (w / 2 + 2), m[1] - math.sin(u) * (w / 2 + 2))], L.get('trim', L['c3']), 5, False)
    hand(p, *h, sk)
    v = math.atan2(h[1] - e[1], h[0] - e[0]); b = (h[0] - 17 * math.cos(v), h[1] - 17 * math.sin(v)); u = v + math.pi / 2
    if L.get('bangles'):
        for j, c in enumerate(L['bangles']): z = (b[0] - 6 * j * math.cos(v), b[1] - 6 * j * math.sin(v)); p.line([(z[0] + math.cos(u) * w * .5, z[1] + math.sin(u) * w * .5), (z[0] - math.cos(u) * w * .5, z[1] - math.sin(u) * w * .5)], c, 5, False)
    if L.get('watch') and side < 0: p.line([(b[0] + math.cos(u) * w * .5, b[1] + math.sin(u) * w * .5), (b[0] - math.cos(u) * w * .5, b[1] - math.sin(u) * w * .5)], '#2b2b36', 8, False)
    return h


def stride(L, s, long=1): return s * L.get('step', 0) * (22 if long else 9), -max(0, s * L.get('step', 0)) * (12 if long else 5)


def feet(p, L, y=0, kind='sandal', dx=24):
    y_ = y
    for s in (-1, 1):
        o, up = stride(L, s, L['dress'] not in ('saree', 'veshti', 'gown')); x = s * dx * L['w'] + o * .5; y = y_ + up
        if kind == 'shoe': p.poly([(x - 19, y - 16), (x + 19, y - 16), (x + 25 + 4 * s, y - 4), (x + 18, y), (x - 18, y), (x - 25 + 4 * s, y - 4)], L.get('shoe', '#26202a'))
        else: p.el(x + 3 * s, y - 8, 21, 10, L['skin'], INK, 4); p.line([(x - 12, y - 14), (x + 3 * s, y - 5), (x + 14, y - 14)], L.get('shoe', '#8a4a2a'), 5)


def legs(p, L, c, bot=-10, w=33, top=0):
    for s in (-1, 1):
        o, up = stride(L, s); x = s * 24 * L['w']; q = w * L['w'] / 2; x2 = x + o * .5; b = bot + up; p.poly([(x - q, -L['leg'] - 12), (x + q, -L['leg'] - 12), (x2 + q * .86, b), (x2 - q * .86, b)], c, smooth=False)
        if L.get('sitting'): p.el(x, -L['leg'] + 12, q + 5, 17, c, INK, 4.5)


def torso(p, L, c, bot=0):
    y1, y0 = -L['leg'], -L['leg'] - L['tor']; k = L['w']; s, wa, hp = (50, 40, 53) if L['female'] else (62, 54, 52)
    if L.get('child'): s, wa, hp = 40, 38, 42
    p.poly([(-s * .55 * k, y0 - 2), (s * .55 * k, y0 - 2), (s * k, y0 + 10), (wa * k + 3, y0 + L['tor'] * .5), (wa * k, y0 + L['tor'] * .66), (hp * k, y1 + bot), (0, y1 + bot + 5), (-hp * k, y1 + bot), (-wa * k, y0 + L['tor'] * .66), (-wa * k - 3, y0 + L['tor'] * .5), (-s * k, y0 + 10)], c); return s * k, wa * k, hp * k, y0, y1


def saree(p, L, tucked=False):
    k = L['w']; y1, y0 = -L['leg'], -L['leg'] - L['tor']; bot = -46 if tucked else -9; c, tr = L['c1'], L['c3']
    if tucked: legs(p, L, L['skin'], -10, 27)
    feet(p, L); torso(p, L, L['c2']); hw = 56 * k; q = [(-44 * k, y1 - 30), (44 * k, y1 - 30), (hw, y1 + 14), (hw + 6, y1 * .45), (hw + 4, bot), (0, bot + 5), (-hw - 4, bot), (-hw - 6, y1 * .45), (-hw, y1 + 14)]; p.poly(q, c)
    for j, x in enumerate((-20, -6, 8, 22)): p.line([(x * .55, y1 - 4), (x * .9, y1 * .5), (x * 1.15, bot - 14)], mul(c, .78), 3.4)
    p.line([(-hw - 1, bot - 9), (0, bot - 4), (hw + 1, bot - 9)], tr, 10); p.line([(-hw - 2, bot - 17), (0, bot - 12), (hw + 2, bot - 17)], mul(c, .7), 2.4)
    if L.get('dots'): [p.el(x, y, 3.4, 3.4, tr, None) for x, y in ((-38, y1 + 40), (38, y1 + 52), (-34, y1 + 92), (40, y1 + 104), (-42, y1 + 66 - 200 * 0), (30, y1 + 24)) if y < bot - 24]


def pallu(p, L):
    k = L['w']; y1, y0 = -L['leg'], -L['leg'] - L['tor']; c, tr = L['c1'], L['c3']; q = [(-52 * k, y0 + 12), (-30 * k, y0 - 1), (-12 * k, y0 + 22), (20 * k, y0 + 62), (46 * k, y1 - 24), (50 * k, y1 + 10), (10 * k, y1 + 2), (-30 * k, y0 + 84), (-50 * k, y0 + 46)]; p.poly(q, c); p.line([(-16 * k, y0 + 14), (16 * k, y0 + 58), (45 * k, y1 - 28)], tr, 7)
    for o in (0, 1, 2): p.line([(-40 * k + 5 * o, y0 + 22 + 12 * o), (-10 * k, y0 + 66 + 12 * o), (32 * k, y1 - 14 + 8 * o)], mul(c, .8), 2.8)


def pallu_back(p, L): k = L['w']; y0 = -L['leg'] - L['tor']; p.poly([(-54 * k, y0 + 8), (-30 * k, y0), (-40 * k, y0 + 90), (-52 * k, y0 + 178), (-80 * k, y0 + 172), (-70 * k, y0 + 84)], mul(L['c1'], .86)); p.line([(-78 * k, y0 + 166), (-54 * k, y0 + 171)], L['c3'], 8)


def teeth_mouth(p, my, X, o, edge):
    """soft speaking mouth: smiling corners, upper teeth, tongue. o = how far open, 0.25 to 1"""
    w = 10.6 + 3.2 * o; h = 3.6 + 10.4 * o; n = 18; c = -3.6
    top = [(w * (2 * i / n - 1), c + 2.6 * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    bot = [(w * math.cos(math.pi * i / n) * (1 - .10 * math.sin(math.pi * i / n)), c + (h - c) * math.sin(math.pi * i / n) ** .8) for i in range(1, n)]
    P_ = lambda q: [(X(a), my + X(b)) for a, b in q]; p.poly(P_(top + bot), '#5e1a24', None)
    if o > .3: k = w * .56; tg = (h - c) * .34; p.poly(P_([(k * math.cos(math.pi * i / 14), h - .9 - tg * math.sin(math.pi * i / 14)) for i in range(15)] + [(-k * .7, h - .7), (k * .7, h - .7)]), '#ee7f90', None)
    d = min(4.2, (h - c) * .36); u = [(a * .92, b) for a, b in top]; p.poly(P_(u + [(a * .88, b + d * (1 - .6 * (a / w) ** 2)) for a, b in reversed(top)]), '#fffdf6', None)
    p.line(P_(top + bot + top[:2]), edge, 3.6)


def bright_eye(p, X, ex, ey, s, blink, fem, k=1):
    """simple friendly eye: one dark oval, one clear shine and a small one. No lashes, no make-up (the user wants it simple)"""
    if blink: p.line([(ex - X(9 * k), ey + X(2)), (ex, ey + X(6)), (ex + X(9 * k), ey + X(2))], INK, 4); return
    p.el(ex, ey, X(9.2 * k), X(12 * k), '#1e1412', None); p.el(ex - X(2.4 * k), ey - X(4.4 * k), X(3.5 * k), X(4.1 * k), '#ffffff', None); p.el(ex + X(3 * k), ey + X(4.8 * k), X(1.6 * k), X(1.8 * k), '#ffffff', None)


def head_(p, L, mouth, blink, face):
    if L.get('headfn'): return L['headfn'](p, L, mouth, blink, face)      # a leader with an own drawn face
    y0 = -L['leg'] - L['tor']; h = L['head']; hy = y0 - 74 * h; sk = L['skin']; H = L['hair']; st = L['style']; X = lambda x: x * h; Y = lambda y: hy + y * h; hl = mul(H, 1.9 if sum(rgb(H)) < 200 else 1.12)
    p.poly([(-13, y0 + 12), (-13, y0 - 22), (13, y0 - 22), (13, y0 + 12), (0, y0 + 19)], sk, INK, 4); p.over(lambda l: l.poly([(-13, y0 - 20), (13, y0 - 20), (12, y0 - 4), (-12, y0 - 8)], (60, 20, 20, 60), None))
    if L.get('chain'): p.line([(-16, y0 - 1), (0, y0 + 24), (16, y0 - 1)], L['chain'], 4); p.el(0, y0 + 26, 5, 5.5, L['chain'], INK, 2)
    for s in (-1, 1): p.el(X(s * 64), Y(6), X(9), X(13), sk, INK, 4)
    p.poly([(X(-62), Y(-20)), (X(-40), Y(-58)), (0, Y(-68)), (X(40), Y(-58)), (X(62), Y(-20)), (X(61), Y(18)), (X(42), Y(52)), (0, Y(67)), (X(-42), Y(52)), (X(-61), Y(18))], sk)
    fr = {'part': [(-64, 6), (-70, -22), (-54, -62), (0, -80), (54, -62), (70, -22), (64, 6), (56, -14), (40, -36), (3, -50), (-40, -36), (-56, -14)], 'side': [(-64, 8), (-72, -20), (-56, -64), (4, -82), (58, -60), (70, -20), (64, 8), (58, -12), (46, -34), (18, -44), (-18, -52), (-44, -30), (-56, -10)], 'bang': [(-64, 10), (-72, -20), (-56, -64), (0, -82), (56, -64), (72, -20), (64, 10), (58, -16), (36, -20), (12, -24), (-12, -24), (-36, -20), (-58, -16)]}[L.get('front', 'part')]
    if st in ('short', 'curly', 'bald', 'crop', 'quiff'):
        if st == 'quiff':      # big soft wave on top, short sides
            p.poly([(X(-62), Y(2)), (X(-71), Y(-22)), (X(-62), Y(-58)), (X(-30), Y(-76)), (X(30), Y(-76)), (X(62), Y(-56)), (X(71), Y(-22)), (X(62), Y(2)), (X(56), Y(-22)), (X(44), Y(-36)), (X(-44), Y(-36)), (X(-56), Y(-22))], H)
            p.poly([(X(-60), Y(-34)), (X(-74), Y(-62)), (X(-58), Y(-92)), (X(-34), Y(-88)), (X(-20), Y(-110)), (X(12), Y(-104)), (X(28), Y(-118)), (X(56), Y(-100)), (X(74), Y(-104)), (X(80), Y(-72)), (X(66), Y(-40)), (X(44), Y(-30)), (X(16), Y(-38)), (X(-12), Y(-28)), (X(-36), Y(-36))], H)
            [p.line([(X(a), Y(b)), (X(c), Y(e)), (X(f), Y(g_))], hl, 5) for a, b, c, e, f, g_ in ((-50, -58, -40, -76, -18, -84), (-14, -54, 0, -80, 26, -92), (30, -52, 46, -72, 62, -80))]
        else: pass
    if st in ('short', 'curly', 'bald', 'crop'):
        if st == 'curly':
            q = [(X(66 * math.cos(math.radians(a))), Y(-20 + 58 * math.sin(math.radians(a)))) for a in range(172, 369, 14)]; [p.el(x, y, X(21), X(21), INK, None) for x, y in q]; [p.el(x, y, X(17.5), X(17.5), H, None) for x, y in q]; p.poly([(X(-60), Y(-22)), (X(-50), Y(-60)), (0, Y(-78)), (X(50), Y(-60)), (X(60), Y(-22)), (X(40), Y(-32)), (X(18), Y(-27)), (X(-4), Y(-35)), (X(-24), Y(-27)), (X(-44), Y(-33))], H, None); [p.line([(x - 5, y - 5), (x + 1, y - 9), (x + 6, y - 5)], hl, 2.6) for x, y in q[2:-2:2]]
        elif st == 'bald': [p.poly([(X(s * 58), Y(-22)), (X(s * 70), Y(-8)), (X(s * 67), Y(16)), (X(s * 58), Y(8))], H, INK, 3.6) for s in (-1, 1)]; p.line([(X(-34), Y(-50)), (X(-18), Y(-58)), (X(-2), Y(-60))], mul(sk, 1.25), 6)
        else:
            f_ = [(-66, 2), (-72, -26), (-56, -66), (-6, -84), (52, -68), (72, -26), (66, 2), (59, -22), (46, -42), (10, -40), (-26, -52), (-48, -34), (-58, -20)] if st == 'short' else [(-65, 0), (-69, -26), (-52, -60), (0, -72), (52, -60), (69, -26), (65, 0), (58, -26), (38, -46), (0, -50), (-38, -46), (-58, -26)]; p.poly([(X(a), Y(b)) for a, b in f_], H); p.line([(X(-44), Y(-54)), (X(-20), Y(-68)), (X(6), Y(-71))], hl, 5)
        if L.get('towelhead'): t = L['towelhead']; p.poly([(X(-72), Y(-20)), (X(-66), Y(-60)), (X(-10), Y(-90)), (X(52), Y(-76)), (X(74), Y(-20)), (X(34), Y(-40)), (X(-34), Y(-40))], t); [p.line([(X(-58 + 20 * j), Y(-30 - 5 * j)), (X(-10 + 14 * j), Y(-62)), (X(36 + 8 * j), Y(-72 + 14 * j))], mul(t, .78), 3.4) for j in range(3)]
        if L.get('helmet'): c = L['helmet']; p.poly([(X(-70), Y(-26)), (X(-58), Y(-74)), (0, Y(-96)), (X(58), Y(-74)), (X(70), Y(-26))], c); p.poly([(X(-82), Y(-34)), (X(82), Y(-34)), (X(82), Y(-22)), (X(-82), Y(-22))], mul(c, .86), smooth=False); p.line([(0, Y(-94)), (0, Y(-38))], mul(c, .8), 6, False)
    elif st not in ('towel', 'quiff'):
        p.poly([(X(a), Y(b)) for a, b in fr], H); p.line([(X(-46), Y(-46)), (X(-26), Y(-62)), (X(-4), Y(-68))], hl, 5)
        if L.get('front', 'part') == 'part': p.line([(0, Y(-78)), (0, Y(-52))], mul(sk, .85), 2.6)
    elif st == 'towel':
        t = L.get('towel', '#f7c948'); p.poly([(X(-58), Y(-4)), (X(-44), Y(-34)), (X(0), Y(-44)), (X(44), Y(-34)), (X(58), Y(-4)), (X(64), Y(-30)), (0, Y(-60)), (X(-64), Y(-30))], H); p.poly([(X(-70), Y(-18)), (X(-66), Y(-58)), (X(-20), Y(-92)), (X(38), Y(-88)), (X(72), Y(-54)), (X(70), Y(-18)), (X(34), Y(-40)), (X(-34), Y(-40))], t); [p.line([(X(-60 + 18 * j), Y(-28 - 6 * j)), (X(-20 + 14 * j), Y(-62)), (X(30 + 8 * j), Y(-80 + 14 * j))], mul(t, .78), 3.4) for j in range(3)]; p.poly([(X(60), Y(-40)), (X(92), Y(-28)), (X(96), Y(6)), (X(74), Y(-4)), (X(62), Y(-20))], t)
    # face
    fem = L['female']; by = {'sad': (5, -4), 'worried': (6, -5), 'crying': (7, -5), 'angry': (-6, 7), 'shocked': (-3, -7), 'happy': (0, -3)}.get(face, (0, 0)); old = L.get('old')
    for s in (-1, 1):
        ex = X(s * 27); ey = Y(4); rx, ry = X(8.8) * L.get('eyes', 1), X(12.5 if not L.get('child') else 13.5) * L.get('eyes', 1)
        if face == 'shocked': bright_eye(p, X, ex, ey, s, blink, fem, L.get('eyes', 1))
        elif blink or (face == 'happy' and L.get('smile_eyes')): p.line([(ex - X(11), ey + 1), (ex, ey - X(7)), (ex + X(11), ey + 1)], INK, 4)
        else:
            p.el(ex, ey, rx, ry, '#1e1412', None); p.el(ex - X(2.6), ey - X(4.6), X(3.6), X(4.2), '#ffffff', None); p.el(ex + X(3), ey + X(5), X(1.7), X(1.9), '#ffffff', None)
            if fem and not L.get('simple'): p.line([(ex - s * X(-3), ey - ry), (ex + s * X(9), ey - X(8)), (ex + s * X(15), ey - X(11))], INK, 3.6)
        a, b = by; p.line([(ex - s * X(-13), Y(-19 + b * -.2 - (a if a > 0 else 0) * .0 + (-a if a > 0 else 0) * 0 + b * .0) + (a * -.0)), (ex, Y(-24 + b)), (ex - s * X(13), Y(-19 + (-a if a > 0 else a * -1)))] if face in ('sad', 'worried', 'crying', 'angry') else [(ex - s * X(10), Y(-24 + b)), (ex, Y(-26 + b)), (ex + s * X(8), Y(-24.5 + b)), (ex + s * X(14), Y(-20 + b))], mul(H, .8) if not old else '#8a8a92', 4 if fem else 5.5)
    p.line([(X(-3), Y(16)), (X(3), Y(23)), (X(-4), Y(24))], mul(sk, .68), 3)
    p.over(lambda l: [l.el(X(s * 41), Y(27), X(12), X(8), (240, 90, 90, 74), None) for s in (-1, 1)])
    if old: [p.line([(X(s * 44), Y(6 + 6 * j)), (X(s * 54), Y(3 + 8 * j))], mul(sk, .72), 2.4) for s in (-1, 1) for j in (0, 1)]; [p.line([(X(s * 18), Y(28)), (X(s * 26), Y(38)), (X(s * 25), Y(45))], mul(sk, .74), 2.4) for s in (-1, 1)]; p.line([(X(-16), Y(-38)), (0, Y(-41)), (X(16), Y(-38))], mul(sk, .8), 2.4) if L.get('front') != 'bang' else None
    if L.get('beard'): b_ = L['beard'] if isinstance(L['beard'], str) else H; p.poly([(X(-60), Y(6)), (X(-46), Y(24)), (X(-24), Y(27)), (0, Y(25)), (X(24), Y(27)), (X(46), Y(24)), (X(60), Y(6)), (X(60), Y(34)), (X(36), Y(66)), (0, Y(80)), (X(-36), Y(66)), (X(-60), Y(34))], b_); p.el(0, Y(43), X(23), X(14), sk, None)
    lip = L.get('lip', '#b8394a') if fem else '#6a2a2a'; my = Y(42 if not L.get('stache') else 45)
    # every face speaks with the same mouth shapes, the shocked face too (no round O mouth)
    if mouth > 10: teeth_mouth(p, my, X, (mouth - 10) / 4, lip if fem else INK)
    elif mouth == 2: p.poly([(X(-14), my - 4), (0, my - 6), (X(14), my - 4), (X(9), my + X(11)), (0, my + X(14)), (X(-9), my + X(11))], '#5a1a20', lip if fem else INK, 4); p.el(0, my + X(9), X(6), X(4), '#e07080', None)
    elif mouth == 1: p.el(0, my + 1, X(10), X(6), '#5a1a20', lip if fem else INK, 4)
    elif face in ('sad', 'crying', 'worried'): p.line([(X(-12), my + 6), (0, my - 1), (X(12), my + 6)], lip if fem else INK, 4.4)
    elif face == 'shocked': p.line([(X(-11), my - 2), (X(-5), my + 1.8), (0, my + 2.8), (X(5), my + 1.8), (X(11), my - 2)], lip if fem else INK, 4.4)
    elif face == 'angry': p.line([(X(-12), my + 4), (X(-2), my), (X(12), my + 3)], INK, 4.6)
    elif face == 'happy': p.poly([(X(-18), my - 6), (0, my - 2), (X(18), my - 6), (X(10), my + X(9)), (0, my + X(12)), (X(-10), my + X(9))], '#ffffff', lip if fem else INK, 4)
    else: p.line([(X(-14), my - 3), (X(-7), my + 2.6), (0, my + 4.4), (X(7), my + 2.6), (X(14), my - 3)], lip if fem else INK, 4.4)
    if L.get('stache'): p.poly([(0, Y(29)), (X(14), Y(28)), (X(29), Y(36)), (X(16), Y(38)), (0, Y(35)), (X(-16), Y(38)), (X(-29), Y(36)), (X(-14), Y(28))], L['stache'] if isinstance(L['stache'], str) else H, INK, 2)
    if face == 'crying': [p.poly([(X(s * 30), Y(18)), (X(s * 35), Y(34)), (X(s * 30), Y(40)), (X(s * 25), Y(34))], '#7fd0f5', '#3a8ab8', 2.4) for s in (-1, 1)]
    if L.get('bindi'): p.el(0, Y(-23), X(3.3 if L.get('simple') else 4.6), X(3.3 if L.get('simple') else 4.6), '#c8202f', None)
    if L.get('glasses'): [p.el(X(s * 27), Y(5), X(20), X(19), None, L['glasses'] if isinstance(L['glasses'], str) else INK, 4) for s in (-1, 1)]; p.line([(X(-7), Y(2)), (0, Y(-1)), (X(7), Y(2))], L['glasses'] if isinstance(L['glasses'], str) else INK, 4)
    if L.get('ear'):
        for s in (-1, 1): p.el(X(s * 65), Y(22), X(4.5), X(4.5), L['ear'], INK, 2.4); (p.poly([(X(s * 65 - 8), Y(37)), (X(s * 65), Y(26)), (X(s * 65 + 8), Y(37))], L['ear'], INK, 2.6, False) if L.get('jimiki') else None)
    if L.get('stud'): p.el(X(9), Y(21), 2.4, 2.4, '#f7d774', None)
    if L.get('capc'):
        c = L['capc']; p.poly([(X(-70), Y(-34)), (X(-66), Y(-74)), (0, Y(-96)), (X(66), Y(-74)), (X(70), Y(-34)), (0, Y(-46))], c); p.poly([(X(-52), Y(-40)), (0, Y(-52)), (X(52), Y(-40)), (X(38), Y(-26)), (0, Y(-32)), (X(-38), Y(-26))], '#2a2118'); p.el(0, Y(-66), X(11), X(11), '#f7c948', INK, 3); p.line([(X(-62), Y(-42)), (0, Y(-56)), (X(62), Y(-42))], '#a3202c', 6)


def hair_back(p, L):
    y0 = -L['leg'] - L['tor']; h = L['head']; hy = y0 - 74 * h; H = L['hair']; st = L['style']; X = lambda x: x * h; Y = lambda y: hy + y * h; jas = lambda q, r=5.4: [p.el(x, y, r, r, '#ffffff', '#c9c2b0', 1.8) for x, y in q]
    if st == 'open': p.poly([(X(-66), Y(-20)), (X(-40), Y(-70)), (X(40), Y(-70)), (X(66), Y(-20)), (X(78), Y(50)), (X(74), Y(120)), (X(50), Y(136)), (X(26), Y(118)), (0, Y(130)), (X(-26), Y(118)), (X(-52), Y(136)), (X(-76), Y(118)), (X(-78), Y(50))], H)
    elif st == 'bob': p.poly([(X(-68), Y(-20)), (X(-42), Y(-72)), (X(42), Y(-72)), (X(68), Y(-20)), (X(82), Y(40)), (X(70), Y(70)), (X(40), Y(64)), (X(-40), Y(64)), (X(-70), Y(70)), (X(-82), Y(40))], H)
    elif st == 'bun': p.el(0, Y(-86), X(33), X(28), H); p.line([(X(-18), Y(-96)), (X(2), Y(-104)), (X(18), Y(-94))], mul(H, 1.7 if sum(rgb(H)) < 200 else .85), 4); jas([(X(-34 + 9.6 * j), Y(-72 - 5 * math.sin(j / 7 * math.pi))) for j in range(8)]) if L.get('jasmine') else None
    elif st == 'lowbun': p.el(X(52), Y(26), X(26), X(26), H)
    elif st == 'pony': p.poly([(X(30), Y(-60)), (X(76), Y(-66)), (X(100), Y(-20)), (X(96), Y(40)), (X(80), Y(76)), (X(72), Y(30)), (X(58), Y(-14))], H); p.line([(X(46), Y(-62)), (X(56), Y(-34))], L.get('ribbon', '#e0318c'), 8)
    elif st == 'starpony':      # high bouncy pony tail with a big ribbon
        p.poly([(X(16), Y(-78)), (X(44), Y(-112)), (X(84), Y(-108)), (X(112), Y(-74)), (X(116), Y(-22)), (X(104), Y(24)), (X(112), Y(54)), (X(84), Y(44)), (X(74), Y(8)), (X(70), Y(-34)), (X(50), Y(-60))], H)
        [p.line([(X(a), Y(b)), (X(c), Y(d)), (X(e), Y(f))], mul(H, 1.9), 5) for a, b, c, d, e, f in ((56, -98, 90, -76, 98, -34), (62, -78, 84, -44, 88, 6))]
    elif st == 'plait': p.poly([(X(-68), Y(-10)), (X(-40), Y(-70)), (X(40), Y(-70)), (X(68), Y(-10)), (X(66), Y(34)), (X(40), Y(52)), (X(-40), Y(52)), (X(-66), Y(34))], H)
    elif st == 'two': p.poly([(X(-68), Y(-10)), (X(-40), Y(-70)), (X(40), Y(-70)), (X(68), Y(-10)), (X(62), Y(30)), (X(-62), Y(30))], H)


def braid(p, x, y, n, H, s=1.0, dx=0, rib=None):
    for j in range(n): p.el(x + dx * j, y + 17 * s * j, 12.5 * s, 11.5 * s, H, INK, 3.6); p.line([(x + dx * j - 6 * s, y + 17 * s * j - 3), (x + dx * j, y + 17 * s * j + 4)], mul(H, 1.9), 2.4)
    e = (x + dx * n, y + 17 * s * n - 3); p.poly([(e[0] - 7, e[1]), (e[0] + 7, e[1]), (e[0] + 9, e[1] + 20 * s), (e[0], e[1] + 26 * s), (e[0] - 9, e[1] + 20 * s)], H)
    if rib: p.poly([(e[0], e[1]), (e[0] - 20 * s, e[1] - 11), (e[0] - 20 * s, e[1] + 11)], rib, INK, 3, False); p.poly([(e[0], e[1]), (e[0] + 20 * s, e[1] - 11), (e[0] + 20 * s, e[1] + 11)], rib, INK, 3, False); p.el(e[0], e[1], 5, 5, rib, INK, 3)


def hair_front(p, L):
    y0 = -L['leg'] - L['tor']; h = L['head']; hy = y0 - 74 * h; H = L['hair']
    if L.get('clip'): x, y = 47 * h, hy - 42 * h; [p.el(x + 10 * math.cos(a), y + 10 * math.sin(a), 8.5, 8.5, L['clip'], INK, 3) for a in [k * 2 * math.pi / 5 - 1.57 for k in range(5)]]; p.el(x, y, 6, 6, '#ffcf3f', INK, 2.6)
    if L['style'] == 'plait':
        braid(p, 44 * h, y0 - 6, L.get('len', 7), H, 1.0 * h, .6, L.get('ribbon'))
        if L.get('jasmine'): [p.el(x, y, 6.2, 6.2, '#ffffff', '#c9c2b0', 1.8) for x, y in [(34 * h + 5.2 * j + 0, y0 - 24 + 9 * math.sin(j / 5 * math.pi)) for j in range(6)] + [(33 * h + 5.4 * j, y0 - 13 + 9 * math.sin(j / 5 * math.pi)) for j in range(6)]]
    if L['style'] == 'starpony':
        c = L.get('ribbon', '#ff7a3c'); x, y = 36 * h, hy - 80 * h; p.poly([(x, y), (x - 36, y - 24), (x - 40, y + 12)], c, INK, 4); p.poly([(x, y), (x + 30, y - 32), (x + 38, y + 4)], c, INK, 4); p.el(x, y, 9, 9, mul(c, .85), INK, 3.6)
        p.poly([(66 * h, hy - 14 * h), (74 * h, hy + 14 * h), (68 * h, hy + 46 * h), (60 * h, hy + 52 * h), (62 * h, hy + 18 * h)], H, INK, 3.6); p.poly([(-66 * h, hy - 14 * h), (-74 * h, hy + 14 * h), (-68 * h, hy + 46 * h), (-60 * h, hy + 52 * h), (-62 * h, hy + 18 * h)], H, INK, 3.6)
    if L['style'] == 'two': [braid(p, s * 60 * h, y0 - 24, L.get('len', 4), H, .86 * h, s * 1.5, L.get('ribbon', '#d63a4a')) for s in (-1, 1)]


def collar(p, y0, c='#ffffff', w=1.0): p.poly([(-24 * w, y0 - 3), (0, y0 + 24), (-14 * w, y0 + 34), (-32 * w, y0 + 6)], c, INK, 3.4, False); p.poly([(24 * w, y0 - 3), (0, y0 + 24), (14 * w, y0 + 34), (32 * w, y0 + 6)], c, INK, 3.4, False)


def body(p, L):
    k = L['w']; y1, y0 = -L['leg'], -L['leg'] - L['tor']; D = L['dress']; c1, c2, c3 = L['c1'], L['c2'], L['c3']
    if D in ('saree', 'farm'): pallu_back(p, L) if D == 'saree' else None; saree(p, L, D == 'farm')
    elif D in ('churidar', 'kurti'):
        legs(p, L, c2 if D == 'churidar' or L.get('simple') else '#34508a', -10, 30 if D == 'churidar' else 34); feet(p, L, kind='sandal' if D == 'churidar' else 'shoe'); b = y1 * (.42 if D == 'churidar' else .62); p.poly([(-28 * k, y0 - 2), (28 * k, y0 - 2), (50 * k, y0 + 10), (42 * k, y0 + 70), (41 * k, y0 + 92), (56 * k, y1 + 16), (66 * k, b), (0, b + 7), (-66 * k, b), (-56 * k, y1 + 16), (-41 * k, y0 + 92), (-42 * k, y0 + 70), (-50 * k, y0 + 10)], c1); p.line([(-62 * k, b - 9), (0, b - 3), (62 * k, b - 9)], c3, 8); [p.el(x, y, 4, 4, c3, None) for x, y in ((-24, y0 + 74), (22, y0 + 88), (-30, y1 + 10), (6, y1 + 26), (36, y1 + 12), (-8, y1 - 18), (-40, y1 + 46), (44, y1 + 50), (2, y1 + 62)) if y < b - 16 and not L.get('simple')]; p.line([(-16, y0 + 2), (0, y0 + 26), (16, y0 + 2)], c3, 5)
        if D == 'churidar': [p.poly([(s * 26 * k, y0 - 4), (s * 46 * k, y0 + 6), (s * 45 * k, y0 + 90), (s * 53 * k, b - 22), (s * 31 * k, b - 20), (s * 27 * k, y0 + 90)], c2, INK, 4) for s in (-1, 1)]; [p.line([(s * 33 * k, b - 28), (s * 51 * k, b - 29)], c3, 7) for s in (-1, 1)]
    elif D in ('shirt', 'tee', 'kurta'):
        if D == 'kurta': legs(p, L, c2, -10, 32); feet(p, L); b = y1 * .5; p.poly([(-30 * k, y0 - 2), (30 * k, y0 - 2), (62 * k, y0 + 10), (54 * k, y0 + 90), (58 * k, y1 + 10), (62 * k, b), (0, b + 5), (-62 * k, b), (-58 * k, y1 + 10), (-54 * k, y0 + 90), (-62 * k, y0 + 10)], c1); p.line([(0, y0 + 14), (0, y0 + 74)], mul(c1, .7), 3, False); [p.el(0, y0 + 32 + 17 * j, 3.4, 3.4, c3, INK, 1.8) for j in range(3)]; p.line([(-22, y0), (0, y0 + 12), (22, y0)], mul(c1, .8), 7)
        else:
            legs(p, L, c2, -10, 38); feet(p, L, kind='shoe'); torso(p, L, c1, 8); hp = 52 * k
            if D == 'tee': p.poly([(-22, y0 - 3), (0, y0 + 30), (22, y0 - 3), (13, y0 - 6), (0, y0 + 14), (-13, y0 - 6)], c3, INK, 3.4, False)
            else: collar(p, y0, mul(c1, 1.12) if sum(rgb(c1)) < 640 else '#ffffff', .92); p.line([(0, y0 + 30), (0, y1 + 8)], mul(c1, .74), 3, False); [p.el(0, y0 + 46 + 24 * j, 2.8, 2.8, mul(c1, .55), None) for j in range(4)]
            p.poly([(15, y0 + 42), (38, y0 + 42), (38, y0 + 64), (26, y0 + 70), (15, y0 + 64)], mul(c1, .93), INK, 3, False)
            if L.get('belt', 1): p.poly([(-hp, y1 - 10), (hp, y1 - 10), (hp + 1, y1 + 7), (-hp - 1, y1 + 7)], '#4a2c18', INK, 3.6, False); p.poly([(-11, y1 - 12), (11, y1 - 12), (11, y1 + 9), (-11, y1 + 9)], '#f7c948', INK, 3.2, False)
            if L.get('stripe'): [p.line([(-44 * k, y0 + 74 + 20 * j), (44 * k, y0 + 74 + 20 * j)], L['stripe'], 7, False) for j in range(2)]
    elif D == 'jacket':      # open jacket over a tee with a badge letter
        legs(p, L, c2, -10, 38); feet(p, L, kind='shoe')
        for s in (-1, 1): o, up = stride(L, s); x = s * 24 * k + o * .5; p.poly([(x - 18, -30 + up), (x + 18, -30 + up), (x + 18, -14 + up), (x - 18, -14 + up)], mul(c2, 1.35), INK, 3.6, False); p.line([(x - 17, -5 + up), (x + 20, -5 + up)], '#ffffff', 5, False)
        torso(p, L, c3, 10); p.line([(-19, y0 + 1), (0, y0 + 15), (19, y0 + 1)], mul(c3, .78), 6)
        if L.get('letter'): (qx, qy), = p.P([(0, y0 + 58)]); p.el(0, y0 + 58, 25, 25, c1, INK, 3.6); p.d.text((qx, qy), L['letter'], font=fnt(int(31 * Z)), fill=(255, 255, 255), anchor='mm')
        for s in (-1, 1): p.poly([(s * 24 * k, y0 - 4), (s * 52 * k, y0 + 3), (s * 63 * k, y0 + 14), (s * 56 * k, y0 + L['tor'] * .55), (s * 57 * k, y1 + 14), (s * 33 * k, y1 + 18), (s * 32 * k, y0 + L['tor'] * .5)], c1); p.poly([(s * 18, y0 - 8), (s * 36, y0 - 2), (s * 45, y0 + 24), (s * 30, y0 + 34)], mul(c1, 1.25), INK, 3.6, False); p.line([(s * 34 * k, y1 + 7), (s * 56 * k, y1 + 4)], mul(c1, .72), 4, False)
        p.poly([(33 * k, y1 - 34), (54 * k, y1 - 38), (54 * k, y1 - 14), (33 * k, y1 - 10)], mul(c1, .86), INK, 3, False)
    elif D == 'veshti':
        feet(p, L); hw = 55 * k; o = L.get('step', 0) * 8; q = [(-46 * k, y1 - 14), (46 * k, y1 - 14), (hw, y1 + 16), (hw + 3 + o, y1 * .45), (hw + o, -12), (o, -7), (-hw + o, -12), (-hw - 3 + o, y1 * .45), (-hw, y1 + 16)]
        if L.get('bare'): torso(p, L, L['skin']); [p.line([(s * 8, y0 + 46), (s * 26, y0 + 50), (s * 34, y0 + 42)], mul(L['skin'], .78), 3) for s in (-1, 1)]
        p.poly(q, c2); p.line([(-6, y1 + 4), (4 + o, y1 * .5), (14 + o, -16)], mul(c2, .8), 4); p.line([(8, y1 + 4), (24 + o, y1 * .5), (34 + o, -16)], mul(c2, .84), 3); p.line([(-hw + o, -19), (o, -14), (hw + o, -19)], c3, 9); p.line([(14 + o, -20), (6 + o * .5, y1 * .5), (-2, y1 + 8)], c3, 5)
        if not L.get('bare'): torso(p, L, c1, 10); collar(p, y0, '#ffffff' if sum(rgb(c1)) > 600 else mul(c1, 1.12), .92); p.line([(0, y0 + 30), (0, y1 + 8)], mul(c1, .8), 3, False); p.poly([(15, y0 + 42), (38, y0 + 42), (38, y0 + 64), (26, y0 + 70), (15, y0 + 64)], mul(c1, .95), INK, 3, False)
        else: p.line([(-46 * k, y1 - 10), (0, y1 - 4), (46 * k, y1 - 10)], mul(c2, .85), 9)
    elif D == 'lungi':
        feet(p, L); hw = 54 * k; p.poly([(-46 * k, y1 - 12), (46 * k, y1 - 12), (hw, y1 + 16), (hw + 2, -34), (0, -28), (-hw - 2, -34), (-hw, y1 + 16)], c2); [p.line([(x * .9, y1 + 8), (x, -38)], mul(c2, .74), 5) for x in (-36, -12, 12, 36)]; [p.line([(-hw + 2, y), (hw - 2, y)], c3, 4, False) for y in (y1 + 40, y1 + 84, y1 + 118) if y < -44]; torso(p, L, c1, 10); collar(p, y0, mul(c1, 1.1), .9); p.line([(0, y0 + 30), (0, y1 + 8)], mul(c1, .74), 3, False)
    elif D == 'gown':        # little girl's frock, also a judge's robe
        [p.poly([(s * 19 - 10, y1), (s * 19 + 10, y1), (s * 19 + 9, -10), (s * 19 - 9, -10)], L['skin'], smooth=False) for s in (-1, 1)] if L.get('child') else None; feet(p, L, kind='shoe', dx=20 if L.get('child') else 24); b = y1 * (.42 if L.get('child') else .1); p.poly([(-26 * k, y0), (26 * k, y0), (42 * k, y0 + 12), (36 * k, y0 + 62), (62 * k, y1 + 24), (72 * k, b), (36 * k, b + 9), (0, b), (-36 * k, b + 9), (-72 * k, b), (-62 * k, y1 + 24), (-36 * k, y0 + 62), (-42 * k, y0 + 12)], c1); p.line([(-37 * k, y0 + 62), (0, y0 + 68), (37 * k, y0 + 62)], c3, 9); [p.el(x, y, 5, 5, c2, None) for x, y in ((-34, y1 + 14), (0, y1 + 4), (34, y1 + 14), (-18, y1 + 38), (20, y1 + 40))]
        if L.get('judge'): p.poly([(-8, y0 + 12), (8, y0 + 12), (15, y0 + 64), (3, y0 + 58), (0, y0 + 40), (-3, y0 + 58), (-15, y0 + 64)], '#ffffff', INK, 3, False)
    elif D == 'schoolboy':
        [p.poly([(s * 21 - 12, y1), (s * 21 + 12, y1), (s * 21 + 10, -10), (s * 21 - 10, -10)], L['skin'], smooth=False) for s in (-1, 1)]; [p.poly([(s * 21 - 11, -34), (s * 21 + 11, -34), (s * 21 + 10, -10), (s * 21 - 10, -10)], '#ffffff', smooth=False) for s in (-1, 1)]; feet(p, L, kind='shoe', dx=21); torso(p, L, c2, 4); b = y1 * .52; [p.poly([(min(0, s * 44), y1 - 10), (max(0, s * 44), y1 - 10), (max(s * 4, s * 46), b), (min(s * 4, s * 46), b)], c1, smooth=False) for s in (-1, 1)]; p.poly([(-42, y1 - 14), (42, y1 - 14), (42, y1), (-42, y1)], '#2a2118', INK, 3.4, False); collar(p, y0, '#ffffff', .8); p.poly([(-6, y0 + 22), (6, y0 + 22), (9, y0 + 66), (0, y0 + 76), (-9, y0 + 66)], c3, INK, 3, False)
    elif D == 'school':
        for s in (-1, 1): x = s * 20; p.poly([(x - 11, y1), (x + 11, y1), (x + 10, -10), (x - 10, -10)], L['skin'], smooth=False); p.poly([(x - 11, -46), (x + 11, -46), (x + 10, -10), (x - 10, -10)], '#ffffff', smooth=False)
        feet(p, L, kind='shoe', dx=21); torso(p, L, c2); b = y1 * .5; p.poly([(-40 * k, y1 - 20), (40 * k, y1 - 20), (58 * k, b), (-58 * k, b)], c1, smooth=False); [p.line([(x * .62, y1 - 16), (x, b - 4)], mul(c1, .72), 3, False) for x in (-34, -12, 12, 34)]; p.poly([(-24, y0 + 26), (24, y0 + 26), (30, y1 - 16), (-30, y1 - 16)], c1, smooth=False); [p.line([(s * 24, y0 + 30), (s * 27, y0 + 2)], c1, 10, False) for s in (-1, 1)]; collar(p, y0, '#ffffff', .8); p.poly([(-6, y0 + 22), (6, y0 + 22), (9, y0 + 62), (0, y0 + 72), (-9, y0 + 62)], c3, INK, 3, False)
    elif D == 'coat':
        legs(p, L, c2, -10, 32); feet(p, L, kind='shoe'); torso(p, L, c1); b = y1 * .55; [p.poly([(s * 14 * k, y0 + 4), (s * 32 * k, y0 - 3), (s * 53 * k, y0 + 10), (s * 47 * k, y0 + 80), (s * 60 * k, y1 + 10), (s * 64 * k, b), (s * 16 * k, b + 4), (s * 12 * k, y0 + 80)], '#ffffff') for s in (-1, 1)]; [p.poly([(s * 14, y0 + 2), (s * 34, y0 - 2), (s * 31, y0 + 34), (s * 15, y0 + 60)], '#eef3f8', INK, 3.4, False) for s in (-1, 1)]; p.poly([(24, y1 - 2), (48, y1 - 4), (50, y1 + 28), (25, y1 + 30)], '#f3f7fb', INK, 3, False); p.poly([(-48, y1 - 4), (-24, y1 - 2), (-25, y1 + 30), (-50, y1 + 28)], '#f3f7fb', INK, 3, False); p.line([(-20, y0 + 2), (-23, y0 + 44), (-2, y0 + 66), (16, y0 + 50), (20, y0 + 2)], '#2f3a4a', 6); p.line([(-2, y0 + 66), (0, y0 + 88)], '#2f3a4a', 6, False); p.el(0, y0 + 94, 10, 10, '#c8d2dc', INK, 3.4)
    elif D == 'police':
        legs(p, L, c2, -10, 36); feet(p, L, kind='shoe'); torso(p, L, c1); collar(p, y0, mul(c1, .9), .9); p.line([(0, y0 + 30), (0, y1 - 22)], mul(c1, .72), 3, False); hp = 50 * k; p.poly([(-hp, y1 - 24), (hp, y1 - 24), (hp + 2, y1 - 4), (-hp - 2, y1 - 4)], '#4a2c18', INK, 3.6, False); p.poly([(-13, y1 - 27), (13, y1 - 27), (13, y1 - 1), (-13, y1 - 1)], '#f7c948', INK, 3.4, False); [p.poly([(s * 14, y0 + 40), (s * 36, y0 + 40), (s * 36, y0 + 64), (s * 25, y0 + 70), (s * 14, y0 + 64)], mul(c1, .92), INK, 3, False) for s in (-1, 1)]; p.poly([(16, y0 + 27), (37, y0 + 27), (37, y0 + 36), (16, y0 + 36)], '#2a2118', INK, 2, False); [p.line([(s * 36 * k, y0 + 1), (s * 52 * k, y0 + 8)], '#a3202c', 9, False) for s in (-1, 1)]
    elif D == 'blazer':
        legs(p, L, c2, -10, 36); feet(p, L, kind='shoe'); torso(p, L, '#ffffff'); p.poly([(-7, y0 + 18), (7, y0 + 18), (11, y0 + 84), (0, y0 + 96), (-11, y0 + 84)], L['tie'], INK, 3, False) if L.get('tie') else None; [p.poly([(s * 12 * k, y0 + 58), (s * 26 * k, y0 - 3), (s * (52 if L['female'] else 64) * k, y0 + 10), (s * (43 if L['female'] else 58) * k, y0 + 78), (s * (57 if L['female'] else 60) * k, y1 + 22), (s * (10 if L['female'] else 3) * k, y1 + 30), (s * 2, y0 + (100 if L.get('tie') else 84))], c1) for s in (1, -1)]; [p.poly([(s * 24, y0 - 2), (s * 38, y0 + 30), (s * 26, y0 + 36), (s * 30, y0 + 44), (s * 4, y0 + 82), (s * 14, y0 + 40)], mul(c1, 1.22), INK, 3.4, False) for s in (-1, 1)]; [p.el(3, y0 + 96 + 20 * j, 4, 4, c3, INK, 2) for j in (0, 1)]


def props(p, L, pose, hs):
    y1, y0 = -L['leg'], -L['leg'] - L['tor']; g = L.get('prop')
    if L['dress'] == 'saree': pallu(p, L)
    if L['dress'] == 'farm': k = L['w']; pallu(p, L)
    if L.get('shoulder'): k = L['w']; c = L['shoulder']; p.poly([(-62 * k, y0 + 6), (-34 * k, y0 - 4), (-26 * k, y0 + 60), (-30 * k, y0 + 112), (-58 * k, y0 + 112), (-60 * k, y0 + 60)], c); p.line([(-57 * k, y0 + 102), (-31 * k, y0 + 102)], '#ffffff', 5, False)
    if L.get('shawl'): k = L['w']; [p.poly([(s * 22 * k, y0 - 5), (s * 54 * k, y0 + 8), (s * 56 * k, y0 + 60), (s * 55 * k, y1 + 34), (s * 28 * k, y1 + 36), (s * 27 * k, y0 + 60)], L['shawl'], INK, 4) for s in (-1, 1)]; [p.line([(s * 30 * k, y1 + 26), (s * 53 * k, y1 + 24)], L['c3'], 7, False) for s in (-1, 1)]
    if L.get('sash'):        # bright dupatta over one shoulder
        k = L['w']; c = L['sash']; b = y1 + 46
        p.poly([(-52 * k, y0 + 10), (-24 * k, y0 - 4), (-20 * k, y0 + 40), (-22 * k, y1 - 6), (-26 * k, b), (-56 * k, b + 4), (-52 * k, y1 - 10), (-54 * k, y0 + 54)], c, INK, 4)
        [p.line([(-(44 - 9 * j) * k, y0 + 20), (-(43 - 8 * j) * k, y1 - 10), (-(47 - 9 * j) * k, b - 20)], mul(c, .82), 2.6) for j in (0, 1)]; p.line([(-54 * k, b - 9), (-28 * k, b - 12)], L.get('sashb', '#ff7a3c'), 7, False)
    if L.get('letter') and L['dress'] == 'kurti': (qx, qy), = p.P([(12, y0 + 54)]); p.el(12, y0 + 54, 21, 21, L.get('badge', '#ffcf3f'), INK, 3.4); p.d.text((qx, qy), L['letter'], font=fnt(int(26 * Z)), fill=rgb('#1d3f7e'), anchor='mm')
    if g == 'bag': p.line([(-40, y0 + 4), (8, y0 + 70), (52, y1 + 2)], INK, 12); p.line([(-40, y0 + 4), (8, y0 + 70), (52, y1 + 2)], '#8a5a30', 6); p.poly([(30, y1 - 6), (92, y1 - 6), (96, y1 + 48), (27, y1 + 48)], '#a9713e', INK, 4.5, False); p.poly([(30, y1 - 6), (92, y1 - 6), (88, y1 + 18), (34, y1 + 18)], '#c98a4c', INK, 4, False); p.el(61, y1 + 18, 5, 5, '#f7c948', INK, 2.4)
    if g == 'pack': [p.line([(s * 26, y0 + 2), (s * 33, y0 + 34), (s * 30, y0 + 68)], '#e0701f', 10) for s in (-1, 1)]


def held(p, L, pose, hs):
    g = L.get('prop'); y1, y0 = -L['leg'], -L['leg'] - L['tor']
    if g == 'stick': x, y = hs[1]; p.line([(x + 6, y - 8), (x + 9, 0)], INK, 13, False); p.line([(x + 6, y - 8), (x + 9, 0)], '#8a5a30', 7, False); hand(p, x, y, L['skin'])
    if g == 'books': p.poly([(-34, y0 + 46), (32, y0 + 46), (32, y0 + 100), (-34, y0 + 100)], '#3f7fd0', INK, 4.5, False); p.poly([(-28, y0 + 52), (38, y0 + 52), (38, y0 + 106), (-28, y0 + 106)], '#d63a4a', INK, 4.5, False); p.line([(-18, y0 + 68), (28, y0 + 68)], '#ffe9c8', 5, False); [hand(p, x, y0 + 84, L['skin']) for x in (-30, 40)]
    if g == 'pad': p.poly([(-22, y0 + 40), (28, y0 + 34), (36, y0 + 98), (-14, y0 + 104)], '#a9713e', INK, 4.5, False); p.poly([(-16, y0 + 46), (24, y0 + 41), (31, y0 + 93), (-9, y0 + 98)], '#fffdf4', INK, 3, False); [p.line([(-8 + j, y0 + 58 + 11 * j), (22 + j, y0 + 54 + 11 * j)], '#9aa4b0', 3.4, False) for j in range(3)]; hand(p, 2, y0 + 100, L['skin'])
    if g == 'mic': x, y = hs[1]; p.line([(x, y - 2), (x - 4, y - 34)], INK, 13, False); p.line([(x, y - 2), (x - 4, y - 34)], '#3a4250', 7, False); p.el(x - 5, y - 42, 12, 13, '#5a6474'); hand(p, x, y, L['skin'])
    it = L.get('hold')
    if it:
        x, y = hs[1]
        if it == 'phone': p.poly([(x - 8, y - 24), (x + 8, y - 26), (x + 12, y + 14), (x - 4, y + 16)], '#23262e', INK, 4, False); hand(p, x + 4, y + 4, L['skin'])
        if it == 'money': p.poly([(x - 6, y - 26), (x + 46, y - 36), (x + 52, y - 10), (x, y)], '#8fd08a', INK, 4, False); p.el(x + 23, y - 18, 8, 8, '#dff5d8', INK, 2.4); hand(p, x, y - 4, L['skin'])
        if it == 'paper': bx = x + 8; p.poly([(bx - 50, y + 44), (bx + 50, y + 44), (bx + 50, 0), (bx - 50, 0)], '#3f7fd0', INK, 5, False); p.poly([(bx - 56, y + 34), (bx + 56, y + 34), (bx + 56, y + 50), (bx - 56, y + 50)], '#5f9ae4', INK, 4.5, False); p.poly([(x - 14, y - 6), (x + 22, y - 6), (x + 22, y + 36), (x - 14, y + 36)], '#ffffff', INK, 4, False); p.line([(x - 5, y + 14), (x + 2, y + 22), (x + 14, y + 6)], '#d63a4a', 4, False); hand(p, x, y - 6, L['skin'])
    if g == 'baby': p.poly([(-44, y0 + 56), (-20, y0 + 40), (30, y0 + 58), (52, y0 + 88), (24, y0 + 104), (-30, y0 + 92)], '#fff1c8'); p.line([(-10, y0 + 52), (20, y0 + 74), (40, y0 + 96)], '#e0b86a', 3.4); p.el(-30, y0 + 58, 22, 21, mul(L['skin'], 1.08)); p.line([(-40, y0 + 58), (-36, y0 + 61), (-33, y0 + 58)], INK, 3); p.line([(-27, y0 + 58), (-24, y0 + 61), (-20, y0 + 58)], INK, 3); p.line([(-34, y0 + 67), (-30, y0 + 70), (-26, y0 + 67)], '#b8394a', 3); [hand(p, *h, L['skin']) for h in hs]
    if g == 'kid_ball': x, y = hs[0]; p.el(x - 8, y + 16, 22, 22, '#e0701f'); p.line([(x - 28, y + 12), (x - 8, y + 18), (x + 12, y + 12)], INK, 3); hand(p, x, y, L['skin'])
    if L.get('extra'): L['extra'](p, L, hs)
    if g == 'pot': p.poly([(38, y1 - 22), (76, y1 - 34), (104, y1 - 10), (98, y1 + 34), (60, y1 + 42), (34, y1 + 16)], '#c8743a'); p.poly([(50, y1 - 34), (88, y1 - 40), (90, y1 - 30), (52, y1 - 22)], '#a9582a')


def seat_draw(p, L, kind):
    y = -L['leg']; k = L['w']
    if kind == 'wheelchair': p.poly([(-58 * k, y - 110), (58 * k, y - 110), (58 * k, y + 16), (-58 * k, y + 16)], '#3a4a66', INK, 5, False); [(p.el(s * 78 * k, -46, 15, 46, '#c8d2dc', INK, 6), p.line([(s * 78 * k, -86), (s * 78 * k, -8)], '#5a6474', 3, False), p.line([(s * 58 * k, y - 30), (s * 84 * k, y - 30)], INK, 12, False)) for s in (-1, 1)]
    else: c = '#a9713e'; p.poly([(-56 * k, y - 116), (56 * k, y - 116), (56 * k, y + 14), (-56 * k, y + 14)], c, INK, 5, False); [p.line([(x * k, y - 104), (x * k, y)], mul(c, .72), 5, False) for x in (-28, 0, 28)]; [p.line([(s * 54 * k, y + 10), (s * 56 * k, -2)], INK, 15, False) or p.line([(s * 54 * k, y + 10), (s * 56 * k, -4)], c, 8, False) for s in (-1, 1)]; p.poly([(-64 * k, y + 2), (64 * k, y + 2), (64 * k, y + 20), (-64 * k, y + 20)], mul(c, 1.12), INK, 4.5, False)


@lru_cache(900)
def person(look, pose='down', mouth=0, blink=0, face='normal', step=0, sit=None, dim=False, big=1):
    """step = -3..3 (walking), sit = None | 'chair' | 'wheelchair'"""
    L = dict(PEOPLE[look]); base = pose.split('>')[0]; end = pose.split('>')[1].split(':')[0] if '>' in pose else pose; L['step'] = step / 3
    if sit: L['leg'] = int(L['leg'] * .6); L['sitting'] = 1; L['step'] = 0
    if base == end and base in ITEM: L['hold'] = ITEM[base]
    if L.get('prop') in ('stick', 'mic', 'pad', 'books', 'baby') and end not in {'stick': ('stick', 'down', 'walkA', 'walkB'), 'mic': ('talkR',), 'pad': ('book', 'hold'), 'books': ('book', 'hold'), 'baby': ('hold',)}[L['prop']]: L['prop'] = None
    if L.get('prop') == 'stick': pose = 'stick'
    p = Pen()
    if sit: seat_draw(p, L, sit)
    hair_back(p, L); body(p, L); y0 = -L['leg'] - L['tor']; sw = (48 if L['female'] else 60) * L['w'] * (.82 if L.get('child') else 1); a = arms_of(pose); props(p, L, pose, None); order = [(0, -1), (1, 1)]
    if {base, end} & {'up', 'wave', 'think', 'phone', 'cry'}: head_(p, L, mouth, blink, face); hair_front(p, L); hs = [arm(p, L, s * sw * .92, y0 + 18, a[i], s) for i, s in order]
    else: hs = [arm(p, L, s * sw * .92, y0 + 18, a[i], s) for i, s in order]; head_(p, L, mouth, blink, face); hair_front(p, L)
    if pose in ('namaste', 'clapA'): x = (hs[0][0] + hs[1][0]) / 2; y = hs[0][1]; p.poly([(x - 15, y + 16), (x - 13, y - 12), (x - 3, y - 32), (x + 3, y - 32), (x + 13, y - 12), (x + 15, y + 16)], L['skin']); p.line([(x, y - 28), (x, y + 14)], mul(L['skin'], .7), 3, False)
    held(p, L, pose, hs); p.over(lambda l: l.poly([(14, y0 - 160), (120, y0 - 160), (130, 0), (30, 0), (22, y0)], (30, 12, 50, 13 if L.get('simple') else 26), None, smooth=False)); im = p.im.resize((PW * big, PH_ * big), Image.LANCZOS)
    if dim == 'shadow': A_ = im.getchannel('A'); g = Image.new('RGBA', im.size, (255, 214, 130, 255)); g.putalpha(A_); b = Image.new('RGBA', im.size, (20, 14, 26, 255)); b.putalpha(ImageChops.offset(A_, 3, 2)); g.alpha_composite(b); g.putalpha(A_); im = g
    elif dim: A_ = im.getchannel('A'); g = Image.blend(im.convert('LA').convert('RGBA'), Image.new('RGBA', im.size, (30, 28, 50, 255)), .35); g.putalpha(A_); im = g
    return im


def tall(look, sit=None): L = PEOPLE[look]; return L['leg'] * (.6 if sit else 1) + L['tor'] + 152 * L['head']


# ------------------------------------------------------------------ main leaders with face pictures (heads/<who>_<face>.png, made by cut_heads.py; private: never on GitHub)
HEADS = {}
def headface(who, size=1.0, x=0):
    """man('name', dress=.., headfn=headface('vijay'), head=1.03, style='none', hair='#3a2420', skin='#f2a56c')"""
    import os; from PIL import ImageDraw; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heads')
    def pic(f, w):
        if (who, f, w) not in HEADS:
            q = f'{D}/{who}_{f}.png'; q = q if os.path.exists(q) else f'{D}/{who}_normal.png'
            if not os.path.exists(q): raise FileNotFoundError(f'the face pictures of {who} are missing (engine/heads/{who}_normal.png). They are in the saved skill, not on GitHub: python3 tools/github_repo.py heads WORK_FOLDER. Not there either: ask him for the face sheet again')
            i = Image.open(q).convert('RGBA'); HEADS[(who, f, w)] = i.resize((w, int(i.height * w / i.width)), Image.LANCZOS)
        return HEADS[(who, f, w)]
    def draw(p, L, mouth, blink, face):
        y0 = -L['leg'] - L['tor']; f = {'sad': 'worried', 'crying': 'worried', 'laugh': 'happy'}.get(face, face); f = 'blink' if blink and f in ('normal', 'proud') else f; sk = L['skin']
        p.poly([(-23, y0 - 40), (23, y0 - 40), (22, y0 - 2), (15, y0 + 16), (0, y0 + 28), (-15, y0 + 16), (-22, y0 - 2)], sk, INK, 4, False)      # narrow neck, shadow under the chin, collar in front
        p.over(lambda l: l.poly([(-21, y0 - 34), (21, y0 - 34), (20, y0 - 6), (0, y0 + 3), (-20, y0 - 6)], (150, 62, 20, 120), None))
        for q in (-1, 1): p.poly([(q * 25, y0 - 11), (q * 20, y0 - 6), (q * 3, y0 + 27), (q * 19, y0 + 39), (q * 37, y0 + 7)], L.get('collar', '#ffffff'), INK, 3.6, False)
        w = int(160 * size * L['head'] * Z); im = pic(f, w); p.im.alpha_composite(im, (int((x + PX) * Z - w // 2), int((y0 - 10 + PY) * Z) - im.height)); p.d = ImageDraw.Draw(p.im)
    return draw


# ------------------------------------------------------------------ women
folk('grandmother', skin='#c08a62', hair='#dcdde2', style='bun', dress='saree', c1='#f3ead2', c2='#8a5a78', c3='#a3323e', leg=150, tor=126, w=1.06, old=1, glasses='#5a4632', bindi=1, ear='#f7c948', chain='#f7c948', bangles=['#d9a72e'], prop='stick', stick=1)
folk('mother', skin='#c98a5c', style='plait', jasmine=1, dress='saree', c1='#1f7a6d', c2='#e0702e', c3='#f7c948', dots=1, w=1.08, bindi=1, ear='#f7c948', jimiki=1, stud=1, chain='#f7c948', bangles=['#d63a4a', '#f7c948', '#d63a4a'])
folk('youngwoman', skin='#d79a6b', style='open', front='side', dress='churidar', c1='#d6336c', c2='#5f3dc4', c3='#ffd45e', sc='#d6336c', leg=182, w=.95, bindi=1, ear='#ffd45e', jimiki=1, bangles=['#ffd45e'])
folk('collegegirl', skin='#b9784c', style='pony', front='side', ribbon='#f7a823', dress='kurti', c1='#2f9ed0', c2='#34508a', c3='#fff1c8', sc='#2f9ed0', leg=180, w=.94, shoe='#f3f3f3', ear='#ffffff', watch=1, prop='bag')
folk('schoolgirl', skin='#c08052', style='two', ribbon='#d63a4a', len=4, dress='school', c1='#24408a', c2='#ffffff', c3='#d63a4a', sc='#ffffff', trim='#24408a', leg=112, tor=100, head=.94, child=1, bindi=1, prop='pack')
folk('womanfarmer', skin='#8f5936', style='towel', towel='#f0a52e', dress='farm', c1='#c2453a', c2='#3f7f4a', c3='#f7d774', w=1.0, bindi=1, stud=1, ear='#f7c948', chain='#2b2b2b', bangles=['#3fa45f', '#f7c948'], prop='pot')
folk('ladydoctor', skin='#d79a6b', style='lowbun', front='side', dress='coat', c1='#1f9a95', c2='#2b3a5a', c3='#c8d2dc', sleeve='long', sc='#ffffff', glasses='#7a2a4a', bindi=1, ear='#ffffff', prop='pad')
folk('policewoman', skin='#a86a42', style='lowbun', dress='police', c1='#c2a064', c2='#a88850', c3='#c2a064', sc='#c2a064', trim='#a3202c', capc='#b8955a', leg=182, bindi=1, ear='#f7c948', watch=1)
folk('newsreader', skin='#d79a6b', style='bob', front='side', dress='blazer', c1='#b0243a', c2='#23283a', c3='#f7c948', sleeve='long', sc='#b0243a', ear='#f7c948', prop='mic', leg=180, w=.97)
folk('ladyleader', skin='#c98a5c', style='bun', hair='#3a322e', dress='saree', c1='#e9e1f2', c2='#6a4a9a', c3='#6a4a9a', shawl='#d8c8ee', w=1.1, glasses=1, bindi=1, ear='#f7c948', chain='#f7c948', bangles=['#f7c948'])
folk('aunty', skin='#b0744a', style='bun', jasmine=1, dress='saree', c1='#7a2f8a', c2='#f0b52e', c3='#f7d774', dots=1, w=1.24, leg=166, bindi=1, ear='#f7c948', jimiki=1, chain='#f7c948', bangles=['#f7c948', '#3fa45f'])
folk('teacher', skin='#a86a42', style='plait', dress='saree', c1='#2f5fa8', c2='#f3ead2', c3='#ff9f5a', w=1.0, glasses=1, bindi=1, ear='#f7c948', chain='#f7c948', watch=1, prop='books')

folk('babymother', skin='#c98a5c', style='plait', dress='saree', c1='#e0607a', c2='#3f7f8a', c3='#ffe08a', bindi=1, ear='#f7c948', chain='#f7c948', bangles=['#f7c948'], prop='baby')
folk('littlegirl', skin='#d79a6b', style='two', front='bang', len=2, ribbon='#f7c948', dress='gown', c1='#e0509a', c2='#ffe08a', c3='#ffffff', sc='#e0509a', trim='#ffffff', leg=92, tor=88, head=.9, child=1, bindi=1, shoe='#d63a4a')

# ------------------------------------------------------------------ men and boys
def man(name, **kw): folk(name, **{**dict(female=0, style='short', dress='shirt', c1='#3f6fb5', c2='#25304a', c3='#f7c948', leg=186, tor=146), 'sc': kw.get('c1', '#3f6fb5'), 'trim': mul_hex(kw.get('c1', '#3f6fb5'), .78), **kw})
def mul_hex(c, k): return '#%02x%02x%02x' % mul(c, k)


man('grandfather', skin='#b87c52', hair='#e4e5ea', style='bald', dress='veshti', c1='#f7f3e6', c2='#fbf8ee', c3='#3f7f4a', stache='#e4e5ea', glasses='#5a4632', old=1, leg=160, tor=134, shawl=None, prop='stick')
man('father', skin='#b0744a', style='short', dress='shirt', c1='#7fae8a', c2='#4a3a2e', stache=1, w=1.08, watch=1)
man('youngman', skin='#c98a5c', style='short', dress='shirt', c1='#e0563f', c2='#2f3f66', shoe='#f3f3f3', w=.95)
man('collegeboy', skin='#a86a42', style='curly', dress='tee', c1='#f0a52e', c2='#3a5a94', c3='#ffffff', stripe='#ffffff', belt=0, shoe='#f3f3f3', w=.92, prop='pack')
man('schoolboy', skin='#c08052', style='crop', dress='schoolboy', c1='#24408a', c2='#ffffff', c3='#d63a4a', sc='#ffffff', trim='#24408a', leg=112, tor=102, head=.94, child=1, prop='pack')
man('littleboy', skin='#b9784c', style='curly', dress='tee', c1='#3fa45f', c2='#3a5a94', c3='#ffe08a', belt=0, leg=92, tor=90, head=.9, child=1, shoe='#d63a4a', prop='kid_ball')
man('farmer', skin='#8a5231', style='short', dress='veshti', c1='#e9dfc4', c2='#efe6cc', c3='#4f9a5f', stache=1, towelhead='#4f9a5f')
man('oldfarmer', skin='#7f4a2b', hair='#cfd0d6', style='crop', dress='veshti', bare=1, c1='#7f4a2b', c2='#f3ecd8', c3='#a3323e', sc='#7f4a2b', trim='#7f4a2b', stache='#cfd0d6', old=1, leg=172, tor=138, w=.92, shoulder='#d9603f')
man('doctor', skin='#c98a5c', style='short', dress='coat', c1='#6fb5e0', c2='#2b3a5a', sleeve='long', sc='#ffffff', glasses=1, prop='pad')
man('policeman', skin='#a86a42', style='short', dress='police', c1='#c2a064', c2='#a88850', capc='#b8955a', stache=1, trim='#a3202c', w=1.06)
man('shopkeeper', skin='#b87c52', style='bald', dress='lungi', c1='#cfe3f2', c2='#3f6fb5', c3='#ffffff', stache=1, w=1.28, leg=170)
man('autodriver', skin='#9a603a', style='short', dress='shirt', c1='#c9a24e', c2='#8d7440', stache=1, beard=1)
man('businessman', skin='#d79a6b', style='short', dress='blazer', c1='#2b3a66', c2='#232a40', sleeve='long', sc='#2b3a66', tie='#c8303c', watch=1, w=1.04)
man('newsman', skin='#c98a5c', style='short', dress='blazer', c1='#4a4f5e', c2='#2a2d38', sleeve='long', sc='#4a4f5e', tie='#2f8fd0', prop='mic')
man('worker', skin='#a86a42', style='crop', dress='shirt', c1='#e0873a', c2='#3a4560', helmet='#f7c948', stripe='#fff3b0')
man('leader1', skin='#a86a42', style='short', dress='veshti', c1='#fbfaf4', c2='#fbf8ee', c3='#d9a72e', stache=1, glasses=1, shawl='#e8d9a8')
man('leader2', skin='#8f5936', style='bald', dress='veshti', c1='#fbfaf4', c2='#fbf8ee', c3='#b0243a', stache=1, w=1.18)
man('leader3', skin='#c98a5c', hair='#d8d8dc', style='short', dress='veshti', c1='#fbfaf4', c2='#fbf8ee', c3='#3f7f4a', shawl='#c9502f', glasses=1, old=1)
man('minister', skin='#b87c52', hair='#5a5a62', style='short', dress='kurta', c1='#f3ecd8', c2='#fbf8ee', c3='#8a5a30', beard='#8a8a92', stache='#8a8a92', w=1.1)
man('judge', skin='#c98a5c', hair='#cfd0d6', style='short', dress='gown', c1='#23232b', c2='#23232b', c3='#23232b', sleeve='long', sc='#23232b', judge=1, glasses=1, old=1)
man('actor', skin='#d79a6b', style='short', dress='shirt', c1='#fbfaf4', c2='#2a2f45', watch=1, beard='#3a2a22')
man('student', skin='#b97a4e', style='short', dress='shirt', c1='#7fb2e6', c2='#33456e', w=.92, prop='books')
man('boy', skin='#d2925f', hair='#33201a', style='quiff', dress='jacket', c1='#2f6fd0', c2='#2b2f45', c3='#ffcf3f', sleeve='short', sc='#2f6fd0', trim='#ffcf3f', shoe='#ff7a3c', watch=1, leg=126, tor=114, head=1.22, w=.97, eyes=1.16)
_s = dict(simple=1, skin='#d9a072', hair='#2a1a14', style='open', front='side', lip='#7a3b34', bindi=1, ear='#f7c948', sleeve='long', leg=160, tor=126, head=1.12, w=.92, eyes=1.18)
folk('girl', **{**_s, 'head': 1.22, 'leg': 138, 'tor': 116, 'eyes': 1.26}, dress='kurti', c1='#2f6fd0', c2='#25304a', c3='#ffcf3f', sc='#2f6fd0', shoe='#ff7a3c', sash='#ffcf3f', clip='#ff7a3c')
HOSTS = ('girl', 'boy')
PEOPLE['host'] = PEOPLE['girl']
# names used by older scenes
for _o, _n in {'vijay': 'actor', 'officer': 'policeman', 'woman1': 'mother', 'woman2': 'aunty', 'sivaji': 'father', 'vk': 'farmer', 'kamal': 'youngman', 'sarath': 'leader2', 'rajini': 'leader3'}.items(): PEOPLE[_o] = PEOPLE[_n]
ALIAS = {'host', 'vijay', 'officer', 'woman1', 'woman2', 'sivaji', 'vk', 'kamal', 'sarath', 'rajini'}


def cast(name, **kw):
    """old name for a new man; use folk() for women"""
    (folk if kw.get('female') else man)(name, **kw)


def char(fr, look, cx, ground, t, pose='down', speak=False, flip=False, scale=1.0, alpha=1.0, dim=False, phase=0.0, bob=1.0, face='normal', walk=False, sit=None):
    if look not in PEOPLE: raise ValueError(f'person {look!r} does not exist yet. Make it in scenes.py with man({look!r}, ...) or folk({look!r}, ...)')
    lv = mouth_lv(t) if speak else 0
    if lv and face == 'shocked': lv = 10 + mouth_fine(t)
    blink = 1 if ((t + phase) % 3.6) < .12 else 0; b = math.sin(t * 5 + phase * 3) * (1.2 + (1.6 if lv else 0)) * bob; step = 0
    if sit and pose in ('down', 'talk', 'talkR'): pose = 'lap' if not speak else pose
    if walk: w = math.sin(t * 9 + phase); step = int(round(w * 3)); pose = f'walkA>walkB:{int(round((w + 1) * 3))}'; b = -abs(math.cos(t * 9 + phase)) * 7
    elif pose == 'clap': pose = f'clapA>clapB:{int(round((math.sin(t * 16 + phase) + 1) * 3))}'
    elif isinstance(pose, tuple): pose = f'{pose[0]}>{pose[1]}:{int(round(pose[2] * 6))}'
    if pose.endswith(':0'): pose = pose.split('>')[0]
    elif pose.endswith(':6'): pose = pose.split('>')[1][:-2]
    big = 2 if scale > 1.45 else 1; spr = person(look, pose, lv, blink, face, step, sit, dim, big)
    if flip: spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    if scale != big: spr = spr.resize((int(PW * scale), int(PH_ * scale)), Image.BILINEAR)
    if alpha < .99: spr = spr.copy(); spr.putalpha(spr.getchannel('A').point(lambda v: int(v * alpha)))
    sh = shadow_img(int(150 * scale)); fr.paste(sh, (int(cx - sh.width / 2), int(ground - sh.height / 2 + 4)), sh); fr.paste(spr, (int(cx - spr.width / 2), int(ground - PY * scale + b)), spr)
    import vid_core as VC
    if VC.REC is not None and alpha > .5: h_ = tall(look, sit) * scale; q_ = PEOPLE[look]['head'] * scale; VC.FACES.append((cx - 52 * q_, ground - h_ + 48 * q_, cx + 52 * q_, ground - h_ + 146 * q_, look))
    if VC.REC is not None and alpha > .9: h = tall(look, sit) * scale; w = (96 if not PEOPLE[look].get('child') else 78) * scale; e = pose.split('>')[-1].split(':')[0]; r = {'point': 60, 'give': 100, 'vote': 90, 'wave': 34}.get(e, 0) * scale; VC.REC.append((cx - w - (r if flip else 0), ground - h, cx + w + (0 if flip else r), min(ground, 1040), 'char'))
