"""python3 check_sound.py raw.wav voice.wav FILE [fx.wav]   (fx.wav from sfx.py = music and sounds; it is taken out first, so that only the voice is compared. Found by itself beside voice.wav. FILE = the finished .html, mix.mp3 or an exported .mp4)
Proves that the voice was not changed: gap at the start, first 5 seconds the same as the recording, one volume all the way. Exit 1 when something is wrong."""
import sys,re,base64,subprocess,tempfile,os,numpy as np
raw,voice,f=sys.argv[1:4];S=48000;FX=sys.argv[4] if len(sys.argv)>4 else os.path.join(os.path.dirname(os.path.abspath(voice)),'fx.wav')
if f.endswith('.html'):
    m=re.search(r'VOICE="data:audio/[a-z0-9]+;base64,([^"]+)"',open(f,encoding='utf-8').read());t=tempfile.mktemp('.mp3');open(t,'wb').write(base64.b64decode(m[1]));f=t
ld=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
a,r,v=ld(f),ld(raw),ld(voice)
if os.path.exists(FX):   # the page holds voice + fx: find the small shift of the mp3, then take fx away
    w=ld(FX);M=min(len(a),len(w));n=2**int(np.ceil(np.log2(2*M)));full=np.zeros(M);full[:min(M,len(v))]=v[:M];full=full+w[:M];c=np.fft.irfft(np.fft.rfft(a[:M],n)*np.conj(np.fft.rfft(full,n)));d=int(c.argmax());d=d-n if d>n//2 else d
    w=np.roll(np.pad(w,(0,max(0,len(a)-len(w)))),d)[:len(a)];h=float(((a)*(np.roll(np.pad(full,(0,max(0,len(a)-M))),d)[:len(a)])).sum()/((np.roll(np.pad(full,(0,max(0,len(a)-M))),d)[:len(a)])**2).sum());a=(a-h*w).astype(np.float32)
x=r[:5*S];n=2**19;c=np.fft.irfft(np.fft.rfft(a[:int(5.6*S)],n)*np.conj(np.fft.rfft(x,n)));k=int(c[:int(.6*S)].argmax());y=a[k:k+5*S];g=float((y*x).sum()/(x*x).sum());db=20*np.log10(g);df=100*float(np.sqrt(((y-g*x)**2).mean()/(x**2).mean()))
W=S//5;q=min(len(a),len(v))//W;e=lambda z:np.sqrt((z[:q*W].reshape(q,W)**2).mean(1)+1e-12);s=e(v)>.03;d=20*np.log10(e(a)/e(v))[s];d=d-np.median(d)
T=[('gap at the start %.3f s (.1)'%(k/S),.07<k/S<.14),('first 5 s: volume %+.2f dB (0)'%db,abs(db)<.1),('first 5 s: %.1f %% different from the recording (under 2)'%df,df<2),('volume over the whole voice %.2f to %+.2f dB (within 1)'%(d.min(),d.max()),max(-d.min(),d.max())<1)]
for t,ok in T:print('OK  ' if ok else 'BAD ',t)
sys.exit(not all(ok for _,ok in T))
