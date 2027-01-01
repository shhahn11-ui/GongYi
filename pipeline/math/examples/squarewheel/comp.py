import numpy as np,cv2,sys,os,subprocess,skia
from cam import *
DUR=46.5;CUT=[0,4.75,7.9,13.0,17.85,22.55,27.2,33.35,38.0,41.45,DUR+1];XF=.25;NF=int(round(DUR*FPS))
YEL=(255,214,64);WH=(255,255,255);RD_=(255,120,100);BL_=(130,215,255);GN=(150,255,180);ORG=(255,150,50)
XM=xm_(4);YC=1.85;WB=4*XM;UP_=np.array([0,1.,0]);Zx=np.array([0,0,1.]);R2=2**.5
def bike(s,y,rot,egg=True,x=0.,crank=0.,z=0.):
    """축 높이 y, 바퀴 회전 rot. 뒷바퀴 축 x-WB/2, 앞바퀴 축 x+WB/2"""
    r=np.array([x-WB/2,y,z]);f=r+[WB,0,0];P=lambda a,b,c=0.:r+np.array([a,b,c]);red=s.material(2,RED);dk=s.material(2,(.045,.04,.045));st=s.material(1,STEEL);eg=s.material(2,(.90,.80,.66))
    for c in (r,f):s.wheel(c,4,1.,rot)
    bb=P(1.52,-.12);sb=P(1.12,1.62);hd=P(2.74,1.72);hb=P(2.88,1.34);T=.062
    for a,b,w in ((bb,sb,T),(sb*.93+bb*.07,hd*.9+hb*.1,T),(bb,hb,T*1.15),(hd+(hd-hb)*.25,hb,T*1.3)):s.tube([a,b],w,red)
    for sg in (1,-1):
        q=np.array([0,0,.20*sg]);s.tube([r+q,bb+q*.6],.036,red,12);s.tube([r+q,sb*.9+bb*.1+q*.35],.032,red,12)
        u=np.linspace(0,1,10)[:,None];s.tube(hb*(1-u)+f*u+q*np.clip(u*6,0,1)+np.array([-.10,0,0])*np.sin(PI*u),.042,red,12);s.lathe(r+q*1.15,Zx*sg,[(-.02,0),(-.02,.07),(.05,.07),(.05,0)],st,20);s.lathe(f+q*1.15,Zx*sg,[(-.02,0),(-.02,.07),(.05,.07),(.05,0)],st,20)
        # 손잡이
        h=hd+(hd-hb)*.72;s.tube([h,h+[.10,.05,.20*sg],h+[.02,.10,.42*sg],h+[-.28,.08,.52*sg]],.036,st,12);s.tube([h+[-.10,.09,.47*sg],h+[-.42,.07,.53*sg]],.055,dk,14)
        # 페달
        a=crank+(PI if sg<0 else 0);e=bb+np.array([.34*np.cos(a),.34*np.sin(a),.24*sg]);s.tube([bb+[0,0,.20*sg],e],.032,st,10);s.plate((np.array([[-.13,.03],[.13,.03]]),np.array([[-.13,-.03],[.13,-.03]])),e+[0,0,.1*sg],np.array([1.,0,0]),UP_,Zx,.18,dk)
    s.tube([hd,hd+(hd-hb)*.72],.04,st,12);s.lathe(bb,Zx,[(.10,0),(.10,.25),(.135,.25),(.135,.17),(.12,.17),(.12,0)],st,40);s.lathe(bb,Zx,[(-.16,0),(-.16,.09),(.20,.09),(.20,0)],st,24)
    q=sb+(sb-bb)*.10;s.tube([sb,q],.04,st,12);s.ell(q+[-.06,.05,0],(.34,.085,.20),dk);s.ell(q+[.20,.05,0],(.26,.065,.085),dk)
    top=q+np.array([-.06,.135,0]);
    if egg:s.ell(top+[0,.20,0],(.158,.215,.158),eg,egg=.12)
    return top,f
def roll(X):return pose(X)[0]
def flat(X):
    """평평한 길 위의 정사각형: 모서리를 축으로 넘어간다. 축 높이(길 기준), 회전"""
    k=np.round(X/2);u=np.clip(X-2*k,-1,1);return np.sqrt(2-u*u),-PI/2*k-PI/4-np.arcsin(u/R2)
def floorx(s,X):s.mat[11]=X
V1=1.75
def s1(t):
    X=V1*t+.5;s=S(Cam((-.08,2.2,0),17.0-.2*t,-.50+.035*t,.20));floorx(s,X);s.road(-7.5,7.5,X-WB/2,YC,z0=-.62,z1=.62);bike(s,YC,roll(X),crank=-X*.55);return s,lambda cv,t:None
def trail(s,X,f,col,cv,k=1):
    x=np.linspace(max(X-7,X-V1*9),X,260);return x
def s2(t):
    X=V1*1.15*t+.1;h,rot=flat(X);Yr=YC-R2+.10;s=S(Cam((.0,2.1,0),17.2,-.24,.16));floorx(s,X);s.road(-7.5,7.5,X,YC,z0=-.62,z1=.62,flat=Yr)
    top,f=bike(s,Yr+h,rot,egg=t<1.10,crank=-X*.55);eg=s.material(2,(.90,.80,.66))
    if t>=1.10:
        t0=1.10;X0=V1*1.15*t0+.1;h0,_=flat(X0);p0=top*1.;p0[1]=top[1]+(h0-h)+.2;u=t-t0;tl=.0;vy=3.4;g=9.;yl=.03
        tl=(vy+np.sqrt(vy*vy+2*g*(p0[1]-yl)))/g;w=min(u,tl);p=p0+np.array([-.55*w,vy*w-g*w*w/2,1.9*w])
        if u<tl:s.ell(p,(.158,.215,.158),eg,egg=.12*np.cos(u*7))
        else:
            e=ss(0,.12,u-tl);p[0]-=V1*1.15*(u-tl);s.ell([p[0],.015,p[2]],(.52*e,.03,.42*e),s.material(2,(.88,.87,.82)));s.ell([p[0]+.03,.05,p[2]],(.17*e,.09,.17*e),s.material(2,(.95,.50,.03)))
            for a,b in ((.5,.1),(-.45,.2),(.1,.42)):s.ell([p[0]+a*e,.05,p[2]+b*e],(.10,.07,.09),eg,10)
    x=np.linspace(0,min(X,6.),300);P=np.c_[f[0]-x,Yr+np.sqrt(2-np.clip(X-x-2*np.round((X-x)/2),-1,1)**2),0*x+.3];L=np.stack(s.cam.pr(P),1)
    def ov(cv,t):
        line(cv,L,ORG,11);dot_(cv,L[0],WH,15);tx(cv,'평평한 길',(W/2,290),104,WH,ss(.1,.3,t));tx(cv,'덜컹덜컹!',(W/2,430),140,ORG,ss(.45,.65,t))
    return s,ov
def s3(t):
    X=V1*1.15*t+.3;s=S(Cam((.0,2.1,0),17.2-.1*t,-.24+.02*t,.16+.02*t));floorx(s,X);s.road(-7.5,7.5,X-WB/2,YC,z0=-.62,z1=.62);_,f=bike(s,YC,roll(X),crank=-X*.55)
    x=np.linspace(0,min(X,7.5),40);L=np.stack(s.cam.pr(np.c_[f[0]-x,0*x+YC,0*x+.3]),1)
    def ov(cv,t):line(cv,L,YEL,12);dot_(cv,L[0],WH,15);tx(cv,'올록볼록한 길',(W/2,290),104,WH,ss(.1,.3,t));tx(cv,'축은 일직선!',(W/2,430),140,YEL,ss(2.6,2.85,t))
    return s,ov
def s4(t):
    Y=YC+.25;u=XM*.995*np.sin(2*PI*(t-.35)/3.6) if t>.35 else 0.;rot,_,sl=pose(u);s=S(Cam((0,1.72,0),12.6-.1*t,-.10+.02*t,.07));s.road(-5,5,0,Y);s.wheel((u,Y,.68),4,1.,rot,w=.2)
    c=np.cosh(u);z=.95;pr=s.cam.pr;p=lambda a,b:pr(np.array([a,b,z]))
    def ov(cv,t):
        line(cv,[p(-2.2,Y),p(2.2,Y)],YEL,6,.75);l0=[p(-2.2,Y-1),p(2.2,Y-1)];A,B=map(np.array,l0)
        for k in range(22):line(cv,[A+(B-A)*k/22,A+(B-A)*(k+.5)/22],WH,4,.9)
        line(cv,[p(u,Y),p(u,Y-1)],WH,13);line(cv,[p(u,Y-1),p(u,Y-c)],ORG,20) if c>1.01 else None;dot_(cv,p(u,Y),WH,15);dot_(cv,p(u,Y-c),ORG,13)
        q=p(u,Y-.5);tx(cv,'1',(q[0]+(38 if u<0 else -38),q[1]+20),70,WH,ss(.5,.8,t));q=p(u,Y-c)
        tx(cv,f'기울어 길어진 만큼 +{c-1:.2f}',(W/2,285),82,WH,ss(.3,.5,t));tx(cv,f'길이 내려간다 −{c-1:.2f}',(W/2,415),96,ORG,ss(2.3,2.55,t))
    return s,ov
NB=47;SB=np.linspace(-1,1,NB);XB=np.arcsinh(SB)
def chain(s,o3,M,k=1.,col=None,r=.066):
    g=s.material(1,(.98,.66,.18));p=s.material(2,(.92,.88,.84));h=s.material(2,(.85,.05,.04))
    for i in range(NB):
        q=np.array([XB[i],np.cosh(XB[i])-1,0])*k@M.T+o3;s.ball(q,r*(1.12 if i%4==3 else .9)*k,h if col is not None and col(SB[i]) else p if i%4==3 else g,12)
def rx(a):return np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]],float)
def hanger(s,y,hw,z=0.,k=1.):
    wd=s.material(3,BIR,BI2);g=s.material(1,(.9,.62,.25));nv=len(s.A)
    s.lathe(np.array([-hw-.35*k,y,z]),[1,0,0],[(0,0),(0,.075*k),(2*hw+.7*k,.075*k),(2*hw+.7*k,0)],wd,24)
    for sg in (-1,1):s.tube([[sg*hw,y-.02,z],[sg*hw,y-.20*k,z]],.018*k,g,8)
def s5(t):
    Y=YC+.05;s=S(Cam((0,mix(1.80,1.50,ss(2.0,3.6,t)),0),10.6-.2*t,-.22+.05*t,.10));s.road(-5,5,0,Y);e=ss(1.95,3.35,t);a=.28*np.exp(-t*1.3)*np.cos(5*t)*(1-ss(1.6,1.95,t));y0=2.35;top=Y-1+.05;z=.55
    hanger(s,y0+.62+3*ss(1.9,2.6,t),XM,z);M=rx(-PI*e) if t>=1.95 else rx(a)
    if t<1.95:o=np.array([0,y0+.42,z])-np.array([0,.42,0])@M.T
    else:o=mix(np.array([0,y0,z]),np.array([0,top,z]),e)+np.array([0,.25,.25])*np.sin(PI*e)
    chain(s,o,M)
    def ov(cv,t):tx(cv,'이 언덕의 정체는?',(W/2,300),112,WH,ss(.1,.3,t)*(1-ss(1.35,1.5,t)));tx(cv,'늘어뜨린 목걸이를',(W/2,285),100,WH,ss(1.5,1.75,t));tx(cv,'뒤집으면?',(W/2,425),136,YEL,ss(2.4,2.65,t)*(1-ss(3.35,3.5,t)));tx(cv,'딱 이 모양!',(W/2,425),136,YEL,ss(3.5,3.7,t))
    return s,ov
def s6(t):
    Y=YC+.25;u=.80*ss(.9,3.1,t);rot,_,sl=pose(u);s=S(Cam((.42,1.62,0),10.9,-.06,.05));s.road(-5,5.5,0,Y);s.wheel((u,Y,.68),4,1.,rot,w=.2);z=.95;pr=s.cam.pr;p=lambda q:pr(np.array([q[0],q[1],z]))
    th=np.arctan(np.sinh(u));C_=np.array([u,Y]);Md=C_+np.array([-np.sin(th),-np.cos(th)]);Pt=np.array([u,Y-np.cosh(u)]);x=np.linspace(0,max(u,1e-3),30);arc=[p((a,Y-np.cosh(a))) for a in x]
    def ov(cv,t):
        a=ss(.3,.5,t);line(cv,[p(C_),p(Md)],WH,11,a);line(cv,arc,YEL,20,a);line(cv,[p(Md+np.array([0,.0])),p(Pt)],YEL,20,a);dot_(cv,p(C_),WH,13,a);dot_(cv,p(Pt),RD_,15,a)
        q=ss(2.75,3.05,t);e=Pt+[1,0];g=Pt+[1,-sl];line(cv,[p(Pt),p(e)],WH,9,q);line(cv,[p(e),p(g)],YEL,16,q);line(cv,[p(Pt),p(g)],RD_,11,q)
        m=p((C_+Md)/2);tx(cv,'1',(m[0]-42,m[1]+12),68,WH,a);m=p((Pt+e)/2);tx(cv,'1',(m[0],m[1]-22),68,WH,q);m=p((e+g)/2);tx(cv,'s',(m[0]+44,m[1]+18),80,YEL,q)
        m=p((Md+Pt)/2+np.array([-.02,.2]));tx(cv,'s',(m[0],m[1]),80,YEL,ss(1.7,1.9,t)*a)
        tx(cv,'굴러간 길이 = s',(W/2,285),96,YEL,ss(1.1,1.35,t));tx(cv,'길의 기울기 = s',(W/2,415),104,RD_,ss(2.75,3.0,t))
    return s,ov
def s7(t):
    k=1.5;y0=1.05;z=0.;s=S(Cam((.1,1.62,0),11.2-.08*t,.10-.04*t,.05));sl=.02+.80*ss(.5,2.7,t);o=np.array([0,y0,z]);hanger(s,y0+.62*k,XM*k,z,k);chain(s,o,np.eye(3),k,col=lambda q:-.01<=q<=sl)
    u=np.arcsinh(sl);pr=s.cam.pr;p=lambda q:pr(np.array([q[0]*k,y0+q[1]*k,z+.1]));P=np.array([u,np.cosh(u)-1]);e=P-[.9,0];g=P-np.array([.9,.9*sl]) # 접선을 안쪽으로
    def ov(cv,t):
        a=ss(.5,.7,t);ar=[p((x,np.cosh(x)-1-.11)) for x in np.linspace(0,u,30)];line(cv,ar,YEL,12,a)
        q=ss(2.7,3.0,t);h=P+[.62,.62*sl];b=P-np.array([1.0,sl])*.55;line(cv,[p(b),p(h)],RD_,12,q);dot_(cv,p(P),RD_,15,q)
        m=p((u*.62,np.cosh(u*.62)-1-.27));tx(cv,'s',(m[0]+20,m[1]+20),84,YEL,a)
        f=1-ss(4.55,4.75,t);tx(cv,'매달린 길이 = s',(W/2,285),96,YEL,ss(.9,1.15,t)*f);tx(cv,'목걸이 기울기 = s',(W/2,415),104,RD_,ss(3.2,3.45,t)*f);tx(cv,'그래서 같은 모양',(W/2,275),92,WH,ss(4.75,4.9,t));tx(cv,'증명 끝!',(W/2,430),150,YEL,ss(4.85,5.0,t))
    return s,ov
def s8(t):
    s=S(Cam((0,.9,-.3),23.5-.3*t,-.20+.04*t,.60));L=((4,.95,-4.1,YL,-1.5),(5,1.08,0.,TEAL,1.5),(6,1.12,3.9,PUR,-1.5));pos=[]
    for j,(n,a,z,c,xo) in enumerate(L):
        X=1.5*t+.2+j*.3;Y=a/np.cos(PI/n)+.32;m=xm_(n)*a;rot,_,_=pose(X,n,a);s.road(-7.,7.,X-xo,Y,n,a,z-.62,z+.62);s.wheel((xo,Y,z),n,a,rot,w=.17,col=c);pos.append((-xo*1.25,Y+a*.35,z))
    floorx(s,0);s.mat[9]=.006
    def ov(cv,t):
        for (q,l,t0,c) in zip(pos,('사각형','오각형','육각형'),(.0,.05,1.1),(YEL,(120,240,230),(215,170,255))):x,y=s.cam.pr(np.array(q));tx(cv,l,(x,y+20),92,c,ss(t0,t0+.25,t))
        tx(cv,'언덕만 맞추면 OK!',(W/2,290),108,YEL,ss(2.1,2.35,t))
    return s,ov
A3=.80
def tri_hit():
    m=xm_(3)*A3
    for x in np.linspace(0,m,2000):
        rot,_,_=pose(x,3,A3);an=-PI/2+rot+PI/3+2*PI*np.arange(3)/3;V=np.c_[x+2*A3*np.cos(an),2*A3*np.sin(an)]
        xx=(V[:,0]+m)%(2*m)-m;g=V[:,1]+A3*np.cosh(xx/A3)
        if g.min()<-.002:i=g.argmin();return x,V[i]
XH,PH=tri_hit()
def s9(t):
    Y=2*A3+.45;T0=1.75
    if t<T0:X=-1.35+(XH+1.35)*(t/T0)
    else:u=t-T0;X=XH-.16*np.exp(-u*2.6)*np.abs(np.sin(7.5*u))
    rot,_,_=pose(X,3,A3);s=S(Cam((.45,1.55,0),11.8-.1*t,-.14,.10));s.road(-5,6,0,Y,3,A3);s.wheel((X,Y,.68),3,A3,rot,w=.2,col=RED);p=s.cam.pr(np.array([PH[0],Y+PH[1],.95]))
    def ov(cv,t):
        q=ss(T0,T0+.12,t);r=78+18*np.exp(-max(t-T0,0)*5)
        if q>0:cv.drawCircle(float(p[0]),float(p[1]),float(r),pa(DK,q,20));cv.drawCircle(float(p[0]),float(p[1]),float(r),pa(YEL,q,12))
        tx(cv,'삼각형은?',(W/2,290),124,WH,ss(.1,.3,t));tx(cv,'턱! 걸려요',(W/2,435),140,ORG,q)
    return s,ov
def s10(t):
    X=V1*t+.9;s=S(Cam((.05,2.1,0),18.6-.35*t,.62-.05*t,.17+.01*t));floorx(s,X);s.road(-7.5,7.5,X-WB/2,YC,z0=-.62,z1=.62);bike(s,YC,roll(X),crank=-X*.55)
    def ov(cv,t):tx(cv,'둥글지 않아도',(W/2,285),108,WH,ss(.3,.55,t));tx(cv,'길을 맞추면 돼!',(W/2,425),128,YEL,ss(1.9,2.15,t))
    return s,ov
SC=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10]
# ---------- 덧그림(skia)
TF={k:skia.Typeface.MakeFromFile(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{k}.ttc',1) for k in ('Black','Bold')}
def pa(c,a,w=0,blur=0,st=1):
    p=skia.Paint(AntiAlias=True,Color=skia.Color(*c,int(255*float(np.clip(a,0,1)))))
    if st:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    return p
def pth(P):
    q=skia.Path();q.moveTo(float(P[0][0]),float(P[0][1]))
    for p in P[1:]:q.lineTo(float(p[0]),float(p[1]))
    return q
DK=(28,22,34)
def line(cv,P,c,w,a=1):
    if a<=0 or len(P)<2:return
    q=pth(P);cv.drawPath(q,pa((0,0,0),.4*a,w+8,6));cv.drawPath(q,pa(DK,a,w+7));cv.drawPath(q,pa(c,a,w))
def dot_(cv,p,c,r,a=1):
    if a<=0 or r<=0:return
    cv.drawCircle(float(p[0]),float(p[1]),float(r)+5,pa(DK,a,st=0));cv.drawCircle(float(p[0]),float(p[1]),float(r),pa(c,a,st=0))
def arrow(cv,P,c,k,a):
    """세 점을 지나는 부드러운 화살표, k까지만"""
    if k<=.02:return
    p=np.array(P,float);ct=2*p[1]-(p[0]+p[2])/2;u=np.linspace(0,k,40)[:,None];Q=(1-u)**2*p[0]+2*u*(1-u)*ct+u*u*p[2];line(cv,Q,c,11,a);d=Q[-1]-Q[-4];d/=np.linalg.norm(d)+1e-9;n=np.array([-d[1],d[0]]);line(cv,[Q[-1]-d*34+n*24,Q[-1],Q[-1]-d*34-n*24],c,11,a)
def tx(cv,s,xy,sz,c,a,face='Black'):
    if a<=0:return
    F=skia.Font(TF[face],sz);F.setSubpixel(True);w=F.measureText(s);x=float(np.clip(xy[0]-w/2,34,W-34-w));y=float(xy[1])
    b=skia.TextBlob.MakeFromString(s,F);cv.drawTextBlob(b,x,y+3,pa((10,6,14),.75*a,sz*.22,sz*.12));cv.drawTextBlob(b,x,y,pa(DK,a,sz*.15));cv.drawTextBlob(b,x,y,pa(c,a,st=0))
def tx2(cv,L,xy,sz,a):
    F=skia.Font(TF['Black'],sz);ws=[F.measureText(s) for s,_ in L];x=xy[0]-sum(ws)/2
    for (s,c),w in zip(L,ws):
        if s.strip():tx(cv,s,(x+w/2,xy[1]),sz,c,a)
        x+=w
CAP=[(.3,1.85,["네모난 바퀴 자전거인데,"]),(2.35,2.25,["안장 위 달걀이","꿈쩍도 안 해요"]),(4.95,2.7,["평평한 길이었다면,","이렇게 덜컹거렸겠죠"]),(8.1,2.6,["그런데 길을","올록볼록하게 바꾸면,"]),(10.75,2.1,["바퀴 축이 똑바로 움직여요"]),(13.2,2.2,["바퀴가 기울어 길어진 만큼,"]),(15.5,2.2,["길이 딱 그만큼","내려가거든요"]),(18.1,1.4,["이 언덕의 정체는?"]),(19.6,2.8,["늘어뜨린 목걸이를","뒤집은 모양이에요"]),(22.8,1.0,["왜 그럴까요?"]),(23.9,3.2,["바퀴가 굴러간 길이만큼,","길은 가팔라져요"]),(27.4,3.3,["목걸이도 아래에 매달린","길이만큼 무거워져서,"]),(30.75,1.5,["똑같이 가팔라지죠"]),(32.35,.95,["증명 끝"]),(33.6,1.9,["오각형도, 육각형도,"]),(35.55,2.35,["언덕만 맞추면","매끄럽게 굴러가요"]),(38.2,3.05,["단, 삼각형은 다음 언덕에","모서리가 걸려요"]),(41.7,1.65,["둥글지 않아도 괜찮아요"]),(43.4,2.0,["길을 맞추면 되니까요"])]
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.27*np.clip(((xx/W-.5)**2*1.4+(yy/H-.5)**2*1.9)/.8,0,1)**1.1)[...,None]
g2=np.random.RandomState(1);GRN=[g2.normal(0,1.1,(H,W,1)).astype(f4) for _ in range(5)]
def view(k,t,q=1):
    s_,ov=SC[k](max(t-CUT[k],0));x=s_.draw(q)
    if q>1:x=cv2.resize(x,(W,H))
    s=cv2.resize(np.clip(x-1.,0,3),(W//4,H//4),interpolation=cv2.INTER_AREA);x=x+.22*cv2.resize(cv2.GaussianBlur(s,(0,0),5)*.6+cv2.GaussianBlur(s,(0,0),22)*.4,(W,H))
    im=np.clip(film(np.ascontiguousarray(x.astype(f4)),1.14)*VG,0,255).astype(np.uint8);A=np.dstack([im,np.full((H,W),255,np.uint8)]).copy()
    sf_=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);ov(sf_.getCanvas(),max(t-CUT[k],0));sf_.flushAndSubmit();del sf_;return A
def fr(i,q=1):
    t=i/FPS;k=max(j for j in range(len(SC)) if CUT[j]<=t+1e-6);A=view(k,t,q);u=(t-CUT[k])/XF
    if k and u<1:B=view(k-1,t,q);u=u*u*(3-2*u);A=np.clip(A.astype(f4)*u+B.astype(f4)*(1-u),0,255).astype(np.uint8).copy()
    s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);cv=s.getCanvas();e=1-ss(4.3,4.55,t)
    for j,(l,z,c) in enumerate((('네모난 바퀴인데',112,WH),('덜컹거리지',112,WH),('않는다고?',158,YEL))):tx(cv,l,(W/2,215+j*138+(j==2)*24),z,c,e)
    for a,b,L in CAP:
        if a-.02<=t<=a+b:
            al=min(ss(a-.02,a+.12,t),1-ss(a+b-.14,a+b,t))
            for j,l in enumerate(L):tx(cv,l,(W/2,(1500 if len(L)==2 else 1538)+j*80),60,WH,al,'Bold')
    s.flushAndSubmit();del s
    return np.clip(A[...,:3].astype(f4)+GRN[(i*3)%5],0,255).astype(np.uint8)
if __name__=='__main__':
    import time
    if sys.argv[1]=='still':
        L=[]
        for x in sys.argv[2].split(','):
            t0=time.time();im=fr(int(float(x)*FPS),int(os.environ.get('Q','1')));print(x,round(time.time()-t0,1),flush=True);cv2.imwrite(f's_{x}.jpg',im[...,::-1],[1,93]);L.append(cv2.resize(im,(480,853),interpolation=cv2.INTER_AREA))
        m=int(sys.argv[3])
        while len(L)%m:L.append(L[0]*0)
        cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)])[...,::-1])
    else:
        a0,b0=int(sys.argv[1]),int(sys.argv[2]);out=sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a0,b0):p.stdin.write(fr(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
