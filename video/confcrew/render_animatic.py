"""Concept animatic: rough storyboard frames timed to the current cut, with the existing Drive-sourced mix (out/audio.wav).
-> out/concept/<theme>/animatic.mp4   (1080x1920, 30 fps)"""
import subprocess, sys, os
START=[0, 2.8, 5.6, 8.6, 12.0, 14.8, 17.9, 20.5, 22.9]; END=26.3; XF=0.5; FPS=30
NAMES={'ink':'A · Ink & Signal','electric':'B · Electric Blue','daylight':'C · Daylight','block':'D · Color Block'}
FONT=os.path.abspath('../fonts/Inter-700.ttf')
for t in (sys.argv[1:] or list(NAMES)):
    d=f'out/concept/{t}'; L=[]
    for i in range(9):
        a=START[i]-(XF/2 if i else 0); b=(START[i+1]+XF/2) if i<8 else END
        L.append(b-a)
    inp=[]; fl=[]
    for i,l in enumerate(L):
        inp+=['-loop','1','-framerate',str(FPS),'-t',f'{l:.3f}','-i',f'{d}/full_{i+1}.png']
        n=int(l*FPS)+2
        fl.append(f"[{i}:v]scale=w='2*trunc(540*(1+0.035*t/{l:.3f}))':h='2*trunc(960*(1+0.035*t/{l:.3f}))':eval=frame,crop=1080:1920,setsar=1,fps={FPS},format=yuv420p[v{i}]")
    prev='v0'
    for k in range(1,9):
        off=START[k]-XF/2; out=f'x{k}'
        fl.append(f"[{prev}][v{k}]xfade=transition=fade:duration={XF}:offset={off:.3f}[{out}]"); prev=out
    lab=f"CONCEPT ANIMATIC  ·  OPTION {NAMES[t].upper()}"
    fl.append(f"[{prev}]drawbox=x=0:y=1840:w=1080:h=80:color=black@0.75:t=fill,drawtext=fontfile={FONT}:text='{lab}':fontsize=26:fontcolor=white:x=40:y=1868,drawtext=fontfile={FONT}:text='%{{pts\\:hms}}':fontsize=26:fontcolor=white@0.8:x=w-tw-40:y=1868[vout]")
    cmd=['ffmpeg','-y','-v','error']+inp+['-i','out/audio.wav','-filter_complex',';'.join(fl),'-map','[vout]','-map',f'{9}:a','-t',str(END),
         '-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',f'{d}/animatic.mp4']
    subprocess.run(cmd,check=True); print('ok',t)
