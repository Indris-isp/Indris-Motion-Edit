# Face box track at 5 fps. args: source.mp4 face.json
# Each row: [t, face_cx, face_cy, box_x0, box_y0, box_x1, box_y1] as fractions of the source frame.
# The box covers hair + face skin (incl. beard) down to the chin; captions must stay off it.
import os,sys,subprocess,numpy as np,json,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
SKILL=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
o=vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=SKILL+"assets/multiclass.tflite"),running_mode=vision.RunningMode.VIDEO,output_confidence_masks=True)
seg=vision.ImageSegmenter.create_from_options(o)
p=subprocess.Popen(["ffmpeg","-v","error","-i",sys.argv[1],"-vf","fps=5,scale=640:360","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
out=[];n=0
while True:
    b=p.stdout.read(640*360*3)
    if len(b)<640*360*3: break
    f=np.frombuffer(b,np.uint8).reshape(360,640,3)
    cm=seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=f),n*200).confidence_masks
    face=np.maximum(cm[3].numpy_view().squeeze(),cm[1].numpy_view().squeeze()); ys,xs=np.where(face>0.5)
    fs=cm[3].numpy_view().squeeze(); ys2,xs2=np.where(fs>0.5)
    if len(xs2)>30:
        out.append([n/5,float(xs2.mean()/640),float(ys2.mean()/360),float(np.percentile(xs,2)/640),float(np.percentile(ys,1)/360),float(np.percentile(xs,98)/640),float(np.percentile(ys2,99.5)/360)])
    else: out.append([n/5,None,None,None,None,None,None])
    n+=1
json.dump(out,open(sys.argv[2],"w")); print(n)
