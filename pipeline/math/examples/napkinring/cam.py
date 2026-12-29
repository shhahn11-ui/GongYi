import numpy as np,ctypes,skia
from tm import film
f4=np.float32;fl=np.ctypeslib.ndpointer(f4,flags='C');ci=ctypes.c_int
C=ctypes.CDLL('./g.so');C.setobj.argtypes=[fl,ci,fl,ci,ci];C.frame.argtypes=[fl,ci,ci,fl]
W,H,FPS=1080,1920,30;EA=np.ascontiguousarray(np.load('earth.npy'))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
MAN,EAR,WOOD,BRA,CLO,MAT=range(6);BRS=(.90,.62,.25)
class Cam:
    def __init__(s,tgt,D,yaw,pit,f=5.):
        cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);t=np.array(tgt,float);s.p=t+D*np.array([sy*cp,sp,cy*cp]);s.fw=(t-s.p)/D;s.r=np.array([cy,0,-sy]);s.u=np.cross(s.r,s.fw);s.f=f*W/2
    def pr(s,p):
        q=np.asarray(p,float)-s.p;k=q@s.fw;return W/2+s.f*(q@s.r)/k,H/2-s.f*(q@s.u)/k
class Sc:
    def __init__(s,cam):s.o=[];s.cam=cam
    def orb(s,c,R,a=0,mat=0,spin=0,axis=(0,1,0),yc=99,zc=99,hi=0,core=0):
        """공(반지름 R)에서 반지름 a 구멍을 뺀 고리. core=1이면 빠져나온 속심. yc·zc: 가운데 기준 자르는 높이/앞면"""
        y=np.array(axis,float);y/=np.linalg.norm(y);x=np.cross(y,[0,0,1.]) if abs(y[2])<.9 else np.array([1.,0,0]);x/=np.linalg.norm(x);z=np.cross(x,y);x2=x*np.cos(spin)-z*np.sin(spin);z2=x*np.sin(spin)+z*np.cos(spin)
        s.o.append([0,mat,core,*c,*x2,*y,*z2,R,a,yc,zc,hi,0,0,0,0,0,0,0,0])
    def cyl(s,c,r,h,mat,col):s.o.append([1,mat,0,*c]+[0]*9+[r,h,0,0,0,*col]+[0]*5)
    def rod(s,p,q,r1,r2,mat,col):s.o.append([2,mat,0,*p,*q]+[0]*6+[r1,r2,0,0,0,*col]+[0]*5)
    def draw(s,q=1):
        a=np.ascontiguousarray(np.array(s.o,f4));C.setobj(a,len(s.o),EA,EA.shape[1],EA.shape[0]);w,h=W//q,H//q;o=np.zeros((h,w,3),f4);k=s.cam;C.frame(o,w,h,np.array([*k.p,*k.r,*k.u,*k.fw,k.f/q],f4));return o
