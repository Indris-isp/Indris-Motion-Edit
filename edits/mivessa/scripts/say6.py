import numpy as np, onnxruntime as ort, soundfile as sf
from kokoro_onnx.tokenizer import Tokenizer
t=Tokenizer(); s=ort.InferenceSession("model.onnx"); v=np.fromfile("af_heart.bin",dtype=np.float32).reshape(-1,1,256)
L=[("Wait... how have I not seen this before?!",2.65),("This is the MIVESSA shaping bodysuit.",2.75),("I had to take it home, and try it on!",2.7),
("Look how smoothly it fits underneath my jeans!",3.4),("And it's so easy to style with my everyday outfits.",3.4),("Okay, I'm officially obsessed! You need to try this!",3.9)]
def syn(p,sp):
    k=t.tokenize(p); a=s.run(None,{"input_ids":np.array([[0,*k,0]],dtype=np.int64),"style":v[len(k)],"speed":np.array([sp],dtype=np.float32)})[0].squeeze()
    i=np.where(np.abs(a)>.012)[0]; return a[max(0,i[0]-600):i[-1]+1800]
for n,(l,mx) in enumerate(L,1):
    p=t.phonemize(l,"en-us")
    if n==2: p="ðɪs ɪz ðə mɪvˈɛsə ʃˈeɪpɪŋ bˈɑːdɪsˌuːt."
    sp=1.0; a=syn(p,sp)
    while len(a)/24000>mx and sp<1.3: sp+=.04; a=syn(p,sp)
    sf.write(f"line{n}.wav",a/abs(a).max()*.8,24000); print(n,round(sp,2),round(len(a)/24000,2),"/",mx)
