import sys,yaml,numpy as np,torch,cv2
sys.path.insert(0,"third/lp")
from src.modules.spade_generator import SPADEDecoder
from src.modules.warping_network import WarpingNetwork
from src.modules.motion_extractor import MotionExtractor
from src.modules.appearance_feature_extractor import AppearanceFeatureExtractor
from src.modules.stitching_retargeting_network import StitchingRetargetingNetwork
from src.utils.camera import headpose_pred_to_degree as deg,get_rotation_matrix as rotm
P=yaml.safe_load(open("third/lp/src/config/models.yaml"))["model_params"]; W="models/LivePortrait/liveportrait/"
def ld(c,k,f):
    m=c(**P[k+"_params"]); m.load_state_dict(torch.load(W+f"base_models/{f}.pth",map_location="cpu",weights_only=True)); return m.eval()
F_=ld(AppearanceFeatureExtractor,"appearance_feature_extractor","appearance_feature_extractor"); M_=ld(MotionExtractor,"motion_extractor","motion_extractor")
W_=ld(WarpingNetwork,"warping_module","warping_module"); G_=ld(SPADEDecoder,"spade_generator","spade_generator")
ck=torch.load(W+"retargeting_models/stitching_retargeting_module.pth",map_location="cpu",weights_only=True); R_={}
for n,k in(("stitching","retarget_shoulder"),("lip","retarget_mouth"),("eye","retarget_eye")):
    m=StitchingRetargetingNetwork(**P["stitching_retargeting_module_params"][n]); m.load_state_dict({a.replace("module.",""):b for a,b in ck[k].items()}); R_[n]=m.eval()
# crop squares on the 941x1672 stills: cx, cy, size
BOX={"s1":(400,600,900),"s3":(450,330,600),"s4":(478,430,560),"s5":(535,300,880),"s6":(497,485,580)}
def crop(im,b,d):
    cx,cy,s=b; A=np.float32([[d/s,0,d/2-cx*d/s],[0,d/s,d/2-cy*d/s]]); return cv2.warpAffine(im,A,(d,d),flags=cv2.INTER_AREA if s>d else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
class Face:
    @torch.no_grad()
    def __init__(s,rgb,box):
        c=crop(rgb,box,512); x=torch.from_numpy(cv2.resize(c,(256,256),interpolation=cv2.INTER_AREA)).float().permute(2,0,1)[None]/255
        k=M_(x); s.kp=k["kp"].view(1,21,3); s.exp=k["exp"].view(1,21,3); s.sc=k["scale"]; s.t=k["t"]; s.pose=[deg(k[a]) for a in("pitch","yaw","roll")]
        s.f=F_(x); s.xs=s.tr(torch.zeros(1,21,3))
    def tr(s,d,dp=0,dy=0,dr=0,ds=1.,tx=0,ty=0):
        R=rotm(s.pose[0]+dp,s.pose[1]+dy,s.pose[2]+dr); x=(s.kp@R+s.exp+d)*(s.sc*ds)[...,None]; x[:,:,:2]+=s.t[:,None,:2]+torch.tensor([tx,ty]); return x
    @torch.no_grad()
    def draw(s,d,stitch=True,**k):
        xd=s.tr(d,**k)
        if stitch:
            q=R_["stitching"](torch.cat([s.xs.view(1,-1),xd.view(1,-1)],1)); xd=xd+q[:,:63].view(1,21,3); xd[...,:2]+=q[:,None,63:65]
        o=G_(feature=W_(s.f,kp_source=s.xs,kp_driving=xd)["out"]); return (o[0].float().permute(1,2,0).clamp(0,1).numpy()*255).astype(np.uint8)
def expr(open_=0,wide=0,woo=0,smile=0,blink=0,px=0,py=0,brow=0):
    d=torch.zeros(1,21,3)
    d[0,20,1]+=smile*-.01; d[0,14,1]+=smile*-.02; d[0,17,1]+=smile*.0065; d[0,17,2]+=smile*.003
    for i,v in((13,-.00275),(16,-.00275),(3,-.0035),(7,-.0035)): d[0,i,1]+=smile*v
    d[0,19,1]+=open_*.001; d[0,19,2]+=open_*.0001; d[0,17,1]+=open_*-.0001
    d[0,20,2]+=wide*-.001; d[0,20,1]+=wide*-.001; d[0,14,1]+=wide*-.001
    d[0,14,1]+=woo*.001; d[0,3,1]+=woo*-.0005; d[0,7,1]+=woo*-.0005; d[0,17,2]+=woo*-.0005
    d[0,11,1]+=blink*.001; d[0,13,1]+=blink*-.0003; d[0,15,1]+=blink*.001; d[0,16,1]+=blink*-.0003
    d[0,11,0]+=px*.0007; d[0,15,0]+=px*.001; d[0,11,1]+=py*-.001; d[0,15,1]+=py*-.001
    d[0,1,1]+=brow*.001; d[0,2,1]+=-brow*.001
    return d
