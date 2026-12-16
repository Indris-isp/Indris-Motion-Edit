# Vertical face track at 6 fps. args: source.mp4 face.json
# Row: [t, face_cx, face_cy, x0, y0, x1, y1] as fractions of the 9:16 source frame.
# Box = hair + face skin (beard included) down to the chin. Captions must stay off it.
import os,sys,subprocess,numpy as np,json,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
M=os.path.expanduser(os.environ.get("SEGMODEL","/home/user/Indris-Motion-Edit/.claude/skills/reference-style-edit/assets/multiclass.tflite"))
o=vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=M),running_mode=vision.RunningMode.VIDEO,output_confidence_masks=True)
seg=vision.ImageSegmenter.create_from_options(o)
W,H,FPS=360,640,6
p=subprocess.Popen(["ffmpeg","-v","error","-i",sys.argv[1],"-vf",f"fps={FPS},scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
out=[];n=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    cm=seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=f),int(n*1000/FPS)).confidence_masks
    hair=cm[1].numpy_view().squeeze(); fs=cm[3].numpy_view().squeeze()
    ys,xs=np.where(np.maximum(hair,fs)>0.5); ys2,xs2=np.where(fs>0.5)
    if len(xs2)>40:
        out.append([round(n/FPS,3),float(xs2.mean()/W),float(ys2.mean()/H),float(np.percentile(xs,2)/W),float(np.percentile(ys,1)/H),float(np.percentile(xs,98)/W),float(np.percentile(ys2,99.5)/H)])
    else: out.append([round(n/FPS,3),None,None,None,None,None,None])
    n+=1
json.dump(out,open(sys.argv[2],"w")); print(n)
