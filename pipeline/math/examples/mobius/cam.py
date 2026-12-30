import numpy as np,ctypes
from tm import film
f4=np.float32;fl=np.ctypeslib.ndpointer(f4,flags='C');il=np.ctypeslib.ndpointer(np.int32,flags='C');ci=ctypes.c_int
C=ctypes.CDLL('./m.so');C.frame.argtypes=[fl,ci,ci,fl,fl,fl,fl,ci,il,il,ci,fl,fl,fl]
W,H,FPS=1080,1920,30;PI=np.pi
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
COR=(.86,.075,.055);SKY=(.025,.27,.72);CRM=(.86,.74,.52);GOLD=(.95,.52,.05);STEEL=(.72,.75,.78);BLK=(.03,.03,.035)
MAT=[.010,.060,.066, .016,.085,.088, .22,.50,.48, .055, 0]
nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
class Cam:
    def __init__(s,tgt,D,yaw,pit,f=5.):
        cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);t=np.array(tgt,float);s.p=t+D*np.array([sy*cp,sp,cy*cp]);s.fw=(t-s.p)/D;s.r=np.array([cy,0,-sy]);s.u=np.cross(s.r,s.fw);s.f=f*W/2
    def pr(s,p):
        q=np.asarray(p,float)-s.p;k=q@s.fw;return W/2+s.f*(q@s.r)/k,H/2-s.f*(q@s.u)/k
# 고리 좌표(x,y 평면, 축 z) → 세계. LAY 눕힌 고리(θ=0이 카메라 쪽), UP 세운 고리(θ=0이 위)
LAY=np.array([[0,1,0],[0,0,1],[1,0,0]],float);UP=np.array([[0,0,1],[1,0,0],[0,-1,0]],float)
class Sc:
    def __init__(s,cam):s.cam=cam;s.P=[];s.N=[];s.A=[];s.T=[];s.O=[];s.m=[];s.nv=0;s.mat=list(MAT)
    def material(s,ty,a,b=(0,0,0),c=(0,0,0),mode=0,dash=0,paint=0,p0=0,seam=0,hw=.3,da=1):s.m.append([ty,*a,*b,*c,mode,dash,paint,p0,seam,hw,da]+[0]*7);return len(s.m)-1
    def mesh(s,P,N,T,o,A=None):
        s.P.append(P);s.N.append(N);s.A.append(np.zeros((len(P),4)) if A is None else A);s.T.append(np.asarray(T)+s.nv);s.O.append(np.full(len(T),o));s.nv+=len(P)
    def rib(s,c,d,m,t0,t1,o,M,off,th=.022,q=None):
        """종이 띠: c 가운데 선(n,3), d 반폭 벡터(n,3), m 재료 길이좌표, t0~t1 폭 좌표"""
        c=c@M.T+off;d=d@M.T;n=len(c);K=5;x=np.linspace(-1,1,K);S=c[:,None]+d[:,None]*x[None,:,None]
        du=np.gradient(S,axis=0);du[0]=S[1]-S[0];du[-1]=S[-1]-S[-2];nn=nz(np.cross(du,np.broadcast_to(d[:,None],du.shape)))
        t=t0+(t1-t0)*(x+1)/2;g=np.arange(n*K).reshape(n,K);a,b,e,f=g[:-1,:-1].ravel(),g[1:,:-1].ravel(),g[1:,1:].ravel(),g[:-1,1:].ravel();T=np.r_[np.c_[a,b,e],np.c_[a,e,f]]
        q=m if q is None else q
        for sg,F in ((1,0),(-1,1)):
            A=np.zeros((n,K,4));A[...,0]=m[:,None];A[...,1]=t;A[...,2]=q[:,None]+2*PI*F;s.mesh((S+sg*nn*th/2).reshape(-1,3),(sg*nn).reshape(-1,3),T,o,A.reshape(-1,4))
        for k,sg in ((0,-1),(K-1,1)):
            E=np.stack([S[:,k]+nn[:,k]*th/2,S[:,k]-nn[:,k]*th/2],1);A=np.zeros((n,2,4));A[...,0]=m[:,None];A[...,1]=t[k];A[...,2]=q[:,None];g2=np.arange(n*2).reshape(n,2);a,b,e,f=g2[:-1,0],g2[1:,0],g2[1:,1],g2[:-1,1]
            s.mesh(E.reshape(-1,3),np.repeat(sg*nz(d),2,0),np.r_[np.c_[a,b,e],np.c_[a,e,f]],o,A.reshape(-1,4))
    def tube(s,c,r,o,k=20,closed=False):
        c=np.asarray(c,float);t=np.gradient(c,axis=0)
        if closed:t[0]=t[-1]=c[1]-c[-2]
        t=nz(t);up=np.array([.13,.97,.2]);a=nz(np.cross(t,up));b=np.cross(t,a);w=np.linspace(0,2*PI,k+1);r=np.broadcast_to(r,len(c));N=a[:,None]*np.cos(w)[None,:,None]+b[:,None]*np.sin(w)[None,:,None];S.grid(s,c[:,None]+N*r[:,None,None],N,o)
    def grid(s,P,N,o):
        n,k=P.shape[:2];g=np.arange(n*k).reshape(n,k);a,b,e,f=g[:-1,:-1].ravel(),g[1:,:-1].ravel(),g[1:,1:].ravel(),g[:-1,1:].ravel();s.mesh(P.reshape(-1,3),N.reshape(-1,3),np.r_[np.c_[a,b,e],np.c_[a,e,f]],o)
    def ball(s,p,r,o,k=28):
        a=np.linspace(0,PI,k)[:,None];b=np.linspace(0,2*PI,2*k)[None];N=np.stack([np.sin(a)*np.cos(b),np.cos(a)+0*b,np.sin(a)*np.sin(b)],-1);s.grid(np.asarray(p)+N*r,N,o)
    def lathe(s,p,ax,prof,o,k=56):
        """prof [(축 위치, 반지름)] 회전체"""
        ax=nz(np.asarray(ax,float));a=nz(np.cross(ax,[.1,.2,.97] if abs(ax[2])<.9 else [0,1,0]));b=np.cross(ax,a);w=np.linspace(0,2*PI,k);R=a*np.cos(w)[:,None]+b*np.sin(w)[:,None]
        for (h0,r0),(h1,r1) in zip(prof[:-1],prof[1:]):
            u=np.array([h1-h0,r1-r0]);u=u/np.linalg.norm(u);N=R*u[0]-ax*u[1];P=np.stack([p+ax*h0+R*r0,p+ax*h1+R*r1]);s.grid(P,np.stack([N,N]),o)
    def plate(s,Q,o3,ex,ey,ez,th,o):
        """2차원 볼록하지 않아도 되는 띠 모양 판: Q=[(위쪽 점들),(아래쪽 점들)] 같은 개수"""
        U,D=[np.asarray(q,float) for q in Q];f=lambda q,h:o3+q[:,:1]*ex+q[:,1:]*ey+ez*h
        for h,sg in ((th/2,1),(-th/2,-1)):s.grid(np.stack([f(U,h),f(D,h)]),np.broadcast_to(sg*ez,(2,len(U),3)),o)
        L=np.vstack([U,D[::-1],U[:1]]);cen=L[:-1].mean(0)
        for a,b in zip(L[:-1],L[1:]):
            e=b-a;l=np.hypot(*e)
            if l<1e-6:continue
            nn=np.array([-e[1],e[0]])/l;n3=nn[0]*ex+nn[1]*ey;q=np.stack([a,b]);s.grid(np.stack([f(q,th/2),f(q,-th/2)]),np.broadcast_to(n3,(2,2,3)),o)
    def draw(s,q=1):
        P,N,A=[np.ascontiguousarray(np.vstack(x),f4) for x in (s.P,s.N,s.A)];T=np.ascontiguousarray(np.vstack(s.T),np.int32);O=np.ascontiguousarray(np.concatenate(s.O),np.int32);lo,hi=P.min(0),P.max(0);c=(lo+hi)/2;R=np.linalg.norm(P-c,axis=1).max()*1.02
        w,h=W//q,H//q;o=np.zeros((h,w,3),f4);k=s.cam;C.frame(o,w,h,np.array([*k.p,*k.r,*k.u,*k.fw,k.f/q],f4),P,N,A,len(P),T,O,len(T),np.ascontiguousarray(np.array(s.m,f4)),np.array(s.mat,f4),np.array([*c,R],f4));return o
S=Sc
