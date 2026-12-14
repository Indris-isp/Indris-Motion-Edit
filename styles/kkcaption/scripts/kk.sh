#!/bin/bash
# KKCaption driver. K = styles/kkcaption, W = a work dir for one video (put it in the scratchpad, never in git).
#   kk.sh setup                         one-time: deps, fonts, models
#   kk.sh prep    W SRC.mp4             1080x1920@50 base, transcript, word timings, matte, head track, faces
#   kk.sh spec    W                     W/plan.txt -> plan.json -> cap/spec.json (checks every word is used, max 5 per caption)
#   kk.sh build   W OUT.mp4             layout -> restack -> aligncheck -> facefix(cap/manual_y.json) -> composite -> mux -> sheet
#   kk.sh fix     W                     re-run facefix only (after editing cap/manual_y.json), from the pre-fix layout
#   kk.sh render  W OUT.mp4             composite -> mux -> sheet with the current cap/elements.json (after hand edits)
#   kk.sh render4k W SRC.mp4 OUT4K.mp4  same captions re-drawn at 2x and composited on a 2160x3840 version of the source
set -e
K=$(cd "$(dirname "$0")/.." && pwd); SC=$K/scripts; C=$K/.cache; cmd=$1; shift
need() { [ -s "$C/line.html" ] || bash "$SC/setup.sh"; }
case $cmd in
setup) bash "$SC/setup.sh" ;;
prep)
  need; W=$1; SRC=$2; mkdir -p "$W/cap"; cd "$W"
  ffmpeg -v error -y -i "$SRC" -vf "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920" -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -r 50 -c:a pcm_s16le base.mov
  ffmpeg -v error -y -i base.mov -ar 16000 -ac 1 a16.wav
  HF_HUB_DISABLE_XET=1 python3 -I "$SC/tx_med.py" a16.wav words_full.json > tx.log 2>&1
  python3 -I - <<'P'
import json
W=json.load(open("words_full.json")); o=[]
for w in W:
    if w["w"].startswith("-") and o: o[-1]["w"]+=w["w"]; o[-1]["e"]=w["e"]
    else: o.append(w)
json.dump(o,open("words.json","w"),indent=1)
P
  NF=$(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 base.mov); echo $NF > nframes
  python3 -I -c "
import json; d=$NF*20; json.dump({'segments_ms':[[0,d]],'segments_frame_snapped_ms':[[0,d]],'pad_ms':0,'kept_snapped_ms':d},open('cuts.json','w'))"
  python3 -I "$SC/refine.py" a16.wav words.json cuts.json words_ms.json > /dev/null
  python3 -I - <<'P'
import json
R=json.load(open("words_ms.json"))
for i in range(len(R)-1):
    a,b=R[i],R[i+1]
    if a["src_end_ms"]>b["src_start_ms"]: a["src_end_ms"]=b["src_start_ms"]=(a["src_end_ms"]+b["src_start_ms"])//2
for r in R: r["cut_start_ms"]=r["src_start_ms"]; r["cut_end_ms"]=r["src_end_ms"]; r["dur_ms"]=r["src_end_ms"]-r["src_start_ms"]
json.dump(R,open("words_ms.json","w"),indent=1)
P
  mkdir -p matte && python3 -I "$SC/matte.py" base.mov "$C/models/rvm_mobilenetv3_fp32.onnx" matte > matte.log 2>&1
  python3 -I - "$W" "$NF" <<'P'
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
  python3 -I "$SC/faces2.py" base.mov faces.json "$C/models/yunet.onnx"
  echo "PREPPED $(cat nframes) frames"; python3 -c "import json;print(' '.join(w['word'] for w in json.load(open('words_ms.json'))))" ;;
spec)
  W=$1; python3 -I "$SC/txt2plan.py" "$W/plan.txt" "$W/words_ms.json" "$W/plan.json"
  rm -rf "$W/cap/lines"; python3 -I "$SC/mkspec.py" "$W/words_ms.json" "$W/cap" "$(cat $W/nframes)" "$W/plan.json" ;;
build)
  need; W=$1; OUT=$2; V=$W/cap; cp "$C/line.html" "$V/line.html"
  node "$SC/lines.cjs" measure "$V/items.json" "$V/measure.json" "$V"
  python3 -I "$SC/layout3.py" "$V" "$W" "$K" > "$V/layout.txt"
  python3 -I "$SC/restack.py" "$V" 0.10 > /dev/null; python3 -I "$SC/aligncheck.py" "$V" | tail -3
  cp "$V/elements.json" "$V/elements_preface.json"; [ -f "$V/manual_y.json" ] || echo '{}' > "$V/manual_y.json"
  python3 -I "$SC/facefix.py" "$V" "$W/faces.json" "$V/manual_y.json" > /dev/null
  bash "$0" render "$W" "$OUT" ;;
fix)
  W=$1; V=$W/cap; cp "$V/elements_preface.json" "$V/elements.json"
  python3 -I "$SC/facefix.py" "$V" "$W/faces.json" "$V/manual_y.json" | tail -1 | cut -c1-400 ;;
render)
  W=$1; OUT=$2; V=$W/cap
  python3 -I "$SC/composite2.py" "$V" "$W" "$W/v1_silent.mp4" 1000000 800 | tail -1
  ffmpeg -v error -y -i "$W/v1_silent.mp4" -i "$W/base.mov" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
  python3 -I "$SC/sheet.py" "$V" "$W" "$(cat $W/nframes)" "$W/v1_silent.mp4"; echo "OUT $OUT  SHEET $V/sheet.jpg" ;;
render4k)
  need; W=$1; SRC=$2; OUT=$3; V=$W/cap
  S=$K python3 -I "$SC/scale4k.py" "$V" "$W/cap4k" | tail -1
  read -r SW SH SR < <(ffprobe -v error -select_streams v -show_entries stream=width,height,r_frame_rate -of csv=p=0:s=' ' "$SRC")
  S4=$SRC; if [ "$SW$SH$SR" != "2160384050/1" ]; then S4=$W/src4k.mov
    ffmpeg -v error -y -i "$SRC" -vf "scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840" -r 50 -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p -an "$S4"; fi
  SRC4K=$S4 python3 -I "$SC/composite4k.py" "$W/cap4k" "$W" "$W/v4k_silent.mp4" 1000000 800 | tail -1
  ffmpeg -v error -y -i "$W/v4k_silent.mp4" -i "$W/base.mov" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"; echo "OUT $OUT" ;;
*) sed -n 2,10p "$0"; exit 1 ;;
esac
