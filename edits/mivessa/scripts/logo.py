# lift the exact mark + wordmark off the shelf sign -> smooth high-res alpha
import cv2,numpy as np
im=cv2.imread("work/s2.png"); c=im[900:1090,625:880]; g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)
u=cv2.resize(g,None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC).astype(np.float32); u=cv2.GaussianBlur(u,(0,0),3.2)
a=1/(1+np.exp((u-128)/5)); bg=np.ones((*a.shape,3))*[205,225,238]
cv2.imwrite("work/logo_a.png",(a*255).astype(np.uint8)); cv2.imwrite("work/logo_prev.png",cv2.resize((bg*(1-a[...,None])+20*a[...,None]).astype(np.uint8),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))

P=np.float32([[108,548],[1060,593],[1135,783],[98,720]])/.6      # M top-left, A top, A bottom-right, M bottom-left
Q=np.float32([[120,720],[1240+0,720],[1330,930],[110,930]])*1.0
H=cv2.getPerspectiveTransform(P,Q); r=cv2.warpPerspective((a*255).astype(np.uint8),H,(1450,1080),flags=cv2.INTER_AREA)
cv2.imwrite("web/a/logo.png",np.dstack([np.full_like(r,24),np.full_like(r,20),np.full_like(r,20),r])); cv2.imwrite("work/logo_prev.png",cv2.resize(255-r,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
