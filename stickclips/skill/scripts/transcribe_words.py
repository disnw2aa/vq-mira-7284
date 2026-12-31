import subprocess,json,re,numpy as np
from faster_whisper import WhisperModel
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
json.dump(W,open("words.json","w"),ensure_ascii=False)
