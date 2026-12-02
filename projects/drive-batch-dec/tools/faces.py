# faces.py base.mov out.json  -> {"step":5,"faces":{frame:[[x0,y0,x1,y1],...]}} in 1080x1920 coords, every 5th frame
import cv2,sys,json
cap=cv2.VideoCapture(sys.argv[1]); d=cv2.data.haarcascades
fr=cv2.CascadeClassifier(d+"haarcascade_frontalface_default.xml"); pr=cv2.CascadeClassifier(d+"haarcascade_profileface.xml")
out={}; i=0
while True:
    ok,img=cap.read()
    if not ok: break
    if i%5==0:
        g=cv2.equalizeHist(cv2.cvtColor(cv2.resize(img,(540,960)),cv2.COLOR_BGR2GRAY)); boxes=[]
        for c,flip in ((fr,0),(pr,0),(pr,1)):
            gg=cv2.flip(g,1) if flip else g
            for x,y,w,h in c.detectMultiScale(gg,1.1,6,minSize=(36,36)):
                if flip: x=540-x-w
                boxes.append([int(2*(x-0.15*w)),int(2*(y-0.35*h)),int(2*(x+1.15*w)),int(2*(y+1.3*h))])
        out[i]=boxes
    i+=1
json.dump({"step":5,"faces":out},open(sys.argv[2],"w")); print("frames",i,"with faces",sum(1 for v in out.values() if v))
