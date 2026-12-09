# Word timings for the final Tanglish captions, so each caption appears WHILE the word is spoken.
# args: phrases.txt raw_words.txt words.json [source.mp4]
#   with source.mp4: a word whose start lands in silence moves forward (max 0.15 s) to where the voice starts (never earlier).
#   phrases.txt  : one phrase per line "start end | Tanglish text," (written by Claude from the raw transcript)
#   raw_words.txt: output of transcribe.py ("start end prob word")
# Inside each phrase, the speech-recognizer word starts give a time map from "position in the phrase"
# (by character count) to time; each Tanglish word gets the time of its position on that map.
# Words never start before the phrase start and are kept in order with a minimum length of 0.08 s.
import sys,json,re,subprocess,numpy as np
P,R,OUT=sys.argv[1:4]; SRC=sys.argv[4] if len(sys.argv)>4 else None
if SRC:
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",SRC,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    hop=160; NF=len(a)//hop; db=20*np.log10(np.sqrt((a[:NF*hop].reshape(NF,hop)**2).mean(1))+1e-6)
    floor=np.percentile(db,15); THR=floor+12           # voice = 12 dB above the room noise
    def voiced(t): i=int(t*100); return 0<=i<NF and db[max(i-1,0):i+2].max()>THR
    def snap(t,lim):
        if voiced(t): return t
        for k in range(1,int(lim*100)+1):
            if voiced(t+k/100): return t+k/100
        return t
raw=[]
for l in open(R,encoding="utf-8"):
    p=l.split(None,3)
    if len(p)==4: raw.append((float(p[0]),float(p[1]),float(p[2]),p[3].strip()))
raw.sort()
out=[]
for l in open(P,encoding="utf-8"):
    if "|" not in l: continue
    tm,txt=l.split("|",1); s,e=map(float,tm.split()[:2]); ws=txt.split()
    if not ws: continue
    rw=[r for r in raw if s-0.25<=r[0]<e-0.05 and r[1]-r[0]>0.03]   # low-confidence words still carry good timing
    # knots: (relative position, time)
    knots=[(0.0,s)]
    if rw:
        L=[max(len(re.sub(r"\W","",r[3])),1) for r in rw]; T=sum(L); c=0
        for r,n in zip(rw,L):
            t=min(max(r[0],s),e)
            if 0<c/T<1 and t>knots[-1][1]: knots.append((c/T,t))
            c+=n
    knots.append((1.0,e))
    def f(x):
        for (x0,t0),(x1,t1) in zip(knots,knots[1:]):
            if x<=x1: return t0+(t1-t0)*((x-x0)/(x1-x0) if x1>x0 else 0)
        return e
    L=[max(len(re.sub(r"\W","",w)),1) for w in ws]; T=sum(L); c=0; ts=[]
    for n in L: ts.append(f(c/T)); c+=n
    if rw and len(rw)==len(ws): ts=[min(max(r[0],s),e-0.08) for r in rw]     # one recognizer word per caption word: use its start
    if SRC: ts=[snap(t,0.15) for t in ts]
    for i in range(1,len(ts)): ts[i]=max(ts[i],ts[i-1]+0.08)
    for i,w in enumerate(ws):
        en=ts[i+1] if i+1<len(ws) else e
        out.append({"w":w,"s":round(ts[i],3),"e":round(max(en,ts[i]+0.08),3)})
json.dump(out,open(OUT,"w"),ensure_ascii=False,indent=0)
print(len(out),"words")
