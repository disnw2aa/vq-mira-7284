"""YouTube thumbnail 1280x720 with the host's big face.
python3 thumb.py OUT.jpg HOST FACE POSE BACKGROUND "line 1" "BIG NUMBER" "line 3"
HOST girl|boy   FACE shocked happy angry worried sad crying normal   POSE up point think talk hip   BACKGROUND any name or name@time. 2 to 4 Tamil words and one number."""
import sys, os, wave, tempfile
if not os.path.exists(os.environ.get('VID_AUDIO', '-')):      # works without a video too
    p = os.path.join(tempfile.gettempdir(), 'silent.wav'); w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b'\0\0' * 24000); w.close(); os.environ['VID_AUDIO'] = p
from PIL import Image, ImageDraw, ImageFilter
import vid_core as V, vid_people as P, vid_bg as G
out, who, face, pose, bg, *T = sys.argv[1:]; T = [t for t in T if t.strip()][:3]
P.Z = 5; t = G.background(bg, 1, .3, 1, 1.02, .5).convert('RGB'); s = P.person.__wrapped__(who, pose, 1 if face != 'happy' else 0, 0, face).resize((880, 1280), Image.LANCZOS)
box = s.getbbox(); a = s.getchannel('A').filter(ImageFilter.MaxFilter(25)); w = Image.new('RGBA', s.size, (255, 255, 255, 255)); w.putalpha(a); w.alpha_composite(s); sh = Image.new('RGBA', s.size, (0, 0, 0, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v // 2)); top = 40 - box[1]; x = 430 - 440; t.paste(sh, (x + 12, top + 14), sh); t.paste(w, (x, top), w)
d = ImageDraw.Draw(t); n = len(T); ys = {1: [540], 2: [350, 720], 3: [230, 530, 830]}.get(n, []); big = max(range(n), key=lambda i: (any(c.isdigit() for c in T[i]), -abs(i - 1))) if n else 0
for i, (y, l) in enumerate(zip(ys, T)): V.txt(d, (1335, y), l, 280 if i == big else 200, '#ffe14a' if i == big else '#ffffff', 'mm', 1060, 1, stroke=17, sfill='#8a1020')
t.resize((1280, 720), Image.LANCZOS).save(out, quality=93); print('ready', out)
