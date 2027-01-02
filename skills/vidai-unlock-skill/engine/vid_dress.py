"""Dresses of the two hosts. The host's dress follows the place and the mood of the scene by itself (AT). Face, hair, flower and eyes never change.
Every PART of the story has its own dress for the whole part (user rule 2026-12-26: the blue normal dress never fills the video).
scenes.py:  HOST['dress_parts'] = {27: 'old', 93: 'leaf', 118: 'village'}   first phrase of the part: dress. Left out = the engine makes the parts itself     HOST['dress'] = 'auto' (default, at most HOST['dress_max'] = 15 changes) | 'normal' (never change) | one name          HS(..., dress='court') for one scene          HOST['dress_at']['fortgate'] = 'old' for a fresh background"""
import os, hashlib
import vid_people as P
from vid_people import INK, mul
GOLD = '#e8b53a'
NAMES = ('normal', 'old', 'court', 'news', 'village', 'festival', 'rain', 'night', 'lab', 'sport', 'raindark', 'silkblue', 'sunny', 'leaf', 'rose', 'quiet')
EVERYDAY = ('leaf', 'palazzo', 'sunny', 'vest', 'rose', 'sharara', 'normal', 'capegown')      # neutral parts take turns with these; sunny and normal are the same model, so never next to each other
AT = {**dict.fromkeys(('castle', 'palace'), 'old'), **dict.fromkeys(('court', 'courtroom'), 'court'), **dict.fromkeys(('news', 'counting', 'assembly', 'office', 'bank'), 'news'),
      **dict.fromkeys(('village', 'villagehall', 'teahills', 'forest', 'market'), 'village'), **dict.fromkeys(('festival', 'temple', 'jewel'), 'festival'),
      **dict.fromkeys(('rain', 'waterfall'), 'rain'), **dict.fromkeys(('night', 'space'), 'night'), 'lab': 'lab', 'stadium': 'sport'}
SOFT = {'sad', 'crying', 'worried'}      # no silk and gold when the news is bad


def of(host, bg, ex, first=False, last=False):
    """the dress of the host in one scene"""
    d = ex.get('dress')
    if d is None:
        d = host.get('dress', 'auto')
        if d == 'auto':
            n, _, mode = bg.partition('@'); d = {**AT, **host.get('dress_at', {})}.get(n, 'night' if mode == 'night' else 'normal')
            soft = SOFT & ({ex.get('face', 'normal')} | {q[1] for q in ex.get('faces', [])})
            if d == 'rain' and soft: d = 'raindark'      # no bright yellow in a sad scene
            if first or last or (d == 'festival' and soft): d = 'normal'
    if d not in NAMES and d not in P.PEOPLE: raise ValueError(f'dress {d!r} does not exist: use {" ".join(NAMES)}')
    return d
POWER = {'court': 5, 'old': 5, 'festival': 4.5, 'village': 4, 'rain': 4, 'raindark': 4, 'lab': 3.5, 'sport': 3.5, 'news': 3, 'night': 1.5, 'silkblue': 4.5}      # how much a dress tells the story


OPENING = ('anarkali', 'longcoat', 'lehenga', 'shrug', 'festival')      # user rule 2027-01-02: these five take turns at the start, festival is the only saree
OPENING_BOY = ('old', 'festival', 'silkblue')      # the boy alone keeps his three classic dresses
ENDING = 'silkblue'      # both hosts in the thank-you ending, every video


def opening(host, soft):
    """the dress of the hook: HOST['dress_first'], else one of the opening dresses, by the script. A sad hook: the plain long coat (boy alone: 'old'), silk looks too festive"""
    d = host.get('dress_first')
    if d: return d
    boy = host.get('who') == 'boy'; L = OPENING_BOY if boy else OPENING
    if soft: return 'old' if boy else 'longcoat'
    try: k = int(hashlib.md5(open(os.environ['VID_SCRIPT'], 'rb').read()).hexdigest(), 16)
    except (KeyError, OSError): k = 0
    return L[k % len(L)]


def sad(h): return bool({'sad', 'crying'} & {f for q in h[4] for f in [q[5].get('face', 'normal')] + [v[1] for v in q[5].get('faces', [])]})


def parts(host, specs, H, want, hand, top, sb):
    """one dress for each part of the story. H = [wanted dress, by hand?, start, end, characters]"""
    n = len(H); own = {q: d for q, d in (host.get('dress_parts') or {}).items()}; first = next((i for i in range(n) if not hand[i]), n); cur = list(want)
    if first >= n: return cur
    for d in own.values():
        if d not in NAMES: raise ValueError(f'dress_parts: {d!r} does not exist: use {" ".join(NAMES)}')
    if own:      # the parts written in scenes.py
        P0 = [next(s['p'] for s in specs if any(c is h[4][0] for c in s['chars'])) for h in H]; ds = sorted(own.items())
        for i in range(first, n): cur[i] = cur[i] if hand[i] else next((v for q, v in reversed(ds) if q <= P0[i]), ds[0][1])
    else:      # about 75 s each: the dress that fits its places best, else an everyday dress in turn
        t0, t1 = H[first][2], H[-1][3]; k = max(1, round((t1 - t0) / 75)); cut = [first] + sorted({min(range(first, n), key=lambda i: abs(H[i][2] - (t0 + (t1 - t0) * q / k))) for q in range(1, k)} - {first}) + [n]; used = {}; last = first_dress = cur[first - 1] if first else None; e = 0
        for a, b in zip(cut, cut[1:]):
            if a >= b: continue
            T = lambda d: sum(H[i][3] - H[i][2] for i in range(a, b) if want[i] == d); low = sum(H[i][3] - H[i][2] for i in range(a, b) if sad(H[i])) > .4 * (H[b - 1][3] - H[a][2])
            c = sorted((d for d in set(want[a:b]) if d in ('old', 'news', 'village', 'festival', 'court', 'lab') and T(d) >= 9 and d != last and used.get(d, 0) < 2), key=lambda d: -(T(d) * POWER.get(d, 3) / (1 + 2 * used.get(d, 0))))
            c = [d for d in c if not (d == 'festival' and any(sad(H[i]) for i in range(a, b)))]
            if low: d = 'quiet' if last != 'quiet' else 'normal'
            elif c: d = c[0]
            else:
                while EVERYDAY[e % len(EVERYDAY)] in (last, first_dress): e += 1
                d = EVERYDAY[e % len(EVERYDAY)]; e += 1
            used[d] = used.get(d, 0) + 1; last = d
            for i in range(a, b): cur[i] = cur[i] if hand[i] else d
    ch = lambda q: sum(a != b for a, b in zip(q, q[1:])); ev = [i for i in range(first, n) if not hand[i] and want[i] != cur[i] and (want[i] != 'normal' if not top else want[i] in ('court', 'rain', 'raindark', 'lab', 'sport'))]
    for i in sorted(ev, key=lambda i: -POWER.get(want[i], 3)):      # one scene in court, in the rain, in the stadium: its own dress, while there is room
        new = cur[:i] + [want[i]] + cur[i + 1:]
        if not top or ch(new) <= top: cur = new
    return cur


def plan(host, specs, sb):
    """the dress of every scene. HS(..., dress='court') always stays"""
    H = []      # scenes with a host: wanted dress, written by hand?, start, end, the characters
    for i, s in enumerate(specs):
        c = [q for q in s['chars'] if q[0] == 'host' and len(q) > 5]
        if c: w = [of(host, s['bg'], q[5], i == 0, i == len(specs) - 1) for q in c]; H.append([next((d for d in w if d in ('normal', 'raindark')), w[0]), any(q[5].get('dress') for q in c), sb[i], sb[i + 1], c])
    if H and host.get('dress', 'auto') == 'auto':      # one dress for the whole hook (scenes that start in the first 20 s)
        s0 = {'sad', 'crying'} & {f for q in H[0][4] for f in [q[5].get('face', 'normal')] + [v[1] for v in q[5].get('faces', [])]}; d0 = opening(host, s0)
        for h in H:
            if h[2] >= 20 or h[1] or h is H[-1]: break
            h[0], h[1] = d0, True
    top = host.get('dress_max', 15); want = [h[0] for h in H]; hand = [h[1] for h in H[:-1]] + [True] * bool(H); n = len(H)      # the last scene keeps the normal dress; top = host.get('dress_max', 15)
    if host.get('dress', 'auto') == 'auto' and n: want = parts(host, specs, H, want, hand, top, sb)
    for h, w in zip(H, want):
        for q in h[4]:
            q[5]['dress'] = w
            if host.get('who') == 'duo' and h[2] >= 20: q[5]['mix'] = 1      # the opening keeps the matching pair


def look(who, d, mix=0): return f'boy_{d}2' if mix and who == 'boy' and f'boy_{d}2' in P.PEOPLE else who if d == 'normal' else d if d in P.PEOPLE and d not in NAMES else f'{who}_{d}'


_body, _props = P.body, P.props
def body(p, L):
    D = L['dress']; k = L['w']; y1, y0 = -L['leg'], -L['leg'] - L['tor']; c1, c2, c3 = L['c1'], L['c2'], L['c3']
    if D == 'halfsaree':
        P.feet(p, L); b = -14; p.poly([(-42 * k, y1 - 22), (42 * k, y1 - 22), (56 * k, y1 + 22), (68 * k, b), (0, b + 7), (-68 * k, b), (-56 * k, y1 + 22)], c1); [p.line([(x * .55 * k, y1), (x * k, b - 26)], mul(c1, .8), 3.4) for x in (-44, -22, 0, 22, 44)]; p.line([(-64 * k, b - 12), (0, b - 6), (64 * k, b - 12)], c3, 11); P.torso(p, L, L['sc'], -6); return
    if D == 'raincoat':
        P.legs(p, L, c2, -10, 32); P.feet(p, L, kind='shoe'); b = y1 * .5
        for s in (-1, 1): x = s * 24 * k + P.stride(L, s)[0] * .5; u = P.stride(L, s)[1]; p.poly([(x - 17, -44 + u), (x + 17, -44 + u), (x + 17, -10 + u), (x - 17, -10 + u)], L['shoe'], INK, 4, False)
        p.poly([(-30 * k, y0 - 4), (30 * k, y0 - 4), (54 * k, y0 + 10), (50 * k, y0 + 70), (58 * k, y1 + 10), (68 * k, b), (0, b + 7), (-68 * k, b), (-58 * k, y1 + 10), (-50 * k, y0 + 70), (-54 * k, y0 + 10)], c1); p.line([(0, y0 + 20), (0, b)], mul(c1, .74), 4, False); [p.el(9, y0 + 40 + 26 * j, 4.6, 4.6, c3, INK, 2) for j in range(4) if y0 + 40 + 26 * j < b - 10]
        [p.poly([(s * 22 * k, y1 - 6), (s * 46 * k, y1 - 4), (s * 47 * k, y1 + 6), (s * 22 * k, y1 + 4)], mul(c1, .86), INK, 3, False) for s in (-1, 1)]; p.poly([(-34 * k, y0 + 2), (0, y0 + 26), (34 * k, y0 + 2), (26 * k, y0 - 10), (0, y0 + 8), (-26 * k, y0 - 10)], mul(c1, 1.12), INK, 4); return
    if D == 'labcoat':
        P.legs(p, L, c2, -10, 34); P.feet(p, L, kind='shoe'); P.torso(p, L, c1); b = y1 * .5
        for s in (-1, 1): p.poly([(s * 12 * k, y0 + 30), (s * 28 * k, y0 - 3), (s * 55 * k, y0 + 10), (s * 51 * k, y0 + 76), (s * 60 * k, y1 + 10), (s * 64 * k, b), (s * 10 * k, b + 5), (s * 6 * k, y0 + 84)], '#ffffff'); p.poly([(s * 24, y0 - 2), (s * 37, y0 + 28), (s * 8, y0 + 74), (s * 14, y0 + 34)], '#e9eef4', INK, 3.2, False); p.poly([(s * 22 * k, y1 - 2), (s * 45 * k, y1 - 3), (s * 46 * k, y1 + 22), (s * 23 * k, y1 + 24)], '#eef3f8', INK, 3, False)
        return
    _body(p, L)
    if D == 'blazer' and L.get('host'):
        for s in (-1, 1): p.poly([(s * 38 * k, y0 + 14), (s * 55 * k, y0 + 12), (s * 51 * k, y0 + 76), (s * 57 * k, y1 + 20), (s * 44 * k, y1 + 22), (s * 36 * k, y0 + 78)], c1, None, 0, False); p.line([(s * 56 * k, y0 + 14), (s * 51 * k, y0 + 76), (s * 57 * k, y1 + 20)], INK, 4.4)
    if L.get('check'): c = L['check']; [p.line([(x * k, y0 + 30), (x * k, y1 + 4)], c, 3.4, False) for x in (-34, -17, 17, 34)]; [p.line([(-44 * k, y0 + y), (44 * k, y0 + y)], c, 3.4, False) for y in range(44, int(L['tor']), 20)]
    if L.get('side'): [p.line([(s * 34 * k, y1 + 22), (s * 34 * k, -26)], L['side'], 5, False) for s in (-1, 1)] if not L.get('step') else None
def props(p, L, pose, hs):
    _props(p, L, pose, hs)
    if L['dress'] == 'halfsaree':
        k = L['w']; y1, y0 = -L['leg'], -L['leg'] - L['tor']; c = L['c2']; p.poly([(-50 * k, y0 + 9), (-22 * k, y0 - 4), (12 * k, y0 + 52), (45 * k, y1 - 24), (50 * k, y1 + 14), (20 * k, y1 + 12), (-14 * k, y0 + 84), (-44 * k, y0 + 50)], c, INK, 4); p.line([(-22 * k, y0 + 4), (10 * k, y0 + 56), (43 * k, y1 - 20)], L['c3'], 6); p.poly([(-44 * k, y1 - 12), (44 * k, y1 - 20), (50 * k, y1 + 10), (-48 * k, y1 + 12)], c, INK, 4); p.line([(-45 * k, y1 + 5), (48 * k, y1 + 3)], L['c3'], 5, False)
P.body, P.props = body, props


def add(who, name, **kw): P.PEOPLE[f'{who}_{name}'] = {**{a: v for a, v in P.PEOPLE[who].items() if a not in ('sash', 'letter', 'trim')}, 'host': 1, **kw}
def newdress(name, girl, boy, boy2=None):
    """a dress that is not here: newdress('police', girl=dict(...), boy=dict(...), boy2=dict(c1=..., sc=...)). boy2 = the boy's other colour when both are together"""
    global NAMES
    add('girl', name, **girl); add('boy', name, **boy); NAMES += (name,)
    if boy2: P.PEOPLE[f'boy_{name}2'] = {**P.PEOPLE[f'boy_{name}'], **boy2}
_c = dict(dress='blazer', c1='#23232b', c2='#23232b', c3='#5a5a66', sleeve='long', sc='#23232b', shoe='#1a1a1f', tie='#ffffff')
add('girl', 'old', dress='halfsaree', c1='#7a3f9a', c2='#ff9fb8', c3=GOLD, sc='#7a3f9a', trim=GOLD, jimiki=1, ear=GOLD, bangles=[GOLD]); add('boy', 'old', dress='veshti', c1='#8fc1e6', c2='#fbf8ee', c3='#8a5a30', sc='#8fc1e6', trim='#6f9fc4')
add('girl', 'court', **_c); add('boy', 'court', **_c)
add('girl', 'news', dress='blazer', c1='#1f8a8a', c2='#25304a', c3=GOLD, sc='#1f8a8a', shoe='#25304a'); add('boy', 'news', dress='blazer', c1='#2b3f78', c2='#232a40', c3=GOLD, sleeve='long', sc='#2b3f78', shoe='#232a40', tie='#2fa0a0')
add('girl', 'village', dress='saree', c1='#efe3c4', c2='#2f7f86', c3='#2f7f86', sc='#2f7f86', trim='#2f7f86', bangles=['#2f7f86']); add('boy', 'village', dress='lungi', c1='#f0c98a', c2='#3f8fa0', c3='#ffffff', check='#c9793a', sc='#f0c98a', trim='#c9793a')
add('girl', 'festival', dress='saree', c1='#6a3fb0', c2='#e0509a', c3=GOLD, dots=1, sc='#e0509a', trim=GOLD, jimiki=1, ear=GOLD, chain=GOLD, bangles=[GOLD, '#e0509a', GOLD]); add('boy', 'festival', dress='veshti', c1='#7a4fc0', c2='#fbf6e4', c3=GOLD, sc='#7a4fc0', trim=GOLD)
add('girl', 'silkblue', dress='saree', c1='#1f4fa8', c2=GOLD, c3='#f2c14e', dots=1, sc=GOLD, trim='#1f4fa8', jimiki=1, ear=GOLD, chain=GOLD, bangles=[GOLD, '#1f4fa8', GOLD]); add('boy', 'silkblue', dress='veshti', c1='#2f6fd0', c2='#fffdf4', c3=GOLD, sc='#2f6fd0', trim='#f2c14e', shoulder='#f2c14e')
for _w in ('girl', 'boy'):
    add(_w, 'rain', dress='raincoat', c1='#ffcf3f', c2='#2b3a5a', c3='#ffffff', sleeve='long', sc='#ffcf3f', shoe='#2f9ed0')
    add(_w, 'raindark', dress='raincoat', c1='#4a5f80', c2='#2b2f45', c3='#c8d2dc', sleeve='long', sc='#4a5f80', shoe='#2b3a5a')
    add(_w, 'night', dress='tee', c1='#5a7fb8' if _w == 'girl' else '#4f8f86', c2='#2b2f45', c3='#e9e1f2', stripe='#e9e1f2', belt=0, sleeve='long', sc='#5a7fb8' if _w == 'girl' else '#4f8f86', shoe='#f3f3f3')
    add(_w, 'lab', dress='labcoat', c1='#6fb5e0', c2='#2b3a5a', sleeve='long', sc='#ffffff', shoe='#3a4256')
    add(_w, 'sport', dress='tee', c1='#2fa0b8', c2='#25304a', c3='#ffffff', stripe='#ffffff', belt=0, sleeve='short', sc='#2fa0b8', trim='#ffffff', shoe='#ff7a3c', side='#ffffff')
# two hosts together (Double mode, after the opening): the boy wears the same kind of dress in another colour, so nobody mixes them up. old, news and night are different already
def add2(d, **kw): P.PEOPLE[f'boy_{d}2'] = {**P.PEOPLE['boy' if d == 'normal' else f'boy_{d}'], **kw}
add2('normal', c1='#f07f3a', c3='#fff4dc', sc='#f07f3a', trim='#fff4dc', shoe='#2f6fd0'); add2('court', c1='#59637a', c2='#59637a', sc='#59637a'); add2('village', c2='#b8562f', c3='#ffe0a8')
add2('festival', c1='#1f9a7a', sc='#1f9a7a'); add2('silkblue', c1='#f2b632', sc='#f2b632', trim='#1f4fa8', shoulder='#1f4fa8', c3='#1f4fa8'); add2('rain', c1='#45ab70', sc='#45ab70', shoe='#ffcf3f'); add2('raindark', c1='#4d6b5c', sc='#4d6b5c')
add2('lab', c1='#f0904a', c2='#6b4a34'); add2('sport', c1='#f0803c', sc='#f0803c', shoe='#2fa0b8')
# everyday dresses: each one is another MODEL, not only another colour (user rule 2026-12-26). sunny = the normal model in yellow (he chose this), leaf = long frock / checked shirt, rose = jacket + jeans / striped tee, quiet = churidar / plain full sleeve shirt (sad parts)
add('girl', 'sunny', c1='#f0b429', c2='#2f4a80', c3='#2f6fd0', sc='#f0b429', sash='#2f6fd0'); add('boy', 'sunny', c1='#f0b429', c3='#fffdf4', sc='#f0b429', trim='#fffdf4')
add('girl', 'leaf', dress='gown', c1='#3f9a5f', c2='#fff0c8', c3='#ffe08a', sc='#3f9a5f', trim='#ffe08a'); add('boy', 'leaf', dress='shirt', c1='#dff0d8', c2='#34508a', c3='#3f9a5f', check='#3f9a5f', sc='#dff0d8', trim='#3f9a5f')
add('girl', 'rose', dress='jacket', c1='#e0608a', c2='#34508a', c3='#fff4f7', sc='#e0608a', trim='#ffd0de', shoe='#ffffff'); add('boy', 'rose', dress='tee', c1='#d8587f', c2='#34508a', c3='#ffffff', stripe='#ffffff', belt=0, sc='#d8587f', trim='#ffffff')
add('girl', 'quiet', dress='churidar', c1='#8b90a6', c2='#d5d9e4', c3='#b9bfd0', sc='#8b90a6'); add('boy', 'quiet', dress='shirt', c1='#8b90a6', c2='#3a4052', c3='#6b7186', sleeve='long', sc='#8b90a6')
add2('sunny', c1='#3f86c8', c3='#fffdf4', sc='#3f86c8', trim='#fffdf4'); add2('leaf', c1='#eadcf5', c3='#8a63c0', check='#8a63c0', sc='#eadcf5', trim='#8a63c0'); add2('rose', c1='#2f8f9a', sc='#2f8f9a'); add2('quiet', c1='#8a9a8a', c3='#6a7a6a', sc='#8a9a8a')


# eight new dress models 2027-01-02, each another cut. Girl: anarkali lehenga palazzo longcoat vest shrug sharara capegown. Boy: a matching simple dress
import vid_people as VP
_G = '#e8b53a'; _b0, _p0 = VP.body, VP.props
def _ob(p, L):
    D = L['dress']
    if D not in ('anarkali', 'lehenga', 'palazzo', 'longcoat', 'vest', 'shrug'): return _b0(p, L)
    K = VP.INK; m = VP.mul; k = L['w']; y1, y0 = -L['leg'], -L['leg'] - L['tor']; c1, c2, c3 = L['c1'], L['c2'], L['c3']; P = lambda q: [(x * k, y) for x, y in q]; yw = y0 + 82
    top = lambda b, c: p.poly(P([(-26, y0 - 2), (26, y0 - 2), (50, y0 + 10), (43, y0 + 66), (41, b), (-41, b), (-43, y0 + 66), (-50, y0 + 10)]), c)
    neck = lambda c: p.line([(-17, y0 + 1), (0, y0 + 25), (17, y0 + 1)], c, 6)
    if D == 'anarkali':
        VP.feet(p, L); b = -22; p.poly(P([(-40, yw - 6), (40, yw - 6), (62, y1 + 20), (88, b - 8), (46, b + 5), (0, b + 9), (-46, b + 5), (-88, b - 8), (-62, y1 + 20)]), c1)
        for x in (-60, -36, -12, 12, 36, 60): p.line(P([(x * .5, yw + 6), (x * .9, y1 + 30), (x * 1.16, b - 16)]), m(c1, .78), 3.2)
        p.line(P([(-84, b - 20), (-44, b - 9), (0, b - 5), (44, b - 9), (84, b - 20)]), c3, 12); p.line(P([(-79, b - 42), (-42, b - 31), (0, b - 27), (42, b - 31), (79, b - 42)]), c3, 3.4)
        for x in (-48, -24, 0, 24, 48): p.el(x * k, y1 + 62 - abs(x) * .1, 5, 5, c3, None)
        top(yw, c1); p.line(P([(-41, yw), (0, yw + 5), (41, yw)]), c3, 9); p.poly(P([(-9, y0 + 18), (9, y0 + 18), (9, yw - 6), (-9, yw - 6)]), c2, K, 3, False); [p.el(0, y0 + 32 + 13 * j, 3.2, 3.2, c3, None) for j in range(4)]; neck(c3)
    elif D == 'lehenga':
        VP.feet(p, L); b = -12; w = y0 + 92; p.poly(P([(-40, w - 4), (40, w - 4), (64, y1 + 30), (82, b), (0, b + 8), (-82, b), (-64, y1 + 30)]), c1)
        for x in (-54, -27, 0, 27, 54): p.line(P([(x * .55, w + 8), (x * 1.2, b - 46)]), m(c1, .8), 3)
        p.poly(P([(-77, b - 38), (0, b - 31), (77, b - 38), (82, b), (0, b + 8), (-82, b)]), c2, K, 4, False); [p.poly(P([(x - 11, b - 15 + o), (x, b - 27 + o), (x + 11, b - 15 + o), (x, b - 3 + o)]), c3, None) for x, o in ((-58, -2), (-29, 1), (0, 2), (29, 1), (58, -2))]
        top(w, c2); p.line(P([(-41, w), (0, w + 4), (41, w)]), c3, 11); neck(c3)
    elif D == 'palazzo':
        VP.feet(p, L)
        for s in (-1, 1): p.poly(P([(0, y1 - 20), (s * 50, y1 - 20), (s * 60, -60), (s * 66, -14), (s * 7, -12), (s * 3, y1 + 40)]), c2); p.line(P([(s * 30, y1 + 20), (s * 36, -24)]), m(c2, .84), 3.2); p.line(P([(s * 10, -24), (s * 64, -26)]), c3, 6)
        b = y1 + 30; p.poly(P([(-26, y0 - 2), (26, y0 - 2), (50, y0 + 10), (43, y0 + 66), (52, y1 + 4), (62, b), (0, b + 8), (-62, b), (-52, y1 + 4), (-43, y0 + 66), (-50, y0 + 10)]), c1); p.line(P([(-59, b - 10), (0, b - 3), (59, b - 10)]), c3, 8)
        for x, y in ((-26, 64), (24, 78), (-32, 108), (4, 104), (32, 122), (-10, 134)): [p.el(x * k + dx, y0 + y + dy, 3.4, 3.4, c3, None) for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4))]; p.el(x * k, y0 + y, 2.6, 2.6, '#ffffff', None)
        neck(c3)
    elif D == 'vest':
        VP.legs(p, L, c2, -10, 34); VP.feet(p, L, kind='shoe'); top(y1 + 10, c3); b = y1 + 16
        for s in (-1, 1): p.poly(P([(s * 2, y0 + 62), (s * 26, y0 + 4), (s * 42, y0 + 8), (s * 40, y0 + 66), (s * 47, b - 8), (s * 20, b + 12), (s * 2, b - 6)]), c1); p.line(P([(s * 18, b - 24), (s * 36, b - 27)]), m(c1, .6), 4, False)
        [p.el(5, y0 + 76 + 17 * j, 3.8, 3.8, _G, K, 1.6) for j in range(4)]; [p.poly([(s * 24, y0 - 5), (0, y0 + 22), (s * 15, y0 + 38), (s * 33, y0 + 6)], '#ffffff', K, 3.4, False) for s in (-1, 1)]
    elif D == 'longcoat':
        VP.legs(p, L, c2, -10, 32); VP.feet(p, L, kind='shoe'); top(y1 + 6, c3); b = -62
        for s in (-1, 1): p.poly(P([(s * 15, y0 + 20), (s * 27, y0 - 4), (s * 54, y0 + 10), (s * 49, y0 + 78), (s * 60, y1 + 14), (s * 68, b), (s * 20, b + 6), (s * 17, y0 + 90)]), c1); p.poly(P([(s * 24, y0 - 5), (s * 40, y0 + 24), (s * 20, y0 + 66), (s * 14, y0 + 24)]), m(c1, .86), K, 3.2, False); p.poly(P([(s * 29, y1 - 2), (s * 52, y1 + 2), (s * 54, y1 + 13), (s * 29, y1 + 9)]), m(c1, .86), K, 3, False)
        for s in (-1, 1): p.line(P([(s * 18, yw + 14), (s * 49, yw + 10)]), m(c1, .62), 9)
    else:
        VP.legs(p, L, c2, -10, 30); VP.feet(p, L); b = y1 * .46; p.poly(P([(-26, y0 - 2), (26, y0 - 2), (48, y0 + 10), (40, y0 + 78), (54, b), (0, b + 6), (-54, b), (-40, y0 + 78), (-48, y0 + 10)]), c3); p.line(P([(-52, b - 9), (0, b - 3), (52, b - 9)]), c1, 7); neck(c1); b = -34
        for s in (-1, 1):
            p.poly(P([(s * 26, y0 - 4), (s * 49, y0 + 8), (s * 46, y0 + 80), (s * 60, y1 + 20), (s * 72, b), (s * 34, b + 5), (s * 27, y0 + 92)]), c1); p.line(P([(s * 28, y0 + 4), (s * 29, y0 + 92), (s * 36, b)]), _G, 5)
            for j, y in enumerate((60, 100, 140, 184, 226)): p.el(s * (41 + 3 * j) * k, y0 + y, 4.6, 4.6, _G if j % 2 else '#ffffff', None)
def _op(p, L, pose, hs):
    _p0(p, L, pose, hs)
    if L['dress'] in ('anarkali', 'lehenga') and hs is None:
        k = L['w']; y1, y0 = -L['leg'], -L['leg'] - L['tor']; c = L['c2'] if L['dress'] == 'anarkali' else L['du']
        p.poly([(x * k, y) for x, y in ((-49, y0 + 8), (-22, y0 - 4), (-18, y0 + 40), (-20, y1 - 8), (-25, y1 + 62), (-55, y1 + 60), (-50, y1 - 8), (-43, y0 + 50))], c, VP.INK, 4); p.line([(-54 * k, y1 + 48), (-26 * k, y1 + 50)], L['c3'], 8); p.line([(-35 * k, y0 + 14), (-32 * k, y0 + 60), (-37 * k, y1 + 34)], VP.mul(c, .84), 3)
VP.body, VP.props = _ob, _op
_b1, _p1 = VP.body, VP.props
def _ob2(p, L):
    D = L['dress']
    if D not in ('sharara', 'capegown'): return _b1(p, L)
    K = VP.INK; m = VP.mul; k = L['w']; y1, y0 = -L['leg'], -L['leg'] - L['tor']; c1, c2, c3 = L['c1'], L['c2'], L['c3']; P = lambda q: [(x * k, y) for x, y in q]; yw = y0 + 82
    top = lambda b, c: p.poly(P([(-26, y0 - 2), (26, y0 - 2), (50, y0 + 10), (43, y0 + 66), (41, b), (-41, b), (-43, y0 + 66), (-50, y0 + 10)]), c)
    VP.feet(p, L)
    if D == 'sharara':
        for s in (-1, 1):
            p.poly(P([(s * 2, y1 - 30), (s * 46, y1 - 30), (s * 50, -82), (s * 76, -16), (s * 42, -8), (s * 5, -14), (s * 4, -82)]), c2); p.line(P([(s * 4, -80), (s * 50, -82)]), c3, 9); [p.line(P([(s * a, -72), (s * b, -18)]), m(c2, .82), 3) for a, b in ((14, 18), (28, 38), (41, 58))]; p.line(P([(s * 7, -21), (s * 42, -15), (s * 73, -23)]), c3, 5)
        b = y1 + 26; p.poly(P([(-40, yw - 4), (40, yw - 4), (62, y1 + 4), (74, b - 6), (38, b + 6), (0, b + 9), (-38, b + 6), (-74, b - 6), (-62, y1 + 4)]), c1); [p.line(P([(x * .6, yw + 8), (x * 1.2, b - 14)]), m(c1, .84), 3) for x in (-44, -22, 0, 22, 44)]; p.line(P([(-70, b - 14), (-37, b - 4), (0, b), (37, b - 4), (70, b - 14)]), c3, 9)
        top(yw, c1); p.line(P([(-41, yw), (0, yw + 4), (41, yw)]), c3, 7); [p.el(x * k, y0 + y, 3.6, 3.6, c3, None) for x, y in ((-20, 44), (20, 44), (0, 52), (-10, 62), (10, 62))]
    else:
        b = -14; p.poly(P([(-52, y0 + 8), (52, y0 + 8), (80, y1 + 10), (88, -56), (-88, -56), (-80, y1 + 10)]), c2, K, 5)
        p.poly(P([(-39, yw - 4), (39, yw - 4), (54, y1 + 30), (68, b - 4), (0, b + 8), (-68, b - 4), (-54, y1 + 30)]), c1); [p.line(P([(x * .6, yw + 10), (x, b - 24)]), m(c1, .84), 3) for x in (-46, -23, 0, 23, 46)]
        top(yw, c1); p.line(P([(-41, yw), (0, yw + 4), (41, yw)]), c3, 10); p.el(0, yw + 2, 8, 8, '#ffffff', K, 2.6)
        for x, y in ((-34, 60), (-10, 40), (18, 66), (36, 36), (-22, 100), (8, 92), (30, 108), (-40, 112), (46, 84)): p.el(x * k, y1 + y, 3.4, 3.4, c3, None)
    p.line([(-17, y0 + 1), (0, y0 + 25), (17, y0 + 1)], c3, 6)
VP.body = _ob2
_j = dict(jimiki=1, ear=_G, bangles=[_G, _G]); _vt = lambda c, t: dict(dress='veshti', c1=c, c2='#fbf6e4', c3=_G, sc=c, trim=t); _sh = lambda c, pc: dict(dress='shirt', c1=c, c2=pc, c3='#8a5a30', sc=c)
newdress('anarkali', dict(dress='anarkali', c1='#a3203c', c2='#f0c35a', c3=_G, sc='#a3203c', sleeve='long', trim=_G, chain=_G, **_j), _vt('#a3203c', _G), dict(c1='#d9962b', sc='#d9962b'))
newdress('lehenga', dict(dress='lehenga', c1='#f2b233', c2='#0f7d7a', c3='#fbe39a', du='#e2557f', sc='#0f7d7a', trim='#fbe39a', chain=_G, **_j), _vt('#0f7d7a', '#fbe39a'), dict(c1='#e2557f', sc='#e2557f'))
newdress('palazzo', dict(dress='palazzo', c1='#ef7f5a', c2='#fff6e6', c3='#1f7a80', sc='#ef7f5a', trim='#1f7a80', **_j), _sh('#1f7a80', '#3a4256'))
newdress('longcoat', dict(dress='longcoat', c1='#d9b688', c2='#27324e', c3='#fffaf0', sc='#d9b688', sleeve='long', shoe='#6b4226'), dict(dress='blazer', c1='#8a6a48', c2='#27324e', c3=_G, sleeve='long', sc='#8a6a48', shoe='#4a2f1e'))
newdress('vest', dict(dress='vest', c1='#7a2242', c2='#2b2f45', c3='#ffffff', sc='#ffffff', sleeve='long', shoe='#2b2026'), _sh('#f4f1e6', '#2b2f45'))
newdress('shrug', dict(dress='shrug', c1='#2b3a8c', c2='#fff6e6', c3='#fff6e6', sc='#2b3a8c', sleeve='long', trim=_G, **_j), _vt('#2b3a8c', _G), dict(c1='#e8873a', sc='#e8873a'))
newdress('sharara', dict(dress='sharara', c1='#8a5cc9', c2='#ffd9ec', c3='#f7d774', sc='#8a5cc9', trim='#f7d774', chain=_G, **_j), _sh('#e7d9fa', '#34508a'))
newdress('capegown', dict(dress='capegown', c1='#2aa7c9', c2='#1b5f8f', c3='#fff1c4', sc='#2aa7c9', trim='#fff1c4', sleeve='long', chain=_G, **_j), _sh('#bfe6f2', '#1b3f66'))
