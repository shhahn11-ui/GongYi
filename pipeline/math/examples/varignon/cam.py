import numpy as np,ctypes
from tm import film
f4=np.float32;fl=np.ctypeslib.ndpointer(f4,flags='C');ci=ctypes.c_int
C=ctypes.CDLL('./q.so');C.setobj.argtypes=[fl,ci,fl,ci,fl,ci];C.frame.argtypes=[fl,ci,ci,fl]
W,H,FPS=1080,1920,30
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
WHT=(.80,.77,.70);BRS=(.95,.66,.25);MINT=(.05,.66,.50);COR=(.90,.15,.11);WOOD=(.72,.45,.22);AMB=(1.,.62,.16)
class Cam:
    def __init__(s,tgt,D,yaw,pit,f=5.):
        cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);t=np.array(tgt,float);s.p=t+D*np.array([sy*cp,sp,cy*cp]);s.fw=(t-s.p)/D;s.r=np.array([cy,0,-sy]);s.u=np.cross(s.r,s.fw);s.f=f*W/2
    def pr(s,p):
        q=np.asarray(p,float)-s.p;k=q@s.fw;return W/2+s.f*(q@s.r)/k,H/2-s.f*(q@s.u)/k
class Sc:
    """물체 모음: 실·구슬·못·유리판·천막"""
    def __init__(s,cam,night=0):s.c=[];s.p=[];s.t=np.zeros(13,f4);s.cam=cam;s.n=night
    def cap(s,a,b,r,mat,col,seed=0):s.c.append([*a,*b,r,mat,*col,seed])
    def ball(s,a,r,mat,col):s.cap(a,a,r,mat,col)
    def pin(s,p,r=.075):
        s.cap((p[0],0,p[2]),(p[0],p[1]+.10,p[2]),.030,1,BRS);s.ball((p[0],p[1]+.13,p[2]),r,2,WHT)
    def plate(s,P,col,k):
        if k>0:a=[len(P),*col,k,*np.ravel(P)];s.p.append(a+[0]*(17-len(a)))
    def draw(s,q=1):
        c=np.ascontiguousarray(np.array(s.c or np.zeros((1,12)),f4));p=np.ascontiguousarray(np.array(s.p or np.zeros((1,17)),f4));C.setobj(c,len(s.c),p,len(s.p),s.t,s.n);w,h=W//q,H//q;o=np.zeros((h,w,3),f4);k=s.cam;C.frame(o,w,h,np.array([*k.p,*k.r,*k.u,*k.fw,k.f/q],f4));return o
