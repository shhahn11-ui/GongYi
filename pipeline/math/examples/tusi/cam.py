import numpy as np,ctypes,skia
from tm import film
f4=np.float32;fl=np.ctypeslib.ndpointer(f4,flags='C');ci=ctypes.c_int
C=ctypes.CDLL('./t.so');C.setobj.argtypes=[fl,ci,fl,ci,fl,ci,fl,fl,ci,ctypes.c_float];C.frame.argtypes=[fl,ci,ci,fl]
W,H,FPS=1080,1920,30;TX=1600;TS=2.0
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
BRS=(.95,.64,.24);RED=(.88,.05,.035);TEAL=(.03,.42,.46);IVO=(.86,.82,.74);NAVY=(.05,.10,.26);STEEL=(.62,.66,.70)
LIN=(np.linspace(0,1,256)**2.2).astype(f4)
P2=lambda r,a:np.array([r*np.cos(a),0,-r*np.sin(a)]) # 위에서 볼 때 반시계 각 → 바닥 좌표
class Cam:
    def __init__(s,tgt,D,yaw,pit,f=5.):
        cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);t=np.array(tgt,float);s.p=t+D*np.array([sy*cp,sp,cy*cp]);s.fw=(t-s.p)/D;s.r=np.array([cy,0,-sy]);s.u=np.cross(s.r,s.fw);s.f=f*W/2
    def pr(s,p):
        q=np.asarray(p,float)-s.p;k=q@s.fw;return W/2+s.f*(q@s.r)/k,H/2-s.f*(q@s.u)/k
class Sc:
    """fl 납작한 물체, c 막대·구슬, g 파인 홈, tx 바닥에 그린 선(색은 sRGB)"""
    def __init__(s,cam):s.f=[];s.c=[];s.g=[];s.gl=[0]*8;s.cam=cam;s.tx=[]
    def ring(s,x,z,r0,r1,y0,y1,col,mat=2,rot=0,n=0,ty=0):s.f.append([ty,mat,n,x,z,rot,r0,r1,y0,y1,*col])
    def cap(s,a,b,r,mat,col):s.c.append([*a,*b,r,mat,*col])
    def ball(s,a,r,mat,col):s.cap(a,a,r,mat,col)
    def groove(s,ang,L,w=.075):s.g.append([np.cos(ang),-np.sin(ang),L,w])
    def glass(s,x,z,r,y,k,col):s.gl=[x,z,r,y,k,*col]
    def paint(s,P,c,w,a=1):
        if a>0 and len(P)>1:s.tx.append((np.asarray(P),c,w,a))
    def tex(s):
        if not s.tx:return np.zeros((4,4,4),f4),4
        A=np.zeros((TX,TX,4),np.uint8);sf=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);cv=sf.getCanvas()
        for P,c,w,a in s.tx:
            X=(P[:,[0,2]]/TS*.5+.5)*TX;q=skia.Path();q.moveTo(*map(float,X[0]));[q.lineTo(*map(float,p)) for p in X[1:]]
            cv.drawPath(q,skia.Paint(AntiAlias=True,Color=skia.Color(*c,int(255*a)),Style=skia.Paint.kStroke_Style,StrokeWidth=w/TS*.5*TX,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join))
        sf.flushAndSubmit();del sf;return LIN[A]*np.array([1,1,1,0],f4)+np.array([0,0,0,1],f4)*(A.astype(f4)/255),TX
    def draw(s,q=1):
        ar=lambda l,n:np.ascontiguousarray(np.array(l or np.zeros((1,n)),f4));t,tx=s.tex();t=np.ascontiguousarray(t.astype(f4));K=(ar(s.f,13),ar(s.c,11),ar(s.g,4),ar(s.gl,8))
        C.setobj(K[0],len(s.f),K[1],len(s.c),K[2],len(s.g),K[3],t,tx,TS);w,h=W//q,H//q;o=np.zeros((h,w,3),f4);k=s.cam;C.frame(o,w,h,np.array([*k.p,*k.r,*k.u,*k.fw,k.f/q],f4));return o
