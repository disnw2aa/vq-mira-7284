"""python3 check_script.py SCRIPT.txt [syllables a second, 5.9]   one line = KIND|spoken text, kinds in order:
HOOK the strange act | ODD makes it stranger (it is even good for the victim) | TRY somebody tries to stop or understand it, with a cost | GROW it gets bigger | GUESS people think he is mad (one short line in the middle) | QUIET it stops, one calm strange thing |
CLUE viewers can nearly guess | TWIST the answer, a thing we see | LAST one short punch line | ASK share, comment, subscribe.   "+|text" goes on with the line above."""
import sys,re
R=float(sys.argv[2]) if len(sys.argv)>2 else 5.9;K='HOOK ODD TRY GROW GUESS QUIET CLUE TWIST LAST ASK'.split()
def en(w):
    w=w.lower();return dict(subscribe=2,share=1,comment=2,free=1,manager=3,police=2).get(w) or max(1,len(re.findall('[aeiouy]+',w))-(w.endswith('e') and not w.endswith('le')))
syl=lambda p:len(re.findall(r'[\u0b85-\u0bb9](?!\u0bcd)',p))+sum(en(w) for w in re.findall('[A-Za-z]+',p));P=[]
for l in open(sys.argv[1],encoding='utf-8'):
    if '|' not in l:continue
    k,t=l.strip().split('|',1);k=k.strip().upper()
    if k=='+' and P:P[-1][1]+=' '+t
    elif k in K:P.append([k,t])
    else:sys.exit('unknown kind '+k)
bad=0;t=0;T=[]
def say(ok,x,soft=0):
    global bad;print('PASS' if ok else 'WARN' if soft else 'FAIL',x);bad+=not ok and not soft
for k,p in P:d=syl(p)/R;T.append((k,t,d,p));print(f'  {t:5.1f}-{t+d:5.1f} {d:4.1f}s {k:6} {p[:50]}');t+=d
f=' '.join(p for _,p in P);st=sum(x[2] for x in T if x[0]!='ASK');N=sum(syl(p) for _,p in P)
say(65<=st<=105,f'story without the ending {st:.0f} s (65-105, best 70-90); whole script {N} syllables, {len(f.split())} words, about {int(t//60)}:{t%60:02.0f}, raw audio about {int(N/5.45//60)}:{N/5.45%60:02.0f}')
S=[s.strip() for s in re.findall(r'[^.?!]+[.?!]+',f)];say(syl(S[0])/R<=4.8,f'first sentence {syl(S[0])/R:.1f} s (at most 4.8): who does what strange thing')
say(all(k in [x[0] for x in T] for k in K),'all ten parts are there '+str([k for k in K if k not in [x[0] for x in T]] or ''))
say([K.index(x[0]) for x in T if x[0] not in('TRY','GROW','GUESS')]==sorted(K.index(x[0]) for x in T if x[0] not in('TRY','GROW','GUESS')),'parts in the right order')
say(sum(x[0] in('TRY','GROW') for x in T)>=3,'at least 3 steps that get bigger (TRY, GROW)')
w=[x for x in T if x[0]=='TWIST'];e=t-sum(x[2] for x in T if x[0]=='ASK')
if w:say(e-w[0][1]<=14,f'twist starts {e-w[0][1]:.0f} s before the story ends (at most 14): never earlier')
l=[x for x in T if x[0]=='LAST'];say(bool(l) and l[-1][2]<=5,f'last line of the story {l[-1][2] if l else 0:.1f} s (at most 5)')
a=sum(x[2] for x in T if x[0]=='ASK');say(0<a<=6.6,f'ending {a:.1f} s (at most 6.5, best 5)')
q=[s for s in S if len(s.split())>13];say(not q,'sentences of at most 13 words '+' / '.join(x[:40] for x in q))
avg=sum(len(s.split()) for s in S)/len(S);say(4<=avg<=8.5,f'words in a sentence {avg:.1f} (4-8.5, references 5-9)')
h=S[0];say(bool(re.search('ஆனா|கூட|மட்டும்|எல்லா|ஒரே|தடவ|கோடி|லட்ச|ஆயிர|நூறு|நூத்த|ஐம்பது|பத்து|free|தினமும்|ஊருக்கே',h+S[1])),'number or extreme in the hook',1)
Q=sum(s.endswith('?') for s in S);say(Q<=4,f'questions {Q} (at most 4)');F={}
for s in S:c=s.split()[0];F[c]=F.get(c,0)+1
w=[k for k,v in F.items() if v>2 and k!='ஒரு'];say(not w,'no sentence start more than twice '+' '.join(w));g=[x for x in T if x[0]=='GUESS'];say(all(x[2]<=6 for x in g),'GUESS is short (at most 6 s)')
n=len(re.findall(r'[\u0b80-\u0bff]*ஆனா(?![\u0b80-\u0bff])',f));say(n<=4,f'"ஆனா" {n} times (at most 4)')
g=max([y-x for x,y in zip([0]+[x[1] for x in T],[x[1] for x in T]+[t])]);say(g<=11,f'longest part {g:.1f} s (at most 11, then something must change)')
say(not re.search(r'\d',f),'numbers written as they are spoken');say(not re.search('மக்களே|மறக்காம|please|support|தப்பு!|wrong',f,re.I),'no begging or scolding words');say(not re.search('ரகசிய|twist|ட்விஸ்ட்|shock',f,re.I),'never announces a secret or a twist')
stem=lambda ks:{w[:4] for x in T if x[0] in ks for w in re.findall(r'[\u0b80-\u0bff]{5,}',x[3])};e=stem(['LAST','TWIST'])&stem(['HOOK','ODD']);say(bool(e),'the end picks up a word of the beginning, now with its real meaning '+' '.join(e),1)
m=stem(['HOOK','ODD','GUESS']);r=[w for w in m if sum(w in x[3] for x in T)>=3];say(bool(r),'a name or word from the beginning runs through the story (3 parts or more) '+' '.join(r),1)
print('GO' if not bad else f'STOP: {bad} to fix');sys.exit(bool(bad))
