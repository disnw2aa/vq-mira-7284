"""Small sound effects, all generated here (no downloads, no copyright). The voice ALWAYS stays on top:
every sound has the same loudness, peak <= 20% of the voice level while he speaks and <= 30% in a pause, and the voice at least 14 dB louder (user rule 2027-01-01: more sounds). build() measures this and stops if it is broken.
  python3 sound.py            -> prints the sound plan and writes sound_mix.wav
In scenes.py:  SOUND['mode'] = 'off' | 'auto' | 'manual'      Snd('ding', 'T12.3')"""
import math, sys, wave
import numpy as np
SR = 48000; SPEAK, PAUSE = .20, .30; GAP = 3.6; PER_MIN = 9; FIRST = .5; NEAR = 3.6; WHOOSH = 16.0      # NEAR = pause beside a sound of the story (crowd, lorry), WHOOSH = pause between two whooshes
STORY = {'lorry': 'truck', 'bus': 'truck', 'car': 'truck'}      # a thing that is big on the screen brings its own sound
rng = np.random.default_rng(8)


def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.normal(0, 1, int(d * SR))
def band(x, lo, hi): f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def norm(x): n = min(len(x) // 4, 480); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); x[:48] *= np.linspace(0, 1, 48); return x / (np.abs(x).max() + 1e-9)


EVEN = .30
def make(n):
    x = make0(n); h = SR // 100; m = len(x) // h; r = np.sqrt((x[:m * h].reshape(m, h) ** 2).mean(1)).max(); return np.clip(x * EVEN / r, -1, 1)


def make0(n):
    if n == 'whoosh': t = tt(.55); e = np.sin(np.pi * t / .55) ** 2; return norm((band(noise(.55), 300, 1600) * (1 - t / .55) + band(noise(.55), 900, 5200) * t / .55) * e)
    if n == 'pop': t = tt(.12); return norm(np.sin(2 * np.pi * (320 * t + 2300 * t * t)) * np.exp(-t * 32))
    if n == 'ding': t = tt(1.3); return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((1046, 1, 3.6), (2093, .5, 5), (3140, .22, 8))))
    if n == 'stamp': t = tt(.35); return norm(np.sin(2 * np.pi * (95 * t - 60 * t * t)) * np.exp(-t * 17) + .5 * band(noise(.35), 200, 2600) * np.exp(-t * 55) * .6)
    if n == 'paper': t = tt(.6); e = (.35 + .65 * np.abs(np.sin(t * 37)) * np.abs(np.sin(t * 11))) * np.sin(np.pi * t / .6); return norm(band(noise(.6), 1800, 8000) * e)
    if n == 'crack': x = np.zeros(int(.8 * SR)); [x.__setitem__(slice(i, i + 2400), x[i:i + 2400] + rng.normal(0, 1, 2400) * np.exp(-np.arange(2400) / 260) * a) for i, a in ((0, 1), (4200, .6), (9000, .8), (13500, .5), (21000, .6))]; return norm(band(x, 150, 5000))
    if n == 'coins': t = tt(.9); x = np.zeros(len(t)); [x.__setitem__(slice(i, None), x[i:] + np.sin(2 * np.pi * f * t[:len(t) - i]) * np.exp(-t[:len(t) - i] * 22)) for i, f in zip(range(0, 34000, 4200), (3100, 3900, 3400, 4300, 3600, 4700, 3900, 5200, 4400))]; return norm(x)
    if n == 'tick': x = np.zeros(int(1.6 * SR)); k = np.arange(900); [x.__setitem__(slice(i, i + 900), np.sin(2 * np.pi * f * k / SR) * np.exp(-k / 130)) for i, f in ((0, 2400), (24000, 1900), (48000, 2400), (72000, 1900))]; return norm(x)
    if n == 'tada': t = tt(1.5); x = sum(np.sin(2 * np.pi * f * t + .6 * np.sin(2 * np.pi * 2 * f * t)) for f in (523, 659, 784)); g = np.where(t < .14, 1, 0) + np.where(t >= .2, np.exp(-(t - .2) * 2.4), 0); return norm(x * g)
    if n == 'rise': t = tt(1.4); return norm((np.sin(2 * np.pi * (160 * t + 190 * t * t)) * .6 + band(noise(1.4), 400, 3000) * .35) * (t / 1.4) ** 2)
    if n == 'cheer': t = tt(2.0); return norm(band(noise(2.0), 500, 2600) * (.6 + .4 * np.sin(t * 23) * np.sin(t * 7.3)) * np.sin(np.pi * t / 2) ** .7)
    if n == 'marker': t = tt(.9); return norm(band(noise(.9), 1400, 5200) * (.25 + .75 * np.clip(np.sin(t * 26) * np.sin(t * 7 + 1), 0, 1)) * np.sin(np.pi * t / .9) ** .4)
    if n == 'thud': t = tt(.4); return norm(np.sin(2 * np.pi * (70 * t - 30 * t * t)) * np.exp(-t * 11))
    if n == 'click': t = tt(.05); return norm(band(noise(.05), 1500, 7000) * np.exp(-t * 130))
    if n == 'crowd':      # many people far away, slow swells and a few claps
        m = int(4.5 * SR); t = np.arange(m) / SR; x = sum(band(rng.normal(0, 1, m), lo, hi) * (.65 + .35 * np.sin(2 * np.pi * sp * t + lo)) / np.sqrt(hi - lo) for lo, hi, sp in ((350, 700, .31), (700, 1300, .47), (1300, 2300, .7)))
        for k in rng.integers(0, m - 2500, 160): x[k:k + 2400] += band(rng.normal(0, 1, 2400), 900, 3500) * np.exp(-np.arange(2400) / 420) * rng.uniform(.3, 1.1) * x.std()
        return norm(x * np.sin(np.pi * t / 4.5) ** .6)
    if n == 'truck': t = tt(3.4); return norm((sum(np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * 3.1 * t)) / k for k, f in enumerate((62, 93, 124, 186), 1)) + band(noise(3.4), 80, 420) * 3) * ((t / 3.4) ** 1.6 * .9 + .1) * np.clip((3.4 - t) / .7, 0, 1))
    if n == 'horn': t = tt(.75); return norm(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.5 for f in (330, 415) for k in (1, 2, 3, 4)) * np.clip(np.minimum(t / .03, (.75 - t) / .12), 0, 1))
    raise ValueError(f'unknown sound {n!r}')


NAMES = ['whoosh', 'pop', 'ding', 'stamp', 'paper', 'crack', 'coins', 'tick', 'tada', 'marker', 'rise', 'cheer', 'thud', 'click', 'crowd', 'truck', 'horn']
INFO = {'coins': 'coins', 'split': 'coins', 'domino': 'thud', 'race': 'cheer', 'breaking': 'whoosh', 'paper': 'paper', 'gauge': 'rise', 'count': 'ding', 'assembly': 'ding', 'scale': 'thud', 'beforeafter': 'ding', 'cards': 'pop', 'people': 'pop', 'cal': 'paper', 'clip': 'marker', 'timeline': 'click', 'flow': 'whoosh', 'vs': 'click', 'bars': 'rise', 'cols': 'rise', 'tug': 'thud', 'chat': 'pop', 'map': 'ding', 'table': 'click', 'battery': 'rise', 'waffle': 'tick'}


def plan(V):
    """small sounds with what appears on the screen, one at a time, never in a sad scene"""
    if V.SOUND.get('mode') == 'off': return []
    man = [(V.A(a), n, v, 99) for n, a, v in V.SND]
    if V.SOUND.get('mode') == 'manual': return sorted(man)
    c = list(man)
    for i, s in enumerate(V.SPECS):
        if s['bg'].split('@')[0] == 'rain' or any(q[0] == 'ic' and q[1] == 'ribbon' for q in s['items']) or any(len(q) > 5 and (q[5] or {}).get('face') in ('sad', 'crying') for q in s['chars']): continue      # sad = silent
        if s['trans'] in ('up', 'flash') and i: c.append((V.SB[i] - .28, 'whoosh', 1, 2))
        elif i and s['trans'] != 'fade' and s['bg'].split('@')[0] != V.SPECS[i - 1]['bg'].split('@')[0] and not s['bg'].startswith('wb-'): c.append((V.SB[i] - .28, 'whoosh', .8, 1))      # the story goes to a new place
        if s.get('crowd'): c.append((V.SB[i] + .1, 'crowd', 1, 6))
        for q in s.get('back') or []:
            if q[0] == 'grow' and q[1].split(':')[-1] in STORY: c.append((V.A(q[6]) + .2, STORY[q[1].split(':')[-1]], 1, 6))
        for q in s['items']:
            k = q[0]
            if k in ('pl', 'lb', 'say', 'old') and q[4] is not None: c.append((V.A(q[4]), {'pl': 'pop', 'lb': 'click', 'say': 'pop', 'old': 'paper'}[k], 1, 2 if k != 'lb' else 1))
            elif k in ('flag', 'flagpair'): c.append((V.A(q[3]), 'whoosh', .8, 3))
            elif k == 'img': c.append((V.A(q[2]), 'paper' if q[4] == 'paper' else 'whoosh', .8, 4))
            elif k == 'ic': c.append((V.A(q[3]), 'ding' if q[1] in ('bell', 'goldkey') else 'pop', 1, 4))
            if k == 'big': c.append((V.A(q[4]), 'thud', 1, 5))
            elif k == 'stamp': c.append((V.A(q[3]) + .12, 'stamp', 1, 8))
            elif k == 'env' and len(q) > 4 and q[4]: c.append((V.A(q[4]), 'paper', 1, 9)); c.append((V.A(q[4]) + .75, 'tada', 1, 10))
            elif k == 'mystery' and len(q) > 5:
                if q[5].get('open'): c.append((V.A(q[5]['open']) + .3, 'tada', 1, 10))
                elif q[5].get('shake'): c.append((V.A(q[5]['shake']), 'click', 1, 7))
            elif k == 'fort' and len(q) > 6 and q[6]: c.append((V.A(q[6]), 'crack', 1, 9))
            elif k == 'crack': c.append((V.A(q[1]), 'crack', 1, 9))
            elif k == 'write': c.append((V.A(q[1][0][3]), 'marker', .8, 3))
            elif k == 'glass': c.append((V.A(q[2]), 'tick', 1, 5))
            elif k == 'info': P = q[2]; c.append((V.A(P['at'][-1]) if P.get('at') else V.A(q[4]) + .2, INFO.get(q[1], 'ding'), 1, 4))
    out = []; cap = max(2, round(PER_MIN * V.DUR / 60))
    far = lambda a, b: WHOOSH if a[1] == b[1] == 'whoosh' else NEAR if {a[1], b[1]} & {'crowd', 'truck', 'horn'} else GAP
    for a in sorted(c, key=lambda a: (-a[3], a[0])):
        pair = a[1] == 'tada' and any(b[1] == 'paper' and abs(b[0] - a[0]) < 1 for b in out)
        if a[3] < 99 and (len(out) >= cap and not pair or a[0] < FIRST or a[0] > V.DUR - 1 or any(abs(a[0] - b[0]) < far(a, b) for b in out) and not pair): continue
        out.append(a)
    return sorted(out)


def build(V, out, voice=None):
    import os
    with wave.open(voice or os.environ['VID_AUDIO']) as w: sr = w.getframerate(); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    n = int(len(v) * SR / sr); v = np.interp(np.arange(n) / SR, np.arange(len(v)) / sr, v); h = SR // 100; m = n // h; rms = np.sqrt((v[:m * h].reshape(m, h) ** 2).mean(1)); talk = rms > .12 * np.percentile(rms, 95); lev = np.percentile(np.abs(v[:m * h].reshape(m, h)).max(1)[talk], 75)
    talk = np.convolve(talk, np.ones(15), 'same') > 0; g = np.where(talk, SPEAK, PAUSE); g = np.minimum(g, np.convolve(np.pad(g, 10, 'edge'), np.ones(21) / 21, 'valid')); env = np.interp(np.arange(n), np.arange(m) * h, g) * lev; fxb = np.zeros(n); pl = plan(V)
    for a, name, vol, _ in pl: x = make(name) * min(vol, 1.0); i = max(0, int(a * SR)); x = x[:n - i]; fxb[i:i + len(x)] += x
    fxb = np.clip(fxb, -1, 1) * env; worst = 0; loud = lambda y: np.sqrt((y[:m * h].reshape(m, h) ** 2).mean(1)); fr = loud(fxb); ok = talk & (rms > .3 * np.percentile(rms, 95)) & (fr > 1e-6)
    margin = 20 * np.log10(np.median(rms[ok]) / fr[ok].max()) if ok.any() else 99
    print('SOUNDS', '  '.join(f'{x[1]}@{x[0]:.1f}s' for x in pl) or 'none'); print(f'voice is at least {margin:.0f} dB louder than every sound while he speaks')
    if np.abs(fxb).max() > PAUSE * lev * 1.01 or margin < 14: raise SystemExit('SOUND TOO LOUD: lower SPEAK / PAUSE in sound.py')
    y = v + fxb; k = max(1.0, np.abs(y).max() / .98)
    with wave.open(out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y / k * 32767).astype(np.int16).tobytes())
    return out


if __name__ == '__main__':
    import vid_main as V
    build(V, 'sound_mix.wav')
