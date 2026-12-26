import numpy as np,cv2,sys,os,subprocess,skia
from cam import *
DUR=49.2;CUT=[0,5.3,8.1,13.1,19.7,31.9,36.5,42.5,DUR+1];XF=.27
YEL=(255,214,64);WH=(255,255,255);SKY=(130,235,255);PNK=(255,150,130)
def board(x,y,h=.66,a=3.3,seed=0):return ob(1,1,x,y+.07,0,a=a,b=.07,h=h,r=.02,col=OAK,seed=seed)
def cup(x,y):return ob(3,2,x,y+.44,0,a=.32,b=.3,col=WHT)
# ---------- 장면: (물체, 카메라, 책상, 덧그림 함수)
def s1(t,sp=.9,sh=((3,-1.3,.3,RED),(3,0,.95,CRM),(3,1.3,1.75,MUS)),x0=-1.5,D=6.5,yaw=.36,sq=0):
    th=max(t,0)*sp;R=[];w=[]
    for i,(n,x,f,c) in enumerate(sh):
        X=x+adv(n,f,th);R.append(roller(n,X,f-th,.55,c,i*3.1+1));w.append(X-x)
    H=width(sh[0][0],sh[0][2],th);B=badv(sh[0][0],sh[0][2],th);cx=float(np.mean(w));bx=x0+B
    c=cup(bx+.15,H);O=R+[board(bx,H,seed=2),c]
    if sq:
        k=th%(np.pi/2);hop=.10*max(0,np.sin(min(k*2.2,np.pi)))*(th>np.pi/2);ti=.16*np.sin(k*7)*np.exp(-k*2.5)*(th>np.pi/2)
        O.append(ob(1,1,bx+1.35,H+.14+.17+hop,0,ti,a=.17,b=.17,h=.17,col=TEA,seed=4))
        for j in range(1,int(th/(np.pi/2))+1):
            u=(th-j*np.pi/2)/sp;bj=x0+badv(4,sh[0][2],j*np.pi/2)+.15
            for q in range(7):
                a=q*2.4;px=bj+.2*np.cos(a)+(.9*np.cos(a)+.9)*u;py=1.62+(1.5+.35*np.sin(q*5.))*u-4.9*u*u*.8
                if py>.05 and u<.9:O.append(ob(4,2,px,py,.2*np.sin(a)+.5*np.sin(a)*u,a=.032+.012*np.sin(q*3.),col=(.16,.065,.025)))
    else:
        O.append(ob(1,1,bx+1.2,H+.14+.17,0,a=.17,b=.17,h=.17,col=TEA,seed=4));O.append(ob(1,1,bx+1.22,H+.14+.34+.13,0,.0,a=.13,b=.13,h=.13,col=RED,seed=6))
    cam=Cam((cx+.02,.93,0),D,yaw-.03*t,.27)
    def ov(cv,t):
        P=[(x0+badv(sh[0][0],sh[0][2],u)+.15-.36,width(sh[0][0],sh[0][2],u)+.70) for u in np.linspace(max(0,th-3.4),th,70)]
        line(cv,[cam.pr(x,y,0) for x,y in P],YEL,9)
        dot_(cv,cam.pr(*P[-1],0),YEL,13)
    return O,cam,1,ov
def s2(t):return s1(t,1.5,((4,-1.55,0.,RED),(4,0,0.,CRM),(4,1.55,0.,MUS)),-1.75,7.2,.32,1)
def s3(t):
    th=t*.8;h=.5;R=[];f=.25;xa=-.95+adv(3,f,th);xb=.95+adv(0,0,th);cx=(xa+xb)/2
    O=[roller(3,xa,f-th,h,RED,1),roller(0,xb,-th,h,MUS,2),board(-1.4+th,1,h=h,a=4.2,seed=1)];cam=Cam((cx,.80,0),5.3,-.02+.012*t,.09)
    def ov(cv,t):
        a=ss(1.6,2.0,t)
        for x in (xa,xb):
            p,q=cam.pr(x,0.02,h),cam.pr(x,.98,h);arrow(cv,p,q,YEL,a);tx(cv,'폭',(p[0]+48,(p[1]+q[1])/2+20),58,YEL,a)
        p,q=cam.pr(cx-4,0,h),cam.pr(cx+4,0,h)
        tx(cv,'둘 다 폭이 똑같다',(W/2,360),92,YEL,ss(2.0,2.4,t))
    return O,cam,1,ov
def s4(t):
    d=1.75;V=verts(3,d)+np.array([0,1.55]);g=ss(5.55,6.1,t);hz=.02+.28*g;cam=Cam((0,1.42,0),4.6,-.10+.20*ss(5.3,6.6,t),.03+.05*g);O=[]
    if g>0:O=[ob(0,0,0,1.55,0,0,a=d,h=hz,r=min(.025,hz*.8),col=RED,n=3,seed=1)]
    def ov(cv,t):
        z=hz if g>0 else 0;a=1-ss(5.9,6.4,t)*.55;P=[cam.pr(x,y,z) for x,y in V]
        for k in range(3):
            u=np.clip((t-(.9+.4*k))/.42,0,1)
            if u>0:A,B=np.array(P[k]),np.array(P[(k+1)%3]);line(cv,[A,A+(B-A)*u],WH,8,a)
        for k in range(3):
            o=ss(1.9+.35*k,2.1+.35*k,t);u=ss(3.6+.6*k,4.15+.6*k,t);A=V[(k+1)%3]-V[k];b0=np.arctan2(A[1],A[0]);arc=[cam.pr(*(V[k]+d*np.array([np.cos(b0+s),np.sin(b0+s)])),z) for s in np.linspace(0,np.pi/3*max(u,1e-3),40)]
            if 0<u<1:line(cv,[P[k],arc[-1]],SKY,6,.95);poly(cv,[P[k]]+arc,SKY,.22)
            if u>0:line(cv,arc,YEL,11,a)
            dot_(cv,P[k],SKY,17*o,a)
        m=[(P[0][i]+P[2][i])/2 for i in (0,1)]
        tx(cv,'정삼각형에',(W/2,250),92,WH,ss(.9,1.3,t));tx(cv,'호 세 개만 그리면 끝',(W/2,372),92,YEL,ss(3.6,4.,t))
    return O,cam,1,ov
def contact(f):
    """아래·위에서 닿는 곳: (꼭짓점 번호, 꼭짓점이 아래인가)"""
    V=rot(verts(3),f);l=int(np.argmin(V[:,1]));u=int(np.argmax(V[:,1]));return (l,1) if abs(V[l,1]+hgt(3,f))<1e-6 else (u,0)
def s5(t):
    th=t*.52;f=.12-th;h=.5;x=adv(3,.12,th);y=hgt(3,f);cam=Cam((x,.74,0),3.75,.0,.075)
    O=[roller(3,x,f,h,RED,1),board(-1.6+th,1,h=h,a=5.6,seed=1)]
    def ov(cv,t):
        V=rot(verts(3),f)+np.array([x,y]);k,low=contact(f);e=1-ss(11.05,11.25,t);p=lambda q:cam.pr(q[0],q[1],h)
        a1=ss(1.55,1.85,t)*e;a2=ss(4.3,4.6,t)*e;a3=ss(7.0,7.3,t)
        A=V[(k+1)%3]-V[k];b0=np.arctan2(A[1],A[0]);arc=[p(V[k]+np.array([np.cos(b0+s),np.sin(b0+s)])) for s in np.linspace(0,np.pi/3,40)];Q=V[k]+np.array([0,1. if low else -1.])
        if a2>0:poly(cv,[p(V[k])]+arc,YEL,.30*a2);line(cv,arc,YEL,12,a2)
        if a3>0:line(cv,[p(V[k]),p(Q)],WH,9,a3);m=p((V[k]+Q)/2);tx(cv,'반지름',(m[0]+(112 if True else 0),m[1]+18),54,WH,a3*e)
        dot_(cv,p(V[k]),SKY,20,ss(1.55,1.85,t));dot_(cv,p(Q),YEL,15,a2)
        yb,yt=cam.pr(x,0,h)[1]+78,cam.pr(x,1.14,h)[1]-44
        tx(cv,'꼭짓점',(p(V[k])[0],yb if low else yt),62,SKY,a1);tx(cv,'그 꼭짓점에서 그린 호',(p(Q)[0],yt if low else yb),58,YEL,a2)
        tx(cv,'왜 안 흔들릴까?',(W/2,300),104,WH,ss(.1,.4,t)*(1-ss(6.7,7.,t)))
        tx(cv,'판의 높이 = 반지름',(W/2,250),96,WH,ss(9.1,9.4,t));tx(cv,'언제나 그대로!',(W/2,376),96,YEL,ss(9.4,9.7,t)*(1-ss(11.05,11.2,t)));tx(cv,'증명 끝!',(W/2,392),128,YEL,ss(11.2,11.32,t))
    return O,cam,1,ov
def s6(t):
    sp=1.5;th=t*sp;f=.6-th;h=.5;x=adv(3,.6,th);y=hgt(3,f);cx=th*.5;cam=Cam((cx,.78,0),4.7,0,.08);O=[roller(3,x,f,h,MUS,2),board(-2.4+th,1,h=h,a=6.6,seed=3)]
    def ov(cv,t):
        P=[cam.pr(adv(3,.6,u),hgt(3,.6-u),h) for u in np.linspace(0,th,160)];line(cv,P,YEL,9);dot_(cv,P[-1],SKY,18);tx(cv,'중심',(P[-1][0]+78,P[-1][1]-26),56,SKY,1)
        tx(cv,'단, 중심은',(W/2,250),92,WH,ss(.1,.4,t));tx(cv,'오르락내리락',(W/2,372),104,YEL,ss(.4,.8,t))
    return O,cam,1,ov
def s7(t):
    d=1.35;f=.2-t*1.0;e_=.12;r,l,dn=supp(7,f,0,d),supp(7,f,np.pi,d),supp(7,f,-np.pi/2,d);x=(l-r)/2;h=.055;WAL=(.36,.185,.085);w=.17
    O=[ob(0,3,x,2*e_+dn,0,f,a=d,h=h,r=.02,col=SIL,n=7)];g=d/2+e_;Y=2*e_+d/2 # 정사각형 나무틀: 네 변에 늘 닿는다
    O+=[ob(1,1,0,e_,0,a=d/2+2*e_,b=e_,h=w,col=WAL),ob(1,1,0,2*e_+d+e_,0,a=d/2+2*e_,b=e_,h=w,col=WAL,seed=5),ob(1,1,-g,Y,0,np.pi/2,a=d/2,b=e_,h=w,r=.01,col=WAL,seed=2),ob(1,1,g,Y,0,np.pi/2,a=d/2,b=e_,h=w,r=.01,col=WAL,seed=3)]
    cam=Cam((.0,1.0,0),4.3,.16-.05*t,.10)
    def ov(cv,t):
        V=rot(verts(7,d),f)+np.array([x,2*e_+dn]);a=ss(1.9,2.3,t)
        for u in (0,np.pi/2,np.pi,-np.pi/2): # 네 변의 접점
            e=np.array([np.cos(u),np.sin(u)]);p=V@e;m=supp(7,f,u,d)+np.array([x,2*e_+dn])@e;i=int(np.argmax(p));q=V[i] if abs(p[i]-m)<1e-5 else V[int(np.argmin(p))]+e*d
            dot_(cv,cam.pr(q[0],q[1],h),YEL,15,a)
        ps,qs=cam.pr(-d/2,2*e_+d+2*e_+.13,w),cam.pr(d/2,2*e_+d+2*e_+.13,w);b=ss(3.1,3.5,t);arrow(cv,ps,qs,YEL,b);tx(cv,'폭 그대로',((ps[0]+qs[0])/2,ps[1]-38),62,YEL,b)
        tx(cv,'영국 50펜스 동전도',(W/2,250),92,WH,ss(.1,.4,t));tx(cv,'같은 원리',(W/2,372),104,YEL,ss(.4,.7,t))
    return O,cam,1,ov
def s8(t):
    O,cam,k,_=s1(t,.62,((3,-1.68,.3,RED),(5,-.56,.2,MUS),(0,.56,0,CRM),(7,1.68,.4,TEA)),-1.45,7.7,.34);O[4][7]=3.1
    def ov(cv,t):
        a=ss(3.2,3.6,t);tx(cv,'꼭 둥글 필요는',(W/2,280),108,WH,a);tx(cv,'없었다',(W/2,420),124,YEL,ss(3.7,4.1,t))
    return O,cam,1,ov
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
def line(cv,P,c,w,a=1):
    if a<=0 or len(P)<2:return
    q=pth(P);cv.drawPath(q,pa((0,0,0),.45*a,w+5,5));cv.drawPath(q,pa(c,.35*a,w*2.4,9));cv.drawPath(q,pa(c,a,w))
def poly(cv,P,c,a):q=pth(P);q.close();cv.drawPath(q,pa(c,a,st=0))
def dot_(cv,p,c,r,a=1):
    if a<=0 or r<=0:return
    cv.drawCircle(float(p[0]),float(p[1]),float(r)*1.7,pa(c,.4*a,blur=9,st=0));cv.drawCircle(float(p[0]),float(p[1]),float(r)+4,pa((10,30,28),a,st=0));cv.drawCircle(float(p[0]),float(p[1]),float(r),pa(c,a,st=0))
def arrow(cv,p,q,c,a):
    if a<=0:return
    p,q=np.array(p,float),np.array(q,float);u=(q-p)/np.linalg.norm(q-p);n=np.array([-u[1],u[0]]);line(cv,[p+u*6,q-u*6],c,9,a)
    for e,s in ((p,1),(q,-1)):line(cv,[e+u*s*34+n*22,e+u*s*5,e+u*s*34-n*22],c,9,a)
def tx(cv,s,xy,sz,c,a,face='Black'):
    if a<=0:return
    F=skia.Font(TF[face],sz);F.setSubpixel(True);w=F.measureText(s);x=float(np.clip(xy[0]-w/2,34,W-34-w));y=float(xy[1])
    b=skia.TextBlob.MakeFromString(s,F);cv.drawTextBlob(b,x,y,pa((0,14,12),.75*a,sz*.16,sz*.10));cv.drawTextBlob(b,x,y,pa((6,26,23),a,sz*.10));cv.drawTextBlob(b,x,y,pa(c,a,st=0))
CAP=[(.3,1.5,["이 세모난 굴림대는,"]),(1.8,3.35,["굴려도, 위에 놓인 판이","전혀 흔들리지 않아요"]),(5.5,2.3,["네모였다면?","이렇게 덜컹거리죠"]),(8.3,1.85,["그런데 이 통통한 세모는,"]),(10.2,2.7,["원처럼, 어디로 재도","폭이 똑같습니다"]),(13.3,1.7,["만드는 법은 간단해요"]),(15.1,2.05,["정삼각형의 꼭짓점마다,"]),(17.2,2.3,["한 변의 길이로,","호를 그리면 끝"]),(19.9,1.2,["왜 안 흔들릴까요?"]),(21.3,1.75,["한쪽엔 늘 꼭짓점이,"]),(23.1,3.4,["맞은편엔, 그 꼭짓점에서","그린 호가 닿아요"]),(26.8,2.0,["그 사이는, 언제나 반지름"]),(28.85,1.85,["그러니 높이도 항상 같죠"]),(30.8,1.0,["증명 끝"]),(32.0,1.95,["단, 중심은 오르내려서,"]),(33.95,2.35,["축을 꽂는 바퀴로는","어울리지 않아요"]),(36.7,1.9,["영국의 칠각형 동전도,"]),(38.65,1.15,["이 성질 덕분에,"]),(39.85,2.55,["어느 방향으로 재도","폭이 같습니다"]),(42.8,2.5,["전부 섞어 놓아도,","판은 평평하죠"]),(45.6,2.7,["잘 구르는 데, 꼭 둥글","필요는 없었습니다"])]
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.40*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None]
g2=np.random.RandomState(1);GRN=[g2.normal(0,1.3,(H,W,1)).astype(f4) for _ in range(5)]
def view(k,t,q=1):
    O,c,tb,ov=SC[k](max(t-CUT[k],0));x=c.draw(O,tb,q)
    if q>1:x=cv2.resize(x,(W,H))
    s=cv2.resize(np.clip(x-.9,0,4),(W//4,H//4),interpolation=cv2.INTER_AREA);x=x+.35*cv2.resize(cv2.GaussianBlur(s,(0,0),5)*.6+cv2.GaussianBlur(s,(0,0),22)*.4,(W,H))
    im=np.clip(film(np.ascontiguousarray(x.astype(f4)),1.05)*VG,0,255).astype(np.uint8);A=np.dstack([im,np.full((H,W),255,np.uint8)]).copy()
    sf_=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);ov(sf_.getCanvas(),max(t-CUT[k],0));sf_.flushAndSubmit();del sf_;return A
def fr(i,q=1):
    t=i/FPS;k=max(j for j in range(8) if CUT[j]<=t+1e-6);A=view(k,t,q);u=(t-CUT[k])/XF
    if k and u<1:B=view(k-1,t,q);u=u*u*(3-2*u);A=np.clip(A.astype(f4)*u+B.astype(f4)*(1-u),0,255).astype(np.uint8).copy()
    s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);cv=s.getCanvas();e=1-ss(4.95,5.25,t)
    for j,(l,z,c) in enumerate((('둥글지 않은데',116,WH),('굴려도 전혀',128,YEL),('안 흔들린다?',128,YEL))):tx(cv,l,(W/2,255+j*150),z,c,e)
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
