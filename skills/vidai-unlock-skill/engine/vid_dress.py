"""Dresses of the two hosts. The host's dress follows the place and the mood of the scene by itself (AT). Face, hair, flower and eyes never change.
Every PART of the story has its own dress for the whole part (user rule 2026-12-26: the blue normal dress never fills the video).
scenes.py:  HOST['dress_parts'] = {27: 'old', 93: 'leaf', 118: 'village'}   first phrase of the part: dress. Left out = the engine makes the parts itself     HOST['dress'] = 'auto' (default, at most HOST['dress_max'] = 15 changes) | 'normal' (never change) | one name          HS(..., dress='court') for one scene          HOST['dress_at']['fortgate'] = 'old' for a fresh background"""
import os, hashlib
import vid_people as P
from vid_people import INK, mul
GOLD = '#e8b53a'
NAMES = ('normal', 'old', 'court', 'news', 'village', 'festival', 'rain', 'night', 'lab', 'sport', 'raindark', 'silkblue', 'sunny', 'leaf', 'rose', 'quiet')
EVERYDAY = ('leaf', 'sunny', 'rose', 'normal')      # neutral parts take turns with these; sunny and normal are the same model, so never next to each other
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


OPENING = ('old', 'festival', 'silkblue')      # A half saree + veshti, B purple silk, C blue and gold: every video starts in one of these three classic Tamil dresses
ENDING = 'silkblue'      # both hosts in the thank-you ending, every video


def opening(host, soft):
    """the dress of the hook: HOST['dress_first'], else one of the three classic dresses, by the script. A sad hook: always 'old', silk looks too festive"""
    d = host.get('dress_first')
    if d: return d
    if soft: return 'old'
    try: k = int(hashlib.md5(open(os.environ['VID_SCRIPT'], 'rb').read()).hexdigest(), 16)
    except (KeyError, OSError): k = 0
    return OPENING[k % 3]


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
        t0, t1 = H[first][2], H[-1][3]; k = max(1, round((t1 - t0) / 75)); cut = [first] + sorted({min(range(first, n), key=lambda i: abs(H[i][2] - (t0 + (t1 - t0) * q / k))) for q in range(1, k)} - {first}) + [n]; used = {}; last = cur[first - 1] if first else None; e = 0
        for a, b in zip(cut, cut[1:]):
            if a >= b: continue
            T = lambda d: sum(H[i][3] - H[i][2] for i in range(a, b) if want[i] == d); low = sum(H[i][3] - H[i][2] for i in range(a, b) if sad(H[i])) > .4 * (H[b - 1][3] - H[a][2])
            c = sorted((d for d in set(want[a:b]) if d in ('old', 'news', 'village', 'festival', 'court', 'lab') and T(d) >= 9 and d != last and used.get(d, 0) < 2), key=lambda d: -(T(d) * POWER.get(d, 3) / (1 + 2 * used.get(d, 0))))
            c = [d for d in c if not (d == 'festival' and any(sad(H[i]) for i in range(a, b)))]
            if low: d = 'quiet' if last != 'quiet' else 'normal'
            elif c: d = c[0]
            else:
                while EVERYDAY[e % 4] == last: e += 1
                d = EVERYDAY[e % 4]; e += 1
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
