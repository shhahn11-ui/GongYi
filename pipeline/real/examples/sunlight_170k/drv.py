# new-year sunlight: sea -> space -> sun -> granules -> inside -> photon path -> core -> back to sea
import numpy as np,ctypes,sys,cv2,os,time,subprocess
from scipy.interpolate import PchipInterpolator as PI_
from tm import film
from post import bloom
import seadrv
f4=np.float32;fl=np.ctypeslib.ndpointer(np.float32,flags='C');dl=np.ctypeslib.ndpointer(np.float64,flags='C');ci=ctypes.c_int;cf=ctypes.c_float
E=ctypes.CDLL('./s.so');E.setsp.argtypes=[fl,ci];E.sun.argtypes=[fl,fl,ci,ci,cf,dl,fl,fl];E.splat.argtypes=[fl,ci,ci,ci,fl];E.segs.argtypes=[fl,ci,ci,ci,fl];E.balls.argtypes=[fl,ci,ci,ci,fl,fl,cf];E.vol.argtypes=[fl,ci,ci,cf,fl];E.limb.argtypes=[fl,fl,ci,ci,fl]
SE=seadrv.SE;SE.setsun.argtypes=[cf,cf]
W,H=1080,1920;F0=1650.;FPS=30;DUR=43.2
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def K(*p):q=PI_(*zip(*p));a,b=p[0][0],p[-1][0];return lambda t:float(q(min(max(t,a),b)))
def KL(*p):k=K(*[(a,np.log(b)) for a,b in p]);return lambda t:float(np.exp(k(t)))
A=lambda *x:np.array(x,float)
nz=lambda v:v/np.linalg.norm(v)
# ---------- sun geometry
N0=nz(A(.05,-.95,.30));E0=nz(np.cross(N0,A(0,0,1.)))*-1.;U0=np.cross(E0,N0);U0=U0 if U0[2]>0 else -U0
if E0[0]<0:E0=-E0
def on(e,u,h=0.):return nz(N0+E0*e+U0*u)*(1+h)
rr=np.random.RandomState(5)
SPOTS=[(on(-.085,.150),.017),(on(.075,.185),.013),(on(.045,.150),.005),(on(-.055,.185),.006),(nz(A(-.55,-.75,-.33)),.022),(nz(A(-.47,-.80,-.30)),.012),(nz(A(.62,-.70,-.36)),.015),(nz(A(-.62,-.68,.36)),.014)]
SPA=np.array([[*p,r] for p,r in SPOTS],f4);E.setsp(SPA.ravel(),len(SPA))
LP=[]  # loops: pts(M,3) brightness colour phase
def arcade(c,a,b,n,hgt,spread,seed,M=110,col=(1.,.42,.10),br=1.):
    r=np.random.RandomState(seed);up=nz((a+b)/2);ax=nz(b-a);sd=np.cross(up,ax)
    for i in range(n):
        s=np.linspace(0,1,M);k=r.normal(0,1);fa=nz(a+sd*spread*k+r.normal(0,spread*.10,3));fb=nz(b+sd*spread*(k*.9+r.normal(0,.12))+r.normal(0,spread*.10,3));sc=r.uniform(.45,1.);h=hgt*sc*np.exp(r.normal(0,.12));fa=nz(fa*sc+(a+b)/2*(1-sc));fb=nz(fb*sc+(a+b)/2*(1-sc))
        x=(1-np.cos(np.pi*s))/2*.75+s*.25;y=np.sin(np.pi*s)**.85*h;tw=sd*np.sin(np.pi*s)[:,None]*r.normal(0,hgt*.12)
        p=fa*(1-x[:,None])+fb*x[:,None];p/=np.linalg.norm(p,axis=1)[:,None];p=p*(1+y[:,None])+tw;q=np.exp(r.normal(-.3,.7))*br
        LP.append((p,q*(.55+.75*np.abs(2*s-1)**1.5),np.array(col)*np.exp(r.normal(0,.12,3)),r.rand()*6.28,r.choice([-1,1])*r.uniform(.05,.2),r.uniform(4,14)))
arcade(0,on(-.085,.150),on(.075,.185),150,.115,.020,1,180)
arcade(0,on(-.055,.185),on(.045,.150),50,.045,.012,2,90)
for i,(a,b,h,n) in enumerate([((-.55,-.75,-.33),(-.47,-.80,-.30),.05,36),((.62,-.70,-.36),(.72,-.60,-.34),.08,36),((-.62,-.68,.36),(-.72,-.58,.34),.09,36),((.955,-.02,.29),(.90,-.05,.43),.17,46),((-.95,0,.05),(-.97,0,-.17),.12,40),((.55,.02,-.83),(.70,.02,-.71),.13,40),((-.48,.03,.87),(-.36,.03,.93),.09,36),((.985,.02,-.14),(.97,.02,-.24),.07,26)]):arcade(0,nz(A(*a)),nz(A(*b)),n,h,.014 if h<.1 else .02,20+i,80,br=1.5)
LPP=np.concatenate([l[0] for l in LP]);LPL=np.cumsum([0]+[len(l[0]) for l in LP])
# camera on the way in / out
Dk=KL((4.4,23),(5.6,14),(6.4,7.6),(7.3,3.6),(8.0,1.25),(8.6,.50),(9.3,.235),(9.9,.115),(10.5,.022),(11.1,.0064),(12.2,.0050),(13.6,.0046),(14.3,.0022),(14.9,.0006),(15.2,.00012))
ELk=K((4.4,90),(7.0,90),(7.8,76),(8.6,38),(9.3,24),(9.9,31),(10.5,60),(11.2,66),(12.4,68),(13.6,70),(14.4,88),(15.3,90))
TWk=K((4.4,0),(6.6,0),(7.9,1),(15.3,1))
UPk=K((4.4,0),(7.9,0),(8.6,-.012),(9.4,.03),(10.0,.022),(10.5,0),(15.3,0))
ROk=K((4.4,-8),(7.5,-3),(9.3,5),(10.5,0),(13.8,3),(15.3,14))
Do=KL((32.4,.0025),(32.9,.012),(33.5,.12),(34.2,1.1),(35.0,4.5),(35.8,11),(36.6,17),(37.4,23))
LANE=None
def suncam(t):
    if t<20:D,el,w,up,ro=Dk(t),ELk(t),TWk(t),UPk(t),ROk(t);T=N0*w+U0*up
    else:D,el,w,ro=Do(t),K((32.4,88),(33.2,60),(33.8,58),(34.6,86),(37,90))(t),float(1-ss(33.6,35.,t)),K((32.4,-10),(34,5),(37,0))(t);T=N0*w
    if t<20 and w>.99:T=T/np.linalg.norm(T)+ (E0*GO[0]+U0*GO[1])*float(ss(9.9,11,t))-U0*.00080*float(ss(13.4,14.4,t))
    e=np.radians(el);d=N0*np.sin(e)-U0*np.cos(e);P=T+D*d;fw=-d;r=E0;dn=np.cross(fw,r);dn=dn if dn@U0<0 or dn@N0<0 else -dn;q=np.radians(ro);r,dn=r*np.cos(q)+dn*np.sin(q),dn*np.cos(q)-r*np.sin(q)
    return P,np.stack([r,dn,fw]),D
GO=A(0,0)   # target granule centre offset (e,u), set from gran.json
if os.path.exists('gran.txt'):GO=np.loadtxt('gran.txt')
rs=np.random.RandomState(9);ST=rs.normal(0,1,(2600,3));ST/=np.linalg.norm(ST,axis=1)[:,None];STB=np.exp(rs.normal(-1.6,1.1,2600));STC=np.clip(1+rs.normal(0,.13,(2600,1))*A(1,.1,-1.2),.5,1.6)
def proj(rel,cam,f,w,h):
    q=rel@cam.T;z=q[:,2];zz=np.maximum(z,1e-9);return w/2+q[:,0]/zz*f,h/2+q[:,1]/zz*f,z
def pack(x,y,r,c):
    p=np.empty((len(x),6),f4);p[:,0]=x;p[:,1]=y;p[:,2]=r;p[:,3:]=c;return np.ascontiguousarray(p)
def earthball(im,x,y,r,sd):
    R=int(r+3);x0,y0=int(x)-R,int(y)-R;h,w=im.shape[:2]
    if r<1.5 or x0<0 or y0<0 or x0+2*R>w or y0+2*R>h:return
    yy,xx=np.mgrid[0:2*R,0:2*R].astype(float);u=(xx+x0+.5-x)/r;v=(yy+y0+.5-y)/r;d=np.sqrt(u*u+v*v);z=np.sqrt(np.maximum(1-u*u-v*v,0));T=ETX;lo=((np.arctan2(u,z)/6.283+.36)%1*T.shape[1]).astype(int)%T.shape[1];la=np.clip((np.arccos(np.clip(-v,-1,1))/np.pi*T.shape[0]).astype(int),0,T.shape[0]-1);c=T[la,lo]
    l=np.clip(u*sd[0]+v*sd[1]+z*sd[2],0,1)[...,None];c=c*(l*2.6+.25)+A(.25,.55,1.2)*((1-z)**3)[...,None]*.9;a=np.clip((1-d)*r+.5,0,1)[...,None];im[y0:y0+2*R,x0:x0+2*R]=im[y0:y0+2*R,x0:x0+2*R]*(1-a)+c*a
def mketx():
    r=np.random.RandomState(12);h,w=256,512;o=0;c=0
    for k,a in ((5,1),(10,.55),(20,.3),(40,.16),(80,.1)):
        n=r.normal(0,1,(k//2+2,k));n=np.hstack([n,n[:,:2]]);o=o+a*cv2.resize(n.astype(f4),(w+int(w*2/k),h),interpolation=cv2.INTER_CUBIC)[:,:w];n=r.normal(0,1,(k+2,k));n=np.hstack([n,n[:,:2]]);c=c+a*cv2.resize(n.astype(f4),(w+int(w*2/k),h),interpolation=cv2.INTER_CUBIC)[:,:w]
    la=np.abs(np.linspace(-1,1,h))[:,None];L=ss(.12,.3,o)[...,None];C=ss(.25,1.1,c+.2*np.cos(la*9))[...,None]*.85;I=ss(.80,.88,la+.03*o)[...,None]
    g=A(.05,.10,.03)*(1-ss(.15,.45,la)[...,None])+A(.20,.15,.08)*ss(.15,.45,la)[...,None];x=A(.008,.03,.10)*(1-L)+g*L;x=x*(1-I)+.7*I;return x*(1-C)+.75*C
ETX=mketx()
EP_=on(.0,.150,.030)
def sunscene(t,q=1):
    P,cam,D=suncam(t);hc=np.linalg.norm(P)-1;w,h=W//q,H//q;f=F0/q
    heavy=hc<.05;ww,hh=(w,h) if q>1 or heavy else (w*3//2,h*3//2);ff=f*ww/w
    if q==1 and hc>20:pass
    o=np.zeros((hh,ww,3),f4);zb=np.zeros((hh,ww),f4);close=float(ss(.06,.02,hc));am=.00030*close
    cor=float(np.interp(np.log(D),np.log([.05,1,10]),[.8,1,1.15]))
    E.sun(o,zb,ww,hh,ff,np.ascontiguousarray(P,dtype=np.float64),np.ascontiguousarray(cam,f4).ravel(),np.array([t*1.0,close,cor,am],f4))
    if ww!=w:o=cv2.resize(np.minimum(o,8),(w,h),interpolation=cv2.INTER_AREA);zb=cv2.resize(zb,(w,h),interpolation=cv2.INTER_NEAREST)
    o=np.ascontiguousarray(o)
    x,y,z=proj(ST,cam,f,w,h);m=(z>.1)&(x>0)&(x<w-1)&(y>0)&(y<h-1)
    if hc>.05 and m.any():
        xi,yi=x[m].astype(int),y[m].astype(int);k=(zb[yi,xi]>1e5)*np.clip(1-o[yi,xi].max(-1)*6,0,1);E.splat(o,w,h,int(m.sum()),pack(x[m],y[m],1.0*w/1080+.2,(STC[m]*(STB[m]*k*3)[:,None])*(w/1080)**2).ravel())
    if hc>.012 and D<40:
        rel=LPP-P;x,y,z=proj(rel,cam,f,w,h);S=[]
        # occlusion by the sphere
        dn=np.linalg.norm(rel,axis=1);dd=rel/dn[:,None];b=dd@P;c=hc*(2+hc);ds=b*b-c;occ=(ds>0)&(b<0)&(-b-np.sqrt(np.maximum(ds,0))<dn-2e-3)
        vis=(~occ)&(z>.004);wd=np.maximum(.00085*f/np.maximum(z,1e-4),.0)
        for i,(p,br,cl_,ph,sp,fr) in enumerate(LP):
            a,b_=LPL[i],LPL[i+1];v=vis[a:b_];M=b_-a
            if not v.any():continue
            X,Y=x[a:b_],y[a:b_]
            if X[v].max()<-50 or X[v].min()>w+50 or Y[v].max()<-50 or Y[v].min()>h+50:continue
            u=np.arange(M)/M;fl_=.75+.5*np.sin(u*fr+ph+t*sp*25)*np.sin(u*fr*2.3+ph*2-t*sp*14);WD=wd[a:b_];rmin=.62*w/1080+.25;R=np.clip(WD,rmin,16*w/1080);g=np.minimum(WD/R,1)**.8*br*fl_*np.minimum(1,14*w/1080/np.maximum(WD,1e-6))**1.;ok=v[:-1]&v[1:]
            hot=cl_*(.75)+A(.6,.36,.16)*(br/(br+1))[:,None];s=np.empty((M-1,9),f4);s[:,0]=X[:-1];s[:,1]=Y[:-1];s[:,2]=R[:-1];s[:,3]=X[1:];s[:,4]=Y[1:];s[:,5]=R[1:];s[:,6:]=hot[:-1]*(g[:-1]*.55)[:,None];S.append(s[ok])
        if S:S=np.ascontiguousarray(np.concatenate(S));E.segs(o,w,h,len(S),S.ravel())
        if t<20:
            x,y,z=proj((EP_-P)[None],cam,f,w,h)
            if z[0]>.02:earthball(o,x[0],y[0],.00916*f/z[0],A(.1,.75,.55))
    if hc<.05: # sparks lifting off
        pass
    sr=f/max(np.sqrt(max((1+hc)**2-1,1e-9)),1e-9);return o,sr
def earthmark(t):
    P,cam,D=suncam(t);x,y,z=proj((EP_-P)[None],cam,F0,W,H);return x[0],y[0],.00916*F0/z[0]
# ---------- sea
def seaimg(t,z,p,yaw,rad,el,w,h,zoom=1.):
    k=1.6 if w==1080 else 1;W2,H2=int(w*k),int(h*k);o=np.zeros((H2,W2,3),f4);SE.setsun(rad,1.);SE.sea(o,W2,H2,0,H2,F0*W2/1080*zoom,np.array([0,z*.0,z,yaw,p,0,t,0,el,0],f4));return cv2.resize(np.minimum(o,9),(w,h),interpolation=cv2.INTER_AREA) if k>1 else o
# gulls
def gulls(o,t,k=1.):
    h,w=o.shape[:2];s=w/1080;m=np.zeros((h,w),f4)
    for i,(x,y,z,v,ph) in enumerate([(250,395,34,24,0),(345,355,26,22,1.7),(160,435,24,23,3.1),(800,430,20,-15,2.2),(880,400,16,-14,.6)]):
        x=(x+v*t)*s;y=(y+9*np.sin(t*.7+ph))*s;L=z*s;fp=np.sin(t*7.5+ph*3)*(.55 if np.sin(t*.9+ph)>-.3 else .12)
        for sd in (-1,1):
            q=[(0,0),(.45,-.34-.30*fp),(1.05,-.16-.75*fp)];xs=np.array([a for a,b in q])*sd*L+x;ys=np.array([b for a,b in q])*L+y;u=np.linspace(0,1,9);cx=(1-u)**2*xs[0]+2*u*(1-u)*xs[1]*1.1-2*u*(1-u)*x*.1+u*u*xs[2];cy=(1-u)**2*ys[0]+2*u*(1-u)*(ys[1]-.15*L)+u*u*ys[2]
            for a in range(8):cv2.line(m,(int(cx[a]*16),int(cy[a]*16)),(int(cx[a+1]*16),int(cy[a+1]*16)),1.,max(1,int(round(L*.17*(1-a/9.5)))),cv2.LINE_AA,4)
        cv2.ellipse(m,(int(x*16),int((y+L*.05)*16)),(int(L*.13*16),int(L*.24*16)),0,0,360,1.,-1,cv2.LINE_AA,4)
    m=cv2.GaussianBlur(m,(0,0),.8*s)[...,None]*k;return o*(1-m)+m*A(.035,.022,.04)
E.rockr.argtypes=[fl,ci,ci,cf,cf,ci,fl,fl]
ROCK=None
def bakerock(w,h):
    S=2;s=w/1080*S;W2,H2=w*S,h*S;o=np.zeros((H2,W2,4),f4);yb=1262.
    for cols,sx in (([(172,0,84,318,.05),(120,30,95,205,-.05),(50,-20,95,190,.02),(235,-30,70,165,.0),(-20,0,90,150,0),(300,10,34,52,0)],1.),([(950,0,56,88,.03),(905,20,40,62,0),(1000,-10,44,60,0),(1040,20,26,30,0)],-1.)):
        q=np.zeros_like(o);c=np.array(cols,f4);E.rockr(q,W2,H2,s,yb if sx>0 else yb-4,len(c),c.ravel(),np.array([sx,.35,.1,540,330,250],f4));o=np.where(q[...,3:]>0,q,o)
    m=np.zeros((H2,W2),f4);r=np.random.RandomState(4)
    def pine(x,y,z,sd,lit):
        q=np.random.RandomState(sd);a=-1.57+q.normal(0,.16);px,py=x,y+8;B=[]
        nonlocal o
        def ln(p0,p1,wd,c):
            cv2.line(T,(int(p0[0]*s*16),int(p0[1]*s*16)),(int(p1[0]*s*16),int(p1[1]*s*16)),(*c,1.),max(1,int(round(wd*s))),cv2.LINE_AA,4)
        T=np.zeros((H2,W2,4),f4)
        for i in range(14):
            a+=q.normal(0,.13)-(a+1.57)*.1;nx,ny=px+np.cos(a)*z/14,py+np.sin(a)*z/14;ln((px,py),(nx,ny),(4.6-i*.27)*z/95,(.05,.025,.02));px,py=nx,ny
            if i in (6,8,10,12,13):
                for sd_ in ((-1,1) if i<13 else (0,)):
                    L=z*(.46-.022*i)*q.uniform(.7,1.15);cx,cy=px+sd_*L*.62,py-q.uniform(-1,5);ln((px,py),(cx,cy),1.4,(.04,.02,.02));B.append((cx,cy,L))
        for cx,cy,L in B:
            for _ in range(260):
                u=np.clip(q.normal(0,.36),-.95,.95);v=q.uniform(-.17,.05)*(1-u*u);e=(cx+u*L,cy+v*L);d=q.uniform(-2.7,-.45);l=z*.042*q.uniform(.6,1.3);k=max(0,u*lit)*max(0,q.normal(.25,.5));ln(e,(e[0]+np.cos(d)*l,e[1]+np.sin(d)*l),.9,(.016+.55*k,.016+.21*k,.014+.05*k))
        al=T[...,3:];o=o*(1-al)+np.dstack([T[...,:3],al])
    A_=o[...,3]
    def top(x):
        c=int(x*s);ys=np.where(A_[:,c]>0)[0];return ys[0]/s if len(ys) else yb
    for x,z,sd,l in ((183,96,5,1),(212,62,8,1),(48,64,12,1),(110,44,17,1),(951,46,23,-1)):pine(x,top(x),z,sd,l)
    return cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA)
def rock(o,t,sun,k=1.,sh=0.):
    "sea stacks (ray-marched once) + broken reflection"
    global ROCK
    h,w=o.shape[:2]
    if ROCK is None or ROCK.shape[:2]!=(h,w):
        fn=f'rock_{w}.npy'
        if not os.path.exists(fn):r_=bakerock(w,h);np.save(f'tmp{os.getpid()}_'+fn,r_);os.rename(f'tmp{os.getpid()}_'+fn,fn)
        ROCK=np.load(fn)
    s=w/1080;m=ROCK[...,3];c=ROCK[...,:3];yb=1262*s;yy,xx=np.mgrid[0:h,0:w].astype(f4);hz=.10+np.clip(1-(yb-yy)/(150*s),0,1)**2*.22;hz=hz*ss(0,14*s,yb-yy+4*s*np.sin(xx/s*.21)*np.sin(xx/s*.083+1));c=c*(1-hz[...,None])+(A(.62,.27,.17)*hz[...,None])*m[...,None]
    H0=int(yb);R=np.zeros((h,w),f4);dep=min(h-H0,int(400*s));R[H0:H0+dep]=m[H0-dep:H0][::-1];ph=(yy-yb)/s;j=np.sin(ph*.55+t*2.2+np.sin(xx/w*40)*1.2)*ph*.05+np.sin(ph*.21-t*1.6+np.sin(xx/w*23+t))*ph*.07;R=cv2.remap(R,xx+(j*s).astype(f4),yy,cv2.INTER_LINEAR);R=cv2.GaussianBlur(R,(0,0),1.5*s)*np.clip(1-ph/380,0,1)*(yy>yb)
    o=o*(1-.62*(R*k)[...,None]);u=(ss(-1,5,(yb-yy)/s+2.2*np.sin(xx/s*.19+t*1.3)*np.sin(xx/s*.07-t))*k)[...,None].astype(f4);return o*(1-m[...,None]*u)+c*u
SUNY=905.
def beach(t,w,h,tt=None):
    "hero view: long lens, big sun just off the horizon"
    e=t if t<20 else t-DUR;el=.135-.010*(1 if t<20 else 1)+.0013*e;P=.0
    # horizon at y=1230 -> pitch
    p=np.arctan((1230-H/2)/F0);o=seaimg(t,5.5,p,0.,.062,el,w,h)
    s=w/1080;sy=(H/2-F0*np.tan(el-p))*s;return o,p,el,sy
def grade(o,k=1.):return o*k
def seashot(t,q):
    w,h=W//q,H//q;o,p,el,sy=beach(t,w,h);o=rock(o,t,(w/2,sy));o=gulls(o,t if t<20 else t-DUR+3.);return o.astype(f4),sy
def ascend(t,u,q):
    "u 0..1: rise from the sea to orbit; sun stays at centre line and drifts to frame centre"
    pass
def limbimg(t,cx,cy,Rp,at,sx,sy,k,w,h):
    o=np.zeros((h,w,3),f4);a=np.zeros((h,w),f4);E.limb(o,a,w,h,np.array([cx,cy,Rp,at,sx,sy,k,t],f4));return o,a[...,None]
_vc={}
def fog(P,cam,t,hot,dk,scale=1.,den=2.2,st=.13,N=26,thr=.36,core=1.,hole=0.,w=W,h=H,dv=5,ct=3.2):
    lw,lh=w//dv,h//dv;o=np.zeros((lh,lw,4),f4);E.vol(o,lw,lh,F0/W*lw,np.array([*P,*np.asarray(cam).ravel(),t,*hot,*dk,den,st,N,thr,core,hole,ct],f4));o=cv2.GaussianBlur(o,(0,0),.9);return cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC)
I3=np.stack([A(1,0,0),A(0,0,1)*-1,A(0,1,0)])
def rollcam(a,b=0,c=0):
    q=np.radians(a);r=A(np.cos(q),0,np.sin(q));fw=nz(A(np.sin(np.radians(b)),1,np.sin(np.radians(c))));r=nz(r-fw*(r@fw));return np.stack([r,np.cross(fw,r),fw])
def space(t,q):
    "4.4..7.x outbound and 35..38 inbound: sun + planet limb + clouds + sea"
    w,h=W//q,H//q;s=w/1080
    out=t<20;v=t if out else 0
    # u: 0 at sea, 1 in space
    u=float(np.clip((t-4.35)/1.55,0,1)) if out else float(np.clip((37.75-t)/1.75,0,1))
    o=np.zeros((h,w,3),f4);sr=0
    if u>.30:
        o,_=sunscene(t,q)
        # sun drift: shift image so sun starts at the horizon line and moves to centre
        dy=int((1-ss(.3,1.,u))*(SUNY-H/2+60)*s);
        if dy:o=np.roll(o,dy,0)
        sy=H/2*s+dy;x=float(ss(.28,1.,u));hy=(1120+1100*x**1.6)*s;Rp=(9000-5600*x)*s;at=(70-34*x)*s
        L,a=limbimg(t,w/2+(-260*x)*s,hy+Rp,Rp,at,w/2,sy,1.,w,h);o=o*(1-a)+L
    if u<.5:
        z=5.5+700*u**2.2;el=.125;p=np.arctan((1230-H/2-80*u)/F0);S=seaimg(t,z,p,0,.062-.019*float(ss(0,.5,u)),el,w,h)
        if u<.06:k=1-u/.06;sy=(H/2-F0*np.tan(el-p))*s;S=rock(S,t,(w/2,sy),k) if k>0 else S
        if u<.3:
            e=t if out else t-DUR;S=gulls(S,e+3.*(not out),max(0,1-u/.1))
        m=float(ss(.34,.48,u));o=S*(1-m)+o*m
    c=np.exp(-((u-.36)/.085)**2)
    if c>.02: # through the cloud deck
        F_=fog(A(0,(t*2.2 if out else 11-(t-37.1)*2.2),0),rollcam(0,0,4),t,(1.9,.98,.66),(.40,.20,.30),den=5.5,st=.10,N=22,thr=.44,core=1.3,w=w,h=h,dv=4 if q==1 else 2);a=np.clip((1-F_[...,3:])*1.4,0,1)*min(1,c*1.25);o=o*(1-a)+F_[...,:3]*a
    return o.astype(f4)
# ---------- photon walk
R3=700.
def walk():
    r=np.random.RandomState(31);n=52000;d=r.normal(0,1,(n,3));d/=np.linalg.norm(d,axis=1)[:,None];l=.55+r.gamma(2.2,.30,n);st=d*l[:,None]
    k=np.fft.rfft(r.normal(0,1,(n,3)),axis=0);f=np.arange(len(k));k*=np.exp(-(f/14.)**2)[:,None]/np.maximum(f,1)[:,None]**.4;k[0]=0;sl=np.fft.irfft(k,n,axis=0);sl/=sl.std(0)
    p=np.cumsum(st,0);p-=np.linspace(0,1,n)[:,None]*p[-1];y=np.linspace(0,1,n);p*=.95;p+=sl*A(74,60,34)*(np.sin(np.pi*y)**.6)[:,None];p[:,2]+=y**.9*R3;p[:,0]+=60*np.sin(y*5)*y;p-=p[0];p[:,2]*=(R3-6)/p[-1,2];return p
WK=walk();NW=len(WK);I0=int(NW*.60)
# head index
HDk=K((14.9,I0-10),(16.4,I0),(20.6,I0+17.5),(21.2,I0+22),(22.0,I0+260),(23.2,I0+5200),(24.4,NW-1),(33,NW-1))
def wpos(i):
    a=int(i);b=min(a+1,NW-1);u=i-a;return WK[a]*(1-u)+WK[b]*u
_sm=np.stack([np.convolve(np.pad(WK[:,c],60,mode='edge'),np.hanning(11)/np.hanning(11).sum(),'same')[60:-60] for c in range(3)],1)
def spos(i):
    a=int(i);b=min(a+1,NW-1);u=i-a;return _sm[a]*(1-u)+_sm[b]*u
Dp=KL((14.9,30),(15.7,7.5),(16.6,5.2),(20.4,4.6),(21.1,7.),(22.0,80),(23.0,900),(23.9,1750),(24.9,1780),(25.5,900),(26.1,120),(26.5,14),(27,5))
AZp=K((14.9,-30),(17,-8),(20.6,30),(23.8,0),(27,0));ELp=K((14.9,20),(20.6,-8),(23.8,0),(27,0))
AIM=K((14.9,0),(21.0,0),(23.6,1),(24.7,1),(25.5,2),(27,2))
rb=np.random.RandomState(77);BX=6.;BL=rb.rand(900,3)*BX*3;BLS=rb.rand(900)
def dvec(az,el):az,el=np.radians(az),np.radians(el);return A(np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el))
def look(d,roll=0):
    r=nz(np.cross(d,A(0,0,1.)));dn=np.cross(d,r);q=np.radians(roll);return np.stack([r*np.cos(q)+dn*np.sin(q),dn*np.cos(q)-r*np.sin(q),d])
def photcam(t):
    hi=HDk(t);D=Dp(t);a=float(ss(np.log(230),np.log(1720),np.log(D))) if t<24.5 else AIM(t);T=spos(hi);mid=A(0,0,R3*.5);T=T*(1-min(a,1))+mid*min(a,1) if a<=1 else mid*(2-a);d=dvec(AZp(t),ELp(t));return T-d*D,look(d,K((14.9,24),(17.5,0),(20.6,-6),(23.5,0),(27,0))(t)),D,hi
def photon(t,q):
    w,h=W//q,H//q;s=w/1080;f=F0*s;P,cam,D,hi=photcam(t);far=float(ss(30,500,D));o=np.zeros((h,w,3),f4)
    # ambient plasma: deep crimson/indigo, warmer toward the core
    if D<400 and t<24.5:
        g=fog((spos(min(hi,I0+22.))-cam[2]*min(D,7.))*.16+A(3,0,0),cam,t,(1.5,.30,.10),(.05,.008,.05),den=6.,st=.12,N=22,thr=.42,core=0.,ct=5.,w=w,h=h,dv=5 if q==1 else 2);o+=np.maximum(g[...,:3],0)*(.85*(1-ss(120,400,D)))
    # big picture: glowing globe with core
    if D>40 or t>24.5:
        k=float(ss(40,700,D)) if t<24.5 else 1.;yy,xx=np.mgrid[0:h,0:w].astype(f4);x,y,z=proj((-P)[None],cam,f,w,h);z0=max(z[0],1.);Rp=R3*f/z0;r=np.sqrt((xx-x[0])**2+(yy-y[0])**2)/Rp
        n=NTX if (NTX:=nt(w,h)) is not None else 0;ins=np.clip((1.0-r)*Rp/3+.5,0,1);e=np.exp(-(r/.16)**2);bod=.030+.10*np.exp(-r*2.6)+.055*ss(.70,1.0,r);bod=bod*(1+.55*n*ss(.05,.5,r))
        c=(bod[...,None]*A(1.5,.34,.07)+e[...,None]*A(2.6,1.5,.75)*1.1+np.exp(-(r/.42)**2)[...,None]*A(.75,.25,.07)*.55)*ins[...,None]
        rim=np.exp(-np.abs(r-1)*Rp/(7*s))*1.5+np.exp(-np.maximum(r-1,0)*16)*.42*(r>1);c=c+rim[...,None]*A(1.3,.42,.08);c+=(np.exp(-((r-.71)*Rp/(2.2*s))**2)*.0)[...,None];o=o*(1-k)+c*k
    # path
    n0=max(0,int(hi)-(int(60) if D<12 else 10**9));m1=int(hi);i=np.arange(n0,m1+1);dec=1
    pts=WK[i];pts=np.vstack([pts,wpos(hi)]);age=(hi-np.append(i,hi))
    x,y,z=proj(pts-P,cam,f,w,h);ok=(z[:-1]>D*.08)&(z[1:]>D*.08)&(np.maximum(x[:-1],x[1:])>-60)&(np.minimum(x[:-1],x[1:])<w+60)&(np.maximum(y[:-1],y[1:])>-60)&(np.minimum(y[:-1],y[1:])<h+60)
    zz=np.maximum(z,1e-3);R=np.maximum(.026*f/zz,.70*s+.2);coc=np.abs(1-D/zz)*9*s*(1-far);R=np.sqrt(R*R+coc*coc);br=(np.maximum(.026*f/zz,.5*s)/R)
    if D<60:fade=np.exp(-age/26.)*(1-ss(12,60,D))+.42*ss(12,60,D)
    else:fade=np.full(len(age),.42*(1-far)+.115*far)
    # radial colour of path: hot white near the core to orange outside
    rad=np.linalg.norm(pts,axis=1)/R3;cc=A(1.9,1.35,.62)*(1-rad)[:,None]+A(2.0,.95,.24)*rad[:,None];S=np.empty((len(x)-1,9),f4);S[:,0]=x[:-1];S[:,1]=y[:-1];S[:,2]=R[:-1];S[:,3]=x[1:];S[:,4]=y[1:];S[:,5]=R[1:];S[:,6:]=cc[:-1]*(br[:-1]*fade[:-1])[:,None]*(1.5 if D<60 else 1.5)
    S=S[ok]
    if t>24.7:S[:,6:]*=float(1-ss(25.6,26.3,t))
    # straight dash line: 2 s way
    # balls in a periodic box around the camera
    hx,hy,hz=proj((wpos(hi)-P)[None],cam,f,w,h);near=float(1-ss(9,26,D)) if t<24.5 else 0.
    if near>0:
        ctr=P+cam[2]*D;Bp=(BL-ctr+BX*1.5)%(BX*3)-BX*1.5+ctr;jit=.05*np.sin(t*3+BLS[:,None]*A(40,70,90));Bp=Bp+jit
        dl_=np.linalg.norm(Bp[:,None]-pts[None,-14:],axis=2).min(1);Bp=Bp[dl_>.42];sz=.075+.0*dl_[dl_>.42];kn=np.arange(max(0,int(hi)-14),int(hi)+4);kd=np.where(kn<=hi,np.exp(-(hi-kn)*2.2),0);KP=WK[kn]+(WK[kn]-WK[np.maximum(kn-1,0)])*.0
        dirb=np.array([nz(nz(WK[j]-WK[j-1])-nz(WK[j+1]-WK[j])) for j in kn]);KP=KP+dirb*.115;allp=np.vstack([Bp,KP]);sz=np.append(sz,np.full(len(KP),.10));hot=np.append(np.zeros(len(Bp)),kd)
        x,y,z=proj(allp-P,cam,f,w,h);m=(z>.5)&(x>-90)&(x<w+90)&(y>-90)&(y<h+90);o_=np.argsort(-z[m]);X=x[m][o_];Y=y[m][o_];Z=z[m][o_];r=sz[m][o_]*f/Z;hk=hot[m][o_];ct=np.minimum(np.abs(1-D/Z)*16*s,60*s);b=np.empty((len(X),10),f4);b[:,0]=X;b[:,1]=Y;b[:,2]=r;b[:,3]=ct;fogk=np.exp(-Z/11.);b[:,4:7]=A(.85,.16,.13)+hk[:,None]*A(2.4,1.7,.8);b[:,7]=(.55+hk*4)*(.35+.65*fogk);b[:,8]=near*(.35+.65*fogk)*ss(.5,1.3,Z);b[:,9]=(Z-hz[0])*f/D*.6
        o=np.ascontiguousarray(o.astype(f4))
        L=np.array([hx[0],hy[0],0,7.,4.2,1.7,330*s],f4);b=np.ascontiguousarray(b);bk=b[Z>D];fr=b[Z<=D];E.balls(o,w,h,len(bk),bk.ravel() if len(bk) else np.zeros(10,f4),L,t)
    o=np.ascontiguousarray(o.astype(f4))
    if len(S):S=np.ascontiguousarray(S);E.segs(o,w,h,len(S),S.ravel())
    if near>0:E.balls(o,w,h,len(fr),fr.ravel() if len(fr) else np.zeros(10,f4),L,t)
    # head
    hk=float(1-ss(24.6,25.4,t));yy,xx=np.mgrid[0:h,0:w].astype(f4);r=np.sqrt((xx-hx[0])**2+(yy-hy[0])**2)/s;amp=(near+.45)*hk;sz=.35+.65*near
    G=(np.exp(-(r/(7*sz))**2)*16+np.exp(-r/(16*sz))*2.6)[...,None]*A(1,.88,.66)+(np.exp(-r/(75*sz))*.55+np.exp(-r/(260*sz))*.12*near)[...,None]*A(1.,.48,.16);o=(o+G*amp).astype(f4)
    if near>0: # flash rings at bounces
        ph=hi-int(hi)
    return o,D
_nt={}
def nt(w,h):
    if (w,h) not in _nt:
        r=np.random.RandomState(3);n=0
        for k,a in ((10,1),(22,.7),(50,.45),(110,.3)):n=n+a*cv2.resize(r.normal(0,1,(k*16//9,k)).astype(f4),(w,h),interpolation=cv2.INTER_CUBIC)
        _nt[(w,h)]=n/n.std()*.5
    return _nt[(w,h)]
# ---------- core
rc=np.random.RandomState(41);NC=420;CP=rc.uniform(-1,1,(NC,3))*A(5,8,8.5);CV=rc.normal(0,1,(NC,3))*.55;CH=rc.uniform(0,6.28,(NC,3))
TF=31.35  # fusion instant
def corepos(t):
    "hero nucleons: 4 come in as two pairs, then merge. returns pos, kind(0 proton,1 neutron)"
    def ap(a,b,t0,t1):
        u=np.clip((t-t0)/(t1-t0),0,1);u=1-(1-u)**2.2*(1-u*.0);return a*(1-u)+b*u
    c1=A(-1.05,0,.55);c2=A(1.05,0,-.55);o=.21;a=t*2.4;w1=A(np.cos(a),np.sin(a)*.6,np.sin(a))*o;w2=A(np.cos(a+1),np.sin(a+1)*.6,np.sin(a+1))*o
    p=[ap(A(-4.6,2,3.6),c1+w1,28.0,29.75),ap(A(-3.4,-1.0,-2.7),c1-w1,28.0,29.75),ap(A(4.6,1.4,-3.4),c2+w2,28.2,30.05),ap(A(3.6,-.8,3.4),c2-w2,28.2,30.05)]
    m=float(np.clip((t-30.35)/(TF-30.35),0,1))**2.6;tet=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])*.145;an=t*3.;Rm=np.array([[np.cos(an),0,-np.sin(an)],[0,1,0],[np.sin(an),0,np.cos(an)]]);tet=tet@Rm
    return np.array([p[i]*(1-m)+tet[i]*m for i in range(4)])
def core(t,q):
    w,h=W//q,H//q;s=w/1080;f=F0*s;D=KL((25.7,12),(26.8,9.),(29,7.6),(31.2,4.6),(TF+.1,4.4),(32.2,5.5),(32.8,6))(t);d=dvec(K((25.9,-16),(33,14))(t),4);cam=look(d,K((25.9,10),(33,-6))(t));P=-d*D;fu=t-TF
    fl_=0 if fu<0 else float(np.exp(-fu*3.2));bu=float(ss(0,1.45,fu))
    g=fog(P*.35+A(0,t*.35,0),cam,t*3,(.62,.60,2.1),(.012,.008,.09),den=7.,st=.12,N=22,thr=.41,core=.0,ct=5.5,w=w,h=h,dv=5 if q==1 else 2);o=np.maximum(g[...,:3],0)*A(.40,.33,.46)*(1-.35*float(ss(28.4,30.2,t)))*float(1);o=np.ascontiguousarray(o.astype(f4))
    X=(CP+CV*(t-26)*2.2+np.sin(CH+t*A(5,6,7))*.10+A(5,8,8.5))%(2*A(5,8,8.5))-A(5,8,8.5);cl_=np.linalg.norm(X-A(0,0,0),axis=1);keep=np.where(X[:,1]<1.2,np.linalg.norm(X[:,[0,2]],axis=1)>1.9+.25*np.maximum(-X[:,1],0),True);X=X[keep]
    if fu>0:n=X/np.linalg.norm(X,axis=1)[:,None];X=X+n*(fu*fu*2+fu*2.2)
    HP=corepos(t);al=np.vstack([X,HP]);sz=np.append(np.full(len(X),.17),np.full(4,.27));N_=len(X);nn=np.append(np.zeros(N_),[0,ss(29.7,29.95,t),0,ss(30.0,30.25,t)])
    x,y,z=proj(al-P,cam,f,w,h);m=(z>.6)&(x>-150)&(x<w+150)&(y>-150)&(y<h+150);od=np.argsort(-z[m]);I=np.where(m)[0][od];Z=z[I];b=np.empty((len(I),10),f4);b[:,0]=x[I];b[:,1]=y[I];r=sz[I]*f/Z;b[:,2]=r;hero=I>=N_;b[:,3]=np.where(hero,1.2*s,np.minimum(np.abs(1-D/Z)*26*s,70*s));fk=np.exp(-np.maximum(Z-D*.6,0)/7.)
    PR=A(2.3,.52,.13);NE=A(.22,.55,1.7);nk=nn[I][:,None];b[:,4:7]=PR*(1-nk)+NE*nk;b[:,7]=np.where(hero,1.5,.75)*(.4+.6*fk);b[:,8]=np.where(hero,1.,(.30+.70*fk)*ss(.6,2.,Z));b[:,9]=(Z-D)*f/D
    f1=float(np.exp(-abs(t-29.75)*7) if t>29.72 else 0);f2=float(np.exp(-abs(t-30.05)*7) if t>30.02 else 0)
    lt=1.3+6*fl_+2*(f1+f2);L=np.array([w/2,h/2-250*s*(1-ss(30,31.3,t)),-260*s,1.3*lt,1.25*lt,1.5*lt,620*s],f4);b=np.ascontiguousarray(b);E.balls(o,w,h,len(b),b.ravel(),L,t)
    for k_,c_,tt in ((f1,HP[:2].mean(0),0),(f2,HP[2:].mean(0),0)):
        if k_>.01:
            a_,b_,z_=proj((c_-P)[None],cam,f,w,h);yy,xx=np.mgrid[0:h,0:w].astype(f4);r=np.sqrt((xx-a_[0])**2+(yy-b_[0])**2)/s;o=(o+k_*(np.exp(-(r/(70*(1.5-k_)))**2)[...,None]*A(5,4.4,3.6)+np.exp(-r/(150*(1.6-k_)))[...,None]*A(.9,1.1,2.2)+(np.exp(-((r-420*(1-k_)-20)/14)**2)*k_)[...,None]*A(.8,.9,1.6))).astype(f4)
    if fu>-.25:
        yy,xx=np.mgrid[0:h,0:w].astype(f4);rx=(xx-w/2)/w;ry=(yy-h/2)/w;r=np.sqrt(rx*rx+ry*ry);an=np.arctan2(ry,rx)
        pre=float(ss(-.25,0,fu));
        if fu<0:o=o+(np.exp(-(r/.10)**2)*pre*3)[...,None]*A(1,.93,.8)
        else:
            ray=sum(a_*np.maximum(np.cos(an*n_+p_+fu*v_),0)**e_ for a_,n_,p_,v_,e_ in ((1,5,.4,.25,14),(.8,7,1.9,-.2,22),(.6,11,.2,.12,30),(.5,17,2.2,-.1,40)))
            R=fu*2.4+.02;sh=np.exp(-((r-R*.62)/(.010+.05*fu))**2)*np.exp(-fu*3.2)*.8
            G=np.exp(-(r/(.09+.55*bu))**2)*(5+5*bu)+ray*np.exp(-r/(.10+1.0*bu))*(1.5+3*bu)+sh+ (bu**2.6)*2.6
            o=o+G[...,None]*(A(1,.95,.88)*(1-bu)+A(1.0,.60,.17)*bu)
    return o.astype(f4)
def dive(t,q):
    "below the surface: billowing plasma, orange -> crimson"
    w,h=W//q,H//q;u=float(ss(14.7,16.6,t));y=np.interp(t,[14.4,15.4,16.8],[0,3.2,6.6]);hot=A(2.6,1.05,.20)*(1-u)+A(1.0,.22,.08)*u;dk=A(.42,.055,.008)*(1-u)+A(.06,.012,.045)*u
    g=fog(A(.3,y,.2),rollcam(14+(t-15)*16),t*2,hot,dk,den=9.,st=.075,N=28,thr=.41,core=.4*(1-u),hole=.16,ct=5.5,w=w,h=h,dv=4 if q==1 else 2);return np.maximum(g[...,:3],0).astype(f4)
def render(t,q=1):
    w,h=W//q,H//q;s=w/1080;ex=1.;bk=.30
    if t<4.35 or t>=37.75:o,sy=seashot(t,q);ex=.95
    elif t<5.95 or 36.0<t<37.75:o=space(t,q)
    elif t<14.7:o,_=sunscene(t,q)
    elif t<15.2:
        o,_=sunscene(t,q);k=float(ss(14.7,15.15,t));z=1+k*.6;o=o*(1-k)+dive(t,q)*k
    elif t<16.7:
        o=dive(t,q)
        if t>15.6:k=float(ss(15.6,16.65,t));o=o*(1-k)+photon(t,q)[0]*k
    elif t<25.7:o=photon(t,q)[0]
    elif t<26.6:k=float(ss(25.7,26.35,t));o=photon(t,q)[0]*(1-k)+core(t,q)*k
    elif t<32.45:o=core(t,q)
    elif t<33.0:
        k=float(ss(32.45,32.95,t));o=core(32.45,q)*(1-k)+sunscene(t,q)[0]*(1+2.5*(1-k))*k
    else:o,_=sunscene(t,q)
    # flight streaks of light on the way out
    if 32.45<t<36.4:o=streaks(o,t,q)
    o=np.nan_to_num(np.asarray(o,f4),nan=0.,posinf=30);return film(bloom(np.minimum(o*ex,40),.32,.95).astype(f4),1.12)
rk=np.random.RandomState(8);SK=rk.uniform(-1,1,(520,3))
def streaks(o,t,q):
    h,w=o.shape[:2];s=w/1080;f=F0*s;k=float(ss(32.5,33.3,t)*(1-ss(35.4,36.3,t)));zt=lambda tt:(t0_(tt));S=[]
    X=SK[:,0]*3.2;Y=SK[:,1]*4.6;L0=14.
    def zz(tt):return (SK[:,2]*7+7+spd(tt))%L0+.25
    z1=zz(t);z0=z1-.55;ok=(z0>.25)&(np.hypot(X,Y)>.35);x1,y1=w/2+X/z1*f,h/2+Y/z1*f;x0,y0=w/2+X/np.maximum(z0,.1)*f,h/2+Y/np.maximum(z0,.1)*f
    a=np.exp(-z1/5)*k*ss(L0,L0-3,z1);R=np.clip(.0045*f/z1,.7*s,3*s);S=np.empty((len(X),9),f4);S[:,0]=x0;S[:,1]=y0;S[:,2]=R;S[:,3]=x1;S[:,4]=y1;S[:,5]=R*.8;S[:,6:]=A(1.5,1.0,.45)*a[:,None]*.55;S=np.ascontiguousarray(S[ok]);o=np.ascontiguousarray(np.asarray(o,f4));E.segs(o,w,h,len(S),S.ravel());return o
spd=K((32,0),(33,4),(34,14),(35,27),(36.4,46))
def sheet(L,m,p='p.jpg',sz=(432,768)):
    L=[cv2.resize(l,sz,interpolation=cv2.INTER_AREA) for l in L]
    while len(L)%m:L.append(L[0]*0)
    cv2.imwrite(p,np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
if __name__=='__main__':
    if sys.argv[1]=='still':
        q=int(sys.argv[4]);L=[]
        for x in sys.argv[2].split(','):
            t0=time.time();im=render(float(x),q)[...,::-1];print(x,round(time.time()-t0,1),flush=True);L.append(im);cv2.imwrite(f's_{x}.jpg',im,[1,93])
        sheet(L,int(sys.argv[3]))
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 13 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{o}'.split(),stdin=subprocess.PIPE)
        t0=time.time()
        for i in range(a,b):p.stdin.write(render(i/FPS).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+o,o);print(o,round((time.time()-t0)/(b-a),1),flush=True)
