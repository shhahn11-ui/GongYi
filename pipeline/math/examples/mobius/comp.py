import numpy as np,cv2,sys,os,subprocess,skia
from cam import *
from geo import HW,Wd,er,U
DUR=48.6;CUT=[0,3.5,7.5,15.8,26.2,34.0,40.0,44.5,DUR+1];XF=.25;NF=int(round(DUR*FPS))
YEL=(255,214,64);WH=(255,255,255);RD_=(255,112,96);BL_=(110,190,255);GN=(150,255,180)
VIO=(.27,.055,.50);Zx=np.array([0,0,1.]);ONE=np.load('one.npz');TWO=np.load('two.npz');TH=np.linspace(0,2*PI,361);UP3=np.array([0,1.,0])
def at(F,k):
    x=np.clip(k,0,1)*150;i=min(int(x),149);u=x-i;c=F['C'][i]*(1-u)+F['C'][i+1]*u;d=nz(F['D'][i]*(1-u)+F['D'][i+1]*u);return c.astype(float),d.astype(float)
def gap(th,c,g0=.045,ts=0):
    """ts에서 하류로 c(0~1바퀴)만큼 잘린 틈"""
    d=(th-ts)%(2*PI);d=np.where(th>=2*PI-1e-9,2*PI,d);x=np.minimum(d,2*PI*c-d if c<1 else 9);return g0*ss(0,.55,x) if c<1 else g0*np.maximum(ss(0,.55,d),0)
def mob(s,o,M,off,phi=0,c=0,g0=.045,R=1.,ts=0,full=0):
    W_=Wd(TH);g=gap(TH,c,g0,ts) if c>0 else 0*TH
    if full:g=mix(g,g0,full)
    for sg in (1,-1):s.rib(er(TH)*R+W_*(sg*(HW/2+g/2))[:,None],W_*HW/2,TH-phi,*((0,1) if sg>0 else (-1,0)),o,M,off)
def big(s,o,M,off,k):c,d=at(ONE,k);s.rib(c,d*HW/2,2*U,0,1,o,M,off)
def scissors(s,p,tip,n,op,sc=1.):
    """p 자르는 점, tip 날 방향, n 종이 법선, op 벌림각"""
    ez=np.cross(tip,n);me=s.material(1,STEEL);bl=s.material(2,(.05,.05,.06));cr=s.material(1,(.9,.62,.25));pv=p-tip*.30*sc
    for sg in (1,-1):
        a=op*sg;ex=tip*np.cos(a)+n*np.sin(a);ey=-tip*np.sin(a)+n*np.cos(a);ey=ey*sg;h=ez*.014*sg*sc
        x=np.linspace(-.10,.62,14);up=.075*(1-ss(.1,.62,x)*.80);dn=-.012+0*x;s.plate((np.c_[x,up]*sc,np.c_[x,dn]*sc),pv+h,ex,ey,ez,.022*sc,me)
        # 손잡이는 반대편으로: 날은 위, 손잡이는 아래
        L=np.linspace(0,1,14);c=pv+h+(-ex*(.06+.42*L)[:,None]-ey*(.015+.10*L**1.6)[:,None])*sc;s.tube(c,(.042-.006*L)*sc,bl)
        q=np.linspace(0,2*PI,40);cc=pv+h+(-ex*.66-ey*.20)*sc;s.tube(cc+(ex*np.cos(q)[:,None]*.20+ey*np.sin(q)[:,None]*.135)*sc,.040*sc,bl,closed=True)
    s.lathe(pv,ez,[(-.045*sc,.0),(-.045*sc,.035*sc),(.045*sc,.035*sc),(.045*sc,0)],cr,24)
def snip(t):return .12+.17*(.5+.5*np.cos(2*PI*2.1*t))
def cutting(s,t,c,phi,M,off,col=COR):
    o=s.material(0,col,dash=1,hw=HW);mob(s,o,M,off,phi,c);p=np.array([1,0,0.])@M.T+off;scissors(s,p+np.array([.03,0,0]),np.array([-1.,0,0]),UP3,snip(t),1.0)
OF=np.array([0,.40,0])
def s1(t):
    s=S(Cam((0.06,.30,.05),7.7-.10*t,.10-.05*t,.70));c=.52+.085*t;cutting(s,t,c,2*PI*c,LAY,OF);return s,lambda cv,t:None
def strip(s,o,M,off,k,tw,hw=HW,th0=1.02*PI,th1=1.62*PI):
    """k 0 평평 → 1 고리, tw 비틀림 0~1"""
    f=(TH-PI)*k;a=PI*tw*ss(th0,th1,TH);x=-1+((1-np.cos(f))/k if k>1e-4 else 0*TH);y=-(np.sin(f)/k if k>1e-4 else TH-PI);n=np.c_[-np.cos(f),-np.sin(f),0*f];P=np.c_[x,y,0*f]+np.outer(hw*np.abs(np.sin(a))*(1-k),[1,0,0]);W_=np.cos(a)[:,None]*Zx+np.sin(a)[:,None]*n
    s.rib(P,W_*hw,TH,-1,1,o,M,off,q=TH);return P@M.T+off,W_@M.T*hw
def s2(t):
    tw=ss(.5,1.4,t);k=ss(1.3,2.6,t);e=ss(1.2,2.8,t);s=S(Cam((0,mix(.1,1.10,e),mix(.42,.12,e)),mix(16.2,7.6,e),mix(.0,-.62,e)+.05*max(t-2.6,0),mix(1.42,.58,e)))
    o=s.material(0,COR,dash=1,hw=HW);strip(s,o,UP,np.array([0,1.02+.24*k,0]),k,tw,HW,.85*PI,1.75*PI)
    def ov(cv,t):tx(cv,'반 바퀴 비틀어',(W/2,300),104,WH,ss(.5,.75,t)*(1-ss(1.75,1.95,t)));tx(cv,'뫼비우스의 띠',(W/2,320),128,YEL,ss(2.0,2.25,t))
    return s,ov
MT0,MT1=4.35,7.0
def s3(t):
    c=.02+.98*np.clip((t-.25)/2.75,0,1);k=ss(0,1,(t-MT0)/(MT1-MT0));z=ss(MT0,MT1,t);z2=ss(MT0,MT0+1.5,t)
    s=S(Cam((.42*np.sin(PI*z),.35+.2*z+.35*np.sin(PI*z),.05+.15*z),mix(mix(7.4,7.9,ss(0,3,t)),12.2,z2)+1.7*np.sin(PI*z),-.04+.10*z+.03*max(t-MT1,0),mix(.74,.86,z)))
    if t<MT0:
        phi=2*PI*c;f=ss(3.0,3.7,t)
        if t<3.0:cutting(s,t,c,phi,LAY,OF)
        else:
            o=s.material(0,COR,dash=1,hw=HW);mob(s,o,LAY,OF,phi,.9999999 if f<=0 else 1,ts=0,full=f)
            v=ss(3.0,3.9,t)
            if v<1:scissors(s,np.array([.03,.40,1.])+np.array([2.6,.5,1.6])*v,np.array([-1.,0,0]),UP3,snip(3.0)*(1-v)+.1*v)
    else:o=s.material(0,COR,dash=1,hw=HW);big(s,o,LAY,OF+np.array([0,1.12*np.sin(PI*k)**1.0*(k<1)+0,0]),k)
    def ov(cv,t):
        tx(cv,'가운데 선 따라 싹둑',(W/2,300),98,WH,ss(.2,.45,t)*(1-ss(3.3,3.5,t)));tx(cv,'두 개…?',(W/2,300),120,WH,ss(3.6,3.8,t)*(1-ss(4.95,5.05,t)))
        tx(cv,'하나!',(W/2,320),170,YEL,ss(5.05,5.2,t)*(1-ss(6.4,6.6,t)));tx(cv,'길이가 2배인',(W/2,280),98,WH,ss(6.65,6.85,t));tx(cv,'고리 하나',(W/2,412),124,YEL,ss(6.75,6.95,t))
    return s,ov
def s4(t):
    hw=.42;tw=ss(5.05,5.95,t);k=ss(5.75,7.1,t);e=ss(5.7,7.1,t);z=ss(6.9,7.8,t)
    s=S(Cam((0,mix(mix(.05,1.0,e),1.55,z),mix(mix(.52,.0,e),0.35,z)),mix(mix(15.6,9.4,e),7.9,z)-.05*max(t-7.8,0),mix(0,.30,e)-.12*z,mix(1.42,mix(.72,1.02,z),e)))
    a,b=ss(1.45,2.1,t),ss(2.75,3.4,t);cr=np.array(CRM)*.72;o=s.material(0,mix(cr,np.array(SKY),b),mix(cr,np.array(COR),a),mode=1,dash=1,hw=hw,da=.9)
    P,D=strip(s,o,UP,np.array([0,1.02+.30*k,0]),k,tw,hw);cam=s.cam
    def ov(cv,t):
        tx(cv,'왜?',(W/2+290,470),150,YEL,ss(.1,.3,t)*(1-ss(1.2,1.4,t)));f=1-ss(4.95,5.15,t)
        l=cam.pr(P[150]);tx(cv,'빨강',(l[0]-250,l[1]),104,RD_,ss(1.45,1.7,t)*f);tx(cv,'파랑',(l[0]+250,l[1]),104,BL_,ss(2.75,3.,t)*f)
        # 끝에서 색이 뒤바뀐 것
        tx(cv,'반 바퀴!',(W/2+290,1000),104,YEL,ss(5.2,5.4,t)*(1-ss(6.0,6.2,t)))
        for j,(sg,c1,c2,l1,l2,t0) in enumerate(((-1,RD_,BL_,'빨강','파랑',6.85),(1,BL_,RD_,'파랑','빨강',8.45))):
            q=ss(t0,t0+.25,t);tx2(cv,[(l1,c1),(' → ',WH),(l2,c2)],(W/2,290+j*125),108,q)
            if q>0:
                p0,p1=[cam.pr(x+np.array([0,.06,0])) for x in (P[322]-D[322]*sg*.5*1,P[38]+D[38]*sg*.5)]
                mid=cam.pr(P[0]+D[0]*sg*.5+np.array([0,.10,0]));arrow(cv,[p1,mid,p0],WH,ss(t0+.1,t0+.7,t),q)
    return s,ov
BO=np.linspace(0,4*PI,721)
def s5(t):
    M0,M1=5.05,7.0;k=ss(0,1,(t-M0)/(M1-M0));z=ss(M0,M1,t);z2=ss(M0,M0+1.1,t);s=S(Cam((.42*np.sin(PI*z),.35+.2*z+.35*np.sin(PI*z),.05+.15*z),mix(7.6,12.2,z2)+1.9*np.sin(PI*z),mix(.02,.10,z),mix(.84,.90,z)));o=s.material(0,SKY,COR,mode=1,dash=1 if t<4.5 else 1,hw=HW,da=.8)
    if t<4.4:mob(s,o,LAY,OF)
    elif t<M0:mob(s,o,LAY,OF,0,1,full=1,g0=.045*ss(4.4,4.7,t))
    else:big(s,o,LAY,OF+np.array([0,1.12*np.sin(PI*k),0]),k)
    if t<4.75:
        # 빨간 길 위에서 출발한 구슬: 두 바퀴 돌아 제자리
        q=.10+(4*PI)*np.clip((t-.25)/4.0,0,1);q=np.array([q]);w=Wd(q)[0];T_=np.array([-np.sin(q[0]),np.cos(q[0]),0]);n=np.cross(w,T_);rb=.125*(1-ss(4.45,4.75,t))+1e-4
        p=(er(q)[0]-w*HW/2-n*0)@LAY.T+OF;s.ball(p,rb,s.material(2,(.92,.90,.84)))
    f=np.clip((t-.25)/4.0,0,1)
    def ov(cv,t):
        a=ss(.15,.35,t)*(1-ss(4.75,4.95,t));tx2(cv,[('빨강',RD_)]+([(' → 파랑',BL_)] if f>.5 else [])+([(' → 빨강',RD_)] if f>=.985 else []),(W/2,310),112,a)
        tx(cv,'처음부터 한 줄!',(W/2,310),120,YEL,ss(5.05,5.25,t)*(1-ss(6.65,6.8,t)));tx(cv,'증명 끝!',(W/2,330),150,YEL,ss(6.85,7.0,t))
    return s,ov
def s6(t):
    M0,M1=1.85,4.4;k=ss(0,1,(t-M0)/(M1-M0));z=ss(M0,M1,t);z2=ss(M0,M0+1.4,t);s=S(Cam((.45*np.sin(PI*z),.35+.4*np.sin(PI*z),.05+1.0*z),mix(7.6,13.6,z2)+1.6*np.sin(PI*z),-.05+.16*z+.04*max(t-M1,0),mix(.80,.98,z)));o=s.material(0,VIO,c=GOLD,mode=2,dash=2,hw=HW);W_=Wd(TH);lf=np.array([0,1.15*np.sin(PI*k*.5),0])*1.0;off=OF+lf
    c=np.clip((t-.3)/1.3,0,1);g=(gap(TH,c,.02) if 0<c<1 else (0*TH+.02*(c>=1)))
    if t<M0:
        for sg in (1,-1):s.rib(er(TH)+W_*(sg*(HW*2/3+g))[:,None],W_*HW/3,TH,*((1/3,1) if sg>0 else (-1,-1/3)),o,LAY,OF)
    else:C_,D_=at(TWO,k);s.rib(C_,D_*HW/3,2*U,1/3,1,o,LAY,off)
    s.rib(er(TH),W_*HW/3,TH,-1/3,1/3,o,LAY,off if t>=M0 else OF)
    def ov(cv,t):
        tx(cv,'세 줄로 자르면?',(W/2,300),116,WH,ss(.1,.3,t)*(1-ss(1.95,2.1,t)));tx(cv,'큰 고리 + 작은 고리',(W/2,280),96,WH,ss(2.25,2.5,t));tx(cv,'서로 걸렸다!',(W/2,412),124,YEL,ss(4.0,4.2,t))
    return s,ov
def s7(t):
    r,h,b=.46,1.12,.40;Lt=4*h+2*PI*r;x=np.linspace(0,Lt,421) # 아래 구간(왼→오)에서 시작: 0~2h 아래, 오른쪽 반원, 위, 왼쪽 반원
    P=np.zeros((421,3));n=np.zeros((421,3))
    for i,q in enumerate(x):
        if q<2*h:P[i]=(-h+q,-r,0);n[i]=(0,-1,0)
        elif q<2*h+PI*r:a=(q-2*h)/r-PI/2;n[i]=(np.cos(a),np.sin(a),0);P[i]=np.array([h,0,0])+r*n[i]
        elif q<4*h+PI*r:P[i]=(h-(q-2*h-PI*r),r,0);n[i]=(0,1,0)
        else:a=(q-4*h-PI*r)/r+PI/2;n[i]=(np.cos(a),np.sin(a),0);P[i]=np.array([-h,0,0])+r*n[i]
    a=PI*ss(.12,2*h-.12,x);W_=np.cos(a)[:,None]*Zx+np.sin(a)[:,None]*n;th=x/Lt*2*PI;v=4*PI/3.3;phi=v*t;an=.42;M=np.array([[np.cos(an),-np.sin(an),0],[np.sin(an),np.cos(an),0],[0,0,1]]);off=np.array([0,1.45,0])
    s=S(Cam((0,1.12,0),8.7-.08*t,.62-.05*t,.34));tc=(2*h+PI*r+h*1.0)/Lt*2*PI;o=s.material(0,(.035,.20,.26),c=GOLD,paint=max(min(v*(t-.15),4*PI),1e-3),p0=tc+0*2*PI,dash=0,hw=b)
    s.rib(P,W_*b,th-phi,-1,1,o,M,off,th=.035,q=th)
    st=s.material(1,STEEL);dk=s.material(2,(.05,.055,.065));cr=s.material(2,(.80,.10,.06))
    for sg in (-1,1):
        p=np.array([sg*h,0,0])@M.T+off;R=r-.022;s.lathe(p,Zx,[(-.52,0),(-.52,R*.96),(-.50,R),(.50,R),(.52,R*.96),(.52,R*.62),(.47,R*.60),(.47,.10),(.60,.10),(.60,0)],st)
        w=phi*Lt/(2*PI)/r;
        for j in range(5):d=w+j*2*PI/5;s.ball(p+np.array([np.cos(d)*R*.36,np.sin(d)*R*.36,.475]),.045,dk,14)
        for zz in (-.62,.62):s.tube([p+[0,0,zz],[p[0],.0,zz*1.0]],.05,dk);
    p=np.array([0,r+.13+.02,0])@M.T+off;s.lathe(p,Zx,[(-.46,0),(-.46,.12),(.46,.12),(.46,.05),(.62,.05),(.62,0)],cr) # 색칠 롤러
    def ov(cv,t):tx(cv,'비틀어 건 벨트는',(W/2,285),100,WH,ss(.2,.45,t));tx(cv,'앞뒤가 골고루!',(W/2,415),120,YEL,ss(2.45,2.7,t))
    return s,ov
def s8(t):
    k=ss(.75,2.6,t);s=S(Cam((0,.25,.34),11.2-.10*t,.06-.04*t,.98));q=.70;up=np.array([0,.30,-1.55]);o=s.material(0,SKY,hw=HW);w=np.broadcast_to(Zx,(361,3));e=ss(.75,2.4,t);g=.012+.0*e
    for sg in (1,-1):s.rib(er(TH)*1.0+w*sg*(HW/2+g*(t>.4)),w*HW/2,TH,0,1,o,LAY*q,up+np.array([sg*.82*e,-(.12*e if sg<0 else -.10*e)*0+(.05 if sg>0 else 0)*0,0]) if sg>0 else up+np.array([-.82*e,.0,0]),th=.02) if e<=0 else s.rib(er(TH)+0*w,w*HW/2,TH,0,1,o,LAY*q,up+np.array([sg*.82*e,sg*(HW/2+g)*q*(1-ss(.5,1,e))+.55*np.sin(PI*e)*(sg>0),0]),th=.02)
    o2=s.material(0,COR,hw=HW);dn=np.array([0,.32,1.06]);q2=.70-.12*k
    if t<.45:mob(s,o2,LAY*q2,dn)
    elif k<=0:mob(s,o2,LAY*q2,dn,0,1,full=1,g0=.045*ss(.45,.75,t))
    else:big(s,o2,LAY*q2,dn+np.array([0,1.1*q2*np.sin(PI*k),0]),k)
    cam=s.cam
    def ov(cv,t):
        a=cam.pr(up+[0,.1,0]);tx(cv,'그냥 고리',(W/2,250),84,BL_,ss(.1,.35,t)*(1-ss(1.9,2.1,t)));tx(cv,'둘',(W/2,270),120,BL_,ss(2.1,2.3,t))
        b=cam.pr(dn);tx(cv,'반 바퀴 비튼 고리',(W/2,905),76,RD_,ss(.1,.35,t)*(1-ss(.75,.95,t)));tx(cv,'하나',(b[0],b[1]+45),130,YEL,ss(2.1,2.3,t))
    return s,ov
SC=[s1,s2,s3,s4,s5,s6,s7,s8]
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
CAP=[(.3,3.0,["이 종이 고리를 가운데로 자르면,","두 개가 될까요?"]),(3.7,3.6,["긴 종이를 반 바퀴만 비틀어 붙인","뫼비우스의 띠예요"]),(7.7,2.6,["가운데 선을 따라,","끝까지 잘라 볼게요"]),(11.2,1.1,["그런데,"]),(12.45,1.6,["하나!"]),(14.1,1.6,["길이만 두 배로 늘어난","큰 고리가 됐어요"]),(16.0,1.1,["왜 그럴까요?"]),(17.15,3.5,["왼쪽은 빨강, 오른쪽은 파랑으로","칠해 볼게요"]),(20.9,1.55,["반 바퀴 비틀어 붙이면,"]),(22.5,1.55,["빨강 끝은 파랑에,"]),(24.1,2.05,["파랑 끝은 빨강에","이어져요"]),(26.4,2.1,["빨간 길을 따라가면 파란 길,"]),(28.6,2.4,["파란 길을 따라가면","다시 빨간 길"]),(31.2,1.75,["처음부터 한 줄이었던 거죠"]),(33.0,.9,["증명 끝"]),(34.2,1.5,["그럼, 세 줄로 자르면?"]),(35.85,2.5,["이번엔 큰 고리와","작은 고리가,"]),(38.4,1.5,["서로 걸려서 나와요"]),(40.2,2.35,["공장의 벨트도 이렇게","비틀어 걸면,"]),(42.65,1.7,["앞뒤가 골고루 닳아요"]),(44.7,3.2,["반 바퀴의 차이가,","둘을 하나로 만들었습니다"])]
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.42*np.clip(((xx/W-.5)**2*1.4+(yy/H-.5)**2*1.9)/.8,0,1)**1.1)[...,None]
g2=np.random.RandomState(1);GRN=[g2.normal(0,1.1,(H,W,1)).astype(f4) for _ in range(5)]
def view(k,t,q=1):
    s_,ov=SC[k](max(t-CUT[k],0));x=s_.draw(q)
    if q>1:x=cv2.resize(x,(W,H))
    s=cv2.resize(np.clip(x-1.,0,3),(W//4,H//4),interpolation=cv2.INTER_AREA);x=x+.22*cv2.resize(cv2.GaussianBlur(s,(0,0),5)*.6+cv2.GaussianBlur(s,(0,0),22)*.4,(W,H))
    im=np.clip(film(np.ascontiguousarray(x.astype(f4)),1.08)*VG,0,255).astype(np.uint8);A=np.dstack([im,np.full((H,W),255,np.uint8)]).copy()
    sf_=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);ov(sf_.getCanvas(),max(t-CUT[k],0));sf_.flushAndSubmit();del sf_;return A
def fr(i,q=1):
    t=i/FPS;k=max(j for j in range(8) if CUT[j]<=t+1e-6);A=view(k,t,q);u=(t-CUT[k])/XF
    if k and u<1:B=view(k-1,t,q);u=u*u*(3-2*u);A=np.clip(A.astype(f4)*u+B.astype(f4)*(1-u),0,255).astype(np.uint8).copy()
    s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);cv=s.getCanvas();e=1-ss(3.35,3.6,t)
    for j,(l,z,c) in enumerate((('가운데로 잘랐는데',108,WH),('둘이 아니라',108,WH),('하나라고?',150,YEL))):tx(cv,l,(W/2,205+j*134+(j==2)*22),z,c,e)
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
