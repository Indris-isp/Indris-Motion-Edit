import cv2,numpy as np
im=cv2.imread("work/s3_bg.png"); s6=im.copy(); m=np.zeros(im.shape[:2],np.uint8); cv2.ellipse(m,(578,345),(75,100),0,0,360,255,-1)
x=np.linspace(0,1,150)[None,:,None]; L=im[245:445,488:503].astype(np.float32).mean(1,keepdims=True); R=im[245:445,655:670].astype(np.float32).mean(1,keepdims=True); L=cv2.GaussianBlur(L,(1,0+61),20).reshape(200,1,3); R=cv2.GaussianBlur(R,(1,61),20).reshape(200,1,3)
f=im.astype(np.float32); f[245:445,503:653]=L*(1-x)+R*x; f+=np.random.RandomState(0).randn(*im.shape[:2],1)*1.2; a=(cv2.GaussianBlur(m,(0,0),10)/255.)[...,None]; mm=np.zeros_like(a); mm[245:445,503:653]=1; a=a*cv2.GaussianBlur(mm,(0,0),4)[...,None]
o=(im*(1-a)+f*a).clip(0,255).astype(np.uint8); cv2.imwrite("work/s3_bg.png",o)
