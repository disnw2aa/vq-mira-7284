"""Vidai Unlock Reels store in GitHub: folder vidai-reels/ of the public repo disnw2aa/vq-mira-7284. Nothing outside that folder is ever touched.
python3 store.py start WORK                       get the newest store and link it as WORK/assets (StickClips things, only to read: WORK/common); prints version, mistakes, reels and the asset list
python3 store.py list [word]                      what is saved
python3 store.py save TYPE FILE "what it is"      TYPE people places objects particles sounds. FILE = one .js that exports it (or a small .mp3 for sounds)
python3 store.py mistake AREA "what was wrong" "do this instead"      AREA script people motion objects place camera light text sound export
python3 store.py reel "title" "short brief" KIND TWIST "people | places | opening picture"     only after the video is finished
python3 store.py release SKILL_FOLDER VERSION "what changed"          saves the old skill in old-versions, then the new one
Public: never voice, full scripts, story files, HTML, unused ideas or anything private. Set STORE=path to use another clone."""
import sys,os,subprocess as S,csv,datetime,re,shutil,zipfile,tempfile,filecmp
URL='https://github.com/disnw2aa/vq-mira-7284';G=os.environ.get('STORE',os.path.expanduser('~/reels/store'));R=G+'/vidai-reels';C=G+'/stickclips/assets'
sh=lambda *a,d=None:S.run(a,cwd=d or G,check=True,capture_output=True,text=True).stdout
def pull():
    if not os.path.isdir(G+'/.git'):
        os.makedirs(os.path.dirname(G),exist_ok=True);sh('git','clone','-q','--depth','1','--filter=blob:none','--sparse',URL,G,d='/');sh('git','sparse-checkout','set','vidai-reels','stickclips')
    else:sh('git','sparse-checkout','set','vidai-reels','stickclips');sh('git','pull','-q','--ff-only','origin','main')
def push(files,msg):
    fs=[os.path.relpath(f,G) for f in files];bad=[f for f in fs if not f.startswith('vidai-reels/')]
    if bad:sys.exit('outside vidai-reels/: '+str(bad))
    sh('git','add','--sparse','--',*fs)
    if not sh('git','diff','--cached','--name-only').strip():print('nothing new');return
    sh('git','-c','user.name=Claude','-c','user.email=noreply@anthropic.com','commit','-q','-m','vidai-reels: '+msg)
    for k in range(3):
        if S.run(['git','push','-q','origin','HEAD:main'],cwd=G,capture_output=True).returncode==0:break
        sh('git','pull','-q','--rebase','origin','main')
    else:sys.exit('NOT SAVED: push refused')
    sh('git','fetch','-q','origin','main');print('SAVED' if sh('git','rev-parse','HEAD')==sh('git','rev-parse','origin/main') else 'NOT SAVED')
c=sys.argv[1] if len(sys.argv)>1 else '';A=sys.argv[2:];clean=lambda x:x.replace('|','/').replace('\n',' ').strip();today=str(datetime.date.today())
if c=='start':
    pull();W=os.path.abspath(A[0]);os.makedirs(W,exist_ok=True);l=W+'/assets'
    for a,b in((R+'/assets',l),(C,W+'/common')):
        if not os.path.lexists(b):os.symlink(a,b)
    here=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../VERSION')).read().strip();there=open(R+'/skill/VERSION').read().strip();print(f'version in Claude {here}, in GitHub {there}'+('' if here==there else '  -> DIFFERENT: tell the user'))
    for f in('mistakes.md','reels.csv','assets/LIST.md'):print('\n=== '+f);print(open(f'{R}/{f}',encoding='utf-8').read())
elif c=='list':
    pull();[print('common: '+q.rstrip()) for q in open(C+'/LIST.md',encoding='utf-8') if q.startswith('- ') and (not A or A[0].lower() in q.lower())];[print(l.rstrip()) for l in open(R+'/assets/LIST.md',encoding='utf-8') if not A or A[0].lower() in l.lower()]
elif c=='save':
    t,f,d=A;n=os.path.basename(f)
    if t not in('people','places','objects','particles','sounds'):sys.exit(__doc__)
    if not re.fullmatch(r'[a-z0-9_]+\.(js|mp3)',n) or (n.endswith('.mp3')!=(t=='sounds')):sys.exit('name: small letters, .js (or .mp3 for sounds)')
    if os.path.getsize(f)>(400e3 if t=='sounds' else 2e6):sys.exit('too big')
    if t!='sounds' and 'export' not in open(f).read():sys.exit('a .js asset must export its function or look')
    pull();o=f'{R}/assets/{t}/{n}';os.makedirs(os.path.dirname(o),exist_ok=True)
    if os.path.exists(o) and not filecmp.cmp(f,o,shallow=False):print('replaces the saved one with the same name')
    if os.path.abspath(f)!=os.path.realpath(o):shutil.copy(f,o)
    L=R+'/assets/LIST.md';x=[l for l in open(L,encoding='utf-8').read().rstrip().split('\n') if not l.startswith(f'- {t}/{n}:')];x.append(f'- {t}/{n}: {clean(d)}');h=[l for l in x if not l.startswith('- ')];open(L,'w',encoding='utf-8').write('\n'.join(h+sorted(l for l in x if l.startswith('- ')))+'\n');push([o,L],'save '+t+'/'+n)
elif c=='mistake':
    pull();M=R+'/mistakes.md';l=f'| {today} | {clean(A[0])} | {clean(A[1])} | {clean(A[2])} |';open(M,'a',encoding='utf-8').write(l+'\n');push([M],'lesson '+A[0])
elif c=='reel':
    pull();M=R+'/reels.csv';csv.writer(open(M,'a',encoding='utf-8',newline=''),lineterminator='\n').writerow([today]+[clean(a) for a in A]);push([M],'reel')
elif c=='release':
    pull();src,v,what=A;src=os.path.abspath(src);old=open(R+'/skill/VERSION').read().strip() if os.path.exists(R+'/skill/VERSION') else None;ch=[]
    if v==old:sys.exit('take a new version number')
    if open(src+'/VERSION').read().strip()!=v:sys.exit('VERSION file in the skill is not '+v)
    if old:
        z=f'{R}/old-versions/vidai-reels-skill-{old}.zip';os.makedirs(os.path.dirname(z),exist_ok=True)
        if os.path.exists(z):sys.exit('old version is there already: '+z)
        with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as q:
            for a,_,fs in os.walk(R+'/skill'):
                for f in fs:q.write(a+'/'+f,os.path.relpath(a+'/'+f,R+'/skill'))
        ch.append(z);shutil.rmtree(R+'/skill')
    shutil.copytree(src,R+'/skill',ignore=shutil.ignore_patterns('__pycache__','*.pyc'));V=R+'/versions.csv';csv.writer(open(V,'a',encoding='utf-8',newline=''),lineterminator='\n').writerow([today,v,clean(what)]);push(ch+[R+'/skill',V],'skill '+v)
else:sys.exit(__doc__)
