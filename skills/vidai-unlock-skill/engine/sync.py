"""Exact timings: hears the audio with TinyASR (main, tiny_words.py) or fast Whisper (fallback, by itself) and ties every script word to the moment it is spoken.
   python3 engine/sync.py            writes phrases.json (start, end and word times). whisper_words.json keeps the result
TinyASR needs seconds. When it fails or does not hear a big piece, fast Whisper does the work as before; STT=whisper forces it.
Fallback: uses the installed faster-whisper and the cached model. Installs or downloads only what is missing, once.
The script is known, so Whisper does not write the words again (slow, and it drops Tamil words): it only finds WHEN each
script word is spoken. About 6 s of work for 12 s of audio on 2 cores, no graphics card needed."""
import os, sys, json, re, wave, hashlib, subprocess, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.environ.get('VID_AUDIO', 'voiceover.wav'); OUT = os.environ.get('VID_PHRASES', 'phrases.json')
MODEL = os.environ.get('VID_WHISPER', 'deepdml/faster-whisper-large-v3-turbo-ct2'); LANG = os.environ.get('VID_LANG', 'ta')
CACHE = os.path.join(os.path.dirname(os.path.abspath(OUT)), 'whisper_words.json')

# 1. old method first: phrases, silences and a fallback for words Whisper did not catch
subprocess.run([sys.executable, os.path.join(HERE, 'align.py')], check=True, stdout=subprocess.DEVNULL)
PH = json.load(open(OUT, encoding='utf8'))

# 2. find every script word in the audio, window by window (kept in whisper_words.json: the same work is never done twice)
script = '|'.join(p['text'] for p in PH); key = hashlib.md5(open(AUD, 'rb').read() + script.encode()).hexdigest() + MODEL
W = None; HEARD = 1.
if os.path.exists(CACHE):
    c = json.load(open(CACHE, encoding='utf8')); W = c['words'] if c.get('key') in ((key,) if os.environ.get('STT') == 'whisper' else (key, key + 'tiny')) else None
if W is None:                                     # main: TinyASR
    try:
        sys.path.insert(0, HERE); import tiny_words; t0 = time.time()
        R = tiny_words.timed(AUD, [w[0] for p in PH for w in p['words']], LANG); W = []; k = 0
        for p in PH:
            r = R[k:k + len(p['words'])]; k += len(r); h = sum(u[2] for u in r) / len(r); q = 1 if h >= .5 else .2      # a phrase that was hardly heard is shown as doubtful below
            W.append([(u[0], u[1], round(u[2] * q, 3)) for u in r] if h > 0 else [None] * len(r))
        json.dump(dict(key=key + 'tiny', words=W), open(CACHE, 'w', encoding='utf8')); print(f'made with: TinyASR, {time.time() - t0:.0f} s')
    except Exception as e: W = None; HEARD = getattr(e, 'heard', 1.); print('TinyASR did not work:', e, '-> fast Whisper, the old tool', flush=True)
if W is None:
    try: from faster_whisper import WhisperModel; print('faster-whisper: already installed')
    except ImportError:
        print('faster-whisper: missing, installing once'); subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'faster-whisper'], check=True)
        from faster_whisper import WhisperModel
    from faster_whisper.tokenizer import Tokenizer
    kw = dict(device='cpu', compute_type='int8', cpu_threads=os.cpu_count())
    try: M = WhisperModel(MODEL, local_files_only=True, **kw); print('fast model: already here')
    except Exception: print('fast model: not here, downloading once'); M = WhisperModel(MODEL, **kw)
    tk = Tokenizer(M.hf_tokenizer, M.model.is_multilingual, task='transcribe', language=LANG); t0 = time.time()
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', AUD, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); W = [None] * len(PH); n = [len(tk.encode(' ' + p['text'])) for p in PH]; i = 0
    while i < len(PH):                            # one phrase of overlap on both sides: a wrong first guess at the edge does no harm
        a = max(0, i - 1); j = i + 1
        while j < len(PH) and PH[min(j + 1, len(PH) - 1)]['end'] - PH[a]['start'] < 24 and sum(n[a:j + 2]) < 400: j += 1
        z = min(len(PH), j + 1); q0 = max(0, PH[a]['start'] - .25); q1 = min(len(y) / 16000, PH[z - 1]['end'] + .25)
        f = M.feature_extractor(y[int(q0 * 16000):int(q1 * 16000)]); nf = min(f.shape[1], 3000); f = np.pad(f[:, :3000], ((0, 0), (0, max(0, 3000 - f.shape[1]))))
        got = M.find_alignment(tk, [tk.encode(' ' + ' '.join(p['text'] for p in PH[a:z]))], M.encode(f), nf)[0]
        # letters back to script words
        T = []
        for w in got:
            s = w['word'].replace(' ', ''); T += [(w['start'] + (w['end'] - w['start']) * k / max(1, len(s)), w['start'] + (w['end'] - w['start']) * (k + 1) / max(1, len(s)), w['probability']) for k in range(len(s))]
        pos = 0
        for k in range(a, z):
            r = []
            for w in PH[k]['words']:
                m = len(w[0]); u = T[pos:pos + m]; pos += m
                r.append((round(float(u[0][0]) + q0, 3), round(float(u[-1][1]) + q0, 3), round(float(np.mean([v[2] for v in u])), 3)) if u else None)
            if i <= k < j: W[k] = r
        print(f'  {q1:.0f} of {len(y) / 16000:.0f} s', flush=True); i = j
    json.dump(dict(key=key, words=W), open(CACHE, 'w', encoding='utf8')); print(f'found in {time.time() - t0:.0f} s')
    print('made with: fast Whisper (fallback)')


# 3. silences: phrase edges snap to where the voice really starts and stops
with wave.open(AUD) as wf: sr = wf.getframerate(); x = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
h = sr // 200; q = len(x) // h; db = 20 * np.log10(np.sqrt((x[:q * h].reshape(q, h) ** 2).mean(1)) + 1e-9)
quiet = np.concatenate([[0], (db < max(-45, min(-32, np.percentile(db, 90) - 26))).astype(int), [0]]); ed = np.diff(quiet)
gaps = [(s * .005, e * .005) for s, e in zip(np.where(ed == 1)[0], np.where(ed == -1)[0]) if (e - s) * .005 >= .08]
on = np.array([e for s, e in gaps] or [0.]); off = np.array([s for s, e in gaps] or [len(x) / sr])
def snap(t, arr, r): k = np.abs(arr - t).argmin(); return float(arr[k]) if abs(arr[k] - t) <= r else t

def voiced(t, top):                               # Whisper puts a word that follows a pause at the START of the pause: move it to where the voice begins
    for s, e in gaps:
        if s - .12 <= t < e and e < top: return e
    return t
def unvoiced(t, low):
    for s, e in gaps:
        if low < s < t <= e + .12: return s
    return t
# 4. phrase and word times
moved = []; weak = []
for i, p in enumerate(PH):
    r = W[i]; os_ = p['start']; p['match'] = round(float(np.mean([u[2] for u in r if u] or [0])), 2)
    if any(u is None for u in r) or r[-1][1] - r[0][0] < .06 * len(r): weak.append(i); p['_w'] = 1; continue
    st = snap(voiced(r[0][0], r[-1][1]), on, .2); en = max(snap(unvoiced(r[-1][1], st), off, .2), st + .12)
    r = [(voiced(u[0], u[1] + .3), u[1], u[2]) for u in r]
    bd = [st] + [min(max(u[0], st + .02), en) for u in r[1:]] + [en]
    for k in range(1, len(bd)): bd[k] = max(bd[k], bd[k - 1] + .02)
    p['start'], p['end'] = round(st, 2), round(bd[-1], 2); p['words'] = [(w[0], round(bd[k], 2), round(bd[k + 1], 2)) for k, w in enumerate(p['words'])]
    moved.append((abs(st - os_), i))
def skel(w): return [c for c in w if 0x0B85 <= ord(c) <= 0x0BB9]
# phrases Whisper did not catch (numbers, very short words): fit them between their neighbours
def put(p, s, e):
    c = np.cumsum([0] + [len(skel(w[0])) or 1 for w in p['words']]); c = s + (e - s) * c / c[-1]
    p['start'], p['end'] = round(s, 2), round(e, 2); p['words'] = [(w[0], round(c[k], 2), round(c[k + 1], 2)) for k, w in enumerate(p['words'])]
i = 0
while i < len(PH):
    if not PH[i].get('_w'): i += 1; continue
    j = i
    while j < len(PH) and PH[j].get('_w'): j += 1
    lo = PH[i - 1]['end'] if i else 0.0; hi = PH[j]['start'] if j < len(PH) else len(x) / sr
    parts = []; c0 = lo                             # spoken pieces between the neighbours
    for s, e in [g_ for g_ in gaps if g_[1] > lo and g_[0] < hi] + [(hi, hi)]:
        if s - c0 >= .08: parts.append((c0, s))
        c0 = max(c0, e)
    if all(lo - .1 <= p['start'] and p['end'] <= hi + .1 for p in PH[i:j]): i = j; continue      # the old times fit here
    if not parts: parts = [(lo, max(hi, lo + .12 * (j - i)))]
    if len(parts) == j - i: spans = parts
    else:
        L = [sum(len(skel(w[0])) or 1 for w in p['words']) for p in PH[i:j]]; c = np.cumsum([0] + L); A, Z = parts[0][0], parts[-1][1]; spans = [(A + (Z - A) * c[k] / c[-1], A + (Z - A) * c[k + 1] / c[-1]) for k in range(j - i)]
    for p, sp in zip(PH[i:j], spans): put(p, *sp)
    i = j
for a_, b_ in zip(PH, PH[1:]):                    # keep the order
    if b_['start'] < a_['end']:
        mid = max(a_['start'] + .1, min((a_['end'] + b_['start']) / 2, b_['end'] - .05)); a_['end'] = b_['start'] = round(mid, 2)
        a_['words'] = [(w, min(s, mid), min(e, mid)) for w, s, e in a_['words']]; b_['words'] = [(w, max(s, mid), max(e, mid)) for w, s, e in b_['words']]
for p in PH: p.pop('_w', 0)
json.dump(PH, open(OUT, 'w', encoding='utf8'), ensure_ascii=False)

# 5. report
sc = float(np.mean([p['match'] for p in PH])); print(f'phrases {len(PH)}   found {len(PH) - len(weak)}   fitted between neighbours {len(weak)}   sureness {sc:.0%}')
mv = np.array([v for v, _ in moved] or [0]); print(f'corrected against the old method: average {mv.mean():.2f} s, biggest {mv.max():.2f} s, {int((mv > .3).sum())} phrases were more than 0.3 s wrong')
low = [p for p in PH if p['match'] < .12]
if low: print('LISTEN to these lines: the voice may say something else than the script')
for p in low[:25]: print(f"  {p['i']}  {int(p['start'] // 60)}:{p['start'] % 60:05.2f}  sureness {p['match']:.0%}  {p['text'][:50]}")
bad = [p for p in PH if p['end'] - p['start'] < .1]
if bad: print('TOO SHORT, probably not in the audio:', [p['i'] for p in bad][:20])
last = len(x) / sr - PH[-1]['end']; print(f'last phrase ends {last:.2f} s before the audio ends')
if sc < .15 or sc < .4 and HEARD < .3 or len(weak) > len(PH) * .3: print('ERROR: audio and script do not match. Wrong script, wrong audio or missing piece. Do not plan scenes yet.'); sys.exit(1)
