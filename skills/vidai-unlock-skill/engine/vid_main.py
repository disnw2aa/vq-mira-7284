"""Main engine. Scenes come from the file in VID_SCENES (never edit this file for a video).
  python3 vid_main.py still 3.2 10.5 ...      python3 vid_main.py seg 0 45 out.mp4"""
import sys, subprocess, math, json, os, re, itertools
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from vid_core import *
import vid_core as VC
from vid_assets import crowd_layer
from vid_icons2 import icon
from vid_bg import background, FEET, zoom, cv2
from vid_info import info_img, ez
import vid_info2, vid_info3, vid_info4
import vid_fx as FX
import vid_people as VP
from vid_people import char, folk, man, cast
import vid_bg as VBG, vid_kit as KIT
import vid_board as VB
import vid_place as PL
import vid_story as ST

PH = json.load(open(os.environ['VID_PHRASES'], encoding='utf8'))
SEQ = ['talk', 'talkR', 'down', 'talk', 'point', 'talkR']
SLOT = (1570, 520)
RX = re.compile(r'^([STE])(\d+)(?:\.(\d+))?([+-]\d+(?:\.\d+)?)?$')


def ease_out(p): return 1 - (1 - clamp(p)) ** 3
def S(i): return PH[i - 1]['start']
def E(i): return PH[i - 1]['end']
def T(i, k=0): w = PH[i - 1]['words']; return w[min(k, len(w) - 1)][1]


def A(x):
    """anchor -> seconds. S12, E12, T12.3 and offsets such as S12+0.4"""
    if x is None: return None
    if isinstance(x, (int, float)): return float(x)
    m = RX.match(x)
    if not m: raise ValueError(f'bad anchor {x!r}')
    i = int(m.group(2))
    if not 1 <= i <= len(PH): raise ValueError(f'anchor {x!r}: there are only {len(PH)} phrases')
    off = float(m.group(4) or 0)
    return {'S': lambda: S(i), 'E': lambda: E(i), 'T': lambda: T(i, int(m.group(3) or 0))}[m.group(1)]() + off


# ---------------------------------------------------------------- items
@lru_cache(None)
def typed_img(text, n, size, kind): return pill(''.join(graphemes(text)[:n]), size, kind) if n > 0 else None


def tag(fr, t, text, a, b=None, size=54, y=100, kind='gold', x=None):
    a, b = A(a), A(b)
    if t < a or (b is not None and t > b + .25): return
    full = pill(text, size, kind); g = len(graphemes(text)); n = int(clamp((t - a) / min(.02 * g, .3)) * g) + 1; im = typed_img(text, min(n, g), size, kind); al = 1.0
    if b is not None and t > b: al = max(0, 1 - (t - b) / .25)
    if al < .99: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
    x = (x or SPECS[CUR].get('tagx') or W / 2) - full.width / 2; fr.paste(im, (int(x), int(y - full.height / 2)), im)
    if VC.REC is not None and al > .9: VC.REC.append((x + 14, y - full.height / 2 + 14, x + full.width - 14, y + full.height / 2 - 14, 'tag'))


def balanced(words, nl):
    if nl == 1: return [' '.join(words)]
    best = None
    for cuts in itertools.combinations(range(1, len(words)), nl - 1):
        parts = [' '.join(words[i:j]) for i, j in zip((0,) + cuts, cuts + (len(words),))]; m = max(tw(p, 50) for p in parts)
        if best is None or m < best[0]: best = (m, parts)
    return best[1] if best else [' '.join(words)]


@lru_cache(None)
def fit_pill(text, size, kind, ic, zw):
    words = text.replace('\n', ' ').split(' '); im = None
    for sz in (size, int(size * .92), int(size * .84), int(size * .76)):
        for nl in (1, 2, 3):
            if nl > len(words): break
            im = pill('\n'.join(balanced(words, nl)), sz, kind, ic)
            if im.width - 32 <= zw: return im
    VC.WARN.add(f'TEXT TOO LONG for its zone: "{text}"'); return im


def shrink(im, zw):
    if im.width > zw: r = zw / im.width; im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    return im


CUR = 0; ZONE = None
LAYOUT = {'down': 40}      # user rule 2027-01-01: texts not too near the top edge, less empty floor at the bottom: the whole scene sits this much lower. 0 = the old place
CAMERA = {'calm': True}      # calm = the camera stands still unless a scene asks for a move. False = the old slow zoom in every scene
VISIBLE = set()          # what kind of content is on screen now: picture / info / cartoon (read by analyze.py)


def shown(t, a, b): a, b = A(a), A(b); return t >= a and (b is None or t < b)


def item(fr, t, it):
    n0 = len(VC.REC) if VC.REC is not None else 0; draw_item(fr, t, it)
    if VC.REC is not None and it[0] not in ('ic', 'img', 'spark', 'glow', 'confetti', 'ring', 'crack', 'fort', 'glass', 'mark', 'grow'): VC.READ += [r[:4] + ((it[0] + ' ' + str(it[1] if len(it) > 1 else ''))[:34],) for r in VC.REC[n0:]]


def draw_item(fr, t, it):
    k = it[0]; zc = (ZONE[0] + ZONE[1]) / 2 if ZONE else None; zw = ZONE[1] - ZONE[0] if ZONE else 99999
    if k == 'p':
        _, text, pos, kind, size, a, b = it[:7]; ic = it[7] if len(it) > 7 else None; im = fit_pill(text, size, kind, ic, zw) if ZONE else pill(text, size, kind, ic); put(fr, im, zc or pos[0], pos[1], t, A(a), A(b)); note(text, size * 1.15)
    elif k == 'info':
        _, kind, P, pos, a, b = it[:6]; a = A(a)
        if t < a or (b is not None and t > A(b) + .25): return
        q = it[6] if len(it) > 6 else 1.0; VC.SCALE, VC.CHART = q, True
        try: im = info_img(kind, P, a, t, A)
        finally: VC.SCALE, VC.CHART = 1.0, False
        im = shine(im, t - done_at(it) - .9)
        if q != 1.0: im = im.resize((int(im.width * q), int(im.height * q)), Image.BILINEAR)
        if im.width > zw:
            if zw / im.width < .72: VC.WARN.add(f'INFO {kind} shrinks to {zw / im.width:.0%} beside the picture: use a smaller w or remove the picture')
            im = shrink(im, zw)
        r = (1 - clamp((t - a) / .45)) ** 3; dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][CUR % 4]; keep = VC.REC      # charts come in from a different side every scene
        if r > .001: VC.REC = None
        put(fr, im, (zc or pos[0]) + dx * 170 * r, pos[1] + dy * 130 * r, t, a, A(b), dur=.3, pop=False, rise=0); VC.REC = keep
        if shown(t, a, b): VISIBLE.add('info')
    elif k == 'ic':
        _, name, pos, a, b = it[:5]; q = it[5] if len(it) > 5 else 1.0; im = icon(name); im = im if q == 1 else im.resize((int(im.width * q), int(im.height * q)), Image.LANCZOS); put(fr, shrink(im, zw), zc or pos[0], pos[1] + 5 * math.sin(t * 2.2), t, A(a), A(b))
    elif k == 'bd':
        _, text, d, pos, a, b, ring, size, ink = it; put(fr, badge(text, d, ring, size, ink=ink), zc or pos[0], pos[1], t, A(a), A(b))
    elif k == 'tag': tag(fr, t, *it[1:])
    elif k == 'img':
        PL.picture(fr, t, it[1], A(it[2]), A(it[3]), it[4], it[5])
        if shown(t, it[2], it[3]): VISIBLE.add('picture')
    elif k == 'spark':
        if t >= A(it[2]): sparkle(fr, it[1][0], it[1][1], t, seed=4, n=14, rad=200)
    elif k == 'crack':
        a, b = A(it[1]), A(it[2]); q = [(960, 300), (938, 380), (988, 450), (934, 540), (992, 630), (944, 722), (976, 800), (958, 874)]; kk = clamp((t - a) / max(b - a, .5)) * 7
        if kk > 0:
            n = int(kk); L = q[:n + 1]
            if n < 7: f = kk - n; L.append((q[n][0] + (q[n + 1][0] - q[n][0]) * f, q[n][1] + (q[n + 1][1] - q[n][1]) * f))
            d = ImageDraw.Draw(fr); d.line(L, fill=(255, 220, 120), width=18, joint='curve'); d.line(L, fill=(18, 9, 31), width=9, joint='curve')
    elif k == 'mark':      # ('mark', (x, y), (w, h), t_in, t_out[, colour]): a red marker ring drawn by hand around the row or number the voice speaks about
        _, (x, y), (w, h), a, b = it[:5]; u = clamp((t - A(a)) / .55); al = 1 if b is None else 1 - clamp((t - A(b)) / .3)
        if t >= A(a) and al > 0: im = VB.strokes_img((tuple((w / 2 + w / 2 * math.cos(math.radians(-110 + 385 * j / 40)) + j * .12, h / 2 + h / 2 * math.sin(math.radians(-110 + 385 * j / 40))) for j in range(41)),), int(w), int(h), it[5] if len(it) > 5 else '#d3202f', int(40 * u), 9); im = im if al >= 1 else (lambda o: (o.putalpha(o.getchannel('A').point(lambda v: int(v * al))), o)[1])(im.copy()); fr.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)
    elif k == 'write': VB.write(fr, t, it, A, SPECS[CUR]['bg'])
    elif k in ST.KINDS: ST.draw(sys.modules[__name__], fr, t, it)
    elif not FX.fx(fr, t, it, A): raise ValueError(f'unknown item {k!r}')


def done_at(q):
    """the moment a chart, map or board is complete"""
    if q[0] == 'write': o = VB.plan_ops(q[1], A); return max(s + d for s, d in o)
    return max([A(x) for x in q[2].get('at', [])] or [A(q[4])]) + .6


def shine(im, u):
    """a soft light runs over a finished chart every 3.6 s, so it stays alive while people read"""
    if u < 0 or u % 3.6 > .95: return im
    v = u % 3.6 / .95; w, h = im.size; x = (np.arange(w) + 0.0)[None, :] - (np.arange(h) * -.45)[:, None]; g = np.exp(-((x - (-.2 + 1.6 * v) * w) / (.07 * w + 18)) ** 2) * 92; a = np.asarray(im); al = (a[:, :, 3] > 200) * g; o = a.copy(); o[:, :, :3] = np.clip(a[:, :, :3] + ((255 - a[:, :, :3].astype(np.float32)) * (al / 255)[:, :, None]), 0, 255); return Image.fromarray(o)


def hold_zoom(sp, i, t):
    """slow camera move to the chart from the moment it is complete until it goes"""
    if CAMERA['calm']: return 0, .5, .5
    if '_h' not in sp:
        q = [x for x in sp['items'] if x[0] in ('info', 'write')]; sp['_h'] = None
        if q: x = max(q, key=done_at); a = done_at(x); e = A(x[5] if x[0] == 'info' else x[3]); e = SB[i + 1] if e is None else min(e, SB[i + 1]); sp['_h'] = (a, e, x[3] if x[0] == 'info' else (1130, 430)) if e - a > 1.5 else None
    if not sp['_h'] or t < sp['_h'][0]: return 0, .5, .5
    a, e, (x, y) = sp['_h']; return .032 * ez((t - a) / 3.5) * (1 if t < e or e >= SB[i + 1] else 1 - ez((t - e) / .6)), .3 * .5 + .7 * x / W, .3 * .5 + .7 * y / H


def draw_char(fr, c, t, feet):
    look, x, pose, speak, a = c[:5]; ex = c[5] if len(c) > 5 else {}; ta = A(a)
    if ta is not None and t < ta - .05: return
    ts = ta if ta is not None else SB[CUR]
    al = clamp((t - ta + .05) / .4) if ta is not None else 1.0; inn = False
    if ex.get('enter'): t0 = ta if ta is not None else SB[CUR]; x, feet, inn = PL.enter(ex['enter'], t, t0, x, ex.get('feet', feet)); al = 1.0; ex = {**ex, 'feet': feet}
    if 'slide' in ex: x0, dur = ex['slide']; x = x0 + (x - x0) * ease_out((t - ts) / dur); al = clamp(al * 2)
    if 'move' in ex: x1, t0, dur = ex['move']; x += (x1 - x) * ease_out((t - A(t0)) / dur)
    if 'out' in ex: al *= clamp((A(ex['out']) + .3 - t) / .3)
    if al <= .01: return
    if 'pose2' in ex and t > A(ex['pose2'][0]): pose = ex['pose2'][1]
    if pose is None: pose = auto_pose(t, SEQ if speak else ['talk', 'down', 'talkR', 'down'], 1.5 if speak else 1.8)
    if 'lines' in ex: speak = any(A(u) - .05 <= t <= A(v) + .05 for u, v in ex['lines'])      # two voices: this person talks only here
    tw = None
    if ex.get('who'):      # two voices: only the one whose turn it is speaks, the other one listens
        k, on, t0 = turn_state(ex['who'], t); u = t - t0; ear = 'think' if ex['who'] == 'boy' else 'hip'; low = ['down', 'down', ear, 'down']
        speak = on; tw = clamp(u / .3) if on else 1 - clamp(u / .3)
        if c[2] is None and 'pose2' not in ex: pose = (auto_pose(u, SEQ, 1.5) if on else auto_pose(u, low, 2.4)) if u > .25 or t0 <= 0 else ('down' if on else 'talk', 'talk' if on else 'down', clamp(u / .25))
    dim = ex.get('dim', False); face = ex.get('face', 'normal'); walk = bool(ex.get('walk')) or inn
    for a_, f_ in ex.get('faces', []): face = f_ if t >= A(a_) else face
    if 'slide' in ex and t < ts + ex['slide'][1] * .8 and not ex.get('sit'): walk = True
    if 'move' in ex and A(ex['move'][1]) <= t < A(ex['move'][1]) + ex['move'][2] * .8: walk = True
    if dim == 'shadow' and 'reveal' in ex and t > A(ex['reveal']): dim = False
    sc = ex.get('scale', 1.0); f = ex.get('feet', feet)
    if tw is not None and ex.get('duo'): sc *= .93 + .07 * ez(tw); f += 7 * math.sin(math.pi * clamp((u % 2.7 - 1.5) / .4)) if not speak else 0      # the speaker is a little bigger, the listener nods
    for a_ in ex.get('nod', []): u_ = t - A(a_); f += 9 * sc * abs(math.sin(u_ * 5.2)) if 0 < u_ < 1.208 else 0      # nod=['S12'] = two small nods
    look = VD.look(ex.get('who') or HOST['who'], ex['dress'], ex.get('mix')) if look == 'host' and ex.get('dress') else look; char(fr, look, x, f, t, pose, speak=speak, flip=ex.get('flip', False), scale=sc, alpha=al, dim=dim, phase=ex.get('phase', .5), bob=ex.get('bob', 1.0), face=face, walk=walk, sit=ex.get('sit'))
    if 'desk' in ex: dk = PL.desk_img(ex['desk'] if isinstance(ex['desk'], str) else ''); fr.paste(dk, (int(x - 310), int(f - 262)), dk)
    if ex.get('name') and dim != 'shadow': 
        ny = f - VP.tall(look, ex.get('sit')) * sc - 54; ny = ny if ny >= 60 else f - VP.tall(look, ex.get('sit')) * sc + 235 * sc      # near the head; no room there = on the chest
        n0 = len(VC.REC) if VC.REC is not None else 0; put(fr, pill(ex['name'], 46), x, ny, t, (ta if 'reveal' not in ex else A(ex['reveal'])) or 0, A(ex.get('out')))
        if VC.REC is not None: VC.READ += [r[:4] + ('name ' + ex['name'],) for r in VC.REC[n0:]]


# ---------------------------------------------------------------- scenes
PEOPLE_IN_SCRIPT = {}; PLACES_IN_SCRIPT = {}; FLAGS_IN_SCRIPT = {}; OBJECTS_IN_SCRIPT = {}; MYSTERY = {}
import vid_flags as VFL


def newbg(name, fn, outdoor=False, tex=None, feet=930):
    """a fresh background for this video: fn(c) draws on a 1920x1080 canvas, see vid_kit.py"""
    VBG.CUSTOM[name] = fn; FEET[name] = feet
    if outdoor: VBG.OUTDOOR.add(name)
    if tex: import vid_bg3; vid_bg3.KIND[name] = tex


def newicon(name, fn, w=300, h=300):
    """a fresh icon: fn(d) draws with d.p d.r d.e d.l on a w x h sheet"""
    import vid_icons2; vid_icons2.CUSTOM[name] = (fn, w, h)


CHART3D = {'tnmap', 'gap', 'battery', 'seats', 'sabha'}      # 3D scenes that are charts or maps themselves; scenes.py: CHART3D.add('name')
SPECS = []; IMGS = {}; SND = []; SOUND = {'mode': 'auto'}


def Snd(name, at, vol=1.0): """extra sound: Snd('ding', 'T12.3')"""; SND.append((name, at, vol))


def Sc(p, bg, chars, items, z=None, cx=.5, trans='fade', punch=(), side='L', tagx=None, cam=None, soft=0, back=(), crowd=None, light=(), why=None, fore=None):
    """p first phrase | bg | chars | items | trans = fade slide up iris flash | punch = anchors where the camera gives a short push-in | side='R' turns the scene around: host right, content left (write it as always, host left) | tagx = centre of the heading"""
    z = z or ((1.0, 1.0) if CAMERA['calm'] else (1.0, 1.05))
    SPECS.append(dict(p=p, bg=bg, chars=list(chars), items=list(items), z=z, cx=cx, trans=trans, punch=[punch] if isinstance(punch, str) else list(punch), side=side, tagx=tagx, cam=cam, soft=soft, back=list(back), crowd=crowd, light=list(light), why=why, fore=fore))


import vid_dress as VD
HOST = {'who': 'girl', 'dress': 'auto', 'dress_at': {}}      # who: 'girl' = female voice, 'boy' = male voice    dress: see vid_dress.py
HSCALE = 1.16


def HS(x=400, look='host', speak=True, a=None, pose=None, shot='normal', **ex):
    """shot = normal | close (big face, from the waist up) | small    enter = walk | up | peek    desk = True or a word"""
    return (look, x, pose, speak, a, {'scale': HSCALE, 'shot': shot, **PL.SHOTS[shot], **ex})


def LD(look, x, pose=None, a=None, shot='half', **ex):
    """a leader or story person who fills the screen: shot = half (from the belt up) | full (whole body) | mid | same (the size of the host)"""
    return (look, x, pose, False, a, {**ST.SHOT[shot], **ex})


TURNS = []


def turn_state(who, t):
    """is it this host's turn at t? returns (number of the turn, True/False, since when)"""
    k = max([i for i, q in enumerate(TURNS) if t >= q['start'] - .08] or [0]); on = TURNS[k]['who'] == who; j = k
    while j and (TURNS[j - 1]['who'] == who) == on: j -= 1
    return k, on, TURNS[j]['start'] - .08 if j else 0.0


def DUO(left=360, right=1560, swap=False, near=False, girl=None, boy=None, **ex):
    """both hosts in the frame: *DUO() inside chars. The voice decides who speaks. near = side by side on the left, content from x 1000 | girl=dict(face='shocked') boy=dict(faces=[('S9','happy')]) only for one"""
    if near: left, right = 270, 610
    g, b = (right, left) if swap else (left, right)
    return [HS(g, who='girl', duo=True, **{**ex, **(girl or {})}), HS(b, who='boy', duo=True, **{'phase': 1.7, **ex, **(boy or {})})]


cream, gold, red, dark, green, blue, white, teal, chalk = 'cream', 'gold', 'red', 'dark', 'green', 'blue', 'white', 'teal', 'chalk'
_ns = dict(VP=VP, HOST=HOST, PEOPLE_IN_SCRIPT=PEOPLE_IN_SCRIPT, PLACES_IN_SCRIPT=PLACES_IN_SCRIPT, FLAGS_IN_SCRIPT=FLAGS_IN_SCRIPT, OBJECTS_IN_SCRIPT=OBJECTS_IN_SCRIPT, newflag=VFL.newflag, newsym=VFL.VS.newsym, symkit=VFL.VS, MYSTERY=MYSTERY, folk=folk, man=man, newbg=newbg, newicon=newicon, K=KIT, math=math, Snd=Snd, SOUND=SOUND, Sc=Sc, HS=HS, LD=LD, CAMERA=CAMERA, CHART3D=CHART3D, LAYOUT=LAYOUT, DUO=DUO, IMGS=IMGS, cast=cast, cream=cream, gold=gold, red=red, dark=dark, green=green, blue=blue, white=white, teal=teal, chalk='chalk')
# items made for earlier videos and saved on GitHub: every file has its own names, so they cannot disturb each other or the scenes
for _g in sorted(__import__('glob').glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'saved', '*.py'))): exec(compile(open(_g, encoding='utf8').read(), _g, 'exec'), {**_ns, 'newdress': VD.newdress})
_f = os.environ['VID_SCENES']; exec(compile(open(_f, encoding='utf8').read(), _f, 'exec'), _ns)
if HOST['who'] not in VP.HOSTS + ('duo',): raise ValueError("HOST['who'] must be 'girl', 'boy' or 'duo'")
if HOST['who'] == 'duo':
    _t = os.path.join(os.path.dirname(os.path.abspath(os.environ['VID_PHRASES'])), 'turns.json')
    if not os.path.exists(_t): raise ValueError('two voices: run join.py first, turns.json is missing')
    TURNS += json.load(open(_t, encoding='utf8'))
    for _s in SPECS:
        for _c in _s['chars']:
            if _c[0] == 'host' and not _c[5].get('who'): _c[5]['who'] = next(q['who'] for q in TURNS if q['first'] <= _s['p'] <= q['last'])      # one host in the frame = the one who speaks
elif any(_c[0] == 'host' and _c[5].get('duo') for _s in SPECS for _c in _s['chars']): raise ValueError("DUO() needs HOST['who'] = 'duo'")
VP.PEOPLE['host'] = VP.PEOPLE['girl' if HOST['who'] == 'duo' else HOST['who']]
VD.plan(HOST, SPECS, [0.0] + [(E(s['p'] - 1) + S(s['p'])) / 2 for s in SPECS[1:]] + [DUR])      # the dress follows the place and mood of the scene
for _k in _ns['IMGS']:
    if _k not in [s['p'] for s in SPECS]: raise ValueError(f'IMGS key {_k} is not the first phrase of any scene')
for sp in SPECS:
    lst = _ns['IMGS'].get(sp['p'], [])
    nd = 0
    for q in lst:
        st = q[3] if len(q) > 3 and q[3] else 'card'
        if st not in PL.STYLES: raise ValueError(f'picture style {st!r}: use {" ".join(PL.STYLES)}')
        ps = q[4] if len(q) > 4 else PL.STYLES[st]
        if st == 'duo' and len(q) < 5: ps = ((985, 480), (1500, 505))[nd % 2]; nd += 1
        sp['items'].append(('img', q[0], q[1], q[2], st, ps))
for _k, _l in _ns['IMGS'].items():
    for _q in _l:
        if not os.path.exists(os.path.join(os.environ.get('VID_TILES', 'tiles2'), f'{_q[0]}.png')): raise ValueError(f'picture {_q[0]!r} (scene {_k}) is not in VID_TILES. Set names are a00-a04 (row 1) and a10-a14 (row 2)')
for sp in SPECS:
    im_ = [q for q in sp['items'] if q[0] == 'img' and q[4] != 'full']
    if im_:
        hs = [c for c in sp['chars'] if c[0] == 'host']; l = hs[0][1] + 34 + 100 * hs[0][5].get('scale', 1.16) if hs else 90; r = min(q[5][0] - PL.size(q[1], q[4])[0] / 2 for q in im_) - 40
        if r - l >= 340: sp['zone'] = (l, r); sp['wide'] = (l, 1830)
    if sp['side'] == 'R': PL.mirror(sp)
vid_info3.assign(SPECS)
SB = [0.0] + [(E(s['p'] - 1) + S(s['p'])) / 2 for s in SPECS[1:]] + [DUR]


@lru_cache(None)
def _vig():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2); k = 255 - np.clip((r - .8) * .55, 0, .3) * 255; return np.repeat(k.astype(np.uint8)[:, :, None], 3, 2)


@lru_cache(4)
def frame3d(name, k):
    d = os.path.join(os.environ.get('VID_3D', 't3d/f3'), name); k = max(0, k)
    while k > 0 and not os.path.exists(f'{d}/{k:05d}.jpg'): k -= 1
    f = f'{d}/{k:05d}.jpg'
    if not os.path.exists(f): f = sorted(__import__('glob').glob(os.path.join(os.path.dirname(d), '..', 'st', name + '_*.jpg')))[1]      # not rendered yet: a small test picture
    im = Image.open(f).convert('RGB'); return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)




@lru_cache(None)
def leaves_img():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = __import__('random').Random(5)
    for cx, cy, a0, n in ((-30, H + 10, -88, 9), (W + 30, H + 10, -150, 9)):
        for k in range(n):
            a = math.radians(a0 + k * 10 - 5); l = 210 + r.randrange(0, 110); q = [(cx + math.cos(a) * l * u - math.sin(a) * s * 34 * math.sin(math.pi * u), cy + math.sin(a) * l * u + math.cos(a) * s * 34 * math.sin(math.pi * u)) for s, us in ((1, range(0, 11)), (-1, range(10, -1, -1))) for u in [j / 10 for j in us]]; d.polygon(q, fill=('#2f6b35', '#3c8244', '#275a30')[k % 3])
    return im.filter(ImageFilter.GaussianBlur(6))


def draw_scene(i, t):
    """the scene, moved down a little (LAYOUT). A scene with a picture over the whole screen stays where it is"""
    fr = draw_scene0(i, t); d = int(LAYOUT['down'])
    if d <= 0 or any(q[0] == 'img' and q[4] == 'full' for q in SPECS[i]['items']): return fr
    if SPECS[i]['bg'].startswith('3d-'): top3 = np.asarray(frame3d(SPECS[i]['bg'][3:], int(round((t - SB[i]) * FPS))))[:d]
    a = np.asarray(fr); top = cv2.GaussianBlur(np.repeat(a[2:3], d, 0), (9, 1), 0); top = top3 if SPECS[i]['bg'].startswith('3d-') else top; out = np.concatenate([top, a[:H - d]], 0)
    if VC.REC is not None:
        f = lambda r: (r[0], r[1] + d, r[2], min(r[3] + d, max(r[3], 1040))) + tuple(r[4:]); VC.REC[:] = [f(r) for r in VC.REC]; VC.FACES[:] = [f(r) for r in VC.FACES]
    return Image.fromarray(out)


def draw_scene0(i, t):
    global ZONE, CUR
    CUR = i; sp = SPECS[i]; lt = t - SB[i]; p = lt / max(SB[i + 1] - SB[i], .1); three = sp['bg'].startswith('3d-'); VISIBLE.clear()
    if three: f3 = np.asarray(frame3d(sp['bg'][3:], int(round(lt * FPS)))); d3 = int(LAYOUT['down']); fr = Image.fromarray(np.concatenate([f3[d3:], f3[:d3]], 0)); n = sp['bg']; VISIBLE.update({'info'} if n[3:] in CHART3D else set())
    else: fr = background(sp['bg'], max(lt, 0), p, sp['z'][0], sp['z'][1], sp['cx']); n = sp['bg'].split('@')[0]; fr = ST.world(fr, sp['bg'], sp['soft'])
    keep = VC.REC
    if keep is not None: VC.FACES.clear(); VC.READ.clear()
    VC.REC = None
    for q in sp['back']: item(fr, t, q)
    VC.REC = keep
    if n == 'stage': fr.paste(crowd_layer(), (-50, int(H - 190 + math.sin(t * 3) * 6)), crowd_layer())
    feet = FEET.get(n, 930)
    under = [q for q in sp['items'] if q[0] in ('glow', 'fort', 'confetti')]; top = [q for q in sp['items'] if q[0] in ('cine', 'stamp', 'ring')]
    ZONE = None
    for q in under: item(fr, t, q)
    fu = [q for q in sp['items'] if q[0] == 'img' and q[4] == 'full' and A(q[2]) <= t < A(q[3]) + .3]; hid = any(A(q[2]) + .35 <= t < A(q[3]) for q in fu)
    if not hid: [draw_char(fr, c, t, feet) for c in sp['chars']]
    if sp['light']: fr = ST.lights(sys.modules[__name__], fr, t, sp['light'])
    fr = ST.camera(sys.modules[__name__], fr, sp, t, SB[i], SB[i + 1])
    if sp['crowd']: fr.paste(ST.crowd_front(), (-90, int(sp['crowd'] + 9 * math.sin(t * 7))), ST.crowd_front())
    if sp.get('fore') == 'leaves': lv = leaves_img(); fr.paste(lv, (int(5 * math.sin(t * 1.3)), int(6 * math.sin(t * .9))), lv)
    for q in fu: item(fr, t, q)
    for q in sp['items']:
        if q not in under and q not in top and q not in fu: ZONE = zone_of(sp, q); item(fr, t, q)
    ZONE = None
    for q in top: item(fr, t, q)
    k, zx, zy = hold_zoom(sp, i, t)
    if k > .0005: fr = zoom(fr, 1 + k, zx, zy)
    for a in sp['punch']:
        u = t - A(a)
        if 0 < u < 1.1: k = math.sin(min(u / .22, 1) * 1.5708) * (1 - ez((u - .5) / .6)); fr = zoom(fr, 1 + .035 * k, .5, .45) if k > .01 else fr
    return fr


def zone_of(sp, q):
    """items that share time with a picture stay in the middle column; decided once per item so nothing jumps"""
    z = sp.get('zone')
    if not z or q[0] not in ('p', 'ic', 'bd', 'info'): return None
    x, y = q[{'p': 2, 'ic': 2, 'bd': 3, 'info': 3}[q[0]]]
    for r in sp['items']:      # a name under its picture stays there
        if r[0] == 'img' and r[4] != 'full' and abs(x - r[5][0]) < PL.size(r[1], r[4])[0] / 2 and y > r[5][1] + PL.size(r[1], r[4])[1] / 2 - 30: return None
    if '_z' not in sp: sp['_z'] = {}
    if id(q) not in sp['_z']:
        j = {'p': 5, 'ic': 3, 'bd': 4, 'info': 4}[q[0]]; a, b = A(q[j]), A(q[j + 1]); b = 1e9 if b is None else b
        sp['_z'][id(q)] = z if any(r[0] == 'img' and a < A(r[3]) and b > A(r[2]) for r in sp['items']) else sp['wide']
    return sp['_z'][id(q)]


def scene_at(t):
    for i in range(len(SPECS)):
        if t < SB[i + 1]: return i
    return len(SPECS) - 1


TD = .24


def mix(a, b, k, kind):
    if kind == 'slide': o = int(W * ez(k)); f = Image.new('RGB', (W, H)); f.paste(a, (-o, 0)); f.paste(b, (W - o, 0)); return f
    if kind == 'up': o = int(H * ez(k)); f = Image.new('RGB', (W, H)); f.paste(a, (0, -o)); f.paste(b, (0, H - o)); return f
    if kind == 'iris': m = Image.new('L', (W // 4, H // 4), 0); r = ez(k) * 280; ImageDraw.Draw(m).ellipse((W / 8 - r, H / 8 - r, W / 8 + r, H / 8 + r), fill=255); f = a.copy(); f.paste(b, (0, 0), m.resize((W, H), Image.BILINEAR)); return f
    if kind == 'flash': w = Image.new('RGB', (W, H), (255, 250, 235)); return Image.blend(a, w, k * 1.6) if k < .5 else Image.blend(w, b, min(1, (k - .5) * 2))
    return Image.blend(a, b, k)


def render_frame(t):
    i = scene_at(t); fr = draw_scene(i, t)
    if i + 1 < len(SPECS) and t > SB[i + 1] - TD: fr = mix(fr, draw_scene(i + 1, t), clamp((t - SB[i + 1] + TD) / TD), SPECS[i + 1]['trans'])
    if cv2 is not None: fr = Image.fromarray(cv2.multiply(np.asarray(fr), _vig(), scale=1 / 255))
    else: fr = Image.fromarray((np.asarray(fr).astype(np.uint16) * _vig() // 255).astype(np.uint8))
    if t < .3: fr = Image.blend(Image.new('RGB', (W, H)), fr, t / .3)
    if t > DUR - .5: fr = Image.blend(Image.new('RGB', (W, H)), fr, clamp((DUR - t) / .5))
    return fr


sys.modules.setdefault('vid_main', sys.modules[__name__])
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        o = os.environ.get('VID_STILLS', 'stills'); os.makedirs(o, exist_ok=True)
        for a in sys.argv[2:]: render_frame(A(float(a) if a[0].isdigit() else a)).save(f'{o}/t_{A(float(a) if a[0].isdigit() else a):07.2f}.jpg', quality=90)
    elif sys.argv[1] == 'seg':
        n0, n1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]       # FRAME numbers, so chunks never lose or repeat a frame
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-threads', '1', '-pix_fmt', 'yuv420p', '-g', '48', out + '.part.mp4'], stdin=subprocess.PIPE)
        import hashlib, json; fp = {}
        for n in range(n0, n1):
            b = render_frame(n / FPS).tobytes(); p.stdin.write(b)
            if (n - n0) % FPS == 0 or n == n1 - 1: fp[n] = hashlib.md5(b).hexdigest()
        p.stdin.close()
        if p.wait(): sys.exit(1)
        os.replace(out + '.part.mp4', out)
        if len(sys.argv) > 5: json.dump({**json.loads(sys.argv[5]), 'frames': fp}, open(out + '.json', 'w'))
    elif sys.argv[1] == 'probe':        # probe DEADLINE SOFT clip.mp4 ...: does a finished clip still look the same? one frame per second is drawn again and compared
        import hashlib, json, time
        for c in sys.argv[4:]:
            if time.time() > float(sys.argv[2]): break
            q = json.load(open(c + '.json'))
            if all(hashlib.md5(render_frame(int(n) / FPS).tobytes()).hexdigest() == h for n, h in q['frames'].items()): q['soft'] = sys.argv[3]; json.dump(q, open(c + '.json', 'w')); print('same', c)
            else: os.remove(c + '.json'); print('changed', c)
