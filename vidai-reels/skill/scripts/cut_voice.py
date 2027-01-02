"""python3 cut_voice.py raw.wav voice.wav   : cuts the user's voice the way of the Pamban bridge video (22 Dec 2026). The user approved it again on 2026-12-26.
Pause over .44 s -> .24 s, pause of .2-.44 s -> .13 s, soft 5 ms fade at each cut. .1 s of silence goes in front.
The first 5 seconds are never cut. Speed and volume are never changed. Writes 48000 Hz, and prints the old and new length."""
import sys,subprocess,re,numpy as np,soundfile as sf
src,dst=sys.argv[1:3];LONG,A,B,FADE,FIRST=.44,.24,.13,.005,5.0
a,sr=sf.read(src,dtype='float32');a=a if a.ndim==1 else a.mean(1);L=len(a)/sr;f=int(FADE*sr)
o=subprocess.run(['ffmpeg','-hide_banner','-i',src,'-af','silencedetect=noise=-38dB:d=0.2','-f','null','-'],capture_output=True,text=True).stderr
S=[max(0,float(x)) for x in re.findall(r'silence_start: ([\-\d.]+)',o)];E=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
if len(E)<len(S):E.append(L)
lead=int(np.argmax(np.abs(a)>1e-4)) if np.any(a) else 0
out=[np.zeros(int(.1*sr),np.float32)] if lead<.09*sr else [];gap=bool(out);p=k=0          # a file that already has the gap does not get a second one
for x,y in zip(S,E):
    if x<FIRST:continue
    d=y-x;end=y>=L-.05;keep=min(d,.25 if end else A if d>LONG else B);q=a[int(p*sr):int((x+keep*.6)*sr)].copy()
    if k:q[:f]*=np.linspace(0,1,f)
    q[-f:]*=np.linspace(1,0,f);out.append(q);p=L if end else y-keep*.4;k+=1
t=a[int(p*sr):].copy()
if len(t)>2*f:
    if k:t[:f]*=np.linspace(0,1,f)
    out.append(t)
o=np.concatenate(out);sf.write(dst+'.tmp.wav',o,sr,subtype='PCM_24')
subprocess.run(['ffmpeg','-v','error','-y','-i',dst+'.tmp.wav','-ar','48000','-ac','1','-c:a','pcm_s24le',dst],check=True);subprocess.run(['rm',dst+'.tmp.wav'])
print(f'raw {L:.2f} s -> {len(o)/sr:.2f} s, {k} pauses made shorter, gap in front {"added" if gap else "was there"}')
