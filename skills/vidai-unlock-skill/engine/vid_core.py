import math, wave, random, os, re, unicodedata
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1920, 1080, 24
HERE = os.path.dirname(os.path.abspath(__file__))
FP = os.environ.get('VID_FONT', os.path.join(HERE, 'fonts', 'MuktaMalar_800ExtraBold.ttf'))
AUD = os.environ.get('VID_AUDIO', 'voiceover.wav')


def _dur():
    with wave.open(AUD) as wf:
        return wf.getnframes() / wf.getframerate() - 0.01


DUR = _dur()
RAQM = ImageFont.Layout.RAQM
REC = None
WARN = set()      # text problems found while drawing (read by analyze.py)
TEXTS = set()     # every on-screen string (read by analyze.py for the Tamil / English mix)
MIN_PX = 42       # smallest allowed text height on the 1920x1080 frame (user rule 2027-01-01: every text easy to read on a phone)
MIN_NUM = 54      # numbers and % inside a chart
SCALE = 1.0       # size of the chart that is being drawn
INK = (43, 27, 23)


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


@lru_cache(None)
def fnt(s):
    return ImageFont.truetype(FP, s, layout_engine=RAQM)


@lru_cache(None)
def _cmap():
    try:
        from fontTools.ttLib import TTFont
        return frozenset(TTFont(FP).getBestCmap())
    except Exception:
        return None


CHART = False


def note(text, px=None):
    """register a string: feeds the language mix, missing-glyph and minimum-size checks"""
    if not text or not str(text).strip(): return
    TEXTS.add(str(text))
    cm = _cmap()
    if cm:
        bad = [c for c in str(text) if ord(c) not in cm and c not in '\n\u200c\u200d']
        if bad: WARN.add(f'MISSING GLYPH {bad} in "{text}"')
    if '\\n' in str(text): WARN.add(f'LITERAL \\n in "{text}"')
    if px is None: return
    t = str(text).strip()
    if CHART and len(t) == 1 and t.isdigit(): return      # the small 1 2 3 of a list
    need = MIN_NUM if CHART and any(c.isdigit() for c in t) and not any(c.isalpha() for c in t) and not (len(t) == 4 and t.isdigit()) and len(t) > 1 else MIN_PX
    if px * SCALE < need - .5: WARN.add(f'TINY TEXT {px * SCALE:.0f}px, needs {need}: "{t}": shorter words, fewer rows or a bigger chart')


def graphemes(s):
    """split into whole letters, so Tamil never breaks while typing"""
    out = []
    for ch in s:
        if out and (unicodedata.category(ch)[0] == 'M' or ch in '\u200c\u200d'): out[-1] += ch
        elif out and (out[-1].endswith('\u0b95\u0bcd') and ch == '\u0bb7' or out[-1].endswith(('\u0bb8\u0bcd', '\u0bb6\u0bcd')) and ch == '\u0bb0'): out[-1] += ch
        else: out.append(ch)
    return out


def tw(text, px): return fnt(int(px)).getlength(text)


def txt(d, xy, text, px, fill=INK, anchor='mm', maxw=None, S=1, stroke=0, sfill=None):
    """draw text that ALWAYS fits maxw. px and maxw are final-frame pixels, S = supersample"""
    text = str(text); p = px
    if maxw:
        w = tw(text, 100) / 100
        if w * p > maxw: p = maxw / w
    note(text, p)
    d.text((xy[0] * S, xy[1] * S), text, font=fnt(max(6, int(p * S))), fill=rgb(fill) if isinstance(fill, str) else fill, anchor=anchor,
           stroke_width=int(stroke * S), stroke_fill=rgb(sfill) if isinstance(sfill, str) else sfill)
    return p


def vgrad(w, h, stops):
    ys = np.linspace(0, 1, h)
    arr = np.zeros((h, w, 3), np.float32)
    pos = [p for p, _ in stops]
    cols = [rgb(c) for _, c in stops]
    for c in range(3):
        arr[:, :, c] = np.interp(ys, pos, [k[c] for k in cols])[:, None]
    return Image.fromarray(arr.astype(np.uint8)).convert('RGBA')


# ---------------------------------------------------------------- audio envelope
def load_env():
    with wave.open(AUD) as wf:
        sr = wf.getframerate()
        n = int(DUR * sr) + sr
        raw = wf.readframes(min(n, wf.getnframes()))
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = sr // FPS
    m = len(x) // hop
    rms = np.sqrt((x[:m * hop].reshape(m, hop) ** 2).mean(1))
    ref = np.percentile(rms, 95) + 1e-6
    e = np.clip(rms / ref, 0, 1.5)
    k = np.array([.25, .5, .25])
    return np.convolve(e, k, mode='same')


ENV = load_env()


def mouth_lv(t):
    i = int(t * FPS)
    if i >= len(ENV):
        return 0
    v = ENV[i]
    return 0 if v < 0.16 else (1 if v < 0.5 else 2)


def mouth_fine(t):
    """1 to 4: how far the mouth is open, smoother than mouth_lv"""
    i = min(int(t * FPS), len(ENV) - 1); v = float(np.mean(ENV[max(0, i - 1):i + 2])); return 1 if v < .3 else 2 if v < .48 else 3 if v < .7 else 4


# ---------------------------------------------------------------- text pills
KINDS = {
    'cream': ('#fff7e0', '#2b1b17', '#2b1b17'),
    'gold': ('#f7c948', '#2b1b17', '#2b1b17'),
    'red': ('#d63a4a', '#ffffff', '#5a0f1a'),
    'dark': ('#241a46', '#ffe9a8', '#0e0a22'),
    'green': ('#d9f2d0', '#1d3b1c', '#2b5a2a'),
    'blue': ('#dbe8ff', '#14284d', '#2c4f8a'),
    'chalk': None,
    'white': ('#ffffff', '#2b1b17', '#2b1b17'),
    'teal': ('#12635f', '#eafff6', '#0a3533'),
}


@lru_cache(None)
def pill(text, size=50, kind="cream", icon=None):
    size = int(size * 1.15)
    S = 2
    if kind == 'chalk': return chalk(text, size)
    fill, ink, border = KINDS[kind]
    f = fnt(size * S)
    asc, desc = f.getmetrics()
    lines = text.split('\n')
    tmp = ImageDraw.Draw(Image.new('L', (4, 4)))
    tws = [int(tmp.textbbox((0, 0), l, font=f, anchor='ls')[2]) for l in lines]
    asc, desc = int(size * S * 0.92), int(size * S * 0.36)   # tight Tamil line box
    lh = int((asc + desc) * 1.02)
    px, py = 34 * S, 16 * S
    iw = int(size * 0.95) * S if icon else 0
    w = max(tws) + 2 * px + iw
    h = 2 * py + asc + desc + (len(lines) - 1) * lh
    m = 16 * S
    im = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((m, m + 8 * S, m + w, m + h + 8 * S), 26 * S, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7 * S)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + w, m + h), 26 * S, fill=rgb(fill), outline=rgb(border), width=5 * S)
    tx = m + px + iw
    for k, l in enumerate(lines):
        d.text((tx, m + py + asc + k * lh), l, font=f, fill=rgb(ink), anchor='ls')
    if icon:
        r = int(size * 0.36) * S
        cx, cy = m + px + r, m + h // 2
        col = (46, 160, 72) if icon == 'check' else (214, 58, 74)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=INK, width=3 * S)
        a = r * 0.5
        if icon == 'check':
            d.line([(cx - a, cy), (cx - a * .2, cy + a * .8), (cx + a, cy - a * .7)], fill='white', width=int(r * .3), joint='curve')
        else:
            d.line([(cx - a * .8, cy - a * .8), (cx + a * .8, cy + a * .8)], fill='white', width=int(r * .3))
            d.line([(cx - a * .8, cy + a * .8), (cx + a * .8, cy - a * .8)], fill='white', width=int(r * .3))
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def chalk(text, px, col='#fff6d8'):
    S = 2; lines = text.split('\n'); w = int(max(tw(l, px) for l in lines)) + 60; lh = int(px * 1.35)
    im = Image.new('RGBA', (w * S, (lh * len(lines) + 40) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, l in enumerate(lines): d.text((w * S / 2, (20 + lh * (k + .5)) * S), l, font=fnt(int(px * S)), fill=rgb(col), anchor='mm')
    n = np.random.default_rng(4).integers(150, 256, (im.height // 3 + 1, im.width // 3 + 1), np.uint8)
    g = Image.fromarray(n).resize(im.size, Image.BILINEAR)
    im.putalpha(ImageChops.multiply(im.getchannel('A'), g))
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


@lru_cache(None)
def badge(text, d=300, ring='#3b5b92', size=84, fill='#fff7e0', ink='#3b5b92'):
    S = 2
    m = 18 * S
    D = d * S
    im = Image.new('RGBA', (D + 2 * m, D + 2 * m), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((m, m + 10 * S, m + D, m + D + 10 * S), fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)))
    dr = ImageDraw.Draw(im)
    dr.ellipse((m, m, m + D, m + D), fill=rgb('#2b1b17'))
    dr.ellipse((m + 6 * S, m + 6 * S, m + D - 6 * S, m + D - 6 * S), fill=rgb(ring))
    dr.ellipse((m + 24 * S, m + 24 * S, m + D - 24 * S, m + D - 24 * S), fill=rgb(fill))
    dr.arc((m + 36 * S, m + 36 * S, m + D - 36 * S, m + D - 36 * S), 200, 290, fill=(255, 255, 255), width=6 * S)
    lines = text.split('\n'); inner = d - 60; c = (18 + d / 2)
    if len(lines) == 1: txt(dr, (c, c), lines[0], size, ink, 'mm', inner * .86, S)
    else:
        txt(dr, (c, c - d * 0.08), lines[0], min(size, d * .42), ink, 'mm', inner * .86, S)
        txt(dr, (c, c + d * 0.21), lines[1], max(34, d * .13), ink, 'mm', inner * .74, S)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


# ---------------------------------------------------------------- animation helpers
def ease_back(p):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def put(fr, img, cx, cy, t, t_in, t_out=None, dur=0.4, pop=True, rise=26):
    if t < t_in:
        return
    if t_out is not None and t >= t_out + 0.25:
        return
    p = clamp((t - t_in) / dur)
    s = ease_back(p) if pop else 1.0
    a = clamp((t - t_in) / (dur * 0.6))
    if t_out is not None and t > t_out:
        a *= max(0.0, 1 - (t - t_out) / 0.25)
    if s <= 0.03 or a <= 0.01:
        return
    im = img
    if abs(s - 1) > 0.01:
        im = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
    if a < 0.99:
        im = im.copy()
        im.putalpha(im.getchannel('A').point(lambda v, a=a: int(v * a)))
    dy = (1 - clamp(p * 1.4)) * rise
    fr.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2 + dy)), im)
    if REC is not None and a > .9 and p >= 1:
        REC.append((cx - img.width / 2 + 14, cy - img.height / 2 + 14, cx + img.width / 2 - 14, cy + img.height / 2 - 14, 'item'))


def sparkle(fr, cx, cy, t, seed=1, n=12, rad=170, speed=1.0, col=(255, 224, 120)):
    d = ImageDraw.Draw(fr, 'RGBA')
    rnd = random.Random(seed)
    for i in range(n):
        ph = rnd.random()
        a = rnd.random() * 6.283
        r = rad * (0.4 + 0.6 * rnd.random())
        life = (t * 0.5 * speed + ph) % 1.0
        al = int(255 * math.sin(life * math.pi))
        x = cx + math.cos(a) * r
        y = cy + math.sin(a) * r * 0.7 - life * 40
        s = 8 + 14 * rnd.random() * math.sin(life * math.pi)
        d.polygon([(x, y - s), (x + s * .3, y - s * .3), (x + s, y), (x + s * .3, y + s * .3), (x, y + s), (x - s * .3, y + s * .3), (x - s, y), (x - s * .3, y - s * .3)], fill=col + (al,))


@lru_cache(None)
def shadow_img(w):
    im = Image.new('RGBA', (w + 60, 70), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((30, 18, 30 + w, 52), fill=(0, 0, 0, 110))
    return im.filter(ImageFilter.GaussianBlur(9))


def auto_pose(t, seq, period=1.5, blend=0.22):
    i = int(t // period)
    a, b = seq[i % len(seq)], seq[(i + 1) % len(seq)]
    fr = t % period
    if a != b and fr > period - blend:
        return (a, b, (fr - (period - blend)) / blend)
    return a
