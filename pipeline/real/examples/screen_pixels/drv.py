import numpy as np,ctypes,sys,cv2,os,time,subprocess
from scipy.interpolate import PchipInterpolator as PI_
from tm import film
from post import dof,bloom
f4=np.float32
fl=np.ctypeslib.ndpointer(np.float32,flags='C');ci=ctypes.c_int;cf=ctypes.c_float;vp=ctypes.c_void_p
E=ctypes.CDLL('./p.so');E.setimg.argtypes=[ci,vp,ci,ci];E.setorg.argtypes=[cf,cf,ci,ci];E.setdrops.argtypes=[fl,ci];E.frame.argtypes=[fl,fl,ci,ci,cf,fl]
W,H=1080,1920;F0=1488.;FPS=30;DUR=44.0
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def K(*p):q=PI_(*zip(*p));a,b=p[0][0],p[-1][0];return lambda t:float(q(min(max(t,a),b)))
def KL(*p):k=K(*[(a,np.log(b)) for a,b in p]);return lambda t:float(np.exp(k(t)))
PX=.055;MP=[np.ascontiguousarray(np.load('img.npy').astype(f4)*1.3)];_m=MP[0];_m[...,2]*=.12+.88*ss(.08,.45,_m[...,2]/np.maximum(_m[...,0],1e-3)).astype(f4);NH,NW=MP[0].shape[:2]
for k in range(8):
    a=MP[-1];h,w=a.shape[:2];MP.append(np.ascontiguousarray(cv2.resize(a[:h//2*2,:w//2*2],(w//2,h//2),interpolation=cv2.INTER_AREA)))
for k,a in enumerate(MP):E.setimg(k,a.ctypes.data,a.shape[1],a.shape[0])
PHI=np.radians(-28.);e_=np.array([np.cos(PHI),np.sin(PHI),0]);R0=28.2
I0=int(NW/2+e_[0]*R0/PX);J0=int(NH/2-e_[1]*R0/PX);OX=-((I0+.5)*PX-NW*PX/2);OY=-(NH*PX/2-(J0+.5)*PX);E.setorg(OX,OY,I0,J0)
r_=np.random.RandomState(12);DP=[]
A=e_*(19.8-R0);B=e_*(26.35-R0);C=e_*(29.02-R0)
for x,y,q,h in ((A[0]-1.4,A[1]+2.2,1.55,.62),(A[0]+2.7,A[1]-2.6,.8,.6),(A[0]-3.6,A[1]-1.6,.55,.6)):DP.append((x,y,q,h))
while len(DP)<44:
    a,q=r_.rand()*6.28,31*np.sqrt(r_.rand());x,y=OX+q*np.cos(a),OY+q*np.sin(a)*1.35;s=.5+2.3*r_.rand()**2.4
    u=np.clip(((x-A[0])*(C-A)[0]+(y-A[1])*(C-A)[1])/((C-A)@(C-A)),0,1);
    if np.hypot(x-A[0]-(C-A)[0]*u,y-A[1]-(C-A)[1]*u)<s+1.5:continue
    if any(np.hypot(x-d[0],y-d[1])<s+d[2]+.4 for d in DP):continue
    DP.append((x,y,s,r_.uniform(.45,.68)))
DP=np.array(DP,f4);E.setdrops(np.ascontiguousarray(DP),len(DP))
D_=KL((0,184),(2.6,176),(4.2,140),(5.4,48),(6.5,14),(7.8,4.6),(9.3,1.45),(11.0,.52),(14.4,.40),(15.6,.75),(17.1,13),(18.2,5.5),(19.8,1.05),(21.8,.80),(23.0,1.0),(24.6,.80),(25.6,.42),(26.8,.10),(28.1,.0085),
      (34.9,.0085),(35.7,.05),(36.6,.6),(37.4,6),(38.2,45),(39.3,140),(41.2,174),(44,184))
EL=K((0,53),(3,51),(5.4,55),(7.8,60),(9.5,52),(11.5,50),(14.4,60),(17.4,72),(19.8,55),(22,52),(24.6,55),(26.8,72),(28.1,82),(34.9,82),(36.6,70),(38.2,58),(41,52.5),(44,53))
AZ=K((0,4),(3,1),(5.4,-8),(7.8,-14),(11,-6),(14.4,8),(17.4,4),(19.8,-6),(24.6,8),(28.1,0),(34.9,0),(36.6,10),(38.2,14),(41,7),(44,4))
RL=K((0,-.03),(4,-.02),(6.5,.10),(9.5,.05),(14.4,-.12),(17.4,0),(20,.08),(24.6,-.05),(28.1,.0),(34.9,0),(37,.10),(41,-.02),(44,-.03))
UA=K((0,0),(16.2,0),(19.6,1),(21.6,1.0),(23.4,2),(24.7,2),(26.0,3),(44,3))
AMP=KL((np.log(.008),.10),(np.log(.05),.13),(np.log(.4),.145),(np.log(1.2),.27),(np.log(5),.95),(np.log(9),1),(np.log(300),1))
def target(t):
    P=[A,B,C,np.zeros(3)];u=UA(t);i=min(int(u),2);p=P[i]+(P[i+1]-P[i])*(u-i);p=p.copy()
    if 10<t<16.5:p=p+np.array([.11,.05,0])*(t-10)/5*float(1-ss(14.5,16.5,t))
    w=float(1-ss(2.2,6.0,t)) if t<20 else float(ss(36.8,40.6,t));return p*(1-w)+np.array([OX+1,OY+13,0])*w
def setup(t):
    D=D_(t);el,az=np.radians(EL(t)),np.radians(AZ(t));T=target(t);d=np.array([-np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),-np.sin(el)]);P=T-D*d
    a=np.cross(d,[0,0,1.]);a/=np.linalg.norm(a);b=np.cross(d,a);ro=RL(t);a,b=a*np.cos(ro)+b*np.sin(ro),b*np.cos(ro)-a*np.sin(ro)
    return P,np.stack([a,b,d]),D
def render(t,q=1,ex=None):
    P,C,D=setup(t);w,h=W//q,H//q;f=F0*w/W;E.setx((2 if q<3 else 1) if ex is None else ex)
    lz=np.log(P[2]);ng=1+.5*float(ss(np.log(1.6),np.log(9),lz));room=float(ss(np.log(1.2),np.log(8),lz))
    g=[*P,*C[0],*C[1],*C[2],AMP(np.log(D))/(1+.25*float(ss(3,.8,D))),ng,room,1.]
    im=np.zeros((h,w,3),f4);z=np.zeros((h,w),f4);E.frame(im,z,w,h,f,np.array(g,f4));im=np.ascontiguousarray(np.clip(np.nan_to_num(im,nan=0.,posinf=30),0,60))
    k=float(np.interp(np.log(D),np.log([.008,.05,.4,1.2,5,15,60,200]),[4,16,22,20,18,20,14,9]))
    im=dof(im,np.ascontiguousarray(np.minimum(z,1e4)),D,k,18);o=film(bloom(im*1.55,.26,.9).astype(f4));return o
def sheet(L,m,p='p.jpg'):
    L=[cv2.resize(l,(432,768),interpolation=cv2.INTER_AREA) for l in L]
    while len(L)%m:L.append(L[0]*0)
    cv2.imwrite(p,np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
import nd
def frame(t,q=1):
    a=float(ss(27.75,28.35,t)*(1-ss(34.75,35.15,t)));o=0
    if a<1:o=render(t,q).astype(f4)*(1-a)
    if a>0:o=o+nd.render(t,q).astype(f4)*a
    return np.clip(o+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        q=int(sys.argv[4]);L=[]
        for x in sys.argv[2].split(','):
            t0=time.time();im=frame(float(x),q)[...,::-1];print(x,round(time.time()-t0,1),flush=True)
            if q==1:cv2.imwrite(f's_{x}.jpg',im,[1,93])
            L.append(im)
        sheet(L,int(sys.argv[3]))
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 11 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(np.ascontiguousarray(frame(i/FPS)).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
