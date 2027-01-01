"""Where things stand: picture styles (card duo tv paper round full), mirrored scenes (side='R'), host shots and entries, news desk."""
import math, os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from vid_core import *
import vid_core as VC
from vid_info import R, el, ln, S, ez

STYLES = {'card': (1570, 520), 'duo': (985, 480), 'tv': (1340, 500), 'paper': (1420, 550), 'round': (1430, 468), 'full': (960, 540)}
SHOTS = {'normal': {}, 'close': {'scale': 2.15, 'feet': 1185}, 'small': {'scale': .84}}


def tile(name): return Image.open(os.path.join(os.environ.get('VID_TILES', 'tiles2'), f'{name}.png')).convert('RGB')
def crop(im, w, h, cy=.32): return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(.5, cy))


@lru_cache(60)
def pic(name, style):
    im = tile(name)
    if style == 'card':
        mw, mh = (560, 420) if im.width > im.height else (480, 650); k = min(mw / im.width, mh / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        o = Image.new('RGBA', (im.width + 24, im.height + 24), (255, 255, 255, 255)); o.paste(im, (12, 12)); return o
    if style == 'duo': im = crop(im, 410, 560); o = Image.new('RGBA', (434, 584), (255, 255, 255, 255)); o.paste(im, (12, 12)); return o
    if style == 'round':
        n = 540; o = crop(im, n, n, .2).convert('RGBA'); m = Image.new('L', (n * 2, n * 2), 0); ImageDraw.Draw(m).ellipse((8, 8, n * 2 - 9, n * 2 - 9), fill=255); o.putalpha(m.resize((n, n), Image.LANCZOS)); g = Image.new('RGBA', (n * 2, n * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        d.ellipse((6, 6, n * 2 - 7, n * 2 - 7), outline=rgb('#ffcf33'), width=44); d.ellipse((4, 4, n * 2 - 5, n * 2 - 5), outline=rgb(INK) if isinstance(INK, str) else INK, width=10); d.ellipse((46, 46, n * 2 - 47, n * 2 - 47), outline=rgb(INK) if isinstance(INK, str) else INK, width=8); o.alpha_composite(g.resize((n, n), Image.LANCZOS)); return o
    if style == 'tv':
        o = Image.new('RGBA', (800 * S, 640 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(o); ln(d, [(400, 84), (290, 10)], INK, 9); ln(d, [(400, 84), (510, 10)], INK, 9); el(d, 290, 12, 9, '#d8404c', INK, 3); el(d, 510, 12, 9, '#d8404c', INK, 3)
        R(d, 180, 590, 230, 634, '#4a3326', INK, 5, 6); R(d, 570, 590, 620, 634, '#4a3326', INK, 5, 6); R(d, 6, 80, 794, 602, '#8a5a34', INK, 7, 40); R(d, 34, 106, 676, 576, '#2a2a33', INK, 5, 30)
        for y, c in ((190, '#f7c948'), (280, '#e8e0d0')): el(d, 734, y, 32, c, INK, 5); ln(d, [(734, y - 24), (734, y - 4)], INK, 6)
        for i in range(6): ln(d, [(706, 380 + i * 26), (762, 380 + i * 26)], '#5a3820', 7)
        o = o.resize((800, 640), Image.LANCZOS); m = Image.new('L', (606 * 2, 434 * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 1211, 867), 44, fill=255); o.paste(crop(im, 606, 434), (52, 124), m.resize((606, 434), Image.LANCZOS)); return o
    if style == 'paper':
        o = Image.new('RGBA', (640 * S, 780 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(o); R(d, 4, 4, 636, 776, '#f4ecd6', INK, 5, 6); R(d, 34, 34, 606, 50, '#4a4238', None, 0, 2); R(d, 34, 60, 606, 65, '#4a4238', None, 0, 1)
        for c in range(2):
            for i in range(8): x = 34 + c * 296; R(d, x, 566 + i * 25, x + (276 if i < 7 else 160), 576 + i * 25, '#b9ae96', None, 0, 3)
        R(d, 30, 82, 610, 540, INK, None, 0, 3); o = o.resize((640, 780), Image.LANCZOS); o.paste(crop(im, 572, 450), (34, 86)); return o
    raise ValueError(f'unknown picture style {style!r}: use {" ".join(STYLES)}')


@lru_cache(60)
def shade(name, style):
    a = pic(name, style).getchannel('A'); g = Image.new('L', (a.width + 90, a.height + 90), 0); g.paste(a.point(lambda v: v * 140 // 255), (45, 58)); o = Image.new('RGBA', g.size, (0, 0, 0, 0)); o.putalpha(g.filter(ImageFilter.GaussianBlur(12))); return o


def size(name, style): return (1920, 1080) if style == 'full' else pic(name, style).size


@lru_cache(8)
def wide(name):
    im = tile(name)
    if im.width > im.height * 1.3: return crop(im, 2016, 1134, .45), None
    b = crop(im, 480, 270).filter(ImageFilter.GaussianBlur(9)).resize((2016, 1134), Image.BILINEAR); b = Image.blend(b, Image.new('RGB', b.size, (12, 8, 20)), .35); k = 800 / im.height; im = im.resize((round(im.width * k), 800), Image.LANCZOS); o = Image.new('RGB', (im.width + 24, 824), 'white'); o.paste(im, (12, 12)); return b, o


def full(fr, t, name, a, b):
    """whole screen, slow camera"""
    al = clamp((t - a) / .35) * (1 if t < b else max(0, 1 - (t - b) / .3))
    if al <= .01: return
    p = clamp((t - a) / max(b - a, 1)); im, c = wide(name); m = sum(map(ord, name)) % 3; z = (1 + .05 * p) if m != 1 else (1.05 - .05 * p); w, h = 2016 / z / 1.0, 1134 / z / 1.0; w, h = min(w, 2016), min(h, 1134); x = (2016 - w) * (p if m == 2 else .5); y = (1134 - h) * .5
    f = im.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))
    if c: f.paste(c, (W // 2 - c.width // 2, 130))
    if al >= 1: fr.paste(f, (0, 0))
    else: fr.paste(Image.blend(fr.convert('RGB'), f, al), (0, 0))
    if VC.REC is not None and al > .9: VC.REC.append((0, 0, W, H, 'full'))


def picture(fr, t, name, a, b, style, pos):
    if t < a or t > b + .3: return
    if style == 'full': return full(fr, t, name, a, b)
    base = pic(name, style); k = 1 - (1 - clamp((t - a) / .5)) ** 3; al = clamp((t - a) / .22) * (max(0, 1 - (t - b) / .3) if t > b else 1)
    if al <= .01: return
    p = clamp((t - a) / max(b - a, 1.0)); mode = (sum(map(ord, name)) + int(a)) % 4; lt = t - a
    sc, ax, ay = [(.985 + .05 * p, 9, 7), (1.03 - .04 * p, 8, 9), (.99 + .03 * p, 14, 5), (1.03 - .04 * p, 6, 14)][mode]; ang = 1.1 * math.sin(lt * .55 + mode % 2); dx, dy = ax * math.sin(lt * .9), ay * math.sin(lt * .7 + 1); r = 1 - k
    if style == 'card': dx += (1 if pos[0] > 960 else -1) * 200 * r
    elif style == 'duo': dy += (260 if pos[0] < 1230 and pos[0] > 690 or pos[0] < 500 else -260) * r; ang += 2 if pos[1] < 490 else -2
    elif style == 'tv': dy += 320 * r; sc = 1; dx = dy if False else dx * .3
    elif style == 'paper': ang += -3 + 40 * r; sc *= 1 - .5 * r
    elif style == 'round': sc *= max(.05, 1 + 2.2 * (clamp(lt / .5) - 1) ** 3 + 1.2 * (clamp(lt / .5) - 1) ** 2); ang = 0
    w, h = max(1, int(base.width * sc)), max(1, int(base.height * sc)); s0 = shade(name, style); fc = base.resize((w, h), Image.BILINEAR); sh = s0.resize((max(1, int(s0.width * sc)), max(1, int(s0.height * sc))), Image.BILINEAR)
    if abs(ang) > .05: fc = fc.rotate(ang, resample=Image.BICUBIC, expand=True); sh = sh.rotate(ang, resample=Image.BICUBIC, expand=True)
    if al < .99: fc.putalpha(fc.getchannel('A').point(lambda v: int(v * al))); sh.putalpha(sh.getchannel('A').point(lambda v: int(v * al)))
    cx, cy = int(pos[0] + dx), int(pos[1] + dy); fr.paste(sh, (cx - sh.width // 2, cy - sh.height // 2), sh); fr.paste(fc, (cx - fc.width // 2, cy - fc.height // 2), fc)
    if VC.REC is not None and al > .9 and k >= 1: VC.REC.append((cx - w / 2 + 6, cy - h / 2 + 6, cx + w / 2 - 6, cy + h / 2 - 6, 'img'))


# ---------------------------------------------------------------- the other side of the screen
POS = {'mark': 1, 'p': 2, 'pl': 2, 'lb': 2, 'big': 2, 'word': 2, 'say': 2, 'old': 2, 'ic': 2, 'bd': 3, 'info': 3, 'env': 1, 'fort': 3, 'flag': 2, 'flagup': 2, 'flagpair': 2, 'flagrow': 2, 'glass': 1, 'glow': 1, 'spark': 1, 'mystery': 2}
STICK = {'stamp': 2, 'ring': 1, 'flagpin': 2}      # these lie on a chart: they keep their distance to the chart


def mirror(sp):
    """host to the right, content to the left. The content keeps its own left-to-right order (before / after, 1 2 3), text and charts are never turned"""
    if sp.get('back') or sp.get('light') or sp.get('cam') not in (None, 'slow'): raise ValueError(f"scene {sp['p']}: side='R' does not work together with back, light or cam: write the places by hand (host x 1490 = right)")
    flip = bool(sp.get('zone')); xs = []; far = lambda x: x < 0 or x > W
    for q in sp['items']:
        k = q[0]
        if k in POS or k in STICK: xs.append(q[{**POS, **STICK}[k]][0])
        elif k == 'img' and q[4] != 'full': xs.append(q[5][0])
        elif k == 'write': xs += [o[2][0] for o in q[1]]
    xs += [c[1] for c in sp['chars'] if c[0] != 'host']; d = W - min(xs) - max(xs) if xs else 0; f = (lambda x: W - x) if flip else (lambda x: x + d); fl = lambda q: (f(q[0]), q[1]); ch = []
    for c in sp['chars']:
        c = list(c); ex = dict(c[5]) if len(c) > 5 else {}; g = (lambda x: W - x) if c[0] == 'host' else (lambda x: W - x if far(x) else f(x)); c[1] = g(c[1])
        for n in ('slide', 'move'):
            if n in ex: ex[n] = (g(ex[n][0]),) + tuple(ex[n][1:])
        ex['flip'] = not ex.get('flip', False); ch.append(tuple(c[:5] + [None] * (5 - len(c)) + [ex]))
    sp['chars'] = ch; new = []
    inf = [q[3] for q in sp['items'] if q[0] == 'info']
    for q in sp['items']:
        q = list(q); k = q[0]
        if k in STICK and flip and inf: j = STICK[k]; near = min(inf, key=lambda u: abs(u[0] - q[j][0]) + abs(u[1] - q[j][1])); q[j] = (q[j][0] + W - 2 * near[0], q[j][1])
        elif k in POS or k in STICK: j = {**POS, **STICK}[k]; q[j] = fl(q[j])
        elif k == 'img' and q[4] != 'full': q[5] = fl(q[5])
        elif k == 'write': q[1] = [tuple([o[0], fl(o[1]) if o[0] in ('line', 'arrow') else o[1], fl(o[2])] + list(o[3:])) for o in q[1]]
        if k == 'flag' and len(q) > 7 and q[7]: q[7] = (f(q[7][0]), q[7][1])
        new.append(tuple(q))
    sp['items'] = new
    for z in ('zone', 'wide'):
        if sp.get(z): sp[z] = (W - sp[z][1], W - sp[z][0])


@lru_cache(None)
def desk_img(label):
    im = Image.new('RGBA', (620 * S, 300 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R(d, 40, 60, 580, 290, '#1d4fa3', INK, 6, 14); R(d, 64, 110, 556, 262, '#2f6fd0', INK, 4, 10); R(d, 10, 24, 610, 70, '#ffc931', INK, 6, 14)
    if label: txt(d, (310, 184), label, 66, (255, 255, 255), 'mm', 450, S)
    return im.resize((620, 300), Image.LANCZOS)


def enter(how, t, t0, x, feet):
    """walk = from the nearer edge, up = pops up from below, peek = looks in from the edge first. returns x, feet, walking"""
    u = t - t0; side = -1 if x < W / 2 else 1; out = W / 2 + side * (W / 2 + 230)
    if how == 'walk': p = clamp(u / 1.0); return out + (x - out) * (1 - (1 - p) ** 2), feet, p < .85
    if how == 'up': p = clamp(u / .55); return x, feet + 760 * max(0, 1 - ease_back(p)) - (14 if p < 1 else 0), False
    if how == 'peek':
        e = W / 2 + side * (W / 2 - 20)
        if u < 1.1: return out + (e - out) * ez(u / .3), feet, False
        p = clamp((u - 1.1) / .7); return e + (x - e) * (1 - (1 - p) ** 2), feet, p < .85
    raise ValueError(f'enter must be walk, up or peek, not {how!r}')
