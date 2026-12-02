# facefix.py capdir faces.json [manual.json]
# Moves any caption group whose ink overlaps a detected face (during its time span) to the nearest free band,
# keeps every caption above the Instagram UI zone (bottom ~25%: username + caption), and raises the auto-difference threshold.
import json,sys
V,FJ=sys.argv[1:3]; MAN=json.load(open(sys.argv[3])) if len(sys.argv)>3 else {}
SAFE=1400; TOP=160
F=json.load(open(FJ)); faces={int(k):v for k,v in F["faces"].items()}
E=json.load(open(f"{V}/elements.json")); els=E["elements"]
groups={}
for e in els: groups.setdefault(e["group"],[]).append(e)
def near(a,b): return abs((a[0]+a[2])-(b[0]+b[2]))<200 and abs((a[1]+a[3])-(b[1]+b[3]))<200
moved=[]
for gid,xs in groups.items():
    t0=min(e["t_in"] for e in xs); t1=max(e["t_out"] for e in xs)
    fb=[b for f,v in faces.items() if t0<=f*20<t1 for b in v if b[2]-b[0]>=170]
    fb=[b for k,b in enumerate(fb) if sum(1 for j,c in enumerate(fb) if j!=k and near(b,c))>=1]   # confirmed in 2+ samples
    bx0=min(e["x"] for e in xs); bx1=max(e["x"]+e["w"] for e in xs); by0=min(e["y"] for e in xs); by1=max(e["y"]+e["h"] for e in xs); bh=by1-by0
    hit=lambda y0,y1:[b for b in fb if b[0]<bx1+20 and b[2]>bx0-20 and b[1]<y1+30 and b[3]>y0-30]
    if gid in MAN: ny=(-MAN[gid]-bh) if MAN[gid]<0 else min(MAN[gid],SAFE-bh)   # negative = bottom edge at that y (close-ups: just under the chin)
    elif hit(by0,by1) or by1>SAFE:
        cands=[y for y in range(TOP,SAFE-bh+1,10) if not hit(y,y+bh)]
        if cands: ny=min(cands,key=lambda y:abs(y-by0)+(0 if y>by0 else 120))   # prefer moving down (chest) over up
        else:
            ov=lambda y: sum(max(0,min(y+bh,b[3])-max(y,b[1])) for b in hit(y,y+bh))
            ny=min(range(700,SAFE-bh+1,10),key=lambda y:(ov(y),-y))
    else: continue
    for e in xs: e["y"]+=ny-by0
    moved.append((gid,by0,ny,ny+bh))
for e in els: e["dthr"]=0.9 if e["group"] not in MAN or MAN[e["group"]]>=0 else 2.0   # close-ups under the chin: always plain white
assert max(e["y"]+e["h"] for e in els)<=1480, max(e["y"]+e["h"] for e in els)
json.dump(E,open(f"{V}/elements.json","w"),indent=1); print("moved",moved)
