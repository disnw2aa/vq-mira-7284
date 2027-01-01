"""Small sound effects, all generated here (no downloads, no copyright). The voice ALWAYS stays on top:
peak of an effect <= 10% of the voice level while he speaks and <= 18% in a pause. build() measures this and stops if it is broken.
  python3 sound.py            -> prints the sound plan and writes sound_mix.wav
In scenes.py:  SOUND['mode'] = 'off' | 'auto' | 'manual'      Snd('ding', 'T12.3')"""
import math, sys, wave
import numpy as np
SR = 48000; SPEAK, PAUSE = .20, .30; GAP = 5.2; PER_MIN = 6.8; FIRST = .5; NEAR = 5.2; WHOOSH = 75.0      # NEAR = pause beside a sound of the story (crowd, lorry), WHOOSH = pause between two whooshes
STORY = {'lorry': 'truck', 'bus': 'truck', 'car': 'truck'}      # a thing that is big on the screen brings its own sound
rng = np.random.default_rng(8)


def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.normal(0, 1, int(d * SR))
def band(x, lo, hi): f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def norm(x): n = min(len(x) // 4, 480); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); x[:48] *= np.linspace(0, 1, 48); return x / (np.abs(x).max() + 1e-9)


EVEN = .25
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
    nt = lambda t, a, f, k, h=(1, .35, .12): np.where(t > a, sum(v * np.sin(2 * np.pi * f * (j + 1) * (t - a)) for j, v in enumerate(h)) * np.exp(-np.clip(t - a, 0, 9) * k), 0)
    if n == 'wood': t = tt(.5); return norm(nt(t, 0, 523, 13, (1, 0, 0, .3)) + .8 * nt(t, .11, 659, 13, (1, 0, 0, .3)))
    if n == 'bubble': t = tt(.55); return norm(sum(np.where((t > a) & (t < a + .13), np.sin(2 * np.pi * (f * (t - a) + 1900 * (t - a) ** 2)) * np.sin(np.pi * np.clip((t - a) / .13, 0, 1)), 0) for a, f in ((0, 300), (.15, 420), (.3, 560))))
    if n == 'harp': t = tt(1.5); return norm(sum(nt(t, j * .07, f, 4.5) for j, f in enumerate((392, 440, 523, 587, 659, 784, 1046))))
    if n == 'swish': t = tt(.32); return norm(band(noise(.32), 2200, 7500) * np.sin(np.pi * t / .32) ** 3)
    if n == 'pluck': t = tt(.9); return norm(nt(t, 0, 196, 6, (1, .6, .4, .25, .15)) + .7 * nt(t, .14, 294, 6, (1, .6, .4, .25)))
    if n == 'flap': t = tt(.9); return norm(band(noise(.9), 150, 1500) * np.clip(np.sin(2 * np.pi * 7 * t), 0, 1) ** 2 * (1 - t / .9))
    if n == 'tap': t = tt(.35); return norm(nt(t, 0, 820, 60, (1, .5)) + .8 * nt(t, .14, 760, 60, (1, .5)))
    if n == 'slide': t = tt(.6); return norm(np.sin(2 * np.pi * (900 * t - 560 * t * t)) * np.sin(np.pi * t / .6) ** 1.5)
    if n == 'sparkle': t = tt(1.1); return norm(sum(nt(t, a, f, 9, (1, .2)) * v for a, f, v in ((0, 2093, 1), (.09, 2637, .8), (.2, 3136, .7), (.33, 2349, .6), (.47, 3520, .5))))
    if n == 'bass': t = tt(.9); return norm(nt(t, 0, 98, 5, (1, .5, .25)))
    if n == 'flute': t = tt(.8); return norm((np.where(t < .3, np.sin(2 * np.pi * 587 * t), np.sin(2 * np.pi * 784 * t)) + .04 * band(noise(.8), 1000, 4000)) * np.sin(np.pi * t / .8) ** .7)
    if n == 'zip': t = tt(.4); return norm(band(noise(.4), 1200, 6500) * (np.sin(2 * np.pi * (40 * t + 70 * t * t)) > 0) * np.sin(np.pi * t / .4))
    if n == 'gavel': t = tt(.9); k = lambda u: np.where(u > 0, (np.sin(2 * np.pi * 310 * u) + .6 * np.sin(2 * np.pi * 610 * u) + .4 * np.sin(2 * np.pi * 130 * u)) * np.exp(-np.clip(u, 0, 9) * 34), 0); return norm(k(t) + .9 * k(t - .33))
    if n == 'shutter': x = np.zeros(int(.3 * SR)); [x.__setitem__(slice(i, i + 1900), x[i:i + 1900] + band(rng.normal(0, 1, 1900), lo, 9000) * np.exp(-np.arange(1900) / 330) * a) for i, lo, a in ((0, 1800, 1), (5200, 900, .8))]; return norm(x)
    if n == 'ring': t = tt(1.5); g = ((t % .75) < .42) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 22 * t))); return norm(band((np.sin(2 * np.pi * 1180 * t) + np.sin(2 * np.pi * 1480 * t)) * g, 300, 5000))
    if n == 'type': x = np.zeros(int(1.3 * SR)); [x.__setitem__(slice(i, i + 1100), x[i:i + 1100] + band(rng.normal(0, 1, 1100), 900, 6000) * np.exp(-np.arange(1100) / 130) * a) for i, a in zip((0, 6200, 11000, 18500, 23800, 30100, 37500, 43000, 55000), (1, .7, .9, .6, 1, .7, .8, .6, 1))]; return norm(x)
    if n == 'thunder': t = tt(2.6); return norm((band(noise(2.6), 35, 190) * 1.5 + band(noise(2.6), 150, 700) * .4 * np.exp(-t * 3)) * (1 - np.exp(-t * 14)) * np.exp(-t * 1.3) * (.75 + .25 * np.sin(t * 9)))
    if n == 'temple': t = tt(2.4); return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((392, 1, 1.5), (790, .6, 2), (1068, .5, 2.6), (1610, .3, 3.5), (2240, .18, 5))))
    if n == 'heart': t = tt(1.7); k = lambda a, v: np.where(t > a, np.sin(2 * np.pi * (68 * (t - a) - 24 * (t - a) ** 2)) * np.exp(-np.clip(t - a, 0, 9) * 15), 0) * v; return norm(k(0, 1) + k(.24, .7) + k(.95, 1) + k(1.19, .7))
    if n == 'applause': m = int(2.4 * SR); x = np.zeros(m); [x.__setitem__(slice(k, k + 1500), x[k:k + 1500] + band(rng.normal(0, 1, 1500), 800, 4200) * np.exp(-np.arange(1500) / 260) * rng.uniform(.3, 1)) for k in rng.integers(0, m - 1600, 230)]; return norm(x * np.sin(np.pi * np.arange(m) / m) ** .5)
    if n == 'drum': t = tt(1.3); x = np.zeros(len(t)); [x.__setitem__(slice(int(a * SR), None), x[int(a * SR):] + v * (np.sin(2 * np.pi * (f * t[:len(t) - int(a * SR)] - 30 * t[:len(t) - int(a * SR)] ** 2)) * np.exp(-t[:len(t) - int(a * SR)] * 13))) for a, f, v in ((0, 150, .7), (.16, 150, .6), (.32, 190, .8), (.56, 105, 1))]; return norm(x)
    if n == 'chime': t = tt(1.6); return norm(sum(np.where(t > a, np.sin(2 * np.pi * f * (t - a)) * np.exp(-np.clip(t - a, 0, 9) * 4), 0) for a, f in ((0, 784), (.13, 988), (.26, 1318))))
    if n == 'glass': t = tt(.9); return norm(band(noise(.9), 2500, 11000) * np.exp(-t * 16) + sum(np.where(t > a, np.sin(2 * np.pi * f * (t - a)) * np.exp(-np.clip(t - a, 0, 9) * 20) * .35, 0) for a, f in ((.02, 3300), (.1, 4700), (.19, 3900), (.27, 5600), (.4, 4300))))
    if n == 'no': t = tt(.7); g = (t < .22) + ((t > .3) & (t < .66)); return norm(band(sum(np.sin(2 * np.pi * np.where(t < .26, 233, 185) * k * t) / k for k in (1, 2, 3, 4)) * g, 100, 2500))
    if n == 'door': t = tt(.9); return norm(np.where(t < .5, band(noise(.9), 300, 1100) * .22 * np.sin(np.pi * np.clip(t / .5, 0, 1)) * (.5 + .5 * np.sin(t * 90)), 0) + np.where(t > .5, np.sin(2 * np.pi * 85 * (t - .5)) * np.exp(-np.clip(t - .5, 0, 9) * 18), 0))
    if n == 'click': t = tt(.05); return norm(band(noise(.05), 1500, 7000) * np.exp(-t * 130))
    if n == 'crowd':      # many people far away, slow swells and a few claps
        m = int(4.5 * SR); t = np.arange(m) / SR; x = sum(band(rng.normal(0, 1, m), lo, hi) * (.65 + .35 * np.sin(2 * np.pi * sp * t + lo)) / np.sqrt(hi - lo) for lo, hi, sp in ((350, 700, .31), (700, 1300, .47), (1300, 2300, .7)))
        for k in rng.integers(0, m - 2500, 160): x[k:k + 2400] += band(rng.normal(0, 1, 2400), 900, 3500) * np.exp(-np.arange(2400) / 420) * rng.uniform(.1, .35) * x.std()
        return norm(x * np.sin(np.pi * t / 4.5) ** .6)
    if n == 'truck': t = tt(3.4); return norm((sum(np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * 3.1 * t)) / k for k, f in enumerate((62, 93, 124, 186), 1)) + band(noise(3.4), 80, 420) * 3) * ((t / 3.4) ** 1.6 * .9 + .1) * np.clip((3.4 - t) / .7, 0, 1))
    if n == 'horn': t = tt(.75); return norm(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.5 for f in (330, 415) for k in (1, 2, 3, 4)) * np.clip(np.minimum(t / .03, (.75 - t) / .12), 0, 1))
    raise ValueError(f'unknown sound {n!r}')


NAMES = ['whoosh', 'pop', 'ding', 'stamp', 'paper', 'crack', 'coins', 'tick', 'tada', 'marker', 'rise', 'cheer', 'thud', 'click', 'crowd', 'truck', 'horn', 'gavel', 'shutter', 'ring', 'type', 'thunder', 'temple', 'heart', 'applause', 'drum', 'chime', 'glass', 'no', 'door', 'wood', 'bubble', 'harp', 'swish', 'pluck', 'flap', 'tap', 'slide', 'sparkle', 'bass', 'flute', 'zip']
POOL = {'text': ['wood', 'swish', 'pluck', 'bubble', 'flute', 'tap', 'harp', 'zip', 'sparkle', 'bass', 'slide', 'pop', 'chime'], 'pic': ['shutter', 'paper', 'swish', 'harp'], 'flag': ['flap', 'whoosh'], 'thing': ['ding', 'sparkle', 'wood', 'pluck', 'slide', 'pop'], 'chart': ['rise', 'marker', 'drum', 'type', 'harp', 'pluck', 'bass', 'flute', 'tick']}
AGAIN = 75.0      # the same sound waits at least this long (user rule 2027-01-01: the same pop again and again is annoying)
INFO = {'coins': 'coins', 'split': 'coins', 'domino': 'thud', 'race': 'cheer', 'breaking': 'whoosh', 'paper': 'paper', 'gauge': 'rise', 'count': 'ding', 'assembly': 'ding', 'scale': 'thud', 'beforeafter': 'ding', 'cards': 'pop', 'people': 'pop', 'cal': 'paper', 'clip': 'marker', 'timeline': 'click', 'flow': 'whoosh', 'vs': 'click', 'bars': 'rise', 'cols': 'rise', 'tug': 'thud', 'chat': 'pop', 'map': 'ding', 'table': 'click', 'battery': 'rise', 'waffle': 'tick'}


def plan(V):
    """few sounds on the biggest moments only, never in a sad scene"""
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
            if k in ('pl', 'lb', 'say', 'old', 'word') and q[4] is not None: c.append((V.A(q[4]), 'text', 1, 2 if k != 'lb' else 1))
            elif k in ('flag', 'flagpair'): c.append((V.A(q[3]), 'flag', 1, 3))
            elif k == 'img': c.append((V.A(q[2]), 'pic', 1, 4))
            elif k == 'ic': c.append((V.A(q[3]), 'thing', 1, 4))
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
            elif k == 'info': P = q[2]; c.append((V.A(P['at'][-1]) if P.get('at') else V.A(q[4]) + .2, 'chart', 1, 4))
    out = []; cap = max(2, round(PER_MIN * V.DUR / 60)); used = {}
    near = lambda n, a: any(abs(a - x) < AGAIN for x in used.get(n, []))
    for a in sorted(c, key=lambda a: (-a[3], a[0])):
        pair = a[1] == 'tada' and any(b[1] == 'paper' and abs(b[0] - a[0]) < 1 for b in out)
        if a[3] < 99 and (len(out) >= cap and not pair or a[0] < FIRST or a[0] > V.DUR - 1 or any(abs(a[0] - b[0]) < GAP for b in out) and not pair): continue
        n = a[1]
        if n in POOL:      # a different sound every time: the one that was used least, and not near its last use
            free = [x for x in POOL[n] if not near(x, a[0])]
            if not free: continue
            n = min(free, key=lambda x: (len(used.get(x, [])), POOL[a[1]].index(x)))
        elif a[3] < 99 and near(n, a[0]): continue
        used.setdefault(n, []).append(a[0]); out.append((a[0], n) + tuple(a[2:]))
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
