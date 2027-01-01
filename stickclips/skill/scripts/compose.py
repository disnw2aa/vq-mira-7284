"""Our own tunes, composed in code for the StickClips reels and played with recorded instruments of the FluidR3 set (MIT / CC BY, free for commercial videos).
python3 compose.py SAMPLES OUT [name]   SAMPLES = FluidR3_GM folder of github.com/paulrosen/midi-js-soundfonts
Each tune = 16 bars that loop without a seam, saved as six layers (drums perc bass chords tune spice), so music.py can build the story with them."""
import sys,os,subprocess,json,numpy as np,soundfile as sf
SD,OUT=sys.argv[1:3];SR=44100;N='C Db D Eb E F Gb G Ab A Bb B'.split();C={}
def smp(ins,m):
    if (ins,m) not in C:
        f=f'{SD}/{ins}-mp3/{N[m%12]}{m//12-1}.mp3';C[ins,m]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32) if os.path.exists(f) else np.zeros(1,np.float32)
        x=C[ins,m];k=np.flatnonzero(np.abs(x)>.004);C[ins,m]=x[max(0,k[0]-40):] if len(k) else x
    return C[ins,m]
class Lay:
    def __init__(s,T):s.T=T;s.b=np.zeros(int(T*2*SR)+SR*5,np.float32);s.r=np.random.default_rng(3)
    def hit(s,t,ins,m,v=.8,d=None):
        x=smp(ins,m);t=max(0,t+s.r.normal(0,.003));v*=s.r.uniform(.93,1.05)
        if d:
            n=min(len(x),int((d+.09)*SR));x=x[:n].copy();q=min(n,int(.09*SR));x[-q:]*=np.linspace(1,0,q)
        for k in(0,s.T):i=int((t+k)*SR);s.b[i:i+len(x)]+=x[:len(s.b)-i]*v
    def out(s):n=int(s.T*SR);return s.b[n:2*n]    # second round: tails of the end ring into the start
K=dict(kick=36,snare=38,clap=39,hat=42,open=46,crash=49,tamb=54,bell=56,bh=60,bl=61,cm=62,co=63,cl=64,th=65,tl=66,shake=70,clave=75,wh=76,wl=77,rim=37,tomh=50,tomm=47,toml=43,ride=51)
def deg(root,scale,tok):
    o=12*(tok.count("'")-tok.count(','));d=tok.strip("',#b");a=tok.count('#')-tok.count('b');d=int(d)-1;return root+scale[d%7]+12*(d//7)+o+a
MIN=[0,2,3,5,7,8,11];NAT=[0,2,3,5,7,8,10];MAJ=[0,2,4,5,7,9,11];PHR=[0,1,4,5,7,8,10]
class Song:
    def __init__(s,name,bpm,steps,root,scale,chords,swing=0):
        s.name,s.bpm,s.steps,s.root,s.scale,s.ch,s.sw=name,bpm,steps,root,scale,chords,swing
        s.beat=60/bpm;s.bar=s.beat*4;s.st=s.bar/steps;s.T=s.bar*16;s.L={k:Lay(s.T) for k in'drums perc bass chords tune spice'.split()}
    def at(s,bar,i):return bar*s.bar+i*s.st+(s.sw*s.st if s.steps==16 and i%2 else 0)
    def pat(s,lay,ins,pats,bars=range(16),v=.8):   # pats: {note: "x..o"}; X loud, x middle, o soft
        for b in bars:
            for n,p in pats.items():
                p=p.replace(' ','').replace('|','')
                for i,c in enumerate(p):
                    if c in'Xxo':s.L[lay].hit(s.at(b,i*s.steps/len(p)),ins,K.get(n,n) if isinstance(n,str) else n,v*{'X':1,'x':.72,'o':.42}[c])
    def tri(s,c,root=None):    # chord degree -> three notes
        r=(root or s.root);return[deg(r,s.scale,str(c+k)) for k in(0,2,4)]
    def comp(s,lay,ins,p,oct=0,v=.5,d=None,bars=range(16),strum=.012,power=False):    # power: root and fifth only (drone), no clash with a raga tune
        for b in bars:
            for i,c in enumerate(p.replace(' ','')):
                if c in'Xxo':
                    for k,m in enumerate(s.tri(s.ch[b%len(s.ch)])[::2 if power else 1]):
                        while m+oct>s.root+oct+9:m-=12
                        s.L[lay].hit(s.at(b,i*s.steps/len(p.replace(' ','')))+k*strum,ins,m+oct,v*{'X':1,'x':.75,'o':.5}[c],d or s.st*1.6)
    def bass(s,lay,ins,p,oct=-24,v=.8,d=1.7,bars=range(16)):    # r root, f fifth, o octave, t third, l leading tone
        for b in bars:
            c=s.ch[b%len(s.ch)];a=s.tri(c);nx=s.tri(s.ch[(b+1)%len(s.ch)])[0];M=dict(r=a[0],t=a[1],f=a[2],o=a[0]+12,l=nx-1,F=a[2]-12)
            q=p.replace(' ','')
            for i,k in enumerate(q):
                if k in M:s.L[lay].hit(s.at(b,i*s.steps/len(q)),ins,M[k]+oct,v,s.st*d*(s.steps/len(q)))
    def mel(s,lay,ins,text,bar=0,oct=0,v=.7,leg=.95,dbl=None):   # "5:2 .:2 6:4": degree:steps, . = rest
        t=bar*s.steps
        for w in text.replace('|',' ').split():
            n,l=w.split(':');l=float(l)
            if n!='.':
                m=deg(s.root,s.scale,n)+oct;b,i=int(t//s.steps),t%s.steps
                for g,(ii,oo,vv) in enumerate([(ins,0,1)]+(dbl or[])):s.L[lay].hit(s.at(b,i)+g*.006,ii,m+oo,v*vv,l*s.st*leg)
            t+=l
        assert abs(t-bar*s.steps-round((t-bar*s.steps)/s.steps)*s.steps)<1e-6,(s.name,text[:30],t)
    def save(s):
        d=f'{OUT}/{s.name}';os.makedirs(d,exist_ok=True);L={k:l.out() for k,l in s.L.items()};W=dict(drums=1,perc=.85,bass=.9,chords=.62,tune=.95,spice=.62)
        rms=lambda x:np.sqrt((x**2).mean()+1e-9)
        for k in L:L[k]=L[k]/rms(L[k])*.075*W[k]
        for k in('chords','tune','spice'):   # small warm room
            x=L[k];n=len(x);ir=np.random.default_rng(1).standard_normal(int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR*6.5);ir[:int(.012*SR)]=0;ir=np.convolve(ir,np.ones(6)/6,'same');y=np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(ir,n),n);L[k]=(x+y/rms(y)*rms(x)*.22).astype(np.float32)
        mix=sum(L.values());p=np.abs(mix).max()
        for k,x in L.items():
            x=np.tanh(x/p*1.25*.9)   # soft top
            sf.write('/tmp/_l.wav',x,SR);subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_l.wav','-ar','44100','-ac','1','-b:a','64k',f'{d}/{k}.mp3'],check=True)
        sf.write(f'{OUT}/{s.name}_full.wav',np.tanh(mix/p*1.25*.9),SR);json.dump(dict(bpm=s.bpm,bar=s.bar,bars=16,length=s.T),open(f'{d}/info.json','w'));print(s.name,s.bpm,'bpm',round(s.T,1),'s')
only=sys.argv[3] if len(sys.argv)>3 else None;S={}
def song(f):S[f.__name__]=f;return f
@song
def kuthu():   # street-drum dance, 12/8, nadaswaram-like reed and brass
    s=Song('kuthu',138,12,57,PHR,[1,1,1,1,1,1,1,1,4,4,1,1,1,1,1,1]);A=range(16);F=[3,7,11,15];G=[b for b in A if b not in F]
    s.pat('drums','percussion',{'kick':'X..x..X..x..','snare':'...X..o..X.o','hat':'x.ox.ox.ox.o'},v=.9);s.pat('drums','percussion',{'crash':'X...........'},[0,8],.55)
    for n,p in{45:'X.oX..X.oX..',52:'..x..xx..x.x'}.items():s.pat('perc','taiko_drum',{n:p},G,.95)
    s.pat('perc','taiko_drum',{45:'XxxXxxXxxXXX',52:'.xx.xx.xx.xx'},F,.95);s.pat('perc','percussion',{'th':'X.xx.xX.xxxx','tl':'.o..o..o....','clap':'......X.....','tamb':'x.xx.xx.xx.x'},v=.62)
    s.bass('bass','electric_bass_finger','r..r.or..f.r',v=.9,d=1.5);s.comp('chords','acoustic_guitar_steel','..x..x..x.xx',0,.5,power=True);s.comp('chords','accordion','X.....x..x..',0,.35,.28,power=True)
    a="1:2 1:1 2:2 3:1 4:2 3:1 2:2 1:1 | 2:3 3:2 2:1 1:6 | 4:2 4:1 5:2 4:1 3:2 2:1 3:3 | 2:1 3:1 2:1 1:3 .:6"
    b="5:2 5:1 6:2 5:1 4:2 3:1 4:3 | 3:2 4:1 3:2 2:1 1:6 | 6:2 5:1 4:2 3:1 2:2 3:1 4:3 | 3:1 2:1 1:1 2:1 1:2 1:3 .:3"
    for q,(m,o) in enumerate([(a,12),(a,12),(b,12),(b,12)]):s.mel('tune','shanai',m,q*4,o,.62,1,[('trumpet',-12,.55)] if q%2 else [('clarinet',0,.5)])
    for b in(1,5,9,13):s.comp('spice','brass_section','......X.xX..',0,.6,.2,[b],power=True)
    for b in F:s.mel('spice','brass_section',"5:1 5:1 5:1 6:1 5:1 4:1 3:1 2:1 1:4",b,0,.6)
    s.pat('spice','agogo',{69:'x..x.xx..x.x',74:'..x....x..x.'},v=.3);return s
@song
def comedy():   # funny walking tune: tuba, clarinet, xylophone, banjo
    s=Song('comedy',132,16,55,MAJ,[1,1,5,5,5,5,1,1,4,4,1,6,2,5,1,1],.22);A=range(16)
    s.pat('drums','percussion',{'kick':'X.......X.......','snare':'....X.......X..o','hat':'x.x.x.x.x.x.x.x.'},v=.75);s.pat('drums','percussion',{'snare':'....X...X.X.XXXX'},[7,15],.6)
    s.pat('perc','percussion',{'wh':'x..x..x...x.x...','wl':'.......x.......x','clap':'....x.......x...','shake':'o.x.o.x.o.x.o.x.'},v=.6);s.bass('bass','tuba','r.......f.......',-24,.95,2.4);s.bass('bass','tuba','r...F...t...l...',-24,.9,2.2,[3,7,11,15]);s.bass('bass','pizzicato_strings','r.......f.......',-12,.5,2)
    s.comp('chords','banjo','....X..x....X.x.',12,.55);s.comp('chords','acoustic_guitar_steel','....X.......X...',0,.5);s.comp('chords','accordion','....x.......x...',0,.3,.14)
    a="3:2 4:2 5:2 .:2 5:2 6:1 5:1 3:4 | 1':2 7:2 6:2 5:2 3:4 .:4 | 2:2 3:2 4:2 .:2 4:2 5:1 4:1 2:4 | 7:2 6:2 5:2 4:2 2:4 .:4 |"
    a2="2:2 3:2 4:2 .:2 4:2 5:1 4:1 2:4 | 5:2 6:2 7:2 2':2 7:4 5:4 | 3':2 2':2 1':2 5:2 6:2 7:2 1':4 | 1':2 .:2 5:2 .:2 1:2 .:6"
    c="6:2 6:1 6:1 1':2 6:2 5:2 4:2 6:4 | 4:2 5:2 6:2 1':2 6:4 .:4 | 5:2 5:1 5:1 1':2 5:2 3:2 5:2 1':4 | 6:2 7:2 1':2 2':2 3':4 .:4"
    c2="4:2 6:2 1':2 2':2 1':2 6:2 4:4 | 7:2 5:2 2:2 4:2 7:2 2':2 4':4 | 3':1 2':1 1':2 5:2 3:2 5:2 7:2 1':4 | 1':2 .:2 5':2 .:2 1':2 .:6"
    s.mel('tune','clarinet',a,0,12,.75,.8);s.mel('tune','clarinet',a2,4,12,.75,.8,[('xylophone',12,.5)]);s.mel('tune','xylophone',c,8,12,.75,.9,[('clarinet',0,.6)]);s.mel('tune','clarinet',c2,12,12,.75,.8,[('piccolo',0,.35),('xylophone',12,.5)])
    for b in(1,3,5,9,11):s.mel('spice','bassoon',".:8 5,:2 6,:2 7,:2 1:2",b,0,.8,.7)
    for b in(7,15):s.mel('spice','trumpet',"1:2 .:2 5:2 .:2 1':2 .:6",b,0,.7,.7)
    s.pat('spice','woodblock',{72:'........x.x.....',65:'............x...'},v=.5);s.comp('spice','glockenspiel','x...............',24,.25,.8,[0,4,8,12]);return s
@song
def heist():   # sneaky but driving: slap bass, muted guitar, vibraphone, brass
    s=Song('heist',126,16,50,MIN,[1,1,1,1,4,4,1,1,6,6,5,5,1,6,5,1],.14);A=range(16)
    s.pat('drums','percussion',{'kick':'X..x..x.X.x.....','snare':'....X..o.o..X..o','hat':'x.xxx.xxx.xxx.xx','open':'..............x.'},v=.8);s.pat('drums','percussion',{'tomh':'........xx......','tomm':'..........xx....','toml':'............XX.X'},[7,15],.7)
    s.pat('perc','percussion',{'bh':'x..xx.x.x..xx.xx','bl':'..x....x..x..x..','clave':'X..x..x...x.x...','shake':'xoxoxoxoxoxoxoxo'},v=.6)
    s.bass('bass','slap_bass_1','r..r..o.r.f.F.l.',-12,.9,1.3);s.comp('chords','electric_guitar_muted','x.xx.xx.x.xx.xxx',12,.5,.1);s.comp('chords','vibraphone','..X.....x..x....',12,.5,.5);s.comp('chords','pizzicato_strings','X..x..x.X..x..x.',0,.4,.2)
    a="1:1 .:1 1:1 3:1 .:2 2:2 1:2 7,:2 1:4 | .:4 5:2 4:2 4#:2 5:2 .:4 | 1':1 .:1 1':1 7:1 .:2 5:2 4#:2 4:2 3:4 | .:4 3:1 2:1 1:2 7,:2 1:2 .:4"
    b="4:2 4:1 6:1 .:2 1':2 2':2 1':2 6:4 | .:4 4:2 5:2 6:2 4:2 .:4 | 5:2 3:1 5:1 .:2 1':2 7:2 1':2 5:4 | 4#:1 5:1 4#:1 4:1 3:2 2:2 1:4 .:4"
    c="6:2 1':2 3':4 2':2 1':2 6:4 | 1':1 .:1 1':2 7:2 6:2 4:4 .:4 | 5:2 7:2 2':4 1':2 7:2 5:4 | 4#:2 5:2 7:2 2':2 4':4 .:4"
    d="3':2 .:2 2':2 1':2 7:2 1':2 5:4 | 6:2 .:2 4:2 6:2 1':4 .:4 | 7:2 5:2 4:2 5:2 7:2 2':2 7:4 | 1':2 .:2 1':2 .:2 1:2 .:6"
    s.mel('tune','clarinet',a,0,12,.7,.75,[('vibraphone',0,.45)]);s.mel('tune','alto_sax',b,4,12,.6,.85);s.mel('tune','trumpet',c,8,0,.65,.9,[('alto_sax',0,.5)]);s.mel('tune','trumpet',d,12,0,.65,.8,[('vibraphone',12,.5)])
    s.comp('spice','brass_section','......X.........',0,.6,.16,[1,3,5,7,9,11,13]);s.comp('spice','brass_section','X..X..X.X.......',0,.65,.16,[15]);s.comp('spice','string_ensemble_1','X...............',12,.35,1.7,range(8,14));return s
@song
def festival():   # bright town feast: trumpets, accordion, fiddle, claps
    s=Song('festival',144,16,60,MAJ,[1,4,5,1,1,4,5,1,6,4,1,5,6,4,5,1]);A=range(16)
    s.pat('drums','percussion',{'kick':'X...X...X...X...','snare':'..x...x...x...x.','hat':'x.xxx.xxx.xxx.xx'},v=.8);s.pat('drums','percussion',{'crash':'X...............'},[0,8],.5);s.pat('drums','percussion',{'snare':'X.xxX.xxX.X.XXXX'},[7,15],.7)
    s.pat('perc','percussion',{'clap':'....X.......X.x.','tamb':'x.x.X.x.x.x.X.x.','co':'x..x..x.x..x..x.','cl':'......x.......xx'},v=.65);s.pat('perc','taiko_drum',{45:'X.....x.X.......'},v=.55)
    s.bass('bass','electric_bass_finger','r...f...r...F.t.',-24,.9,2);s.comp('chords','acoustic_guitar_steel','x.xxX.xxx.xxX.xx',0,.45);s.comp('chords','accordion','..X...X...X...X.',0,.45,.14);s.comp('chords','banjo','..x.x.x...x.x.x.',12,.3)
    a="5:2 1':2 1':1 2':1 1':2 3':4 1':4 | 6:2 1':2 4':2 3':2 2':4 1':4 | 7:2 2':2 2':1 3':1 2':2 4':4 2':4 | 3':2 2':2 1':2 5:2 1':4 .:4"
    a2="5:2 1':2 1':1 2':1 1':2 3':4 5':4 | 6':2 5':2 4':2 3':2 4':4 1':4 | 2':2 4':2 3':2 2':2 7:2 2':2 5':4 | 1':2 1':2 5':2 3':2 1':4 .:4"
    b="1':4 3':2 1':2 6:4 .:4 | 4':4 3':2 4':2 1':4 .:4 | 5':2 4':2 3':2 1':2 5:4 1':4 | 2':2 3':2 2':2 7:2 5:4 .:4"
    b2="6:2 1':2 3':2 6':2 5':4 3':4 | 4':2 6':2 5':2 4':2 1':4 .:4 | 2':2 2':1 3':1 4':2 2':2 7:2 2':2 5':4 | 1'':2 .:2 5':2 .:2 1':2 .:6"
    s.mel('tune','trumpet',a,0,0,.65,.85,[('accordion',0,.4)]);s.mel('tune','fiddle',a2,4,0,.65,.9,[('trumpet',0,.55)]);s.mel('tune','flute',b,8,0,.85,.95,[('fiddle',0,.5)]);s.mel('tune','trumpet',b2,12,0,.65,.85,[('fiddle',0,.5),('piccolo',0,.25)])
    for b in(3,7,11,15):s.mel('spice','trombone',".:4 5:2 5:2 6:2 7:2 "+("5:4" if s.ch[b]==5 else "1':4"),b,-12,.7,.8)
    s.comp('spice','glockenspiel','x.....x.....x...',24,.25,.6);s.comp('spice','brass_section','X.....X.........',0,.5,.2,[2,6,10,14]);return s
@song
def chase():   # fast run: strings, xylophone, snare, timpani, brass
    s=Song('chase',156,16,57,MIN,[1,1,6,6,4,4,5,5,1,1,3,3,4,4,5,1]);A=range(16)
    s.pat('drums','percussion',{'kick':'X..x....X..x....','snare':'x.xxX.xxx.xxX.xx','hat':'x...x...x...x...'},v=.7);s.pat('drums','percussion',{'crash':'X...............'},[0,8],.5)
    s.pat('perc','timpani',{45:'X.......X.......'},v=.8);s.pat('perc','percussion',{'wh':'x.x.x.x.x.x.x.x.','tamb':'....x.......x...','bell':'x.....x.....x...'},v=.45);s.pat('perc','percussion',{'tomh':'XX.X............','tomm':'.....XX.........','toml':'........XX.XX.XX'},[7,15],.7)
    s.bass('bass','acoustic_bass','r.r.f.r.r.r.F.l.',-24,.9,1.5);s.bass('bass','electric_bass_finger','r.......r.......',-24,.5,3);s.comp('chords','string_ensemble_1','x.xxx.xxx.xxx.xx',0,.5,.09);s.comp('chords','electric_guitar_muted','x.xxx.xxx.xxx.xx',0,.35,.07)
    a="1:1 2:1 3:1 5:1 1':2 5:2 3:1 5:1 3:1 2:1 1:4 | 1:1 2:1 3:1 5:1 1':2 2':2 3':2 2':2 1':4 | 6:1 7:1 1':1 3':1 6':2 3':2 1':2 6:2 3:4 | 6:2 1':2 3':2 1':2 6:4 .:4 |"
    a2="4:1 5:1 6:1 1':1 4':2 1':2 6:1 1':1 6:1 5:1 4:4 | 6:2 1':2 4':2 3':2 2':2 1':2 6:4 | 5:1 7:1 2':1 4':1 7':2 4':2 2':2 7:2 5:4 | 4':1 3':1 2':1 1':1 7:1 6:1 5:1 4:1 3:2 2:2 7,:4"
    b="5':3 5':1 5':2 4':2 3':4 1':4 | 3':2 2':2 1':2 7:2 1':4 .:4 | 5':3 5':1 6':2 5':2 3':4 5':4 | 7':2 5':2 3':2 5':2 7':4 .:4"
    b2="6':2 4':2 1':2 4':2 6':4 4':4 | 5':2 4':2 3':2 2':2 1':4 6:4 | 7:2 2':2 5':2 4':2 3':2 2':2 7:4 | 1':2 .:2 5:2 .:2 1:2 .:6"
    s.mel('tune','xylophone',a,0,12,.7,1,[('fiddle',0,.55)]);s.mel('tune','xylophone',a2,4,12,.7,1,[('fiddle',0,.55)]);s.mel('tune','trumpet',b,8,0,.6,.85,[('string_ensemble_1',12,.5)]);s.mel('tune','trumpet',b2,12,0,.6,.85,[('xylophone',12,.6)])
    s.comp('spice','brass_section','X.....X.........',0,.6,.16,[0,2,4,6,8,10,12,14]);s.comp('spice','orchestra_hit','X...............',0,.35,.5,[7]);s.mel('spice','trombone',"1:4 5:4 1:4 .:4",15,-12,.7);return s
@song
def suspense():   # something is wrong: ticking wood, low strings, harp, soft drum
    s=Song('suspense',104,16,52,MIN,[1,1,6,6,4,4,5,5,1,1,6,4,2,5,1,1]);A=range(16)
    s.pat('drums','taiko_drum',{45:'X..x....X.......'},v=.9);s.pat('drums','taiko_drum',{45:'X..x..x.X.x.xxxX'},[7,15],.9)
    s.pat('perc','percussion',{'wh':'x...x...x...x...','wl':'..x...x...x...x.','shake':'o.o.o.o.o.o.o.o.'},v=.55);s.bass('bass','acoustic_bass','r.....r.r...F...',-12,.9,2.5);s.bass('bass','cello','r...............',-12,.5,15)
    s.comp('chords','tremolo_strings','X...............',12,.5,2.2);s.comp('chords','pizzicato_strings','..x...x...x...x.',12,.5,.3)
    a="1':2 7:2 1':2 3':2 2':4 .:4 | 1':2 7:2 5:2 4:2 5:4 .:4 | 6:2 5:2 6:2 1':2 3':4 .:4 | 1':2 6:2 4:2 6:2 1':4 .:4 | 4':2 3':2 1':2 6:2 4:4 .:4 | 6:2 1':2 4':4 1':4 .:4 | 7:2 2':2 5':4 4':4 .:4 | 2':4 7:4 5:4 .:4"
    s.mel('tune','orchestral_harp',a,0,12,.9,1.5,[('clarinet',0,.35)]);s.mel('tune','oboe',a,8,12,.5,1,[('orchestral_harp',0,.7)]);s.mel('spice','vibraphone',"1:4 .:4 1:4 .:4",3,24,.4);s.mel('spice','french_horn',"1:8 5,:8",7,0,.5);s.mel('spice','french_horn',"1:8 5:4 1:4",15,0,.5);s.comp('spice','glockenspiel','........x.......',24,.2,1,[1,5,9,13]);return s
@song
def feeling():   # warm and touching: piano, flute, strings, guitar
    s=Song('feeling',92,16,55,MAJ,[1,1,6,6,4,4,5,5,1,3,6,6,4,5,1,1]);A=range(16)
    s.pat('drums','percussion',{'kick':'X.........x.....','rim':'....x.......x...','ride':'x...x...x...x...'},v=.45);s.pat('perc','percussion',{'shake':'x.o.x.o.x.o.x.o.','co':'......x.......x.'},v=.4);s.bass('bass','acoustic_bass','r.......f...r...',-24,.9,6)
    for b in A:
        t=s.tri(s.ch[b]);
        for i,k in enumerate([0,1,2,3,2,1,2,1]):s.L['chords'].hit(s.at(b,i*2),'acoustic_grand_piano',(t+[t[0]+12])[k],.55,s.st*4)
    s.comp('chords','string_ensemble_1','X...............',0,.3,2.5)
    a="3':4 2':2 1':2 5:6 .:2 | 5:2 6:2 1':4 3':6 .:2 | 3':4 2':2 1':2 6:6 .:2 | 1':2 2':2 3':4 1':6 .:2 | 6:4 1':2 2':2 4':6 .:2 | 4':2 3':2 1':4 6:6 .:2 | 2':4 3':2 2':2 7:6 .:2 | 5:4 7:4 2':6 .:2"
    b="5':4 3':2 1':2 5:6 .:2 | 3':2 5':2 7':4 5':6 .:2 | 6':4 5':2 3':2 1':6 .:2 | 1':2 3':2 6':4 3':6 .:2 | 4':4 6':2 4':2 1':6 .:2 | 2':4 4':2 2':2 7:6 .:2 | 1':4 3':2 5':2 3':6 .:2 | 1':12 .:4"
    s.mel('tune','flute',a,0,12,.9,1);s.mel('tune','fiddle',b,8,0,.55,1,[('flute',12,.55)]);s.mel('spice','cello',"1:16 1:16 6,:16 6,:16 4,:16 4,:16 5,:16 5,:16 1:16 3,:16 6,:16 6,:16 4,:16 5,:16 1:16 1:16",0,0,.5,1);s.comp('spice','glockenspiel','x.......x.......',24,.25,1,range(8,16));return s
@song
def victory():   # big proud moment: brass, timpani, strings, bells, march drums
    s=Song('victory',124,16,58,MAJ,[1,1,4,5,6,4,2,5,1,3,4,5,6,4,5,1]);A=range(16)
    s.pat('drums','percussion',{'kick':'X...x...X...x...','snare':'X.xxx.xxX.xxxxxx'},v=.7);s.pat('drums','percussion',{'crash':'X...............'},[0,4,8,12],.55);s.pat('perc','timpani',{46:'X.....x.X...x.x.'},v=.9);s.pat('perc','percussion',{'tamb':'x.x.x.x.x.x.x.x.','clap':'....X.......X...'},v=.5)
    s.bass('bass','electric_bass_finger','r..rr..rr..rF.f.',-24,.9,1.6);s.bass('bass','tuba','r.......f.......',-24,.6,4);s.comp('chords','string_ensemble_1','X.xxX.xxX.xxX.xx',0,.5,.16);s.comp('chords','acoustic_guitar_steel','X...x.x.X...x.x.',0,.45)
    a="5:3 5:1 1':4 3':4 5':4 | 5':3 4':1 3':4 1':4 5:4 | 6:3 1':1 4':4 6':4 4':4 | 5':4 4':2 3':2 2':8 | 3':3 3':1 6':4 5':4 3':4 | 4':3 3':1 1':4 6:4 1':4 | 2':4 4':4 6':4 4':4 | 5':8 7:4 2':4"
    b="5':3 5':1 3':4 1':4 5':4 | 7':4 5':4 3':8 | 6':3 6':1 4':4 1':4 6':4 | 5':4 2':4 7:8 | 6':4 3':4 1':4 3':4 | 4':4 6':4 1'':8 | 7':4 5':4 2':4 5':4 | 1'':4 .:4 1':4 .:4"
    s.mel('tune','trumpet',a,0,0,.65,.9,[('french_horn',-12,.6)]);s.mel('tune','trumpet',b,8,0,.65,.9,[('french_horn',-12,.6),('string_ensemble_1',0,.45)]);s.mel('spice','trombone',"1:8 1:8 1:8 5,:8 4,:8 4,:8 5,:8 5,:8 6,:8 6,:8 4,:8 4,:8 2,:8 2,:8 5,:8 5,:8 1:8 1:8 3,:8 3,:8 4,:8 4,:8 5,:8 5,:8 6,:8 6,:8 4,:8 4,:8 5,:8 5,:8 1:8 1:8",0,-12,.6,.8);s.comp('spice','tubular_bells','X...............',0,.3,2,[0,8]);s.comp('spice','glockenspiel','x...x...x...x...',24,.2,.5,range(8,16));return s
@song
def village():   # calm green country, but moving: flute, sitar, hand drums, claps
    s=Song('village',116,16,50,MAJ,[1,1,4,1,1,1,5,1,4,4,1,1,5,4,1,1]);A=range(16)
    s.pat('drums','percussion',{'kick':'X.....x.X.......','tamb':'..x...x...x...x.'},v=.55);s.pat('perc','percussion',{'bh':'x.xxx.x.x.xxx.xx','bl':'x.....x...x.....','co':'...x..x....x..x.','cl':'X.......X.......','clap':'....x.......x...'},v=.65);s.pat('perc','melodic_tom',{50:'X..x..x...x.x...'},v=.5)
    s.bass('bass','acoustic_bass','r.....r.f...r...',-12,.9,3);s.comp('chords','acoustic_guitar_steel','x..xx.x.x..xx.x.',12,.45,power=True);s.comp('chords','marimba','x.x...x.x.x...x.',12,.35,.3,power=True)
    a="5:2 6:2 1':4 2':2 1':2 6:4 | 5:2 3:2 5:4 1':6 .:2 | 6:2 1':2 4':4 2':2 1':2 6:4 | 5:2 6:2 5:2 3:2 1:6 .:2 | 3:2 5:2 1':4 2':2 3':2 5':4 | 3':2 2':2 1':4 5:6 .:2 | 2':2 3':2 5':4 2':2 7:2 5:4 | 6:2 5:2 3:2 2:2 1:6 .:2"
    b="6:2 1':2 4':4 6':4 4':4 | 6':2 5':2 4':2 1':2 6:6 .:2 | 5':2 3':2 1':4 3':4 5':4 | 3':2 2':2 1':2 6:2 5:6 .:2 | 2':2 3':2 5':4 7':2 5':2 2':4 | 4':2 2':2 1':4 6:6 .:2 | 3':2 5':2 3':2 2':2 1':2 6:2 5:4 | 1':12 .:4"
    s.mel('tune','flute',a,0,12,.9,.95);s.mel('tune','sitar',b,8,0,.7,1.2,[('flute',12,.6)])
    for q in(3,7,11,15):s.mel('spice','sitar',".:8 1:1 2:1 3:1 5:1 6:2 5:2",q,0,.6,1.3)
    s.pat('spice','agogo',{74:'x.......x.......'},v=.3);return s
os.makedirs(OUT,exist_ok=True)
for n,f in S.items():
    if not only or n==only:f().save()
