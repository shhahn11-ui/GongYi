import sys,time,cv2,subprocess
from scipy.interpolate import PchipInterpolator as PI_
from lib import *
from tm import film
from post import dof,bloom
W,H=1080,1920;FPS=30;DUR=44.
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def K(*p):q=PI_(*zip(*p));a,b=p[0][0],p[-1][0];return lambda t:float(q(min(max(t,a),b)))
def KL(*p):k=K(*[(a,np.log(b)) for a,b in p]);return lambda t:float(np.exp(k(t)))
G0=E.ground(0,-2.85)
ALT=KL((0,1.40),(2.6,1.55),(3.4,2.6),(4.4,24),(5.4,200),(6.4,700),(7.4,960),(10.4,1060),(11.4,1060))
YC=K((0,-2.85),(3.0,-2.95),(4.4,-17),(6.0,-45),(7.6,-30),(10.4,60),(11.4,60))
PT=K((0,9.6),(2.6,9),(3.5,2),(4.4,-9),(5.6,-14),(7.4,-14),(12.0,-14),(14.4,-3),(23.9,-1.5),(27.3,27.2),(31.2,27.4),(34.0,9),(44,9.6))
YW=K((0,0),(7,0),(8.6,2.0),(10.4,0),(11.6,0),(14.6,-90),(18,-82),(20.9,-77),(23.9,-90),(26.9,0),(44,0))
RO=K((0,0),(6.4,0),(8.6,-2.2),(11,1.),(14,0),(44,0))
FC=KL((0,600),(3,600),(6.4,505),(10.6,500),(14.4,1400),(24,1400),(27.2,4300),(28.9,8800),(30.9,8800),(33.9,600),(44,600))
XC=K((0,0),(34.2,0),(36.0,1.85),(37.6,1.85),(41.2,0),(44,0))
D_=KL((10.4,900),(11.4,420),(12.8,40),(14.4,4.7),(15.8,4.15),(18,4.2),(20.4,4.7),(22.2,8.2),(24.0,8.4),(26,22),(27.2,42),(28.3,150),(29.6,480),(31,760),(33.4,1500))
OFF=K((13,0),(14.6,1),(24,1),(26,0))
BEAM=K((14.55,0),(15.9,1.9),(17.2,3.8),(18.9,5.7),(20.4,9.),(21.,14))
def tm_(t):return min(t,10.4+.35*(1-np.exp(-max(t-10.4,0)/.35))) if t<33.4 else t-22.6
def look(pitch,yaw,ro):
    p,y,r=np.radians([pitch,yaw,ro]);d=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),np.sin(p)]);a=np.cross(d,[0,0,1.]);a/=np.linalg.norm(a);b=np.cross(d,a);return a*np.cos(r)+b*np.sin(r),b*np.cos(r)-a*np.sin(r),d
RED=42.12-14.
def setup(t):
    a,b,d=look(PT(t),YW(t),RO(t));f=FC(t);AP=[0,60.,1060]
    if t<10.4 or t>=33.9:
        m=0;P=[XC(t),YC(t) if t<20 else -2.85,(G0+ALT(t) if t<5.4 else ALT(t)+G0*(1-ss(5.4,7.4,t))) if t<20 else G0+1.40];WP=P;D=1000
    else:
        m=1;D=D_(t);tr=t>24
        # after 24 s the hero stays on the red direction while the frame slides to the violet side
        h=np.array(d) if t<24 else look(PT(t)+(RED-PT(t))*ss(26,27.2,t),YW(t),0)[2]
        if t>27.2:h=look(RED,0,0)[2]
        o=OFF(t);aim=np.array([0,-.50,-.30])*o*D/4.1*.92;P=aim-h*D if t<24.0 or o>0 else -h*D
        WP=AP if t<20 else [0,-2.85,G0+1.40]
    g=[*P,*a,*b,*d,tm_(t),.50 if not m else float(0+.50*(1-ss(24,25,t)*(1-ss(30.9,32.4,t)))),2,.18,0,3.5,-.05,
       16 if t<24 else 9, float(ss(10.4,11.3,t)*(1-ss(23.2,23.9,t)) if t<24 else ss(24.2,25.6,t)*(1-ss(31.8,33.2,t))),12 if t<24 else 7,
       BEAM(t),float(ss(25.6,26.8,t)),float(ss(24.6,26.,t)), float(ss(13.2,14.2,t)*(1-ss(26.95,27.25,t))) if m else 0.,600 if t<24 else 1400,*WP,float(ss(14.5,15.1,t)*(1-ss(25.5,26.4,t)))]
    return m,np.array(g,f4),f,D
def render(t,q=1,ex=None,raw=False):
    m,g,f,D=setup(t);soft=m and 13.6<t<33;w,h=((900,1600) if soft else (W,H)) if q==1 else (W//q,H//q);im=np.zeros((h,w,3),f4);z=np.zeros((h,w),f4);E.setx((2 if q<3 else 1) if ex is None else ex);gb=np.zeros((h,w,3),f4);E.frame(im,z,gb,w,h,f*w/W,m,g)
    im=np.ascontiguousarray(np.nan_to_num(im,nan=0.,posinf=30));im=np.clip(im,0,60)
    if m:
        k=float(np.interp(t,[10.4,11.4,12.8,14.4,24,26,27.4,31,33.4],[0,5,9,15,13,9,7,6,0]));foc=max(D-(1. if D<20 else 0),.5)
        if t<13.4:foc=min(foc,max(D,60))
        im=dof(im,np.ascontiguousarray(np.minimum(z,1e4)),foc,k,18)+gb
    elif t<4 or t>33:
        k=9*float(1-ss(2.6,3.6,t) if t<20 else 1);im=dof(im,np.ascontiguousarray(np.minimum(z,2.6)),2.6,k,12) if k>.1 else im
    o=film(bloom(im*float(np.interp(t,[0,3,6,24,26,33,34],[1.25,1.25,1.3,1.25,1.2,1.2,1.25])),.22,1.).astype(f4))
    if soft and q==1:o=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC);o=cv2.addWeighted(o,1.25,cv2.GaussianBlur(o,(0,0),1.1),-.25,0)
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
