#!/bin/bash
# render.sh S name : composite -> mux -> sheet (after layout + facefix)
S=$1; n=$2; N=$S/batch4/$n; V=$N/cap; NF=$(cat $N/nframes); P=/home/user/Indris-Motion-Edit/projects/drive-batch-dec
cd $S && python3 -I scripts/composite2.py $V $N $N/v1_silent.mp4 1000000 800 | tail -1
ffmpeg -v error -y -i $N/v1_silent.mp4 -i $N/base.mov -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart $P/${n}_captioned.mp4
python3 -I batch4/tools/sheet.py $V $N $NF $N/v1_silent.mp4
