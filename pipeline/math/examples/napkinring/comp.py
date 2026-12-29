import numpy as np,cv2,sys,os,subprocess,skia
from cam import *
# 화면 단위 1 = 3cm (남은 높이의 절반)
AT=[.25,7.0,12.75,16.75,23.0,27.4,32.0,37.2];DUR=44.6
CUT=[0,6.75,12.5,16.55,22.85,27.2,31.85,37.0,DUR+1];XF=.27;NF=int(round(DUR*FPS))
YEL=(255,214,64);WH=(255,255,255);SKY=(120,225,255);PNK=(255,150,175);ORG=(255,170,70)
hole=lambda R:np.sqrt(max(R*R-1,0))
O=np.array
def s1(t):
    R=2.3;s=Sc(Cam((0,.75,0),13.9-.05*t,.0,.80-.008*t));s.orb((0,1,0),R,hole(R),EAR,2.2+.16*t);s.orb((0,1,0),1,0,MAN,.3)
    return s,lambda cv,t:None
def s2(t):
    R=2.3;s=Sc(Cam((0,1.45,0),17.2-.25*t,.10,.46));sp=2.4+.05*t;a0=.85
    a=a0+(hole(R)-a0)*ss(1.75,4.3,t);h=np.sqrt(R*R-a*a);up=6.5*ss(.35,1.75,t)**1.5;dr=h if t>1.6 else R
    y=np.interp(t,[0,1.6,1.75],[R,R,np.sqrt(R*R-a0*a0)]) if t<1.75 else h
    s.orb((0,y,0),R,a,EAR,sp)
    if t<1.75:s.orb((0,y+up,0),R,a0,EAR,sp+up*.6,core=1)
    cam=s.cam
    def ov(cv,t):
        k=ss(1.7,2.,t);x=-R-.0;lo,hi=O([x*1.04,0,.0]),O([x*1.04,2*h,0]);dim(cv,cam.pr(lo),cam.pr(hi),YEL,k)
        q=cam.pr((lo+hi)/2);v=2*h*3
        tx(cv,f'높이 {v:.1f}cm' if v>6.02 else '높이 6cm!',(W/2,360),124,YEL if v<6.02 else WH,k)
        tx(cv,'가운데를 뚫고',(W/2,360),104,WH,ss(.15,.4,t)*(1-ss(1.45,1.65,t)))
    return s,ov
def s3(t):
    s=Sc(Cam((0,1.75,0),18.2-.1*t,.0,.30));w=.17*np.exp(-t*1.25)*np.cos(t*4.6);w=w if t<3.3 else w*(1-ss(3.3,3.6,t));L=1.72;yb=1.55
    s.cyl((0,.10,0),1.0,.10,BRA,BRS);s.rod((0,.2,0),(0,yb,0),.12,.09,BRA,BRS);s.rod((0,yb,.0),(0,yb,.0001),.17,.17,BRA,BRS)
    d=O([np.cos(w),np.sin(w),0])*L;s.rod(tuple(O([0,yb,0])-d),tuple(O([0,yb,0])+d),.065,.065,BRA,BRS)
    n=O([-np.sin(w),np.cos(w),0]);s.rod((0,yb,.12),tuple(O([0,yb,.12])-n*.85),.04,.015,MAT,(.75,.06,.04))
    for sg,R,a,m,sp in((-1,1,0,MAN,.4),(1,1.5,hole(1.5),EAR,2.3)):
        p=O([0,yb,0])+sg*d;s.rod(tuple(p),(p[0],p[1]+.36,0),.05,.05,BRA,BRS);s.cyl((p[0],p[1]+.40,0),1.22 if sg>0 else .95,.045,BRA,BRS)
        s.orb((p[0],p[1]+.445+1,0),R,a,m,sp)
    def ov(cv,t):
        tx(cv,'같은 재료로 만들면?',(W/2,330),104,WH,ss(.1,.35,t)*(1-ss(2.25,2.45,t)));tx(cv,'딱 수평!',(W/2,345),150,YEL,ss(2.6,2.8,t))
    return s,ov
XM,XE,RE=-1.62,1.10,1.5
def pair(t,yc,hi,cam):
    s=Sc(cam);s.orb((XM,1,0),1,0,MAN,.5,yc=yc,hi=hi);s.orb((XE,1,0),RE,hole(RE),EAR,2.3,yc=yc,hi=hi);return s
def lab(cv,cam,yc,a,names=0,num=1):
    A=np.pi*(9-(3*yc)**2)
    for x,nm in((XM,'동그라미'),(XE,'도넛')):
        q=cam.pr((x,0,1.0 if x<0 else 1.5));tx(cv,nm,(cam.pr((x,1,0))[0],590),82,WH,names)
        if num:tx(cv,f'{A:.1f}cm²',(cam.pr((x,1,0))[0],1330),84,YEL,a)
def s4(t):
    yc=mix(1.02,.35,ss(1.5,2.9,t));cam=Cam((-.12,.75,0),14.4-.06*t,.0,.72);s=pair(t,yc,.62*ss(4.6,5.0,t),cam)
    def ov(cv,t):
        tx(cv,'왜 그럴까?',(W/2,360),130,WH,ss(.05,.25,t)*(1-ss(1.05,1.25,t)));tx(cv,'같은 높이에서 싹둑',(W/2,360),108,YEL,ss(1.4,1.65,t))
        q=cam.pr((XM,1,0));tx(cv,'동그라미',(q[0],600),84,WH,ss(3.0,3.2,t));tx(cv,'도넛 모양',(cam.pr((XE,1,0))[0],600),84,WH,ss(4.2,4.4,t))
    return s,ov
def s5(t):
    R=1.62;a=hole(R);yc=.55;ro=np.sqrt(R*R-yc*yc);cam=Cam((0,1.12,0),10.4,.0,.10);s=Sc(cam);s.orb((0,1,0),R,a,EAR,2.3,zc=0)
    pr=lambda x,y:cam.pr((x,1+y,.01))
    def ov(cv,t):
        k=ss(.15,.4,t);c=pr(0,0);line(cv,[pr(-R*1.02,yc),pr(R*1.02,yc)],WH,5,k*.9)
        # 바깥 원: 빗변 R, 높이 y
        k1=ss(.3,.6,t);line(cv,[pr(0,0),pr(ro,yc)],PNK,9,k1);line(cv,[pr(0,0),pr(0,yc)],WH,9,k1);line(cv,[pr(0,yc),pr(ro,yc)],YEL,12,k1)
        q=pr(ro*.42,yc*.42);tx(cv,'R',(q[0]+22,q[1]+62),70,PNK,k1);q=pr(0,yc/2);tx(cv,'y',(q[0]-36,q[1]+16),66,WH,k1)
        # 구멍: 빗변 R, 높이 3
        k2=ss(1.1,1.4,t);line(cv,[pr(0,0),pr(-a,1)],PNK,9,k2);line(cv,[pr(-a,0),pr(-a,1)],WH,9,k2);line(cv,[pr(0,0),pr(-a,0)],SKY,12,k2)
        q=pr(-a*.55,.55);tx(cv,'R',(q[0]+34,q[1]-22),70,PNK,k2);q=pr(-a,.5);tx(cv,'3',(q[0]+36,q[1]+70),70,WH,k2);dot_(cv,c,WH,11,k1)
        x0=150;f=78
        def row(y,L,al):
            F=skia.Font(TF['Black'],f);ws=[F.measureText(q) for q,_ in L];x=W/2-sum(ws)/2;r=[]
            for (q,c),w in zip(L,ws):
                if q.strip():tx(cv,q,(x+w/2,y),f,c,al)
                r.append((x,x+w));x+=w
            return r
        e1=row(235,[('큰 반지름² = ',YEL),('R²',PNK),(' − y²',WH)],k1);e2=row(355,[('구멍 반지름² = ',SKY),('R²',PNK),(' − 3²',WH)],k2)
        z=ss(2.75,3.1,t)
        for e,y in((e1,235),(e2,355)):
            if z>0:line(cv,[(e[1][0]-8,y+2),(e[1][0]-8+(e[1][1]-e[1][0]+16)*z,y-62)],(255,70,60),11,1)
        tx(cv,'빼면 넓이 = π(3² − y²)',(W/2,485),88,WH,ss(2.95,3.15,t));tx(cv,'귤 단면도 똑같다!',(W/2,612),100,YEL,ss(3.45,3.65,t))
    return s,ov
def s6(t):
    yc=.35+.0*t;yc=.30+.62*np.sin(np.clip(t-.15,0,3.0)/3.0*np.pi*2)*(1);yc=mix(yc,1.02,ss(3.05,3.5,t));cam=Cam((-.12,.75,0),14.0+.05*t,.0,.72);s=pair(t,yc,.62*(1-ss(3.1,3.3,t)),cam)
    def ov(cv,t):
        tx(cv,'어느 높이든 넓이가 같다',(W/2,350),94,WH,ss(.1,.35,t)*(1-ss(3.35,3.5,t)));tx(cv,'증명 끝!',(W/2,360),150,YEL,ss(3.55,3.7,t))
        k=ss(.1,.35,t)*(1-ss(3.05,3.2,t))
        A=np.pi*(9-(3*yc)**2)
        for x in(XM,XE):tx(cv,f'{A:.1f}cm²',(cam.pr((x,1,0))[0],600),90,YEL,k)
    return s,ov
def s7(t):
    R=1.5*np.exp(2.3*ss(.2,3.6,t));s=Sc(Cam((0,.55,-.1),14.2,.0,.78));s.orb((0,1,-R-.25),R,hole(R),EAR,2.3+.5*np.log(R));s.orb((0,1,1.45),1,0,MAN,.3+.1*t)
    def ov(cv,t):
        w=(R-hole(R))*3;k=ss(.15,.4,t)*(1-ss(2.75,2.95,t));tx(cv,f'공 지름 {R*6:.0f}cm',(W/2,215),96,WH,k);tx(cv,f'고리 두께 {w:.2f}cm',(W/2,340),108,YEL,k)
        k=ss(3.0,3.2,t);tx(cv,'지구만 하면 두께는',(W/2,215),96,WH,k);tx(cv,'0.00000007mm',(W/2,345),118,YEL,k)
    return s,ov
def s8(t):
    s=Sc(Cam((.06,.75,.15),13.3-.09*t,.30-.03*t,.50));R=1.12;h=.62;a=np.sqrt(R*R-h*h);ax=O([1,.0,-.35]);ax/=np.linalg.norm(ax);c=O([0,R,-.55]);sd=np.cross(ax,[0,1,0]);sd/=np.linalg.norm(sd)
    s.orb(tuple(c),R,a,WOOD,.7,axis=ax)
    r=np.random.RandomState(5)
    for sg,LL in((1,1.95),(-1,1.95)):
        for lay in(0,1):
            m=13 if lay==0 else 9
            for j in range(m):
                u=(j-(m-1)/2)/((m-1)/2);z=(1 if lay==0 else .62);b=c+sd*u*(.62 if lay==0 else .45);b[1]=.40+.10*u*u+.30*lay
                e=c+ax*sg*(LL-.35*lay-.30*u*u)+sd*u*1.30*z;e[1]=.17+.24*lay;col=(.80,.20,.13) if (j+2*lay)%4==2 else (.86,.83,.77)
                s.rod(tuple(b),tuple(e),.115,.165,CLO,col)
    s.orb((-1.15,.62,1.55),.62,0,MAN,.4)
    def ov(cv,t):
        tx(cv,'이름은',(W/2,290),88,WH,ss(.3,.6,t)*(1-ss(4.0,4.2,t)));tx(cv,'냅킨 고리 문제',(W/2,425),128,YEL,ss(1.8,2.05,t)*(1-ss(4.0,4.2,t)))
        tx(cv,'커 보인다고',(W/2,290),110,WH,ss(4.3,4.5,t));tx(cv,'더 많은 건 아니다',(W/2,430),122,YEL,ss(5.3,5.55,t))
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
DK=(14,40,42)
def line(cv,P,c,w,a=1):
    if a<=0 or len(P)<2:return
    q=pth(P);cv.drawPath(q,pa((0,0,0),.4*a,w+8,6));cv.drawPath(q,pa(DK,a,w+7));cv.drawPath(q,pa(c,a,w))
def dot_(cv,p,c,r,a=1):
    if a<=0 or r<=0:return
    cv.drawCircle(float(p[0]),float(p[1]),float(r)+5,pa(DK,a,st=0));cv.drawCircle(float(p[0]),float(p[1]),float(r),pa(c,a,st=0))
def dim(cv,p,q,c,a):
    if a<=0:return
    p,q=np.array(p,float),np.array(q,float);u=(q-p)/np.linalg.norm(q-p);n=np.array([-u[1],u[0]]);line(cv,[p,q],c,9,a)
    for e in (p,q):line(cv,[e-n*22,e+n*22],c,9,a)
def tx(cv,s,xy,sz,c,a,face='Black'):
    if a<=0:return
    F=skia.Font(TF[face],sz);F.setSubpixel(True);w=F.measureText(s);x=float(np.clip(xy[0]-w/2,34,max(34,W-34-w)));y=float(xy[1])
    b=skia.TextBlob.MakeFromString(s,F);cv.drawTextBlob(b,x,y+3,pa((4,20,22),.75*a,sz*.22,sz*.12));cv.drawTextBlob(b,x,y,pa(DK,a,sz*.15));cv.drawTextBlob(b,x,y,pa(c,a,st=0))
def cap_():
    L=[(0,0,1.6,["지구만 한 공을 뚫어서,"]),(0,1.6,3.8,["높이 6cm만 남기면,"]),(0,3.8,6.4,["남은 양이,","귤 한 개와 똑같아요"]),
    (1,0,1.35,["공 한가운데를 뚫고,"]),(1,1.35,3.3,["구멍을 점점 넓혀서,"]),(1,3.3,5.5,["높이 6cm만 남겨요"]),
    (2,0,1.3,["같은 재료로 만들어,"]),(2,1.3,2.45,["저울에 올리면?"]),(2,2.5,3.7,["딱, 수평!"]),
    (3,0,1.0,["왜 그럴까요?"]),(3,1.05,3.0,["같은 높이에서","잘라 볼게요"]),(3,3.1,6.0,["공은 동그라미,","고리는 도넛 모양"]),
    (4,0,1.8,["피타고라스로","넓이를 구하면,"]),(4,1.85,4.1,["공의 크기는,","싹 지워져요"]),
    (5,0,2.35,["어느 높이에서 잘라도","넓이가 같으니,"]),(5,2.4,3.45,["부피도 같죠"]),(5,3.5,4.4,["증명 끝!"]),
    (6,0,1.7,["그래서 지구만큼 커져도,"]),(6,1.7,3.8,["고리는 원자보다","얇아질 뿐,"]),(6,3.8,5.0,["양은 그대로"]),
    (7,0,3.9,["식탁 위 냅킨 고리를 닮아,","냅킨 고리 문제라고 불러요"]),(7,4.0,7.1,["커 보인다고,","더 많은 건 아니었네요"])]
    return [(AT[i]+a,AT[i]+b,l) for i,a,b,l in L]
CAP=cap_()
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.34*np.clip(((xx/W-.5)**2*1.4+(yy/H-.5)**2*1.9)/.8,0,1)**1.1)[...,None]
g2=np.random.RandomState(1);GRN=[g2.normal(0,1.1,(H,W,1)).astype(f4) for _ in range(5)]
def view(k,t,q=1):
    s_,ov=SC[k](max(t-CUT[k],0));x=s_.draw(q)
    if q>1:x=cv2.resize(x,(W,H))
    x=x*.92;s=cv2.resize(np.clip(x-1.,0,3),(W//4,H//4),interpolation=cv2.INTER_AREA);x=x+.18*cv2.resize(cv2.GaussianBlur(s,(0,0),5)*.6+cv2.GaussianBlur(s,(0,0),22)*.4,(W,H))
    im=np.clip(film(np.ascontiguousarray(x.astype(f4)),1.10)*VG,0,255).astype(np.uint8);A=np.dstack([im,np.full((H,W),255,np.uint8)]).copy()
    sf_=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);ov(sf_.getCanvas(),max(t-CUT[k],0));sf_.flushAndSubmit();del sf_;return A
def fr(i,q=1):
    t=i/FPS;k=max(j for j in range(len(SC)) if CUT[j]<=t+1e-6);A=view(k,t,q);u=(t-CUT[k])/XF
    if k and u<1:B=view(k-1,t,q);u=u*u*(3-2*u);A=np.clip(A.astype(f4)*u+B.astype(f4)*(1-u),0,255).astype(np.uint8).copy()
    s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);cv=s.getCanvas();e=1-ss(6.4,6.7,t)
    for j,(l,z,c) in enumerate((('지구만 한 공을 뚫어',98,WH),('높이 6cm만 남기면',98,WH),('귤 한 개와 같은 양?',116,YEL))):tx(cv,l,(W/2,200+j*132),z,c,e)
    for a,b,L in CAP:
        if a-.02<=t<=b:
            al=min(ss(a-.02,a+.12,t),1-ss(b-.10,b,t))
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
        a0,b0=int(sys.argv[1]),min(int(sys.argv[2]),NF);out=sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a0,b0):p.stdin.write(fr(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
