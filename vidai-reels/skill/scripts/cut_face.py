"""Makes a leader for the reels out of one picture with cartoon heads on a green background (2 rows of 3, or one row).
python3 cut_face.py PICTURE.png NAME "map" [--skin "#f2a063"] [--hair "#2a2022"] [--tilt 0] [--jaw "x,y x,y ..."]
map   = which head shows which feeling, heads counted from 0, row by row: "smile:0 happy:1 laugh:1 curious:2 worry:3 rest:4". rest is needed.
tilt  = degrees to straighten the heads (+ turns them clockwise).   jaw = only if the heads have a neck: the line under the beard in the 311 x 388 picture of a head (see NAME_grid.jpg); all below is cut off.
Writes NAME.js (faces, ready, hero, cmLook) and NAME_grid.jpg. Look at the grid, then at the person in a still, before it is saved in the store."""
import sys,io,base64,re,json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
A=sys.argv[1:]
def opt(n,d):
    if n in A:i=A.index(n);v=A[i+1];del A[i:i+2];return v
    return d
skin=opt('--skin','#f2a063');hair=opt('--hair','#2a2022');tilt=float(opt('--tilt','0'));jaw=opt('--jaw','');pic,name,mp=A
M={k:int(v) for k,v in(q.split(':') for q in mp.split())}
if 'rest' not in M:sys.exit('the map needs rest:N')
im=np.asarray(Image.open(pic).convert('RGB')).astype(float);r,g,b=im[...,0],im[...,1],im[...,2];ex=g-np.maximum(r,b);a=np.clip(1-(ex-20)/120,0,1);o=im.copy();o[...,1]=np.minimum(g,np.maximum(r,b)+8)
lab,n=nd.label(a>.5);big=[i+1 for i,s in enumerate(nd.find_objects(lab)) if (lab[s]==i+1).sum()>im.shape[0]*im.shape[1]*.008];obj=nd.find_objects(lab);box={i:obj[i-1] for i in big};h=np.median([box[i][0].stop-box[i][0].start for i in big])
big.sort(key=lambda i:(round(box[i][0].start/h),box[i][1].start));print(len(big),'heads')
if max(M.values())>=len(big):sys.exit('the map names a head that is not there')
rgb=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5));H=[]
for i in big:
    y,x=box[i];y=slice(max(0,y.start-3),y.stop+3);x=slice(max(0,x.start-3),x.stop+3);al=(a*nd.binary_dilation(lab==i,iterations=2))[y,x]*255;f=Image.fromarray(np.dstack([o[y,x],al]).clip(0,255).astype('uint8'))
    if tilt:f=f.rotate(-tilt,Image.BICUBIC)
    if jaw:f=f.resize((311,388),Image.LANCZOS)
    H.append(f)
G=Image.new('RGB',(933,1164),(90,90,220));q=H[M['rest']].resize((933,1164));G.paste(q,(0,0),q);d=ImageDraw.Draw(G)
for k in range(0,388,20):
    d.line((0,k*3,933,k*3),fill=(200,200,255));d.text((2,k*3),str(k),fill='yellow')
    if k<311:d.line((k*3,0,k*3,1164),fill=(200,200,255));d.text((k*3,2),str(k),fill='yellow')
G.save(name+'_grid.jpg')
W,T,CH,HW=466,582,518,448      # every head ends on the same canvas: chin line at y 518, head 448 wide: kit/actor.js puts the neck there
out=[]
for f in H:
    if jaw:
        J=[tuple(map(float,p.split(','))) for p in jaw.split()];m=Image.new('L',(311*4,388*4),0);ImageDraw.Draw(m).polygon([(0,0),(1244,0),(1244,J[-1][1]*4)]+[(x*4,y*4) for x,y in J[::-1]]+[(0,J[0][1]*4)],fill=255);F=f.resize(m.size,Image.LANCZOS);q=np.asarray(F).copy();q[...,3]=np.minimum(q[...,3],np.asarray(m));on=q[...,3]>128;e=on&~nd.binary_erosion(on,iterations=18);e[:1000]=False;q[e]=(11,11,16,255);f=Image.fromarray(q)
    f=f.crop(f.getchannel('A').point(lambda v:255*(v>40)).getbbox());k=min(HW/f.width,(CH-4)/f.height);f=f.resize((round(f.width*k),round(f.height*k)),Image.LANCZOS);c=Image.new('RGBA',(W,T));c.paste(f,((W-f.width)//2,CH-f.height),f);out.append(c)
# back of the head: same outline in the colour of the hair, shorter, with a few strands
f=np.asarray(out[M['rest']]);al=f[...,3].copy();yy,xx=np.mgrid[:T,:W];al[yy>CH-40]=0;c=rgb(hair);q=np.zeros_like(f);q[...,:3]=c
B=Image.fromarray(q);d=ImageDraw.Draw(B);li=tuple(min(255,v+34) for v in c);dk=tuple(int(v*.45) for v in c)
for k in range(-6,7):d.line([(W/2+k*14+np.sin(t*3+k)*6+k*22*np.sin(t*1.7),20+t*(CH-60)) for t in np.linspace(0,1,24)],fill=li if k%2 else dk,width=5)
q=np.asarray(B).copy();q[...,3]=al;on=al>128;q[on&~nd.binary_erosion(on,iterations=8)]=(11,11,16,255);q[...,3]=al;out.append(Image.fromarray(q));M['back']=len(out)-1
def u(i):s=io.BytesIO();i.save(s,'WEBP',quality=93,alpha_quality=100,method=6);return 'data:image/webp;base64,'+base64.b64encode(s.getvalue()).decode()
hand='#%02x%02x%02x'%tuple(min(255,v+14) for v in rgb(skin))
open(name+'.js','w').write('const S=['+','.join('"'+u(i)+'"' for i in out)+'];\nexport const FC=S.map(s=>{const i=new Image();i.src=s;return i;});\nexport const ready=Promise.all(FC.map(i=>i.decode()));\n'+f'export const hero = {{ faces: FC, faceMap: {json.dumps(M)}, neck: "{skin}", hand: "{hand}", h: 1.76, build: 1.16, seed: 44, hair: {{ style: "side", color: "{hair}" }}, top: {{ style: "shirt", color: "#ffffff", button: "#b9bcc8", cuff: "#ffffff" }}, low: {{ style: "pants", color: "#26345e" }}, shoe: "#15151c" }};\nexport const coat = {{ ...hero, top: {{ style: "suit", color: "#20222d", inner: "#ffffff", cuff: "#ffffff" }} }};\nexport const veshti = {{ ...hero, low: {{ style: "veshti", color: "#fbf8ee", border: "#b5342e" }}, shoe: "#5a3320" }};\n');print(name+'.js')
