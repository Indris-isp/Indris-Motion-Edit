"""Average each frame's sub-frames (motion blur) and pipe to ffmpeg. usage: cb_blend.py frames_dir out.mp4 fps"""
import sys, json, subprocess, numpy as np
from PIL import Image
d,out,fps=sys.argv[1],sys.argv[2],sys.argv[3]; plan=json.load(open(f'{d}/plan.json'))
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',fps,'-i','-',
  '-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for f,S in enumerate(plan):
    acc=np.zeros((1920,1080,3),np.uint32)
    for j in range(S): acc+=np.asarray(Image.open(f'{d}/f{f:04d}_{j:02d}.jpg').convert('RGB'))
    ff.stdin.write(((acc+S//2)//S).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
