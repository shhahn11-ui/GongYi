import numpy as np,cv2,ctypes,sys,os,subprocess
from scipy.interpolate import PchipInterpolator as PI
from PIL import Image,ImageDraw,ImageFont
from tm import film
import cam as CM;from pv import alpha
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30;f0=1.55*960;f=f0*1.05;n=W*H
C=ctypes.CDLL('./warp.so');u8=np.ctypeslib.ndpointer(np.uint8);fl=np.ctypeslib.ndpointer(np.float32);cf=ctypes.c_float;ci=ctypes.c_int
C.warp.argtypes=[u8,fl,ci,ci,cf,cf,cf,cf,cf,cf,cf,fl,fl,fl];C.blend.argtypes=[fl]*6+[cf,ci,fl,fl];C.splat.argtypes=[fl,ctypes.c_void_p,ci,ci,fl,ci]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
AT=[.35,3.9,6.5,10.5,13.35,16.9,19.7,24.75,30.3,34.3,37.6];DUR=42.6
lg=np.log
# ln D (metres), start of shot = end of shot (loop)
KT=[0,3.4,6.2,9.6,11.4,13.2,14.9,16.6,18.6,21.2,24.3,24.75,27.9,30.2,33.5,37.5,DUR]
KD=[3.45e8,3.38e8,3.1e8,6e7,7e6,6e5,3.5e4,2.2e3,150,20,8.62,8.62,3.3e8,3.5e8,3.5e8,3.5e8,3.45e8]
LD=PI(KT,lg(KD))
# weight 0 = view centred on Saturn, 1 = locked on ring target ; by ln D going in, by time coming out
E0,A0,R0_=22.,0.,-28.
def pose(t):
    D=float(np.exp(LD(t)))/1e3
    if t<24.75:
        w=1-ss(lg(1.2e4),lg(3.3e5),lg(D));el,az,ro=[a+(b-a)*w for a,b in zip((E0,A0,R0_),CM.PE)];wq=1-ss(lg(3e4),lg(2.6e5),lg(D))
        el+=0*t
    else:
        w=1-ss(lg(3e2),lg(1.2e5),lg(D)) ;e1=.10+(E0-.10)*ss(30.0,34.2,t);r1=0+(R0_)*ss(30.0,34.6,t)
        el,az,ro=[a+(b-a)*w for a,b in zip((e1,A0,r1),CM.PE)];wq=1-ss(lg(3e4),lg(2.6e5),lg(D))
    az+=-7*(1-ss(0,9,t))*0
    B=CM.basis(el,az,ro);Q=CM.TG*wq
    return D,B,Q,185*(1-wq)
cache={}
PD=lambda k:.7*1.13**-k
def grade(c):
    b=cv2.GaussianBlur(cv2.resize(np.minimum(np.maximum(c-.8,0),3),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),10);c=c+cv2.resize(b,(W,H))*.30
    c=.30*np.power(np.maximum(c,1e-6)/.30,1.10);i=film(c.astype(np.float32),1.12);return i
def key(k):
    if k in cache:return cache[k]
    c,a,z=alpha(f'keys/P{k:02d}.exr' if k>=0 else f'keys/Q{-k}.exr');h,w=a.shape
    if h!=H:c,a=[cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC) for x in(c,a)];z=cv2.resize(z,(W,H),interpolation=cv2.INTER_NEAREST)
    a=np.clip(a,0,1);D=PD(k);B=CM.basis(*CM.PE);o,zz,tr=CM.saturn(CM.TG-D*B[2],B,f0,hide=(2.,12.));o=o+stars(B,f0,tr)
    i=grade(np.maximum(c,0)*1.5+o*(1-a[...,None]));i=cv2.addWeighted(i,1.35,cv2.GaussianBlur(i,(0,0),1.2),-.35,0)
    z=np.where((a>.5)&(z<1e5),z,1e6).astype(np.float32);r=(np.ascontiguousarray(i),np.ascontiguousarray(z))
    if len(cache)>3:cache.pop(next(iter(cache)))
    cache[k]=r;return r
rg=np.random.RandomState(12);NS=26000;sd=rg.normal(0,1,(NS,3));sd/=np.linalg.norm(sd,axis=1,keepdims=True);sm=.05*rg.uniform(.02,1,NS)**-.75;sm=np.minimum(sm,1.1);sc=np.array([1,1,1.])+rg.normal(0,1,NS)[:,None]*np.array([.13,.0,-.16])
def stars(B,ff,tr,sx=0,sy=0):
    q=sd@np.array(B).T;m=q[:,2]>.5;q=q[m];x=W/2+q[:,0]/q[:,2]*ff+sx;y=H/2-q[:,1]/q[:,2]*ff+sy;am=sm[m];cc=sc[m]
    P=np.stack([x,y,1.0+.5*am]+[am*cc[:,j]*.95 for j in range(3)]+[x*0],1).astype(np.float32);P=np.ascontiguousarray(P);o=np.zeros((H,W,3),np.float32);C.splat(o,None,W,H,P,len(P));return o*tr[...,None]**2
def fill(o,z):
    hole=z<0
    if hole.sum()<5:return
    m=cv2.dilate(hole.astype(np.uint8),np.ones((3,3),np.uint8));g=np.clip(np.abs(z),1,300).astype(np.float32)*(m==0);c=o*g[...,None];e=np.zeros_like(o);ww=np.zeros((H,W),np.float32)
    for s in(2,5,14,40):
        k=np.maximum(1e-3-ww,0)>0;bw=cv2.GaussianBlur(g,(0,0),s);bc=cv2.GaussianBlur(c,(0,0),s);k=(ww==0)&(bw>.05);e[k]=bc[k]/bw[k][:,None];ww[k]=1
    M=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)[...,None];M=np.maximum(M,m[...,None]);o*=1-M;o+=e*M
def particles(D,ox,oy):
    x=lg(.7/D)/lg(1.13);x=min(max(x,-5),35.9999);k=int(np.floor(x));t=x-k;L=[]
    for q in(k,k+1):
        K=key(q);Dk=PD(q)*1e3;o=np.empty((H,W,3),np.float32);zb=np.empty((H,W),np.float32);qq=np.empty((H,W),np.float32);d=D*1e3;C.warp(K[0],K[1],W,H,f0,f,Dk-d,ox*d,oy*d,ox*f,oy*f,o,zb,qq);L.append((o,qq,zb))
    o=np.empty((H,W,3),np.float32);z=np.empty((H,W),np.float32);a,b=L;C.blend(a[0],a[1],a[2],b[0],b[1],b[2],t*t*(3-2*t),n,o,z);fill(o,z);return o,np.abs(z)
# drifting ice dust, self-similar in scale
rm=np.random.RandomState(7);NM=5200;u=rm.normal(0,1,(NM,3));u/=np.linalg.norm(u,axis=1,keepdims=True);lr=rm.uniform(-7,2.2,NM);ph=rm.uniform(0,6.28,(NM,3));sz=rm.uniform(.5,1.5,NM)
def motes(o,z,D,t,a):
    d=D*1e3;q=u*np.exp(lr+lg(20))[:,None]*(1+.03*np.sin(ph+t*.5));Z=d+q[:,1];l=lr+lg(20)-lg(d);m=(Z>.12*d)&(l>-3)&(l<1.4)
    if a<=0 or not m.any():return
    q,Z,l=q[m],Z[m],l[m];x=W/2+q[:,0]*f/Z;y=H/2+q[:,2]*f/Z;df=np.abs(1-d/Z);r=1.1*sz[m]*np.minimum(d/Z,3)+df*5
    amp=58*a*ss(-3,-1.8,l)*(1-ss(.8,1.4,l))*(.55+.45*np.sin(ph[m][:,0]*3+t*2.4))*np.minimum(1,2.6/r**1.35)
    P=np.stack([x,y,r]+[amp*k for k in(1.,.97,.9)]+[Z],1).astype(np.float32);C.splat(o,z.ctypes.data,W,H,np.ascontiguousarray(P),len(P))
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc';FM='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def text(lines,size,y,path=FM,colors=None,sh=1.):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);F=ImageFont.truetype(path,size,index=1)
    for i,l in enumerate(lines):d.text((W/2,y+i*size*1.32),l,font=F,fill=(255,255,255,255) if not colors else colors[i],anchor='mm')
    a=np.array(im,np.float32);al=a[...,3:]/255;s=cv2.GaussianBlur(al[...,0],(0,0),size*.16)[...,None]*1.5+cv2.GaussianBlur(al[...,0],(0,0),size*.04)[...,None]*.6
    ys=np.where(s[...,0].max(1)>.003)[0];y0,y1=ys[0],ys[-1]+1;return y0,y1,a[y0:y1,:,:3],al[y0:y1],np.clip(s[y0:y1]*.8*sh,0,.88)
def put(o,tx,a):
    if a<=0:return
    y0,y1,c,al,s=tx;r=o[y0:y1];r*=1-s*a;r*=1-al*a;r+=c*al*a
CAP=[(3.9,2.4,["멀리서는 매끈한","원판처럼 보입니다"]),(6.5,3.7,["끝에서 끝까지,","지구를 20개 넘게 늘어놓을 크기"]),(10.5,2.7,["가까이 가면,","수많은 가는 줄로 나뉘고"]),(13.35,3.3,["더 내려가면, 그 줄마저","부서지기 시작합니다"]),(16.9,2.5,["고리의 정체는,","떠다니는 얼음 덩어리"]),(19.7,2.5,["모래알만 한 것부터","집채만 한 것까지"]),(22.25,1.65,["셀 수 없이 많습니다"]),(24.75,2.9,["그런데 두께는,","대부분 10 m 정도"]),(27.7,2.1,["옆에서 보면,","거의 사라지죠"]),(30.3,3.6,["게다가 이 얼음은, 지금도","토성으로 떨어지고 있습니다"]),(34.3,2.9,["수억 년 안에, 고리는","사라질지도 모릅니다"]),(37.6,4.1,["우리는, 고리가 있는 토성을 볼 수 있는","시대에 살고 있습니다"])]
CAPT=[(a,b,text(l,56 if max(map(len,l))<19 else 52,1478 if len(l)==2 else 1515)) for a,b,l in CAP]
HOOK=text(["토성 고리 속으로","직접 들어가면?"],122,430,FB,[(255,255,255,255),(255,221,87,255)],1.25)
LB={}
def lab(e):v=10.**e;return f'{v:,.0f} km' if e>=0 else (f'{v*1e3:g} m' if e>=-3 else f'{v*1e5:g} cm')
def bar(o,kw,a):
    e=int(np.floor(np.log10(kw*.62)));px=10.**e/kw
    for ee,al in((e,1-ss(.52,.60,px)),(e-1,ss(.53,.61,px))):
        p=10.**ee/kw*W;A=a*al
        if A<=.01:continue
        if ee not in LB:LB[ee]=text([lab(ee)],44,232)
        x0,x1=W/2-p/2,W/2+p/2;y=280;lay=np.zeros((40,W),np.uint8);sh=lambda v:int(round(v*16));cv2.line(lay,(sh(x0),sh(20)),(sh(x1),sh(20)),255,4,cv2.LINE_AA,4)
        for x in(x0,x1):cv2.line(lay,(sh(x),sh(10)),(sh(x),sh(30)),255,4,cv2.LINE_AA,4)
        m=lay[...,None].astype(np.float32)/255*A;s=cv2.GaussianBlur(lay,(0,0),5)[...,None].astype(np.float32)/255*A;r=o[y-20:y+20];r*=1-np.clip(s*.8,0,.7);r*=1-m;r+=255*m;put(o,LB[ee],A)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VG=(1-.36*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None]
rg2=np.random.RandomState(1);GR=[rg2.normal(0,1.8,(H,W,1)).astype(np.float32) for _ in range(5)]
def frame(i):
    t=i/FPS;D,B,Q,sy=pose(t);D0m=D*1e3
    ox=.010*np.sin(t*.9+.4)*ss(1000,60,D0m) if D0m<1000 else 0;oy=.008*np.sin(t*.67+1.3)*ss(1000,60,D0m) if D0m<1000 else 0
    fd=ss(31.4,37.4,t)*(1-ss(37.8,41.0,t)) if t>31 else 0
    p=ss(lg(1000),lg(1270),lg(D0m));o=None  # 1 = analytic only
    if p>0:
        hw=1-ss(lg(1300),lg(9000),lg(D0m));c,z,tr=CM.saturn(Q-D*B[2],B,f,sy=sy,fade=fd,hide=(0,0),gain=1.12);o=grade(c+stars(B,f,tr,0,sy)).astype(np.float32);z=np.minimum(z,1e9)
    if p<1:
        q,zq=particles(D,ox,oy);motes(q,zq,D,t,1-ss(200,600,D0m));o=q if o is None else o*p+q*(1-p)
    o=o*VG+GR[(i*3)%5];put(o,HOOK,(1-ss(3.4,3.8,t))+ss(DUR-.35,DUR-.03,t));bar(o,D*W/f,ss(3.9,4.4,t)*(1-ss(DUR-1.2,DUR-.5,t)))
    for a,b,tx in CAPT:
        if a-.02<=t<=a+b:put(o,tx,min(ss(a,a+.18,t),1-ss(a+b-.18,a+b,t)))
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[]
        for x in sys.argv[2].split(','):
            im=frame(int(float(x)*FPS));cv2.imwrite(f's_{x}.jpg',im[...,::-1]);L.append(cv2.resize(im,(432,768),interpolation=cv2.INTER_AREA))
        m=int(sys.argv[3])
        while len(L)%m:L.append(L[0]*0)
        cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)])[...,::-1])
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]);out=sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
