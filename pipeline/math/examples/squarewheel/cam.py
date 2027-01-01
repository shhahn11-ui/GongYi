import numpy as np,ctypes
from tm import film
f4=np.float32;fl=np.ctypeslib.ndpointer(f4,flags='C');il=np.ctypeslib.ndpointer(np.int32,flags='C');ci=ctypes.c_int
C=ctypes.CDLL('./w.so');C.frame.argtypes=[fl,ci,ci,fl,fl,fl,fl,ci,il,il,ci,fl,fl,fl]
W,H,FPS=1080,1920,30;PI=np.pi
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
COR=(.86,.075,.055);SKY=(.025,.27,.72);CRM=(.86,.74,.52);GOLD=(.95,.52,.05);STEEL=(.72,.75,.78);BLK=(.03,.03,.035)
MAT=[.60,.30,.31, .62,.34,.34, .50,.19,.30, .012, .85, 0, 16,48]  # 바닥색, 벽 아래/위 색, 빛 퍼짐, 해 z, 바닥 밀림, 벽으로 섞이는 거리
NAVY=(.030,.045,.16);YL=(.93,.56,.035);TIRE=(.035,.035,.04);RED=(.72,.045,.05);WHT=(.86,.84,.78);BIR=(.76,.56,.34);BI2=(.50,.31,.15);TEAL=(.02,.36,.36);PUR=(.30,.10,.50)
xm_=lambda n:np.arcsinh(np.tan(PI/n))
def pose(x,n=4,a=1.):
    """언덕 꼭대기에서 잰 축의 위치 x → (회전각, 꼭대기에서 잰 위치 u, 굴러간 길이 s)"""
    m=xm_(n)*a;k=np.round(x/(2*m));u=(x-2*k*m)/a;return -2*PI/n*k-np.arctan(np.sinh(u)),u*a,np.sinh(u)*a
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

def _wheel(s,c,n,a,rot,z=0,w=.13,col=YL,tire=.075,spoke=True):
    """안쪽 반지름 a인 정n각형 바퀴(바깥 둘레=타이어 바깥면)"""
    c=np.asarray(c,float)+[0,0,z];an=-PI/2+rot+PI/n+2*PI*np.arange(n+1)/n;e=np.c_[np.cos(an),np.sin(an),0*an]/np.cos(PI/n)
    mt=s.material(2,TIRE);mr=s.material(2,col);ms=s.material(1,STEEL);h=np.array([0,0,1.])
    def ring(r0,r1,w0,o):
        for i in range(n):
            p,q=e[i],e[i+1];nn=nz((p+q)/2)
            for sg in (1,-1):s.grid(np.stack([np.stack([c+p*r0+h*w0*sg,c+q*r0+h*w0*sg]),np.stack([c+p*r1+h*w0*sg,c+q*r1+h*w0*sg])]),np.broadcast_to(h*sg,(2,2,3)),o)
            for r,sg in ((r0,1),(r1,-1)):s.grid(np.stack([np.stack([c+p*r+h*w0,c+q*r+h*w0]),np.stack([c+p*r-h*w0,c+q*r-h*w0])]),np.broadcast_to(nn*sg,(2,2,3)),o)
    ring(a,a-tire,w,mt);ring(a-tire,a-tire-.14*a,w*.8,mr)
    if spoke:
        for k in range(n):
            b=-PI/2+rot+2*PI*k/n
            for d in (-.0,):s.tube([c,c+np.array([np.cos(b),np.sin(b),0])*(a-tire-.1*a)],.028,ms,10)
    s.lathe(c,h,[(-w*1.25,0),(-w*1.25,.10*a),(w*1.25,.10*a),(w*1.3,.06*a),(w*1.3,0)],ms,32)
def _road(s,x0,x1,X,Yc,n=4,a=1.,z0=-.9,z1=.9,flat=None,K=36):
    """축 높이 Yc인 바퀴가 구르는 길. X=꼭대기 하나가 화면 x=-X에 오도록 밀림. flat이면 그 높이의 평평한 길"""
    o=s.material(2,NAVY);wd=s.material(3,BIR,BI2);m=xm_(n)*a
    if flat is None:
        seg=[]
        for k in range(int(np.floor((x0+X+m)/(2*m))),int(np.floor((x1+X+m)/(2*m)))+1):
            u=np.linspace(max(-m,x0+X-2*k*m),min(m,x1+X-2*k*m),K)
            if u[-1]-u[0]>1e-3:seg.append((u+2*k*m-X,Yc-a*np.cosh(u/a),nz(np.c_[np.sinh(u/a),1+0*u,0*u])))
    else:u=np.linspace(x0,x1,60);seg=[(u,0*u+flat,np.c_[0*u,1+0*u,0*u])]
    Z=np.array([0,0,1.]);B=(0,0,0)
    for x,y,nn in seg:
        L=lambda yy,z:np.c_[x,yy,0*x+z]
        s.grid(np.stack([L(y,z0),L(y,z1)]),np.stack([nn,nn]),o)
        y2=np.maximum(y-.10,.0);s.grid(np.stack([L(y,z1),L(y2,z1)]),np.broadcast_to(Z,(2,len(x),3)),o)
        q=np.linspace(0,1,6)[:,None];P=np.stack([L(y2*(1-k),z1) for k in q[:,0]]);A=np.zeros((*P.shape[:2],4));A[...,0]=P[...,0]+X;A[...,1]=P[...,1]
        nv=s.nv;s.grid(P,np.broadcast_to(Z,P.shape),wd);s.A[-1]=A.reshape(-1,4)
        s.grid(np.stack([L(y,z0),L(0*y,z0)]),np.broadcast_to(-Z,(2,len(x),3)),wd)
    for xx,sg,i in ((x0,-1,0),(x1,1,-1)):
        yy=(seg[0] if i==0 else seg[-1])[1][i];P=np.array([[[xx,yy,z0],[xx,yy,z1]],[[xx,0,z0],[xx,0,z1]]]);s.grid(P,np.broadcast_to([sg,0,0],(2,2,3)),wd)
def _ell(s,p,r,o,k=24,egg=0):
    a=np.linspace(0,PI,k)[:,None];b=np.linspace(0,2*PI,2*k)[None];D=np.stack([np.sin(a)*np.cos(b),np.cos(a)+0*b,np.sin(a)*np.sin(b)],-1);r=np.asarray(r,float);q=D*r
    q=q*np.stack([1-egg*D[...,1],1+0*D[...,1],1-egg*D[...,1]],-1);s.grid(np.asarray(p)+q,nz(D/r),o)
Sc.wheel=_wheel;Sc.road=_road;Sc.ell=_ell
S=Sc
