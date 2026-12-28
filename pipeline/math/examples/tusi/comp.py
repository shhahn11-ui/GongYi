import numpy as np,cv2,sys,os,subprocess,skia
from cam import *
DUR=53.2;CUT=[0,3.9,10.2,19.4,22.6,43.5,49.0,DUR+1];XF=.27;NF=int(round(DUR*FPS))
YEL=(255,214,64);WH=(255,255,255);SKY=(110,225,255);GRN_=(140,255,170);PNK=(255,150,175);RD_=(255,120,100)
R=1.5;r=R/2;HU=[(.88,.05,.035),(.95,.27,.02),(.93,.60,.03),(.10,.50,.10),(.02,.45,.42),(.62,.66,.72),(.25,.07,.50),(.78,.08,.32)]
HS=[(214,52,40),(236,126,28),(232,184,40),(80,190,80),(30,190,190),(225,230,240),(160,95,215),(206,64,128)]
def outer(s):s.ring(0,0,R+.105,R+.23,0,.15,BRS,1)
def arc(c,rad,a,b,y=0,n=60):c=np.asarray(c,float);return [c+P2(rad,k)+np.array([0,y,0]) for k in np.linspace(a,b,n)]
def balls(s,th,vis=(1,)*8,rb=.098):
    """구슬 j는 각 jπ/8 홈 위를 2r·cos(θ-β)로 왕복 — 언제나 직선"""
    for j in range(8):
        if vis[j]>0:p=P2(R*np.cos(th-j*np.pi/8),j*np.pi/8);s.ball((p[0],rb*.92+(1-vis[j])*.9,p[2]),rb*min(1,.3+vis[j]),2,HU[j])
def grooves(s,vis=(1,)*8):
    for j in range(8):
        if vis[j]>0:s.groove(j*np.pi/8,R*vis[j],.072)
def s1(t):
    s=Sc(Cam((0,0,.02),10,.04-.02*t,1.12));outer(s);grooves(s);th=.5+2.3*t;balls(s,th);c=P2(r,th)
    k=ss(1.75,2.1,t)
    if k>0:s.ring(c[0],c[2],r-.035,r+.035,.05+.6*(1-k),.115+.6*(1-k),IVO)
    return s,lambda cv,t:None
def s2(t):
    ON=[.0,2.45,1.85,2.45,1.85,2.45,1.85,2.45];ON=[-9,2.75,2.3,2.75,1.72,2.75,2.3,2.75];v=[ss(a,a+.28,t) for a in ON]
    s=Sc(Cam((0,0,.02),10,-.03+.015*t,1.12));outer(s);grooves(s,v);th=.2+2.4*t;balls(s,th,v)
    k=ss(3.55,3.85,t)
    if k>0:c=P2(r,th);s.ring(c[0],c[2],r-.035,r+.035,.05+.6*(1-k),.115+.6*(1-k),IVO)
    def ov(cv,t):
        n=1 if t<1.72 else 2 if t<2.3 else 4 if t<2.75 else 8
        tx(cv,f'구슬 {n}개',(W/2,300),112,WH,ss(.1,.3,t)*(1-ss(3.5,3.7,t)));tx(cv,'원이 굴러간다!',(W/2,320),124,YEL,ss(3.9,4.1,t))
    return s,ov
def wheel(s,cx,cz,rad,rot,col=TEAL,k=.55):
    s.ring(cx,cz,rad-.085,rad,.0,.10,col,4,rot,24);s.glass(cx,cz,rad-.08,.06,k,(.45,.86,.90))
def O2(s):s.ring(0,0,R,R+.17,0,.13,BRS,1)
def roll(t):return 1.75*max(t-2.0,0)-.55*(1-np.exp(-max(t-2.0,0)*3))
def s3(t):
    be=np.radians(28);th=be+roll(t);s=Sc(Cam((0,0,.02),10,.03-.01*t,1.14));O2(s);c=P2(r,th);wheel(s,c[0],c[2],r,2*be-th);d=R*np.cos(th-be);p=P2(d,be);s.ball((p[0],.19,p[2]),.092,2,RED)
    T=np.arange(5.0,t,.02)
    if len(T):s.paint([P2(R*np.cos(roll(x)),be) for x in T]+[P2(R*np.cos(roll(t)),be)],(255,92,60),.055)
    cam=s.cam
    def ov(cv,t):
        a=ss(.3,.6,t)*(1-ss(1.95,2.2,t));e=np.array([0,.16,0]);g=P2(1,be)
        dim(cv,cam.pr(-g*R+e),cam.pr(g*R+e),YEL,a);q=cam.pr(-g*.78+e);tx(cv,'2',(q[0]-10,q[1]-36),84,YEL,a)
        b=ss(.9,1.15,t)*(1-ss(1.95,2.2,t));n=P2(1,be+np.pi/2);dim(cv,cam.pr(c-n*r+e),cam.pr(c+n*r+e),WH,b);q=cam.pr(c+n*.34+e);tx(cv,'1',(q[0]+48,q[1]+10),84,WH,b)
        tx(cv,'절반 크기 원을 굴리면',(W/2,300),92,WH,ss(.3,.6,t)*(1-ss(4.0,4.2,t)))
        tx(cv,'빨간 점이 그리는 건?',(W/2,300),96,WH,ss(4.2,4.5,t)*(1-ss(7.75,7.95,t)));tx(cv,'완벽한 직선!',(W/2,320),132,YEL,ss(8.05,8.25,t))
    return s,ov
def s4(t):
    q=R/3;w=lambda x:.3+2.55*x;s=Sc(Cam((0,0,.02),10,-.02+.02*t,1.14));O2(s);f=lambda a:P2(R-q,a)+P2(q,-2*a);th=w(t);c=P2(R-q,th);wheel(s,c[0],c[2],q,-2*th,(.72,.20,.05),.5);s.gl[5:]=(1.,.72,.50);p=f(th);s.ball((p[0],.19,p[2]),.092,2,RED)
    s.paint([f(w(x)) for x in np.arange(0,t,.015)]+[p],(255,92,60),.055)
    return s,lambda cv,t:(tx(cv,'크기가 3분의 1이면?',(W/2,300),96,WH,ss(.1,.35,t)*(1-ss(1.25,1.4,t))),tx(cv,'휘어진 곡선',(W/2,310),120,RD_,ss(1.4,1.6,t)))
TH=np.radians(52)
def s5(t):
    th=TH*ss(1.4,3.6,t)+2*np.pi*ss(17.6,20.7,t)*1.0;s=Sc(Cam((0,0,.02),10,0,1.30));O2(s);c=P2(r,th);g=.55*(1-.45*ss(3.8,4.2,t));wheel(s,c[0],c[2],r,-th,k=g);p=P2(R*np.cos(th),0);s.ball((p[0],.19,p[2]),.085,2,RED)
    L=ss(17.4,17.9,t);s.paint([P2(-R*L,0),P2(R*L,0)] if L>0 else [],(255,92,60),.05)
    cam=s.cam;e=np.array([0,.14,0]);O=np.zeros(3);T=P2(R,th);A=P2(R,0);pr=lambda q:cam.pr(np.asarray(q)+e)
    hold=1-ss(17.3,17.6,t)
    def ov(cv,t):
        tx(cv,'왜 그럴까?',(W/2,310),124,WH,ss(.1,.35,t)*(1-ss(1.3,1.5,t)))
        a=ss(1.45,1.6,t)*(1-ss(8.0,8.3,t));u=min(th,TH)
        if u>.02:line(cv,[pr(q) for q in arc(O,R+.02,0,u)],YEL,17,a);line(cv,[pr(q) for q in arc(c,r-.04,th,th-2*u)],SKY,17,a)
        b=ss(1.6,1.9,t)*(1-ss(3.75,3.95,t));tx2(cv,[('노란 길이',YEL),(' = ',WH),('하늘색 길이',SKY)],(W/2,310),88,b)
        # 각도 a, 2a
        m=ss(4.0,4.4,t)*(1-ss(8.0,8.3,t));line(cv,[pr(O),pr(A)],YEL,8,m);line(cv,[pr(O),pr(T)],YEL,8,m);m2=ss(5.0,5.4,t)*(1-ss(17.3,17.6,t))*(1-.35*ss(8.,8.3,t))
        line(cv,[pr(c),pr(T)],SKY,8,m2);line(cv,[pr(c),pr(p)],SKY,8,m2)
        wedge(cv,pr,O,.30,0,TH,YEL,ss(4.4,4.7,t)*(1-ss(8.,8.3,t)));q=pr(P2(.44,TH/2));tx(cv,'a',(q[0],q[1]+22),76,YEL,ss(4.5,4.8,t)*(1-ss(8.,8.3,t)))
        w2=ss(6.4,6.7,t)*(1-ss(17.3,17.6,t));wedge(cv,pr,c,.20,-TH,TH,SKY,w2);q=pr(c+P2(.37,0));tx(cv,'2a',(q[0]+6,q[1]+24),76,SKY,w2)
        z=1-ss(8.,8.3,t);tx(cv,'반지름이 절반이라',(W/2,290),88,WH,ss(4.2,4.5,t)*z);tx(cv,'도는 각도는 2배',(W/2,410),108,YEL,ss(6.5,6.75,t)*z)
        # 큰 원의 중심에서
        n=ss(8.6,8.9,t)*hold;dot_(cv,pr(O),GRN_,(17+7*np.sin(t*7)**2*(t<13))*n,n);tx(cv,'큰 원의 중심에서 보면',(W/2,290),88,WH,ss(8.4,8.7,t)*(1-ss(14.5,14.75,t)))
        o_=ss(10.8,11.2,t)*hold;line(cv,[pr(q) for q in arc(c,r-.0,0,2*np.pi*np.clip((t-10.7)/.9,0,1))],GRN_,7,.8*o_*(1-ss(12.6,12.9,t)))
        n2=ss(12.3,12.7,t)*hold;line(cv,[pr(O),pr(p)],GRN_,9,n2);line(cv,[pr(O),pr(T)],GRN_,9,n2)
        w3=ss(13.0,13.3,t)*hold;wedge(cv,pr,O,.30,0,TH,GRN_,w3);q=pr(P2(.44,TH/2));tx(cv,'a',(q[0],q[1]+22),76,GRN_,w3)
        tx(cv,'2a의 절반 = a',(W/2,410),108,GRN_,ss(13.1,13.4,t)*(1-ss(14.5,14.75,t)))
        y=ss(15.0,15.3,t)*(1-ss(17.3,17.6,t));tx2(cv,[('굴러간 각도',YEL),(' a',YEL)],(W/2,290),92,y);tx2(cv,[('= 빨간 점까지 각도',GRN_),(' a',GRN_)],(W/2,410),92,ss(16.,16.3,t)*(1-ss(17.3,17.6,t)))
        line(cv,[pr(q) for q in arc(O,R+.02,0,TH)],YEL,15,y)
        dot_(cv,cam.pr((p[0],.19,p[2])),(235,50,38),19,ss(3.6,3.8,t)*hold)
        k=ss(17.7,18.,t)*(1-ss(20.1,20.2,t));tx(cv,'어디까지 굴려도',(W/2,290),92,WH,k);tx(cv,'늘 같은 직선 위',(W/2,410),108,YEL,k);tx(cv,'증명 끝!',(W/2,370),140,YEL,ss(20.2,20.35,t))
    return s,ov
def s6(t):
    a=2.6*t+.6;sc=.60;Rg,rg=R*sc,r*sc;zc=1.0;s=Sc(Cam((0,.0,-.03),10.7,.34-.03*t,.98));s.ring(0,zc,Rg,Rg+.20,0,.17,BRS,1,0,60,1);c=P2(rg,a);s.ring(c[0],zc+c[2],rg,rg-.15,.015,.15,(.03,.30,.42),2,-a+np.pi,30,2)
    z=zc+Rg*np.cos(a-np.pi/2)*-1;y=.27;s.cap((0,.12,z),(0,y+.03,z),.055,1,STEEL);s.ball((0,y+.05,z),.085,2,RED);e=z-2.13;s.cap((0,y,z),(0,y,e),.036,1,STEEL)
    s.f.append([3,2,0,0,e-.10,0,.20,.13,.10,.42,*RED])  # 피스톤
    for sg in (-1,1):s.f.append([3,1,0,sg*.265,zc-2.17,0,.045,1.03,0,.36,*BRS])
    s.f.append([3,1,0,0,zc-3.24,0,.31,.05,0,.36,*BRS])
    cam=s.cam
    def ov(cv,t):tx(cv,'톱니는 빙글빙글',(W/2,285),96,WH,ss(1.4,1.7,t));tx(cv,'막대는 곧게!',(W/2,410),116,YEL,ss(3.2,3.5,t))
    return s,ov
def s7(t):
    s=Sc(Cam((0,0,.02),10-.12*t,-.25+.10*t,1.08));outer(s);th=.3+2.3*t;balls(s,th);c=P2(r,th);s.ring(c[0],c[2],r-.03,r+.03,.05,.11,IVO)
    for j in range(8):
        k=ss(.1+.16*j,.7+.16*j,t);b=j*np.pi/8
        s.paint([P2(-R*k,b),P2(R*k,b)],HS[j],.075,.95*(k>0))
    grooves(s)
    return s,lambda cv,t:(tx(cv,'둥근 것 속에도',(W/2,280),100,WH,ss(.3,.6,t)),tx(cv,'곧은 길이 있다',(W/2,412),120,YEL,ss(1.3,1.6,t)))
SC=[s1,s2,s3,s4,s5,s6,s7]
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
CAP=[(.3,3.2,["이 구슬들, 사실 전부","직선으로만 움직이고 있어요"]),(4.1,1.6,["하나만 보면,","그냥 왔다 갔다"]),(5.75,1.35,["둘, 넷, 여덟"]),(7.15,2.8,["그런데 어느새,","원이 굴러가죠"]),(10.4,3.7,["반대로, 절반 크기의 원을","큰 원 안에서 굴려 볼게요"]),(14.4,2.6,["테두리의 빨간 점은,","무엇을 그릴까요?"]),(17.1,2.05,["자로 그은 듯한, 직선!"]),(19.6,2.65,["크기가 절반이 아니면,","이렇게 휘어 버려요"]),(22.85,1.0,["왜 그럴까요?"]),(24.1,2.3,["두 원이 굴러간","길이는 똑같아요"]),(26.5,2.5,["그런데 작은 원은","반지름이 절반"]),(29.1,1.6,["그러니 각도는 두 배"]),(30.9,2.3,["이번엔 큰 원의","중심에서 볼게요"]),(33.3,1.95,["여기는 늘","작은 원 위라서,"]),(35.35,1.9,["각도가 절반으로 보여요"]),(37.5,2.45,["두 배의 절반이니,","처음 각도 그대로"]),(40.1,2.5,["그래서 점은,","늘 같은 직선 위"]),(42.7,.85,["증명 끝"]),(43.8,1.55,["이 원리로 톱니바퀴는,"]),(45.4,1.7,["빙글빙글 도는 힘을,"]),(47.15,1.65,["곧은 움직임으로 바꿔요"]),(49.2,3.1,["둥근 것 속에도,","곧은 길이 숨어 있었습니다"])]
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.42*np.clip(((xx/W-.5)**2*1.4+(yy/H-.5)**2*1.9)/.8,0,1)**1.1)[...,None]
g2=np.random.RandomState(1);GRN=[g2.normal(0,1.1,(H,W,1)).astype(f4) for _ in range(5)]
def view(k,t,q=1):
    s_,ov=SC[k](max(t-CUT[k],0));x=s_.draw(q)
    if q>1:x=cv2.resize(x,(W,H))
    s=cv2.resize(np.clip(x-1.,0,3),(W//4,H//4),interpolation=cv2.INTER_AREA);x=x+.22*cv2.resize(cv2.GaussianBlur(s,(0,0),5)*.6+cv2.GaussianBlur(s,(0,0),22)*.4,(W,H))
    im=np.clip(film(np.ascontiguousarray(x.astype(f4)),1.08)*VG,0,255).astype(np.uint8);A=np.dstack([im,np.full((H,W),255,np.uint8)]).copy()
    sf_=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);ov(sf_.getCanvas(),max(t-CUT[k],0));sf_.flushAndSubmit();del sf_;return A
def fr(i,q=1):
    t=i/FPS;k=max(j for j in range(7) if CUT[j]<=t+1e-6);A=view(k,t,q);u=(t-CUT[k])/XF
    if k and u<1:B=view(k-1,t,q);u=u*u*(3-2*u);A=np.clip(A.astype(f4)*u+B.astype(f4)*(1-u),0,255).astype(np.uint8).copy()
    s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);cv=s.getCanvas();e=1-ss(3.5,3.8,t)
    for j,(l,z,c) in enumerate((('전부 직선으로만',108,WH),('움직이는데',108,WH),('원이 굴러간다?',126,YEL))):tx(cv,l,(W/2,210+j*134),z,c,e)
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
