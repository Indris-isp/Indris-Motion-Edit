import sys,json,cv2,numpy as np; sys.path.insert(0,"code"); from timeline import *
s=sys.argv[1]; x,y,w=map(int,sys.argv[2:5]); a0,st,n=map(int,sys.argv[5:8]); a=[p for q,p,_ in SHOTS if q==s][0]; L=LINE[s]; A=json.load(open("work/align.json"))[str(L)]; R=[]
for f in range(a0,a0+st*n,st):
    im=cv2.imread(f"work/frames/f{f:04d}.png")
    if im is None: break
    t=f/30-VO[L]; ph="".join(c for c,p,q in A["ph"] if p<=t<q); wd="".join(c for c,p,q in A["words"] if p<=t<q)
    ph=ph.encode("ascii",{"ɪ":"i"}.get(ph,"replace") if False else "replace").decode() if ph.isascii() else {"ɪ":"I","ʃ":"SH","ə":"uh","ɛ":"eh","ɑ":"AH","ʌ":"UH","ɹ":"r","ð":"TH","θ":"th","ʤ":"J","ː":":","æ":"ae","ᵻ":"i","ɔ":"AW","ʊ":"oo","ɐ":"uh","ɡ":"g","ɚ":"er","ŋ":"ng","ɾ":"d"}.get(ph,"?")
    c=cv2.resize(im[y:y+w,x:x+w],(230,230),interpolation=cv2.INTER_AREA); cv2.putText(c,f"{f} {wd[:10]}/{ph}",(4,16),0,.48,(0,0,255),1,cv2.LINE_AA); R.append(c)
while len(R)%8: R.append(R[0]*0)
cv2.imwrite("work/lip.png",np.vstack([np.hstack(R[i:i+8]) for i in range(0,len(R),8)]))
