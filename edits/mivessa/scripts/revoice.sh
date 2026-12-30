#!/bin/sh
# Swap in final voice lines: revoice.sh <folder with line1..line6 .wav/.mp3>
# Re-aligns the script, re-acts every face, re-renders and re-encodes. Old frames are kept in dated folders.
set -e; V=$1; T=$(date +%s)
[ -d work/face ] && mv work/face work/face_$T; [ -d web/f ] && mv web/f web/f_$T; [ -d work/frames ] && mv work/frames work/frames_$T
mkdir -p work/voice_$T work/frames; for i in 1 2 3 4 5 6; do ffmpeg -v error -y -i "$(ls $V/line$i.* | head -1)" -ac 1 -ar 24000 work/voice_$T/line$i.wav; done
./ml/bin/python -W ignore code/align.py work/voice_$T; ./ml/bin/python -W ignore code/faces.py work/voice_$T s1,s3,s4,s5,s6; ./ml/bin/python -W ignore code/comp.py s1,s3,s4,s5,s6
node code/render.cjs --out work/frames --from 0 --to 750
./ml/bin/python -W ignore code/audio.py work/voice_$T; ffmpeg -y -v error -i work/mix.wav -af "loudnorm=I=-15:TP=-2:LRA=9,aresample=48000" work/master.wav; sh code/encode.sh
