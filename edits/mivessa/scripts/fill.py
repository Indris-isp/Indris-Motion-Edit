# LaMa background/body fills. plates: sN_bg (no person), s3_body (garment + forearms removed)
import sys,cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions(); o.enable_cpu_mem_arena=False; o.intra_op_num_threads=2; s=ort.InferenceSession("models/LaMa-ONNX/lama_fp32.onnx",o); N=[i.name for i in s.get_inputs()]
def lama(im,m):
    h,w=im.shape[:2]; a=cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32).transpose(2,0,1)[None]/255; k=(cv2.resize(m,(512,512),interpolation=cv2.INTER_AREA)>8).astype(np.float32)[None,None]
    r=s.run(None,{N[0]:a,N[1]:k})[0][0].transpose(1,2,0); r=r*255 if r.max()<2 else r; r=cv2.resize(r.clip(0,255).astype(np.uint8)[:,:,::-1],(w,h),interpolation=cv2.INTER_CUBIC)
    f=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),2.5)[...,None]; f=np.maximum(f,(m>0)[...,None]*1.); return (im*(1-f)+r*f).astype(np.uint8)
def dil(m,k): return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
for n in sys.argv[1].split(","):
    im=cv2.imread(f"work/{n[:2]}.png")
    if n=="s3b":
        im=cv2.imread("work/s3.png"); g=cv2.imread("work/s3_gar.png",0); a=cv2.imread("work/s3_arm.png",0); L=np.maximum(g,a); m=np.maximum(dil(g,27),dil(a,31)); r=lama(im,m).astype(np.float32); k=cv2.GaussianBlur(dil(L,9).astype(np.float32)/255,(0,0),1.5)[...,None]; cv2.imwrite("work/s3_body.png",(im*(1-k)+r*k).astype(np.uint8)); continue
    if n=="s6b":
        h=cv2.imread("work/s6_hand.png",0); h[1035:]=0; m=dil(h,19); r=lama(im,m).astype(np.float32); k=cv2.GaussianBlur(dil(h,9).astype(np.float32)/255,(0,0),1.5)[...,None]; cv2.imwrite("work/s6_body.png",(im*(1-k)+r*k).astype(np.uint8)); continue
    m=dil((cv2.imread(f"work/{n}_matte.png",0)>10).astype(np.uint8)*255,25); r=lama(im,m)
    if n=="s1": pass
    cv2.imwrite(f"work/{n}_bg.png",r); print(n,flush=True)
