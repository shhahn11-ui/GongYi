# inside one light: a cut through the thin film, nm. electrons come from above, empty places from below
import numpy as np,ctypes,cv2
from scipy.interpolate import PchipInterpolator as PI_
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from tm import film
from post import dof,bloom
f4=np.float32;fl=np.ctypeslib.ndpointer(np.float32,flags='C');ci=ctypes.c_int;cf=ctypes.c_float
E=ctypes.CDLL('./n.so');E.atoms.argtypes=[fl,fl,ci,ci,cf,fl,fl,ci,fl,ci,fl]
W,H=1080,1920
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def K(*p):q=PI_(*zip(*p));a,b=p[0][0],p[-1][0];return lambda t:float(q(min(max(t,a),b)))
def KL(*p):k=K(*[(a,np.log(b)) for a,b in p]);return lambda t:float(np.exp(k(t)))
def ring(c,ax,ay,hub=0):
    a=np.arange(6)*np.pi/3+.52;return c+.14*(np.cos(a)[:,None]*ax+np.sin(a)[:,None]*ay)
X,Y,Z=np.eye(3)
def host(kind):
    P=[];tilt=lambda a:(X,np.cos(a)*Y+np.sin(a)*Z)
    # rings on a branching frame
    if kind==0:F=[((-.62,0,0),.5),((-.31,.0,0),-.3),((0,0,0),.3),((.24,0,0),.3),((.55,.06,0),-.5)]
    elif kind==1:F=[((0,0,0),0),((.31,.18,.03),.6),((-.31,.18,-.03),-.6),((0,-.36,0),.7),((.60,.36,.05),0)]
    else:F=[((-.24,0,0),0),((0,0,0),0),((.24,0,0),0),((0,.32,.05),.8),((0,-.32,-.05),-.8)]
    for c,a in F:P.append(ring(np.array(c),*tilt(a)))
    P=np.concatenate(P);keep=[]
    for i,p in enumerate(P):
        if all(np.linalg.norm(p-P[j])>.08 for j in keep):keep.append(i)
    P=P[keep];c=P.mean(0);d=P-c;n=np.linalg.norm(d,axis=1);far=n>np.percentile(n,58);Hh=P[far]+d[far]/n[far][:,None]*.12
    return np.concatenate([P,Hh]),np.concatenate([np.full(len(P),.128),np.full(len(Hh),.085)]),np.concatenate([np.zeros(len(P)),np.ones(len(Hh))])
def irid():
    P=[np.zeros((1,3))];R=[.21];T=[2]
    for k in range(3):
        q=Ro.from_rotvec(Z*k*2*np.pi/3).as_matrix()@Ro.from_rotvec(X*.95).as_matrix()
        for c in ((.30,.13,0),(.30,-.13,0),(.54,.24,0)):
            r=ring(np.array(c),X,Y)@q.T;P.append(r);R+=[.120]*6;T+=[0]*6
    return np.concatenate(P),np.array(R),np.array(T,float)
HT=[host(k) for k in range(3)];IR=irid()
r=np.random.RandomState(8);AT=[];MI=[];CEN=[];G=.90;m=0
CT=np.array([.030,.17,.33]);CEm=np.array([.135,.105,.165]);CB=np.array([.42,.17,.035]);CI=np.array([.60,.030,.022])
def add(P,Rr,T,c,q,col,ir):
    global m
    p=P@q.T+c;C=np.tile(col,(len(p),1));C[T==1]=C[T==1]*.6+.09
    if ir:C[T==2]=[.85,.72,.50]
    AT.append(np.concatenate([p,Rr[:,None],C],1));MI.append(np.full(len(p),m));CEN.append(c);m+=1
HERO=np.array([0,.25,0.]);add(*IR,HERO,Ro.from_euler('xyz',[1.2,.3,.2]).as_matrix(),CI,1)
for iz in range(-24,25):
    for ix in range(-14,15):
        for iy in range(0,5):
            c=np.array([ix*G+(iz%2)*.45,iy*G+.35,iz*G*.92])+r.uniform(-.2,.2,3)
            if np.linalg.norm(c-HERO)<.95:continue
            z=c[2]+.5*np.sin(c[0]*.6+1)+.3*np.sin(c[0]*1.7);lay=2 if z>5.6 else 0 if z<-5.6 else 1;ir=lay==1 and r.rand()<.075
            col=(CB,CEm,CT)[lay]*(1+r.uniform(-.22,.22))*(1+r.uniform(-.08,.08,3))
            add(*(IR if ir else HT[r.randint(3)]),c,Ro.random(random_state=r).as_matrix(),CI if ir else col,ir)
AT=np.concatenate(AT).astype(f4);MI=np.concatenate(MI);CEN=np.array(CEN)
tr=cKDTree(AT[:,:3]);nb=tr.query_ball_point(AT[:,:3],.62);O=np.zeros((len(AT),3),f4)
for i,q in enumerate(nb):
    d=AT[q,:3]-AT[i,:3];n=np.linalg.norm(d,axis=1);k=n>.01;O[i]=(d[k]/n[k][:,None]*(1-n[k]/.62)[:,None]).sum(0)
O/=np.percentile(np.linalg.norm(O,axis=1),90);BASE=np.concatenate([AT,np.zeros((len(AT),1),f4),O],1).astype(f4)
PH=r.uniform(0,6.28,(m,6))
# pairs: meeting place, time
q=np.random.RandomState(3);PR=[(HERO+[0,-.75,0],33.45,0)]
for i in range(13):
    while 1:
        p=np.array([q.uniform(-3.6,3.6),-.45,q.uniform(-4.8,4.8)])
        if all(np.linalg.norm(p-a[0])>(2.9 if a[2]==0 else 1.6) for a in PR):break
    PR.append((p,34.0+.95*(i/13)**.8,i+1))
def walk(seed,end,te,sgn):
    s=np.random.RandomState(seed);n=int(np.ceil((te-27.6)/.30))+1;x=end[0];z=end[2];P=[end.copy()]
    for k in range(n):
        z+=sgn*(.55+.5*s.rand())*(1 if k else .75);x+=s.uniform(-.75,.75);P.append(np.array([x,-.40-.15*s.rand(),z]))
    P=np.array(P[::-1]);T=te-.30*np.arange(len(P))[::-1];return T,P
WK=[(walk(100+i,p,t,1),walk(200+i,p,t,-1),t,p) for p,t,i in PR]
def pos(w,t):
    T,P=w;i=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-2));u=np.clip((t-T[i])/(T[i+1]-T[i]),0,1);u=float(ss(.15,.85,u));p=P[i]*(1-u)+P[i+1]*u;p=p.copy();p[1]-=.22*np.sin(np.pi*u);return p
D_=KL((27.6,27),(29.,22),(31,15),(33.3,7.6),(33.9,8.4),(35.2,14));EL=K((27.6,6),(30,-5),(33.3,7),(35.2,2));AZ=K((27.6,-24),(30.5,-6),(33.3,17),(35.2,24))
def setup(t):
    D=D_(t);el,az=np.radians(EL(t)),np.radians(AZ(t));T=np.array([0,0,.35]);d=np.array([-np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),-np.sin(el)]);P=T-D*d;a=np.cross(d,[0,0,1.]);a/=np.linalg.norm(a);b=np.cross(d,a);ro=.05*np.sin(t*.8);a,b=a*np.cos(ro)+b*np.sin(ro),b*np.cos(ro)-a*np.sin(ro);return P,np.stack([a,b,d]),D
EC=np.array([.12,.62,1.]);HC=np.array([1.,.50,.08]);RC=np.array([1.,.035,.02])
def render(t,q=1):
    P,C,D=setup(t);w,h=W//q,H//q;S=2;f=1488.*w/W
    j=.030*np.stack([np.sin(t*(7+k)+PH[:,k])+.6*np.sin(t*(13.3+2*k)+PH[:,k+3]) for k in range(3)],1).astype(f4);A=BASE.copy();A[:,:3]+=j[MI]
    fade=float(ss(28.0,29.2,t));L=[];SP=[]
    amb=np.array([.05,.045,.055])+RC*(1.6*(1-fade)+1.5*ss(34.0,34.9,t))
    for wa,wb,te,p in WK:
        hero=te==33.45;b=1.5 if hero else 1.
        if t<te:
            e,g=pos(wa,t),pos(wb,t);k=fade*(1+.18*np.sin(t*9+te*7));L+=[[*e,*(EC*1.5*k*b)],[*g,*(HC*1.35*k*b)]];SP+=[(e,EC,.17*b,k,0),(g,HC,.19*b,k,1)]
        else:
            u=t-te;fl_=np.exp(-u*(1.5 if hero else 4))*min(u/.05,1);L.append([*p,*(RC*(26 if hero else 9)*fl_)]);SP.append((p,np.array([1.,.045,.025]),.30*b*(1+u),fl_*2.4*b,2))
            ph=p+np.array([0,-.5*u,11*u]);SP.append((ph,np.array([1.,.045,.025]),.24*b,1.5*min(u/.08,1),3))
            L.append([*ph,*(RC*4*b)])
    he=float(ss(33.42,33.5,t)*np.exp(-max(t-33.5,0)*.8));A[MI==0,7]=he*7
    cam=np.array([*P,*C[0],*C[1],*C[2]],f4);im=np.zeros((h*S,w*S,3),f4);z=np.zeros((h*S,w*S),f4);li=np.array(L,f4)
    E.atoms(im,z,w*S,h*S,f*S,cam,np.ascontiguousarray(A),len(A),np.ascontiguousarray(li),len(li),amb.astype(f4))
    im=im/(1+im*.25);im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);im=im/(1-im*.25);z=cv2.resize(np.minimum(z,60),(w,h),interpolation=cv2.INTER_AREA)
    k=float(np.interp(D,[7,15,27],[24,18,12]));im=dof(np.ascontiguousarray(im),np.ascontiguousarray(z),D-.3,k,14)
    for p,c,rad,k,kind in SP:
        v=(p-P)@C.T;
        if v[2]<1:continue
        x,y=w/2+v[0]/v[2]*f,h/2+v[1]/v[2]*f;R=rad*f/v[2]
        def add(x,y,R,c,k,kind,sy=1.):
            B=R*7;x0,x1,y0,y1=int(max(0,x-B)),int(min(w,x+B+1)),int(max(0,y-B*sy)),int(min(h,y+B*sy+1))
            if x1<=x0 or y1<=y0:return
            yy,xx=np.mgrid[y0:y1,x0:x1].astype(f4);r_=np.hypot(xx-x,(yy-y)/sy)/R;g=.10*np.exp(-(r_/2.4)**2)
            if kind==1:s=np.exp(-((r_-.95)/.22)**2)*1.7+.10*np.exp(-r_**2)
            else:s=ss(1.1,.75,r_)*1.
            o=c*1.3+((.7 if kind==0 else .16)*np.exp(-(r_/.62)**2) if kind!=1 else .10*s)[...,None];im[y0:y1,x0:x1]+=k*(s[...,None]*o*1.7+g[...,None]*c*3)
        add(x,y,R,c,k,kind)
        if kind==3:
            for n in range(1,16):
                q_=p-np.array([0,0,.20*n]);q_[0]+=.20*np.sin(q_[2]*3.2)*min(n/3,1);v=(q_-P)@C.T;add(w/2+v[0]/v[2]*f,h/2+v[1]/v[2]*f,R*.55*(1-n/18),c,k*.5*(1-n/16),2)
    im=np.nan_to_num(im);fl2=1-fade
    wh=float(ss(34.15,34.9,t));im=im*(1-.75*wh)+np.array([1.05,.028,.030],f4)*.75*wh;im=im*(1-.9*fl2)+np.array([.75,.02,.022],f4)*.9*fl2
    return film(bloom((im*1.15).astype(f4),.32,.9).astype(f4))
