# facefix.py capdir faces.json : move any caption group whose ink overlaps a detected face (during its time span) to the nearest free band; also raise the auto-difference threshold (skin must stay white text)
import json,sys
from PIL import Image
V,FJ=sys.argv[1:3]; F=json.load(open(FJ)); faces={int(k):v for k,v in F["faces"].items()}
E=json.load(open(f"{V}/elements.json")); els=E["elements"]
def big(b): return (b[2]-b[0])*(b[3]-b[1])>90*90*4/4
groups={}
for e in els: groups.setdefault(e["group"],[]).append(e)
moved=[]
for gid,xs in groups.items():
    t0=min(e["t_in"] for e in xs); t1=max(e["t_out"] for e in xs)
    fb=[b for f,v in faces.items() if t0<=f*20<t1 for b in v]
    # ignore tiny/background faces (stage audience): keep faces at least 110 px wide in frame coords
    fb=[b for b in fb if b[2]-b[0]>=170]
    # keep only faces confirmed by a similar box in another sample (drops one-off false hits)
    def near(a,b): return abs((a[0]+a[2])-(b[0]+b[2]))<200 and abs((a[1]+a[3])-(b[1]+b[3]))<200
    fb=[b for k,b in enumerate(fb) if sum(1 for j,c in enumerate(fb) if j!=k and near(b,c))>=1]
    if not fb: continue
    bx0=min(e["x"] for e in xs); bx1=max(e["x"]+e["w"] for e in xs); by0=min(e["y"] for e in xs); by1=max(e["y"]+e["h"] for e in xs)
    hit=lambda y0,y1:[b for b in fb if b[0]<bx1+20 and b[2]>bx0-20 and b[1]<y1+30 and b[3]>y0-30]
    if not hit(by0,by1): continue
    bh=by1-by0; cands=[]
    for y in range(160,1700-bh,10):
        if not hit(y,y+bh): cands.append(y)
    if cands: ny=min(cands,key=lambda y:abs(y-by0)+(0 if y>by0 else 120))   # prefer moving down (chest) over up
    else:
        # face fills the frame: least-overlap position in the lower half
        def ov(y): return sum(max(0,min(y+bh,b[3])-max(y,b[1])) for b in hit(y,y+bh))
        ny=min(range(1000,1700-bh,10),key=ov)
    dy=ny-by0
    for e in xs: e["y"]+=dy
    moved.append((gid,by0,ny))
for e in els: e["dthr"]=0.82
json.dump(E,open(f"{V}/elements.json","w"),indent=1); print("moved",moved)
