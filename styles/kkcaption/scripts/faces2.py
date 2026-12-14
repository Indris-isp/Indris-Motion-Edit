# faces2.py base.mov out.json yunet.onnx : YuNet (handles profiles / looking down) + Haar, every 5th frame, boxes in 1080x1920 incl. hair + chin margin
import cv2,sys,json
cap=cv2.VideoCapture(sys.argv[1]); d=cv2.data.haarcascades
fr=cv2.CascadeClassifier(d+"haarcascade_frontalface_default.xml"); pr=cv2.CascadeClassifier(d+"haarcascade_profileface.xml")
yn=cv2.FaceDetectorYN.create(sys.argv[3],"",(540,960),0.55,0.3,50)
out={}; i=0
while True:
    ok,img=cap.read()
    if not ok: break
    if i%5==0:
        sm=cv2.resize(img,(540,960)); g=cv2.equalizeHist(cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY)); boxes=[]
        for c,flip in ((fr,0),(pr,0),(pr,1)):
            gg=cv2.flip(g,1) if flip else g
            for x,y,w,h in c.detectMultiScale(gg,1.1,6,minSize=(36,36)):
                if flip: x=540-x-w
                boxes.append([int(2*(x-0.15*w)),int(2*(y-0.35*h)),int(2*(x+1.15*w)),int(2*(y+1.3*h))])
        _,f=yn.detect(sm)
        if f is not None:
            for r in f:
                x,y,w,h=r[:4]; boxes.append([int(2*(x-0.2*w)),int(2*(y-0.4*h)),int(2*(x+1.2*w)),int(2*(y+1.2*h))])
        out[i]=boxes
    i+=1
json.dump({"step":5,"faces":out},open(sys.argv[2],"w")); print("frames",i,"with faces",sum(1 for v in out.values() if v))
