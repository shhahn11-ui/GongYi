import sys,os,subprocess,time,skia,cv2,numpy as np
from pv import shade,N
from shapes import TO,DE,PU,curve
from tm import film
from scipy.interpolate import PchipInterpolator as PI_
W,H,FPS,DUR=1080,1920,30,41.0
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
K=lambda *p:(lambda q,a,b:lambda t:float(q(min(max(t,a),b))))(PI_(*zip(*p)),p[0][0],p[-1][0])
def L_(*p):x,y=zip(*p);return lambda t:float(np.interp(t,x,y))
CX=K((0,0),(2.4,0),(4.0,-.2),(6.0,-.2),(7.0,-.18),(9.2,-.12),(10.2,-.2),(15,-.2),(16.2,-.1),(19,-.1),(22.5,0),(26.8,0),(30.2,.1),(31.6,-2.7),(33.2,-2.9),(34.6,0),(41,0))
CY=K((0,3.2),(2.4,3.1),(4.0,1.75),(6.0,1.75),(7.0,2.12),(9.2,2.30),(10.2,2.0),(15,2.0),(16.2,3.0),(19,3.2),(20,4.4),(23.2,4.7),(24.4,5.9),(26.8,6.2),(30.2,6.6),(31.6,18.6),(33.2,18.9),(34.6,8.6),(37.2,7.6),(38.8,3.4),(41,3.2))
LW=K((0,np.log(15.5)),(2.4,np.log(15)),(4.0,np.log(3.3)),(6.0,np.log(2.5)),(7.0,np.log(1.05)),(9.2,np.log(.9)),(10.2,np.log(4.4)),(15,np.log(4.0)),(16.2,np.log(8)),(19,np.log(7.4)),(20,np.log(7.6)),(23.2,np.log(6.6)),(24.4,np.log(9.4)),(26.8,np.log(8.4)),(30.2,np.log(9)),(31.6,np.log(9)),(33.2,np.log(8.4)),(34.6,np.log(16.5)),(37.2,np.log(15.5)),(41,np.log(15.5)))
RW=(38.0,38.9)
def und(t):return 1-float(ss(*RW,t)) # final rewind
P={'EN':L_((15.2,0),(16.6,.62),(18.6,.85),(19.3,1)),'DN':L_((19,0),(20.2,.30),(23,.55),(23.8,.72),(25.3,.95),(27,1.03)),'WS':L_((9.6,0),(10.8,1),(13,1),(14.6,.0),(15.0,.0),(15.3,.9)),'RM':L_((12.7,0),(13.3,1),(14.4,1),(15,0)),
'INF':L_((24.0,0),(25,.65),(26.8,1),(35,1)),'DEAD':L_((27.05,0),(27.5,1)),'AB':L_((30.6,.25),(33.0,1),(34.2,1),(35.6,0)),'CLN':L_((33.9,0),(35.0,1)),'FIL':L_((35.0,0),(36.6,1)),
'COLD':L_((20.4,0),(20.7,1),(22.8,1),(23.3,.0),(24.2,.0),(24.5,.7),(26.9,1),(27.1,0)),'ACD':L_((4,0),(5,1),(26,1),(27.5,0)),'NIGHT':L_((5.8,0),(6.8,1),(9.2,1),(10,0)),'DEMZ':L_((6.6,0),(7.4,.35),(9.3,1),(9.8,.8),(10.6,.38),(12.9,.38),(14.5,0)),'GOO':L_((1.25,0),(1.5,1),(5.8,1),(6.9,.45),(9,.4),(12.6,.4),(13.6,0))}
def par(t):
    u=und(t);d={k:f(t)*(u if t>37 else 1) for k,f in P.items()};d['T']=t;be=1.35 if t<25 else 1.8;x=(t*be)%1;d['PUL']=(np.exp(-((x-.12)/.07)**2)+.6*np.exp(-((x-.34)/.07)**2))*ss(23.9,24.4,t)*(1-ss(26.9,27.1,t));return d
FB=skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',1);FM=skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',1)
col=lambda r,g,b,a=1.:skia.Color4f(r,g,b,float(np.clip(a,0,1)))
def pt(c,a=True,st=None,w=1,blur=0,sh=None,cap=True):
    p=skia.Paint(AntiAlias=True);p.setColor4f(c)
    if st:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w)
    if cap:p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if sh:p.setShader(sh)
    return p
def poly(q,close=False):
    p=skia.Path();p.moveTo(float(q[0][0]),float(q[0][1]))
    for a in q[1:]:p.lineTo(float(a[0]),float(a[1]))
    if close:p.close()
    return p
CT,DT=curve(TO,4000);NT=np.stack([DT[:,1],-DT[:,0]],1);NT/=np.linalg.norm(NT,axis=1)[:,None]
if NT[np.argmin(CT[:,1])][1]>0:NT=-NT
CP,_=curve(PU,2000);CD,_=curve(DE,3000);PUP=poly(CP,True)
crown=CT[:,1]<7.6
def top(x0,x1):
    m=(CT[:,1]<5)&(CT[:,0]>x0)&(CT[:,0]<x1);i=np.where(m)[0];return CT[i],NT[i]
r=np.random.RandomState(5)
# nerve and vessels
def strands():
    o=[]
    for sg,ax in ((-1,-3.62),(1,3.55)):
        for kind,off in (('r',-.13),('b',.13),('n',0)):
            base=np.array([(ax,20.4),(sg*3.42,16),(sg*3.02,12.6),(sg*2.25,9.9),(sg*1.6,8.2),(sg*1.55,6.7)]);
            for b in range(5 if kind=='n' else 4):
                e=np.array([sg*r.uniform(.15,2.25),0.]);e[1]=np.interp(abs(e[0]),[0,1.3,2.05,2.4],[6.0,5.75,5.0,5.9])+r.uniform(.05,.25);q=base+np.array([[off*(.5+.18*i)+r.normal(0,.03),0] for i in range(6)]);q[4]+=[(e[0]-q[4][0])*.35,0];q[5]=[q[4][0]+(e[0]-q[4][0])*.65+r.normal(0,.1),6.9];q=np.vstack([q,e]);s=np.arange(len(q));u=np.linspace(0,len(q)-1,70);c=PI_(s,q)(u);c[:,0]+=.045*np.sin(u*5+r.rand()*6);o.append((kind,c,r.rand()))
    return o
ST=strands()
def rgb(c):return {'r':(.86,.10,.12),'b':(.22,.30,.72),'n':(1.,.78,.28)}[c]
# bacteria on the surface: position on the outline, layer height, size, angle, kind, birth
tp,tn=top(-2.5,2.1);BA=[]
for i in range(330):
    k=r.randint(len(tp)) if i>120 else int(np.clip(r.normal(.5,.13),0,.999)*len(tp));l=r.uniform(.10,.19);h=l*.34+abs(r.normal(0,.07))+.05*(i%4);BA.append((*(tp[k]+tn[k]*h),l,r.uniform(0,np.pi),r.choice([0,0,1,2]),r.uniform(0,1)**.8,r.rand()*6.28))
BA.sort(key=lambda b:b[1])
BC=[(r.uniform(.05,np.pi-.05),1-.5*r.rand()**2,r.uniform(.12,.24),r.uniform(0,3.14),r.choice([0,0,1,2]),r.rand(),r.rand()*6.28) for _ in range(190)]
BCOL=[((.70,.42,.95),(.33,.12,.55)),((.45,.88,.42),(.10,.42,.25)),((1.,.56,.42),(.62,.16,.22))]
def bact(c,x,y,l,an,k,ph,t,al=1.,px=100):
    c.save();c.translate(x+.012*np.sin(t*5+ph),y+.012*np.cos(t*4.3+ph*2));c.rotate(np.degrees(an+.25*np.sin(t*3+ph)));a,b=BCOL[k];w=l*(.42 if k!=2 else .8);h=l/2 if k!=2 else l*.4;rr=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-h,-w/2,h,w/2),w/2,w/2)
    g=skia.GradientShader.MakeLinear([(0,-w/2),(0,w/2)],[col(*a).toColor(),col(*b).toColor()]);p=pt(col(1,1,1,al),sh=g);c.drawRRect(rr,p)
    if l*px>16:
        c.drawRRect(rr,pt(col(.98,.92,1.,.75*al),st=1,w=l*.045));c.drawLine(-h*.55,-w*.24,h*.35,-w*.24,pt(col(1,1,1,.65*al),st=1,w=l*.06))
        if l*px>50:
            c.drawPath(poly([(-h*.5+h*q*.25,w*.10*np.sin(q*2.1+ph)+w*.05) for q in range(5)]),pt(col(.12,.03,.22,.55*al),st=1,w=l*.05))
            if k!=2:c.drawLine(0,-w*.5,0,w*.5,pt(col(.2,.05,.3,.35*al),st=1,w=l*.03))
    c.restore()
AC=[(r.randint(330),r.uniform(0,1),r.uniform(.5,1.3),r.normal(0,.10)) for _ in range(80)]
MI=[(r.uniform(-1.35,1.),r.uniform(0,.45),r.uniform(0,1),r.uniform(.6,1.4),r.rand()*6.28) for _ in range(120)]
def surf(x):i=np.argmin(np.abs(tp[:,0]-x));return tp[i],tn[i]
def hexa(c,x,y,s,an,al,cc=(.86,1.,.98)):
    q=[(x+s*np.cos(an+i*np.pi/3),y+s*np.sin(an+i*np.pi/3)) for i in range(6)];c.drawPath(poly(q,True),pt(col(*cc,al)));c.drawPath(poly([q[0],(x,y),q[2]]),pt(col(.25,.55,.68,al),st=1,w=s*.16));c.drawPath(poly([(x,y),q[4]]),pt(col(.25,.55,.68,al),st=1,w=s*.16));c.drawPath(poly(q,True),pt(col(1,1,1,al),st=1,w=s*.16))
def glow(c,x,y,rad,cc,al):c.drawCircle(x,y,rad,pt(col(1,1,1,1),sh=skia.GradientShader.MakeRadial((x,y),rad,[col(*cc,al).toColor(),col(*cc,0).toColor()])))
def lolly(c,x,y,t):
    R=2.25;c.save();c.translate(x,y);c.rotate(8+t*3);c.drawLine(0,-R*.9,0,-9,pt(col(.55,.78,.82),st=1,w=.42));c.drawLine(-.08,-R*.9,-.08,-9,pt(col(.93,1,1),st=1,w=.16))
    c.drawCircle(0,0,R,pt(col(.98,.93,.90)));clip=skia.Path();clip.addCircle(0,0,R);c.save();c.clipPath(clip,True)
    for i in range(8):
        a0=i*np.pi/4;p=[(0,0)]+[(R*1.06*u*np.cos(a0+u*1.9),R*1.06*u*np.sin(a0+u*1.9)) for u in np.linspace(.02,1,20)]+[(R*1.06*u*np.cos(a0+.42+u*1.9),R*1.06*u*np.sin(a0+.42+u*1.9)) for u in np.linspace(1,.02,20)];c.drawPath(poly(p,True),pt(col(.95,.16,.32) if i%2 else col(1.,.55,.18)))
    c.drawCircle(.5,.6,R*1.02,pt(col(.25,0,.15,.38),st=1,w=1.1,blur=.45));c.restore();c.drawArc(skia.Rect.MakeLTRB(-R*.78,-R*.78,R*.78,R*.78),195,62,False,pt(col(1,1,1,.85),st=1,w=.20));c.drawCircle(-R*.30,-R*.74,.10,pt(col(1,1,1,.9)));c.drawCircle(0,0,R,pt(col(1,.85,.80),st=1,w=.075));c.restore()
def goo(c,a,t):
    if a<=0:return
    m,n=top(-3.4,3.0);o=np.argsort(m[:,0]);m,n=m[o][::6],n[o][::6];x=m[:,0];th=(.16+.16*np.sin(x*2.7+1)**2+.30*np.exp(-((x+.2)/.55)**2))*np.clip((x+3.4)*2,0,1)*np.clip((3.0-x)*2,0,1)*a;q=m-np.stack([0*th,th*1.3],1);p=poly(list(q)+list(m[::-1]-n[::-1]*.03),True)
    c.drawPath(p,pt(col(1,1,1),sh=skia.GradientShader.MakeLinear([(0,0),(0,2.2)],[col(1.,.50,.42,.80).toColor(),col(.95,.20,.36,.72).toColor()])));c.drawPath(poly(q),pt(col(1,.86,.78,.9),st=1,w=.05));c.drawPath(poly((m-np.stack([0*th,th*.95],1))[20:60]),pt(col(1,1,1,.55),st=1,w=.05))
def brush(c,x,y):
    c.save();c.translate(x,y);b=skia.GradientShader.MakeLinear([(0,-1.9),(0,-1.0)],[col(.45,.95,.92).toColor(),col(.10,.52,.62).toColor()])
    for i in range(15):
        u=-2.5+i*.36
        for j in range(3):c.drawLine(u+j*.10,-1.1,u+j*.10+.05*np.sin(i),.32+.10*np.sin(i*1.7),pt(col(*((.97,1,1) if i%5 else (.35,.85,.95))),st=1,w=.10))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-2.9,-1.95,13,-1.0),.45,.45),pt(col(1,1,1),sh=b));c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-2.9,-1.95,13,-1.0),.45,.45),pt(col(.88,1,1),st=1,w=.06));c.drawLine(-2.4,-1.72,9,-1.72,pt(col(1,1,1,.6),st=1,w=.08));c.restore()
def cap(c,dy,al=1.):
    m=np.where(CT[:,1]<7.3)[0];q=CT[m]+NT[m]*.10;o=np.argsort(np.arctan2(q[:,0],-(q[:,1]-7)));q=q[o];d=CD[CD[:,1]<7.3];d=d[np.argsort(np.arctan2(d[:,0],-(d[:,1]-7)))];p=poly(list(q)+list(d[::-1]),True);c.save();c.translate(0,dy);c.drawPath(p,pt(col(1,1,1),sh=skia.GradientShader.MakeLinear([(-5.5,0),(5.5,7)],[col(.93,.97,.97).toColor(),col(.80,.93,.96).toColor(),col(.52,.72,.80).toColor()])));c.drawPath(poly(d),pt(col(1.,.80,.38),st=1,w=.12));c.drawPath(poly(q),pt(col(1,1,1),st=1,w=.09));k=len(q);c.drawPath(poly((q*.985+[0,.33])[int(k*.16):int(k*.30)]),pt(col(1,1,1,.9),st=1,w=.16));c.restore()
def txt(c,s,x,y,size,cc=(1,.97,.86),al=1.,face=FM,center=False,sh=.85):
    f=skia.Font(face,size);w=f.measureText(s);x=x-w/2 if center else x;b=skia.TextBlob.MakeFromString(s,f);c.drawTextBlob(b,x,y,pt(col(0,.02,.04,sh*al),blur=size*.16));c.drawTextBlob(b,x,y+size*.04,pt(col(0,.02,.04,sh*al),blur=size*.05));c.drawTextBlob(b,x,y,pt(col(*cc,al)));return w
YL=(1.,.84,.26)
# labels: t0,t1,text, world anchor, screen pos of the text (left baseline)
LB=[(3.6,6.2,'세균',(-.55,1.25),(120,640)),(4.5,6.2,'산',(.28,1.62),(790,700)),(7.3,9.3,'녹아 나오는 미네랄',(.02,1.98),(560,560)),(10.6,12.5,'하얀 반점 = 충치의 시작',(-.05,2.2),(400,1330)),(13.1,15.0,'침 속 미네랄',(-.5,1.2),(110,600)),(16.6,18.9,'법랑질',(-2.9,1.9),(90,1330)),(17.0,18.9,'구멍',(.2,2.3),(700,560)),(20.2,23.1,'상아질',(2.35,4.6),(790,1290)),(21.0,23.1,'신경으로 가는 신호',(-.6,5.2),(110,1390)),(24.6,26.9,'신경',(.9,7.2),(790,1330)),(31.2,33.3,'뿌리 끝에 찬 고름',(-3.2,21.6),(470,1400)),(35.3,36.9,'소독하고 채우기',(2.9,11.3),(640,1420)),(36.7,37.9,'새 씌우개',(3.6,1.2),(760,520))]
CAP=[(4.0,6.2,'세균이 설탕을 먹고, 산을 뱉어요'),(6.7,9.3,'자는 동안엔 침이 줄어, 더 잘 녹아요'),(10.5,12.4,'아직은 아프지 않아요'),(13.0,15.1,'이때 양치하면, 되돌릴 수 있어요'),(16.4,18.9,'구멍이 나도, 여기까진 안 아파요'),(20.7,23.2,'찌릿! 이제야 처음 아파요'),(24.5,26.9,'신경까지 뚫렸습니다'),(27.9,29.0,'어? 갑자기 안 아프다?'),(29.05,30.9,'나은 게 아니라, 신경이 죽은 거예요'),(31.5,33.4,'통증이 사라져도, 병은 더 깊이 내려가요'),(34.7,37.7,'결국 신경치료'),(38.9,41.0,'오늘 밤, 양치하고 자요')]
TM_=[(2.5,6.15,'▶▶','3분 뒤'),(6.2,9.4,'▶▶','그날 밤'),(9.6,12.45,'▶▶','한참 뒤'),(12.55,14.95,'◀◀','여기서 멈추면'),(15.05,19.0,'▶▶','그냥 두면'),(19.1,23.6,'▶▶','약 2년 뒤'),(23.7,27.0,'▶▶','더 지나면'),(30.9,33.8,'▶▶','치료 없이 두면'),(33.9,37.8,'▶▶','치과에서'),(38.0,38.95,'◀◀','처음으로')]
def lab(c,t,M):
    for a,b,s,an,(x,y) in LB:
        if a<=t<=b:
            v=float(ss(a,a+.3,t)*(1-ss(b-.2,b,t)));p=M.mapXY(*an);f=skia.Font(FM,52);w=f.measureText(s);sx=x+w/2 if abs(p.x()-(x+w/2))<w/2 else (x-14 if p.x()<x else x+w+14);sy=y+18 if p.y()>y else y-52
            if not abs(p.x()-(x+w/2))<w/2:sy=y-16
            ex,ey=p.x()+(sx-p.x())*v,p.y()+(sy-p.y())*v
            for cc,ww in (((0,.03,.05,.6),8),((1,.97,.86,1),3.2)):c.drawLine(p.x(),p.y(),ex,ey,pt(col(*cc[:3],cc[3]*v),st=1,w=ww))
            c.drawCircle(p.x(),p.y(),9,pt(col(1,.84,.26,v)));c.drawCircle(p.x(),p.y(),16+4*np.sin(t*6),pt(col(1,.97,.86,.8*v),st=1,w=2.5));n=int(np.ceil(len(s)*float(ss(a+.05,a+.45,t))));txt(c,s[:n],x,y,52,al=v)
    for a,b,s in CAP:
        if a<=t<=b:v=float(ss(a,a+.15,t)*(1-ss(b-.13,b,t)) if b<41 else ss(a,a+.15,t)*(1-ss(40.7,40.95,t)));txt(c,s,540,1545+8*(1-v),58 if len(s)<19 else 52,al=v,face=FB,center=True,sh=1)
    for a,b,i,s in TM_:
        if a<=t<=b:
            v=float(ss(a,a+.12,t)*(1-ss(b-.12,b,t)));bl=.55+.45*np.sign(np.sin(t*9)) if t-a<1.0 else 1;x=84;d=1 if i=='▶▶' else -1
            wt=skia.Font(FB,54).measureText(s);c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(60,232,x+78+wt+26,328),48,48),pt(col(.0,.05,.07,.62*v)))
            for q in range(2):X=x+q*30;pp=poly([(X,262),(X+26,280),(X,298)] if d>0 else [(X+26,262),(X,280),(X+26,298)],True);c.drawPath(pp,pt(col(0,.02,.04,.6*v),blur=6));c.drawPath(pp,pt(col(*YL,v*bl)))
            txt(c,s,x+78,298,54,cc=YL,al=v,face=FB)
    h=1-float(ss(2.25,2.5,t)) if t<3 else float(ss(40.75,40.97,t))
    if h>0:
        for s,y,z,cc in (('양치 안 하고 자면',212,112,(1,1,1)),('이 속에서 벌어지는 일',346,100,YL)):txt(c,s,540,y,z,cc=cc,al=h,face=FB,center=True,sh=1)
GR=[np.random.RandomState(i).normal(0,2.0,(H,W,1)).astype(np.float32) for i in range(4)]
def frame(i):
    t=i/FPS;d=par(t);cx,cy,wd=CX(t),CY(t),np.exp(LW(t));sk=d['PUL']*.05*ss(24,25,t)+.10*np.exp(-max(t-1.28,0)*9)*(t>1.27)+.07*np.exp(-max(t-37.05,0)*9)*(t>37.05)*(t<38);cx+=sk*np.sin(t*71);cy+=sk*np.cos(t*83)*1.2;rot=.012*np.sin(t*.7)*ss(.5,3,t)*(1-ss(37,39,t));wd=wd*(1-.012*d['PUL'])
    sp=ss(38.0,38.15,t)*(1-ss(38.75,38.9,t));im=shade(cx,cy,wd,rot=rot,**d);im=film(np.ascontiguousarray((im*1.04).astype(np.float32)),1.12 if not 27.1<t<33.9 else 1.12-.35*float(ss(27.1,27.6,t)*(1-ss(33.2,33.9,t))));A=np.dstack([im,np.full((H,W,1),255,np.uint8)]).copy(order='C');sf=skia.Surface(A);c=sf.getCanvas();px=W/wd
    M=skia.Matrix();M.setTranslate(-cx,-cy);M.postRotate(-np.degrees(rot));M.postScale(px,px);M.postTranslate(W/2,H/2);c.save();c.concat(M)
    # pulp contents
    alive=1-d['DEAD'];keep=1-d['CLN']
    if keep>.01 and cy+wd>4:
        c.save();c.clipPath(PUP,True)
        if d['DN']>.9:
            e=skia.Path();e.addOval(skia.Rect.MakeLTRB(-2.35,2.1,2.05,5.85));c.clipPath(e,skia.ClipOp.kDifference,True)
        fire=float(max(d['COLD'],0))
        for k,q,ph in ST:
            a=np.array(rgb(k));a=a*(.25+.75*alive)+.06*(1-alive);w=.075 if k!='n' else .06;p=poly(q);c.drawPath(p,pt(col(.10,0,.03,.55*keep),st=1,w=w+.05));c.drawPath(p,pt(col(*a,keep),st=1,w=w))
            if k=='n' and fire>0 and alive>.1:
                u=((t*1.5+ph)%1);n=len(q);j=int((1-u)*n);s=q[max(0,j-9):j+1]
                if len(s)>2:c.drawPath(poly(s),pt(col(1.,.85,.35,.9*fire),st=1,w=.17,blur=.07));c.drawPath(poly(s),pt(col(1,1,.85,fire),st=1,w=.07))
        c.restore()
    if t<37.9 and d['CLN']<.9:
        x=d['GOO'];goo(c,x if t<20 else 0,t)
    # candy
    if t<2.7 or t>50:
        y=float(np.interp(t,[0,.55,1.05,1.27,1.75,2.7],[-2.75,-2.85,-3.2,-1.55,-1.75,-13]));lolly(c,-.35,y,t)
        u=t-1.27
        if 0<u<.8:
            for j in range(26):
                an=-np.pi/2+(j/25-.5)*2.9;v=4+3*((j*37)%11)/11;xx=-.3+np.cos(an)*v*u;yy=.8+np.sin(an)*v*u+7*u*u;c.drawCircle(xx,yy,.10+.10*((j*17)%7)/7,pt(col(1.,.45,.40,1-u/.8)))
    # bacteria on the surface
    g=float(np.interp(t,[2.6,3.6,6,9.3,12.4,13.2,14.4,15.2,16.2,23,34,34.6],[0,.25,.9,1,1,.9,.08,.10,.6,.7,.7,0]))
    if g>0:
        opn=(.12+.42*d['EN']+.55*d['DN'])*.9
        for x,y,l,an,k,bi,ph in BA:
            if bi>g or abs(x-cx)>wd*.62 or abs(y-cy)>wd*1.1 or (d['EN']>.05 and abs(x+.2)<opn):continue
            s=float(ss(0,.12,g-bi)) if bi>.02 else 1;bact(c,x,y,l*max(s,.05),an,k,ph,t,1,px)
        if d['DN']>.1 and d['CLN']<.5:
            G=d['DN']
            for a,q,l,an,k,bi,ph in BC:
                if bi<G:bact(c,-.15+np.cos(a)*(2.35*G)*q*.93,3.45+.55*G+np.sin(a)*1.95*G*q*.9,l,an,k,ph,t,1-d['CLN'],px)
    # acid
    ac=d['ACD']*(t<12.4)+0
    if ac>0:
        for j,s0,v,o in AC:
            x,y=BA[j][:2]
            if abs(x-cx)>wd*.7:continue
            q,n=surf(x);u=(t*v*.8+s0)%1;X=x+o*u+(q[0]-x)*u;Y=y+(q[1]+.03-y)*u;rr=(.035+.02*np.sin(j)*.6)*min(1,(wd/2.6)**.75)
            glow(c,X,Y,rr*2.4,(.72,1.,.22),.5*ac*np.sin(u*np.pi));c.drawCircle(X,Y,rr,pt(col(.80,1.,.30,.92*ac*min(1,(1-u)*5))));c.drawCircle(X-rr*.3,Y-rr*.35,rr*.28,pt(col(1,1,.9,.9*ac)))
    dm=float(ss(6.7,7.4,t)*(1-ss(9.4,10,t)));rm=d['RM']
    if dm>0 or rm>0:
        for x,dp,s0,v,ph in MI:
            if dm>0:
                q,n=surf(x*.45-.1);u=(t*v*.35+s0)%1;b=q-n*dp*.55*(1-u);X,Y=b+n*(u*.62)+np.array([.07*np.sin(t*2+ph),0]);hexa(c,X,Y,.017+.010*np.sin(ph)**2,ph+t,dm*np.sin(np.pi*u)**.6)
            if rm>0:
                q,n=surf(x);u=(t*v*.75+s0)%1;b=q-n*dp*.9*u;X,Y=b+n*(1-u)*1.5+np.array([.12*np.sin(t*2+ph)*(1-u),0]);glow(c,X,Y,.12,(.25,.85,1.),.55*rm);hexa(c,X,Y,.040,ph+t,rm*min(1,u*6)*min(1,(1-u)*4),(.62,.95,1.))
    # ice-cold drop
    if 19.7<t<21.6:
        y=float(np.interp(t,[19.7,20.45],[-6,3.2]));s=1-float(ss(20.40,20.55,t))
        if s>0:
            for w_,cc in ((.62,(.25,.75,1.,.9)),(.40,(.75,.96,1.,.9))):
                p=skia.Path();p.moveTo(-.2,y-w_*2.1);p.cubicTo(-.2+w_*.5,y-w_*.9,-.2+w_,y-w_*.5,-.2+w_,y);p.arcTo(skia.Rect.MakeLTRB(-.2-w_,y-w_,-.2+w_,y+w_),0,180,False);p.cubicTo(-.2-w_,y-w_*.5,-.2-w_*.5,y-w_*.9,-.2,y-w_*2.1);c.drawPath(p,pt(col(*cc)))
        u=t-20.45
        if 0<u<1:
            for rr in (u,u*.7):c.drawOval(skia.Rect.MakeLTRB(-.2-2.2*rr,3.9-1.2*rr,-.2+2.2*rr,3.9+1.2*rr),pt(col(.65,.95,1.,.8*(1-u)),st=1,w=.10*(1-u)+.02))
    if 36.4<t<38.6:
        y=float(np.interp(t,[36.4,37.05],[-16,0]))if t<37.05 else -.10*np.sin((t-37.05)*30)*np.exp(-(t-37.05)*12);y-=20*float(ss(38.0,38.5,t));cap(c,y);u=t-37.05
        if 0<u<.7:
            for j in range(14):an=j/14*6.283;R0=5.6+3*u;c.drawLine(R0*np.cos(an),3.6+R0*np.sin(an)*.9,(R0+1.1*(1-u))*np.cos(an),3.6+(R0+1.1*(1-u))*np.sin(an)*.9,pt(col(1,.95,.7,1-u/.7),st=1,w=.10))
    if 38.7<t<=41:
        x=float(np.interp(t,[38.7,39.1],[13,1.4]));a=float(ss(39.0,39.15,t)*(1-ss(40.25,40.5,t)));x+=1.9*np.sin((t-39.1)*13)*a+18*float(ss(40.25,40.75,t));brush(c,x,.72+.25*np.cos((t-39.1)*26)*a)
        for j in range(26):
            u=(t*1.1+j*.137)%1
            if a>0:R=.10+.13*((j*7)%5)/5;X=-4+8*((j*53)%26)/26;Y=1.2-3.2*u;c.drawCircle(X,Y,R,pt(col(.85,1,1,.30*a*(1-u))));c.drawCircle(X,Y,R,pt(col(1,1,1,.85*a*(1-u)),st=1,w=.035))
        for j,(X,Y) in enumerate(((-3.5,1.0),(2.9,.7),(4.7,3.0),(-4.9,3.4))):
            s=np.exp(-((t-40.35-j*.07)/.14)**2)*1.3
            if s>.03:
                p=skia.Path()
                for q in range(8):R=s*(1. if q%2==0 else .16);f_=p.moveTo if q==0 else p.lineTo;f_(X+R*np.cos(q*np.pi/4-np.pi/2),Y+R*np.sin(q*np.pi/4-np.pi/2))
                p.close();glow(c,X,Y,s*1.2,(.8,1,1),.6);c.drawPath(p,pt(col(1,1,1)))
    c.restore()
    if sp>0:
        for j in range(7):Y=(j*311+t*2600)%H;c.drawRect(skia.Rect.MakeLTRB(0,Y,W,Y+5+(j%3)*12),pt(col(.8,1,1,.13*sp)))
    if t<=2.0 and t>1.27:c.drawRect(skia.Rect.MakeWH(W,H),pt(col(1,.92,.85,.40*np.exp(-(t-1.27)*14))))
    o=A[...,:3].astype(np.float32);b=cv2.resize(np.maximum(o-165,0),(W//4,H//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),5)*.35+cv2.GaussianBlur(b,(0,0),18)*.35;o=o+cv2.resize(b,(W,H));o=o+GR[(i*3)%4];np.clip(o,0,255,out=o);A[...,:3]=o.astype(np.uint8);lab(c,t,M);return A[...,:3]
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[]
        for x in sys.argv[2].split(','):t0=time.time();im=frame(int(round(float(x)*30)))[...,::-1].copy();print(x,round(time.time()-t0,1),end=' ',flush=True);cv2.imwrite(f's_{x}.jpg',im,[1,93]);L.append(cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA))
        m=int(sys.argv[3])
        while len(L)%m:L.append(L[0]*0)
        cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
    else:
        a,b,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 20M -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{f}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+f,f)
