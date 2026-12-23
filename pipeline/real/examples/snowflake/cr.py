import numpy as np,ctypes,cv2,os
from tm import load,film
cv2.setNumThreads(1)
W,H=1080,1920;F0=1488.
fl=np.ctypeslib.ndpointer(np.float32);d8=np.ctypeslib.ndpointer(np.float64);cf=ctypes.c_float;ci=ctypes.c_int
S=ctypes.CDLL('./snow.so')
S.flake.argtypes=[d8,fl,cf,cf,ci,ci,cf,cf,cf,fl,ci,ci,cf,fl,ci,cf,ci,cf,fl,cf,ci,ci,fl]
S.lset.argtypes=[fl,ci,cf,cf,cf,fl,ci,cf];S.lat.argtypes=[d8,fl,fl,fl,ci,ci,cf,cf,fl,ci,cf,cf,ci,ci,fl]
def disc(r):
    n=int(np.ceil(r))+1;y,x=np.mgrid[-n:n+1,-n:n+1];d=np.hypot(x,y);k=np.clip(r+.5-d,0,1)*(1+.35*np.clip(d/r,0,1)**3);return (k/k.sum()).astype(np.float32)
BG,_=load('keys/V_sharp100.exr' if os.path.exists('keys/V_sharp100.exr') else 'keys/V_sharp50.exr')
if BG.shape[0]!=H:BG=cv2.resize(BG,(W,H),interpolation=cv2.INTER_CUBIC)
BG=np.clip(BG,0,30)
if os.path.exists('keys/V_wide100.exr'):
    WD,_=load('keys/V_wide100.exr');WD=np.clip(WD,0,30);EF=WD.shape[0]/2/np.tan(np.radians(57))
else:
    WD=cv2.resize(BG,(540,960));EF=744.
WD=np.ascontiguousarray(cv2.GaussianBlur(cv2.filter2D(WD,-1,disc(11)),(0,0),1.5).astype(np.float32))
S.gang.argtypes=[cf]
def nv(v):v=np.array(v,float);return v/np.linalg.norm(v)
# direction(cam: right,up,fwd), sharpness, rgb
LB=[(nv((-.62,.55,.62)),26,(3.0,3.7,5.0)),(nv((-.30,.80,.55)),40,(1.3,1.9,3.2)),(nv((.62,-.30,.75)),34,(5.2,2.5,.85)),(nv((.55,.62,.55)),60,(2.4,2.1,2.7)),(nv((-.60,-.45,.70)),70,(3.2,1.3,.45)),
    (nv((-.45,.70,-.55)),30,(2.6,3.2,4.2)),(nv((.5,.3,-.8)),120,(5,4.6,4.2))]
LOB=np.array([[*a,b,*c] for a,b,c in LB],np.float32)
def rot(tx,ty,roll):
    # tilt: normal toward camera is (0,0,-1)
    cr,sr=np.cos(roll),np.sin(roll);e1=np.array([cr,sr,0.]);e2=np.array([-sr,cr,0.]);cx,sx=np.cos(tx),np.sin(tx);cy,sy=np.cos(ty),np.sin(ty)
    X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);M=np.stack([e1,e2,[0,0,-1.]])@(Y@X).T;return M
# h uses n = e1 x e2 orientation agnostic (heightfield toward camera)
def flake(D,M,R=340.,A=1500.,tgt=(0,0),f=F0,ox=0,oy=0,gain=1.,aa=1,grs=1.5,gz=2.,frost=.10,w=W,h=H,y=None,lob=1.):
    C=np.array([0,0,D],float)-tgt[0]*M[0]-tgt[1]*M[1];gc=-M[2]*gz;out=np.empty((h,w,4),np.float32);L=LOB.copy();L[:,4:]*=lob
    S.flake(C,np.ascontiguousarray(M,np.float32),R,A,w,h,f,ox,oy,WD,WD.shape[1],WD.shape[0],EF,L,len(L),gain,aa,grs,np.ascontiguousarray(gc,np.float32),frost,0,h,out);return out
_bc={}
def bg(r):
    r=round(r*2)/2
    if r<.75:return BG
    if r not in _bc:
        if len(_bc)>2:_bc.clear()
        if r>10:b=cv2.resize(BG,(W//2,H//2),interpolation=cv2.INTER_AREA);b=cv2.filter2D(b,-1,disc(r/2),borderType=cv2.BORDER_REPLICATE);b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)
        else:b=cv2.filter2D(BG,-1,disc(r),borderType=cv2.BORDER_REPLICATE)
        _bc[r]=b
    return _bc[r]
def grade(c,sat=1.12):
    b=cv2.GaussianBlur(cv2.resize(np.minimum(np.maximum(c-.8,0),4),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),12);c=c+cv2.resize(b,(W,H))*.28
    return film(np.maximum(c,0).astype(np.float32),sat)
