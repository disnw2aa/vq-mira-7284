import re, json, wave
import numpy as np
import os
AUD=os.environ.get('VID_AUDIO','voiceover.wav')
with wave.open(AUD) as wf:
    sr=wf.getframerate(); raw=wf.readframes(wf.getnframes())
x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
hop=sr//200; m=len(x)//hop
rms=np.sqrt((x[:m*hop].reshape(m,hop)**2).mean(1)); db=20*np.log10(rms+1e-9)
sil=db<-42
S=[];i=0
while i<m:
    if sil[i]:
        j=i
        while j<m and sil[j]: j+=1
        if (j-i)*0.005>=0.10: S.append((i*0.005,j*0.005))
        i=j
    else: i+=1
first=[s for s in S if s[0]==0.0]
t_start=first[0][1] if first else 0.0
S=[s for s in S if s[0]>0.01]
txt=open(os.environ.get('VID_SCRIPT','script.txt'),encoding='utf8').read()
def syl(w):
    n=0.0
    for ch in w:
        o=ord(ch)
        if 0x0B85<=o<=0x0BB9: n+=1
        elif ch=='\u0BCD': n-=0.7
    n+=sum(6 for _ in re.findall(r'\d+',w))
    return max(n,1.0)
phr=[]
for para in txt.strip().split('\n'):
    for mm in re.finditer(r'([^.?!,:]+)([.?!,:]?)',para):
        t=mm.group(1).strip(); p=mm.group(2)
        if not t: continue
        ws=t.split()
        phr.append(dict(text=t,punct=p or '.',words=ws,syl=sum(syl(w) for w in ws)))
    phr[-1]['punct']='.' if phr[-1]['punct']==',' else phr[-1]['punct']
n=len(phr); cs=np.cumsum([0]+[p['syl'] for p in phr])
strong=lambda p:p in '.?!:'
TOT=len(x)/sr
sil=[(0,t_start)]+S+[(TOT,TOT+1)]; J=len(sil)
def skipc(d): return 0.15+3.0*max(0,d-0.25)
def run(rate):
    INF=1e9
    dp=np.full((n+1,J),INF); bp={}; dp[0][0]=0
    for i in range(1,n+1):
        for j in range(1,J):
            best=INF;arg=None
            for i0 in range(max(0,i-7),i):
                for j0 in range(max(0,j-8),j):
                    if dp[i0][j0]>=INF: continue
                    unm=sil[j0+1:j]
                    speech=(sil[j][0]-sil[j0][1])-sum(b-a for a,b in unm)
                    exp=(cs[i]-cs[i0])*rate
                    if speech<=0.05: continue
                    c=((speech-exp)/(0.22*exp+0.35))**2+0.5*(i-i0-1)+sum(skipc(b-a) for a,b in unm)
                    d=sil[j][1]-sil[j][0]
                    if strong(phr[i-1]['punct']) and d<0.25: c+=0.7
                    v=dp[i0][j0]+c
                    if v<best: best=v;arg=(i0,j0)
            dp[i][j]=best;bp[(i,j)]=arg
    return dp,bp
rate=0.122
for it in range(1):
    dp,bp=run(rate)
    c,i,j=dp[n][J-1],n,J-1; path=[(i,j)]
    while bp.get((i,j)) is not None:
        i,j=bp[(i,j)]; path.append((i,j))
    path=path[::-1]; sp=0;sy=0
    for (i0,j0),(i1,j1) in zip(path,path[1:]):
        sp+=(sil[j1][0]-sil[j0][1])-sum(b-a for a,b in sil[j0+1:j1]); sy+=cs[i1]-cs[i0]
    rate=sp/sy
st={};en={}
for (i0,j0),(i1,j1) in zip(path,path[1:]):
    a=sil[j0][1]; b=sil[j1][0]; tot=cs[i1]-cs[i0]
    for i in range(i0+1,i1+1):
        st[i]=a+(b-a)*(cs[i-1]-cs[i0])/tot; en[i]=a+(b-a)*(cs[i]-cs[i0])/tot
# energy for snapping
e=np.sqrt((x[:(len(x)//(sr//100))*(sr//100)].reshape(-1,sr//100)**2).mean(1)); e=np.convolve(e,np.ones(3)/3,'same')
out=[]
for i in range(1,path[-1][0]+1):
    p=phr[i-1]; s_=st[i]; en_=en[i]
    ws=p['words']; wt=np.array([syl(w)+0.4 for w in ws]); cum=np.concatenate([[0],np.cumsum(wt)])/wt.sum()
    bnd=[s_+(en_-s_)*c for c in cum]
    for k in range(1,len(ws)):
        b=bnd[k]; i0=max(int((b-.14)*100),int(bnd[k-1]*100)+8); i1=min(int((b+.14)*100),int(bnd[k+1]*100)-8)
        if i1>i0 and i1<len(e):
            seg=e[i0:i1+1]
            if seg.min()<0.55*np.median(e[max(0,i0-30):i1+30]): bnd[k]=(i0+int(np.argmin(seg)))/100
    words=[(ws[k],round(bnd[k],2),round(bnd[k+1],2)) for k in range(len(ws))]
    out.append(dict(i=i,text=p['text'],punct=p['punct'],start=round(s_,2),end=round(en_,2),words=words))
bad=[]
for o,p in zip(out,phr):
    d=o['end']-o['start']; r=p['syl']/max(d,.01)
    if p['syl']>=4 and not 4.5<=r<=12: bad.append((o['i'],round(r,1),o['text'][:40]))
print('CHECK these phrases (letters per second looks wrong: typo or wrong match):' if bad else 'speech rate OK in all phrases')
for b in bad: print('  phrase %d rate %s  %s'%b)
if len(out)<n: print('WARNING: only',len(out),'of',n,'phrases matched')
gap=TOT-out[-1]['end']; print('last phrase ends %.2f s before the audio ends'%gap)
json.dump(out,open(os.environ.get('VID_PHRASES','phrases.json'),'w'),ensure_ascii=False)
print('phrases',len(out),'rate',round(rate,3))

