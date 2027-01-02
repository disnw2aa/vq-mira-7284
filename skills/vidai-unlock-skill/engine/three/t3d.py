"""3D scenes between the 2D scenes (three.js, guide section 5c). Run in the work folder, after sync.py, with the VID_ variables set.
   python3 engine/three/t3d.py new                     t3d/ with story.js (the 19 example clips) and plan3d.json
   python3 engine/three/t3d.py make                    times from phrases.json, our 2D people as pictures, build. Again after every change of story.js, plan3d.json or the audio
   python3 engine/three/t3d.py shots [clip,clip|all]   test pictures t3d/shots.jpg (start, middle, end of every clip). LOOK at them before rendering
   python3 engine/three/t3d.py render [seconds]        all frames into t3d/f3, 2 workers; stops before the limit (default 280 s): run it again until it says 3D DONE
plan3d.json: {"clips": {"studio": [1, 3]}, "people": {"mother": "down up walk point"}}      clip: [first phrase, first phrase AFTER it]
scenes.py:   Sc(1, '3d-studio', [people], [texts])  with the same first phrase. export VID_3D=$PWD/t3d/f3"""
import base64, glob, io, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath('t3d'); NM = os.path.expanduser('~/.cache/vidai3d')
PK = ['three@0.170.0', 'esbuild@0.28.2', 'mediabunny@1.66.8', 'playwright@1.66.1', '@fontsource/baloo-thambi-2@6.0.3', '@fontsource/anek-tamil@6.0.0']
def sh(*a, **k): subprocess.run(a, check=True, **k)
def modules():
    if not os.path.isdir(NM + '/node_modules/three') or not os.path.isdir(NM + '/node_modules/playwright'): os.makedirs(NM, exist_ok=True); sh('npm', 'i', '--silent', '--prefix', NM, *PK, env={**os.environ, 'PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD': '1'})
    if not os.path.exists(W + '/node_modules'): os.symlink(NM + '/node_modules', W + '/node_modules')
def new():
    os.makedirs(W, exist_ok=True)
    if not os.path.exists(W + '/story.js'): shutil.copy(HERE + '/example_story.js', W + '/story.js')
    if not os.path.exists(W + '/plan3d.json'): json.dump(EXAMPLE, open(W + '/plan3d.json', 'w'), indent=1)
    modules(); print('write t3d/plan3d.json and t3d/story.js for this video, then: make')
EXAMPLE = {'clips': {'studio': [1, 3], 'rally': [27, 29]}, 'people': {'mother': 'down up walk point', 'farmer': 'down up walk namaste', 'oldfarmer': 'down', 'youngman': 'down up walk phone', 'collegeboy': 'down up walk', 'youngwoman': 'down up walk', 'aunty': 'down up walk point', 'grandmother': 'down', 'shopkeeper': 'down sad think', 'autodriver': 'down up walk', 'father': 'down up walk point', 'student': 'down walk', 'teacher': 'down walk', 'cadre': 'down up walk wave', 'worker': 'down up walk', 'womanfarmer': 'down walk', 'collegegirl': 'down up walk', 'grandfather': 'down', 'leader2': 'down walk talkR namaste', 'schoolboy': 'down walk'}}
def make():
    modules(); plan = json.load(open(W + '/plan3d.json')); P = json.load(open(os.environ['VID_PHRASES'], encoding='utf8')); C = {}; sb = lambda p: 0. if p == 1 else (P[p - 2]['end'] + P[p - 1]['start']) / 2 if p <= len(P) else P[-1]['end'] + .5
    src = open(W + '/story.js', encoding='utf8').read()
    for k, (a, b) in plan['clips'].items():
        if f'\n  {k}: {{' not in src: raise SystemExit(f'clip {k} is not in story.js')
        t0 = sb(a); C[k] = dict(t0=t0, dur=round(sb(b) - t0, 3), S={i: round(P[i - 1]['start'] - t0, 3) for i in range(a, b)}, T={i: [round(w[1] - t0, 2) for w in P[i - 1]['words']] for i in range(a, b)})
    old = json.load(open(W + '/clips.json')) if os.path.exists(W + '/clips.json') else {}
    json.dump(C, open(W + '/clips.json', 'w')); print('seconds:', {k: v['dur'] for k, v in C.items()}, 'total', round(sum(v['dur'] for v in C.values())))
    for k in old:      # a clip with new times is made again
        if C.get(k) != old[k] and os.path.isdir(f'{W}/f3/{k}'): shutil.rmtree(f'{W}/f3/{k}'); print('times changed, will be rendered again:', k)
    sys.path.insert(0, os.path.dirname(HERE)); import vid_main as V
    def enc(im): b = io.BytesIO(); im.quantize(128, method=2).save(b, 'PNG'); return base64.b64encode(b.getvalue()).decode()
    o = {}
    for k, ps in plan['people'].items():
        o[k] = {}
        for p in ps.split():
            if p == 'walk': o[k].update({f'w{i}': enc(V.VP.person(k, q, 0, 0, 'happy', s)) for i, (q, s) in enumerate((('walkA', -7), ('walkA', 0), ('walkB', 7), ('walkB', 0)))})
            elif p == 'sad': o[k][p] = enc(V.VP.person(k, 'down', 0, 0, 'sad'))
            else: o[k][p] = enc(V.VP.person(k, p, 0, 0, 'normal' if p in ('think', 'point') else 'happy'))
    json.dump(o, open(W + '/sprites.json', 'w')); json.dump(json.load(open(os.path.dirname(HERE) + '/maps.json'))['tn'], open(W + '/tn.json', 'w')); sh('node', HERE + '/build.mjs', W, 'v3d')
def tools():
    for f in ('render3d.mjs', 'shot.mjs'): shutil.copy(f'{HERE}/{f}', f'{W}/{f}')
def shots(which='all'):
    from PIL import Image; tools(); os.makedirs(W + '/st', exist_ok=True); sh('node', 'shot.mjs', '960', '540', which, '.08', '.5', '.95', cwd=W); C = json.load(open(W + '/clips.json')); L = list(C) if which == 'all' else which.split(',')
    S = Image.new('RGB', (1440, 270 * len(L)))
    for y, c in enumerate(L):
        for x, f in enumerate(('.08', '.5', '.95')):
            if os.path.exists(f'{W}/st/{c}_{f}.jpg'): S.paste(Image.open(f'{W}/st/{c}_{f}.jpg').resize((480, 270)), (x * 480, y * 270))
    S.save(W + '/shots.jpg', quality=88); print('look at t3d/shots.jpg, rows:', ' '.join(L))
def render(stop='280'):
    tools(); C = json.load(open(W + '/clips.json')); L = sorted(C, key=lambda c: -C[c]['dur']); ps = [subprocess.Popen(['node', 'render3d.mjs', ','.join(L[i::2])], cwd=W, env={**os.environ, 'T3D_STOP': stop}) for i in (0, 1) if L[i::2]]
    if any([p.wait() for p in ps]): raise SystemExit('a worker failed: read the message above')
    n = sum(len(glob.glob(f'{W}/f3/{c}/*.jpg')) for c in C); print(f'{n} frames of about {sum(int(v["dur"] * 24) + 2 for v in C.values())}')
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('new', 'make', 'shots', 'render'): raise SystemExit(__doc__)
    {'new': new, 'make': make, 'shots': shots, 'render': render}[a[0]](*a[1:])
