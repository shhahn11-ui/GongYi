import numpy as np,cv2,ctypes,sys,os,subprocess,json
from scipy.interpolate import PchipInterpolator
from PIL import Image,ImageDraw,ImageFont
from tm import load,film
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30;f0=1.55*960;f=f0*1.05
C=ctypes.CDLL('./warp.so');u8=np.ctypeslib.ndpointer(np.uint8);fl=np.ctypeslib.ndpointer(np.float32);cf=ctypes.c_float;ci=ctypes.c_int
C.warp.argtypes=[u8,fl,ci,ci,cf,cf,cf,cf,cf,cf,cf,fl,fl,fl];C.blend.argtypes=[fl]*6+[cf,ci,fl,fl];C.splat.argtypes=[fl,ctypes.c_void_p,ci,ci,fl,ci]
T=[0,3,5.2,6.3,9.3,11.5,13.8,15,17,20.4,23.9,25.7,28.5,31.9,33,35.7,37.2,38.6,44.8]
GG=[.03,1.3,3.6,4.9,7.6,10.2,11.9,12.75,13.2,14.3,16,18.6,20,23,24.9,28.5,33.2,34.9,35.5]
Gt=PchipInterpolator(T,GG);DUR=44.8
# scene: prefix, D0,R,n,  off (G at which D=Dref), Dref, range G
SC=dict(A=(13.5,1.6,13,0,13.5),B=(72.,1.55,19,0,13500.),D=(105.,1.5,17,12.61,105.),E=(230.,1.5,17,18.47,230.),N=(90.,1.7,6,33.2,90.))
RNG=dict(A=(-1,5.60),B=(5.38,13.12),D=(12.61,19.10),E=(18.47,25.30),Q=(24.6,99),N=(29.5,99))
UN=dict(A=1e3,B=1.,D=1e-3,E=1e-6,Q=1e-6,N=1e-12) # unit->mm
def Dof(s,G):o=SC[s];return o[4]*np.exp(-(G-o[3]))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
cache={}
def fogA(c,z,D):
    h,w=c.shape[:2];zz=np.minimum(z,90)
    j,i=np.mgrid[0:h,0:w].astype(np.float32);x=(i/w-.5)*1.125;y=(.5-j/h)*2;sx,sy=-.56,.98;r=np.hypot(x-sx,y-sy)
    warm=np.exp(-r*.95)[...,None];col=np.array([.62,.70,.55])*(1-warm)+np.array([1.7,1.22,.62])*warm
    k=(1-np.exp(-np.maximum(zz-3,0)/52))[...,None]*.62
    sky=(z>60)[...,None];c=np.where(sky,c*.8,c);o=c*(1-k)+col*k
    # god rays
    m=(np.clip((z>30).astype(np.float32),0,1)*(.35+np.exp(-r*1.1)));s=cv2.resize(m,(w//4,h//4),interpolation=cv2.INTER_AREA);hh,ww=s.shape;a=s.copy()
    cx,cy=(sx/1.125+.5)*ww,(.5-sy/2)*hh
    for q in (.985,.97,.94,.88):
        acc=np.zeros_like(a)
        for n_ in range(8):
            sc=1+(1/q-1)*n_/1.6;M=np.float32([[sc,0,cx-sc*cx],[0,sc,cy-sc*cy]]);acc+=cv2.warpAffine(a,M,(ww,hh),borderMode=cv2.BORDER_REPLICATE)
        a=acc/8
    ray=cv2.resize(cv2.GaussianBlur(a,(0,0),3),(w,h))[...,None];att=ss(.25,3,D)*.75+.25
    return o+ray*np.array([1.35,.98,.55])*.30*att*np.clip(zz/6,0.05,1)[...,None]
gainB=None
def key(s,k):
    if (s,k) in cache:return cache[(s,k)]
    p=f'keys/{s}{k:02d}.exr'
    if not os.path.exists(p):p=f'test/{s}{k:02d}.exr'
    if not os.path.exists(p):r=None
    else:
        c,z=load(p);D=SC[s][0]*SC[s][1]**-k if k<50 else dict((b,a) for a,b in AK)[k]
        if s=='D' and os.path.exists(f'keys/DZ{k:02d}.exr'):z=load(f'keys/DZ{k:02d}.exr')[1]
        if s=='A':c=fogA(c,z,D);c=.42*np.power(np.maximum(c,1e-5)/.42,1.20)*np.array([1.06,1.0,.86])*1.02
        if s=='B':
            a=np.clip((5-k)/5,0,1);g=np.array(json.load(open('gain.json'))) if os.path.exists('gain.json') else np.ones(3);c=c*(g*a+(1-a)*1.12)
        if s=='D':
            e=1-np.exp(-np.maximum(np.minimum(z,400)-D*.9,0)/70);e=e[...,None]*.75;c=(c*(1-e)+np.array([.10,.26,.09])*e)*1.12;c=.3*np.power(np.maximum(c,1e-5)/.3,1.14)
        if s=='E':
            e=(1-np.exp(-np.maximum(np.minimum(z,900)-D,0)/150))[...,None]*.85;c=(c*(1-e)+np.array([.085,.05,.20])*e)*1.35
        if s=='N':c=c*1.1
        bl=cv2.GaussianBlur(cv2.resize(np.minimum(np.maximum(c-.75,0),3),(c.shape[1]//4,c.shape[0]//4),interpolation=cv2.INTER_AREA),(0,0),9);c=c+cv2.resize(bl,(c.shape[1],c.shape[0]))*.30
        i=film(c.astype(np.float32),1.06 if s in 'AB' else 1.12)
        i=cv2.resize(i,(W,H),interpolation=cv2.INTER_CUBIC) if i.shape[0]!=H else i
        i=cv2.addWeighted(i,1.45,cv2.GaussianBlur(i,(0,0),1.3),-.45,0)
        z=np.minimum(z,D*60+3000 if s!='N' else 1e4).astype(np.float32);z=np.ascontiguousarray(z);z=cv2.medianBlur(z,5) if s in 'ADE' else z;z=cv2.resize(z,(W,H),interpolation=cv2.INTER_NEAREST) if z.shape[0]!=H else z
        r=(np.ascontiguousarray(i),np.ascontiguousarray(z))
    if len(cache)>5:cache.pop(next(iter(cache)))
    cache[(s,k)]=r;return r
n=W*H
AK=sorted([(13.5*1.6**-k,k) for k in range(13)]+[(d,50+i) for i,d in enumerate([12.3,11.2,10.2,9.3,7.6,6.8,6.0,4.7,4.1,2.6])],reverse=True)
def fill(o,z,D):
    hole=z<0
    if hole.sum()<20:return
    hole=cv2.dilate(hole.astype(np.uint8),np.ones((3,3),np.uint8))>0
    g=np.clip(np.abs(z)/D,.25,8)**2*(~hole);g=g.astype(np.float32);L=[];c=cv2.resize(o*g[...,None],(W//2,H//2),interpolation=cv2.INTER_AREA);g=cv2.resize(g,(W//2,H//2),interpolation=cv2.INTER_AREA)
    while True:
        L.append((c,g));
        if len(L)>=7:break
        sz_=((c.shape[1]+1)//2,(c.shape[0]+1)//2);c=cv2.resize(c,sz_,interpolation=cv2.INTER_AREA);g=cv2.resize(g,sz_,interpolation=cv2.INTER_AREA)
    e=L[-1][0]/np.maximum(L[-1][1],1e-6)[...,None]
    for c,g in L[-2::-1]:
        e=cv2.resize(e,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_LINEAR);k=.06;e=(c+e*k)/(g+k)[...,None]
    e=cv2.resize(e,(W,H),interpolation=cv2.INTER_LINEAR);m=cv2.GaussianBlur(hole.astype(np.float32),(0,0),1.)[...,None];m=np.maximum(m,hole[...,None]);o*=1-m;o+=e*m
def scene(s,G,ox,oy):
    D=Dof(s,G);D0,R,nk=SC[s][:3];x=np.log(D0/D)/np.log(R);x=min(max(x,-9),nk-1.0001);k=max(int(np.floor(x)),0);t=max(0,x-k)
    L=[];KD=[(k,D0*R**-k),(k+1,D0*R**-(k+1))]
    if s=='A':
        i=max(0,min(len(AK)-2,sum(a>D for a,b in AK)-1));KD=[AK[i][::-1],AK[i+1][::-1]];t=min(1,max(0,np.log(AK[i][0]/D)/np.log(AK[i][0]/AK[i+1][0])))
    for q,Dk in KD:
        K=key(s,q)
        if K is None:L.append(None);continue
        o=np.empty((H,W,3),np.float32);zb=np.empty((H,W),np.float32);qq=np.empty((H,W),np.float32)
        C.warp(K[0],K[1],W,H,f0,f,Dk-D,ox*D,oy*D,ox*f,oy*f,o,zb,qq);L.append((o,qq,zb))
    if L[0] is None and L[1] is None:return np.zeros((H,W,3),np.float32),np.full((H,W),1e9,np.float32),D
    if L[0] is None or L[1] is None:a=L[0] or L[1];return a[0],a[2],D
    o=np.empty((H,W,3),np.float32);z=np.empty((H,W),np.float32);a,b=L;w=t*t*(3-2*t)
    C.blend(a[0],a[1],a[2],b[0],b[1],b[2],w,n,o,z);(fill(o,z,D) if s!='N' else None);return o,np.abs(z),D
# self-similar motes
rm=np.random.RandomState(7);NM=5200;u=rm.normal(0,1,(NM,3));u/=np.linalg.norm(u,axis=1,keepdims=True);lr=rm.uniform(-26,3.2,NM);ph=rm.uniform(0,6.28,(NM,3));sz=rm.uniform(.5,1.6,NM)
def motes(o,z,s,D,t,ox,oy):
    unit={'A':13.5,'B':13500.,'D':105.,'E':230.,'N':1.,'Q':.5}[s];l=lr+np.log(unit)
    q=u*np.exp(l)[:,None]*(1+.05*np.sin(ph+t*.7*np.array([1,1.3,.8])));Z=D+q[:,1];m=(Z>.12*D)&(l>np.log(D)-3)&(l<np.log(D)+1.4);q=q[m];Z=Z[m]
    x=W/2+(q[:,0]-ox*D)*f/Z+ox*f;y=H/2+(q[:,2]-oy*D)*f/Z+oy*f;df=np.abs(1-D/Z);r=1.3*sz[m]*np.minimum(D/Z,3)+df*7
    c={'A':(1.,.86,.5),'B':(.9,1.,.7),'D':(.75,1.,.6),'E':(.75,.7,1.),'Q':(.5,.65,1.),'N':(1,.6,.4)}[s]
    amp={'A':150,'B':40,'D':70,'E':70,'Q':0,'N':0}[s]*ss(-3,-1.8,l[m]-np.log(D))*(1-ss(.8,1.4,l[m]-np.log(D)))*(.7+.3*np.sin(ph[m][:,0]*3+t*2))*np.minimum(1,3.2/r**1.35)
    if amp.size==0:return
    P=np.stack([x,y,r]+[amp*k for k in c]+[Z],1).astype(np.float32);C.splat(o,z.ctypes.data,W,H,np.ascontiguousarray(P),len(P))
# carbon electron density: 1s2 (Zeff 5.7) + 2s,2p (Zeff 3.2), nm
re=np.random.RandomState(3);a0=.0529;NE=150000
def samp(m,zeff,nq):return re.gamma(2*nq+1,1,m)*a0*nq/(2*zeff)
rr=np.concatenate([samp(NE//3,5.7,1),samp(NE-NE//3,3.2,2)]);ue=re.normal(0,1,(NE,3));ue/=np.linalg.norm(ue,axis=1,keepdims=True);pe=re.uniform(0,1,NE);core=np.arange(NE)<NE//3
# extra log-shell sample inside so the fly-in keeps motion (flat density resampled)
NS=5000;ls=re.uniform(np.log(2e-5),np.log(.02),NS);us=re.normal(0,1,(NS,3));us/=np.linalg.norm(us,axis=1,keepdims=True);ps=re.uniform(0,1,NS)
def cloud(G,t,ox,oy):
    D=.5*np.exp(-(G-24.6));o=np.zeros((H,W,3),np.float32)
    def draw(q,al,col,rad,amp):
        Z=D+q[:,1];m=(Z>.03*D);q,Z,al=q[m],Z[m],al[m];c=col[m] if col.ndim==2 else np.broadcast_to(col,(m.sum(),3))
        x=W/2+(q[:,0]-ox*D)*f/Z+ox*f;y=H/2+(q[:,2]-oy*D)*f/Z+oy*f;k=(x>-40)&(x<W+40)&(y>-40)&(y<H+40);r=np.clip(rad*np.minimum((D/Z)**.5,3),.9,9)[k]
        P=np.stack([x[k],y[k],r]+[(amp*al[k])*c[k][:,j]/np.maximum(r,1)**.8 for j in range(3)]+[Z[k]],1).astype(np.float32);C.splat(o,None,W,H,np.ascontiguousarray(P),len(P))
    life=(pe+t*1.1)%1;al=np.sin(np.pi*life)**2;ang=t*.25;ca,sa=np.cos(ang),np.sin(ang);q=(ue@np.array([[ca,sa,0],[-sa,ca,0],[0,0,1.]]))*rr[:,None]
    col=np.where(core[:,None],np.array([[.95,.80,1.]]),np.array([[.28,.50,1.]]));dim=1-.97*ss(26.0,28.3,G);
    if dim>0 and G<31:draw(q,al,col,1.3,70*dim)
    hz=np.exp(-(D/ .30)**-1.0*0);g=ss(24.6,25.6,G)*(1-.94*ss(26.4,28.8,G))
    yy,xx=np.mgrid[0:H:8,0:W:8].astype(np.float32);d=np.hypot(xx-W/2,yy-H/2)/f*D;hz=95*np.exp(-d/.055)[...,None]*np.array([.42,.45,1.])+22*np.exp(-d/.02)[...,None]*np.array([1,.8,1.]);o+=cv2.resize((hz*g).astype(np.float32),(W,H))
    life=(ps+t*.6)%1;rs_=np.exp(ls);v=ls-np.log(D);a2=np.sin(np.pi*life)*ss(-3,-1.5,v)*(1-ss(1,2,v))*ss(26,28,G)*(1-ss(33,34.6,G));draw(us*rs_[:,None],a2,np.array([.5,.65,1.]),1.6,120)
    # nucleus point glow
    gn=ss(25.6,29,G);rn=6+42*ss(29,34,G);o=255*(1-np.exp(-o/190));R2=max(rn,3.2e-6/D*f*1.3)
    P=np.array([[W/2,H/2,3+2*gn,255*gn,200*gn,170*gn,D],[W/2,H/2,rn*1.2,110*gn,55*gn,28*gn,D],[W/2,H/2,min(R2*4.2,620),46*gn,17*gn,9*gn,D]],np.float32)
    if G>31.5:P[0,3:6]*=float(1-ss(31.5,32.5,G))
    C.splat(o,None,W,H,P,3);return o,D
# text
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc';FM='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def text(lines,size,y,path=FM,colors=None,sh=1.):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);F=ImageFont.truetype(path,size,index=1);
    for i,l in enumerate(lines):d.text((W/2,y+i*size*1.32),l,font=F,fill=(255,255,255,255) if not colors else colors[i],anchor='mm')
    a=np.array(im,np.float32);al=a[...,3:]/255;s=cv2.GaussianBlur(al[...,0],(0,0),size*.16)[...,None]*1.5+cv2.GaussianBlur(al[...,0],(0,0),size*.04)[...,None]*.6
    ys=np.where(s[...,0].max(1)>.003)[0];y0,y1=ys[0],ys[-1]+1;return y0,y1,a[y0:y1,:,:3],al[y0:y1],np.clip(s[y0:y1]*.62*sh,0,.8)
def put(o,tx,a):
    if a<=0:return
    y0,y1,c,al,s=tx;r=o[y0:y1];r*=1-s*a;r*=1-al*a;r+=c*al*a
CAP=[(4.7,1.6,["숲속의 나뭇잎 한 장"]),(6.6,2.8,["가까이 가면,","물이 흐르는 잎맥이 보이고"]),(9.7,1.05,["더 들어가면"]),(10.75,3.25,["잎이 숨을 쉬는 작은 문,","기공이 나타납니다"]),(15.0,1.75,["그 안은 세포로 가득합니다"]),(16.75,3.75,["초록 알갱이는 빛으로","양분을 만드는 엽록체"]),(20.9,3.1,["세포 한가운데에는","설계도를 지키는 핵이 있죠"]),(25.3,2.95,["핵공을 지나면","실타래처럼 감긴 DNA"]),(28.9,3.0,["이 이중나선은","전부 원자로 이루어져 있습니다"]),(32.6,3.2,["탄소 원자 하나.","그 속은 거의 텅 비어 있고"]),(36.2,2.7,["한가운데에","아주 작은 원자핵이 있습니다"]),(39.8,4.2,["숲도, 그리고 당신도,","모두 여기서 시작됩니다"])]
CAPT=[(a,b,text(l,58,1478 if len(l)==2 else 1515)) for a,b,l in CAP]
HOOK=text(["이 숲을","원자가 보일 때까지","확대하면?"],104,560,FB,[(255,255,255,255),(255,221,87,255),(255,255,255,255)],1.25)
UL=[(1e3*10**0,'1 m')];UN_=[('m',1e3),('cm',10.),('mm',1.),('µm',1e-3),('nm',1e-6),('pm',1e-9),('fm',1e-12)]
def lab(e): # 10^e mm
    v=10.**e
    for nm,s in UN_:
        if v>=s*.999:return f'{v/s:g} {nm}'.replace('1e+03','1000')
    return ''
LB={}
def bar(o,mmw,a): # mmw: mm per full screen width
    e=int(np.floor(np.log10(mmw*.62)));px=10.**e/mmw*W;fd=1. if px<W*.62 else 0
    for ee,al in ((e,1-ss(.50,.555,px/W)),(e-1,ss(.565,.62,px/W))):
        p=10.**ee/mmw*W
        if al<=0.01 or not lab(ee) :continue
        if ee not in LB:LB[ee]=text([lab(ee)],44,232)
        x0,x1=W/2-p/2,W/2+p/2;y=280;A=a*al
        lay=np.zeros((40,W),np.uint8);sh=lambda v:int(round(v*16))
        cv2.line(lay,(sh(x0),sh(20)),(sh(x1),sh(20)),255,4,cv2.LINE_AA,4)
        for x in (x0,x1):cv2.line(lay,(sh(x),sh(10)),(sh(x),sh(30)),255,4,cv2.LINE_AA,4)
        m=lay[...,None].astype(np.float32)/255*A;s=cv2.GaussianBlur(lay,(0,0),5)[...,None].astype(np.float32)/255*A;r=o[y-20:y+20];r*=1-np.clip(s*.8,0,.7);r*=1-m;r+=255*m
        put(o,LB[ee],A)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VG=(1-.42*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None]
rg=np.random.RandomState(1);GR=[rg.normal(0,2.1,(H,W,1)).astype(np.float32) for _ in range(5)]
def frame(i):
    t=i/FPS;G=float(Gt(min(t,DUR)));sw=(1-.6*ss(38,44,t))*ss(0,2.5,t);ox=.013*np.sin(t*.9+.4)*sw;oy=.011*np.sin(t*.67+1.3)*sw
    o=np.zeros((H,W,3),np.float32);last=None
    for s in 'ABDE':
        a,b=RNG[s]
        if not(a<=G<=b):continue
        im,z,D=scene(s,G,ox,oy);motes(im,z,s,D,t,ox,oy)
        w={'A':1,'B':ss(5.38,5.60,G),'D':ss(12.61,13.12,G),'E':ss(18.47,19.10,G)}[s]
        o=im if w>=1 or last is None else o*(1-w)+im*w;last=(s,D)
    if G>24.6:
        c,D=cloud(G,t,ox,oy)
        if G>=29.5:
            nk,z,Dn=scene('N',G,ox,oy);w=ss(30.5,32.5,G);mk=cv2.GaussianBlur((z<500).astype(np.float32),(0,0),1.)[...,None];c=c*(1-mk*w)+nk*mk*w
        w=ss(24.6,25.30,G);o=o*(1-w)+c*w;last=('N' if G>=29.5 else 'Q',Dn if G>=29.5 else D)
    s,D=last;mm=D*UN[s]*W/f
    o=o*VG+GR[(i*3)%5];
    if t<.0:o*=0
    put(o,HOOK,1-ss(3.7,4.2,t))
    bar(o,mm,ss(4.3,4.9,t)*(1-ss(43.6,44.4,t)))
    for a,b,tx in CAPT:
        if a-.02<=t<=a+b:put(o,tx,min(ss(a,a+.18,t),1-ss(a+b-.18,a+b,t)))
    if t>DUR-.9:o*=1-ss(DUR-.9,DUR-.1,t)
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[]
        for x in sys.argv[2].split(','):
            im=frame(int(float(x)*FPS));cv2.imwrite(f's_{x}.jpg',im[...,::-1]);L.append(cv2.resize(im,(432,768),interpolation=cv2.INTER_AREA))
        n_=int(sys.argv[3]);
        while len(L)%n_:L.append(L[0]*0)
        cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+n_]) for i in range(0,len(L),n_)])[...,::-1])
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]);out=sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
