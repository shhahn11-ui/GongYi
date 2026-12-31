import numpy as np,cv2,sys,os,subprocess,skia
from cam import *
DUR=55.2;CUT=[0,5.4,13.0,38.3,43.9,51.2,DUR+1];XF=.27;NS=6
YEL=(255,214,64);WH=(255,255,255);R_=(255,112,96);Y_=(255,205,60);P_=(205,160,255)
COL=(RED,YLW,PUR);SC3=(R_,Y_,P_);TINT=((242,112,98),(248,204,80),(162,108,230))
S_=3.24;HT=S_*np.sqrt(3)/2;TRI=np.array([[0,-HT*2/3],[-S_/2,HT/3],[S_/2,HT/3]]) # A 위, B 왼쪽, C 오른쪽
WON=np.array([[.18,-1.62],[-.88,.95],[.92,.95]])
def dist(T,P):
    """세 변(BC, CA, AB)까지 거리와 수선의 발"""
    D=[];F=[]
    for i in range(3):
        a,b=T[(i+1)%3],T[(i+2)%3];u=(b-a)/np.hypot(*(b-a));f=a+u*((P-a)@u);F.append(f);D.append(np.hypot(*(P-f)))
    return np.array(D),F
def path(K,TT,t,T):
    j=int(np.clip(np.searchsorted(TT,t)-1,0,len(TT)-2));w=mix(np.array(K[j],float),np.array(K[j+1],float),ss(TT[j],TT[j+1],t));return w/w.sum()@T
def cube(s,P,k=1,yaw=.35,lit=0,y=.09):
    if k<.03:return
    x,z=P;a=.17*k;h=.135*k;u=np.array([np.cos(yaw),0,-np.sin(yaw)]);w=np.array([np.sin(yaw),0,np.cos(yaw)]);c=np.array([x,y,z])
    s.box(c+[0,h,0],(a,h,a*.82),yaw,0,WHT);s.gable(c+[0,2*h,0],(a*1.16,a*1.06),.17*k,yaw,0,(.035,.10,.22));s.box(c+u*a*.5-w*a*.35+[0,2*h+.13*k,0],(.028*k,.09*k,.028*k),yaw,0,(.50,.20,.12))
    s.box(c+w*a*.82+[0,h*.72,0],(.036*k,h*.72,.006),yaw,1,OAK)
    for g in (-1,1):s.box(c+w*a*.82+u*g*a*.62+[0,h*1.15,0],(.032*k,.036*k,.006),yaw,3,(.10,.20,.30))
    s.box(c+u*a+[0,h*1.15,0],(.006,.036*k,.05*k),yaw,3,(.10,.20,.30))
def bar(s,p,q,col,w=.042,y=.115,h=.024):
    p=np.asarray(p,float);q=np.asarray(q,float);L=np.hypot(*(q-p))
    if L>.004:c=(p+q)/2;s.box((c[0],y,c[1]),(L/2,h,w),np.arctan2(-(q-p)[1],(q-p)[0]),0,col)
def lerpbar(s,a,b,c,d,k,col,y0=.115,y1=.125,w=.042):
    """막대 ab를 길이를 지키며 cd 자리로 옮긴다"""
    a,b,c,d=(np.asarray(x,float) for x in (a,b,c,d));L=np.hypot(*(b-a));m=mix((a+b)/2,(c+d)/2,k);t0=np.arctan2(*(b-a)[::-1]);t1=np.arctan2(*(d-c)[::-1]);t1=t0+(t1-t0+np.pi)%(2*np.pi)-np.pi;t=mix(t0,t1,k);u=np.array([np.cos(t),np.sin(t)])*L/2
    bar(s,m-u,m+u,col,w,mix(y0,y1,k)+.5*np.sin(np.pi*k))
RB=np.random.RandomState(7);BU=[(RB.randint(3),RB.uniform(.07,.93),RB.uniform(.19,.25),RB.uniform(.032,.056),RB.uniform(0,1)) for _ in range(34)]
def bushes(s,T,P,F,k=1):
    for e,u,d,r,c in BU:
        a,b=T[e],T[(e+1)%3];n=np.array([-(b-a)[1],(b-a)[0]]);n/=np.hypot(*n);g=T.mean(0);n=n if n@(g-a)>0 else -n;q=a+(b-a)*u+n*d
        if dist(T,q)[0].min()<.17:continue
        m=np.hypot(*(q-P))-.30
        for f in F:v_=f-P;h=np.clip((q-P)@v_/(v_@v_+1e-9),0,1);m=min(m,np.hypot(*(q-P-v_*h))-.09)
        z=ss(0,.10,m)*k
        if z<.05:continue
        cl=mix(np.array([.05,.17,.03]),np.array([.16,.30,.05]),c)
        for dx,dz,rr in ((0,0,1),(.9,.3,.75),(-.5,.8,.7)):s.ball((q[0]+dx*r,.09+r*.55*rr,q[1]+dz*r),r*rr*z,1,cl)
RZ=1.52
def raft(s,L,z=RZ,D=None,k=None):
    s.box((0,.035,z),(L/2+.10,.035,.115),0,1,OAK)
    for g in (-1,1):s.box((g*(L/2+.030),.13,z),(.026,.10,.10),0,0,WHT)
def stack(s,D,L,z=RZ,y=.115):
    x=-L/2
    for d,c in zip(D,COL):bar(s,(x,z),(x+d,z),c,.06,y,.045);x+=d
def boat(s,x,z,yaw,t,k=1):
    y=.03+.012*np.sin(t*1.6+x);s.box((x,y,z),(.13*k,.035,.05*k),yaw,0,WHT);u=np.array([np.cos(yaw),0,-np.sin(yaw)]);s.gable(np.array([x,y+.05,z])+u*.02,(.006,.085),.26,yaw+np.pi/2,0,(1.3,1.27,1.2))
def island(t,T,P,cam,house=1,lt=DAY,dusk=0,bush=1,rods=1):
    s=Sc(cam,T,t,0,lt,dusk);D,F=dist(T,P);cube(s,P,house);bushes(s,T,P,F,bush)
    if rods:
        for i in range(3):bar(s,P,F[i],COL[i],y=.115+.002*i)
    return s,D,F
def m10(D,scale=10/HT):
    a=np.round(D*scale,1);return a
def nums(D):a=m10(D);a[2]=round(10-a[0]-a[1],1);return a
CI=lambda y=0:Cam((0,0,.13),10.4,y,1.06)
K1=[(1,1,1),(.62,.26,.22),(.2,.62,.3),(.34,.2,.66)]
def s1(t):
    P=path(K1,[-.6,1.0,2.7,4.6],t,TRI);s,D,F=island(t,TRI,P,CI(.03-.012*t));raft(s,HT);stack(s,D,HT);boat(s,-1.5,-1.25,.5+.05*t,t);return s,lambda cv,t:None
K2=[(.34,.2,.66),(1,1,1),(1,1,1),(.76,.12,.12),(.76,.12,.12),(.12,.74,.14),(.30,.16,.54),(.40,.26,.34)]
def s2(t):
    P=path(K2,[0,.9,2.1,3.0,3.3,4.6,5.8,7.4],t,TRI);s,D,F=island(t+5.4,TRI,P,CI(-.035+.01*t));raft(s,HT);stack(s,D,HT);boat(s,1.5,-1.15,2.4,t)
    def ov(cv,t):
        a=ss(.15,.45,t);n=nums(D);tx2(cv,[(f'{n[0]:.1f}',R_),(' + ',WH),(f'{n[1]:.1f}',Y_),(' + ',WH),(f'{n[2]:.1f}',P_)],(W/2,300),104,a)
        tx(cv,'= 10.0',(W/2,440),124,WH,a)
    return s,ov
PP=np.array([.40,.26,.34])
K3=[PP,PP,(.18,.30,.52),(.22,.56,.22),(.42,.26,.32),(.42,.26,.32)]
def s3(t):
    P=path(K3,[0,17.7,18.6,19.6,20.9,30],t,TRI);fly=ss(21.7,23.0,t);cam=Cam((0,0,-.10),10.4,0,1.22);h=1-ss(.7,1.2,t);s,D,F=island(t+13,TRI,P,cam,house=h,rods=0,bush=1-ss(.7,1.3,t))
    x0=TRI[0]*0+np.array([0,HT/3]);y=0
    for i in range(3): # 막대 셋을 섬의 높이 선 위로
        a=np.array([0,HT/3-y]);b=a-[0,D[i]];y+=D[i];k=ss(21.7+.28*i,22.7+.28*i,t);lerpbar(s,F[i],P,a,b,k,COL[i],.115+.002*i)
    q=lambda p,y=.12:cam.pr((p[0],y,p[1]));A,B,Ct=TRI
    mg=ss(15.7,16.2,t)*(1-ss(17.5,17.8,t))
    for i in range(3):
        k=ss(3.95+.3*i,4.2+.3*i,t)*(1-ss(21.4,21.9,t));s.fill([P,TRI[(i+1)%3],TRI[(i+2)%3]],TINT[i],.66*k)
    s.fill(TRI,(255,200,60),.80*mg)
    if h<.5:s.ball((P[0],.2,P[1]),.075*ss(.9,1.2,t)*(1-ss(21.5,21.8,t))+1e-4,0,WHT)
    def ov(cv,t):
        for i in range(3):
            u=np.clip((t-1.7-.45*i)/.45,0,1)
            if u>0:line(cv,[q(P),q(mix(P,TRI[i],u))],WH,8,1-ss(21.3,21.6,t))
        tx(cv,'왜 그럴까?',(W/2,330),124,WH,ss(.15,.4,t)*(1-ss(1.3,1.5,t)))
        tx(cv,'삼각형 세 개',(W/2,330),118,WH,ss(4.0,4.25,t)*(1-ss(5.1,5.3,t)))
        b=ss(5.4,5.7,t)*(1-ss(8.0,8.3,t))
        tx(cv,'밑변은 모두',(W/2,280),92,WH,b);tx(cv,'섬의 한 변 (같은 길이)',(W/2,405),92,YEL,b)
        for i in range(3):
            u=ss(5.5+.35*i,5.9+.35*i,t)*(1-ss(8.0,8.3,t));a_,b_=np.array(q(TRI[(i+1)%3],.05)),np.array(q(TRI[(i+2)%3],.05));line(cv,[a_,a_+(b_-a_)*max(u,1e-3)],YEL,15,u)
        c=ss(8.45,8.7,t)*(1-ss(10.4,10.7,t));tx(cv,'높이는',(W/2,280),92,WH,c);tx2(cv,[('빨강',R_),(' · ',WH),('노랑',Y_),(' · ',WH),('보라',P_)],(W/2,410),108,c)
        r=ss(8.5,8.8,t)*(1-ss(17.4,17.6,t));eg=ss(8.0,8.4,t)*(1-ss(19.5,19.9,t))
        for i in range(3):line(cv,[q(TRI[(i+1)%3],.05),q(TRI[(i+2)%3],.05)],WH,7,eg)
        for i in range(3):
            u=(P-F[i])/D[i];v_=np.array([-u[1],u[0]]);e=.19;line(cv,[q(F[i]+v_*e,.05),q(F[i]+v_*e+u*e,.05),q(F[i]+u*e,.05)],WH,6,r)
        e=1-ss(19.5,19.8,t);z=e*ss(10.9,11.2,t);tx(cv,'세 넓이의 합',(W/2,235),88,WH,z)
        tx2(cv,[('= 밑변 × (',WH),('빨',R_),('+',WH),('노',Y_),('+',WH),('보',P_),(') ÷ 2',WH)],(W/2,360),86,e*ss(12.6,12.9,t))
        tx(cv,'= 섬 전체 넓이',(W/2,485),96,YEL,e*ss(15.8,16.1,t))
        w=ss(20.0,20.3,t)*(1-ss(23.75,23.9,t));tx2(cv,[('빨강',R_),(' + ',WH),('노랑',Y_),(' + ',WH),('보라',P_)],(W/2,280),100,w);tx(cv,'늘 그대로!',(W/2,410),112,WH,w*(1-ss(21.6,21.8,t)));tx(cv,'= 섬의 높이',(W/2,410),112,YEL,w*ss(21.9,22.2,t))
        tx(cv,'증명 끝!',(W/2,360),150,YEL,ss(23.95,24.1,t))
    return s,ov
K4=[(.34,.33,.33),(.10,.45,.45),(.78,.11,.11),(.10,.62,.28),(.3,.4,.3)]
def s4(t):
    P=path(K4,[.3,1.7,3.3,4.6,6.2],t,WON);s,D,F=island(t+38,WON,P,CI(.02-.01*t));raft(s,HT);stack(s,D,HT)
    def ov(cv,t):
        a=ss(.15,.45,t);n=m10(D);tx2(cv,[(f'{n[0]:.1f}',R_),(' + ',WH),(f'{n[1]:.1f}',Y_),(' + ',WH),(f'{n[2]:.1f}',P_)],(W/2,300),104,a);tx(cv,f'= {n.sum():.1f}',(W/2,440),124,R_,a)
    return s,ov
SOIL=((.70,.42,.14),(.20,.135,.09),(.44,.085,.035));SNM=('모래','미사','점토');SCO=((255,214,120),(214,196,178),(255,140,105))
K5=[(.4,.4,.2),(.4,.4,.2),(.65,.2,.15),(.2,.6,.2),(.2,.25,.55)]
def s5(t):
    T5=TRI*.80+np.array([0,-.12]);w=lambda:None;P=path(K5,[0,3.2,4.4,5.5,6.6],t,T5);D,F=dist(T5,P);H5=HT*.80;f=D/H5
    s=Sc(Cam((0,0,.18),10.4,.03-.008*t,1.06),T5,t,1,ROOM);s.prism(T5*1.0+(T5-T5.mean(0))*.07,.0,.09,2,(.72,.66,.54))
    for i in range(3):
        a,b,c=T5[i],T5[(i+1)%3],T5[(i+2)%3]
        for k in range(1,10):s.paint([mix(a,b,k/10),mix(a,c,k/10)],(96,78,60),.007,.65)
        s.paint([a,b],(60,44,34),.016,1)
    for i in range(3):bar(s,P,F[i],SOIL[i],.034,.115,.022)
    s.ball((P[0],.17,P[1]),.085,0,RED)
    g=T5.mean(0)
    for i in range(3):
        q=T5[i]+(T5[i]-g)/np.hypot(*(T5[i]-g))*(.0 if i==0 else .0);r=.13+.20*np.sqrt(f[i]);c=T5[i]+(T5[i]-g)*(.27 if i==0 else .20)
        s.ball((c[0],-.35*r,c[1]),r,2,SOIL[i])
    x=-HT/2;s.box((0,.03,RZ),(HT/2+.05,.03,.14),0,1,OAK)
    XS=[]
    for d,c in zip(f*HT,SOIL):s.box((x+d/2,.115,RZ),(d/2,.055,.10),0,4,c);XS.append(x+d/2);x+=d
    cam=s.cam
    def ov(cv,t):
        a=ss(.2,.5,t);n=np.round(f*100).astype(int);n[2]=100-n[0]-n[1]
        tx(cv,'흙의 성분을',(W/2,250),92,WH,a);tx(cv,'점 하나로!',(W/2,375),116,YEL,ss(1.5,1.8,t))
        for i in range(3):
            q=cam.pr((XS[i],.17,RZ+.0));b=ss([.75,1.45,2.05][i],[1.0,1.7,2.3][i],t);tx(cv,SNM[i],(q[0],q[1]-52),50,SCO[i],b);tx(cv,f'{n[i]}%',(q[0],q[1]+20),50,WH,b)
    return s,ov
def s6(t):
    P=path([(.3,.45,.25),(.3,.25,.45),(.5,.25,.25)],[-.5,2.0,4.6],t,TRI);k=ss(0,3.8,t);s,D,F=island(t+51,TRI,P,Cam((0,0,.15),10.4,-.12+.03*t,1.0),lt=DUSK,dusk=1);raft(s,HT);stack(s,D,HT);boat(s,-1.45,-1.2,.4,t)
    return s,lambda cv,t:(tx(cv,'어디에 서 있어도',(W/2,290),104,WH,ss(.3,.6,t)),tx(cv,'합은 늘 같다',(W/2,425),124,YEL,ss(1.5,1.8,t)))
SC=[s1,s2,s3,s4,s5,s6]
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
def wedge(cv,pr,o,rad,a0,a1,c,a):
    if a<=0:return
    P=[pr(o)]+[pr(q) for q in arc(o,rad,a0,a1)];q=pth(P);q.close();cv.drawPath(q,pa(c,.55*a,st=0));line(cv,P[1:],c,6,a)
def dot_(cv,p,c,r,a=1):
    if a<=0 or r<=0:return
    cv.drawCircle(float(p[0]),float(p[1]),float(r)+5,pa(DK,a,st=0));cv.drawCircle(float(p[0]),float(p[1]),float(r),pa(c,a,st=0))
def dim(cv,p,q,c,a):
    if a<=0:return
    p,q=np.array(p,float),np.array(q,float);u=(q-p)/np.linalg.norm(q-p);n=np.array([-u[1],u[0]]);line(cv,[p,q],c,8,a)
    for e in (p,q):line(cv,[e-n*20,e+n*20],c,8,a)
def tx(cv,s,xy,sz,c,a,face='Black'):
    if a<=0:return
    F=skia.Font(TF[face],sz);F.setSubpixel(True);w=F.measureText(s);x=float(np.clip(xy[0]-w/2,34,W-34-w));y=float(xy[1])
    b=skia.TextBlob.MakeFromString(s,F);cv.drawTextBlob(b,x,y+3,pa((10,6,14),.75*a,sz*.22,sz*.12));cv.drawTextBlob(b,x,y,pa(DK,a,sz*.15));cv.drawTextBlob(b,x,y,pa(c,a,st=0))
def tx2(cv,L,xy,sz,a):
    F=skia.Font(TF['Black'],sz);ws=[F.measureText(s) for s,_ in L];x=xy[0]-sum(ws)/2
    for (s,c),w in zip(L,ws):
        if s.strip():tx(cv,s,(x+w/2,xy[1]),sz,c,a)
        x+=w
CAP=[(.3,2.0,["이 섬에서는","집을 어디에 지어도"]),(2.4,2.75,["세 해변까지 거리의 합이","똑같습니다"]),(5.7,2.4,["가운데에 지어도,","구석으로 옮겨도"]),(8.4,1.95,["막대 하나하나는","달라지는데,"]),(10.6,2.1,["이어 붙인 길이는","그대로죠"]),(13.2,.95,["왜 그럴까요?"]),(14.6,2.35,["집에서 세 꼭짓점으로","선을 그으면,"]),(17.0,1.3,["삼각형 세 개"]),(18.5,2.45,["밑변은 모두","섬의 한 변이라 똑같고,"]),(21.4,2.1,["높이는 바로","세 막대예요"]),(23.75,1.75,["그래서 세 넓이를","더하면,"]),(25.55,1.85,["밑변 곱하기","막대의 합,"]),(27.45,1.1,["나누기 2"]),(28.75,2.2,["그런데 이건","섬 전체의 넓이"]),(31.05,1.65,["집을 옮겨도 그대로죠"]),(32.95,1.8,["그러니 막대의 합도","그대로"]),(34.9,2.1,["정확히 섬의 높이와","같습니다"]),(37.1,.95,["증명 끝"]),(38.55,2.5,["단, 세 변의 길이가","같아야 해요"]),(41.25,2.5,["찌그러진 섬에서는,","합이 달라집니다"]),(44.2,1.35,["이 성질 덕분에,"]),(45.6,2.8,["흙 속 모래와 미사와","점토의 비율을,"]),(48.6,2.4,["삼각형 속 점 하나로","나타내요"]),(51.6,2.95,["어디에 서 있어도,","변하지 않는 것이 있습니다"])]
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.42*np.clip(((xx/W-.5)**2*1.4+(yy/H-.5)**2*1.9)/.8,0,1)**1.1)[...,None]
g2=np.random.RandomState(1);GRN=[g2.normal(0,1.1,(H,W,1)).astype(f4) for _ in range(5)]
def view(k,t,q=1):
    s_,ov=SC[k](max(t-CUT[k],0));x=s_.draw(q)
    if q>1:x=cv2.resize(x,(W,H))
    s=cv2.resize(np.clip(x-1.,0,3),(W//4,H//4),interpolation=cv2.INTER_AREA);x=x+.22*cv2.resize(cv2.GaussianBlur(s,(0,0),5)*.6+cv2.GaussianBlur(s,(0,0),22)*.4,(W,H))
    im=np.clip(film(np.ascontiguousarray(x.astype(f4)),1.08)*VG,0,255).astype(np.uint8);A=np.dstack([im,np.full((H,W),255,np.uint8)]).copy()
    sf_=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);ov(sf_.getCanvas(),max(t-CUT[k],0));sf_.flushAndSubmit();del sf_;return A
def fr(i,q=1):
    t=i/FPS;k=max(j for j in range(NS) if CUT[j]<=t+1e-6);A=view(k,t,q);u=(t-CUT[k])/XF
    if k and u<1:B=view(k-1,t,q);u=u*u*(3-2*u);A=np.clip(A.astype(f4)*u+B.astype(f4)*(1-u),0,255).astype(np.uint8).copy()
    s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);cv=s.getCanvas();e=1-ss(4.95,5.2,t)
    for j,(l,z,c) in enumerate((('집을 어디에 지어도',108,WH),('세 해변까지 거리 합이',98,WH),('똑같다고?',136,YEL))):tx(cv,l,(W/2,(205,335,490)[j]),z,c,e)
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
