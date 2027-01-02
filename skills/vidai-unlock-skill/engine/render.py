"""One command for everything after the scenes are ready. Safe to run again and again: it continues where it stopped.
  python3 render.py prep INPUT_AUDIO          -> voiceover.wav (mono 24 kHz, 0.1 s gap at the start)
  python3 render.py sheet                     -> sheet_*.jpg, one frame per scene (look at every one)
  python3 render.py video OUT.mp4 [seconds]   -> renders in parallel; stops after [seconds] (default 270). Run again until it prints DONE.
                                                 After a change it renders only the clips that changed and joins the full video again"""
import sys, os, subprocess, time, json, hashlib, glob
HERE = os.path.dirname(os.path.abspath(__file__)); cmd = sys.argv[1]
if cmd == 'prep':
    out = os.environ.get('VID_AUDIO', 'voiceover.wav'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', sys.argv[2], '-af', 'adelay=100:all=1', '-ac', '1', '-ar', '24000', '-c:a', 'pcm_s16le', out], check=True); print('ready', out); sys.exit()
sys.path.insert(0, HERE)
import vid_main as V
if cmd == 'sheet':
    from PIL import Image, ImageDraw
    n = len(V.SPECS); per = 12
    for g in range(0, n, per):
        S = Image.new('RGB', (3 * 640, 4 * 384), 'white')
        for k in range(g, min(g + per, n)):
            t = V.SB[k] + .7 * (V.SB[k + 1] - V.SB[k]); f = V.render_frame(t).resize((640, 360)); x, y = (k - g) % 3 * 640, (k - g) // 3 * 384; S.paste(f, (x, y + 24)); ImageDraw.Draw(S).text((x + 6, y + 4), f'phrase {V.SPECS[k]["p"]}   t={t:.1f}   {V.SPECS[k]["bg"]}', fill='black', font=V.fnt(16))
        S.save(f'sheet_{g // per + 1}.jpg', quality=88); print(f'sheet_{g // per + 1}.jpg')
    sys.exit()
out = sys.argv[2]; budget = float(sys.argv[3]) if len(sys.argv) > 3 else 270; t0 = time.time(); N = int(V.DUR * V.FPS)
import re
# Clips of 10 s live in clips/. After any change only the clips that really look different are rendered again, the rest is kept, then all are joined.
rd = lambda p: open(p, 'rb').read(); md = lambda b: hashlib.md5(b).hexdigest()[:12]; d = 'clips'; os.makedirs(d, exist_ok=True); L = 10 * V.FPS
NOPIC = {'render.py', 'analyze.py', 'sync.py', 'tiny_words.py', 'align.py', 'thumb.py', 'cut_tiles.py', 'sound.py', 'thanks.py', 'thanks_music.py'}      # these never change the picture
hard = md(rd(os.environ['VID_PHRASES']) + rd(os.environ['VID_AUDIO']) + str((N, V.FPS)).encode())        # new voice or timing = everything new
soft = md(b''.join(rd(p) for p in sorted(glob.glob(HERE + '/*.py') + glob.glob(HERE + '/saved/*.py') + glob.glob(HERE + '/heads/*.png') + glob.glob(HERE + '/*.json') + glob.glob(HERE + '/*.png')) if os.path.basename(p) not in NOPIC) + rd(os.environ['VID_SCENES']) + b''.join(p.encode() + rd(p) for p in sorted(glob.glob(os.path.join(os.environ.get('VID_TILES', '-'), '*.png')))))
def sig(a, b): return md(re.sub(r' at 0x[0-9a-f]+', '', repr([(round(V.SB[i], 3), sorted((k, repr(v)) for k, v in s.items() if k != '_z')) for i, s in enumerate(V.SPECS) if V.SB[i] < b / V.FPS + .5 and V.SB[i + 1] > a / V.FPS - .5])).encode())
def meta(j):
    try: return json.load(open(j[2] + '.json')) if os.path.exists(j[2]) else {}
    except (ValueError, OSError): return {}
jobs = [(a, min(a + L, N), f'{d}/{a:07d}.mp4') for a in range(0, N, L)]; S_ = {j[2]: sig(j[0], j[1]) for j in jobs}; cores = max(1, os.cpu_count() or 1); worst = 0; stop = False; run = []
def state(j): q = meta(j); return 'new' if q.get('hard') != hard or q.get('sig') != S_[j[2]] else 'ok' if q.get('soft') == soft else 'check'
force = [int(x) for x in os.environ.get('VID_REDO', '').split(',') if x]      # VID_REDO=77,98 renders the clips of these scenes again in any case (use it for one run)
for j in jobs:
    if any(s['p'] in force and V.SB[i] < j[1] / V.FPS and V.SB[i + 1] > j[0] / V.FPS for i, s in enumerate(V.SPECS)) and os.path.exists(j[2] + '.json'): os.remove(j[2] + '.json')
chk = [j[2] for j in jobs if state(j) == 'check']
if chk:
    ps = [subprocess.Popen([sys.executable, HERE + '/vid_main.py', 'probe', str(t0 + budget - 10), soft] + chk[i::cores], stdout=subprocess.DEVNULL) for i in range(cores)]
    if any([p.wait() for p in ps]): print('check failed'); sys.exit(1)
    if any(state(j) == 'check' for j in jobs): print('NOT FINISHED: run the same command again'); sys.exit(0)
todo = [j for j in jobs if state(j) != 'ok']; print(f'{len(jobs) - len(todo)} of {len(jobs)} clips are unchanged and kept, {len(todo)} to render: ' + ' '.join(f'{int(j[0] / V.FPS // 60)}:{int(j[0] / V.FPS % 60):02d}' for j in todo[:40]), flush=True)
def wait3d(j):      # a clip waits until the frames of its 3D scene are ready
    for i, s in enumerate(V.SPECS):
        if s['bg'].startswith('3d-') and V.SB[i] < j[1] / V.FPS and V.SB[i + 1] > j[0] / V.FPS and len(glob.glob(os.environ['VID_3D'] + '/' + s['bg'][3:] + '/*.jpg')) < int((V.SB[i + 1] - V.SB[i]) * V.FPS): return True
    return False
todo = [j for j in todo if not wait3d(j)]; print(len(todo), 'can be rendered now', flush=True)
while (todo and not stop) or run:
    while todo and len(run) < cores and not stop:
        if time.time() - t0 + worst * 1.15 > budget: stop = True; break
        j = todo.pop(0); run.append((subprocess.Popen([sys.executable, HERE + '/vid_main.py', 'seg', str(j[0]), str(j[1]), j[2], json.dumps({'hard': hard, 'soft': soft, 'sig': S_[j[2]]})]), time.time(), j))
    time.sleep(.2)
    for r in run[:]:
        if r[0].poll() is not None:
            run.remove(r); worst = max(worst, time.time() - r[1])
            if r[0].returncode: print('chunk failed', r[2]); sys.exit(1)
left = [j for j in jobs if state(j) != 'ok']; print(f'{len(jobs) - len(left)} of {len(jobs)} chunks ready, {time.time() - t0:.0f} s this run')
if left: print('NOT FINISHED: run the same command again'); sys.exit(0)
# the 10 s thank-you ending (thanks.py + thanks_music.flac): at the end of every video. VID_THANKS=0 leaves it out
thanks = []
if os.environ.get('VID_THANKS', '1') != '0':
    who = 'duo'; k = md(b''.join(rd(f'{HERE}/{x}') for x in ('thanks.py', 'vid_people.py', 'vid_core.py', 'vid_dress.py')) + who.encode()); thanks = [f'{d}/thanks_{k}_{i}.mp4' for i in (0, 1)]
    if [p for p in [subprocess.Popen([sys.executable, HERE + '/thanks.py', 'seg', str(i * 120), str(i * 120 + 120), f], env={**os.environ, 'VID_HOST': who}) for i, f in enumerate(thanks) if not os.path.exists(f)] if p.wait()]: print('thank-you ending failed'); sys.exit(1)
import sound
mixf = sound.build(V, os.path.join(d, 'mix.wav'))
open(d + '/list.txt', 'w').write(''.join(f"file '{os.path.abspath(j[2])}'\n" for j in jobs) + ''.join(f"file '{os.path.abspath(f)}'\n" for f in thanks)); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
def loud(f): m = re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr); return float(m[-1]) if m else -15.
ln = N / V.FPS; af = f'[1:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st={max(ln - .5, 0):.3f}:d=0.5,apad,atrim=0:{ln:.5f}[a0]'; ex = []
if thanks: g = max(-9, min(6, loud(mixf) - 2 - loud(HERE + '/thanks_music.flac'))); ex = ['-i', HERE + '/thanks_music.flac']; af += f';[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.2f}dB,alimiter=limit=0.9:level=0[a1];[a0][a1]concat=n=2:v=0:a=1[a]'      # the music stays 2 dB softer than the voice
else: af += ';[a0]anull[a]'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', d + '/list.txt', '-i', mixf, *ex, '-filter_complex', af, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height', '-of', 'json', out], capture_output=True, text=True).stdout); print('DONE', out, p['format']['duration'], f's = voice {V.DUR:.2f} s' + (' + 10 s thank-you ending' if thanks else ''), [(s.get('codec_type'), s.get('width')) for s in p['streams']])
