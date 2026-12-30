import numpy as np,ctypes,sys,cv2,os,time,subprocess
from scipy.interpolate import PchipInterpolator as PI_
from tm import film
from post import bloom
f4=np.float32
fl=np.ctypeslib.ndpointer(np.float32,flags='C');ci=ctypes.c_int;cf=ctypes.c_float
E=ctypes.CDLL('./c.so')
E.city.argtypes=[fl]*5+[ci,ci,cf,fl,ci];E.lamps.argtypes=[fl,ci];E.smoke.argtypes=[fl,ci,ci,cf,fl,ci,fl,cf,ci];E.splat.argtypes=[fl,ci,ci,ci,fl]
E.bead.argtypes=[fl,fl,ci,ci,cf,fl];E.shadowmap.argtypes=[fl,ci,fl,ci,fl,ci,fl];E.shell.argtypes=[fl,fl,fl,ci,ci,cf,fl,fl,fl,ci,ci,fl,ci,fl,ci]
W,H=1080,1920;F0=1488.;FPS=30;DUR=43.4;BOOM=36.75
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def K(*p):q=PI_(*zip(*p));a,b=p[0][0],p[-1][0];return lambda t:float(q(min(max(t,a),b)))
def KL(*p):k=K(*[(a,np.log(b)) for a,b in p]);return lambda t:float(np.exp(k(t)))
A=lambda *x:np.array(x,float)
def dirv(az,el):az,el=np.radians(az),np.radians(el);return A(np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el))
# ---------- fireworks
C0=A(0,560,330);SR=.15
def fib(n,seed,j):
    r=np.random.RandomState(seed);i=np.arange(n)+.5;z=1-2*i/n;p=i*np.pi*(3-5**.5);d=np.stack([np.sqrt(1-z*z)*np.cos(p),np.sqrt(1-z*z)*np.sin(p),z],1);d+=r.normal(0,j,(n,3));return d/np.linalg.norm(d,axis=1)[:,None]
RED=A(1.,.075,.05);TEAL=A(.10,.62,1.);GOLD=A(1.,.60,.22);GRN=A(.12,1.,.22);VIO=A(.72,.20,1.);PINK=A(1.,.22,.48);BLUE=A(.14,.32,1.);SIL=A(.85,.92,1.);AMB=A(1.,.42,.10);TR1=A(1.,.27,.12);TR2=A(.40,.72,1.)
class Burst:
    def __init__(s,c,R,birth,h1,t1,h2=None,t2=None,seed=0,n=300,vt=11.,life=2.35,main=0,tl=.75,inn=.49,bs=1.):
        s.c=np.array(c,float);s.R=R;s.b=birth;s.vt=vt;s.life=life;s.main=main;s.tl=tl;s.bs=bs;r=np.random.RandomState(seed+77)
        n2=0 if h2 is None else (155 if main else n//3);d1=fib(n,seed+1,.0 if main else .045);s.d=np.vstack([d1,fib(n2,seed+2,0.)]) if n2 else d1
        N=len(s.d);o=np.arange(N)<n;s.o=o;s.r0=np.where(o,.853,.50)*SR;s.Rm=R*np.where(o,1,inn)*(1+r.normal(0,.022,N));s.hc=np.where(o[:,None],h1,h2 if n2 else h1);s.tc=np.where(o[:,None],t1,t2 if n2 else t1);s.k=1.5
        s.dd=s.d+r.normal(0,.018,(N,3));s.dd/=np.linalg.norm(s.dd,axis=1)[:,None]
        M=230 if main else 110;s.M=M;u=(np.arange(M)+r.rand(N,M))/M;s.u=u**1.25;s.sj=r.normal(0,1,(N,M,3));s.sb=np.exp(r.normal(-.25,.75,(N,M)));s.ph=r.rand(N)*6.28;s.hb=np.exp(r.normal(0,.22,N))
    def pos(s,a,idx=slice(None)):
        a=np.asarray(a,float);e=1-np.exp(-s.k*a);g=s.vt*(a-e/s.k);w=ss(0,.05,a)[...,None];d=s.d[idx]*(1-w)+s.dd[idx]*w if a.ndim==1 else s.dd[idx][:,None,:]
        p=d*((s.r0[idx] if a.ndim==1 else s.r0[idx][:,None])+(s.Rm[idx] if a.ndim==1 else s.Rm[idx][:,None])*e)[...,None];p[...,2]-=g;return p   # relative to centre
    def lum(s,a):return float(np.clip(ss(0,.03,a),0,1)*(1-ss(s.life,s.life+.95,a)))
    def flash(s,a):return float(np.exp(-a/.09)*(a>=0))
MAIN=Burst(C0,176,0,RED,TR1,TEAL,TR2,0,420,main=1,tl=1.0)
SIDE=[Burst((-345,930,455),118,.28,VIO,VIO*.45+GOLD*.35,GOLD,GOLD,3,230),Burst((330,820,215),92,-.10,GRN,GOLD*.6,None,None,5,190),Burst((335,1150,640),135,.10,GOLD,AMB,None,None,7,240,vt=17,tl=1.1)]
F2=[Burst(C0,176,0,RED,TR1,TEAL,TR2,0,420,main=1,life=1.7,tl=1.)]
def fb(c,R,b,*a,**k):F2.append(Burst(c,R,b,*a,**k))
fb((-150,660,300),95,.7,GRN,GOLD*.55,None,None,11,200,life=1.5);fb((150,720,420),120,1.05,VIO,VIO*.4+GOLD*.3,GOLD,GOLD,13,240,life=1.6)
fb((-60,760,520),150,1.6,GOLD,AMB,None,None,15,280,vt=17,tl=1.2,life=1.7);fb((175,640,260),92,1.95,PINK,PINK*.4+GOLD*.3,SIL,SIL*.6,17,200,life=1.5)
fb((-165,700,350),115,2.45,BLUE,SIL*.5,RED,GOLD*.6,19,240,life=1.5);fb((60,680,440),140,2.95,RED,GOLD*.7,GRN,GRN*.5,21,300,life=1.35)
fb((-130,760,270),100,3.45,SIL,SIL*.45,None,None,23,230,life=1.5);fb((190,800,380),130,3.8,GOLD,AMB,VIO,VIO*.5,25,250,life=1.5);fb((-150,800,560),135,4.3,PINK,PINK*.4+GOLD*.3,GOLD,GOLD,27,250,life=1.05);fb((30,900,360),110,4.75,GRN,GOLD*.5,None,None,29,220,life=.9)
FE=DUR-BOOM
for b in SIDE+[MAIN]:
    import copy;q=copy.copy(b);q.b=b.b+FE-.86;F2.append(q)
_ag=K((0,.86),(.8,1.04),(1.8,1.2),(2.8,1.29),(4,1.31),(24.2,1.34))
def age(t):
    if t<24.2:return _ag(t)
    return 1.34*(1-np.clip((t-24.2)/3.55,0,1))**3
def bursts(t):
    if t<BOOM:a=age(t);return [(b,a-b.b) for b in ([MAIN]+(SIDE if t<4.6 else []) if t<27.7 else [])]
    w=t-BOOM;return [(b,w-b.b) for b in F2]
LM=np.zeros((120000,7),f4);NL=E.lamps(LM.ravel(),120000);LMP=None
_b=np.zeros(120000*7,f4);NL=E.lamps(_b,120000);LM=_b[:NL*7].reshape(-1,7).astype(float)
# ---------- hero star
_hd=MAIN.dd[:420];HI=int(np.argmax(_hd@dirv(104,9)));HD=_hd[HI];HAZ=float(np.degrees(np.arctan2(HD[0],HD[1])));HEL=float(np.degrees(np.arcsin(HD[2])))
def hero(a):return MAIN.pos(np.array([a]),slice(HI,HI+1))[0]
# ---------- camera
AZ=K((0,0),(2.9,2),(5,38),(7,76),(8.6,HAZ-5),(10.4,HAZ+3),(11.6,HAZ+8),(12.4,HAZ+45),(13.8,HAZ+112),(16,HAZ+120),(20,HAZ+126),(23.9,HAZ+134),(25.4,HAZ+178),(27,HAZ+190),(28.6,HAZ+198),(32.4,HAZ+210),(34.5,HAZ+212),(36.7,HAZ+214),(38.3,360),(DUR,360))
EL=K((0,36),(2.8,35),(5,3),(7,-6),(8.6,-5),(10.4,8),(11.6,8),(13.6,-7),(16,-5),(20,-9),(23.9,-6),(25.4,-13),(27,-20),(28.6,-15),(32.3,-13),(35,-15),(36.7,-8),(38.3,36),(DUR,36))
DD=KL((0,520),(2.8,508),(5,482),(7,470),(8.4,448),(9.4,300),(10.3,130),(11.1,14),(12.0,1.1),(13.2,.15),(14.4,.088),(16,.072),(18.2,.069),(23.0,.060),(24.1,.066),(24.8,.5),(25.35,12),(25.9,120),(26.4,120),(26.9,24),(27.4,2.9),(27.9,1.22),(28.8,.98),(32.2,.86),(33.4,1.02),(35.4,.97),(36.3,.95),(36.75,.9),(37.35,60),(37.9,420),(38.8,520),(DUR,520))
OF=K((0,13),(2.8,13),(5,1.5),(8,0),(27,0),(28.5,-1.2),(36.7,-1),(38.3,13),(DUR,13))
def setup(t):
    a=age(t);h=hero(a);w=float(ss(8.5,10.3,t)*(1-ss(25.2,26.35,t))) if t<30 else 0.
    T=h*w;D=DD(t);d=dirv(AZ(t),EL(t));P=T-D*d
    o=np.radians(OF(t));r=np.cross(d,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,d);fw=d*np.cos(o)-u*np.sin(o);dn=np.cross(fw,r)
    if BOOM<t<BOOM+1.6:
        s=np.exp(-(t-BOOM)*3)*.012;q=np.array([np.sin(t*71),np.cos(t*93)])*s;fw=fw+r*q[0]+dn*q[1];fw/=np.linalg.norm(fw);r=np.cross(fw,[0,0,1.]);r/=np.linalg.norm(r);dn=np.cross(fw,r)
    return P,np.stack([r,dn,fw]),D,h   # P relative to C0
KC=lambda D:float(np.interp(np.log(D),np.log([.06,1,10,60,250]),[26,24,12,2.5,0]))
def proj(rel,cam,f,w,h):
    q=rel@cam.T;z=q[:,2];zz=np.maximum(z,1e-4);return w/2+q[:,0]/zz*f,h/2+q[:,1]/zz*f,z
def sprites(im,rel,size,col,B,cam,f,w,h,D,rmin=.8,zb=None,cap=70,far=None,zmin=None,mul=None):
    s=w/1080;x,y,z=proj(rel,cam,f,w,h);k=KC(D);zz=np.maximum(z,1e-3)
    r=np.maximum(size*f/zz,rmin*s);r=np.minimum(r,26*s);fx=B*np.pi*r*r;c=k*np.abs(1-D/zz)*s if k>0 else 0*zz;R=np.minimum(np.sqrt(r*r+c*c),cap*s)
    if far is not None:fx=fx*np.minimum(1,far/zz)
    if zmin is not None:fx=fx*ss(zmin*.4,zmin,z)
    if mul is not None:fx=fx*mul
    m=(z>(zmin*.4 if zmin else D*.03))&(x>-R)&(x<w+R)&(y>-R)&(y<h+R)&(fx>1e-4)
    if zb is not None:
        xi=np.clip(x,0,w-1).astype(int);yi=np.clip(y,0,h-1).astype(int);m&=(z<zb[yi,xi]*1.012+3)
    if not m.any():return
    p=np.empty((int(m.sum()),6),f4);p[:,0]=x[m];p[:,1]=y[m];p[:,2]=R[m];p[:,3:]=(col[m] if col.ndim==2 else col[None])*fx[m][:,None];E.splat(im,w,h,len(p),np.ascontiguousarray(p).ravel())
def fire(im,mir,t,P,cam,f,w,h,D,skip,zb,hz=1.):
    BK=1+7*float(ss(6,.5,D))*(1 if t<25 else 0)
    "all bursts; mir=mirrored copy for the water"
    for b,a in bursts(t):
        if a<=0:continue
        L=b.lum(a)*(1 if b.main or t>BOOM else float(1-ss(2.7,4.5,t)));off=b.c-C0-P;main=b.main
        def go(target,p,size,col,B,rmin,mul,m2=False):
            rel=p+off
            if m2:rel=p+(b.c-C0);rel=rel+C0;rel[:,2]*=-1;rel=rel-(C0+P)
            sprites(target,rel,size,col,B,cam,f,w,h,D,rmin,None if (m2 or D<30) else zb,zmin=(3. if D>30 else None),mul=mul)
        if L>0:
            N=len(b.d);S=np.minimum(b.tl,a*.92);aa=a-b.u*S;aa=np.maximum(aa,0);pt=b.pos(aa)
            dr=(b.u*S);pt=pt+b.sj*(.04+dr*1.15)[...,None]*min(1,a*1.2)*(b.R/150);pt[...,2]-=2.5*dr*dr
            tb=b.sb*np.exp(-b.u*2.0)*(1-b.u)**.6*L*b.bs*((.12+.88*float(ss(0,.16,a))) if t<BOOM else 1.)*(1+3*float(ss(6,.5,D))*(t<25));tb=tb*(1-.65*ss(b.life-.2,b.life+.5,a)*(np.sin(b.ph[:,None]*9+b.u*60+a*30)>0))
            if main and skip:tb[HI]*=0
            sel=tb>.012;col=np.repeat(b.tc[:,None,:],b.M,1)[sel];hot=np.exp(-b.u[sel]*7)[:,None];col=col*(1-.5*hot)+b.hc.repeat(b.M,0).reshape(N,b.M,3)[sel]*.5*hot;pp=pt[sel];tt=tb[sel]
            if t<27.6 or t>BOOM:
                go(im,pp,.045,col,1.55,.82,tt)
                if mir is not None:go(mir,pp[::4],.05,col[::4],5,.9,tt[::4],True)
            hp=b.pos(np.full(N,a));hm=b.hb*L
            if main and skip:hm=hm.copy();hm[HI]=0
            hg=hz if main else 1
            go(im,hp,.013,b.hc*.92+.08*np.array([1,.9,.8]),15*hg*BK,1.45,hm)
            if mir is not None:go(mir,hp,.013,b.hc,16,1.5,hm,True)
        F=b.flash(a)
        if F>.01 and t>BOOM and a<.6:
            for S_,B_ in ((2.,60),(12.,9)):
                rel=(b.c-C0-P)[None];x,y,z=proj(rel,cam,f,w,h);R=min(S_*f/max(z[0],1),w*1.2)
                E.splat(im,w,h,1,np.array([x[0],y[0],R,*(np.array([1,.86,.66])*B_*F*np.pi*R*R*.12)],f4))
def hcol(t):
    r=RB(t);a=float(ss(.42,.48,r));b=float(ss(.70,.76,r));return BLUE*(1-a)+(GRN*(1-b)+RED*b)*a
def lights(t,D_=500):
    C=np.zeros(3);c=C0*1.;W_=0;B=[]
    for b,a in bursts(t):
        if a<=0:continue
        l=(1 if b.main or t>BOOM else float(1-ss(2.7,4.5,t)))*b.lum(a)*(.35+.9*np.exp(-a*.9))+b.flash(a)*2.2;q=(b.hc.mean(0)*.5+b.tc.mean(0)*.5)*l*(b.R/150)**2;C+=q
        gone=float(1-ss(1.6,4.5,a)) if t>BOOM else 1.
        B.append([*b.c,b.R*(.55+.25*min(a/2,1.5)),*(q*(1+9*float(ss(250,480,D_)))+.0),float(ss(.05,1.1,a))*.62*gone*(b.main*.35+.65)])
    return c,C,B
_kr=np.random.RandomState(4);NH=1500;_hs=np.exp(_kr.uniform(np.log(.016),np.log(26),NH));_hj=_kr.normal(0,1,(NH,3));_hb=np.exp(_kr.normal(0,.7,NH))
RB=K((14.0,1.),(18.0,.985),(19.55,.95),(20.05,.70),(20.85,.665),(21.3,.42),(22.6,.40),(23.9,.40),(24.7,1.))
CU=K((14.2,0),(15.5,1.),(17.9,1.),(18.9,0))
# ---------- shell
SB=np.vstack([MAIN.d[MAIN.o]*.853,MAIN.d[~MAIN.o]*.50]);SBR=np.where(MAIN.o,.070,.063);_q=np.random.RandomState(8);SAZ=np.radians(HAZ+205);A0=A(np.cos(SAZ),-np.sin(SAZ),0);D0_=A(np.sin(SAZ),np.cos(SAZ),0);UZ=A(0,0,1)
SCOL=np.where(MAIN.o[:,None],A(.62,.15,.10),A(.10,.34,.52))*np.exp(_q.normal(0,.13,(len(SB),1)))
GRV=[]
for sd in (-1,1):
    n_=2600;r_=np.sqrt(_q.rand(n_))*.93;p_=_q.rand(n_)*6.283;GRV.append(np.stack([np.zeros(n_)-sd*(-.012)*0+sd*_q.uniform(.0,.045,n_),r_*np.cos(p_),r_*np.sin(p_)],1))
SL=KL((27.5,6.),(28.0,1.6),(28.45,.12),(28.75,.0001));TH=K((32.35,0),(33.5,74),(35.45,74),(36.35,0))
def shellscene(t,P,cam,f,w,h,ex,cl):
    a=age(t) if t<BOOM else 0;th=np.radians(TH(t));sl=SL(t);hs=[];bl=[];closing=t<28.8
    pw=MAIN.pos(np.full(len(SB),a))/SR if a>1e-7 else SB
    off=(sl if closing else 0)+ (np.sin(th)*1.035 if not closing else 0)
    for sd in (-1,1):
        n=-sd*np.cos(th)*A0-np.sin(th)*D0_;s_=np.cross(UZ,n);c=sd*off*A0;hs.append([*c,*n,*UZ,*s_,(sd>0)*1.+(10 if closing else 0)])
        m=((SB@A0>0)==(sd>0))&((th<.02)|(np.abs(SB@A0)>.095))
        if closing:q=pw[m]
        else:
            l=SB[m];x=l@A0;y=l@D0_;z=l[:,2];ex_=-sd*n;ey=np.cross(UZ,ex_);q=c+x[:,None]*ex_+y[:,None]*ey+z[:,None]*UZ
        ds=np.abs(SB[m]@A0);ao=np.where(closing,.75,np.clip(1-ds*2.2,.35,1));bl.append(np.column_stack([q,SBR[m],SCOL[m],ao]))
        if th>.02:
            for R0_,nr,br,cc in ((.853,34,.070,A(.62,.15,.10)),(.50,21,.063,A(.10,.34,.52))):
                an=np.arange(nr)/nr*2*np.pi+.1;ex_=-sd*n;ey=np.cross(UZ,ex_);q=c+sd*.018*ex_+R0_*np.cos(an)[:,None]*ey+R0_*np.sin(an)[:,None]*UZ;v_=.8+.45*((np.arange(nr)*.618)%1);bl.append(np.column_stack([q,np.full(nr,br),v_[:,None]*cc,np.full(nr,.95)]))
            g=GRV[(sd+1)//2];ex_=-sd*n;ey=np.cross(UZ,ex_);q=c+g[:,:1]*ex_+g[:,1:2]*ey+g[:,2:]*UZ;gr=.5+.8*((np.arange(len(q))*.618)%1);bl.append(np.column_stack([q,.013+.012*((np.arange(len(q))*.377)%1),gr[:,None]*A(.085,.08,.082),np.full(len(q),.75)]))
    if closing is False and th<.02:bl=[np.zeros((1,8))]
    B=np.concatenate(bl).astype(f4);Hs=np.array(hs,f4)
    if closing and t<27.5:Hs=Hs[:0]
    r,d=cam[0],-cam[1];key=-cam[2]*.62+r*.62+d*.75;key/=np.linalg.norm(key);ka=np.cross(key,UZ);ka/=np.linalg.norm(ka);kb=np.cross(key,ka);rim=cam[2]*.55-r*.8+d*.35;rim/=np.linalg.norm(rim);g=np.array([*key,*ka,*kb,*rim,*UZ,*cl],f4)
    N=1500;sm=np.zeros(N*N,f4);E.shadowmap(sm,N,g,len(B),B.ravel(),len(Hs),Hs.ravel() if len(Hs) else np.zeros(1,f4))
    o=np.zeros((h,w,3),f4);al=np.zeros((h,w),f4);zb=np.zeros((h,w),f4);E.shell(o,al,zb,w,h,f,np.array([*(P/SR),*cam.ravel()],f4),g,sm,N,len(B),B.ravel(),len(Hs),Hs.ravel() if len(Hs) else np.zeros(1,f4),ex);return o,al,zb
def render(t,q=1):
    w,h=W//q,H//q;f=F0/q;P,cam,D,hp=setup(t);k=KC(D);bs=1 if k<2 else 2 if k<6 else 4;cw,ch=w//bs,h//bs
    if q>1:bs=max(1,bs//q);cw,ch=w//bs,h//bs
    LPc,LCc,SMK=lights(t,D);G=np.array([*(C0+P),*cam.ravel(),*LPc,*LCc,t],f4)
    im=np.zeros((ch,cw,3),f4);zb=np.zeros((ch,cw),f4);R=np.zeros((ch,cw,3),f4);M=np.zeros((ch,cw),f4);N=np.zeros((ch,cw,2),f4)
    E.city(im,zb,R,M,N,cw,ch,f/bs,G,(4 if bs==1 else 3) if q<3 else 1)
    up=lambda x,i=cv2.INTER_LINEAR:cv2.resize(x,(w,h),interpolation=i) if bs>1 else x
    water=M.max()>0
    if water:
        s=cw/1080;mir=np.zeros((ch,cw,3),f4)
        l=LM[(LM[:,1]>480)&(LM[:,1]<760)|(np.abs(LM[:,0]+235)<14)];rel=l[:,:3].copy();rel[:,2]*=-1
        sprites(mir,rel-(C0+P),l[:,3],l[:,4:],3.2,cam,f/bs,cw,ch,D,.8,far=600,zmin=2)
        fire(None,None,-1,P,cam,f/bs,cw,ch,D,0,None) if 0 else None
        dm=np.zeros((ch,cw,3),f4);fire(dm,mir,t,P,cam,f/bs,cw,ch,D,D<2.5,None)
        R=R+mir*(1. if True else 0);nd=float(np.clip((C0+P)[2]/60,0,1));sv=[(9,1.6),(38,3),(95,7)];Q=sum(k_*cv2.GaussianBlur(R,(0,0),sigmaX=b_*s,sigmaY=a_*s*(1-.6*nd)) for (a_,b_),k_ in zip(sv,(.34,.38,.28)))
        yy,xx=np.mgrid[0:ch,0:cw].astype(f4);amp=170*s*(1-.55*nd);Q=cv2.remap(Q,xx+N[...,0]*amp*.18,yy+N[...,1]*amp,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        im+=Q*M[...,None]*(1+1.3*np.clip(N[...,1:]*2.,-.6,.9))*1.35
        im+=(M[...,None]>.02)*LCc.astype(f4)*(.006+.55*np.clip(N[...,1:]-.10,0,1)**1.6)*float(1-.93*nd)
    if bs>1 or k>=1:im=cv2.GaussianBlur(im,(0,0),max(k*.55/bs/q,.4));im=np.ascontiguousarray(up(im));zb=np.ascontiguousarray(up(zb,cv2.INTER_NEAREST))
    sprites(im,LM[:,:3]-(C0+P),LM[:,3],LM[:,4:],float(np.interp(np.log(D),np.log([.1,3,30]),[34,16,4.6])),cam,f,w,h,D,1.0,zb,far=700,zmin=2)
    if SMK and D>3:
        lw,lh=w//(6 if q<3 else 2),h//(6 if q<3 else 2);S=np.zeros((lh,lw,4),f4);E.smoke(S,lw,lh,f*lw/w,G,len(SMK),np.array(SMK,f4).ravel(),t if t>BOOM else 3+age(t),18);S=cv2.resize(cv2.GaussianBlur(S,(0,0),1.3),(w,h),interpolation=cv2.INTER_CUBIC)*float(ss(90,380,D) if t<BOOM else ss(120,420,D));im=im*(1-S[...,3:])+np.maximum(S[...,:3],0);im=np.ascontiguousarray(im.astype(f4))
    bead=D<2.6 and t<25.5
    fire(im,None,t,P,cam,f,w,h,D,bead,zb,hz=float(1-ss(27.0,27.6,t)) if t<BOOM else 1)
    if bead or (8<t<25.6):
        a=age(t);v=hero(a)-hero(a-.01);v/=np.linalg.norm(v);ds=_hs;pp=hp-v*ds[:,None]+_hj*(.0035+.045*ds)[:,None]*.8;fd=float(ss(8.,9.5,t)*(1-ss(24.6,25.6,t)))
        sprites(im,pp-P,(.0005+.006*np.minimum(ds,1.5)),A(1.,.40,.13)*.55+.45*hcol(t),float(np.interp(np.log(D),np.log([.08,1,6]),[1.5,1.1,3.])),cam,f,w,h,D,.8,mul=_hb*fd*np.exp(-ds/14)*np.where(ds<.3,.55,1.))
    if bead:
        U=.0105;rb=RB(t);cu=CU(t);x=cam[0];u=-cam[1];b_=-cam[2];c1=b_*.70-x*.72;c2=b_*.72+u*.62+x*.22;c1/=np.linalg.norm(c1);c2/=np.linalg.norm(c2)
        o=(P-hp)/U;hf=1.;bq=1 if D<.5 else 1;ww,hh=(w*3//4,h*3//4) if q==1 else (w,h);B=np.zeros((hh,ww,3),f4);Al=np.zeros((hh,ww),f4)
        E.bead(B,Al,ww,hh,f*ww/w,np.array([*o,*cam.ravel(),*(-v),rb,cu,t*.55,hf,*c1,*c2,.11 if q<3 else .25],f4))
        if ww!=w:B=cv2.resize(B,(w,h),interpolation=cv2.INTER_CUBIC);Al=cv2.resize(Al,(w,h),interpolation=cv2.INTER_LINEAR)
        g=float(ss(2.6,1.2,D));im=im*(1-Al[...,None]*g)+np.maximum(B,0)*g;im=im.astype(f4)
    if 26.9<t<BOOM+.02:
        o,al,z=shellscene(t,P,cam,f,w,h,2 if q<3 else 1,(A(.10,.08,.075)));fa=float(ss(26.9,27.2,t));im=(im*(1-al[...,None]*fa)+o*fa).astype(f4)
        if t<27.65:fire(im,None,t,P,cam,f,w,h,D,0,zb,hz=.5*float(1-ss(27.0,27.6,t)))
    if BOOM-.45<t<BOOM+.6:
        e=float(ss(BOOM-.45,BOOM,t)**3*1.2) if t<BOOM else 0;fl_=float(np.exp(-(t-BOOM)/.075)) if t>=BOOM else 0
        yy,xx=np.mgrid[0:h,0:w].astype(f4);r2=((xx-w/2)**2+(yy-h/2)**2)/(w*w);im=(im+(e*np.exp(-r2*18)+fl_*(6*np.exp(-r2*2.2)+3))[...,None]*np.array([1,.80,.55],f4)).astype(f4)
    im=np.nan_to_num(im,nan=0.,posinf=30);o=film(bloom(im*1.06,.42,.85).astype(f4),1.1);return o
def sheet(L,m,p='p.jpg'):
    L=[cv2.resize(l,(432,768),interpolation=cv2.INTER_AREA) for l in L]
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
