# place.py capdir place.json : explicit block placement after facefix, e.g. {"H20":{"x":30,"y":240,"scale":0.55}}
# scale resizes the rendered line PNGs (and the word-reveal cut points) for shots with no free space at normal size.
import json,sys
from PIL import Image
V=sys.argv[1]; P=json.load(open(sys.argv[2])); E=json.load(open(f"{V}/elements.json"))
for gid,o in P.items():
    xs=[e for e in E["elements"] if e["group"]==gid]; x0=min(e["x"] for e in xs); y0=min(e["y"] for e in xs); s=o.get("scale",1.0)
    for e in xs:
        if s!=1.0:
            im=Image.open(f"{V}/lines/{e['key']}.png"); nw,nh=max(1,round(im.width*s)),max(1,round(im.height*s))
            k2=e["key"]+"_sc"; im.resize((nw,nh),Image.LANCZOS).save(f"{V}/lines/{k2}.png")
            e["key"]=k2; e["w"],e["h"]=nw,nh
            if e.get("words"): e["words"]=[[t,c*s] for t,c in e["words"]]
        e["x"]=o.get("x",x0)+(e["x"]-x0)*s; e["y"]=o.get("y",y0)+(e["y"]-y0)*s
        e["x"],e["y"]=int(round(e["x"])),int(round(e["y"]))
        if "behind" in o: e["behind"]=o["behind"]
        e["dthr"]=2.0
json.dump(E,open(f"{V}/elements.json","w"),indent=1); print("placed",list(P))
