"""Real flags: 250 country flags (flag-icons, MIT) + party flags with the election symbol in a round badge (vid_symbols.py) + newflag() and newsym() for fresh ones. Waving, raised, joined, versus, row, round pin."""
import json, math, os
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from vid_core import *
from vid_info import R, el, ln, poly, S, ez
import vid_symbols as VS

DIR = os.path.dirname(os.path.abspath(__file__)); _HAVE = json.load(open(f'{DIR}/flags.json')); CUSTOM = {}
_N = '''in India இந்தியா|us USA America அமெரிக்கா|cn China சீனா|pk Pakistan பாகிஸ்தான்|lk SriLanka இலங்கை|bd Bangladesh வங்கதேசம்|np Nepal நேபாளம்|bt Bhutan பூட்டான்|mv Maldives மாலத்தீவு|mm Myanmar மியான்மர்|af Afghanistan ஆப்கானிஸ்தான்
ru Russia ரஷ்யா|ua Ukraine உக்ரைன்|gb UK Britain இங்கிலாந்து|fr France பிரான்ஸ்|de Germany ஜெர்மனி|it Italy இத்தாலி|es Spain ஸ்பெயின்|pt Portugal போர்ச்சுகல்|nl Netherlands நெதர்லாந்து|ch Switzerland சுவிட்சர்லாந்து|se Sweden சுவீடன்|no Norway நார்வே|gr Greece கிரீஸ்|pl Poland போலந்து|ie Ireland அயர்லாந்து
jp Japan ஜப்பான்|kr SouthKorea Korea தென்கொரியா|kp NorthKorea வடகொரியா|sg Singapore சிங்கப்பூர்|my Malaysia மலேசியா|id Indonesia இந்தோனேசியா|th Thailand தாய்லாந்து|vn Vietnam வியட்நாம்|ph Philippines பிலிப்பைன்ஸ்|tw Taiwan தைவான்|au Australia ஆஸ்திரேலியா|nz NewZealand நியூசிலாந்து
ae UAE Dubai துபாய்|sa SaudiArabia சவுதி|qa Qatar கத்தார்|kw Kuwait குவைத்|om Oman ஓமன்|bh Bahrain பஹ்ரைன்|ir Iran ஈரான்|iq Iraq ஈராக்|il Israel இஸ்ரேல்|ps Palestine பாலஸ்தீனம்|sy Syria சிரியா|lb Lebanon லெபனான்|jo Jordan ஜோர்டான்|ye Yemen ஏமன்|tr Turkey துருக்கி
eg Egypt எகிப்து|za SouthAfrica தென்னாப்பிரிக்கா|ng Nigeria நைஜீரியா|ke Kenya கென்யா|et Ethiopia எத்தியோப்பியா|ca Canada கனடா|mx Mexico மெக்சிகோ|br Brazil பிரேசில்|ar Argentina அர்ஜென்டினா|ve Venezuela வெனிசுலா|cu Cuba கியூபா|un UN ஐநா|eu EU'''
NAME = {}
for _r in _N.replace('\n', '|').split('|'):
    _p = _r.split(); NAME.update({q.lower(): _p[0] for q in _p})
RED, BLK, YEL = '#d8202c', '#17120f', '#ffcf1f'
# cloth: colours and common signs only. Party emblems, leader faces, animals and flowers are left out on purpose. The symbol is a badge next to the flag. ('h' stripes top to bottom | 'v' stripes from the pole, colours, sizes)
PARTY = {'DMK': ('h', (BLK, RED)), 'ADMK': ('h', (BLK, '#ffffff', RED), (2, 1, 2)), 'TVK': ('h', ('#8e1022', '#ffc815', '#8e1022')), 'BJP': ('v', ('#138a36', '#ff8a1f'), (1, 2)), 'CONGRESS': ('h', ('#fff8e6',), None, 'board'),
         'PMK': ('h', ('#1c54b2', YEL, RED)), 'DMDK': ('h', (RED, BLK), None, 'disc'), 'MDMK': ('h', (RED, BLK, RED)), 'VCK': ('h', ('#2a8fd8', RED), None, 'star'), 'NTK': ('h', (RED,)), 'CPI': ('h', (RED,), None, 'hs'), 'CPM': ('h', (RED,))}
PARTY['IUML'] = ('h', ('#0b7a3b',), None, 'moon')
PARTY.update({'AIADMK': PARTY['ADMK'], 'INC': PARTY['CONGRESS'], 'CPI(M)': PARTY['CPM']})


def newflag(name, cols=None, fn=None, way='h', sizes=None):
    """a flag that is not here: newflag('சோழர்', ('#c8202f', '#f7c948'))   or draw it: fn(d) with d.r d.e d.p d.star on a 600x400 sheet"""
    CUSTOM[name] = (way, tuple(cols) if cols else None, sizes, fn)


def key(spec):
    if isinstance(spec, (tuple, list)): return tuple(spec)
    if spec in CUSTOM or spec in PARTY: return spec
    c = NAME.get(spec.lower().replace(' ', ''), spec.lower())
    if c in _HAVE: return c
    raise ValueError(f'flag {spec!r} is not known: use the 2-letter country code, a party name, or make it with newflag()')


def _star(d, x, y, r, c): d.polygon([((x + (r if i % 2 == 0 else r * .4) * math.sin(i * math.pi / 5)) * S, (y - (r if i % 2 == 0 else r * .4) * math.cos(i * math.pi / 5)) * S) for i in range(10)], fill=c)


def _hs(d, x, y, c):
    """hammer and sickle, the common sign of the left parties"""
    P = lambda q: [((x + a) * S, (y + b) * S) for a, b in q]; arc_ = lambda r, ox, oy, a, b, n=40: [(ox + r * math.cos(math.radians(a + (b - a) * i / n)), oy + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    d.polygon(P(arc_(84, 4, -4, -100, 130) + arc_(72, -10, -14, 128, -84)), fill=c)                       # blade
    d.line(P([(-42, 50), (-82, 92)]), fill=c, width=20 * S); d.ellipse([v * S for v in (x - 94, y + 80, x - 70, y + 104)], fill=c)     # its handle
    d.line(P([(-44, -36), (76, 88)]), fill=c, width=19 * S); d.polygon(P([(-86, -28), (-30, -84), (-6, -60), (-34, -32), (-46, -20), (-62, -4)]), fill=c)      # hammer


class _D:
    def __init__(s, d): s.d = d
    def r(s, x0, y0, x1, y1, c): s.d.rectangle([v * S for v in (x0, y0, x1, y1)], fill=c)
    def e(s, x, y, r, c): s.d.ellipse([v * S for v in (x - r, y - r, x + r, y + r)], fill=c)
    def p(s, pts, c): s.d.polygon([(x * S, y * S) for x, y in pts], fill=c)
    def star(s, x, y, r, c): _star(s.d, x, y, r, c)


@lru_cache(None)
def _sheet(): return Image.open(f'{DIR}/flags.png').convert('RGBA')


@lru_cache(None)
def art(k):
    """flat flag picture"""
    if isinstance(k, str) and k not in CUSTOM and k not in PARTY: x, y, w = _HAVE[k]; return _sheet().crop((x, y, x + w, y + 300))
    way, cols, sizes, ex = (tuple(CUSTOM[k]) if k in CUSTOM else (PARTY[k] + (None, None))[:4]) if isinstance(k, str) else ('h', k, None, None)
    im = Image.new('RGBA', (600 * S, 400 * S), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    if cols:
        z = sizes or (1,) * len(cols); p = 0
        for c, q in zip(cols, z):
            a, b = p / sum(z), (p + q) / sum(z); p += q; d.rectangle((0, a * 400 * S, 600 * S, b * 400 * S) if way == 'h' else (a * 600 * S, 0, b * 600 * S, 400 * S), fill=c)
    if ex == 'disc': _D(d).e(300, 200, 105, YEL)
    elif ex == 'star': _star(d, 300, 205, 105, '#ffffff')
    elif ex == 'board': txt(d, (300, 200), 'காங்கிரஸ்', 112, INK[:3], 'mm', 540, S)      # a name board: the real flag is too close to the national flag
    elif ex == 'moon': _D(d).e(125, 118, 72, '#ffffff'); _D(d).e(149, 104, 60, cols[0]); _star(d, 172, 92, 30, '#ffffff')
    elif ex == 'hs': _hs(d, 300, 200, '#ffffff')
    elif callable(ex): ex(_D(d))
    return im.resize((600, 400), Image.LANCZOS)


@lru_cache(400)
def cloth(k, f, h):
    """one of 16 wave frames of the cloth, h = cloth height"""
    a = art(k); w = int(h * a.width / a.height); H2, W2 = h * 2, w * 2; amp = 0 if k in ('CONGRESS', 'INC') else h * .13; pad = int(amp) + 8; x = np.arange(W2) / W2
    src = np.asarray(a.resize((W2, H2), Image.LANCZOS)).astype(np.float32); u = f / 16 * 6.2832 - x * 7.2; dy = (amp * np.minimum(x * 2.2, 1) * np.sin(u)).round().astype(int)
    sh = 1 + .15 * np.minimum(x * 3, 1) * np.cos(u + .5); src[..., :3] = np.clip(src[..., :3] * sh[None, :, None], 0, 255); out = np.zeros((H2 + pad * 2, W2 + 16, 4), np.uint8)
    yy = np.arange(H2)[:, None] + pad + dy[None, :]; out[yy, np.arange(W2)[None, :] + 8] = src
    im = Image.fromarray(out); e = im.getchannel('A').filter(ImageFilter.MaxFilter(9)); o = Image.new('RGBA', im.size, INK[:3] + (0,)); o.putalpha(e); o.alpha_composite(im); return o.resize((o.width // 2, o.height // 2), Image.LANCZOS), pad // 2


def pole(h, w=14):
    im = Image.new('RGBA', (44, h), (0, 0, 0, 0)); g = Image.new('RGBA', (44 * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(g); R(d, 22 - w / 2, 22, 22 + w / 2, h - 3, '#b9c0c9', INK, 3, 4); R(d, 24, 26, 26, h - 8, '#eef2f6', None, 0, 1); el(d, 22, 16, 13, '#f7c948', INK, 3); return g.resize((44, h), Image.LANCZOS)


pole = lru_cache(None)(pole)


@lru_cache(400)
def on_pole(k, f, h, up=100):
    """h = whole height, up = 0..100 how far the flag is raised"""
    fh = int(h * .5); c, p = cloth(k, f, fh); im = Image.new('RGBA', (c.width + 34, h), (0, 0, 0, 0)); y = 26 + int((h - fh - 60) * (1 - up / 100)); im.alpha_composite(c, (24, max(0, y - p))); q = pole(h); im.alpha_composite(q, (0, 0)); return im


@lru_cache(None)
def disc(k, r):
    a = art(k).convert('RGBA'); s = min(a.size); cx = a.width // 2 if a.getchannel('A').getextrema()[0] > 0 else s // 2; m = Image.new('RGBA', (s, s), (255, 255, 255, 255)); m.alpha_composite(a.crop((cx - s // 2, 0, cx - s // 2 + s, s))); m = m.resize((r * 4, r * 4), Image.LANCZOS)
    al = Image.new('L', m.size, 0); ImageDraw.Draw(al).ellipse((8, 8, r * 4 - 9, r * 4 - 9), fill=255); m.putalpha(al); d = ImageDraw.Draw(m); d.ellipse((4, 4, r * 4 - 5, r * 4 - 5), outline=rgb('#fff9ea'), width=20); d.ellipse((2, 2, r * 4 - 3, r * 4 - 3), outline=INK[:3], width=8); return m.resize((r * 2, r * 2), Image.LANCZOS)


@lru_cache(None)
def flat(k, h):
    c = art(k); w = int(h * c.width / c.height); c = c.resize((w, h), Image.LANCZOS); im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); im.paste(c, (4, 4), c); o = Image.new('RGBA', im.size, INK[:3] + (0,)); o.putalpha(im.getchannel('A').filter(ImageFilter.MaxFilter(7))); o.alpha_composite(im); return o


@lru_cache(400)
def full(k, f, h, up=100):
    """flag on its pole + the party's election symbol below the cloth (one picture)"""
    im = on_pole(k, f, h, up)
    if not (isinstance(k, str) and k in VS.SYM and up >= 100): return im
    im = im.copy(); q = VS.sym(k, int(h * .4)); im.alpha_composite(q, (min(int(im.width / 2 + h * .12 - q.width / 2), im.width - q.width), h - q.height - 2)); return im


@lru_cache(None)
def flat_sym(k, h):
    im = flat(k, h)
    if not (isinstance(k, str) and k in VS.SYM): return im
    q = VS.sym(k, int(h * .5)); o = Image.new('RGBA', (im.width + q.width // 2, im.height + q.height // 4), (0, 0, 0, 0)); o.alpha_composite(im, (q.width // 4, 0)); o.alpha_composite(q, (o.width - q.width, o.height - q.height)); return o


def draw(fr, t, it, A):
    """returns True when it handled the item"""
    k = it[0]; f = int(t * 13) % 16
    if k in ('flag', 'flagup'):          # ('flag', what, (x,y), t_in, t_out[, h, 'label', (new_x,'T5.2')])   ('flagup', what, (x,y), t_in, t_out[, h, 'label'])  goes up the pole
        _, c, pos, a, b = it[:5]; a, b = A(a), A(b); h = it[5] if len(it) > 5 and it[5] else 320; lab = it[6] if len(it) > 6 else None; x = pos[0]
        if len(it) > 7 and it[7]: x += (it[7][0] - x) * ez((t - A(it[7][1])) / .8)
        up = 100 if k == 'flag' else int(100 * ez((t - a - .25) / 1.5) / 4) * 4; put(fr, full(key(c), f, int(h), up), x, pos[1], t, a, b, pop=k == 'flag')
        if lab: put(fr, pill(lab, 44), x, pos[1] + h / 2 + 46, t, a, b)
    elif k == 'flagpair':                # ('flagpair', (A, B), (x,y), t_in, t_out, act_at[, 'join'|'vs'|'split', h, (labelA, labelB)])
        _, cc, pos, a, b, act = it[:6]; a, b, act = A(a), A(b), A(act); mode = it[6] if len(it) > 6 else 'join'; h = it[7] if len(it) > 7 and it[7] else 340; ls = it[8] if len(it) > 8 else (None, None); p = ez((t - act) / .7)
        far, near = h * 1.15, h * .56; d_ = {'join': far + (near - far) * p, 'split': near + (far - near) * p}.get(mode, h * .8 + (14 * math.sin((t - act) * 40) * max(0, 1 - (t - act) / .4) if t > act else 0))
        for s, c, l in zip((-1, 1), cc, ls):
            im = full(key(c), f, int(h)); put(fr, im, pos[0] + s * d_, pos[1], t, a, b)
            if l: put(fr, pill(l, 42), pos[0] + s * d_, pos[1] + h / 2 + 44, t, a, b)
        if t > act + (.5 if mode != 'vs' else 0): put(fr, _mark(mode), pos[0], pos[1] + h * .3, t, act + (.5 if mode != 'vs' else 0), b)
    elif k == 'flagrow':                 # ('flagrow', [(what, 'label', 'S3'), ...], (x,y) middle, t_in, t_out[, per_row, h])  flags pop up one by one
        _, rows, pos, a, b = it[:5]; n = it[5] if len(it) > 5 else 4; h = it[6] if len(it) > 6 else 150; m = -(-len(rows) // n); W_, H_ = h * 1.5 + 50, h + 108
        for i, r in enumerate(rows):
            q = min(n, len(rows) - i // n * n); x = pos[0] + (i % n - (q - 1) / 2) * W_; y = pos[1] + (i // n - (m - 1) / 2) * H_; put(fr, flat_sym(key(r[0]), h), x, y - 26, t, A(r[2]) if len(r) > 2 else A(a) + .15 * i, A(b))
            if r[1]: put(fr, pill(r[1], 36), x, y + h / 2 + 18, t, A(r[2]) if len(r) > 2 else A(a) + .15 * i, A(b))
    elif k == 'flagpin':                 # ('flagpin', what, (x,y) = tip of the pin, t_in, t_out[, r])   on a map
        _, c, pos, a, b = it[:5]; r = it[5] if len(it) > 5 else 46; im = Image.new('RGBA', (r * 2, int(r * 2.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(r * .45, r * 1.6), (r * 1.55, r * 1.6), (r, r * 2.66)], fill=INK[:3]); q = disc(key(c), r); im.alpha_composite(q); put(fr, im, pos[0], pos[1] - r * 1.35, t, A(a), A(b))
    else: return False
    return True


@lru_cache(None)
def _mark(mode):
    im = Image.new('RGBA', (130 * S, 130 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); el(d, 65, 65, 58, {'join': '#2f9e57', 'vs': '#d63a4a', 'split': '#d63a4a'}[mode], INK, 6)
    if mode == 'join': R(d, 33, 57, 97, 73, '#ffffff', None, 0, 4); R(d, 57, 33, 73, 97, '#ffffff', None, 0, 4)
    elif mode == 'vs': txt(d, (65, 62), 'VS', 54, (255, 255, 255), 'mm', None, S)
    else: ln(d, [(42, 42), (88, 88)], '#ffffff', 14); ln(d, [(88, 42), (42, 88)], '#ffffff', 14)
    return im.resize((130, 130), Image.LANCZOS)


def used(items):
    for q in items:
        if q[0] in ('flag', 'flagup', 'flagpin'): yield key(q[1])
        elif q[0] == 'flagpair': yield from map(key, q[1])
        elif q[0] == 'flagrow': yield from (key(r[0]) for r in q[1])
