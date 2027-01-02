"""Synthesized reel sound effects (same set as the wind turbine and Moon reels).
Best: recorded sounds, put(8.2, real('unlock_1'), .2) or put(3, steps('step_wood', 5, .5), .15). Made by code: coins(), register(), paper(), splash(), tick(). Cars: motor(d,60,110), horn().
usage: python3 sfx.py voice.wav cues.json events.py out.wav
cues.json = [[planned_time, actual_time], ...]; events.py calls put(t, sound, level) / bed(a, b, cutoff, level) / rain(a, b, level) in planned time.
Then: ffmpeg -i out.wav -ar 48000 -b:a 320k out.mp3   (never loudnorm or another automatic loudness tool: the voice keeps the volume of the recording)
DIFFERENT sounds: real('dog') without a number takes another recording each time (dog_1, dog_2 ...), real('dog_2') always that one.
PLACE sounds, soft and low under everything: place('crowd', 12.0, 17.0) = what this place sounds like (crowd, traffic, bird, crickets, forest, cooking, ocean_wave, rain ...), for the first seconds in a new place.
Only ONE effect plays at a time: when a new one starts, the one before it fades out. The first 5 seconds have the voice alone (OPENING).
MUSIC only where the story needs it and only a tune that fits the scene: music('comedy', 12.0, 21.5, 'build', feel='funny', scene='he sells air again') in events.py (see SKILL.md, Music). Also written: fx.wav = everything that is not the voice (check_sound.py needs it).
Levels .08-.3 only set the sounds against each other (a softer one stays a little softer). Every sound is brought up until it can be heard, always
under the voice: at most 32% of the voice while it speaks, 63% in pauses. The result is measured again; a sound that a phone could not play loud enough is named."""
import sys, json, numpy as np, soundfile as sf
voice, cuef, events, out = sys.argv[1:5]
v, sr = sf.read(voice, dtype='float32')
if v.ndim > 1: v = v.mean(1)
cues = json.load(open(cuef))
T = lambda p: float(np.interp(p, [c[0] for c in cues], [c[1] for c in cues]))
N = max(len(v), int(cues[-1][1]*sr)); fx = np.zeros(N, np.float32); SOUNDS = []; rng = np.random.default_rng(4)
tt=lambda d: np.arange(int(d*sr))/sr
def lp(x,f):  # one-pole low-pass, f may vary
    a=np.exp(-2*np.pi*np.broadcast_to(f,x.shape)/sr); y=np.empty_like(x); z=0.0
    for i in range(len(x)): z=(1-a[i])*x[i]+a[i]*z; y[i]=z
    return y
noise=lambda d: rng.standard_normal(int(d*sr)).astype(np.float32)
def norm(x): return x/(np.abs(x).max()+1e-9)
WHAT, KEEP, USED = [], {}, {}   # which recording was used when
def put(p,x,level):
    i=int(T(p)*sr); n=min(len(x),N-i); WHAT.append((i/sr, KEEP[id(x)][1] if id(x) in KEEP else None))
    if n>0: SOUNDS.append((i,(norm(x)[:n]*level).astype(np.float32)))
def whoosh(d=.45,f0=300,f1=3500): t=tt(d); n=noise(d); f=f0+(f1-f0)*np.sin(np.pi*t/d); return (lp(n,f)-lp(n,f*.25))*np.sin(np.pi*t/d)**2
def pop(): t=tt(.12); return np.sin(2*np.pi*(380+900*t/.12)*t)*np.exp(-t*30)
body=lambda x,k=2.5: np.tanh(k*x/(np.abs(x).max()+1e-9))   # gives a deep sound tones that a phone speaker can play
def thud(d=.5,f=75): t=tt(d); return body(np.sin(2*np.pi*f*t*(1-.3*t))*np.exp(-t*9)+lp(noise(d),700)*np.exp(-t*18)*2)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*16)
def clunk(): t=tt(.25); return (np.sin(2*np.pi*210*t)+.6*np.sin(2*np.pi*537*t)+.4*np.sin(2*np.pi*1240*t))*np.exp(-t*22)
def click(): t=tt(.05); return np.sin(2*np.pi*1900*t)*np.exp(-t*110)
def chime(notes=(784,988,1175,1568)):
    out=np.zeros(int(1.6*sr),np.float32)
    for k,f in enumerate(notes):
        t=tt(1.6-k*.12); i=int(k*.12*sr); out[i:i+len(t)]+=np.sin(2*np.pi*f*t)*np.exp(-t*4)
    return out
def crash(): 
    d=1.1; t=tt(d); x=lp(noise(d),2500)*np.exp(-t*4)+thud(d,55)*.6
    for s in rng.random(14)*.7: i=int(s*sr); c=clunk(); x[i:i+len(c)]+=c[:len(x)-i]*.3
    return x
def motor(d,f0,f1): t=tt(d); ph=2*np.pi*np.cumsum(f0+(f1-f0)*t/d)/sr; e=np.minimum(1,np.minimum(t/.15,(d-t)/.2)); return (np.sign(np.sin(ph))*.3+np.sin(ph*2.01)*.5+np.sin(ph*.5))*e*(1+.25*np.sin(2*np.pi*23*t))
def creak(): d=.9; t=tt(d); ph=2*np.pi*np.cumsum(160+90*np.sin(2*np.pi*3*t))/sr; return np.tanh(3*np.sin(ph))*(np.sin(2*np.pi*31*t)>.3)*np.sin(np.pi*t/d)
def thunder():
    d=2.6; t=tt(d); crack=noise(d)*np.exp(-t*16); roll=lp(lp(noise(d),130),130); roll=norm(roll)*np.exp(-t*1.4)*(1+.5*np.sin(2*np.pi*3.3*t))
    return crack*.5+body(roll,3)*.8+norm(lp(noise(d),520))*np.exp(-t*2)*.6
def zap(d): t=tt(d); g=(lp(noise(d),60)>0.02).astype(np.float32); return np.sign(np.sin(2*np.pi*110*t))*(noise(d)*.5+.5)*g*np.minimum(1,(d-t)/.3)
def chirp():
    t=tt(.1); c=np.sin(2*np.pi*(3200+1400*np.sin(np.pi*t/.1))*t)*np.sin(np.pi*t/.1); gap=np.zeros(int(.07*sr)); return np.concatenate([c,gap,c,gap,c])
def horn(): t=tt(.22); b=(np.sign(np.sin(2*np.pi*415*t))+np.sign(np.sin(2*np.pi*523*t)))*np.minimum(1,(.22-t)/.03); return np.concatenate([b,np.zeros(int(.08*sr)),b])
def coins(n=7):
    out=np.zeros(int(.9*sr),np.float32)
    for k in range(n):
        t=tt(.28); i=int(rng.random()*.5*sr); f=3100+rng.random()*2200; out[i:i+len(t)]+=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.51*t))*np.exp(-t*22)*(.5+rng.random()*.5)
    return out
def register():   # till bell: money made
    t=tt(1.0); x=(np.sin(2*np.pi*2093*t)+.6*np.sin(2*np.pi*4186*t)+.3*np.sin(2*np.pi*6300*t))*np.exp(-t*5); c=clunk(); x[:len(c)]+=c*.7; return x
def paper(): t=tt(.4); n=noise(.4); return (n-lp(n,2600))*np.sin(np.pi*t/.4)**2*(1+.6*np.sin(2*np.pi*37*t))
def splash(): t=tt(.7); n=noise(.7); return (lp(n,4200)-lp(n,500))*np.exp(-t*7)
def tick(): return click()
def real(name,cut=None,start=0):   # a recorded sound of assets/sounds (list: store.py list sounds). cut = seconds that are used
    import subprocess,os,glob,re
    speed=1
    if not re.search(r'_\d+$',name):   # no number: the next recording of this kind; when all were used, a little higher or lower
        every=sorted({os.path.basename(q)[:-4] for d in('assets/sounds/','') for q in glob.glob(d+name+'_*.mp3') if re.fullmatch(re.escape(name)+r'_\d+\.mp3',os.path.basename(q))},key=lambda q:int(q.rsplit('_',1)[1]))
        if not every:sys.exit('no sound '+name+' (python3 store.py list sounds)')
        k=USED.get(name,0);USED[name]=k+1;speed=(1,.94,1.06)[k//len(every)%3];name=every[k%len(every)]
    f=next((d+name+'.mp3' for d in('assets/sounds/','') if os.path.exists(d+name+'.mp3')),None)
    if not f:sys.exit('no sound '+name+': python3 store.py get sounds/'+name)
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
    if speed!=1:x=np.interp(np.arange(0,len(x)-1,speed),np.arange(len(x)),x).astype(np.float32)
    x=x[int(start*sr):]
    if cut:x=x[:int(cut*sr)]
    k=min(len(x),int(.05*sr));x[-k:]*=np.linspace(1,0,k);KEEP[id(x)]=(x,name);return x
def steps(name='step_stone',n=4,gap=.34):   # n footsteps: gap .34 walking, .2 running, .6 sneaking
    a=real(name+'_1',.3);b=real(name+'_2',.3);o=np.zeros(int((n*gap+.35)*sr),np.float32)
    for k in range(n):c=a if k%2 else b;i=int(k*gap*sr);o[i:i+len(c)]+=c*(.85+.15*(k%3))
    return o
def bed(a,b,f,level,wob=.3):
    d=T(b)-T(a); t=tt(d); x=norm(lp(noise(d),f))*(1+wob*np.sin(2*np.pi*.23*t))*np.minimum(1,np.minimum(t/.8,(d-t)/.8)); i=int(T(a)*sr); n=min(len(x),N-i); SOUNDS.append((i,(x[:n]*level).astype(np.float32)))
def rain(a,b,level):
    d=T(b)-T(a); t=tt(d); n=noise(d); x=norm(n-lp(n,1800))*np.minimum(1,np.minimum(t/1.2,(d-t)/1.2)); i=int(T(a)*sr); m=min(len(x),N-i); SOUNDS.append((i,(x[:m]*level).astype(np.float32)))
# ── place sounds: the soft sound of a place, in its own layer under effects and voice
PLACES = []
def place(name,a,b):
    a,b=T(a),min(T(b),N/sr)
    if a<5: a=5.0   # the first 5 seconds are the voice alone
    if b-a<1.5: print(f'place sound {name} at {a:.1f} s is under 1.5 s: left out'); return
    PLACES.append((a,b,name,real(name)))
def place_track():
    m=np.zeros(N,np.float32); last=-9
    for a,b,name,x in sorted(PLACES,key=lambda q:q[0]):
        if a<last-.01: sys.exit(f'two place sounds at the same time at {a:.1f} s')
        n=int((b-a)*sr); f=min(int(.4*sr),len(x)//4); ramp=np.linspace(0,1,f); y=x.copy()
        while len(y)<n: y=np.concatenate([y[:-f],y[-f:]*(1-ramp)+x[:f]*ramp,x[f:]])   # a short recording goes on without a jump
        y=norm(y[:n]); t=np.arange(n)/sr; fo=min(.9,(b-a)*.3); y=y*np.minimum(1,t/.5)*np.minimum(1,(t[-1]-t)/fo); i=int(a*sr); k=min(n,N-i); m[i:i+k]=y[:k]; last=b
    for a,b,*_ in TUNES: m[int(a*sr):int(b*sr)]=0   # never together with music
    if PLACES:
        share=(np.abs(m)>1e-6).mean(); print('place sounds: '+', '.join(f'{q[2]} {q[0]:.1f}-{q[1]:.1f} s' for q in sorted(PLACES,key=lambda q:q[0]))+f' = {100*share:.0f}% of the video'+('  : TOO MUCH, only the first seconds in a new place (under about 45%)' if share>.45 else ''))
    else: print('NO PLACE SOUND: give each new place its own soft sound for 3 to 6 s')
    return m
# ── music: our own tunes, six layers each (drums perc bass chords tune spice), in assets/music (store) or the skill folder
import os
TUNES = []
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PARTS = {   # which layers play. The tune itself stays low under words, so it never fights the voice
    'full': dict(drums=1, perc=1, bass=1, chords=1, tune=.8, spice=.8), 'groove': dict(drums=.9, perc=1, bass=1, chords=.8),
    'light': dict(perc=.8, chords=.9, bass=.6), 'tune': dict(chords=.8, tune=1, bass=.7, perc=.6), 'build': None}
FITS = {   # which feelings of a scene each tune may carry. Anything else is refused
    'kuthu': 'celebration crowd win dance', 'comedy': 'funny silly failing strange', 'heist': 'sly plan trick thief cool', 'festival': 'celebration crowd growing happy',
    'chase': 'running hurry search panic', 'suspense': 'doubt danger night waiting mystery', 'feeling': 'sad kind love true', 'victory': 'proud win reveal big', 'village': 'calm morning daily nature happy'}
def music(name, a, b, part='full', level=1, start=0, feel=None, scene=''):
    """tune name from a to b (planned time). part: full, groove, light, tune or build (light -> groove -> full, one step every third). start = bar of the tune to begin with (0-15; 8 = the second half, other instruments)"""
    fit = FITS.get(name, '').split(); every = sorted({w for v in FITS.values() for w in v.split()})
    if not feel or not scene: sys.exit(f"music {name} at {a} s: say what it is for: feel='...' (the one feeling of this scene: {', '.join(every)}) and scene='what is seen and said'. No clear feeling = no music there")
    if name in FITS and feel not in fit: sys.exit(f"music {name} at {a} s does not fit a scene that is {feel}. Tunes that fit: {', '.join(k for k, v in FITS.items() if feel in v.split()) or 'none, leave it without music'}")
    d = next((q for q in (f'assets/music/{name}', f'{HERE}/assets/music/{name}') if os.path.isdir(q)), None)
    if not d: print(f"NO MUSIC: {name} is not in the store (store.py start WORK), the piece at {a} s is left out"); return
    TUNES.append((T(a), T(b), name, d, part, level, start)); print(f"music {name} {a:.1f}-{b:.1f} s, {feel}: {scene}")
    if os.path.exists('lines.json'):   # a piece begins and ends with a sentence, never in the middle of one
        q = [float(v) for l in json.load(open('lines.json')) for v in LINE(l)]
        for w, v in (('begins', a), ('ends', b)):
            if q and v > .3 and v < max(q) and min(abs(v-k) for k in q) > .45: print(f"  {w} in the middle of a sentence at {v:.1f} s: move it to {min(q, key=lambda k: abs(v-k)):.1f} s")
def LINE(l): return [l[k] for k in ('t', 't0', 'start', 'a', 'end', 't1', 'b') if isinstance(l, dict) and isinstance(l.get(k), (int, float))]
def tune_track():
    import subprocess
    m = np.zeros(N, np.float32); on = np.zeros(N, bool); last = -9
    for a, b, name, d, part, level, start in sorted(TUNES):
        b = min(b, N/sr)
        if b-a < 1.5: print(f"music at {a:.1f} s is under 1.5 s: left out"); continue
        if a < last-.01: sys.exit(f"two pieces of music at the same time at {a:.1f} s")
        I = json.load(open(d+'/info.json')); n = int((b-a)*sr); L = int(I['length']*sr); bar = I['bar']; x = np.zeros(n, np.float32)
        for lay in 'drums perc bass chords tune spice'.split():
            if part == 'build':
                third = np.round((b-a)/3/bar)*bar or bar; t = np.arange(n)/sr; g = np.select([t < third, t < 2*third], [PARTS['light'].get(lay, 0), PARTS['groove'].get(lay, 0)], PARTS['full'].get(lay, 0)).astype(np.float32); k = int(.03*sr); g = np.convolve(np.pad(g, k, mode='edge'), np.ones(k)/k, 'same')[k:-k]
            else: g = PARTS[part].get(lay, 0)
            if np.max(g) <= 0: continue
            q = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{d}/{lay}.mp3', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); q = np.pad(q, (0, max(0, L-len(q))))[:L]
            x += np.take(q, np.arange(int(start*bar*sr), int(start*bar*sr)+n), mode='wrap')*g
        t = np.arange(n)/sr; fo = min(.9, (b-a)*.25); x = norm(x)*level*np.minimum(1, t/.04)*np.minimum(1, (t[-1]-t)/fo); i = int(a*sr); k = min(n, N-i); m[i:i+k] += x[:k]; on[i:i+k] = True; last = b
    share = on.mean()
    if TUNES: print(f"music: {', '.join(f'{q[2]} {q[0]:.1f}-{min(q[1], N/sr):.1f} s ({q[4]})' for q in sorted(TUNES))} = {100*share:.0f}% of the video"+("  : TOO MUCH, music only where it is needed (about 20 to 40%)" if share > .45 else "")+("" if len({q[2] for q in TUNES}) > 1 or len(TUNES) < 3 else "  : always the same tune, take a second kind"))
    return m
exec(open(events).read())
vv = np.zeros(N, np.float32); vv[:len(v)] = v   # the voice exactly as it is: same volume, never changed
OPENING = False   # True only when the user asks for sounds in the first 5 seconds
PLACED = []
seen = {}
for i, x in SOUNDS: seen.setdefault((len(x), round(float(np.abs(x).sum()/(np.abs(x).max()+1e-9)), 1)), []).append(i/sr)
for q in seen.values():
    if len(q) > 2: print(f"ANNOYING: the same sound {len(q)} times ({', '.join('%.1f s' % k for k in q)}): at most 2, use another one: real('name') without a number changes by itself")
def one_at_a_time(fx):
    # a sound written straight into fx (such as a pour of the events file) counts as a sound too
    on = np.flatnonzero(np.abs(fx) > 1e-6)
    if len(on):
        cut = np.flatnonzero(np.diff(on) > .05*sr); a = on[np.r_[0, cut+1]]; b = on[np.r_[cut, len(on)-1]]+1
        SOUNDS.extend((int(i), fx[i:j].copy()) for i, j in zip(a, b))
    L = []
    for i, x in sorted(SOUNDS, key=lambda q: q[0]):
        if not OPENING and i < 5*sr: print(f"left out: a sound at {i/sr:.2f} s (first 5 seconds = voice only)"); continue
        if L and i-L[-1][0] < .03*sr:   # two at the same moment: the stronger one stays
            if np.abs(x).max() > np.abs(L[-1][1]).max(): L[-1] = (i, x)
            continue
        L.append((i, x))
    out = np.zeros(N, np.float32); f = int(.06*sr); PLACED.clear()
    for k, (i, x) in enumerate(L):
        n = min(len(x), N-i); y = x[:n].copy()
        if k+1 < len(L) and i+n > L[k+1][0]:
            n = L[k+1][0]-i; y = y[:n]; m = min(f, n); y[n-m:] *= np.linspace(1, 0, m)
        out[i:i+n] = y; PLACED.append((i, i+n))
    print(f"{len(L)} sounds, {60*len(L)/(N/sr):.0f} a minute"+(" : TOO MANY, take out what is not needed (at most about 24 a minute)" if len(L)/(N/sr) > .41 else " : FEW, about 16 to 22 a minute keep it alive" if len(L)/(N/sr) < .25 else ""))
    import re; kinds = [re.sub(r'_\d+$', '', w) for s, w in WHAT if w and s >= 5]
    if kinds: print(f"{len(set(kinds))} different kinds in {len(kinds)} recorded sounds"+(" : TOO ALIKE, take other kinds (store.py list sounds)" if len(kinds) > 5 and len(set(kinds)) < .6*len(kinds) else ""))
    at = [5.0]+[i/sr for i, x in L]+[N/sr]; hole = [(a, b) for a, b in zip(at, at[1:]) if b-a > 6]
    if hole: print("long without an effect: "+", ".join(f"{a:.1f}-{b:.1f} s" for a, b in hole)+" -> is something seen there that makes a sound? (the quiet moment before the clue may stay empty)")
    return out
mus = tune_track()
fx = one_at_a_time(fx)*np.abs(v).max()/.85
# The voice always wins: every effect is turned down by itself to a fixed distance under the voice around it. The voice is never changed.
UNDER, GAP, START = 9.9, 4.0, 26.1   # dB below the voice: while it speaks (32%) / in its pauses (63%) / in the first 5 s, only with OPENING (5%)
def under_voice(fx, vv):
    H = int(.02*sr); K = -(-N//H); db = lambda d: 10**(-d/20)
    rms = lambda x: np.sqrt((np.pad(x, (0, K*H-N)).reshape(K, H)**2).mean(1)+1e-12)
    wide = lambda e, n, f: f(np.lib.stride_tricks.sliding_window_view(np.pad(e, n, mode="edge"), 2*n+1), axis=1)
    V = rms(vv); level = np.sqrt((V[V > V.max()*.1]**2).mean())
    near = wide(V, 10, np.max); speak = near > level*.12   # the real voice within 0.2 s, so quiet words count at their own volume
    first = np.arange(K)*.02 < 5; ref = np.where(speak, near, level)
    lim = ref*np.where(first, db(START), np.where(speak, db(UNDER), db(GAP)))
    parts = (("first 5 seconds", first, START), ("while speaking", speak & ~first, UNDER), ("in pauses", ~speak & ~first, GAP))
    F = rms(fx); top = max([np.abs(fx[a:b]).max() for a, b in PLACED] or [1])   # bring every sound up to where it can be heard
    for a, b in PLACED:
        ka, kb = a//H, min(K, -(-b//H)); m = int(F[ka:kb].argmax())+ka; soft = max(.7, (np.abs(fx[a:b]).max()/top)**.35)
        fx[a:b] *= min(12, lim[m]*soft/max(F[m], 1e-6))
    for _ in range(6):   # lower, measure again, lower what is still too loud
        F = rms(fx); over = F > np.maximum(lim*1.005, 2e-6)
        if not over.any(): break
        g = np.minimum(1, lim*.99/wide(F, 2, np.max)); g = wide(wide(g, 7, np.min), 6, np.mean)   # smooth, and never above the limit
        fx = fx*np.interp(np.arange(N), np.arange(K)*H+H/2, g)
    F = rms(fx); over = F > np.maximum(lim*1.005, 2e-6)
    print("effects under the voice, loudest moment: "+", ".join(f"{n} {100*(F/ref)[m].max():.1f}% (limit {100*db(d):.0f}%)" for n, m, d in parts if m.any()))
    hp = fx-lp(fx, 250)   # what a phone speaker can play
    P = rms(hp); weak = []
    for a, b in PLACED:
        ka, kb = a//H, min(K, -(-b//H)); q = float((P/ref)[ka:kb].max())
        if q < .06: weak.append(f"{a/sr:.1f} s ({100*q:.0f}%)")
    print("every sound can be heard" if not weak else "too soft to hear on a phone: "+", ".join(weak)+" -> move it into a pause, choose a brighter sound, or leave it out")
    if over.any(): sys.exit(f"effects too loud for the voice at {np.argmax(over)*.02:.2f} s")
    return fx
fx = under_voice(fx, vv)
MUNDER, MGAP = 20.5, 14.5   # music, dB below the voice: while it speaks (9%) / in pauses of more than .35 s and after the last word (19%). Lowered by the user on 2027-01-01 (before: 15% and 35%)
AUNDER, AGAP = 23, 16   # place sounds: 7% while the voice speaks, 16% in pauses
def music_under(m, vv, fx, MUNDER=MUNDER, MGAP=MGAP, what='music'):
    if not np.abs(m).max() > 0: return m
    H = int(.02*sr); K = -(-N//H); rms = lambda x: np.sqrt((np.pad(x, (0, K*H-N)).reshape(K, H)**2).mean(1)+1e-12); db = lambda d: 10**(-d/20)
    V = rms(vv); level = np.sqrt((V[V > V.max()*.1]**2).mean()); W = np.lib.stride_tricks.sliding_window_view
    near = W(np.pad(V, 9, mode='edge'), 19, axis=0).max(1); talk = near > level*.12; F = rms(fx) > level*.06
    M = rms(m-lp(m, 180)); play = rms(m) > 1e-4; wide = np.sqrt(W(np.pad(M**2, 50, mode='edge'), 101).mean(1))   # loudness a phone can play, over 2 s
    goal = level*np.where(talk, db(MUNDER), db(MGAP))*np.where(F, .6, 1)   # a sound effect pushes the music down too
    g = np.where(play, np.minimum(goal/np.maximum(wide, 1e-5), 40), 0)
    g = W(np.pad(g, 8, mode='edge'), 17).mean(1); m = m*np.interp(np.arange(N), np.arange(K)*H+H/2, g)
    top = level*db(MUNDER-7); q = rms(m); lim = np.where(talk, top, level*db(MGAP-5)); k = W(np.pad(np.minimum(1, lim/np.maximum(q, 1e-9)), 1, mode='edge'), 3).min(1); m = m*np.interp(np.arange(N), np.arange(K)*H+H/2, k)   # no single drum hit over a word
    q = rms(m); a = play & talk; b = play & ~talk; r0 = lambda w: 100*np.sqrt((q[w]**2).mean())/level if w.any() else 0
    print(f"{what} under the voice: {r0(a):.0f}% while it speaks, {r0(b):.0f}% in pauses"); return m.astype(np.float32)
fx = fx+music_under(mus, vv, fx)+music_under(place_track(), vv, fx, AUNDER, AGAP, 'place sounds')
mix = vv+fx
while np.abs(mix).max() > max(.99, np.abs(vv).max()+1e-4): fx = fx*.7; mix = vv+fx   # if it gets too loud the effects go down, never the voice
sf.write(out, mix, sr); sf.write(os.path.join(os.path.dirname(os.path.abspath(out)), 'fx.wav'), fx.astype(np.float32), sr)
