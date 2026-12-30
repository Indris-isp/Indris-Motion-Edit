# depth + person matte for every still
import sys,numpy as np,cv2,onnxruntime as ort,time
o=ort.SessionOptions(); o.enable_cpu_mem_arena=False; o.intra_op_num_threads=4
which=sys.argv[1]; M=np.array([.485,.456,.406],np.float32); D=np.array([.229,.224,.225],np.float32)
if which=="depth":
    s=ort.InferenceSession("models/depth-anything-v2-small/onnx/model.onnx",o)
    for n in "s1 s2 s3 s4 s5 s6".split():
        im=cv2.imread(f"work/{n}.png")[:,:,::-1]/255.; h,w=im.shape[:2]; W,H=14*46,14*82
        x=((cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)-M)/D).transpose(2,0,1)[None].astype(np.float32)
        d=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze(); d=(d-d.min())/(d.max()-d.min())
        cv2.imwrite(f"work/{n}_depth.png",(cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)*65535).astype(np.uint16)); print(n,"depth",flush=True)
else:
    s=ort.InferenceSession("models/BiRefNet-portrait-ONNX/onnx/model.onnx",o)
    for n in sys.argv[2:]:
        t=time.time(); im=cv2.imread(f"work/{n}.png")[:,:,::-1]/255.; h,w=im.shape[:2]
        x=((cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)-M)/D).transpose(2,0,1)[None].astype(np.float32)
        a=s.run(None,{s.get_inputs()[0].name:x})[-1].squeeze()
        if a.min()<0 or a.max()>1.01: a=1/(1+np.exp(-a))
        cv2.imwrite(f"work/{n}_matte.png",(cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8)); print(n,"matte",round(time.time()-t,1),flush=True)
