"""10 s thank-you ending: evening village, the host says thanks, the people join, a golden key opens our lock on the last chord."""
import sys,os,math,random,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw
import vid_people as P, vid_core as C, vid_dress as DR
from vid_core import fnt, INK, clamp, put, sparkle, graphemes, ease_back
W,H,FPS,D=1920,1080,24,10.0; B=.625; HOST=os.environ.get('VID_HOST','duo')      # both hosts, always
io=lambda p:(lambda x:x*x*(3-2*x))(clamp(p)); K='#17120f'
def sheet(w,h,S=2): im=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); return im,ImageDraw.Draw(im),S
def sky():
    st=[(0,(58,38,92)),(.32,(142,62,110)),(.58,(236,120,84)),(.78,(255,190,104)),(1,(255,224,150))]; y=np.linspace(0,1,H)
    a=np.stack([np.interp(y,[s[0] for s in st],[s[1][c] for s in st]) for c in range(3)],1)[:,None].repeat(W,1); yy,xx=np.mgrid[0:H,0:W]; g=np.exp(-(((xx-960)/620)**2+((yy-650)/330)**2)); a=a+g[...,None]*np.array([70,60,30]); im=Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA')
    l,d,S=sheet(W,H); d.ellipse([(960-190)*S,(610-190)*S,(960+190)*S,(610+190)*S],fill=(255,238,176,255)); im.alpha_composite(l.resize((W,H),Image.LANCZOS)); return im
def hills():
    l,d,S=sheet(W,H)
    for y,amp,f,ph,c in ((640,46,310,.4,'#8a4a78'),(712,40,240,2.1,'#6b3a68')): d.polygon([(0,H*S)]+[(x*S,(y+amp*math.sin(x/f+ph)+14*math.sin(x/71+ph))*S) for x in range(0,W+20,10)]+[(W*S,H*S)],fill=c)
    c='#4a2a50'
    for x,w,h in ((90,190,92),(330,150,78),(1450,170,86),(1700,210,100)):      # small houses with lit windows
        y=772; d.rectangle([x*S,(y-h)*S,(x+w)*S,(y+20)*S],fill=c); d.polygon([((x-22)*S,(y-h)*S),((x+w/2)*S,(y-h-62)*S),((x+w+22)*S,(y-h)*S)],fill='#3a2044')
        for q in (.22,.62): d.rounded_rectangle([(x+w*q)*S,(y-h*.68)*S,(x+w*q+30)*S,(y-h*.68+36)*S],5*S,fill='#ffd36b')
    for x,h,ln in ((250,330,24),(560,250,-18),(1380,270,20),(1640,360,-26),(1860,300,-20)):     # palm trees
        y=790; q=[(x+ln*(i/20)**2,y-h*i/20) for i in range(21)]; d.line([(a*S,b*S) for a,b in q],fill='#331c3c',width=13*S,joint='curve'); tx,ty=q[-1]
        for a in range(-200,30,25):
            r=math.radians(a); p=[(tx+96*u*math.cos(r),ty+96*u*math.sin(r)+58*u*u) for u in np.linspace(0,1,12)]; d.polygon([(m*S,(n-9*math.sin(math.pi*i/11))*S) for i,(m,n) in enumerate(p)]+[(m*S,(n+7*math.sin(math.pi*i/11))*S) for i,(m,n) in reversed(list(enumerate(p)))],fill='#331c3c')
    d.polygon([(0,H*S),(0,790*S)]+[(x*S,(782+10*math.sin(x/260))*S) for x in range(0,W+20,20)]+[(W*S,H*S)],fill='#b8683f')
    for i in range(26): x=random.Random(i).randint(0,W); y=random.Random(i+99).randint(812,1050); d.line([(x*S,y*S),((x+60)*S,y*S)],fill='#9c5433',width=4*S)
    d.ellipse([460*S,850*S,1460*S,1020*S],fill=(255,206,120,60)); return l.resize((W,H),Image.LANCZOS)
SKY,HILL=sky(),hills()
def glow(r,c,k=1.0): y,x=np.mgrid[-r:r,-r:r]/r; a=np.clip(1-np.hypot(x,y),0,1)**2*255*k; return Image.fromarray(np.dstack([np.full((2*r,2*r),v,float) for v in c]+[a]).astype('uint8'),'RGBA')
def lantern(h):
    w=int(h*.74); m=int(h*1.1); im=glow(m,(255,176,70),.55); l,d,S=sheet(2*m,2*m); x,y=m,m
    d.polygon([((x-w*.42)*S,(y-h*.5)*S),((x+w*.42)*S,(y-h*.5)*S),((x+w*.5)*S,(y+h*.1)*S),((x+w*.32)*S,(y+h*.5)*S),((x-w*.32)*S,(y+h*.5)*S),((x-w*.5)*S,(y+h*.1)*S)],fill='#ff9a3d',outline=K,width=max(2,int(h*.045))*S); d.ellipse([(x-w*.24)*S,(y-h*.02)*S,(x+w*.24)*S,(y+h*.42)*S],fill='#ffe08a'); im.alpha_composite(l.resize((2*m,2*m),Image.LANCZOS)); return im
LAN={h:lantern(h) for h in (34,52,78,112)}; RN=random.Random(5)
LS=sorted([(h,RN.uniform(40,W-40),RN.uniform(0,1),RN.uniform(0,6.3)) for h,n in ((34,14),(52,9),(78,6),(112,3)) for _ in range(n)])
def petal(c,a):
    l,d,S=sheet(44,44,3); d.ellipse([10*S,3*S,34*S,41*S],fill=c,outline=K,width=2*S); return l.resize((44,44),Image.LANCZOS).rotate(a,resample=Image.BICUBIC)
PET=[petal(c,a) for c in ('#ff6f91','#ffc83d','#ff9a3d','#ffe9c9') for a in range(0,180,30)]
def key_img(s=1.0):
    l,d,S=sheet(230,110,3); f='#ffc83d'
    for w,c in ((9,K),(0,f)):
        d.ellipse([(12-w*.5)*S,(14-w*.5)*S,(94+w*.5)*S,(96+w*.5)*S],fill=c); d.rounded_rectangle([(84-w*.5)*S,(45-w*.5)*S,(214+w*.5)*S,(65+w*.5)*S],6*S,fill=c)
        for x in (160,190): d.rounded_rectangle([(x-w*.5)*S,(60-w*.5)*S,(x+16+w*.5)*S,(92+w*.5)*S],4*S,fill=c)
    d.ellipse([34*S,36*S,72*S,74*S],fill=K); d.arc([22*S,24*S,84*S,86*S],190,260,fill='#fff3c0',width=6*S); return l.resize((int(230*s),int(110*s)),Image.LANCZOS)
def lock_img(op):
    l,d,S=sheet(240,300,3); up=34*op; f='#ffc83d'
    for w,c in ((34,K),(20,'#dfe5ee')): d.arc([(62+17-w/2)*S,(40-up+17-w/2)*S,(178-17+w/2)*S,(170-up)*S],180,360,fill=c,width=w*S); d.rectangle([(79-w/2)*S,(100-up)*S,(79+w/2)*S,150*S],fill=c); d.rectangle([(161-w/2)*S,(100-up)*S,(161+w/2)*S,(150-up*1.25+(0 if op else 0))*S],fill=c)
    d.rounded_rectangle([34*S,132*S,206*S,276*S],26*S,fill=f,outline=K,width=8*S); d.rounded_rectangle([50*S,148*S,190*S,166*S],8*S,fill='#ffe79a'); d.ellipse([100*S,178*S,140*S,218*S],fill=K); d.polygon([(112*S,205*S),(128*S,205*S),(136*S,250*S),(104*S,250*S)],fill=K); return l.resize((240,300),Image.LANCZOS)
KEY=key_img(.8).transpose(Image.FLIP_LEFT_RIGHT); LOCK=[lock_img(i/5) for i in range(6)]
def gold(text,px):
    f=fnt(px); w=int(f.getlength(text))+80; h=int(px*1.75); base=Image.new('L',(w,h),0); d=ImageDraw.Draw(base); d.text((w/2,h/2),text,font=f,fill=255,anchor='mm'); o=Image.new('L',(w,h),0); ImageDraw.Draw(o).text((w/2,h/2),text,font=f,fill=255,anchor='mm',stroke_width=int(px*.075),stroke_fill=255)
    im=Image.new('RGBA',(w,h),(0,0,0,0)); im.paste(Image.new('RGBA',(w,h),(60,18,30,255)),(0,int(px*.05)),o); im.paste(Image.new('RGBA',(w,h),(60,18,30,255)),(0,0),o); y=np.linspace(0,1,h)[:,None]; g=np.dstack([np.interp(y,[.2,.55,.8],v).repeat(w,1) for v in ((255,255,255),(246,205,150),(196,70,30))]); im.paste(Image.fromarray(g.astype('uint8')).convert('RGBA'),(0,0),base); return im
BIG=gold('நன்றி!',190); LINE=gold('உங்க ஆதரவு தான் எங்க சாவி',74)
def ribbon():
    a,b='விடை Unlock','Thanks for Watching'; f,g=fnt(54),fnt(46); wa,wb=f.getlength(a),g.getlength(b); w=int(wa+wb+170); l,d,S=sheet(w,104); d.rounded_rectangle([5*S,5*S,(w-5)*S,99*S],47*S,fill='#fff6e0',outline=K,width=6*S); d.rounded_rectangle([5*S,5*S,(wa+84)*S,99*S],47*S,fill='#ffc83d',outline=K,width=6*S); im=l.resize((w,104),Image.LANCZOS); d=ImageDraw.Draw(im); d.text((44,52),a,font=f,fill=K,anchor='lm'); d.text((wa+112,52),b,font=g,fill='#8e1022',anchor='lm'); return im
RIB=ribbon(); FLASH=glow(700,(255,240,180),1.0)
# look, x, ground, size, pose, flip, phase, beat when they come in
CAST=[('grandmother',190,925,1.0,'namaste',0,.2,5),('youngman',375,900,.98,'wave',1,.9,6.5),('schoolgirl',545,955,1.0,'wave',1,1.7,4.5),('farmer',715,905,1.0,'namaste',0,2.3,5.5),('autodriver',1205,905,1.0,'namaste',0,1.2,5),('littleboy',1375,955,1.05,'wave',0,.4,4.5),('mother',1545,905,1.0,'namaste',0,2.8,6),('collegeboy',1730,920,1.0,'wave',0,1.9,7)]
for q in CAST: assert q[0] in P.PEOPLE,q[0]
if HOST=='duo': CAST=[(q[0],q[1]+(-52 if q[1]<960 else 52),*q[2:]) for q in CAST]      # room for two hosts in the middle
OPEN=12*B
def world(fr,t):
    z=1.62-.62*io((t-1.5)/2.3)+.035*io((t-4)/6); e=io((t-1.5)/2.3); cy=570-30*e; sy=640-124*e; X=lambda x,k=1:960+(x-960)*(1+(z-1)*k); Y=lambda y,k=1:sy+(y-cy)*(1+(z-1)*k)-(1-k)*(sy-cy); return z,X,Y
def layer(im,z,X,Y,k):
    s=1+(z-1)*k; M=np.float32([[s,0,X(0,k)],[0,s,Y(0,k)]]); a=cv2.warpAffine(np.asarray(im),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return Image.fromarray(a)
def frame(t):
    z,X,Y=world(None,t); fr=layer(SKY,z,X,Y,.25).convert('RGB')
    def lans(sz):
        for h,x,p,ph in LS:
            if h in sz: v={34:.045,52:.06,78:.085,112:.115}[h]; q=(p+v*t*1.5)%1.25; y=H*1.0-q*H*1.12; im=LAN[h]; a=clamp((t-.3)/1.2); 
            else: continue
            if y>820: continue
            a*=clamp((820-y)/90); im2=im
            if a<.99: im2=im.copy(); im2.putalpha(im.getchannel('A').point(lambda v_,a=a:int(v_*a)))
            fr.paste(im2,(int(x+14*math.sin(t*.9+ph)-im.width/2),int(y-im.height/2)),im2)
    lans((34,52)); h=layer(HILL,z,X,Y,.8); fr.paste(h,(0,0),h); lans((78,112))
    if t>OPEN-.05: k=clamp((t-OPEN+.05)/.25)*(1-.55*clamp((t-OPEN-.2)/1.6)); f=FLASH.copy(); f.putalpha(FLASH.getchannel('A').point(lambda v:int(v*k))); fr.paste(f,(960-700,330-700),f)
    def petals(ids):
        if t<=OPEN: return
        for i in ids:     # petals from the opened lock
            r=random.Random(i); u=t-OPEN-r.random()*.35
            if u<=0: continue
            an=r.uniform(0,6.283); sp=r.uniform(330,1250); f=1-math.exp(-u*2.2); x=1130+sp*math.cos(an)*f*1.2+22*math.sin(u*3+i); y=yb+60+sp*.55*math.sin(an)*f-60*f+135*u*u*.55+60*u; im=PET[(i+int(u*7))%len(PET)]
            if ids[0]>=74:      # in front of the hosts, but never over a face
                a=min([clamp((math.hypot(x+22-X(fx),(y+22-Y(568))*.9)-135)/60) for fx in ((842,1078) if HOST=='duo' else (960,))])
                if a<=0: continue
                if a<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v,a=a:int(v*a)))
            if -40<x<W+40 and y<H+40: fr.paste(im,(int(x),int(y)),im)
    yb=150-14*io((t-1.5)/2); petals(range(74))
    for look,x,g,s,pose,fl,ph,b in sorted(CAST,key=lambda c:c[2]):
        p=(t-b*B)/.45
        if p<=0: continue
        sc=s*max(.3,ease_back(clamp(p))); hop=(1-clamp(p))*26-(12*abs(math.sin((t-OPEN)*math.pi/B))*(1-clamp((t-OPEN)/1.9)) if t>OPEN else 0); fl2=bool(fl)
        P.char(fr,look,X(x),Y(g)+hop,t,('down',pose,clamp((p-.6)/.8)),False,fl2,sc*z,clamp(p*2),phase=ph,face='happy')
    pose=('down','namaste',clamp((t-.45)/.45)) if t<OPEN else ('namaste','wave',clamp((t-OPEN)/.3))
    for who,x in ((HOST,960),) if HOST!='duo' else (('boy',1078),('girl',842)): P.char(fr,DR.look(who,DR.ENDING),X(x),Y(965),t,pose,False,False,(1.16 if HOST!='duo' else 1.1)*z,1,phase=.6 if who!='boy' or HOST!='duo' else 1.5,face='happy')
    petals(range(74,96))
    # words
    put(fr,BIG,960,yb,t,.55,None,.45); put(fr,LINE,960,yb+162,t,5*B,None,.4)
    if t>6*B:       # the lock waits right of the word, the key flies in with the melody and opens it on the last chord
        lx,ly=1395,yb+8; put(fr,LOCK[int(round(5*clamp((t-OPEN)/.18)))].resize((132,165),Image.LANCZOS),lx,ly,t,6*B,None,.4)
        a=8*B; q=io((t-a)/(OPEN-.18-a))
        if t>a and t<OPEN+.02: x0,y0=1850,400; px=x0+(lx+112-x0)*q; py=y0+(ly+34-y0)*q-90*math.sin(math.pi*q); k=KEY.rotate(-200*(1-q),resample=Image.BICUBIC,expand=True); put(fr,k,px,py,t,a,None,.25); sparkle(fr,px,py,t,3,7,60)
    if t>OPEN:
        sparkle(fr,1395,yb,t,7,16,170); sparkle(fr,760,yb+20,t,9,12,260)
    put(fr,RIB,960,1020,t,OPEN+.25,None,.45)
    if t<.4: fr=Image.blend(Image.new('RGB',(W,H)),fr,t/.4)
    if t>D-.8: fr=Image.blend(Image.new('RGB',(W,H)),fr,clamp((D-1/FPS-t)/.75))
    return fr
if __name__=='__main__':     # python3 thanks.py still 4 9        python3 thanks.py seg 0 240 out.mp4   (render.py does this by itself)
    if sys.argv[1]=='still': [frame(float(a)).save(f'thanks_{float(a):05.2f}.jpg',quality=92) for a in sys.argv[2:]]
    else:
        n0,n1,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-threads','1','-pix_fmt','yuv420p','-g','48',out+'.part.mp4'],stdin=subprocess.PIPE)
        for n in range(n0,n1): p.stdin.write(frame(n/FPS).tobytes())
        p.stdin.close()
        if p.wait(): sys.exit(1)
        os.replace(out+'.part.mp4',out)
