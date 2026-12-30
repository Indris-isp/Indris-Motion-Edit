# forced alignment of the known script to each voice line -> phoneme timing (works for the final recordings too)
import sys,json,re,numpy as np,torch,librosa
from transformers import Wav2Vec2ForCTC,Wav2Vec2Config
from safetensors.torch import load_file
from kokoro_onnx.tokenizer import Tokenizer
D=sys.argv[1]; T=["WAIT HOW HAVE I NOT SEEN THIS BEFORE","THIS IS THE MIVESSA SHAPING BODYSUIT","I HAD TO TAKE IT HOME AND TRY IT ON","LOOK HOW SMOOTHLY IT FITS UNDERNEATH MY JEANS","AND IT'S SO EASY TO STYLE WITH MY EVERYDAY OUTFITS","OKAY I'M OFFICIALLY OBSESSED YOU NEED TO TRY THIS"]
m=Wav2Vec2ForCTC(Wav2Vec2Config.from_json_file("models/w2v_config.json")); print("load",m.load_state_dict(load_file("models/w2v.safetensors"),strict=False)); m.eval()
V=json.load(open("models/w2v_vocab.json")); tk=Tokenizer(); out={}
for n,txt in enumerate(T,1):
    x,_=librosa.load(f"{D}/line{n}.wav",sr=16000); y=(x-x.mean())/(x.std()+1e-7)
    with torch.no_grad(): lp=torch.log_softmax(m(torch.tensor(y)[None]).logits[0],-1).numpy()
    s=[V[c] if c!=" " else V["|"] for c in txt]; z=[0]
    for c in s: z+=[c,0]
    Tn,Z=len(lp),len(z); A=np.full((Tn,Z),-1e9); B=np.zeros((Tn,Z),int); A[0,0]=lp[0,0]; A[0,1]=lp[0,z[1]]
    for t in range(1,Tn):
        for j in range(Z):
            c=[A[t-1,j],A[t-1,j-1] if j else -1e9,A[t-1,j-2] if j>1 and z[j]!=0 and z[j]!=z[j-2] else -1e9]; k=int(np.argmax(c)); A[t,j]=c[k]+lp[t,z[j]]; B[t,j]=k
    j=Z-1 if A[-1,-1]>A[-1,-2] else Z-2; path=[]
    for t in range(Tn-1,-1,-1): path.append(j); j-=B[t,j]
    path=path[::-1]; f=len(x)/16000/Tn; st={}
    for t,j in enumerate(path):
        if j%2: st.setdefault(j//2,[t,t])[1]=t
    W=[];p=0
    for w in txt.split():
        ix=[i for i in range(p,p+len(w)) if i in st]; W.append([w,st[ix[0]][0]*f,(st[ix[-1]][1]+1)*f]); p+=len(w)+1
    ph=[]
    for q,(w,a,b) in enumerate(W):
        a=max(a-.03,0); nx=W[q+1][1]-.03 if q+1<len(W) else len(x)/16000; b=min(max(b+.05,b),nx) if nx-b>.18 else nx; W[q][1:]=[round(a,3),round(b,3)]
        s="mɪvˈɛsə" if w=="MIVESSA" else tk.phonemize(w.lower(),"en-us"); s=[c for c in s if c not in "ˈˌ .,"]
        wt=[1.6 if c in "aeiouæɑɔəɚɛɜɪʊʌᵻO" else (1.9 if c=="ː" else 1.) for c in s]; tt=a
        for c,v in zip(s,wt): d=(b-a)*v/sum(wt); ph.append([c,round(tt,3),round(tt+d,3)]); tt+=d
    out[n]={"dur":len(x)/16000,"words":W,"ph":ph}; print(n,[(w,a,b) for w,a,b in W])
json.dump(out,open("work/align.json","w"),ensure_ascii=False)
