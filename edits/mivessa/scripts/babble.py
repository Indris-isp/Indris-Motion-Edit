import numpy as np,onnxruntime as ort,soundfile as sf
from kokoro_onnx.tokenizer import Tokenizer
o=ort.SessionOptions(); o.intra_op_num_threads=1; t=Tokenizer(); s=ort.InferenceSession("model.onnx",o); v=np.fromfile("af_heart.bin",dtype=np.float32).reshape(-1,1,256); r=np.random.RandomState(3); N=24000*8; m=np.zeros(N)
L=["did you want to go upstairs after this or get some lunch first","I think the other store had it in blue as well","we can come back later it is not that busy today"]
for l in L:
    k=t.tokenize(t.phonemize(l,"en-us")); a=s.run(None,{"input_ids":np.array([[0,*k,0]],dtype=np.int64),"style":v[len(k)],"speed":np.array([.95],dtype=np.float32)})[0].squeeze()
    for _ in range(7):
        p=r.uniform(.62,1.15); b=np.interp(np.arange(0,len(a),p),np.arange(len(a)),a); i=r.randint(0,N); ix=(i+np.arange(len(b)))%N; np.add.at(m,ix,b*r.uniform(.3,1))
sf.write("babble.wav",m/abs(m).max()*.8,24000)
