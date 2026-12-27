import numpy as np,cv2,sys,os,subprocess,skia
from cam import *
DUR=51.5;CUT=[0,5.3,9.8,15.4,36.9,41.2,46.7,DUR+1];XF=.27
YEL=(255,214,64);WH=(255,255,255);SKY=(130,235,255);GRN_=(120,255,210);RD_=(255,140,120)
Y0=.17
def p3(P,y=Y0):P=np.asarray(P,float);return np.c_[P[:,0],np.full(len(P),y) if np.isscalar(y) else y,-P[:,1]]
def morph(K,T,t):
    """꼭짓점 네 개를 시간표대로 부드럽게 옮긴다"""
    j=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-2));return mix(np.array(K[j],float),np.array(K[j+1],float),ss(T[j],T[j+1],t))
mid=lambda Q:(Q+np.roll(Q,-1,0))/2 # P(AB) Q(BC) R(CD) S(DA)
def base(s,Q,r=.024,pin=.075):
    for i in range(4):s.cap(Q[i],Q[(i+1)%4],r,0,WHT,i);s.pin(Q[i],pin)
def beads(s,M,r=.062,g=(1,1,1,1)):
    for i in range(4):
        if g[i]>.01:s.ball(M[i],r*g[i],1,BRS)
def seg(s,a,b,u,r,col):
    if u>.01 and r>.002:s.cap(a,a+(b-a)*u,r,0,col)
def links(s,M,u=(1,1,1,1),r=.036):
    """초록: 대각선 BD와 나란한 쌍, 빨강: AC와 나란한 쌍"""
    for i in range(4):seg(s,M[i],M[(i+1)%4],u[i],r,COR if i%2==0 else MINT)
def plate(s,M,k,col=AMB):s.plate(M-np.array([0,.012,0]),col,k)
K1=[[[-1.1,1.35],[-1.55,-.5],[.85,-1.55],[1.45,.1]],[[.75,1.55],[-1.5,.75],[-1.05,-1.35],[1.35,-.75]],[[-1.0,1.05],[-1.35,-1.2],[1.1,-1.5],[1.45,1.4]],[[.1,1.6],[-1.55,.2],[-.35,-1.1],[1.45,-1.35]],[[-1.35,1.4],[-.9,-1.0],[1.5,-1.3],[.6,.35]],[[-.2,1.5],[-1.5,.3],[.3,-1.5],[1.5,-.2]]]
def s1(t):
    Q=p3(morph(K1,[.1,1.15,2.1,3.1,4.2,5.6],t));M=mid(Q);s=Sc(Cam((0,0,-.12),10,.05-.03*t,1.12));base(s,Q);links(s,M);beads(s,M);plate(s,M,.92);return s,lambda cv,t:None
def eqt(cv,p,q,n,c,a,cam,sz=30):
    """같은 길이 표시: 변 가운데 빗금 n개"""
    p,q=np.array(cam.pr(p)),np.array(cam.pr(q));u=(q-p)/np.linalg.norm(q-p);v=np.array([-u[1],u[0]]);m=(p+q)/2
    for k in range(n):c0=m+u*(k-(n-1)/2)*17;line(cv,[c0-v*sz*.8,c0+v*sz*.8],c,8,a)
def par(cv,p,q,c,a,cam,sz=24):
    """나란함 표시: 변 가운데 화살촉"""
    p,q=np.array(cam.pr(p)),np.array(cam.pr(q));u=(q-p)/np.linalg.norm(q-p);v=np.array([-u[1],u[0]]);m=(p+q)/2+u*10;line(cv,[m-u*sz+v*sz,m,m-u*sz-v*sz],c,9,a)
def s2(t):
    Q=p3([[-1.15,1.3],[-1.45,-.55],[.55,-1.55],[1.5,.95]]);M=mid(Q);s=Sc(Cam((0,0,-.05),10,-.06+.02*t,1.16));base(s,Q)
    pop=lambda a:ss(a,a+.16,t)*(1+.5*np.sin(np.clip((t-a)/.4,0,1)*np.pi))
    links(s,M,[np.clip((t-2.2-.36*i)/.34,0,1) for i in range(4)]);beads(s,M,.062,[pop(.8+.26*i) for i in range(4)]);plate(s,M,.92*ss(3.6,3.85,t))
    def ov(cv,t):
        for i in range(4):
            a=ss(.8+.26*i,1.+.26*i,t)*(1-ss(2.1,2.4,t))
            if a>0:eqt(cv,Q[i],M[i],1,YEL,a,s.cam,22);eqt(cv,M[i],Q[(i+1)%4],1,YEL,a,s.cam,22)
        tx(cv,'네 변의 가운데를 이으면',(W/2,285),84,WH,ss(.3,.6,t));tx(cv,'평행사변형!',(W/2,420),128,YEL,ss(3.62,3.8,t))
    return s,ov
K3=[[[-1.15,1.3],[-1.45,-.55],[.55,-1.55],[1.5,.95]],[[.95,1.5],[-1.5,.9],[-.7,-1.4],[1.4,-1.0]],[[-.15,1.55],[-1.5,-1.3],[-.05,-.45],[1.5,-1.15]],[[.1,1.5],[-1.45,-1.35],[.12,-.35],[1.5,-1.2]]]
def s3(t):
    Q=p3(morph(K3,[0,1.05,2.2,5.8],t));M=mid(Q);s=Sc(Cam((0,0,-.02),10,.02*t-.05,1.16));base(s,Q);links(s,M);beads(s,M);plate(s,M,.92)
    def ov(cv,t):
        L=[np.linalg.norm(M[(i+1)%4]-M[i])*10 for i in range(4)];a=ss(.2,.5,t)
        for (i,k),y,c,n in (((3,1),275,GRN_,'초록 변'),((0,2),385,RD_,'빨간 변')):tx(cv,f'{n}  {L[i]:.1f} = {L[k]:.1f}',(W/2,y),86,c,a)
        b=ss(3.3,3.6,t)
        for i,j,c in ((3,0,GRN_),(1,2,GRN_),(0,1,RD_),(2,3,RD_)):
            p,q=(M[i],M[j]) if i in(0,3) else (M[j],M[i])
            par(cv,p,q,c,b,s.cam,20)
    return s,ov
QP=[[-.35,1.6],[-1.5,.12],[.35,-1.6],[1.5,-.12]]
def s4(t):
    Q=p3(QP);A,B,C_,D=Q;M=mid(Q);u=ss(3.6,4.5,t)*(1-ss(13.5,14.2,t));w=ss(13.5,14.2,t)*(1-ss(16.2,16.9,t));cam=Cam((0,0,-.05+.10*(u+w)),10,0,1.18);s=Sc(cam);base(s,Q)
    off=1-ss(1.3,1.7,t)+ss(18.6,19.1,t);links(s,M,(1,1,1,1) if off>.99 else (off,1,off,1));plate(s,M,.92*(1-ss(1.2,1.6,t)+ss(18.7,19.1,t)))
    dg=ss(1.6,2.4,t)*(1-ss(18.2,18.6,t));seg(s,B,D,dg,.030,MINT)
    up=ss(2.6,3.,t)*(1-ss(13.4,13.8,t));dn=ss(3.0,3.4,t)*(1-u)*(1-ss(17.2,17.8,t));s.plate([A,B,D],(.35,.72,1.),.70*max(up,0));s.plate([C_,B,D],(.80,.50,1.),.70*dn)
    pu=lambda a,b:1+.45*np.sin(t*9)**2*ss(a,a+.2,t)*(1-ss(b-.2,b,t));g=[pu(4.6,6.),pu(14.,14.5),pu(14.,14.5),pu(4.6,6.)];beads(s,M,.062,g)
    gh=[]
    for V0,P1,P2,a,b,c,d in ((A,M[0],M[3],6.0,7.7,10.2,11.2),(C_,M[1],M[2],14.35,15.3,15.7,16.3)):
        k=1+ss(a,b,t)-ss(c,d,t)
        if a<t<d:
            e=np.array([0,.045,0]);p,q=V0+(P1-V0)*k+e,V0+(P2-V0)*k+e;s.cap(p,q,.036,0,(.95,.62,.04));s.ball(p,.062,1,BRS);s.ball(q,.062,1,BRS);gh=[V0,p,q,ss(a,a+.3,t)*(1-ss(d-.3,d,t))]
    def ov(cv,t):
        if gh:
            for q in gh[1:3]:line(cv,[cam.pr(gh[0]),cam.pr(q)],YEL,7,.85*gh[3])
            dot_(cv,cam.pr(gh[0]),YEL,20*gh[3])
        a=ss(1.7,1.9,t)*(1-ss(2.6,2.8,t));m=cam.pr((B+D)/2);tx(cv,'대각선',(m[0],m[1]+74),58,GRN_,a)
        for i,s_ in ((0,'삼각형 ①'),(2,'삼각형 ②')):
            q=cam.pr((B+D+(M[0]+M[3] if i==0 else M[1]+M[2]))/4);tx(cv,s_,(q[0],q[1]+20),56,WH,ss(2.8+.1*i,3.+.1*i,t)*(1-ss(3.9,4.2,t)))
        tx(cv,'왜 그럴까?',(W/2,300),112,WH,ss(.15,.4,t)*(1-ss(3.7,4.,t)))
        e1=ss(6.0,6.3,t)*(1-ss(10.,10.3,t));tx(cv,'꼭짓점에서 2배로 밀면',(W/2,280),88,WH,e1);tx(cv,'대각선과 딱!',(W/2,405),104,YEL,ss(8.,8.25,t)*(1-ss(10.,10.3,t)))
        b=ss(11.0,11.3,t)*(1-ss(13.4,13.7,t))+ss(14.9,15.2,t)
        if t<13.7:par(cv,M[0],M[3],WH,ss(11.,11.3,t)*(1-ss(13.4,13.7,t)),cam);par(cv,B,D,WH,ss(11.,11.3,t)*(1-ss(13.4,13.7,t)),cam)
        z=ss(12.4,12.7,t)*(1-ss(16.3,16.6,t));tx(cv,'윗변 = 대각선의 절반',(W/2,280),88,GRN_,z);tx(cv,'아랫변 = 대각선의 절반',(W/2,400),88,GRN_,ss(15.3,15.6,t)*(1-ss(16.3,16.6,t)))
        c=ss(16.7,17.,t)
        for i,j in ((0,3),(1,2)):par(cv,M[i],M[j],WH,c,cam)
        tx(cv,'나란하고, 길이도 같다',(W/2,280),88,GRN_,c);tx(cv,'평행사변형!',(W/2,415),120,YEL,ss(18.8,19.05,t)*(1-ss(20.35,20.45,t)));tx(cv,'증명 끝!',(W/2,420),132,YEL,ss(20.45,20.6,t))
    return s,ov
def s5(t):
    u=ss(.6,2.6,t);Q=p3([[-.9,1.1],[-1.35,-.75],[.65,-1.2],[1.35,.85]],np.array([Y0+1.55*u,Y0,Y0+.0*u,Y0]));M=mid(Q);s=Sc(Cam((0,.42*u,-.05),10.2,-.25+.62*ss(0,4.6,t),1.10-.60*ss(.2,2.8,t)));base(s,Q);links(s,M);beads(s,M);plate(s,M,.92)
    def ov(cv,t):tx(cv,'입체로 비틀어도',(W/2,285),100,WH,ss(1.7,2.0,t));tx(cv,'그대로 평행사변형',(W/2,415),108,YEL,ss(2.3,2.6,t))
    return s,ov
def s6(t):
    s=Sc(Cam((-.12,.80,.1),10.8,.50-.10*t,.50-.02*t),1);Q=np.array([[-1.35,1.95,-1.05],[-1.5,.75,1.15],[1.2,1.75,1.25],[1.45,.62,-1.15]]);M=mid(Q);s.t=np.array([1,*Q.ravel()],f4)
    for i in range(4):
        o=Q[i]*np.array([1.06,0,1.06]);s.cap(o,Q[i]*np.array([1,1,1])+np.array([0,.06,0]),.028,2,(.45,.42,.38));g=Q[i]*np.array([1.42,0,1.42]);s.cap(Q[i],g,.009,0,WHT);s.cap(g,g+np.array([0,.09,0]),.02,1,BRS)
    b=[ss(1.9+.16*i,2.05+.16*i,t) for i in range(4)]
    for i in range(4):s.cap(M[i],M[i],.03+.045*b[i],3 if b[i]>.02 else 1,tuple(np.array([1.6,1.05,.42])*max(b[i],.05)) if b[i]>.02 else BRS)
    cam=s.cam
    def ov(cv,t):
        P=[cam.pr(m) for m in M];f=ss(4.0,4.3,t)
        poly(cv,P,(255,200,90),.30*f)
        for i in range(4):
            u=np.clip((t-2.62-.32*i)/.30,0,1)
            if u>0:a,b=np.array(P[i]),np.array(P[(i+1)%4]);line(cv,[a,a+(b-a)*u],(255,226,130),9)
        for i in range(4):dot_(cv,P[i],(255,240,190),13,b_[i])
        tx(cv,'비뚤게 친 타프도',(W/2,285),100,WH,ss(.3,.6,t));tx(cv,'평행사변형',(W/2,415),124,YEL,ss(4.0,4.25,t))
    b_=b;return s,ov
def s7(t):
    s=Sc(Cam((0,0,-.0),10.8,.06-.02*t,1.18))
    for i,(cx,cy,c) in enumerate(((-.92,1.02,AMB),(.92,.98,(.25,.85,1.)),(-.92,-1.02,(1.,.40,.62)),(.92,-1.0,(.45,1.,.45)))):
        K=[K1[(i+1)%6],K1[(i+3)%6],K3[2] if i==2 else K1[(i+5)%6]];Q=p3(morph(K,[-.5+.1*i,1.9+.1*i,4.0+.1*i],t))*np.array([.53,1,.53])+np.array([cx,0,-cy]);M=mid(Q);base(s,Q,.018,.052);links(s,M,r=.024);beads(s,M,.042);plate(s,M,.92,c)
    def ov(cv,t):tx(cv,'제멋대로인 모양 속에',(W/2,280),92,WH,ss(.3,.6,t));tx(cv,'숨어 있던 질서',(W/2,410),120,YEL,ss(1.6,1.9,t))
    return s,ov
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
    b=skia.TextBlob.MakeFromString(s,F);cv.drawTextBlob(b,x,y,pa((12,4,16),.75*a,sz*.16,sz*.10));cv.drawTextBlob(b,x,y,pa((24,10,30),a,sz*.10));cv.drawTextBlob(b,x,y,pa(c,a,st=0))
CAP=[(.3,1.95,["아무렇게나 그린","사각형 속에도,"]),(2.45,2.5,["반듯한 평행사변형이","숨어 있어요"]),(5.5,1.75,["네 변의 한가운데에","점을 찍고,"]),(7.4,1.3,["차례로 이으면?"]),(8.9,.7,["짠!"]),(10.,2.05,["마구 비틀어도,","움푹 파여도,"]),(12.2,1.95,["마주 보는 변은","늘 나란하고,"]),(14.2,1.1,["길이도 같죠"]),(15.6,1.0,["왜 그럴까요?"]),(16.9,2.3,["대각선으로 나누면,","삼각형 두 개"]),(19.4,1.85,["여기서 두 변의","가운데 점을,"]),(21.3,2.0,["꼭짓점에서","두 배로 밀면,"]),(23.4,1.9,["대각선과 딱 겹쳐요"]),(25.5,2.35,["그러니 이 변은,","대각선과 나란하고,"]),(27.9,1.2,["길이는 절반"]),(29.3,2.4,["아래쪽도 똑같이,","나란하고 절반"]),(31.9,2.15,["나란하고 길이까지","같은 두 변"]),(34.25,1.5,["그래서 평행사변형"]),(35.85,.95,["증명 끝"]),(37.1,1.85,["심지어, 한쪽을","들어 올려,"]),(39.,2.0,["입체로 비틀어도","그대로예요"]),(41.4,2.2,["삐뚤빼뚤하게 친","캠핑 타프도,"]),(43.75,1.55,["변의 가운데를 이으면,"]),(45.4,1.25,["평행사변형"]),(46.95,1.65,["제멋대로인 모양 속에도,"]),(48.65,2.2,["질서는 숨어 있었습니다"])]
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.40*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None]
g2=np.random.RandomState(1);GRN=[g2.normal(0,1.3,(H,W,1)).astype(f4) for _ in range(5)]
def view(k,t,q=1):
    s_,ov=SC[k](max(t-CUT[k],0));x=s_.draw(q)
    if q>1:x=cv2.resize(x,(W,H))
    s=cv2.resize(np.clip(x-.9,0,4),(W//4,H//4),interpolation=cv2.INTER_AREA);x=x+.35*cv2.resize(cv2.GaussianBlur(s,(0,0),5)*.6+cv2.GaussianBlur(s,(0,0),22)*.4,(W,H))
    im=np.clip(film(np.ascontiguousarray(x.astype(f4)),1.05)*VG,0,255).astype(np.uint8);A=np.dstack([im,np.full((H,W),255,np.uint8)]).copy()
    sf_=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);ov(sf_.getCanvas(),max(t-CUT[k],0));sf_.flushAndSubmit();del sf_;return A
def fr(i,q=1):
    t=i/FPS;k=max(j for j in range(7) if CUT[j]<=t+1e-6);A=view(k,t,q);u=(t-CUT[k])/XF
    if k and u<1:B=view(k-1,t,q);u=u*u*(3-2*u);A=np.clip(A.astype(f4)*u+B.astype(f4)*(1-u),0,255).astype(np.uint8).copy()
    s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);cv=s.getCanvas();e=1-ss(4.7,5.0,t)
    for j,(l,z,c) in enumerate((('아무렇게나 그려도',108,WH),('가운데만 이으면',108,WH),('무조건 평행사변형?',116,YEL))):tx(cv,l,(W/2,250+j*140),z,c,e)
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
