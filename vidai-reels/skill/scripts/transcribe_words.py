"""python3 transcribe_words.py : reads voice.wav, writes words.json = [[start, end, word], ...].
Main: TinyASR (tiny_words.py, a few seconds). With script.txt in this folder it hears better. If it fails or has a big gap, Whisper (the old tool) does the work by itself. STT=whisper in front forces Whisper."""
import os,sys,subprocess,json,re,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def tiny():
    import tiny_words as T
    s=re.sub(r'\[[^\]]*\]',' ',open("script.txt",encoding="utf-8").read()) if os.path.exists("script.txt") else ""
    W=T.words("voice.wav",s or None);w=[x for x in s.split() if re.search(r'\w',x)]
    if w:
        h,run=T.heard(T.fit(W,w));print(f"{h:.0%} of script.txt heard, longest missing piece {run} words",flush=True)
        if h<.5 or run>9:raise T.TinyFail(f"only {h:.0%} of script.txt heard, missing piece of {run} words: is script.txt the newest script?")
    return W
def whisper():
    try:from faster_whisper import WhisperModel
    except ImportError:subprocess.run([sys.executable,"-m","pip","install","-q","--break-system-packages","faster-whisper"],check=True);from faster_whisper import WhisperModel
    a=np.frombuffer(subprocess.run("ffmpeg -v error -i voice.wav -ac 1 -ar 16000 -f f32le -".split(),capture_output=True).stdout,np.float32)
    # cut ~15 s chunks at the quietest point so one bad chunk cannot derail the rest
    cuts=[0];sr=16000
    while len(a)-cuts[-1]>18*sr:
        s=cuts[-1]+11*sr;e=cuts[-1]+17*sr;w=800;en=[np.abs(a[i:i+w*3]).mean() for i in range(s,e,w)];cuts.append(s+int(np.argmin(en))*w+w)
    cuts.append(len(a));M=WhisperModel("small",compute_type="int8",cpu_threads=2);W=[]
    for s,e in zip(cuts,cuts[1:]):
        segs,_=M.transcribe(a[s:e],language="ta",word_timestamps=True,condition_on_previous_text=False,beam_size=3,no_repeat_ngram_size=3)
        for g in segs:
            for x in g.words: W.append([round(s/sr+x.start,2),round(s/sr+x.end,2),x.word.strip()])
        print(s/sr,e/sr," ".join(w[2] for w in W if w[0]>=s/sr),flush=True)
    return W
try:W=tiny();print("made with: TinyASR")
except Exception as e:print("TinyASR did not work:",e,"-> Whisper, the old tool",flush=True);W=whisper();print("made with: Whisper (fallback)")
json.dump(W,open("words.json","w"),ensure_ascii=False)
