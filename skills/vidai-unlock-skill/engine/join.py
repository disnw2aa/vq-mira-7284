"""Two voices: takes both recordings and the join map, checks every line, cuts each turn in the silence and joins them in order.
   python3 engine/join.py join_map.txt --girl leda.wav [leda2.wav ...] --boy brio.wav [...]        several pieces of one voice: give them in order
   --check  only check, do not join        --pause 0.8 shorter, 1.3 longer pauses        --speed-girl 1.03 --speed-boy 1.05  small speed change (0.92 to 1.08)
join_map.txt: one turn after the other, F = girl, M = boy. More lines without a number belong to the same turn. 'both' = both hosts in the frame here, 'new' = a new topic starts
   F1 both | first line          M1 | first line          F2 new | ...
Writes voiceover.wav (0.1 s gap at the start), script.txt, phrases.json, turns.json. Then plan the scenes. Do NOT run prep or sync.py after it: the times are already exact."""
import os, sys, re, json, wave, subprocess, argparse, difflib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
ap = argparse.ArgumentParser(); ap.add_argument('map'); ap.add_argument('--girl', nargs='+', required=True); ap.add_argument('--boy', nargs='+', required=True); ap.add_argument('--check', action='store_true'); ap.add_argument('--speed-girl', type=float, default=1.0); ap.add_argument('--speed-boy', type=float, default=1.0); ap.add_argument('--pause', type=float, default=1.0); ap.add_argument('--relisten', type=int, default=10); a = ap.parse_args()
OUT = {k: os.environ.get(v, d) for k, v, d in (('aud', 'VID_AUDIO', 'voiceover.wav'), ('script', 'VID_SCRIPT', 'script.txt'), ('ph', 'VID_PHRASES', 'phrases.json'))}; BASE = os.path.dirname(os.path.abspath(OUT['ph'])); NAME = {'girl': 'girl (Leda)', 'boy': 'boy (Brio)'}

# 1. the map
turns = []
for n, l in enumerate(open(a.map, encoding='utf-8-sig'), 1):
    l = l.strip()
    if not l or l.startswith(('#', '```')): continue
    m = re.match(r'^([FMfm])\s*(\d+)((?:\s+(?:both|new))*)\s*[|:]\s*(.*)$', l)
    if m: turns.append(dict(id=m[1].upper() + m[2], who='girl' if m[1].upper() == 'F' else 'boy', both='both' in m[3], new='new' in m[3], lines=[m[4]] if m[4] else []))
    elif turns: turns[-1]['lines'].append(l)
    else: sys.exit(f'ERROR line {n} of the map: the first line must start with F1 | or M1 |')
ids = [t['id'] for t in turns]; dup = {i for i in ids if ids.count(i) > 1}
if dup: sys.exit(f'ERROR these numbers are used twice: {sorted(dup)}')
for w, c in (('girl', 'F'), ('boy', 'M')):
    k = [int(i[1:]) for i in ids if i[0] == c]
    if not k: sys.exit(f'ERROR no {NAME[w]} turns in the map')
    if k != sorted(k): sys.exit(f'ERROR the {c} numbers are not in order: the voice was recorded in the order {c}1, {c}2, {c}3')
if any(not t['lines'] for t in turns): sys.exit(f"ERROR empty turns: {[t['id'] for t in turns if not t['lines']]}")
def split(lines): return [mm.group(1).strip() for l in lines for mm in re.finditer(r'([^.?!,:]+)([.?!,:]?)', l) if mm.group(1).strip()]      # the same cut as align.py
def syl(s): return max(1., sum(1 for c in s if 0x0B85 <= ord(c) <= 0x0BB9) - .7 * s.count('\u0BCD') + 6 * len(re.findall(r'\d+', s)))
def read(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def save(p, x):
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())

# 2. every voice is matched only with its own lines
bad = []; V = {}
for who in ('girl', 'boy'):
    d = f'{BASE}/voice_{who}'; os.makedirs(d, exist_ok=True); x = [np.zeros(int(.1 * SR), np.float32)]; sp = getattr(a, f'speed_{who}')
    if not .92 <= sp <= 1.08: sys.exit('ERROR speed: only 0.92 to 1.08, more sounds fake')
    for f in getattr(a, who):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR)] + (['-af', f'atempo={sp}'] if sp != 1 else []) + ['-f', 'f32le', '-'], check=True, capture_output=True).stdout; x += [np.frombuffer(raw, np.float32), np.zeros(int(.6 * SR), np.float32)]
    x = np.concatenate(x); save(d + '/voice.wav', x); mine = [t for t in turns if t['who'] == who]; open(d + '/script.txt', 'w', encoding='utf8').write('\n'.join(l for t in mine for l in t['lines']))
    print(f'--- {NAME[who]}: {len(x) / SR:.0f} s, {len(mine)} turns', flush=True); r = subprocess.run([sys.executable, HERE + '/sync.py'], env={**os.environ, 'VID_AUDIO': d + '/voice.wav', 'VID_SCRIPT': d + '/script.txt', 'VID_PHRASES': d + '/phrases.json'}, capture_output=True, text=True)
    if r.returncode and 'do not match' not in r.stdout: print(r.stdout[-600:], r.stderr[-900:]); sys.exit(1)
    if r.returncode: bad.append((who, '-', 'this audio does not fit these lines: wrong file, or the two voices are swapped'))
    P = json.load(open(d + '/phrases.json', encoding='utf8')); k = 0
    for t in mine: n = len(split(t['lines'])); t['ph'] = P[k:k + n]; k += n
    if k != len(P): sys.exit(f'ERROR {who}: {len(P)} phrases in the audio script, {k} in the map')
    V[who] = (x, P, mine)

# 3. is every line really there?
def level(x): h = SR // 100; n = len(x) // h; return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
sus = []; rate = {}
for who, (x, P, mine) in V.items():
    db = level(x); loud = db > max(-45, np.percentile(db, 90) - 26); talk = lambda s, e: float(loud[int(s * 100):max(int(s * 100) + 1, int(e * 100))].sum()) / 100
    sec = np.array([talk(p['start'], p['end']) / syl(p['text']) for p in P]); med = float(np.median(sec)); rate[who] = 1 / med
    for p, q in zip(P, sec): 
        hole = max([v[1] - u[2] for u, v in zip(p['words'], p['words'][1:])] + [0]); quiet = ~loud[int(p['start'] * 100):int(p['end'] * 100)]; run = max([len(g) for g in ''.join('1' if v else '0' for v in quiet).split('0')] + [0]) / 100
        if q < .5 * med or q > 1.7 * med and talk(p['start'], p['end']) > 1.2 or max(hole, run) > .45 or p.get('match', 1) < .15: sus.append((who, p, f'length {q / med:.1f} x normal, sureness {p.get("match", 1):.0%}', talk(p['start'], p['end']) - syl(p['text']) * med if run > .35 else 0.))
    ed = [(0, P[0]['start'])] + [(u['end'], v['start']) for u, v in zip(P, P[1:])] + [(P[-1]['end'], len(x) / SR)]
    for i, (s, e) in enumerate(ed):
        if e - s > .7 and talk(s, e) > .7: bad.append((who, next((t['id'] for t in mine if P[min(i, len(P) - 1)] in t['ph']), '-'), f'{talk(s, e):.1f} s of extra speech that is not in the script, at {s:.1f} s of this voice'))
wrong = {w for w, (x, P, mine) in V.items() if sum(s[0] == w for s in sus) > max(3, .3 * len(P))}; [bad.append((w, '-', 'most lines do not fit: wrong file, or the two voices are swapped')) for w in wrong]
if [s for s in sus if s[0] not in wrong]:      # only the doubtful lines are heard again and written down
    print(f'{len(sus)} doubtful lines, listening again to {min(len(sus), a.relisten)}', flush=True)
    def whisper(c, M=[]):                         # fallback
        if not M:
            try: from faster_whisper import WhisperModel
            except ImportError: subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'faster-whisper'], check=True); from faster_whisper import WhisperModel
            M.append(WhisperModel(os.environ.get('VID_WHISPER', 'deepdml/faster-whisper-large-v3-turbo-ct2'), device='cpu', compute_type='int8', cpu_threads=os.cpu_count()))
        return ' '.join(g.text for g in M[0].transcribe(c, language=os.environ.get('VID_LANG', 'ta'), beam_size=1, temperature=0., condition_on_previous_text=False, without_timestamps=True, max_new_tokens=200)[0]).strip()
    def hear(c):                                  # main: TinyASR, without the script, so that it writes only what it hears
        try: sys.path.insert(0, HERE); import tiny_words; save(f'{BASE}/clip.wav', np.repeat(c, 3)); return ' '.join(w[2] for w in tiny_words.words(f'{BASE}/clip.wav', None, os.environ.get('VID_LANG', 'ta'), quiet=True))
        except Exception: return whisper(c)
    sk = lambda s: ''.join(c for c in s if 0x0B95 <= ord(c) <= 0x0BB9)
    for who, p, why, more in sorted(sus, key=lambda q: (-q[3] > -.7, q[1].get('match', 1)))[:a.relisten]:
        if who in wrong: continue
        x, P, mine = V[who]; i = P.index(p); u, v = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; s, e = max(0, u['start'] - .1), v['end'] + .1; clip = x[int(s * SR):int(e * SR)][::3].copy()
        heard = hear(clip); want, got = sk(p['text']), sk(heard)
        hit = sum(b.size for b in difflib.SequenceMatcher(None, want, got, autojunk=False).get_matching_blocks() if b.size >= 2) / max(1, len(want))
        exp = sum(len(sk(o['text'])) for o in {id(o): o for o in (u, p, v)}.values())
        if os.environ.get('VID_DEBUG'): print('   ', p['i'], round(hit, 2), len(got), exp, round(more, 2))
        if hit >= .5 and (len(got) > 1.3 * exp + 4 or more > 1 or more > .7 and len(got) > 1.08 * exp): bad.append((who, next(t['id'] for t in mine if p in t['ph']), f'near "{p["text"][:50]}": about {max(more, 0):.1f} s more speech than the script, a line may be spoken twice. It hears: "{heard[:120]}"'))
        if hit < .5: bad.append((who, next(t['id'] for t in mine if p in t['ph']), f'"{p["text"][:60]}": {why}. It hears: "{heard[:90]}"'))
f, m = rate['girl'], rate['boy']; print(f'speed: girl {f:.1f}, boy {m:.1f} letters a second' + (f'. The {"girl" if f > m else "boy"} is {max(f, m) / min(f, m) - 1:.0%} faster' if max(f, m) / min(f, m) > 1.12 else ', they fit together'))
print(f'LISTEN AND RECORD AGAIN ({len(bad)}):' if bad else 'all lines are there'); [print(f'  {NAME[w]}  {i}  {t}') for w, i, t in bad]
if a.check: sys.exit(1 if bad else 0)

# 4. same loudness, cut in the silence, join
def lufs(f): m = re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr); return float(m[-1]) if m else -20.
out = [np.zeros(int(.1 * SR), np.float32)]; pos = .1; ALL = []; T = []; gain = {w: 10 ** ((-17 - lufs(f'{BASE}/voice_{w}/voice.wav')) / 20) for w in V}
for n, t in enumerate(turns):
    x, P, mine = V[t['who']]; i = mine.index(t); s, e = t['ph'][0]['start'], t['ph'][-1]['end']; lo = mine[i - 1]['ph'][-1]['end'] if i else 0; hi = mine[i + 1]['ph'][0]['start'] if i + 1 < len(mine) else len(x) / SR
    c0 = max(s - .05, (lo + s) / 2 if i else 0); c1 = min(e + .10, (e + hi) / 2 if i + 1 < len(mine) else hi)
    if i + 1 < len(mine) and hi - e < .06: print(f"  {t['id']}: no silence before {mine[i + 1]['id']}, the cut may be heard")
    top = .40 * a.pause; keep = [[c0, c0]]      # long silences inside a turn become a small gap
    for u, v in zip(t['ph'], t['ph'][1:]):
        if v['start'] - u['end'] > top + .05: keep[-1][1] = u['end'] + top * .6; keep.append([v['start'] - top * .4, 0])
    keep[-1][1] = c1; first = len(ALL) + 1; ps = pos; seg = []
    for q0, q1 in keep:
        y = x[int(q0 * SR):int(q1 * SR)].copy() * gain[t['who']]; k = min(int(.008 * SR), len(y) // 4); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); seg.append((q0, q1, ps - q0)); out.append(y); ps += len(y) / SR
    for p in t['ph']: off = next(o for q0, q1, o in seg if q0 - .02 <= p['start'] < q1); ALL.append({**p, 'i': len(ALL) + 1, 'start': round(p['start'] + off, 2), 'end': round(p['end'] + off, 2), 'words': [(w[0], round(w[1] + off, 2), round(w[2] + off, 2)) for w in p['words']]})
    T.append(dict(id=t['id'], who=t['who'], both=t['both'], new=t['new'], first=first, last=len(ALL), start=ALL[first - 1]['start'], end=ALL[-1]['end'])); pos = ps
    # the whole silence between two voices, 0.15 s of it is already in the cuts
    if n + 1 < len(turns): last = t['lines'][-1].rstrip(); g = max(0, (.36 if turns[n + 1]['new'] else .30 if last.endswith('...') else .15 if last.endswith('?') else .20) * a.pause - .15); out.append(np.zeros(int(g * SR), np.float32)); pos += int(g * SR) / SR
out.append(np.zeros(int(.3 * SR), np.float32)); z = np.concatenate(out); pk = np.abs(z).max(); z = np.where(np.abs(z) > .8, np.sign(z) * (.8 + .16 * np.tanh((np.abs(z) - .8) / .16)), z) if pk > .8 else z
save(OUT['aud'], z); open(OUT['script'], 'w', encoding='utf8').write('\n'.join(l for t in turns for l in t['lines'])); json.dump(ALL, open(OUT['ph'], 'w', encoding='utf8'), ensure_ascii=False); json.dump(T, open(f'{BASE}/turns.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(f'JOINED {len(z) / SR:.1f} s, {len(T)} turns, {len(ALL)} phrases'); [print(f"  {t['id']:4} {int(t['start'] // 60)}:{t['start'] % 60:04.1f} - {int(t['end'] // 60)}:{t['end'] % 60:04.1f}  phrases {t['first']}-{t['last']}{'  BOTH' if t['both'] else ''}") for t in T]
sys.exit(1 if bad else 0)
