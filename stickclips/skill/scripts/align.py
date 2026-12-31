"""python3 align.py script.txt words.json lines.json : start and end time of every script line, and of every word, from the word times of transcribe_words.py.
script.txt = one spoken sentence per line. Writes [{"i":0,"a":0.1,"b":3.2,"text":"...","w":[["word",0.1,0.4],...]}]. Times of badly heard words are filled in between their neighbours."""
import sys,json,re,difflib
L=[l.strip() for l in open(sys.argv[1],encoding='utf-8') if l.strip()];W=json.load(open(sys.argv[2]));n=lambda s:re.sub(r'[^\u0b80-\u0bffa-z0-9]','',s.lower())
A='';at=[]
for a,b,w in W:
    q=n(w)
    for k,c in enumerate(q):A+=c;at.append(a+(b-a)*k/max(1,len(q)))
B='';own=[]
for i,l in enumerate(L):
    for j,w in enumerate(l.split()):
        for c in n(w) or '.':B+=c;own.append((i,j))
T=[None]*len(B)
for m in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
    if m.size<2:continue
    for k in range(m.size):T[m.b+k]=at[m.a+k]
known=[k for k,x in enumerate(T) if x is not None]
if not known:sys.exit('nothing matched: is this the right script?')
end=W[-1][1];K=[-1]+known+[len(B)];V=[W[0][0]]+[T[k] for k in known]+[end]
for p,q,x,y in zip(K,K[1:],V,V[1:]):
    for k in range(p+1,q):T[k]=x+(y-x)*(k-p)/(q-p)
out=[]
for i,l in enumerate(L):
    ws=[]
    for j,w in enumerate(l.split()):
        ks=[k for k,o in enumerate(own) if o==(i,j)];ws.append([w,round(T[ks[0]],2),round(T[ks[-1]+1] if ks[-1]+1<len(T) else end,2)])
    out.append(dict(i=i,a=ws[0][1],b=ws[-1][2],text=l,w=ws))
json.dump(out,open(sys.argv[3],'w'),ensure_ascii=False,indent=0)
for o in out:print(f"{o['a']:6.2f}-{o['b']:6.2f}  {o['text'][:60]}")
print(f'{100*len(known)/len(B):.0f}% of the letters heard directly'+('' if len(known)>.55*len(B) else '  -> LOW: check the times against the silences'))
