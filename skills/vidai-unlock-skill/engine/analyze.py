"""Quality gate. Run before every render:  python3 analyze.py [step=0.5] [first_phrase ...]
Prints ERROR lines (must be 0) and WARN lines (fix unless there is a reason)."""
import sys, re, collections, os
import vid_core as VC, vid_main as V
step = float(sys.argv[1]) if len(sys.argv) > 1 else .5; only = {int(x) for x in sys.argv[2:]}; WITH = any(q[0] == 'img' for s in V.SPECS for q in s['items'])
res = collections.defaultdict(list); mix = collections.Counter(); ERR = []; WRN = []; thin = collections.defaultdict(float)
def body(r): return r[4] not in ('char',)
AREA = collections.defaultdict(float); LOWT = {}; HIGHT = {}; FACE = {}; DARK = collections.defaultdict(list)      # new checks 2026-12-31: text too low, text over a face, screen too dark
import numpy as np, vid_story as ST
t = .25
while t < V.DUR - .3:
    i = V.scene_at(t); p = V.SPECS[i]['p']
    if not only or p in only:
        VC.REC = []; fr_ = V.draw_scene(i, t); R = VC.REC; VC.REC = None; mix['picture' if 'picture' in V.VISIBLE else 'info' if 'info' in V.VISIBLE else 'cartoon'] += 1; edge = t < V.SB[i + 1] - .35 and t > V.SB[i] + .2
        if edge:
            DARK[p].append(float(np.asarray(fr_.convert('L').resize((160, 90))).mean()))
            for r in VC.READ:
                if r[4].startswith('info '): AREA[p] = max(AREA[p], (r[2] - r[0]) * (r[3] - r[1]) / (1920 * 1080))
                if r[1] < 90 and not r[4].startswith('tag'): HIGHT[(p, r[4])] = min(HIGHT.get((p, r[4]), 999), r[1])
                if r[3] > ST.SAFE + 4: LOWT.setdefault((p, r[4]), (t, r[3]))
                for f in VC.FACES:
                    if min(r[2], f[2]) - max(r[0], f[0]) > 10 and min(r[3], f[3]) - max(r[1], f[1]) > 10: FACE.setdefault((p, r[4], f[4]), t)
            for a in range(len(R)):
                for b in range(a + 1, len(R)):
                    x, y = R[a], R[b]
                    if 'full' in (x[4], y[4]): continue
                    if 'stamp' in (x[4], y[4]) and 'char' not in (x[4], y[4]): continue
                    if min(x[2], y[2]) - max(x[0], y[0]) > 8 and min(x[3], y[3]) - max(x[1], y[1]) > 8: res[(p, x[4] + ' x ' + y[4], tuple(int(v) for v in x[:4]), tuple(int(v) for v in y[:4]))].append(t)
            for r in R:
                if r[4] != 'full' and (r[0] < 20 or r[2] > 1900 or r[1] < 15 or r[3] > 1050): res[(p, 'OFF SCREEN ' + r[4], tuple(int(v) for v in r[:4]), '')].append(t)
        if t > V.SB[i] + 1.0 and edge:
            area = sum((r[2] - r[0]) * (r[3] - r[1]) for r in R if body(r)) / (1920 * 1080)
            if sum(r[4] == 'char' for r in R) < 2 and area < (.012 if V.SPECS[i]['bg'].startswith('wb-') else .03): thin[p] += step
    t += step
for (p, k, a, b), v in sorted(res.items(), key=lambda q: q[1][0]):
    if k == 'OFF SCREEN char' and len(v) < 3: continue      # walking in or out
    (WRN if k == 'char x char' and len(v) <= 2 else ERR).append(f'scene {p}: {k} {a} {b}  t={v[0]:.1f}..{v[-1]:.1f}')
for (p, k), (t_, y_) in LOWT.items(): ERR.append(f'scene {p}: TEXT TOO LOW, {k} ends at y {y_:.0f} (limit {ST.SAFE}): the time line of YouTube hides it, move it up  t={t_:.1f}')
for (p, k), y_ in HIGHT.items(): (ERR if y_ < 75 else WRN).append(f'scene {p}: TEXT TOO HIGH, {k} starts at y {y_:.0f} (limit 90): hard to read at the very top, put its middle at y 150 or lower')      # user rule 2027-01-02
for (p, k, f), t_ in FACE.items(): ERR.append(f'scene {p}: TEXT OVER A FACE, {k} covers {f}  t={t_:.1f}')
for p, v in DARK.items():
    m_ = sum(v) / len(v)
    if m_ < 90: (ERR if m_ < 78 else WRN).append(f'scene {p}: SCREEN TOO DARK, {m_:.0f} (at least 90): use a brighter place or time of day')
for w in sorted(VC.WARN): ERR.append(w)
for p, s in thin.items():
    if s >= 1 and not next(x for x in V.SPECS if x['p'] == p)['bg'].startswith('3d-'): ERR.append(f'scene {p}: EMPTY SCREEN for {s:.1f} s (nothing beside the characters)')
# --- blank moments, empty charts, size of the leaders (user rules 2027-01-01)
SPAN = {'pl': (4, 5), 'lb': (4, 5), 'big': (4, 5), 'word': (4, 5), 'say': (4, 5), 'old': (4, 5), 'p': (5, 6), 'info': (4, 5), 'img': (2, 3), 'ic': (3, 4), 'bd': (4, 5), 'mystery': (3, 4), 'flag': (3, 4), 'flagpair': (3, 4), 'flagrow': (3, 4), 'fort': (4, 5), 'stamp': (3, 4), 'tag': (2, 3), 'write': (2, 3), 'env': (2, 3), 'glass': (2, 3)}
_s = []
for i, s in enumerate(V.SPECS):
    a, b = V.SB[i], V.SB[i + 1]; iv = [(a, b) for q in s['back'] if q[0] == 'grow']
    for q in s['items'] + [q for q in s['back'] if q[0] != 'grow']:
        if q[0] not in SPAN: continue
        x, y = (V.A(q[j]) if len(q) > j and q[j] is not None else None for j in SPAN[q[0]]); iv.append((a if x is None else x, b if y is None else y))
        if q[0] == 'info' and q[2].get('at') and V.A(q[2]['at'][0]) - (x or a) > 1.2: (ERR if V.A(q[2]['at'][0]) - (x or a) > 2.5 else WRN).append(f'scene {s["p"]}: EMPTY CHART for {V.A(q[2]["at"][0]) - (x or a):.1f} s: {q[1]} is on the screen before anything is in it. Start it later and show something else of the line first')
    c = a
    for x, y in sorted(iv) + [(b, b)]:
        if x - c > .9 and len(s['chars']) < 4 and not (s['bg'].startswith('3d-') and x - c < 3): (ERR if x - c > 1.5 else WRN).append(f'scene {s["p"]}: BLANK for {x - c:.1f} s from t={c:.1f}: only people and the place. Put a chart, icon or text there from the spoken words')
        c = max(c, y)
    z = [q[5]['scale'] for q in s['chars'] if q[0] != 'host' and len(q) > 5 and q[5].get('scale')]
    if z: _s.append(max(z) <= 1.2)
if len(_s) > 5: print(f'LEADER SIZE  like the host in {sum(_s) / len(_s):.0%} of their scenes, bigger in the others   target about half and half')
if len(_s) > 5 and not .3 <= sum(_s) / len(_s) <= .7: WRN.append(f'leaders are as small as the host in {sum(_s) / len(_s):.0%} of their scenes: about half (LD(..., shot=\'same\')), big in the other half')
_c = [(s['p'], sum(len(q) > 2 and q[2] == 'clap' for q in s['chars'])) for s in V.SPECS]; _c = [q for q in _c if q[1]]; _a = sum(q[0] == 'applause' for q in V.SND)
if len(_c) > 2 or any(n > 1 for _, n in _c): ERR.append(f'TOO MUCH CLAPPING: people clap in scenes {", ".join(str(p) for p, _ in _c)}. At most 2 scenes, one person each (user rule 2027-01-01)')
if _a > 1: ERR.append(f'TOO MUCH CLAPPING: {_a} applause sounds, at most 1')
# --- no long stretch without an infographic (user rule 2027-01-01)
_g = sorted((V.A(q[4]) if q[0] == 'info' else V.A(q[2]) if q[0] == 'write' else V.A(q[3]), (lambda z: V.SB[i + 1] if z is None else min(V.SB[i + 1], V.A(z)))(q[5] if q[0] == 'info' else q[3] if q[0] == 'write' else q[4])) for i, s in enumerate(V.SPECS) for q in s['items'] if q[0] in ('info', 'write') or q[0] == 'mystery' and len(q) > 5 and q[5].get('open'))
_e = max([p['end'] for p in V.PH]); _c0 = 0.0
for x, y in _g + [(_e, _e)]:
    lim = 20 if _c0 < 120 else 30
    if x - _c0 > lim - 6 and not only and V.DUR > 300: (ERR if x - _c0 > lim else WRN).append(f'NO INFOGRAPHIC from {int(_c0 // 60)}:{int(_c0 % 60):02d} to {int(x // 60)}:{int(x % 60):02d} ({x - _c0:.0f} s, limit {lim} s): show the spoken facts there as a split, steps, before/after, cards, count, list, map or a board')
    _c0 = max(_c0, y)
# --- rhythm, host, backgrounds
def anchors(o):
    if isinstance(o, str):
        if V.RX.match(o): yield V.A(o)
    elif isinstance(o, dict):
        for v in o.values(): yield from anchors(v)
    elif isinstance(o, (list, tuple)):
        for v in o: yield from anchors(v)
bgs = collections.Counter(); SMALLC = []
PLAIN = set('stage emptystage rally partyground partyoffice pressmeet hotelstage news newspaper paper wall corkboard maptable assembly countinghall counting polling city road forkroad smalltown oldchennai emptystreet village villagehall sunburst board blueprint'.split())      # places of every political story. Every other place needs a word in the script
for i, s in enumerate(V.SPECS):
    if only and s['p'] not in only: continue
    a, b = V.SB[i], V.SB[i + 1]; ev = sorted({a, b} | {x for x in anchors([s['items'], s['chars'], s['punch'], s.get('back') or []]) if a <= x <= b}); n = s['bg'].split('@')[0]; bgs[n] += b - a
    for x, y in zip(ev, ev[1:]):
        if y - x > 5: WRN.append(f'scene {s["p"]}: SLOW, nothing new for {y - x:.1f} s from t={x:.1f}')
    if not any(c[0] == 'host' for c in s['chars']) and not s['chars'] and not any(q[0] == 'img' for q in s['items']): WRN.append(f'scene {s["p"]}: no host, no people and no picture')
    if i and V.SPECS[i - 1]['bg'].split('@')[0] == n: (ERR if i > 1 and V.SPECS[i - 2]['bg'].split('@')[0] == n else WRN).append(f'scene {s["p"]}: same background "{n}" in neighbouring scenes: 2 are fine when people, size or time of day change, never 3')
    if n not in PLAIN and not n.startswith(('wb-', '3d-')):      # the place must come from the words (user rule 2027-01-01)
        last = V.SPECS[i + 1]['p'] - 1 if i + 1 < len(V.SPECS) else len(V.PH); near = ' '.join(str(V.PH[k - 1].get('text', '')) for k in range(max(1, s['p'] - 2), min(len(V.PH), last + 2) + 1)); words = [w for w, b_ in V._ns['PLACES_IN_SCRIPT'].items() if n in (b_ if isinstance(b_, (list, tuple)) else [str(b_).split('@')[0]])] + ([s['why']] if s.get('why') else [])
        if not any(w in near for w in words): ERR.append(f'scene {s["p"]}: BACKGROUND DOES NOT FIT THE WORDS: "{n}". Use a place that the line is about, or write why=\'word\' with the word of this line that means the place')
    if [q for q in s['items'] if q[0] == 'ic' and q[1] == 'bubble']: ERR.append(f'scene {s["p"]}: an empty "..." bubble says nothing: use say with real words, or leave it out')
    lone = [q for q in s['items'] if q[0] == 'info'] and all(c[0] in ('host', 'girl', 'boy') for c in s['chars']) and not any(q[0] in ('img', 'ic', 'mystery', 'fort') for q in s['items'])
    if lone and 0 < AREA.get(s['p'], 0) < .2: SMALLC.append(s['p'])
tot = sum(bgs.values()) or 1
for n, lim in [(k, .10 if k in ('wall', 'paper', 'sunburst', 'blueprint') else .25) for k in bgs]:
    if bgs[n] / tot > lim and tot > 60: ERR.append(f'background "{n}" is used {bgs[n] / tot:.0%} of the time (limit {lim:.0%})')
want = min(8, max(1, int(tot / 60)))
if len(bgs) < want: WRN.append(f'only {len(bgs)} different backgrounds, use at least {want}')
if len(SMALLC) > max(1, .08 * len(V.SPECS)): WRN.append(f'scenes {SMALLC}: only the host and a small chart, the screen looks empty: make the chart bigger or put the leader or the object beside it')
if not only and tot > 60:      # viewers clicked to see the main people
    fp = min([(V.SB[i] if len(c) < 5 or c[4] is None else V.A(c[4])) for i, s in enumerate(V.SPECS) for c in s['chars'] if c[0] not in ('host', 'girl', 'boy')] + [V.A(q[2]) for s in V.SPECS for q in s['items'] if q[0] == 'img'] + [999])
    if fp > 3: ERR.append(f'HOOK: the main people come at {fp:.0f} s: show them in the first 3 seconds')
# --- one secret from the start to the end
def secrets():
    for s in V.SPECS:
        for q in s['items']:
            if q[0] == 'mystery': o = q[5] if len(q) > 5 else {}; yield V.A(q[3]), q[1], V.A(o.get('open')), o.get('hint'), o.get('reveal')
            elif q[0] == 'env': yield V.A(q[2]), 'envelope', V.A(q[4]) if len(q) > 4 else None, None, q[5] if len(q) > 5 else None
if not only and (tot > 120 or V.MYSTERY):
    sec = sorted(secrets(), key=lambda q: q[0]); ops = [q for q in sec if q[2] is not None]; D = V.DUR; my = V.MYSTERY
    if not my.get('question') or not my.get('answer'): ERR.append("MYSTERY is not filled: MYSTERY.update(question='S3', answer='S80', text='...') = where the voice asks the big question and where it answers it")
    if not sec: ERR.append('MYSTERY: no secret object in this video (mystery box envelope photo door jigsaw)')
    else:
        print('MYSTERY     ', sec[0][1], ' shown at', ' '.join(f'{q[0]:.0f}s' for q in sec), ' opens at', ' '.join(f'{q[2]:.0f}s' for q in ops) or 'never')
        if sec[0][0] > 25: ERR.append(f'MYSTERY: the object comes in at {sec[0][0]:.0f} s, it must be there in the first 25 s')
        if len({q[1] for q in sec}) > 1: ERR.append('MYSTERY: use the same object from start to end')
        if not ops: ERR.append('MYSTERY: the question is never answered: open the object at the end')
        else:
            if len(ops) > 1: ERR.append('MYSTERY: the object opens more than once')
            if ops[0][2] < .7 * D: ERR.append(f'MYSTERY: it opens at {ops[0][2]:.0f} s, that is too early: open it in the last 30% of the video')
            if not ops[0][4]: ERR.append('MYSTERY: it opens without an answer: write reveal')
            if my.get('answer') and abs(ops[0][2] - V.A(my['answer'])) > 8: ERR.append('MYSTERY: it opens far away from the moment the voice gives the answer')
            back = [q for q in sec[1:] if q[2] is None and q[0] > sec[0][0] + 15]; need = 0 if D < 90 else 1 if D < 240 else 2 if D < 600 else 3
            if len(back) < need: ERR.append(f'MYSTERY: it comes back {len(back)} times in the middle, use {need}, each time with a new hint')
            h = [q[3] for q in back if q[3]]
            if len(set(h)) < len(h): ERR.append('MYSTERY: the same hint is used twice')
            if len(h) < len(back) and any(True for q in sec if q[1] != 'envelope'): WRN.append('MYSTERY: a return without a hint')
hf = [f for s in V.SPECS for c in s['chars'] if c[0] in ('host', 'girl', 'boy') and len(c) > 5 for f in [c[5].get('face', 'normal')] + [q[1] for q in c[5].get('faces', [])]]
if not only and tot > 30:
    first = [c[5] for c in V.SPECS[0]['chars'] if c[0] in ('host', 'girl', 'boy') and len(c) > 5]
    if not any(e.get('face', 'normal') != 'normal' or any(V.A(q[0]) < 3 for q in e.get('faces', [])) for e in first): WRN.append('HOOK: the host has no strong emotion in the first 3 seconds')
    if len(set(hf)) < (4 if tot > 150 else 2): WRN.append(f'the host uses only {len(set(hf))} different faces: change the face with the story')
# --- light zoom and big boxes: only where they help
sz = [s.get('cam') == 'slow' for s in V.SPECS]; nb = sum(q[0] == 'big' for s in V.SPECS for q in s['items'])
for i, s in enumerate(V.SPECS):
    if sz[i] and any(q[0] in ('info', 'write') for q in s['items']): ERR.append(f'scene {s["p"]}: cam=\'slow\' with a chart, map or board: it must stand still to be read')
    if i and sz[i] and sz[i - 1]: ERR.append(f'scene {s["p"]}: cam=\'slow\' two scenes in a row')
if V.DUR > 60 and not only:
    print(f'LIGHT ZOOM {sum(sz)} of {len(sz)} scenes ({sum(sz) / len(sz):.0%}, about 15-28%)   BIG BOXES {nb} (at most 5)')
    if not .10 <= sum(sz) / len(sz) <= .30: WRN.append(f'light zoom in {sum(sz) / len(sz):.0%} of the scenes: about 1 of 4 is best, for a long talk, a sad or serious line, or the wait before an answer')
    tk = collections.Counter(q[0] for s in V.SPECS for q in s['items'] if q[0] in ('pl', 'lb', 'big', 'word', 'say', 'old')); print('TEXT STYLES', '  '.join(f'{k} x{v}' for k, v in tk.most_common()))
    gold = V._ns.get('gold'); old = [any(q[0] == 'tag' or q[0] == 'p' and q[3] == gold for q in s['items']) for s in V.SPECS]; print(f'YELLOW HEADINGS in {sum(old)} of {len(old)} scenes (at most 1 of 5)')      # user rule 2027-01-01: not one colour and style in the full video
    if sum(old) > max(1, .2 * len(old)): ERR.append(f'the old yellow heading (tag, p gold) is in {sum(old) / len(old):.0%} of the scenes, at most 20%: use pl lb word say old, or no heading when the picture is clear')
    for i in range(1, len(old)):
        if old[i] and old[i - 1]: ERR.append(f'scene {V.SPECS[i]["p"]}: yellow heading two scenes in a row')
    if V.DUR > 300 and len(tk) < 5: ERR.append(f'only {len(tk)} of the 6 text styles are used: use at least 5 (pl lb big word say old)')
    main = {k: v for k, v in tk.items() if k != 'lb'}; top = max(main, key=main.get) if main else None
    if top and sum(main.values()) >= 10 and main[top] / sum(main.values()) > .55: WRN.append(f'text style {top} is {main[top] / sum(main.values()):.0%} of the main texts: mix more, about half at most')
    run = 0
    for s in V.SPECS:
        st = {q[0] for q in s['items'] if q[0] in tk} - {'lb'}
        if len(st) > 2: WRN.append(f'scene {s["p"]}: {len(st)} text styles in one scene: 1 or 2 are enough')
        run = run + 1 if st == {'pl'} else 0
        if run == 4: WRN.append(f'scene {s["p"]}: the dark box 4 scenes in a row: use word, say or old where it fits')
    if nb > 5: ERR.append(f'{nb} big boxes: at most 5, or they are not special')
# --- wide, middle, close: not always zoomed in
def shot(s):
    sc = [max((q[5] or {}).get('scale', 1) if len(q) > 5 else 1, 2.15 if len(q) > 5 and (q[5] or {}).get('shot') == 'close' else 0) for q in s['chars']]
    if any(q[0] == 'img' and q[4] == 'full' for q in s['items']): return 'wide'
    if sc and max(sc) >= 1.8: return 'close'
    if any(q[0] in ('info', 'write', 'img') for q in s['items']): return 'middle'
    return 'wide' if len(sc) + sum(q[0] in ('ic', 'fort', 'glass', 'env', 'mystery', 'flag', 'flagrow', 'grow') for q in list(s['items']) + list(s.get('back') or [])) + 2 * bool(s.get('crowd')) >= 3 or (s.get('cam') or ' ')[0] == 'wide' else 'middle'
if V.DUR > 60 and not only:
    sm = [shot(s) for s in V.SPECS]; mt = collections.Counter()
    for i, k in enumerate(sm): mt[k] += (V.SB[i + 1] - V.SB[i]) / V.SB[-1]
    print('SHOT MIX ', '  '.join(f'{k} {mt[k]:.0%}' for k in ('wide', 'middle', 'close')), '  target about 40 / 40 / 20')
    if mt['wide'] < .25: WRN.append(f'wide shots fill only {mt["wide"]:.0%}: show the whole place with 3 or more people or things more often (about 40%)')
    if mt['close'] > .30: WRN.append(f'close shots fill {mt["close"]:.0%}: too zoomed in, about 20% is best')
    for i in range(2, len(sm)):
        if sm[i] == sm[i - 1] == sm[i - 2] == 'close': ERR.append(f'scene {V.SPECS[i]["p"]}: 3 close shots in a row: make one of them wide')
# --- the host, the charts and the pictures change their place
import vid_place as PL
def bucket(x): return 'left' if x < 780 else 'right' if x > 1140 else 'middle'
def hostplace(s): c = next((c for c in s['chars'] if c[0] == 'host'), None); return 'voice only' if c is None else 'both' if sum(q[0] == 'host' for q in s['chars']) > 1 else bucket(c[1]) + ('' if c[5].get('shot', 'normal') == 'normal' else ' ' + c[5]['shot'])
def infoplace(s):
    if s.get('zone'): return bucket(sum(s['zone']) / 2) if any(q[0] in ('info', 'write') for q in s['items']) else None
    xs = [q[3][0] for q in s['items'] if q[0] == 'info'] or [sum(o[2][0] for o in q[1]) / len(q[1]) for q in s['items'] if q[0] == 'write']; return bucket(sum(xs) / len(xs)) if xs else None
if not only and len(V.SPECS) > 3:
    hp = [hostplace(s) for s in V.SPECS]; ip = [(s['p'], infoplace(s)) for s in V.SPECS]; ip = [q for q in ip if q[1]]; imgs = [(s['p'], q[4], bucket(q[5][0])) for s in V.SPECS for q in s['items'] if q[0] == 'img' and not (q[4] == 'duo' and q[5][0] not in (985, 935))]
    print('HOST PLACES ', '  '.join(f'{k} x{v}' for k, v in collections.Counter(hp).most_common())); print('CHART PLACES', '  '.join(f'{k} x{v}' for k, v in collections.Counter(q[1] for q in ip).most_common()))
    if imgs: print('PICTURES    ', '  '.join(f'{a} {b}' for _, a, b in imgs))
    for i in range(2, len(hp)):
        if hp[i].split()[0] == hp[i - 1].split()[0] == hp[i - 2].split()[0]: ERR.append(f'scene {V.SPECS[i]["p"]}: the host is in the same place ({hp[i].split()[0]}) 3 scenes in a row: use side=\'R\', another x or a voice-only scene')
    for i in range(2, len(ip)):
        if ip[i][1] == ip[i - 1][1] == ip[i - 2][1]: ERR.append(f'scene {ip[i][0]}: charts are in the same place ({ip[i][1]}) 3 times in a row: use side=\'R\' or the middle')
    for i in range(1, len(imgs)):
        if imgs[i][1:] == imgs[i - 1][1:]: ERR.append(f'scene {imgs[i][0]}: picture has the same style and place ({imgs[i][1]} {imgs[i][2]}) as the one before')
    if len(imgs) >= 5 and len({q[1] for q in imgs}) < 4: ERR.append('pictures use fewer than 4 styles: mix card duo tv paper round full')
    alone = sum(h == 'voice only' and not s['chars'] for h, s in zip(hp, V.SPECS))
    if alone > max(1, .2 * len(hp)): WRN.append(f'{alone} scenes with nobody on screen: at most 20%')
    if tot > 60:      # the host is the face of the channel
        on = [(V.SB[i], V.SB[i + 1]) for i, h in enumerate(hp) if h != 'voice only']; sh = sum(b - a for a, b in on) / tot; print(f'HOST on screen {sh:.0%} of the time   target about half (40-70%)')
        if not .40 <= sh <= .80: WRN.append(f'the host is on screen {sh:.0%} of the time: about half is best')
        for x, y in zip([(0, 0)] + on, on + [(tot, tot)]):
            if y[0] - x[1] > 35: WRN.append(f'the host is away for {y[0] - x[1]:.0f} s from t={x[1]:.0f}: bring the host back within 20-30 s')
    if tot > 60:
        ex = [c[5] for s in V.SPECS for c in s['chars'] if c[0] == 'host']; act = sum(('move' in e) + bool(e.get('enter')) for e in ex)
        if act < tot / 60: WRN.append(f'the host walks or enters only {act} times: use move or enter about once a minute')
        if not {'close', 'small'} & {e.get('shot') for e in ex}: WRN.append('the host always has the same size: use shot=\'close\' or shot=\'small\' sometimes')
    for s in V.SPECS:
        for q in s['items']:
            if q[0] == 'img' and q[4] == 'full' and PL.tile(q[1]).width < 1200: WRN.append(f'scene {s["p"]}: full-screen picture {q[1]} is not from the wide set: it is shown in the middle on a soft background')
# --- two voices
if V.TURNS and not only:
    sec = 0
    for i, s in enumerate(V.SPECS):
        h = [c for c in s['chars'] if c[0] == 'host']; e = V.SPECS[i + 1]['p'] - 1 if i + 1 < len(V.SPECS) else len(V.PH); sp = {q['who'] for q in V.TURNS if q['first'] <= e and q['last'] >= s['p']}; both = len(h) > 1; sec += (V.SB[i + 1] - V.SB[i]) * both
        if not both and h and len(sp) > 1: ERR.append(f'scene {s["p"]}: the other voice starts inside this scene but only one host is in the frame: start a new scene at the turn, or use *DUO()')
        if both and any(q[0] in ('info', 'write', 'img') and not (q[0] == 'img' and q[4] == 'full') for q in s['items']) and all(c[5].get('scale', 1) > 1 for c in h) and sum(abs(a[1] - b[1]) for a in h[:1] for b in h[1:]) < 1100 and min(c[1] for c in h) > 500: WRN.append(f'scene {s["p"]}: two hosts and a chart: is there room?')
    print(f'TWO VOICES   {len(V.TURNS)} turns   both in the frame {sec / tot:.0%} of the time')
    if tot > 60 and not .15 <= sec / tot <= .45: WRN.append(f'both hosts are in the frame {sec / tot:.0%} of the time: about 30% is best, only where it fits')
# --- nobody and no place from the script may be skipped
import vid_people as VP, vid_bg as VBG
used = {c[0] for s in V.SPECS for c in s['chars']}; places = {s['bg'].split('@')[0] for s in V.SPECS}; pp, pl = V._ns['PEOPLE_IN_SCRIPT'], V._ns['PLACES_IN_SCRIPT']
if not only:
    if not pp and not pl: WRN.append('PEOPLE_IN_SCRIPT and PLACES_IN_SCRIPT are empty: list every person and place of the script there')
    for who, look in pp.items():
        if look not in VP.PEOPLE: ERR.append(f'PERSON MISSING: {who} needs the look "{look}": make it with man() or folk()')
        elif look not in used: ERR.append(f'PERSON SKIPPED: {who} ("{look}") is in the script but in no scene')
    looks = collections.Counter(pp.values()); [ERR.append(f'{v} people share the same look "{k}": give each one a different look') for k, v in looks.items() if v > 1]
    for where, bg in pl.items():
        if bg.split('@')[0] not in places: ERR.append(f'PLACE SKIPPED: {where} (background "{bg}") is in the script but in no scene')
    import vid_flags as VFL
    fl = {k for s in V.SPECS for k in VFL.used(s['items'])}
    for who, f in V._ns['FLAGS_IN_SCRIPT'].items():
        try: ok = VFL.key(f) in fl
        except ValueError as e: ERR.append(f'FLAG MISSING: {who}: {e}'); continue
        q = VFL.key(f)
        if isinstance(q, str) and q in VFL.PARTY and q not in VFL.VS.SYM: ERR.append(f'SYMBOL MISSING: {who} ("{f}"): look its latest election symbol up on the web and draw it with newsym()')
        if not ok: ERR.append(f'FLAG SKIPPED: {who} ("{f}") is in the script but in no scene')

    def words(o):
        if isinstance(o, str): yield o.split(':')[0]
        elif isinstance(o, (dict, list, tuple)):
            for v in (o.values() if isinstance(o, dict) else o): yield from words(v)
    seen = {w for s in V.SPECS for w in words(s['items'])} | {w for s in V.SPECS for c in s['chars'] for w in words(c)} | places | {str(VP.PEOPLE[k].get('prop')) for k in used if k in VP.PEOPLE}
    for what, o in V._ns['OBJECTS_IN_SCRIPT'].items():
        if o not in seen: ERR.append(f'OBJECT SKIPPED: {what} ("{o}") is in the script but in no scene: use the icon, make it with newicon(), or put it in a hand')
    sig = collections.defaultdict(set)
    for k in used | set(pp.values()):
        if k in VP.PEOPLE and not (k in VP.ALIAS and VP.PEOPLE[k]['dress'] and k not in used): L = VP.PEOPLE[k]; sig[tuple(str(L.get(x)) for x in ('style', 'dress', 'c1', 'stache', 'beard', 'glasses', 'hair'))].add(k)
    for v in sig.values():
        if len(v) > 1: ERR.append(f'these people look the same: {", ".join(sorted(v))}')
# --- bigger charts, pictures on both sides, 3D (user rules 2027-01-02)
if not only and tot > 120:
    _ar = sorted(AREA.values()); _sd = [('L' if x < 860 else 'R' if x > 1060 else 'M') for s in V.SPECS for q in s['items'] if q[0] == 'img' and q[4] not in ('full', 'duo') for x in [q[5][0]]]; print('PICTURE SIDES', ' '.join(_sd) or 'none')
    if _ar: m_ = _ar[len(_ar) // 2]; print(f'CHART SIZE   middle {m_:.0%} of the screen (target 28% or more), small ones: ' + (', '.join(f'scene {p} {v:.0%}' for p, v in AREA.items() if v < .18) or 'none'))
    if _ar and m_ < .28: (ERR if m_ < .24 else WRN).append(f'CHARTS TOO SMALL: the middle chart fills {m_:.0%} of the screen, at least 28%: scale 1.25 to 1.35, a wider w, the host with shot=\'small\', some charts alone on the full screen')
    if len(_sd) > 4 and max(_sd.count('L'), _sd.count('R')) > .7 * len(_sd): ERR.append(f'PICTURES ON ONE SIDE: {_sd.count("L")} left, {_sd.count("R")} right: change the side (a fifth value (430, 520) with the host at x 1580, or side=\'R\')')
    if any(a == b == c != 'M' for a, b, c in zip(_sd, _sd[1:], _sd[2:])): WRN.append('three pictures one after the other on the same side: change the side')
    _3 = [(V.SB[i], V.SB[i + 1] - V.SB[i]) for i, s in enumerate(V.SPECS) if s['bg'].startswith('3d-')]; _t3 = sum(x[1] for x in _3); print(f'3D TIME      {_t3:.0f} s in {len(_3)} scenes (target {.24 * V.DUR:.0f} to {.3 * V.DUR:.0f} s)')
    if _t3 < .2 * V.DUR: WRN.append(f'only {_t3:.0f} s of 3D: he wants more, about a quarter of the video (guide section 5c)')
    _g3 = [0] + [x[0] for x in _3] + [V.DUR]; _w3 = max(b - a for a, b in zip(_g3, _g3[1:]))
    if _3 and _w3 > 120: WRN.append(f'{_w3:.0f} s without a 3D scene: spread them over the full video')
dr = [(s['p'], c[5].get('dress', 'normal')) for s in V.SPECS for c in s['chars'] if c[0] == 'host' and len(c) > 5]; print('OPENING DRESS', dr[0][1] if dr else '-'); print('DRESSES', '  '.join(f'{k} x{v}' for k, v in collections.Counter(d for _, d in dr).most_common()), '  changes:', sum(a[1] != b[1] for a, b in zip(dr, dr[1:])))
_dt = collections.Counter()
for a, s in enumerate(V.SPECS):
    for d in {c[5].get('dress', 'normal') for c in s['chars'] if c[0] == 'host' and len(c) > 5}: _dt[d] += V.SB[a + 1] - V.SB[a]
_all = sum(_dt.values()) or 1; print('DRESS TIME', '  '.join(f'{k} {v / _all:.0%}' for k, v in _dt.most_common()), '  limits: normal 25%, any dress 35%')
if V.HOST.get('dress', 'auto') == 'auto' and V.DUR > 180:
    if _dt['normal'] / _all > .25: ERR.append(f"the blue normal dress fills {_dt['normal'] / _all:.0%} of the video (at most 25%): plan HOST['dress_parts']")
    for k, v in _dt.items():
        if k != 'normal' and v / _all > .35: ERR.append(f'dress {k} fills {v / _all:.0%} of the video (at most 35%)')
if V.HOST.get('dress_max', 15) and sum(a[1] != b[1] for a, b in zip(dr, dr[1:])) > 15: WRN.append('more than 15 dress changes: take some dress=... out of the scenes')
# --- reading time (user rule 2026-12-26): nothing may go before people can read it
SMALL = {'count', 'waffle', 'gauge', 'people', 'cal', 'tug', 'range', 'thermo', 'battery', 'donut'}; hold = []; LEN = []
def quick(p, what, got, need): (ERR if got < .9 * need else WRN).append(f'scene {p}: TOO QUICK, {what} stays {got:.1f} s, needs {need:.1f} s')
for i, s in enumerate(V.SPECS):
    a, b = V.SB[i], V.SB[i + 1]; hook = a < 20; end = b > V.DUR - 15; LEN.append(b - a); has = False; nt = 0
    out = lambda x: b if x is None else min(b, V.A(x))
    for q in s['items']:
        if q[0] in ('info', 'write'):
            has = True; got = out(q[5] if q[0] == 'info' else q[3]) - V.done_at(q); hold.append(got); name = 'board' if q[0] == 'write' else q[1]
            need = 1.5 if hook else 3 if q[0] == 'write' else 2.5 if q[1] in SMALL or len(q[2].get('at', [])) <= 2 else 3.5; quick(s['p'], f'{name} after it is complete', got, need) if got < need else None
        elif q[0] in ('p', 'tag', 'pl', 'lb', 'big', 'word', 'say', 'old'):
            t0, t1 = (q[5], q[6]) if q[0] == 'p' else (q[4], q[5]) if q[0] in ('pl', 'lb', 'big', 'word', 'say', 'old') else (q[2], q[3]); got = out(t1) - V.A(t0); need = 1.3 if hook or end else 2 if len(str(q[1]).split()) <= 3 else 3; nt += 1; quick(s['p'], f'text "{q[1]}"', got, need) if got < need else None
    if b - a < 6 and not hook and not end: (ERR if b - a < 5 else WRN).append(f'scene {s["p"]}: only {b - a:.1f} s long, join it with the next one (at least 6 s)')
    if b - a > (16 if has else 12): WRN.append(f'scene {s["p"]}: {b - a:.1f} s in one place is long: give it a new picture, face or a mark, or cut it')
    if nt > 5: WRN.append(f'scene {s["p"]}: {nt} texts, at most 4 and a heading')
print(f'SPEED  {len(LEN)} scenes, middle length {sorted(LEN)[len(LEN) // 2]:.1f} s   finished charts stay (middle) {sorted(hold)[len(hold) // 2]:.1f} s, shortest {min(hold):.1f} s' if hold else f'SPEED  {len(LEN)} scenes')
print('PEOPLE', ', '.join(sorted(used)), '  FRESH BACKGROUNDS', ', '.join(VBG.CUSTOM) or 'none')
# --- language mix: whole words, numbers do not count
ta = en = 0
for s in VC.TEXTS:
    for w in re.findall(r'[^\s·•/|=+,.:;!?()"\'₹%-]+', s):
        if re.search('[\u0b80-\u0bff]', w): ta += 1
        elif re.search('[A-Za-z]', w): en += 1
r = ta / max(ta + en, 1); print(f'TEXT MIX  Tamil {r:.0%}  English {1 - r:.0%}  ({ta}+{en} words)   target 75 / 25')
if ta + en > 25 and not .68 <= r <= .85: ERR.append(f'Tamil share is {r:.0%}: must be 68-85%')
n = sum(mix.values()) or 1; print('SCREEN TIME ', '  '.join(f'{k} {mix[k] / n:.0%}' for k in ('info', 'picture', 'cartoon')), '  target', '50 / 10 / 40' if WITH else '50 / 0 / 50')
if not only and tot > 60:
    if WITH and mix['picture'] / n > .13: ERR.append(f'pictures are on screen {mix["picture"] / n:.0%} of the time: target 11%, limit 13%')
    pics = {q[1] for s in V.SPECS for q in s['items'] if q[0] == 'img'}
    print(f'PICTURES {len(pics)} different, {len({q[1] for s, a in zip(V.SPECS, V.SB) if a < 120 for q in s["items"] if q[0] == "img"})} in the first 2 minutes   SHOTS {len(V.SPECS) / tot * 60:.1f} in a minute, about 7')
    if WITH and tot > 690 and len(pics) < 14: WRN.append(f'only {len(pics)} pictures: a video of 12 minutes or more has about 20')
    if tot > 300 and not 6.3 <= len(V.SPECS) / tot * 60 <= 8.2: WRN.append(f'{len(V.SPECS) / tot * 60:.1f} shots in a minute: about 7 is best')
    if len(pics) > 20: ERR.append(f'{len(pics)} pictures: the limit is 20 (2 sets)')
    ps = [any(q[0] == 'img' for q in s['items']) for s in V.SPECS]; [WRN.append(f'scene {V.SPECS[i]["p"]}: two picture scenes back to back') for i in range(1, len(ps)) if ps[i] and ps[i - 1]]
    if not .47 <= mix['info'] / n <= .60: ERR.append(f'infographics are on screen {mix["info"] / n:.0%} of the time: target is 50%, at least 47% (user rule 2027-01-01)')
    kinds = collections.Counter('board writing' if q[0] == 'write' else q[1] for s in V.SPECS for q in s['items'] if q[0] in ('info', 'write')); need = min(12, max(3, int(tot / 40))); print('INFOGRAPHICS', '  '.join(f'{k} x{v}' for k, v in kinds.most_common()))
    if len(kinds) < need: ERR.append(f'only {len(kinds)} different infographic types: use at least {need}')
    for k, v in kinds.items():
        if v > max(3, tot / 100): WRN.append(f'infographic "{k}" is used {v} times: choose a different type for some of them')
print('BACKGROUNDS ', '  '.join(f'{k} {v / tot:.0%}' for k, v in bgs.most_common()))
for e in ERR: print('ERROR', e)
for w in WRN: print('WARN ', w)
print(f'total errors {len(ERR)}   warnings {len(WRN)}'); sys.exit(1 if ERR else 0)
