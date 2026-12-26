import numpy as np,ctypes
from tm import film
f4=np.float32;fl=np.ctypeslib.ndpointer(f4,flags='C');ci=ctypes.c_int
C=ctypes.CDLL('./r.so');C.setobj.argtypes=[fl,ci];C.frame.argtypes=[fl,ci,ci,fl,ci]
W,H,FPS=1080,1920,30
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
RED=(.70,.085,.050);CRM=(.78,.66,.46);MUS=(.82,.42,.055);TEA=(.035,.36,.36);OAK=(.62,.41,.22);WHT=(.80,.77,.70);SIL=(.86,.86,.84);BRS=(.90,.62,.26)
def verts(n,d=1.):
    R=d/(2*np.cos(np.pi/(2*n)));a=np.pi/2+2*np.pi*np.arange(n)/n;return R*np.c_[np.cos(a),np.sin(a)]
def rot(P,f):c,s=np.cos(f),np.sin(f);return np.c_[P[:,0]*c-P[:,1]*s,P[:,0]*s+P[:,1]*c]
def supp(n,f,u,d=1.):
    """방향 u(각도)로 가장 먼 점까지 거리. n=0 원, 4 정사각형, 홀수 뢸로"""
    if n==0:return d/2
    if n==4:return d/2*(abs(np.cos(u-f))+abs(np.sin(u-f)))
    e=np.array([np.cos(u),np.sin(u)]);V=rot(verts(n,d),f);p=V@e
    k=int(np.argmin(p));Q=V[k]+e*d # 반대쪽 꼭짓점 중심의 호 위 후보
    ok=(np.linalg.norm(Q-V,axis=1)<=d+1e-7).all();return float(max(p.max(),Q@e if ok else -9))
hgt=lambda n,f:supp(n,f,-np.pi/2)
_tab={}
def adv(n,f0,th):
    """시계방향으로 th만큼 미끄러짐 없이 구를 때 중심의 이동거리 = ∫ 중심높이 dθ"""
    if n==0:return th/2
    k=(n,round(f0,4))
    if k not in _tab:
        a=np.linspace(0,12,2401);h=np.array([hgt(n,f0-x) for x in a]);_tab[k]=(a,np.r_[0,np.cumsum((h[1:]+h[:-1])/2*a[1])])
    return float(np.interp(th,*_tab[k]))
def width(n,f0,th):
    return supp(n,f0-th,np.pi/2)+hgt(n,f0-th)
def badv(n,f0,th):
    """위에 얹은 판의 이동거리 = ∫ 폭 dθ"""
    if n!=4:return th
    a=np.linspace(0,th,200);return float(np.trapezoid([width(4,f0,x) for x in a],a))
def ob(ty,mat,x,y,z,f=0,a=0,b=0,h=0,r=.02,col=RED,n=0,seed=0):return [ty,mat,n,x,y,z,f,a,b,h,r,*col,seed,0]
def roller(n,x,f,h,col,seed=0,y=None,z=0,d=1.):
    y=hgt(n,f) if y is None else y
    if n==0:return ob(2,0,x,y,z,f,a=d/2,h=h,r=.025,col=col,seed=seed)
    if n==4:return ob(1,0,x,y,z,f,a=d/2,b=d/2,h=h,r=.012,col=col,seed=seed)
    return ob(0,0,x,y,z,f,a=d,h=h,r=.025,col=col,n=n,seed=seed)
class Cam:
    def __init__(s,tgt,D,yaw,pit,f=2.6):
        cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);t=np.array(tgt,float);s.p=t+D*np.array([sy*cp,sp,cy*cp]);s.fw=(t-s.p)/D;s.r=np.array([cy,0,-sy]);s.u=np.cross(s.r,s.fw);s.f=f*W/2
    def pr(s,x,y,z):
        q=np.array([x,y,z])-s.p;k=q@s.fw;return W/2+s.f*(q@s.r)/k,H/2-s.f*(q@s.u)/k
    def draw(s,O,table=1,q=1):
        A=np.array(O,f4);C.setobj(np.ascontiguousarray(A),len(O));w,h=W//q,H//q;o=np.zeros((h,w,3),f4);C.frame(o,w,h,np.array([*s.p,*s.r,*s.u,*s.fw,s.f/q],f4),table);return o
