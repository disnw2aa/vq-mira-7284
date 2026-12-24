"""Makes thanks_music.flac (already in the skill: run this only to change the music; needs scipy; then: ffmpeg -y -i music.wav thanks_music.flac).
10 s original thank-you music. Every sound is computed here: no samples, no downloads. D major, 96 bpm, 16 beats."""
import numpy as np, wave
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
SR=48000; B=.625; N=int(10*SR); rng=np.random.default_rng(21)
F=lambda m:440*2**((m-69)/12)
def flt(x,lo=None,hi=None,o=2):
    s=butter(o,[lo,hi],'band',fs=SR,output='sos') if lo and hi else butter(o,lo or hi,'high' if lo else 'low',fs=SR,output='sos'); return sosfilt(s,x)
def env(n,a,r,p=1.):
    e=np.ones(n); a=min(int(a*SR),n//2); r=min(int(r*SR),n-a); e[:a]=np.linspace(0,1,a)**p; e[n-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2; return e
class Mix:
    def __init__(s): s.t={}
    def add(s,name,x,beat,vol=1,pan=0):
        q=s.t.setdefault(name,np.zeros((N,2))); i=max(0,int(beat*B*SR)); x=x[:N-i]; a=(pan+1)*np.pi/4; q[i:i+len(x),0]+=x*vol*np.cos(a); q[i:i+len(x),1]+=x*vol*np.sin(a)
M=Mix()
def piano(m,d,v=1):
    n=int(d*SR); t=np.arange(n)/SR; f=F(m); x=0
    for k in range(1,11):
        fk=f*k*np.sqrt(1+.0004*k*k)
        if fk<9000: x=x+np.sin(2*np.pi*fk*t+k)*v**(k*.25)/k**1.45*np.exp(-t*(.8+.45*k)*(f/260)**.35)
    return (x+flt(rng.normal(0,1,n),hi=1800)*np.exp(-t*90)*.12)*env(n,.002,.12)*v
def strings(m,d,a=.5,r=.6,br=2600):
    n=int(d*SR); t=np.arange(n)/SR; x=0
    for k in range(6):
        c=(k-2.5)*3.2+rng.normal(0,1); vib=.0028*np.sin(2*np.pi*(5+.25*k)*t+k)*np.clip(t/.6,0,1); ph=np.cumsum(F(m)*2**(c/1200)*(1+vib))/SR+rng.random(); x=x+2*(ph%1)-1
    return flt(flt(x,hi=br),lo=90)*env(n,a,r)/6
def flute(notes):
    n=N; f=np.zeros(n); g=np.zeros(n); last=None
    for b,m,d in notes:
        i=int(b*B*SR); j=min(n,int((b+d)*B*SR)); k=j-i; q=np.full(k,float(m)); s=int(.07*SR)
        if last is not None and b-last[1]<.1: q[:s]=last[0]+(m-last[0])*.5*(1-np.cos(np.linspace(0,np.pi,s)))      # small slide from note to note
        else: q[:s]=m-.6*(1-np.linspace(0,1,s))**2
        f[i:j]=q; e=env(k,.05,.09 if d<3 else 1.5); tt=np.arange(k)/SR; f[i:j]+=.22*np.sin(2*np.pi*5.2*tt)*np.clip((tt-.18)/.4,0,1); g[i:j]=e*(.85+.15*np.sin(np.pi*np.linspace(0,1,k))); last=(m,b+d)
    f[f==0]=69; ph=2*np.pi*np.cumsum(F(f))/SR; g=flt(g,hi=30); br=flt(rng.normal(0,1,n),1500,6500)
    return (np.sin(ph)+.32*np.sin(2*ph+.4)+.13*np.sin(3*ph)+.04*np.sin(4*ph)+br*.05)*g
def veena(m,d,v=1,bend=0):
    n=int(d*SR); p=SR/F(m)-.5; L=int(p); x=np.zeros(n); x[:L]=flt(rng.uniform(-1,1,L),hi=5200)
    fr=p-L; a=np.zeros(L+3); a[0]=1; g=.4985; a[L]=-g*(1-fr); a[L+1]=-g; a[L+2]=-g*fr
    y=lfilter([1],a,x); 
    if bend: t=np.arange(n)/SR; w=np.cumsum(2**(bend*np.sin(2*np.pi*5.5*t)*np.exp(-((t-.28)/.16)**2)/12)); y=np.interp(w,np.arange(n),y)
    y=y+.5*flt(y,300,900); return y/np.abs(y).max()*env(n,.001,.2)*v
def bell(m,d=2.2): t=np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*F(m)*r*t)*np.exp(-t*k) for r,a,k in ((1,1,2.2),(2.76,.35,5),(5.4,.16,9)))
def choir(m,d,a=.5,r=.8):
    n=int(d*SR); t=np.arange(n)/SR; x=0
    for k in range(5): ph=np.cumsum(F(m)*2**((k-2)*5/1200)*(1+.005*np.sin(2*np.pi*(4.8+.3*k)*t+k*2)))/SR+rng.random(); x=x+2*(ph%1)-1
    return (flt(x,600,900)*1.0+flt(x,1000,1350)*.6+flt(x,2500,3100)*.18+flt(x,hi=400)*.25)*env(n,a,r)/5
def thum(): t=np.arange(int(.7*SR))/SR; return np.sin(2*np.pi*(74*t+9*(1-np.exp(-t*20))))*np.exp(-t*6.5)+.25*flt(rng.normal(0,1,len(t)),hi=900)*np.exp(-t*60)
def dhin(): t=np.arange(int(.5*SR))/SR; return sum(a*np.sin(2*np.pi*147*r*t)*np.exp(-t*k) for r,a,k in ((1,.4,9),(2,1,8),(3.01,.55,11),(4.02,.3,14)))+.3*flt(rng.normal(0,1,len(t)),1200,5000)*np.exp(-t*120)
def tha(): t=np.arange(int(.16*SR))/SR; return flt(rng.normal(0,1,len(t)),500,3200)*np.exp(-t*42)*1.6+.5*np.sin(2*np.pi*330*t)*np.exp(-t*40)
def shaker(): t=np.arange(int(.09*SR))/SR; return flt(rng.normal(0,1,len(t)),lo=6000)*np.sin(np.pi*t/.09)
# ---- chords: (beat, length, bass, notes)
CH=[(0,2,38,(62,66,69,76)),(2,2,43,(62,67,71,74)),(4,2,47,(62,66,69,74)),(6,2,45,(61,64,69,73)),(8,2,43,(62,67,71,74)),(10,1,45,(62,64,69,74)),(11,1,45,(61,64,69,76)),(12,4,38,(62,66,69,74))]
for b,l,bs,ns in CH:
    last=b==12; grow=.55+.45*min(1,b/10)
    for i,m in enumerate(ns): M.add('strings',strings(m,l*B+(.0 if last else .35),.35 if b else .8,1.9 if last else .4,2000+900*grow),b,.5*grow,(-.6,-.2,.25,.6)[i])
    M.add('cello',strings(bs+12,l*B+(0 if last else .3),.15,1.9 if last else .35,900)*1.2,b,.55*grow,.15); t=np.arange(int((l*B+(0 if last else .1))*SR))/SR; M.add('bass',(np.sin(2*np.pi*F(bs)*t)+.3*np.sin(4*np.pi*F(bs)*t))*env(len(t),.02,1.5 if last else .12)*np.exp(-t*.5),b,.5*grow)
    if b>=8:
        for i,m in enumerate(ns[1:]): M.add('choir',choir(m,l*B+(0 if last else .3),.25,1.8 if last else .35),b,.6 if not last else .75,(-.5,0,.5)[i])
# piano: gentle eighth notes, wide at the end
for b,l,bs,ns in CH[:-1]:
    pat=[bs+12,ns[0],ns[1],ns[2]] if l==2 else [bs+12,ns[1]]; pat=[bs+12,ns[1],ns[2],ns[3]] if l==2 else pat
    for i,m in enumerate(pat): M.add('piano',piano(m,1.5,.62+.2*(i==0)+.02*b),b+i*.5,.5,-.25+.12*i)
for i,m in enumerate((38,50,57,62,66,69,74,78)): M.add('piano',piano(m,2.5,.95),12+i*.022,.42,-.4+.1*i)
MEL=[(.5,78,.5),(1,81,1),(2,83,1.5),(3.5,81,.5),(4,78,1),(5,81,.5),(5.5,78,.5),(6,76,2),(8,76,.5),(8.5,78,.5),(9,81,1),(10,83,1),(11,86,.5),(11.5,88,.5),(12,86,3.9)]
M.add('flute',flute(MEL),0,.42,.12)
for b,m,d,bd in ((0,62,2,0),(2.5,71,1.2,.5),(3,74,1,0),(3.5,69,1,.5),(4,66,1.5,0),(6.5,69,1,.6),(7,73,1,0),(7.5,76,1.2,.6),(8,64,.8,0),(8.5,66,.8,0),(9,69,1,.5),(10,71,1,.5),(11,74,.8,0),(11.5,76,.8,.5),(12,74,2.4,.4),(12,62,2.4,0),(13,78,1.8,.4),(13.5,81,1.8,0)): M.add('veena',veena(m,d,1,bd),b,.36,-.45)
for b in range(4,12):       # mridangam
    v=.55+.05*(b-4)
    if b%2==0: M.add('drum',thum(),b,.75*v,0)
    M.add('drum',dhin(),b+(.0 if b%2 else .5),.3*v,.15)
    for q in (.25,.75): M.add('drum',tha(),b+q,.13*v,-.15)
for i in range(6): M.add('drum',(tha() if i%2 else dhin()),11.25+i*.125,.12+.03*i,.1)
M.add('drum',thum(),12,.95); M.add('drum',dhin(),12,.4)
for b in np.arange(4,12,.5): M.add('shaker',shaker(),b,.10 if b%1 else .06,.4)
for b,m in ((0,86),(2,83),(4,90),(6,88),(8,86),(10,93),(12,98),(12.5,93),(13,90),(13.5,86),(14.25,98)): M.add('bells',bell(m),b,.13,.5 if m%2 else -.5)
for i,m in enumerate((62,64,66,69,71,74,76,78,81,83,86,88)): M.add('harp',veena(m,1.6,.8),11+i*.083,.17,-.7+.12*i)
t=np.arange(int(1.9*SR))/SR; M.add('cymbal',flt(rng.normal(0,1,len(t)),lo=4500)*(t/1.9)**3,12-1.9/B,.13); t=np.arange(int(2.4*SR))/SR
for p in (-.5,.5): M.add('cymbal',flt(rng.normal(0,1,len(t)),lo=5200)*np.exp(-t*2.2),12,.12,p)
# ---- room
t=np.arange(int(2.2*SR))/SR; ir=np.stack([flt(rng.normal(0,1,len(t)),180,6500)*np.exp(-t*3.0)*np.clip(t/.012,0,1) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0))
send=dict(strings=.35,cello=.2,choir=.5,flute=.42,veena=.28,piano=.28,bells=.5,harp=.45,drum=.14,cymbal=.2,shaker=.1,bass=0)
TARGET=dict(flute=-15,strings=-16.5,cello=-20,bass=-19.5,choir=-20.5,piano=-18.5,veena=-19,drum=-18.5,shaker=-34,bells=-26,harp=-28,cymbal=-31)      # how loud each instrument is in the band
for k,v in TARGET.items(): q=M.t[k]; q*=10**((v-20*np.log10(np.sqrt((q**2).mean())))/20)
out=sum(M.t.values()); wet=sum(M.t[k]*v for k,v in send.items() if v and k in M.t); out=out+np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in (0,1)],1)*.8
out=np.stack([flt(out[:,c],lo=32) for c in (0,1)],1); f=np.ones(N); k=int(1.1*SR); f[-k:]=np.cos(np.linspace(0,np.pi/2,k))**1.5; f[:240]=np.linspace(0,1,240); out*=f[:,None]
out/=np.abs(out).max(); out=np.tanh(out*1.25)/np.tanh(1.25)*.62
w=wave.open('music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for k,v in M.t.items(): print(k,round(r(v),1))
print('loudness per second',[round(r(out[i*SR:(i+1)*SR]),1) for i in range(10)],len(M.t),'instruments')

if __import__('sys').argv[1:]==['check']:
    for n,x,m in (('veena',veena(74,2),74),('veena low',veena(62,2),62),('piano',piano(66,2),66),('flute',flute([(0,81,3)])[SR//2:SR*3//2],81),('strings',strings(69,2),69)):
        X=np.abs(np.fft.rfft(x*np.hanning(len(x)),2**20)); f=np.fft.rfftfreq(2**20,1/SR); s=(f>F(m)*.94)&(f<F(m)*1.06); print(n,'off by',round(1200*np.log2(f[s][X[s].argmax()]/F(m)),1),'cents')
