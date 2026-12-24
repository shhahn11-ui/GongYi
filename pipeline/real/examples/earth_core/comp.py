import subprocess
from drv import *
from seadrv import sea
from tm import load,film
import OpenEXR
from PIL import Image,ImageDraw,ImageFont
FPS=30;C=ctypes.CDLL('./warp.so');cp=ctypes.c_void_p
C.warp.argtypes=[ctypes.c_void_p]*2+[ci,ci]+[cf]*7+[fl,fl,fl];C.splat.argtypes=[fl,cp,ci,ci,fl,ci]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lg=np.log
AT=[.35,4.95,8.85,11.9,16.35,18.9,23.3,27.5,33.45,37.45,42.0];DUR=45.4;TB=40.35  # TB: burst through the sea
PZ=PI([0,1.6,2.8,3.5,4.1,5.2,7.0,8.6,10.6,11.8,14,16.2,18.6,20,22.6,23.6,24.6,27.2,29.0,30.3,31.6,33.2,34.6,36.9,37.7,38.5,39.4,40.35],
      [-4.02,-3.75,-2.75,-1.25,.35,3.6,8.2,11.3,14.3,17.0,22.0,26.6,30.9,34.0,41.0,45.0,49.5,58.0,65.0,70.6,73.3,76.2,77.9,79.7,82.5,95.0,132.,157.6])
LF=ss
def cam(t):
    s=float(PZ(t));k=ss(3.2,5,t);R_=min(float(np.interp(s if s<79 else 158-s,S,R)),2.2) if s>0 else 1
    x=.07*np.sin(t*.7+.5)*(.22+1.05*k*R_);y=.08*np.cos(t*.53)*(.22+1.05*k*R_)
    q=ss(23.8,26,t)*(1-ss(28.5,30.2,t));lx=.030*np.sin(t*.61+1)*k+.10*q*np.sin(t*.9);ly=.035*np.sin(t*.47+2)*k-.05*q
    roll=(.10*(t-3.2)+.18*np.sin(t*.33))*k;return x,y,s,lx,ly,roll,R_
def lamp(t,s,R_):
    if s<-.2:return 0.,[0,0,0],[1,1,1]
    I=2.9*R_**1.35*ss(-.1,1.6,s);
    if s>43:I*=1-.75*ss(43,49,s)
    a=.35+t*.10;o=[.40*R_*np.cos(a+2.4),.40*R_*np.sin(a+2.4),.40];return I,o,[1.,.93,.83]
def add(o,P,z=None):
    P=np.ascontiguousarray(np.asarray(P,f4))
    if len(P):C.splat(o,None if z is None else z.ctypes.data,W,H,P,len(P))
# meadow keys
class Key:pass
def loadk(n):
    p=f'keys/G{n:.3f}.exr';q=Key();q.D=n;c,z=load(p);f=OpenEXR.File(p,separate_channels=True);ch={k:v for u in f.parts for k,v in u.channels.items()};a=[ch[k].pixels for k in ch if 'Combined' in k and k.endswith('.A')][0].astype(f4)
    zz=np.where((a>.35)&(z<1e4),z,1e6).astype(f4);q.c=c;q.a=a;q.z=np.ascontiguousarray(zz);return q
GK=sorted([float(f[1:-4]) for f in os.listdir('keys') if f.startswith('G')],reverse=True);KC={}
def wk(D,x,y,n):
    if n not in KC:KC[n]=loadk(n)
    k=KC[n];o=[]
    zb=np.zeros((H,W),f4);q=np.zeros((H,W),f4);r=[]
    if not hasattr(k,'u8'): # warp takes u8: pack sqrt-coded radiance and alpha
        k.sc=6.;k.u8=np.ascontiguousarray((np.sqrt(np.clip(k.c/k.sc,0,1))*255+.5).astype(np.uint8));k.a8=np.ascontiguousarray(np.repeat((np.clip(k.a,0,1)*255).astype(np.uint8)[...,None],3,2))
    for im in (k.u8,k.a8):
        e=np.zeros((H,W,3),f4);C.warp(im.ctypes.data,k.z.ctypes.data,W,H,F0,F0,k.D-D,x,y,0,0,e,zb,q);r.append(e)
    return (r[0]/255)**2*k.sc,r[1][...,:1]/255,q[...,None],zb
def meadow(c,s,x,y,sm):
    D=-s
    if D<=.12:return c
    hi=[n for n in GK if n>=D-1e-6];lo=[n for n in GK if n<D-1e-6];A=wk(D,x,y,hi[-1] if hi else GK[0])
    if lo and hi:
        n1,n0=lo[0],hi[-1];B=wk(D,x,y,n1);t=(n0-D)/(n0-n1);t=ss(.0,1,t);wa,wb=(1-t)*A[2]+1e-5,t*B[2]+1e-6;g=(A[0]*wa+B[0]*wb)/(wa+wb);a=(A[1]*wa+B[1]*wb)/(wa+wb)
    else:g,a=A[0],A[1]
    a=a*sm;return c*(1-a)+g*(sm if np.isscalar(sm) else sm)
# motes drifting in the shaft
rm=np.random.RandomState(7);NMO=1500;mo=np.stack([rm.uniform(0,6.283,NMO),np.sqrt(rm.uniform(.02,.72,NMO)),rm.uniform(0,9,NMO),rm.uniform(.5,1.6,NMO),rm.uniform(0,6.28,NMO)],1)
def basis(lx,ly,ro):
    fw=np.array([lx,ly,1]);fw/=np.linalg.norm(fw);rt=np.array([fw[2],0,-fw[0]]);rt/=np.linalg.norm(rt);dn=np.cross(fw,rt);cr,sr=np.cos(ro),np.sin(ro);return fw,rt*cr+dn*sr,-rt*sr+dn*cr
def motes(o,z,t,c,a):
    x,y,s,lx,ly,ro,R_=c;fw,A_,B_=basis(lx,ly,ro);d=(mo[:,2]-s)%9+.12;an=mo[:,0]+.05*t;r=mo[:,1]*R_;P=np.stack([r*np.cos(an)+.04*np.sin(t*.7+mo[:,4])-x,r*np.sin(an)+.04*np.cos(t*.6+mo[:,4])-y,d],1);Z=P@fw;m=(Z>.12)&(s+d>.2);P,Z=P[m],Z[m];q=mo[m]
    px=W/2+P@A_/Z*F0;py=H/2+P@B_/Z*F0;rr=np.clip(.0022*q[:,3]/Z*F0,.8,7);am=a*(.8/rr)**.6*np.exp(-Z/4)*(.55+.45*np.sin(t*2+q[:,4]*5));col=np.array([1.,.92,.8]) if s<44 else np.array([2.6,1.05,.30]);add(o,np.concatenate([np.stack([px,py,rr],1),am[:,None]*col,Z[:,None]],1),z)
def bloom(c,k):
    s=cv2.resize(np.maximum(c-.9,0),(W//4,H//4),interpolation=cv2.INTER_AREA);s=np.minimum(s,14);b=cv2.GaussianBlur(s,(0,0),4)*.5+cv2.GaussianBlur(s,(0,0),16)*.3+cv2.GaussianBlur(s,(0,0),50)*.2;return c+k*cv2.resize(b,(W,H))
def aa(im): # soften stair-steps along strong edges only
    l=im@np.array([.3,.6,.1],f4);gx=cv2.Sobel(l,cv2.CV_32F,1,0);gy=cv2.Sobel(l,cv2.CV_32F,0,1);e=np.clip((np.hypot(gx,gy)-40)/200,0,1)[...,None];return im*(1-e*.75)+cv2.GaussianBlur(im,(0,0),.85)*e*.75
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc';FM='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def text(lines,size,y,path=FM,colors=None,sh=1.,cx=W/2):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);F=ImageFont.truetype(path,size,index=1)
    for i,l in enumerate(lines):d.text((cx,y+i*size*1.32),l,font=F,fill=(255,255,255,255) if not colors else colors[i],anchor='mm')
    a_=np.array(im,f4);al=a_[...,3:]/255;s=cv2.GaussianBlur(al[...,0],(0,0),size*.16)[...,None]*1.6+cv2.GaussianBlur(al[...,0],(0,0),size*.04)[...,None]*.7
    ys=np.where(s[...,0].max(1)>.003)[0];y0,y1=ys[0],ys[-1]+1;return y0,y1,a_[y0:y1,:,:3],al[y0:y1],np.clip(s[y0:y1]*.85*sh,0,.9)
def put(o,tx,a_):
    if a_<=0:return
    y0,y1,c_,al,s=tx;r=o[y0:y1];r*=1-s*a_;r*=1-al*a_;r+=c_*al*a_
Dn=[4.11,3.67,2.28,3.94,1.97,3.72,3.64,5.35,3.38,4.22,2.53]
CAP=[(4.95,1.35,["약 12km."]),(6.35,2.35,["인간이 판 가장 깊은 구멍의 끝"]),(8.85,2.6,["중심까지는, 아직 0.2%"]),(11.9,2.1,["맨틀은 붉은 용암이 아니라,"]),(14.05,2.1,["초록빛 단단한 돌입니다"]),(16.35,2.2,["다이아몬드도,","이쯤에서 태어나죠"]),(18.9,1.85,["더 내려가면, 파란 돌"]),(20.8,2.2,["그 안엔 물까지","갇혀 있어요"]),(23.3,1.35,["2,900km"]),(24.7,2.5,["여기서부턴, 쇳물의 바다"]),(27.5,1.7,["그 속의 단단한 쇠공"]),(29.25,1.9,["태양 표면만큼 뜨겁지만,"]),(31.2,1.95,["짓눌려서 녹지 못하죠"]),(33.45,1.2,["그리고 정중앙"]),(34.7,2.4,["여기선, 몸무게가 0이 됩니다"]),(37.45,1.25,["그대로 뚫고 나가면,"]),(38.75,1.4,["서울의 정반대편,"]),(40.2,1.6,["남대서양 바다입니다"]),(42.0,3.1,["이 모든 게, 지금","당신의 발밑에 있습니다"])]
CAPT=[(a,b,text(l,60,1478 if len(l)==2 else 1515)) for a,b,l in CAP]
HOOK=text(["지금 발밑을","지구 중심까지","파고 내려가면?"],124,262,FB,[(255,255,255,255),(255,221,87,255),(255,255,255,255)],1.2)
KD=PI([3.9,5.0,6.6,8.2,11.0,11.9,13.5,16.2,18.6,20.5,22.6,23.5,25.5,27.4,28.9,30.1,33.0,35.0],[0,2.5,8,12.2,12.6,35,80,155,240,520,660,2890,3300,4200,5000,5150,6000,6371])
FN={}
def gauge(o,t):
    a=ss(4.35,4.7,t)*(1-ss(37.0,37.5,t))
    if a<=0:return
    d=float(KD(min(t,35.)));nm='지각' if d<35 else '맨틀' if d<2890 else '외핵' if d<5150 else '내핵'
    v=f'{d:.1f}' if d<20 else (f'{d:.0f}' if d<1000 else f'{int(d):,}');im=Image.new('RGBA',(W,190),(0,0,0,0));g=ImageDraw.Draw(im)
    f1=FN.setdefault(1,ImageFont.truetype(FB,66,index=1));f2=FN.setdefault(2,ImageFont.truetype(FM,38,index=1));f3=FN.setdefault(3,ImageFont.truetype(FM,32,index=1))
    g.text((W/2,48),f'깊이 {v} km',font=f1,fill=(255,255,255,255),anchor='mm');x0,x1=170,W-170;y=122;g.line((x0,y,x1,y),fill=(255,255,255,120),width=6);x=x0+(x1-x0)*d/6371;g.line((x0,y,x,y),fill=(255,221,87,255),width=8);g.ellipse((x-12,y-12,x+12,y+12),fill=(255,221,87,255))
    g.text((x0,y+40),'땅 위',font=f3,fill=(255,255,255,230),anchor='mm');g.text((x1,y+40),'지구 중심',font=f3,fill=(255,255,255,230),anchor='mm')
    if 1:g.text((min(max(x,x0+130),x1-165),y+40),nm,font=f2,fill=(255,221,87,255),anchor='mm')
    q=np.array(im,f4);al=q[...,3:]/255;s=np.clip(cv2.GaussianBlur(al[...,0],(0,0),9)[...,None]*1.5+cv2.GaussianBlur(al[...,0],(0,0),2.5)[...,None]*.6,0,.75);r=o[205:395];r*=1-s*a;r*=1-al*a;r+=q[...,:3]*al*a
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.34*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None];rho=np.hypot((xx-W/2)/F0,(yy-H/2)/F0)
g2=np.random.RandomState(1);GR=[g2.normal(0,1.8,(H,W,1)).astype(f4) for _ in range(5)]
# rising bubbles / spray
rb=np.random.RandomState(5);NB=700;bu=np.stack([rb.uniform(0,6.283,NB),rb.uniform(.08,1.,NB)**.6,rb.uniform(0,1,NB),rb.uniform(.4,1.6,NB)],1)
NS=1500;sp=np.concatenate([rb.normal(0,1,(NS,2))*[.34,.34],rb.uniform(1.5,8.,(NS,1)),rb.uniform(.4,1.7,(NS,1)),rb.uniform(0,.30,(NS,1))],1)
def under(t):
    # looking up from below: Snell window with ripples, sun shafts
    u=t-TB;D=max(.12,-u*16);X=(xx-W/2)/F0;Y=(yy-H/2)/F0;r=np.hypot(X,Y);px,py=X*D,Y*D
    def h(a,b):return np.sin(a*2.1+t*3+1.3*np.sin(b*1.7+t*2))+.6*np.sin(b*3.3-t*3.7+a*1.9)+.35*np.sin(a*6.1+b*5.3+t*5)
    n=h(px,py)*.35;rr=r+.05*n;win=ss(.72,.52,rr);sun=np.exp(-((X-.05+.05*n)**2+(Y+.10+.05*n)**2)/(.012+.01*D/6));an=np.arctan2(Y+.10,X-.05);ray=(.5+.5*np.sin(an*9+t*1.3+np.sin(an*4-t)))*(.5+.5*np.sin(an*23-t*2.1))
    dp=np.exp(-D*.20);c=np.zeros((H,W,3),f4);b0=np.array([.012,.16,.24]);b1=np.array([.30,.95,1.05]);w=(win*(.72+.28*n))[...,None];c+=b0*(.4+.8*dp)+b1*w*(.25+.85*dp)*1.1+np.array([5.,4.6,3.4])*sun[...,None]*(.25+.9*dp)+np.array([.35,.75,.8])*(ray*np.exp(-r*2.2))[...,None]*.55*dp
    P=[];d=(bu[:,2]-t*1.1)%1*6+.15;x=bu[:,1]*np.cos(bu[:,0])*2.2;y=bu[:,1]*np.sin(bu[:,0])*3.4;m=d<max(D,.3);d,x,y,q=d[m],x[m],y[m],bu[m,3];R_=np.clip(.010*q/d*F0,1,26);px,py=W/2+x/d*F0,H/2+y/d*F0;add(c,np.stack([px,py,R_,.10+0*d,.22+0*d,.24+0*d,d],1));add(c,np.stack([px-R_*.3,py-R_*.35,R_*.28,.8+0*d,.95+0*d,.95+0*d,d],1));return c.astype(f4)
def above(t):
    u=t-TB;z=1.4+42*(1-np.exp(-u*.55))*ss(0,.8,u)+.0;p=1.52-1.58*ss(.15,2.1,u);ro=.35*(1-ss(0,2.3,u));y=6*u
    c=sea([0,y,z,.02-.10*ss(1,5,u),p,ro,t,.05,.085,0])*.80
    m=(sp[:,4]<u);q=sp[m];v=u-q[:,4]
    if len(q) and u<2.4: # droplets thrown past the lens
        Z=q[:,2]*(1+v*1.1);x=q[:,0]*Z*1.3+q[:,0]*v;yv=q[:,1]*Z*1.3-(1.6*v-3.2*v*v)*1.;R_=np.clip(.011*q[:,3]/Z*F0,1,15);a=(1-ss(1.4,2.4,u))*np.minimum(1,v*8);px,py=W/2+x/Z*F0,H/2+yv/Z*F0;o1=0*Z;add(c,np.stack([px,py,R_,.24*a+o1,.27*a+o1,.32*a+o1,Z],1));add(c,np.stack([px-R_*.3,py-R_*.4,R_*.35,1.6*a+o1,1.5*a+o1,1.4*a+o1,Z],1))
    f=np.exp(-u*5.5);c=c*(1-f*.85)+np.array([1.5,1.75,1.85],f4)*f*.85
    return c.astype(f4)
def expo(s):
    return float(np.interp(s,[-4.2,-1,1.5,6,14,18,26,28,32,34,42,46,50,66,71,74,79,90,158],[.92,.95,1.05,1.5,1.55,1.25,1.2,.95,.95,1.35,1.35,1.1,1.05,1.1,1.25,1.45,1.4,1.2,1.1]))
def shaft(t,q=1,j=(0,0)):
    c=cam(t);x,y,s,lx,ly,ro,R_=c;I,o,lc=lamp(t,s,R_);sun=1. if s<4 else max(.25,1-(s-4)*.12);w,h=W//q,H//q;E.setx(2 if q==1 else 0)
    im,z,a=frame([x,y,s,lx,ly,ro],t,I,sun if s<20 else (.6 if s<150 else 1),[x+o[0],y+o[1],s+o[2]],lc,w,h,j)
    if q>1:im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LINEAR);z=cv2.resize(z,(W,H),interpolation=cv2.INTER_NEAREST)
    return np.ascontiguousarray(np.nan_to_num(im,nan=0,posinf=50)),np.ascontiguousarray(z),c
def render(i,q=1):
    t=i/FPS
    if t<TB:
        v=abs(float(PZ(min(t+1/60,TB))-PZ(t-1/60)))*30 if t>.1 else 0
        if v>9 and t>36: # motion-blurred rush back through the layers
            n=int(np.clip(v/3.5,3,9));im=0
            for k in range(n):im=im+shaft(t+(k/n-.5)*.75/FPS,2 if n<5 else 3)[0]/n
            im=im.astype(f4);c=cam(t)
        else:
            im,z,c=shaft(t,q);s=c[2]
            if s<-.12:im=meadow(im,s,c[0],c[1],1.).astype(f4);im=np.ascontiguousarray(im)
            if s>.0:motes(im,z,t,c,.55*ss(0,2.,s))
        im=im*expo(c[2])
        gl=ss(37.6,38.5,t)*(1-ss(39.5,39.9,t))
        if gl>0:
            lx,ly=c[3],c[4];rr=np.hypot((xx-W/2)/F0,(yy-H/2)/F0);im=im+(gl*(np.exp(-(rr/.085)**2)*4.5+np.exp(-rr/.16)*.9))[...,None]*np.array([.75,1.1,1.2],f4)
        u=ss(38.75,39.75,t)
        if u>0:im=(im*(1-u)+under(t)*u).astype(f4)
    else:im=above(t)
    im=np.minimum(np.maximum(im,0),60).astype(f4);im=bloom(im,.35 if t<TB else .22);return film(im,1.04)
def frameout(i,q=1):
    t=i/FPS;im=render(i,q).astype(f4);im=aa(im);o=im*VG+GR[(i*3)%5];put(o,HOOK,1-ss(4.0,4.3,t));gauge(o,t)
    for a_,b_,x in CAPT:
        if a_-.02<=t<=a_+b_:put(o,x,min(ss(a_,a_+.15,t),1-ss(a_+b_-.15,a_+b_,t)))
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    import time
    if sys.argv[1]=='still':
        L=[];Q=int(os.environ.get('Q','2'))
        for x in sys.argv[2].split(','):
            t0=time.time();im=frameout(int(float(x)*FPS),Q);print(x,round(time.time()-t0,1),flush=True);cv2.imwrite(f's_{x}.jpg',im[...,::-1],[1,93]);L.append(cv2.resize(im,(432,768),interpolation=cv2.INTER_AREA))
        m=int(sys.argv[3])
        while len(L)%m:L.append(L[0]*0)
        cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)])[...,::-1])
    else:
        a0,b0=int(sys.argv[1]),int(sys.argv[2]);out=sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a0,b0):p.stdin.write(frameout(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
