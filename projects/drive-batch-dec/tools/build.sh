#!/bin/bash
# build.sh S name : layout -> restack -> aligncheck -> face/Instagram-safe fix -> composite -> mux -> sheet
S=$1; n=$2; N=$S/batch4/$n; V=$N/cap; NF=$(cat $N/nframes); P=/home/user/Indris-Motion-Edit/projects/drive-batch-dec
cd $S && node scripts/lines.cjs measure $V/items.json $V/measure.json $V && python3 -I scripts/layout3.py $V $N $S > $V/layout.txt && python3 -I scripts/restack.py $V 0.10 > /dev/null && python3 -I scripts/aligncheck.py $V | tail -1
cp $V/elements.json $V/elements_preface.json; [ -f $V/manual_y.json ] || echo '{}' > $V/manual_y.json
python3 -I batch4/tools/facefix.py $V $N/faces.json $V/manual_y.json
python3 -I scripts/composite2.py $V $N $N/v1_silent.mp4 1000000 800 | tail -1
ffmpeg -v error -y -i $N/v1_silent.mp4 -i $N/base.mov -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart $P/${n}_captioned.mp4
python3 -I batch4/tools/sheet.py $V $N $NF $N/v1_silent.mp4
echo BUILT $n
