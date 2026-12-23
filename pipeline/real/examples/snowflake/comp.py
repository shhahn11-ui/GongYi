import sys,os,subprocess,ctypes
from ice import *
from scipy.interpolate import PchipInterpolator as PI
from PIL import Image,ImageDraw,ImageFont
FPS=30;C=ctypes.CDLL('./warp.so');C.splat.argtypes=[fl,ctypes.c_void_p,ci,ci,fl,ci]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lg=np.log
AT=[.35,3.9,7.95,11.6,15.2,18.6,20.45,23.9,26.9,28.9,33.6];DUR=39.4
# camera distance in um; D=.0008*sinh(u) so it passes smoothly through the lattice surface
SHN=.0008
KT=[0,3.5,5.6,7.6,9.4,11.3,12.4,14.9,17.9,18.9,19.7,20.5,21.4,22.4,23.3,24.4,26.0,26.75,27.3,27.9,28.7]
KD=[3950,3600,2000,900,190,19,6.0,4.6,3.7,.9,.12,.022,.0065,.0032,.0016,-.0012,-.0050,-.0058,.0045,.30,9.5]
U=PI(KT,np.arcsinh(np.array(KD)/SHN))
KS=PI([26.5,28.7,29.6,30.6,31.8,33.0,33.8],lg([4.2,4.2,30,170,700,1380,1500]))
def cam(t):
    if t<28.7:return float(SHN*np.sinh(U(t)))
    s=float(np.exp(KS(min(t,33.8))));D=2.25*s;return D*float(np.exp(1.02*ss(33.2,36.4,t)+.10*(max(t,33.2)-33.2)/6))
def pose(t):return .20*np.sin(t*.55+.9)+.04,-.24*np.cos(t*.47+.2),.12+.055*t
def add(o,P,z=None):
    P=np.ascontiguousarray(np.asarray(P,np.float32));C.splat(o,None if z is None else z.ctypes.data,W,H,P,len(P))
# self-similar specks: keep the zoom alive at every scale
rm=np.random.RandomState(7);NM=5200;um=rm.normal(0,1,(NM,3));um/=np.linalg.norm(um,axis=1,keepdims=True);lr=rm.uniform(-9.5,8.5,NM);ph_=rm.uniform(0,6.28,(NM,3));sz=rm.uniform(.5,1.5,NM)
def motes(o,D,t,a):
    if a<=0 or D<=0:return
    q=um*np.exp(lr)[:,None]*(1+.03*np.sin(ph_+t*.5));Z=D+q[:,2];l=lr-lg(D);m=(Z>.12*D)&(l>-3)&(l<1.4)
    if not m.any():return
    q,Z,l=q[m],Z[m],l[m];x=W/2+q[:,0]*F0/Z;y=H/2+q[:,1]*F0/Z;r=1.2*sz[m]*np.minimum(D/Z,3)+np.abs(1-D/Z)*6
    am=.62*a*ss(-3,-1.8,l)*(1-ss(.8,1.4,l))*(.5+.5*np.sin(ph_[m][:,0]*3+t*2.4))*np.minimum(1,2.6/r**1.3)
    add(o,np.stack([x,y,r]+[am*k for k in(.75,.92,1.15)]+[Z],1))
# falling snow, metres, camera at origin looking +z
rs=np.random.RandomState(21);NS=2600;sx=rs.uniform(-1,1,NS);sy=rs.uniform(0,1,NS);szz=np.exp(rs.uniform(lg(.35),lg(26),NS));sv=rs.uniform(.75,1.2,NS);sd=rs.uniform(.0016,.0042,NS);sp=rs.uniform(0,6.28,(NS,2))
def snow(o,b,t,foc,a):
    # foc: bokeh radius of the far background in px (0 = village sharp)
    Z=szz;hw=Z*.42;hh=Z*.74;x=sx*hw+.05*np.sin(t*.9*sv+sp[:,0])*np.minimum(Z,3)**.5;y=hh-((sy*2*hh+.85*sv*t)%(2*hh));px=W/2+x/Z*F0;py=H/2-(y+Z*.0)/Z*F0
    coc=np.abs(foc-foc*.05/np.maximum(Z,.05))+ (1-min(foc/34,1))*(3.2/Z);r=np.maximum(sd/Z*F0*.55,.75);R=np.hypot(r,coc)
    i=np.clip(px,0,W-1).astype(int);j=np.clip(py,0,H-1).astype(int);bb=cv2.GaussianBlur(cv2.resize(b,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),9)[np.minimum(j//8,H//8-1),np.minimum(i//8,W//8-1)]
    e=np.minimum(1.,(r/R)**2*2.2)*np.minimum(1,(r/.75))*a*np.exp(-Z/22);c=(np.array([.34,.46,.80])+1.5*bb)*e[:,None]
    m=e>.004;add(o,np.concatenate([np.stack([px,py,np.minimum(R,60)],1),c,Z[:,None]],1)[m])
st=np.random.RandomState(4);STP=np.stack([st.uniform(0,W,150),H*.36*st.rand(150)**1.4,st.uniform(.7,1.25,150)],1);STA=.05*st.rand(150)**-.6
def stars(o,a,t):
    if a>0:am=np.minimum(STA,.7)*a*(.8+.2*np.sin(t*3+STA*900))*(1-STP[:,1]/(H*.38));add(o,np.concatenate([STP,np.stack([am*.9,am*.95,am*1.1,am*0],1)],1))
# gold hexagons joining the oxygen atoms round each open channel
Hx=[]
for k in range(6):
    an=np.radians(60*k+30);Hx.append([a/3**.5*np.cos(an),a/3**.5*np.sin(an)])
Hx=np.array(Hx)
def hexes(o,D,tx,ty,roll,t):
    Rx=np.array([[1,0,0],[0,np.cos(tx),-np.sin(tx)],[0,np.sin(tx),np.cos(tx)]]);Ry=np.array([[np.cos(ty),0,np.sin(ty)],[0,1,0],[-np.sin(ty),0,np.cos(ty)]]);R=Ry@Rx
    r=R@np.array([np.cos(roll),np.sin(roll),0]);u=R@np.array([-np.sin(roll),np.cos(roll),0]);fw=R@np.array([0,0,-1.]);org=-(fw*D if D>0 else np.array([0,0,-1.])*D)
    lay=np.zeros((H,W),np.float32);glo=np.zeros((H//2,W//2),np.float32)
    jobs=[]
    A=ss(21.3,22.0,t)*(1-ss(23.2,23.9,t))
    if A>0:
        for i in range(-3,4):
            for j in range(-3,4):
                c0=i*b1[:2]+j*b2[:2];d=np.hypot(*c0);w=A*ss(21.3+d*.75,21.7+d*.75,t)*(1-ss(1.05,1.4,d))
                if w>0:jobs.append((c0,0,w))
    B=ss(22.9,23.6,t)*(1-ss(26.5,26.9,t))
    if B>0:
        for k in range(0,44):
            z=-k*c/2;dep=abs(z-(-(-D) if D<0 else 0)) if D<0 else -z+D;w=B*(.22+.78*(.5+.5*np.sin(k*.75-t*5.2))**4)*np.exp(-max(dep,0)/4.2);jobs.append((np.zeros(2),z,w))
    for c0,z,w in jobs:
        lv=0 # hexagon puckers up and down by zu
        P=np.array([[Hx[k][0]+c0[0],Hx[k][1]+c0[1],z+(PK[k]*zu*c)] for k in range(6)]);q=P-org;X,Y,Z=q@r,q@u,q@fw
        n=16;s=np.linspace(0,1,n,endpoint=False)
        for k in range(6):
            k2=(k+1)%6;xx_=X[k]+(X[k2]-X[k])*s;yy_=Y[k]+(Y[k2]-Y[k])*s;zz_=Z[k]+(Z[k2]-Z[k])*s
            for e in range(n-1):
                if min(zz_[e],zz_[e+1])<.10:continue
                p=[(W/2+xx_[e+g]/zz_[e+g]*F0,H/2-yy_[e+g]/zz_[e+g]*F0) for g in(0,1)]
                if max(abs(v) for g in p for v in g)>6000:continue
                th=max(1,int(round(.0085/zz_[e]*F0)));tmp=(int(round(p[0][0]*16)),int(round(p[0][1]*16))),(int(round(p[1][0]*16)),int(round(p[1][1]*16)))
                f=float(w*min(1,(zz_[e]-.10)/.25))
                lo=np.floor(np.minimum(p[0],p[1])).astype(int)-th-3;hi=np.ceil(np.maximum(p[0],p[1])).astype(int)+th+3;x0,y0=max(lo[0],0),max(lo[1],0);x1,y1=min(hi[0],W),min(hi[1],H)
                if x1<=x0 or y1<=y0:continue
                m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.line(m,(tmp[0][0]-x0*16,tmp[0][1]-y0*16),(tmp[1][0]-x0*16,tmp[1][1]-y0*16),255,th,cv2.LINE_AA,4);lay[y0:y1,x0:x1]=np.maximum(lay[y0:y1,x0:x1],m.astype(np.float32)/255*f)
    g=cv2.resize(lay,(W//2,H//2),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(g,(0,0),5)*.8+cv2.GaussianBlur(g,(0,0),17)*.9;g=cv2.resize(g,(W,H))
    o*=(1-.75*np.clip(lay,0,1))[...,None];o+=lay[...,None]*np.array([1.75,1.02,.22],np.float32)+g[...,None]*np.array([.80,.36,.05],np.float32)
_z=[ (O[np.argmin(np.hypot(*( (O[:,:2]-h+LL[:2]/2)%LL[:2]-LL[:2]/2).T)+ (0*O[:,2]))][2]) for h in Hx]
# pucker sign per corner from the real coordinates (layer nearest z=0)
PK=[]
for h in Hx:
    d=(O[:,:2]-h+LL[:2]/2)%LL[:2]-LL[:2]/2;m=np.hypot(*d.T)<.02;z=(O[m][:,2]+LZ/2)%LZ-LZ/2;assert m.any();PK.append(np.sign(z[np.argmin(abs(z))]))
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc';FM='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def text(lines,size,y,path=FM,colors=None,sh=1.):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);F=ImageFont.truetype(path,size,index=1)
    for i,l in enumerate(lines):d.text((W/2,y+i*size*1.32),l,font=F,fill=(255,255,255,255) if not colors else colors[i],anchor='mm')
    a_=np.array(im,np.float32);al=a_[...,3:]/255;s=cv2.GaussianBlur(al[...,0],(0,0),size*.16)[...,None]*1.5+cv2.GaussianBlur(al[...,0],(0,0),size*.04)[...,None]*.6
    ys=np.where(s[...,0].max(1)>.003)[0];y0,y1=ys[0],ys[-1]+1;return y0,y1,a_[y0:y1,:,:3],al[y0:y1],np.clip(s[y0:y1]*.8*sh,0,.88)
def put(o,tx,a_):
    if a_<=0:return
    y0,y1,c_,al,s=tx;r=o[y0:y1];r*=1-s*a_;r*=1-al*a_;r+=c_*al*a_
CAP=[(3.9,3.75,["눈송이 하나에는,","물 분자가 약 100경 개"]),(7.95,1.75,["그런데 한가운데에는,"]),(9.72,1.6,["얼음이 아닌 것이","숨어 있습니다"]),(11.6,1.15,["바로, 먼지"]),(12.77,2.2,["때로는 꽃가루나","세균이기도 합니다"]),(15.2,3.15,["여기에 물이 달라붙어 얼면서,","눈이 시작됩니다"]),(18.6,1.65,["얼음 속으로 더 들어가면"]),(20.45,3.2,["물 분자들이, 끝없는","육각형으로 이어져 있습니다"]),(23.9,2.65,["눈송이가 육각형인 이유가,","바로 이겁니다"]),(26.9,1.8,["이 작은 육각형이 자라고 자라"]),(28.9,4.3,["약 30~45분이면,","눈송이 하나가 완성됩니다"]),(33.6,4.9,["오늘 만난 눈송이도, 작은 먼지","한 톨에서 시작됐을 거예요"])]
CAPT=[(a_,b,text(l,56,1478 if len(l)==2 else 1515)) for a_,b,l in CAP]
HOOK=text(["눈송이 속으로","끝까지 들어가면?"],118,360,FB,[(255,255,255,255),(255,221,87,255)],1.25)
LB={}
def lab(e):v=10.**e;return f'{v/1e3:g} mm' if e>=3 else (f'{v:g} µm' if e>=0 else f'{v*1e3:g} nm')
def bar(o,kw,a_):
    if a_<=0:return
    e=int(np.floor(np.log10(kw*.62)));px=10.**e/kw
    for ee,al in((e,1-ss(.52,.60,px)),(e-1,ss(.53,.61,px))):
        p=10.**ee/kw*W;A=a_*al
        if A<=.01:continue
        if ee not in LB:LB[ee]=text([lab(ee)],44,232)
        x0,x1=W/2-p/2,W/2+p/2;y=280;lay=np.zeros((40,W),np.uint8);sh=lambda v:int(round(v*16));cv2.line(lay,(sh(x0),sh(20)),(sh(x1),sh(20)),255,4,cv2.LINE_AA,4)
        for x in(x0,x1):cv2.line(lay,(sh(x),sh(10)),(sh(x),sh(30)),255,4,cv2.LINE_AA,4)
        m=lay[...,None].astype(np.float32)/255*A;s=cv2.GaussianBlur(lay,(0,0),5)[...,None].astype(np.float32)/255*A;r=o[y-20:y+20];r*=1-np.clip(s*.8,0,.7);r*=1-m;r+=255*m;put(o,LB[ee],A)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VG=(1-.36*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None]
gx=((xx-W/2)/F0)**2+((yy-H/2)/F0)**2;GLOW=(FC*(np.exp(-gx*9)*1.25+.20)[...,None]).astype(np.float32)
g2=np.random.RandomState(1);GR=[g2.normal(0,1.8,(H,W,1)).astype(np.float32) for _ in range(5)]
wd=np.random.RandomState(3);wq=wd.normal(0,1,(900,3));wq/=np.linalg.norm(wq,axis=1,keepdims=True);wp=wd.rand(900)
AAO=int(os.environ.get('AA','2'))
def frame(i):
    t=i/FPS;D=cam(t);tx,ty,ro=pose(t);second=t>26.4
    lat_w=(1-ss(lg(.045),lg(.16),lg(D)) if D>0 else 1.) if 18<t<28.7 else 0.
    foc=34*(1-ss(33.9,36.6,t))
    if lat_w<1:
        b=bg(foc)
        if t>32:
            zz=1+.055*ss(32,DUR+2,t);b=cv2.warpAffine(b,np.float32([[zz,0,W/2*(1-zz)],[0,zz,1150*(1-zz)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*(1+.35*ss(33.5,36.5,t))
        dim=1-.22*ss(300,3000,D)*(1-ss(33,35,t)) if t<33 else .78+.22*ss(33,36,t);c=(b*dim).astype(np.float32)
        c=np.ascontiguousarray(c,np.float32).copy();snow(c,b,t,foc,.9 if t<20 else ss(30,34,t));stars(c,ss(35,37,t),t)
        off=ss(17.9,19.2,t);oy=130*(1-ss(3.2,7.0,t)) if t<20 else 330*ss(33.4,38.8,t)**1.;ox=0 if t<30 else -150*ss(33.6,39,t)
        if second:
            s=float(np.exp(KS(min(max(t,26.5),33.8))));R=340*(1-np.exp(-s/340*1.0)) if s<4000 else 340;R=s if s<150 else 150+190*(1-np.exp(-(s-150)/190));A=s
        else:R,A=340.,1500.
        ro2=ro;S.gang(.9+.22*(t-12) if t<20 else 2.0)
        fr=.13*ss(20,200,D);z=flake(D,rot(tx*1.,ty*1.,ro2),R,A,tgt=(2.6*off,-1.3*off) if not second else (0,0),ox=ox,oy=oy,aa=AAO if D<900 or AAO==1 else 3,frost=fr,gain=1.3,lob=1.6,grs=1.5*(1-ss(17.9,18.7,t)*0))
        db=16*ss(34.0,36.6,t)
        if db>.7:k=disc(db);z=cv2.filter2D(z,-1,k)
        gl=ss(lg(2.6),lg(.5),lg(D)) if D>0 else 1
        c=(c*(1-z[...,3:])+z[...,:3]).astype(np.float32)
        if gl>0:c=(c*(1-gl)+GLOW*gl).astype(np.float32)
        # water vapour gathering on the dust grain
        w=ss(14.9,15.5,t)*(1-ss(18.0,18.6,t))
        if w>0:
            p=(wp+t*.42)%1;r_=1.55+(1-p)**1.4*3.4;q=wq*r_[:,None];Z=D+2+q[:,2];m=(Z>.7)&((q[:,2]<0)|(np.hypot(q[:,0],q[:,1])>1.75));q,Z,p=q[m],Z[m],p[m]
            am=w*np.sin(np.pi*np.clip(p*1.02,0,1))**.7*.9;rr_=np.clip(.026/Z*F0,1.5,9);x=W/2+(q[:,0]+0)/Z*F0;y=H/2-q[:,1]/Z*F0+oy;add(c,np.stack([x,y,rr_,am*.55,am*.95,am*1.35,Z],1));add(c,np.stack([x-rr_*.3,y-rr_*.3,rr_*.4,am*1.,am*1.,am*1.,Z],1))
    else:c=None
    if lat_w>0:
        k=ss(24.6,23.0,t);ltx=.10*np.sin(t*.8)*(.35+.65*k);lty=.07*np.cos(t*.7+.4)*(.35+.65*k);Dn=D*1e3;ro3=.5+.10*(t-20)
        l=lat(Dn,t,ltx,lty,ro3,aa=AAO if Dn<12 or AAO==1 else 3,lamp=.8*(1-ss(-.5,2.,Dn)),puls=-t*6);l=.85*np.power(np.maximum(l,1e-6),1.22).astype(np.float32);hexes(l,Dn,ltx,lty,ro3,t);c=l if c is None else (c*(1-lat_w)+l*lat_w).astype(np.float32)
    if 3.5<t<33:motes(c,D,t,ss(4,6,t)*(1-ss(30,32.5,t))*(1-.6*float(D<.05)))
    c=.32*np.power(np.maximum(c,1e-6)/.32,1.10);im=grade(c.astype(np.float32));im=cv2.addWeighted(im,1.3,cv2.GaussianBlur(im,(0,0),1.2),-.3,0)
    o=im.astype(np.float32)*VG+GR[(i*3)%5];put(o,HOOK,1-ss(3.4,3.8,t));bar(o,max(D,.0009)*W/F0,ss(3.9,4.4,t)*(1-ss(33.0,33.6,t))*(1-ss(.0024,.0015,D)))
    for a_,b_,q in CAPT:
        if a_-.02<=t<=a_+b_:put(o,q,min(ss(a_,a_+.18,t),1-ss(a_+b_-.18,a_+b_,t)))
    if t>DUR-.7:o*=1-.0*ss(DUR-.7,DUR,t)
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[]
        for x in sys.argv[2].split(','):
            im=frame(int(float(x)*FPS));cv2.imwrite(f's_{x}.jpg',im[...,::-1]);L.append(cv2.resize(im,(432,768),interpolation=cv2.INTER_AREA))
        m=int(sys.argv[3])
        while len(L)%m:L.append(L[0]*0)
        cv2.imwrite(sys.argv[4] if len(sys.argv)>4 else 'p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)])[...,::-1])
    else:
        a0,b0=int(sys.argv[1]),int(sys.argv[2]);out=sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a0,b0):p.stdin.write(frame(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
