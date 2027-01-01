"""Story look, added on top of the old engine (nothing old is replaced). Used by vid_main.py:
  items   ('pl', 'text *key word*', (x,y), size, in, out)   white on a dark box, *word* in yellow
          ('lb', 'text', (x,y), size, in, out)              dark on a cream box: names, dates, places
          ('big', 'text', (x,y), size, in, out[, 'yellow'])         one of the 3 to 5 biggest moments of a video: white on red, or dark on yellow
          ('word', 'text', (x,y), size, in, out)            white on a blue box: one strong or sad line (had no box before 2027-01-01: hard to read)
          ('say', 'text', (x,y), size, in, out[, 'l'|'r'])  speech bubble, l or r = the tail is on that side, above the speaker's head
          ('old', 'text', (x,y), size, in, out)             torn paper strip: an old story, news of the past
          ('grow', 'icon', (x0,y0), (x1,y1), s0, s1, from, to)   a thing that comes nearer (s0 = s1: it drives in and stops), use it in back=[...]
  Sc(..., cam=..., soft=6, back=[...], crowd=830, light=[...])
  LD('seeman', 430)   a leader, big (half body). LD('seeman', 430, shot='full') = whole body, bigger than normal"""
import math, random
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from vid_core import *
import vid_core as VC
SAFE = 864          # nothing to read below this line: the time line and the subtitles of YouTube are there (bottom 20%)
MIN_LIGHT = 100     # a background that is darker than this on average is lifted a little
KINDS = ('pl', 'lb', 'big', 'word', 'say', 'old', 'grow')
SLOW = 1.035        # cam='slow': the whole picture comes this much nearer during the scene, people feel it but do not notice it
BOX = {'pl': ((27, 18, 54), (255, 255, 255), (255, 255, 255), (255, 214, 64)), 'lb': ((255, 248, 228), (42, 26, 22), (42, 26, 22), (42, 26, 22)), 'red': ((200, 32, 44), (255, 255, 255), (255, 255, 255), (255, 226, 90)), 'yellow': ((255, 205, 40), (42, 26, 22), (42, 26, 22), (176, 20, 30)),
       'word': ((24, 74, 158), (255, 255, 255), (255, 255, 255), (255, 214, 64)), 'say': ((255, 255, 255), (42, 26, 22), (42, 26, 22), (200, 32, 44)), 'old': ((236, 217, 174), (120, 88, 52), (62, 40, 24), (160, 30, 30))}      # box, line, text, *key word*
SHOT = {'half': {'scale': 2.0, 'feet': 1230}, 'full': {'scale': 1.5, 'feet': 985}, 'mid': {'scale': 1.3, 'feet': 965}, 'same': {'scale': 1.16, 'feet': 945}}      # same = exactly the size of the host
VC.FACES = []; VC.READ = []


def smooth(k): k = clamp(k); return k * k * (3 - 2 * k)


@lru_cache(300)
def plate(text, px, kind='pl', part='all', tail='l'):
    """part = all | base (without the *key words*) | key (only them): the key word pops in a moment later"""
    S = 2; F = fnt(px * S); L = [[(q, j % 2) for j, q in enumerate(l.split('*')) if q] for l in text.split('\n')]; ws = [sum(F.getlength(q) for q, _ in l) for l in L]; lh = int(px * 1.36 * S)
    w = int(max(ws)) + int(px * 1.15) * S; h = lh * len(L) + int(px * .42) * S; m = 24 * S; r = int(px * .38) * S; box = (m, m, m + w, m + h); foot = 46 * S if kind == 'say' else 0
    im = Image.new('RGBA', (w + 2 * m, h + 2 * m + foot), (0, 0, 0, 0)); bg, line, ink, key = BOX[kind]; shape = None
    if kind == 'say': x = m + w * (.24 if tail == 'l' else .76); k = -1 if tail == 'l' else 1; tip = [(x - 26 * S, m + h - 8), (x + 26 * S, m + h - 8), (x + k * 30 * S, m + h + 40 * S)]
    if kind == 'old':
        rn = random.Random(text); n = max(8, w // 46); top = [(m + w * a / n, m + rn.randrange(0, 9 * S)) for a in range(n + 1)]; bot = [(m + w * a / n, m + h - rn.randrange(0, 9 * S)) for a in range(n, -1, -1)]; shape = top + bot
    def body(d, fill, out, wd, dy=0):
        if shape: d.polygon([(x, y + dy) for x, y in shape], fill=fill); out and d.line([(x, y + dy) for x, y in shape + shape[:2]], fill=out, width=wd, joint='curve'); return
        d.rounded_rectangle((box[0], box[1] + dy, box[2], box[3] + dy), r * (2 if kind == 'say' else 1), fill=fill, outline=out, width=wd)
        if foot: d.polygon([(x, y + dy) for x, y in tip], fill=fill); out and d.line([tip[0], tip[2], tip[1]], fill=out, width=wd, joint='curve'); d.rectangle((tip[0][0] + wd / 2, m + h + dy - 14, tip[1][0] - wd / 2, m + h + dy + 1), fill=fill)
    if part != 'key': sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); body(ImageDraw.Draw(sh), (0, 0, 0, 130), None, 1, 14); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); body(ImageDraw.Draw(im), bg + (255,), line + (255,), 5 * S if kind != 'old' else 3 * S)
    d = ImageDraw.Draw(im); st = {}
    for k, l in enumerate(L):
        x = m + (w - ws[k]) / 2
        for q, y in l:
            if part == 'all' or (part == 'key') == bool(y): d.text((x, m + int(px * .21) * S + lh * (k + .5)), q, font=F, fill=key if y else ink, anchor='lm', **st)
            x += F.getlength(q)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


POP = (.2, .24)      # the *key word* comes .2 s after the box and pops for .24 s


def draw(M, fr, t, q):
    if q[0] == 'grow':
        _, n, (x0, y0), (x1, y1), s0, s1, a, b = q; a, b = M.A(a), M.A(b)
        if t < a: return
        from vid_icons2 import icon
        g = clamp((t - a) / (b - a)); g = 1 - (1 - g) ** 2.4 if s0 == s1 else g ** 2      # same size = it drives in and brakes;
        im = icon(n); s = s0 + (s1 - s0) * g; im = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.BILINEAR); al = clamp((t - a) / .3)
        if al < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
        fr.paste(im, (int(x0 + (x1 - x0) * g - im.width / 2), int(y0 + (y1 - y0) * g + 2 * math.sin(t * 23) - im.height / 2)), im); return
    _, text, (x, y), px, a, b = q[:6]; u = t - M.A(a); e = M.A(b)
    if u < 0 or (e is not None and t > e + .2): return
    f = 1 - (1 - clamp(u / .26)) ** 3; al = clamp(u / .16) * (1 - clamp((t - e) / .2) if e is not None else 1); x6 = q[6] if len(q) > 6 and q[6] else None; K = (x6 or 'red') if q[0] == 'big' else q[0]; tl = x6 or 'l'; pop = '*' in text and u < sum(POP); im = plate(text, px, K, 'base' if pop else 'all', tl)
    if pop and u > POP[0]:
        y_ = clamp((u - POP[0]) / POP[1]); key = plate(text, px, K, 'key', tl); bb = key.getbbox(); z = 1 + .15 * math.sin(math.pi * y_) * (1 - y_ * .5); cut = key.crop(bb); cut = cut.resize((max(1, int(cut.width * z)), max(1, int(cut.height * z))), Image.BILINEAR); cut.putalpha(cut.getchannel('A').point(lambda v: int(v * clamp(y_ / .35)))); im = im.copy(); big = Image.new('RGBA', im.size, (0, 0, 0, 0)); big.paste(cut, (int((bb[0] + bb[2] - cut.width) / 2), int((bb[1] + bb[3] - cut.height) / 2))); im.alpha_composite(big)
    note(text.replace('*', ''), px); s = .9 + .1 * f; yy = y + 34 * (1 - f)
    if s < .999: im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
    if al < .99: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
    fr.paste(im, (int(x - im.width / 2), int(yy - im.height / 2)), im)
    if VC.REC is not None and al > .9 and f > .99: VC.REC.append((x - im.width / 2 + 28, y - im.height / 2 + 28, x + im.width / 2 - 28, y + im.height / 2 - 28, 'text'))


# ---------------------------------------------------------------- brightness, blur, light, people in front
_G = {}


def world(fr, spec, soft):
    """night and other dark places are lifted a little, so faces and colours stay clear. Bright places are not touched"""
    if spec not in _G: m = max(8., float(np.asarray(fr.convert('L').resize((96, 54))).mean())); _G[spec] = float(np.clip(math.log(MIN_LIGHT / 255) / math.log(m / 255), .55, 1)) if m < MIN_LIGHT else 1.
    g = _G[spec]
    if g < .99: fr = Image.fromarray(cv2.LUT(np.asarray(fr), (255 * (np.arange(256) / 255.) ** g).astype(np.uint8)))
    if soft: n = int(soft) * 2 + 1; fr = Image.fromarray(cv2.GaussianBlur(np.asarray(fr), (n, n), 0))
    return fr


@lru_cache(None)
def cone(x, w):
    im = Image.new('L', (480, 270), 0); d = ImageDraw.Draw(im); d.polygon([(x / 4 - 14, -5), (x / 4 + 14, -5), (x / 4 + w / 4, 225), (x / 4 - w / 4, 225)], fill=170); d.ellipse((x / 4 - w / 4, 211, x / 4 + w / 4, 239), fill=230); return cv2.resize(np.asarray(im.filter(ImageFilter.GaussianBlur(5))), (W, H)).astype(np.float32)[..., None] / 255


@lru_cache(None)
def halo(x, y, r): Y, X = np.mgrid[0:H, 0:W].astype(np.float32); return (np.clip(1 - np.hypot(X - x, Y - y) / r, 0, 1) ** 1.6)[..., None]


def lights(M, fr, t, L):
    """light=[('spot', x, width, from), ('glow', x, y, radius, from)]: only for a few big moments of a video. It only adds light, it never makes the room darker"""
    o = np.asarray(fr).astype(np.float32)
    for q in L:
        k = smooth((t - M.A(q[-1])) / .6)
        if k > 0: m = cone(q[1], q[2]) if q[0] == 'spot' else halo(*q[1:4]); o = o + (255 - o) * m * np.array([1., .95, .8], np.float32) * (.42 if q[0] == 'spot' else .6) * k + o * m * .25 * k
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


@lru_cache(None)
def crowd_front():
    im = Image.new('RGBA', (2100, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(3)
    for k in range(12):
        x = 60 + k * 180 + r.randrange(-30, 30); y = 170 + r.randrange(-25, 35); q = r.randrange(68, 84); d.ellipse((x - q, y - q, x + q, y + q), fill=(44, 28, 66, 255)); d.rounded_rectangle((x - q * 1.5, y + q * .8, x + q * 1.5, 460), 50, fill=(60, 38, 88, 255))
        if k % 2: d.line((x + 80, y + 100, x + 100, y - 140), fill=(60, 38, 88, 255), width=38); d.ellipse((x + 72, y - 185, x + 128, y - 120), fill=(44, 28, 66, 255))
    return im.filter(ImageFilter.GaussianBlur(7))


def camera(M, fr, sp, t, a0, a1):
    """cam=None still | 'slow' a very light zoom during the whole scene, for about 1 of 4 scenes | ('S12', 1.12, x, y) goes nearer from this word on, slowly, and stays | ('wide', 1.18, x, y) opens a new place from near to wide"""
    c = sp.get('cam')
    if not c: return fr
    a, z, x, y = ('slow', SLOW, W / 2, H * .46) if c == 'slow' else c; k = smooth((t - a0) / (a1 - a0)) if a == 'slow' else 1 - smooth((t - a0) / min(3.5, a1 - a0)) if a == 'wide' else smooth((t - M.A(a)) / 2.6); z = 1 + (z - 1) * k
    if z < 1.0005: return fr
    w, h = W / z, H / z; x0 = clamp((x - w / 2) / (W - w)) * (W - w); y0 = clamp((y - h / 2) / (H - h)) * (H - h)
    if VC.REC is not None:
        f = lambda r: ((r[0] - x0) * z, (r[1] - y0) * z, (r[2] - x0) * z, min((r[3] - y0) * z, 1040)) + tuple(r[4:]); VC.REC[:] = [f(r) for r in VC.REC]; VC.FACES[:] = [f(r) for r in VC.FACES]
    return Image.fromarray(cv2.warpAffine(np.asarray(fr), np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
