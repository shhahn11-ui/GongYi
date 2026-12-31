import numpy as np,ctypes,skia
from tm import film
f4=np.float32;fl=np.ctypeslib.ndpointer(f4,flags='C');ci=ctypes.c_int
C=ctypes.CDLL('./i.so');C.setobj.argtypes=[fl,ci,fl,ci,fl,ci,fl,ci,ctypes.c_float,fl];C.frame.argtypes=[fl,ci,ci,fl]
W,H,FPS=1080,1920,30;TX=1600;TS=2.2
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
RED=(.86,.045,.035);YLW=(.98,.60,.02);PUR=(.36,.07,.72);WHT=(.86,.84,.78);OAK=(.56,.36,.19)
LIN=(np.linspace(0,1,256)**2.2).astype(f4)
DAY=[-.55,.95,-.35,2.75,2.45,2.0,.42,.52,.70];DUSK=[-.75,.42,-.55,2.9,1.55,.72,.40,.38,.56];ROOM=[-.60,.95,-.42,2.35,2.08,1.70,.36,.42,.54]
class Cam:
    def __init__(s,tgt,D,yaw,pit,f=5.):
        cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);t=np.array(tgt,float);s.p=t+D*np.array([sy*cp,sp,cy*cp]);s.fw=(t-s.p)/D;s.r=np.array([cy,0,-sy]);s.u=np.cross(s.r,s.fw);s.f=f*W/2
    def pr(s,p):
        q=np.asarray(p,float)-s.p;k=q@s.fw;return W/2+s.f*(q@s.r)/k,H/2-s.f*(q@s.u)/k
class Sc:
    """box/gable/prism 볼록 물체, ball 공·덤불·흙, paint/fill 땅에 그리는 그림(색은 sRGB)"""
    def __init__(s,cam,tri,t=0,mode=0,lt=DAY,dusk=0):s.c=[];s.b=[];s.cam=cam;s.tri=np.asarray(tri,float);s.m=mode;s.lt=[*lt,t,dusk];s.tx=[]
    def cx(s,N,d,mat,col,c,R):
        r=[len(N),mat,*col,*c,R]
        for n,k in zip(N,d):r+=[*n,k]
        s.c.append(r+[0]*(41-len(r)))
    def box(s,c,h,yaw,mat,col):
        c=np.asarray(c,float);u=np.array([np.cos(yaw),0,-np.sin(yaw)]);w=np.array([np.sin(yaw),0,np.cos(yaw)]);N=[];d=[]
        for a,e in ((u,h[0]),(np.array([0,1.,0]),h[1]),(w,h[2])):
            for g in (1,-1):N.append(a*g);d.append(a@c*g+e)
        s.cx(N,d,mat,col,c,np.linalg.norm(h))
    def gable(s,c,h,rise,yaw,mat,col):
        """지붕: 밑면 중심 c, 반폭 h=(x,z)"""
        c=np.asarray(c,float);u=np.array([np.cos(yaw),0,-np.sin(yaw)]);w=np.array([np.sin(yaw),0,np.cos(yaw)]);y=np.array([0,1.,0]);l=np.hypot(rise,h[1]);N=[u,-u,-y];d=[u@c+h[0],-u@c+h[0],-c[1]]
        for g in (1,-1):n=(w*g*rise+y*h[1])/l;N.append(n);d.append(n@(c+w*g*h[1]))
        s.cx(N,d,mat,col,c+y*rise*.4,np.hypot(np.hypot(*h),rise))
    def prism(s,P,y0,y1,mat,col):
        P=np.asarray(P,float);g=P.mean(0);N=[(0,1,0),(0,-1,0)];d=[y1,-y0]
        for i in range(len(P)):
            e=P[(i+1)%len(P)]-P[i];n=np.array([e[1],-e[0]])/np.hypot(*e)
            if n@(P[i]-g)<0:n=-n
            N.append((n[0],0,n[1]));d.append(n@P[i])
        s.cx(N,d,mat,col,(g[0],(y0+y1)/2,g[1]),max(np.hypot(*(p-g)) for p in P)+y1-y0)
    def ball(s,a,r,mat,col):s.b.append([*a,r,mat,*col])
    def fill(s,P,c,a):
        if a>0:s.tx.append((np.asarray(P),c,0,a))
    def paint(s,P,c,w,a=1):
        if a>0:s.tx.append((np.asarray(P),c,w,a))
    def tex(s):
        if not s.tx:return np.zeros((4,4,4),f4),4
        A=np.zeros((TX,TX,4),np.uint8);sf=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);cv=sf.getCanvas()
        for P,c,w,a in s.tx:
            X=(P/TS*.5+.5)*TX;q=skia.Path();q.moveTo(*map(float,X[0]));[q.lineTo(*map(float,p)) for p in X[1:]]
            p=skia.Paint(AntiAlias=True,Color=skia.Color(*c,int(255*a)))
            if w:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w/TS*.5*TX);p.setStrokeCap(skia.Paint.kRound_Cap)
            else:q.close()
            cv.drawPath(q,p)
        sf.flushAndSubmit();del sf;return LIN[A]*np.array([1,1,1,0],f4)+np.array([0,0,0,1],f4)*(A.astype(f4)/255),TX
    def draw(s,q=1):
        ar=lambda l,n:np.ascontiguousarray(np.array(l or np.zeros((1,n)),f4));t,tx=s.tex();t=np.ascontiguousarray(t.astype(f4));K=(ar(s.c,41),ar(s.b,8),np.ascontiguousarray(s.tri.ravel().astype(f4)),np.array(s.lt,f4))
        assert len(s.c)<=64 and len(s.b)<=128
        C.setobj(K[0],len(s.c),K[1],len(s.b),K[2],s.m,t,tx,TS,K[3]);w,h=W//q,H//q;o=np.zeros((h,w,3),f4);k=s.cam;C.frame(o,w,h,np.array([*k.p,*k.r,*k.u,*k.fw,k.f/q],f4));return o
