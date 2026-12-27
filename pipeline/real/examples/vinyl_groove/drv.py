import numpy as np,ctypes,sys,cv2,os,time,subprocess
from scipy.interpolate import PchipInterpolator as PI_
from tm import film
from post import dof,bloom
f4=np.float32
fl=np.ctypeslib.ndpointer(np.float32,flags='C');ci=ctypes.c_int;cf=ctypes.c_float;vp=ctypes.c_void_p
E=ctypes.CDLL('./lp.so');E.setlab.argtypes=[vp,ci];E.frame.argtypes=[fl,fl,ci,ci,cf,fl];E.sig.argtypes=[ci,cf,fl,fl]
W,H=1080,1920;F0=1488.;FPS=30;DUR=44.2
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def K(*p):q=PI_(*zip(*p));a,b=p[0][0],p[-1][0];return lambda t:float(q(min(max(t,a),b)))
LAB=cv2.imread('label.png')[...,::-1].copy()
def spinblur(im,deg):
    n=9;o=np.zeros(im.shape,f4)
    for i in range(n):o+=cv2.warpAffine(im,cv2.getRotationMatrix2D((511.5,511.5),(i/(n-1)-.5)*deg,1),(1024,1024),borderMode=cv2.BORDER_REPLICATE)
    return np.ascontiguousarray((o/n).astype(np.uint8))
LB1=spinblur(LAB,3.4)
# ---- groove speed mm/s (real 412) and travel
lv=K((0,np.log(412)),(4.2,np.log(412)),(8.3,np.log(.24)),(10,np.log(.20)),(13,np.log(.20)),(15,np.log(.24)),(22,np.log(.22)),(26,np.log(.15)),(33,np.log(.14)),(34.6,np.log(.3)),(37.6,np.log(412)),(44,np.log(412)))
_t=np.arange(0,DUR+1,1/600);_v=np.exp([lv(x) for x in _t]);_S=np.cumsum(_v)/600.;_S-=np.interp(20,_t,_S)
def Sof(t):return float(np.interp(t,_t,_S))
def sig(s,bl):
    l=np.zeros(1,f4);r=np.zeros(1,f4);E.sig(0,s,l,r);return float(l[0]),float(r[0])
lD=K((0,np.log(350)),(2.2,np.log(318)),(3.6,np.log(230)),(5.0,np.log(70)),(6.3,np.log(16)),(7.6,np.log(4.2)),(8.8,np.log(1.65)),(10.4,np.log(1.25)),(12.6,np.log(1.05)),(14.0,np.log(1.0)),(15.3,np.log(1.0)),(17.5,np.log(.95)),(20.,np.log(.93)),(21.8,np.log(.86)),(23.6,np.log(.56)),(25.5,np.log(.42)),(29,np.log(.27)),(30.5,np.log(.40)),(33.6,np.log(.46)),(35.0,np.log(2.2)),(36.2,np.log(25)),(37.4,np.log(130)),(38.6,np.log(250)),(41,np.log(335)),(44.2,np.log(350)))
EL=K((0,43),(2.2,40),(3.6,35),(5,27),(6.3,24),(7.6,27),(8.8,40),(10.4,47),(12.6,40),(14,14),(15.3,5),(16.8,2.6),(18.4,3.2),(20.0,31),(21.8,35),(23.5,6),(25.5,4.6),(29,9),(30.5,20),(33.6,24),(35,30),(36.2,27),(37.4,29),(38.6,35),(41,41),(44.2,43))
AZ=K((0,14),(2.2,4),(3.6,-6),(5,-22),(6.3,-30),(7.6,-24),(8.8,-16),(10.4,-9),(12.6,2),(14,1),(15.3,0),(18.4,0),(20.2,9),(21.8,11),(23.6,0),(29,0),(30.5,14),(33.6,34),(35,30),(36.2,18),(37.4,14),(38.6,16),(41,17),(44.2,14))
FO=K((13.5,1.),(15.5,.35),(18.4,.35),(20,.9),(21.8,.9),(23.5,.4),(27,.45),(29.5,1.))
RL=K((0,0),(15,0),(17,.05),(19.5,-.06),(22.5,.04),(25.5,0),(44.2,0))
# target: record centre side -> needle tip -> groove ahead
def target(t):
    k=float(1-ss(1.2,5.2,t)) if t<20 else float(ss(35.6,40.6,t));P=np.array([-84.,26.,-8.])*k
    ride=float(ss(13.0,15.3,t)*(1-ss(33.8,34.8,t)));P[2]+=.012*float(ss(7.5,9,t)*(1-ss(35,36,t)));P[2]+=ride*(-.012);P[1]+=float(ss(7.6,9.,t)*(1-ss(13,15.,t)))*(-.30)+0
    P[2]+=float(ss(5,6.3,t)*(1-ss(7.2,8.4,t))+ss(35.2,36.2,t)*(1-ss(37,38.5,t)))*2.2
    return P,ride
GA=K((23.4,0),(24.1,.85),(25.7,.85),(26.4,.30),(28.3,.30),(29.2,.75),(33.6,.5),(34.6,0));GB=K((25.8,0),(26.5,.85),(33.6,.5),(34.6,0))
def groovec(t,y):
    l=r=0;n=0
    for d in np.linspace(-.05,.05,7):
        a,b=sig(Sof(t)+y+d,0);l+=a;r+=b;n+=1
    return (l+r)/2/n
def setup(t):
    v=np.exp(lv(t));bl=v/30*.5*.35 if v>3 else 0.;S=Sof(t);sp=(-(S-Sof(0))/118.-.22)%(2*np.pi);l,r=sig(S,0);k=float(1/(1+(30*bl)**2));sx=(l+r)/2*k;hw=.027+(r-l)/2*k;sz=-hw+.018*1.4142+.0015
    D=float(np.exp(lD(t)));el,az=np.radians(EL(t)),np.radians(AZ(t));T,ride=target(t)
    foc=D*FO(t)
    d=np.array([-np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),-np.sin(el)]);P=T-D*d
    if ride>0:
        P=P+ride*np.array([groovec(t,P[1]),0,0]);aim=T+ride*np.array([sx*.7,0,.0]);d=aim-P;d/=np.linalg.norm(d)
    a=np.cross(d,[0,0,1.]);a/=np.linalg.norm(a);b=np.cross(d,a);ro=RL(t);a,b=a*np.cos(ro)+b*np.sin(ro),b*np.cos(ro)-a*np.sin(ro)
    return P,np.stack([a,b,d]),foc,S,sp,sx,sz,bl,v
def render(t,q=1,ex=None):
    P,C,D,S,sp,sx,sz,bl,v=setup(t);sm=q==1 and 5.4<t<37.4;w,h=(900,1600) if sm else (W//q,H//q);f=F0*w/W;L=LB1 if v>120 else LAB;E.setlab(L.ctypes.data,1024)
    # composition: subject a bit below the middle in wide shots
    if q<3:E.setx(2 if ex is None else ex)
    else:E.setx(1)
    g=[*P,*C[0],*C[1],*C[2],t,S,sp,GA(t),sx,sz,1.,(float(np.clip((70-v)/50,.15,1)) if v<70 else 0.),bl,(.9*S+.4)%6.2831853,(2.3*S)%6.2831853,(1.7*S)%6.2831853,GB(t)]
    im=np.zeros((h,w,3),f4);z=np.zeros((h,w),f4);E.frame(im,z,w,h,f,np.array(g,f4));im=np.ascontiguousarray(np.nan_to_num(im,nan=0.,posinf=30))
    k=float(np.interp(np.log(D),np.log([.19,.3,.6,1.2,4,16,70,300,455]),[7,8,11,16,24,28,18,9,6]))
    im=dof(im,np.ascontiguousarray(np.minimum(z,1e4)),D,k,18);o=film(bloom(im*1.15,.30,1.).astype(f4))
    if sm:
        o=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC);o=cv2.addWeighted(o,1.25,cv2.GaussianBlur(o,(0,0),1.1),-.25,0)
    return o
def sheet(L,m,p='p.jpg'):
    L=[cv2.resize(l,(432,768),interpolation=cv2.INTER_AREA) for l in L]
    while len(L)%m:L.append(L[0]*0)
    cv2.imwrite(p,np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
if __name__=='__main__':
    if sys.argv[1]=='still':
        q=int(sys.argv[4]);L=[]
        for x in sys.argv[2].split(','):
            t0=time.time();im=render(float(x),q)[...,::-1];print(x,round(time.time()-t0,1),flush=True)
            if q==1:cv2.imwrite(f's_{x}.jpg',im,[1,93])
            L.append(im)
        sheet(L,int(sys.argv[3]))
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 11 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(np.ascontiguousarray(render(i/FPS)).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
