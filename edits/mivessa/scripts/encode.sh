cd /tmp/claude-0/s/163934805846/scratchpad; mkdir -p out
X="-c:v libx264 -preset medium -crf 17 -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 25"
C="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -y -v error -framerate 30 -i work/frames/f%04d.png -i work/master.wav -vf "$C" $X out/mivessa_ugc_25s_clean.mp4
ffmpeg -y -v error -framerate 30 -i work/frames/f%04d.png -loop 1 -framerate 30 -t 25 -i work/ov_hook.png -loop 1 -framerate 30 -t 25 -i work/ov_label.png -i work/master.wav -filter_complex "[1]format=rgba,fade=in:st=0.05:d=0.15:alpha=1,fade=out:st=2.85:d=0.15:alpha=1[h];[0][h]overlay=enable='lt(t,3)'[a];[a][2]overlay=enable='lt(t,23)',$C[v]" -map "[v]" -map 3:a $X out/mivessa_ugc_25s.mp4
ls -la out
