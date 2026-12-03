#!/usr/bin/env bash
# Blends the 2 sub-frames per frame (motion blur), masters the mix to -14 LUFS / -1 dBTP, muxes the final MP4.
set -euo pipefail; cd "$(dirname "$0")/out"
J=$(ffmpeg -hide_banner -i mix_raw.wav -af loudnorm=I=${LUFS:--14}:TP=-1:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i mix_raw.wav -af "loudnorm=I=${LUFS:--14}:TP=-1:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -c:a pcm_s24le mix.wav
SUB=${SUB:-3}
ffmpeg -v error -y -framerate $((30*SUB)) -i frames/f%06d.png -i mix.wav \
  -vf "tmix=frames=$SUB,select='eq(mod(n\,'$SUB')\,'$((SUB-1))')',setpts=N/30/TB,format=yuv420p" -r 30 \
  -c:v libx264 -preset slow -crf 16 -profile:v high -movflags +faststart -c:a aac -b:a 256k -shortest ISP_Agency_just_post_the_video_1920x1080.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact ISP_Agency_just_post_the_video_1920x1080.mp4
ffmpeg -hide_banner -i ISP_Agency_just_post_the_video_1920x1080.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tail -2
