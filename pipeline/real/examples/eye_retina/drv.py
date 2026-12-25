import numpy as np,ctypes,sys,cv2,os,time
from scipy.interpolate import PchipInterpolator as PI_
from tm import film
fl=np.ctypeslib.ndpointer(np.float32,flags='C');il=np.ctypeslib.ndpointer(np.int32,flags='C');ci=ctypes.c_int;cf=ctypes.c_float;f4=np.float32;vp=ctypes.c_void_p
E=ctypes.CDLL('./eye.so');E.settex.argtypes=[ci,vp,ci,ci,ci,ci];E.frame.argtypes=[fl,fl,ci,ci,cf,fl];E.hairs.argtypes=[fl,fl,ci,ci,fl,il,fl,ci];E.outer.argtypes=[cf,cf,cf,fl]
W,H=1080,1920;F0=1488.;FPS=30;MM=[]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def loadtex(ids=range(7)):
    for i,(n,w,h,c,wr) in enumerate((('iris',8192,1536,4,1),('skin',3072,3072,4,0),('vein',3072,3072,1,0),('scene',2048,2048,3,0),('ret0',4096,4096,4,0),('ret1',4096,4096,4,0),('ret2',4096,4096,4,0))):
        if i in ids:m=np.memmap(f'tx/{n}.bin',f4,'r');MM.append(m);E.settex(i,m.ctypes.data,w,h,c,wr)
AT=[.35,4.5,9.2,13.4,15.95,19.3,24.6,28.9,34.2,38.95];DUR=43.8
KZ=[(0,-21.5),(2.5,-18.5),(3.8,-14),(5.0,-4.5),(5.9,-.2),(7.2,.75),(8.8,1.05),(10.3,.9),(11.6,1.35),(12.6,2.35),(13.4,3.3),(14.6,5.2),(15.5,6.7),(16.4,8.3),(18.5,9.2),(21,9.5),(23.6,10.4)]
Zc=PI_(*zip(*KZ))
def K(*p):q=PI_(*zip(*p));a,b=p[0][0],p[-1][0];return lambda t:float(q(min(max(t,a),b)))
CX=K((0,0),(3.6,0),(5.6,1.9),(7.2,2.6),(8.8,1.9),(10.4,.9),(11.7,.10),(12.6,0),(15.5,0),(17,-1.0),(19,-.8),(21.5,.1),(24,0),(26.6,.022),(28.2,.022));CY=K((0,.2),(3.6,.2),(5.6,1.7),(7.2,2.0),(8.8,2.3),(10.4,1.0),(11.7,.1),(12.6,0),(15.5,0),(17,.8),(19,-.4),(21.5,0),(24,0),(26.6,-.024),(28.2,-.024))
LX=K((0,0),(4.4,.0),(5.9,.05),(7.2,-.40),(8.8,-.62),(10.3,-.55),(11.5,-.08),(12.4,0),(15.5,0),(17,-.22),(18.8,-.10),(20.5,-.06),(23.6,-.03),(25,0));LY=K((0,0),(4.4,.0),(5.9,.03),(7.2,-.22),(8.8,-.62),(10.3,-.55),(11.5,-.08),(12.4,0),(15.5,0),(17,.05),(18.8,-.02),(20.5,-.055),(23.6,-.03),(25,0))
RO=K((0,-.05),(4,0),(6,.12),(9,-.10),(12.4,.25),(16,.75),(19,.12),(20.5,0),(24,0),(27.5,.5))
RT=23.2 # retina at the pole
LD=PI_([23.6,24.4,25.2,26.2,27.2,28.2],np.log([12.8,9.5,4.0,.75,.16,.052]))
def dist(t):return float(np.exp(LD(min(t,28.2))))
def cam(t):
    z=float(Zc(t)) if t<23.6 else RT-dist(t);return CX(t),CY(t),z,LX(t),LY(t),RO(t)
PUP=K((0,2.45),(1.2,2.25),(2.6,1.55),(3.6,1.75),(6,1.8),(9.5,1.75),(11,2.05),(13,2.3))
def pars(t,z):
    blink=0;IN=(.25*ss(9.4,11.2,t)+.65*ss(11.2,13.4,t));pg=ss(18.7,20.0,t)*(1-ss(24.5,25.6,t));eta=1-ss(-6,-1.45,z);lg=.30*ss(9.6,11.6,t)+.55*ss(11.6,13.6,t)
    return [t,PUP(t),blink,IN,pg,eta,lg,.80,2.9,1.*(z<20),1.,1.0+.45*ss(14.5,16,t)*(1-ss(18.7,19.8,t)),1.0*ss(6,8,z)*(1-ss(21.5,23,z))*(1-.6*ss(24.4,25.2,t)),0,0,0]
r=np.random.RandomState(3)
def lashes():
    L=[];o=np.zeros(4,f4)
    def edge(x,up,b):
        lo,hi=-14.,14.
        for _ in range(26):
            m=(lo+hi)/2;E.outer(x,m,b,o);d=o[0] if up else o[1]
            if up:lo,hi=(m,hi) if d>.95 else (lo,m)
            else:lo,hi=(lo,m) if d>.80 else (m,hi)
        E.outer(x,lo,b,o);return lo,o[2]
    for up,n,ln in ((1,118,7.4),(0,64,4.2)):
        for i in range(n):
            x=-14.5+29*(i+r.uniform(-.45,.45))/n;l=ln*r.uniform(.72,1.08)*(1-.25*abs(x/15)**2);fan=(round(x/.9+.3*np.sin(x*3))*.9-x)*.13*(r.rand()<.75)+x*.030+r.normal(0,.05)+(.10 if up else -.05);cl_=r.uniform(.8,1.1)
            L.append((x,up,l,fan,cl_,r.uniform(.040,.062) if up else r.uniform(.022,.034),r.normal(0,.10),r.normal(0,.42 if up else .25)+.09*x))
    return L,edge
LS,EDGE=lashes()
VR=np.random.RandomState(9);VEL=[(VR.uniform(-13,13),VR.uniform(-16,16),VR.uniform(.5,1.3),VR.normal(0,.5),VR.uniform(.3,.8)) for _ in range(900)]
_ec={}
def hairpts(b):
    k=round(b,3)
    if k in _ec:return _ec[k]
    out=[]
    for x,up,l,fan,c,w,tw,sd in LS:
        y,z=EDGE(x,up,b);u=np.linspace(0,1,22);sg=-1 if up else 1
        # angle in the y-z plane: leaves the lid forward, curls away from the eye
        a0,a1=(-.10-1.1*b,1.0*c-.4*b) if up else (.05,.95*c);an=a0+(a1-a0)*u**.8+tw;dl=l/21;yy=y+sg*np.concatenate([[0],np.cumsum(np.sin(an[:-1])*dl)]);zz=z-np.concatenate([[0],np.cumsum(np.cos(an[:-1])*dl)]);xx=x+np.tan(fan)*u**1.3*l*.8+sd*u*u;out.append((np.stack([xx,yy,zz],1),w*(1-u**1.6)*(.8+.2*np.minimum(u*8,1))+.002,(.020,.012,.009),1.))
    o=np.zeros(4,f4)
    for x,y,l,a,w in VEL:
        E.outer(x,y,b,o)
        if max(o[0],o[1])<1.6:continue
        u=np.linspace(0,1,6);up=o[0]>o[1];d=np.array([.5+a*.3,(-.75 if up else .8)]);d/=np.hypot(*d);p=np.array([[x+d[0]*l*q+.12*a*q*q,y+d[1]*l*q] for q in u]);z=[]
        for q in p:E.outer(q[0],q[1],b,o);z.append(o[2]-.05-.22*np.sin(len(z)/5*2.6))
        out.append((np.column_stack([p,z]),.0065*(1-u*.8),(.52,.33,.20),.26*w))
    _ec.clear();_ec[k]=out;return out
def basis(c):
    fw=np.array([c[3],c[4],1.]);fw/=np.linalg.norm(fw);rt=np.array([fw[2],0,-fw[0]]);rt/=np.linalg.norm(rt);dn=np.cross(fw,rt);cr,sr=np.cos(c[5]),np.sin(c[5]);return fw,rt*cr+dn*sr,-rt*sr+dn*cr
def project(P,c,w,h,f):
    fw,a,b=basis(c);q=P-np.array(c[:3]);z=q@fw;zz=np.maximum(z,.05);return w/2+q@a/zz*f,h/2+q@b/zz*f,z
def drawhair(im,zb,c,b,w,h,f,al=1.):
    P=[];N=[];C=[];foc=max(.5,2-c[2])
    for p,r_,col,a in hairpts(b):
        x,y,z=project(p,c,w,h,f);R=r_/np.maximum(z,.05)*f;coc=np.abs(1/np.maximum(z,.3)-1/foc)*f*.030;k=float(np.median(R/(R+coc)));P.append(np.stack([x,y,R+coc*.7,z],1));N.append(len(p));C.append((*col,a*min(1,k*1.25)*al))
    E.hairs(im,zb,w,h,np.ascontiguousarray(np.concatenate(P),f4),np.array(N,np.int32),np.ascontiguousarray(np.array(C,f4)),len(N))
def eyeframe(t,q=1,c=None,over={}):
    w,h=W//q,H//q;f=F0/q;c=c or cam(t);p=pars(t,c[2]);
    for k,v in over.items():p[k]=v
    im=np.zeros((h,w,3),f4);z=np.zeros((h,w),f4);E.setx(2 if q==1 else 0);E.frame(im,z,w,h,f,np.array([*c,*p],f4))
    if c[2]<-1.5:drawhair(im,z,c,p[2],w,h,f)
    return np.ascontiguousarray(np.nan_to_num(im,nan=0.,posinf=30)),z,c
def dof(im,z,foc,k,mxr=22.):
    "thin-lens blur from depth; k = strength in px"
    h,w=z.shape;s=w/1080;coc=np.clip(np.abs(1-foc/np.maximum(z,1e-3))*k,0,mxr)*s;near=(z<foc*.8);nb=cv2.GaussianBlur(np.where(near,coc,0).astype(f4),(0,0),7*s);coc=np.maximum(coc,nb*1.15);coc=cv2.GaussianBlur(coc.astype(f4),(0,0),1.6*s)
    L=[im];R=[0.,1.6,4.,9.,18.]
    x=np.minimum(im,14)
    for r_ in R[1:]:
        r2=r_*s
        if r2>5:d=4;b=cv2.resize(cv2.GaussianBlur(cv2.resize(x,(w//d,h//d),interpolation=cv2.INTER_AREA),(0,0),r2/d),(w,h),interpolation=cv2.INTER_LINEAR)
        else:b=cv2.GaussianBlur(x,(0,0),max(r2,.3))
        L.append(b)
    lv=np.interp(coc/s*.75,R,range(5)).astype(f4);o=im.copy()
    for i in range(1,5):
        a=np.clip(lv-(i-1),0,1)[...,None];o=o*(1-a)+L[i]*a
    return o.astype(f4)
def bloom(c,k,th=.9):
    h,w=c.shape[:2];s=cv2.resize(np.maximum(c-th,0),(w//4,h//4),interpolation=cv2.INTER_AREA);s=np.minimum(s,14);u=w/1080;b=cv2.GaussianBlur(s,(0,0),4*u)*.5+cv2.GaussianBlur(s,(0,0),16*u)*.3+cv2.GaussianBlur(s,(0,0),50*u)*.2;return c+k*cv2.resize(b,(w,h))
if __name__=='__main__':
    q=int(sys.argv[2]);loadtex();L=[]
    for x in sys.argv[1].split(','):
        t0=time.time();im,z,c=eyeframe(float(x),q);print(x,[round(v,2) for v in c],round(time.time()-t0,1),flush=True);L.append(film(bloom(im,.35).astype(f4))[...,::-1])
        if q==1:cv2.imwrite(f's_{x}.jpg',L[-1],[1,93])
    m=int(sys.argv[3]);L=[cv2.resize(l,(540,960),interpolation=cv2.INTER_AREA) for l in L]
    while len(L)%m:L.append(L[0]*0)
    cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
