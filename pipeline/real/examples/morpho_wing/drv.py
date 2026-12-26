import numpy as np,ctypes,sys,cv2,os,time
from scipy.interpolate import PchipInterpolator as PI_
from scipy.spatial.transform import Rotation as Ro
from tm import film
from post import *
fl=np.ctypeslib.ndpointer(np.float32,flags='C');il=np.ctypeslib.ndpointer(np.int32,flags='C');ci=ctypes.c_int;cf=ctypes.c_float;vp=ctypes.c_void_p
E=ctypes.CDLL('./wing.so');E.settex.argtypes=[ci,vp,ci,ci,ci];E.frame.argtypes=[fl,fl,ci,ci,cf,fl];E.hairs.argtypes=[fl,fl,ci,ci,fl,il,fl,ci]
W,H=1080,1920;F0=1488.;FPS=30;MM=[]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def loadtex():
    for i,(n,w,h,c) in enumerate((('fore',2016,2968,8),('hind',2016,2968,8),('leaf',1600,2200,3))):
        m=np.memmap(f'tx/{n}.bin',f4,'r');MM.append(m);E.settex(i,m.ctypes.data,w,h,c)
def K(*p):q=PI_(*zip(*p));a,b=p[0][0],p[-1][0];return lambda t:float(q(min(max(t,a),b)))
AT=[.35,4.0,8.0,11.5,15.2,18.9,23.8,27.2,30.9,36.5,39.3];DUR=43.6
N0,N1=14.2,14.65   # wing -> nano
M0,M1=29.15,29.5   # nano -> wing
lD=PI_([0,2.4,3.3,4.2,5.2,6.3,7.6,8.6,9.6,11.2,12.6,13.7,14.7],np.log([178,166,125,48,8.5,2.0,.95,.62,.205,.140,.048,.0225,.0190]))
lE=PI_([29.0,29.6,30.3,31.1,31.9,32.7,33.6,35.2,36.5,43.6],np.log([.0190,.030,.30,3.6,34,72,98,120,176,178]))
def dist(t):return float(np.exp(lD(min(t,14.7)))) if t<22 else float(np.exp(lE(max(t,29.))))
lock=lambda t:float(ss(2.7,5.0,t)*(1-ss(31.4,34.6,t)))
def flap(t):
    if t<3.4:return np.radians(9+34*(np.sin(np.pi*(t+.25)/1.13)**2)*(1-ss(2.1,3.2,t)))
    if t<34.6:return np.radians(9)
    return np.radians(K((34.6,9),(35.2,30),(35.7,12),(37.0,85),(39.0,86),(40.2,5),(40.8,24),(41.4,9),(42.1,34),(42.9,13),(43.6,23))(t))
YAW=K((0,-5),(1.2,-12),(2.2,-4),(3.4,-8),(34.4,-8),(35.8,0),(37.1,70),(39.0,76),(40.4,2),(42,-9),(43.6,-5));PIT=K((0,4),(1.2,9),(2.2,4),(3.4,6),(34.4,6),(37.1,-6),(39,-4),(41,8),(43.6,4));INP=K((0,-11),(1.2,-16),(2.2,-11),(3.4,-13),(34.4,-13),(37.1,-6),(39,-3),(41,-15),(43.6,-11))
PX=K((0,1.5),(1.5,4),(3,3),(34.5,2),(35.8,0),(37.1,27),(39,30),(40.4,-2),(43.6,1.5));PY=K((0,9),(1.6,4),(3,7),(34.5,7),(37.1,3),(39,1),(41,6),(43.6,9))
WRt=K((29,19),(33.6,19),(34.6,11),(35.5,1.5),(35.7,0.));
def frames(t):
    Rb=(Ro.from_euler('z',INP(t),degrees=True)*Ro.from_euler('x',PIT(t),degrees=True)*Ro.from_euler('y',YAW(t),degrees=True)).as_matrix();Pb=np.array([PX(t),PY(t),0.]);G=[]
    p=flap(t);T0=np.array([23.,-10.5,0])
    for w,(s,hind) in enumerate(((1,0),(-1,0),(1,1),(-1,1))):
        q=p*(.93 if hind else 1.)-(.02 if hind else 0);M=np.array([[s*np.cos(q),0,-np.sin(q)],[0,1,0],[-s*np.sin(q),0,-np.cos(q)]]);h=np.array([s*1.3,0.,-.3 if hind else -.9])
        R=M@Rb.T;c=Pb+Rb@h;G.append((R,c+R.T@T0)) # local = R (P - c')
    G.append((Rb.T,Pb));return G,Rb,Pb
def camera(t,G):
    R,ct=G[0];eu,ev,ew=R;ct=ct+ew*0.020876;k=lock(t);b=-(.9063*eu-.4226*ev);fw=-ew;a=np.cross(b,fw)
    # small tilt / roll life in the locked view
    ti=K((3,.30),(6,.62),(8,.50),(9.6,.22),(11.4,.42),(13.4,.05),(14.2,0),(29.4,0),(30.6,.25),(32,.30))(t);ro=K((3,-.5),(6,-.22),(8.4,.12),(11,-.06),(13.4,0),(29.4,0),(31,.2),(32.2,.35))(t)
    Mx=np.stack([a,b,fw]);Q=(Ro.from_euler('z',ro)*Ro.from_euler('x',ti)).as_matrix();Mx=Q@Mx
    q0=Ro.from_matrix(np.eye(3));q1=Ro.from_matrix(Mx);C=(q0*Ro.from_rotvec(k*(q0.inv()*q1).as_rotvec())).as_matrix()
    D=dist(t);wide=np.array([0.,2.,0.]);an=ct*k+wide*(1-k) if k<1 else ct;return an-D*C[2],C,D
def hairset():
    r=np.random.RandomState(4);L=[]
    for i in range(1500): # thorax / head fur
        th=r.uniform(0,2*np.pi);y=r.uniform(-6.2,5.2);q=np.sqrt(max(.05,1-((y+.5)/5.9)**2));p=np.array([3.1*q*np.cos(th),y,2.9*q*np.sin(th)]);n=np.array([np.cos(th),.25*y/5,np.sin(th)]);d=n*.55+np.array([0,.8,0])+r.normal(0,.22,3);d/=np.linalg.norm(d);l=r.uniform(1.,2.5);u=np.linspace(0,1,5)[:,None];g=r.rand()
        L.append((p+d*l*u+np.array([0,.35*l,0])*u*u-n*.1,.050*(1-u[:,0]*.85),np.array([.045,.048,.055])*(.35+2.2*g*g),.85))
    for i in range(500):
        s=r.choice([-1,1]);y=r.uniform(-1,14);p=np.array([s*r.uniform(1.2,2.),y,r.uniform(-1.2,.6)]);d=np.array([s*r.uniform(.6,1.4),r.uniform(.3,1.1),-r.uniform(0,.5)]);d/=np.linalg.norm(d);l=r.uniform(1.5,4);u=np.linspace(0,1,5)[:,None];L.append((p+d*l*u+np.array([0,.3*l,0])*u*u,.045*(1-u[:,0]*.85),np.array([.05,.06,.075])*r.uniform(.4,1.8),.75))
    for s in (-1,1):
        u=np.linspace(0,1,30);P=np.stack([s*(.6+9.5*u**1.15),-9.-19*u,-1.2-4*u+3*u*u],1);L.append((P,.13+.0*u+.26*ss(.86,.97,u)*(1-ss(.985,1.03,u)),np.array([.022,.017,.015]),1.))
    return L
HS=hairset()
def params(t):
    return [t,WRt(t) if t>20 else 0.,1. if t>20 else 0.,.0016,24.,1.35 if 1 else 1]
def wingframe(t,q=1):
    G,Rb,Pb=frames(t);P,C,D=camera(t,G);w,h=W//q,H//q;f=F0/q;g=[*P,*C[0],*C[1],*C[2]]
    for R,c in G:g+=[*(R@(P-c)),*R.ravel()]
    k=lock(t);l1=np.array([-.46,-.52,-.72]);g+=[*l1,5.2,4.8,4.2,.5,.25,-.83,1.3,1.6,2.0,*params(t)]
    im=np.zeros((h,w,3),f4);z=np.zeros((h,w),f4);E.setx(3 if q==1 else 1);E.frame(im,z,w,h,f,np.array(g,f4))
    if D>14:
        HP=[];N=[];Cc=[]
        for p,r_,col,a in HS:
            X=(p@Rb.T+Pb-P)@C.T;zz=np.maximum(X[:,2],.05);HP.append(np.stack([w/2+X[:,0]/zz*f,h/2+X[:,1]/zz*f,np.maximum(r_/zz*f,.12),X[:,2]],1));N.append(len(p));Cc.append((*col,a))
        E.hairs(im,z,w,h,np.ascontiguousarray(np.concatenate(HP),f4),np.array(N,np.int32),np.ascontiguousarray(np.array(Cc,f4)),len(N))
    return np.ascontiguousarray(np.nan_to_num(im,nan=0.,posinf=30)),z,D
def wingfinal(t,q=1):
    im,z,D=wingframe(t,q);k=float(np.interp(np.log(D),np.log([.02,.1,.5,2,10,60,120,180]),[0,5,9,10,10,26,44,60]))
    if D<20:fo=float(np.median(z[z.shape[0]*2//5:z.shape[0]*3//5,z.shape[1]*2//5:z.shape[1]*3//5]))
    else:fo=D
    zz=np.where((z<D*1.0+13)&(D>60),fo,z) if D>60 else z
    return dof(im,np.ascontiguousarray(zz,f4),fo,k,16),.35
def sheet(L,m):
    L=[cv2.resize(l,(432,768),interpolation=cv2.INTER_AREA) for l in L]
    while len(L)%m:L.append(L[0]*0)
    cv2.imwrite(os.environ.get('P','p.jpg'),np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
if __name__=='__main__':
    q=int(sys.argv[2]);loadtex();L=[]
    for x in sys.argv[1].split(','):
        t0=time.time();im,k=wingfinal(float(x),q);print(x,round(dist(float(x)),3),round(time.time()-t0,1),flush=True);L.append(grade(film(bloom(im,k).astype(f4)))[...,::-1])
        if q==1:cv2.imwrite(f's_{x}.jpg',L[-1],[1,93])
    sheet(L,int(sys.argv[3]))
