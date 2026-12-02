# mkplan.py words_ms.json out_plan.json spec1.json [spec2.json ...]
# Reuse approved caption groupings: match template groups (in order) against the new word sequence; unmatched words get auto groups (<=4 words, last word big).
import json,sys,re
W=json.load(open(sys.argv[1])); norm=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
nw=[norm(w["word"]) for w in W]
tpl=[]
for p in sys.argv[3:]:
    for g in json.load(open(p))["groups"]:
        tpl.append([({"small":"s","big":"b","caps":"c"}[l["role"]] if not (l["role"]=="small" and l.get("align")=="right") else "r",[norm(x) for x in l["text"].split()]) for l in g["lines"]])
plan=[]; i=0; ti=0; auto=[]
def flush():
    global auto
    while auto:
        ch=auto[:4]; auto=auto[4:]
        plan.append([["s",len(ch)-1],["b",1]] if len(ch)>1 else [["b",1]])
while i<len(W):
    hit=None
    for k in range(ti,min(len(tpl),ti+6)):
        ws=[x for _,l in tpl[k] for x in l]
        if nw[i:i+len(ws)]==ws: hit=k; break
    if hit is None:
        auto.append(i); i+=1; continue
    flush(); plan.append([[r,len(l)] for r,l in tpl[hit]]); i+=sum(len(l) for _,l in tpl[hit]); ti=hit+1
flush()
json.dump(plan,open(sys.argv[2],"w")); print(len(plan),"groups")
