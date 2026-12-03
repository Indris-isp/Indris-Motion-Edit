#!/bin/bash
# prep.sh S name : base.mov (50 fps), words_ms.json (no cuts), matte, head track, faces
S=$1; n=$2; N=$S/batch4/$n; cd $N
python3 -I - <<'P'
import json
W=json.load(open("words_full.json")); o=[]
for w in W:
    if w["w"].startswith("-") and o: o[-1]["w"]+=w["w"]; o[-1]["e"]=w["e"]
    else: o.append(w)
json.dump(o,open("words.json","w"),indent=1)
P
ffmpeg -v error -y -i ../dl/$n.mp4 -vf scale=1080:1920:flags=lanczos -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -r 50 -c:a pcm_s16le base.mov
ffmpeg -v error -y -i base.mov -ar 16000 -ac 1 a16.wav
NF=$(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 base.mov); echo $NF > nframes
python3 -I -c "
import json; d=$NF*20; json.dump({'segments_ms':[[0,d]],'segments_frame_snapped_ms':[[0,d]],'pad_ms':0,'kept_snapped_ms':d},open('cuts.json','w'))"
python3 -I $S/scripts/refine.py a16.wav words.json cuts.json words_ms.json >/dev/null
python3 -I - <<'P'
import json
R=json.load(open("words_ms.json"))
for i in range(len(R)-1):
    a,b=R[i],R[i+1]
    if a["src_end_ms"]>b["src_start_ms"]: a["src_end_ms"]=b["src_start_ms"]=(a["src_end_ms"]+b["src_start_ms"])//2
for r in R: r["cut_start_ms"]=r["src_start_ms"]; r["cut_end_ms"]=r["src_end_ms"]; r["dur_ms"]=r["src_end_ms"]-r["src_start_ms"]
json.dump(R,open("words_ms.json","w"),indent=1)
P
mkdir -p matte && python3 -I $S/scripts/matte.py base.mov $S/models/rvm_mobilenetv3_fp32.onnx matte > matte.log 2>&1
python3 -I - $N $NF <<'P'
import sys, numpy as np, json
from PIL import Image
B=sys.argv[1]; NF=int(sys.argv[2]); out=[]
for i in range(0,NF,5):
    m=np.asarray(Image.open(f"{B}/matte/{i:05d}.png"))>128; ys,xs=np.nonzero(m)
    if len(ys)<500: out.append(None); continue
    top=ys.min(); band=m[top+40:top+200]; hx=np.nonzero(band.any(0))[0]; cols=band.sum(0)
    out.append({"f":i,"top":int(top),"hx0":int(hx.min()) if len(hx) else 0,"hx1":int(hx.max()) if len(hx) else 1079,"hcx":round(float((np.arange(1080)*cols).sum()/max(1,cols.sum()))),"shoulder_y":int(top+260)})
json.dump(out,open(f"{B}/head_track.json","w"))
P
python3 -I $S/batch4/tools/faces2.py base.mov faces.json $S/models/yunet/yunet.onnx
echo PREPPED > prep.done
