import numpy as np,cv2,ctypes,sys,os
from scipy.fft import rfft2,irfft2
f4=np.float32;fl=np.ctypeslib.ndpointer(np.float32,flags='C');ci=ctypes.c_int;cf=ctypes.c_float
T=ctypes.CDLL('./t.so');T.strand.argtypes=[fl,fl,ci,ci,ci,ci,fl,fl,fl,cf,cf];T.tube.argtypes=[fl,fl,ci,ci,ci,fl,cf,cf]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
os.makedirs('tx',exist_ok=True)
def fbm(h,w,seed,beta,lo=0,hi=1e9,ax=1.,ay=1.):
    r=np.random.RandomState(seed);n=r.standard_normal((h,w)).astype(f4);G=rfft2(n,workers=2);fy=np.fft.fftfreq(h)[:,None]*h*ay;fx=np.fft.rfftfreq(w)[None]*w*ax;k=np.sqrt(fx*fx+fy*fy).astype(f4);k[0,0]=1
    a=k**(-(beta)/2)*(k>=lo)*np.exp(-(k/hi)**2);a[0,0]=0;x=irfft2(G*a,s=(h,w),workers=2).astype(f4);return x/x.std()
def wb(x,s):
    p=int(s*3)+1;return cv2.GaussianBlur(cv2.copyMakeBorder(cv2.copyMakeBorder(x,0,0,p,p,cv2.BORDER_WRAP),p,p,0,0,cv2.BORDER_REPLICATE),(0,0),s)[p:-p,p:-p]
def dump(n,a):
    a.tofile(f'tx/{n}.bin');print(n,a.shape,a.dtype,flush=True)
def iris():
    W,H=8192,1536;r=np.random.RandomState(4);h=np.zeros((H,W),f4);tn=np.full((H,W),.3,f4);v=np.arange(H)/H
    n1=fbm(H,W,1,2.4,4,900);h[:]=.10+.035*n1
    NC=46;cv=np.concatenate([r.uniform(.30,.46,26),r.uniform(.46,.86,NC-26)]);cth=np.sort(r.rand(26));cth=np.concatenate([(np.arange(26)+r.uniform(-.3,.3,26))/26,r.rand(NC-26)]);cs=np.concatenate([r.uniform(.010,.021,26),r.uniform(.004,.013,NC-26)]);cl=np.concatenate([r.uniform(.05,.11,26),r.uniform(.03,.07,NC-26)])
    def push(th0,V,k=1.):
        o=np.full(len(V),th0)
        for a,b,s,l in zip(cth,cv,cs,cl):
            d=(th0-a+.5)%1-.5
            if abs(d)>.09:continue
            g=np.clip(1-((V-b)/l)**2,0,1);e=(s*k)**2*g;o=o+np.sign(d)*(np.sqrt(d*d+e)-abs(d))*np.exp(-(d/.05)**2)
        return o
    mm=lambda V:(2.+4.1*V)*2*np.pi/W # mm per texel
    def st(th0,v0,v1,wm,lev,th,tone,slope=0.,wav=.001,crypt=1.,taper=.08):
        a,b=int(v0*H),int(v1*H);V=np.arange(a,b)/H
        if len(V)<8:return
        p=r.rand()*6.28;f=r.uniform(10,34);x=th0+slope*(V-v0)+wav*.6*np.sin(V*f+p)+wav*.5*np.sin(V*f*2.3+p*3)
        x=x+(push(th0,V,crypt)-th0) if crypt>0 else x
        e=np.minimum(ss(0,taper,V-v0),ss(0,taper,v1-V));hw=wm/mm(V)*(.35+.65*e)*(1+.18*np.sin(V*f*1.7+p))
        T.strand(h,tn,W,H,a,b-a,np.ascontiguousarray(x*W,f4),np.ascontiguousarray(hw,f4),np.ascontiguousarray(lev*(.55+.45*e)+.03*np.sin(V*f*.7+p),f4),th,tone)
    u=r.uniform
    for i in range(6000):a=u(0,.75);st(r.rand(),a,min(1,a+u(.2,.7)),u(.004,.010),u(.12,.30),.05,u(.1,.6),r.normal(0,.035),.0012,.35)
    for i in range(2900):a=u(.27,.42);st(r.rand(),a,u(.80,1.0),u(.006,.018),u(.32,.50),.09,u(.2,.8),r.normal(0,.030),.0006,1.)
    for i in range(900):a=u(.28,.38);st(r.rand(),a,u(.72,1.0),u(.012,.030),u(.46,.62),.15,u(.35,1),r.normal(0,.022),.0008,1.1)
    for i in range(2400):st(r.rand(),u(0,.03),u(.22,.37),u(.006,.016),u(.36,.56),.08,u(.2,.9),r.normal(0,.03),.0012,.0)
    for i in range(420):st(r.rand(),u(0,.03),u(.28,.39),u(.012,.024),u(.52,.62),.12,u(.4,1),r.normal(0,.03),.0015,.0)
    # collarette: braided wavy ring of cords
    X=np.arange(W)
    for q in range(26):
        c=.335+.012*r.normal();s=np.zeros(W)
        for f in range(2,60):s+=np.sin(X/W*6.2832*f+r.rand()*6.28)*(.030/ (1+f*.16))*r.normal(0,.55)
        base=np.zeros(W)
        rr=np.random.RandomState(77)
        for f in range(3,34):base+=np.sin(X/W*6.2832*f+rr.rand()*6.28)*.020/(1+f*.05)*rr.normal(0,.6)
        y=(c+base+s*.55)*H;on=np.sin(X/W*6.2832*r.randint(3,9)+r.rand()*6.28)>-.35
        P=np.stack([X,y,np.full(W,u(5,13))*(.75+.25*np.sin(X/W*6.2832*r.randint(20,60)))],1)[::6].astype(f4);tt=np.zeros((H,W),f4);ti=np.zeros((H,W),f4)
        P[~on[::6],2]=.0;T.tube(tt,ti,W,H,len(P),np.ascontiguousarray(P),1.,1.);m=tt>.8;z=.58+.02*q/3+tt/90;m&=z>h;h[m]=z[m];tn[m]=u(.45,1)
    # furrows
    V=v[:,None];Xn=np.arange(W)[None]/W*6.2832
    for c,wd,d in ((.60,.012,.13),(.74,.014,.16),(.87,.012,.13)):
        ph=r.rand(4)*6.28;yy=c+.012*np.sin(Xn*3+ph[0])+.008*np.sin(Xn*7+ph[1]);am=ss(-.3,.6,np.sin(Xn*2+ph[2])+.4*np.sin(Xn*5+ph[3]));h-=(d*am*np.exp(-((V-yy)/wd)**2)).astype(f4)
    # pupillary ruff
    bd=.5+.5*np.sin(Xn*95+3*np.sin(Xn*7)+1.5*np.sin(Xn*19));bd=ss(-1.6,1.6,fbm(8,W,41,1.,30,260)[:1])*.75+.25*bd;ru=np.exp(-((V-.010)/(.010+.009*bd))**2)*(.80+.20*bd);h=np.maximum(h*ss(-.01,.03,V),(ru*.62).astype(f4));ruf=np.clip(ru*1.4,0,1).astype(f4)
    h+=.004*fbm(H,W,3,1.4,120,2000,ax=.35,ay=2.5);h=wb(h,1.5);tn=wb(tn,1.3)
    pg=fbm(H,W,9,2.8,3,300);pg=ss(1.3,2.6,pg+.2*fbm(H,W,10,1.5,60,900))*(ss(.35,.5,V))
    h=np.clip(h,0,1.05)/1.05
    ao=np.ones_like(h)
    for s,k in ((4,3.),(12,2.6),(36,2.)):ao*=np.exp(-np.maximum(wb(h,s)-h,0)*k)
    o=np.zeros((H,W,4),f4);o[...,0]=h;o[...,1]=tn;o[...,2]=ao;o[...,3]=np.maximum(ruf,pg.astype(f4)*.8);dump('iris',o)
    cv2.imwrite('tx/iris.jpg',(np.hstack([o[::2,:2400:2,0],o[::2,:2400:2,1],o[::2,:2400:2,2]])*255))
def skin():
    # 36 mm square, 3072
    N=3072;mm=36/N;r=np.random.RandomState(5);from scipy.spatial import cKDTree
    y,x=np.mgrid[0:N,0:N].astype(f4)*mm;wx=.10*fbm(N,N,1,2.2,6,200);wy=.10*fbm(N,N,2,2.2,6,200);h=np.zeros((N,N),f4)
    for dn,ax,am,sd in ((2.6,.62,.75,3),(11.,.8,.35,4),(.55,.5,.5,6)):
        L=40;M=int(dn*L*L);p=r.rand(M,2)*L-2;K=cKDTree(p*np.array([ax,1/ax]))
        for a in range(0,N,512):
            q=np.stack([(x[a:a+512]+wx[a:a+512])*ax,(y[a:a+512]+wy[a:a+512])/ax],-1);d,i=K.query(q,k=2,workers=2);e=(d[...,1]-d[...,0])*np.sqrt(dn);h[a:a+512]+=am*(1-np.exp(-(e/.22)**1.3)+.35*np.minimum(e,1)).astype(f4)
    M=900;p=r.rand(M,2)*N;por=np.zeros((N,N),f4)
    for a,b in p:cv2.circle(por,(int(a),int(b)),int(r.uniform(3,6)),float(r.uniform(.3,1)),-1,cv2.LINE_AA)
    por=cv2.GaussianBlur(por,(0,0),2.5);h-=1.1*por;h+=.10*fbm(N,N,8,1.6,100,1500);h=(h-h.min())/(h.max()-h.min())
    m=fbm(N,N,12,2.6,3,300)*.5+fbm(N,N,13,1.6,30,500)*.5;fr=ss(2.1,3.2,fbm(N,N,14,2.2,30,220))
    o=np.stack([h,.5+.16*m,fr,por],-1).astype(f4);dump('skin',o);cv2.imwrite('tx/skin.jpg',np.hstack([h[:900,:900],o[:900,:900,1],fr[:900,:900]])*255)
def veins():
    # sclera veins 36 mm square
    N=3072;k=N/36;r=np.random.RandomState(8);h=np.zeros((N,N),f4);t=h.copy()
    def walk(x,y,a,w,L,dep):
        P=[]
        n=int(L/.10)
        for i in range(n):
            ta=np.arctan2(-y,-x);da=(ta-a+np.pi)%(2*np.pi)-np.pi;a+=.05*da+r.normal(0,.26);x+=np.cos(a)*.10;y+=np.sin(a)*.10;rr=np.hypot(x,y)
            if rr<6.2:break
            P.append((x*k+N/2,y*k+N/2,w*k*(1-.6*i/n)))
            if dep<3 and r.rand()<.045:walk(x,y,a+r.choice([-1,1])*r.uniform(.4,.9),w*.65,L*(1-i/n)*.8,dep+1)
        if len(P)>2:T.tube(h,t,N,N,len(P),np.array(P,f4),r.uniform(.4,1),1.)
    for i in range(95):a=r.uniform(-.75,.75)+(np.pi if r.rand()<.5 else 0);R=r.uniform(10,16);walk(R*np.cos(a),R*np.sin(a),a+np.pi+r.normal(0,.4),r.uniform(.014,.045),R-5,0)
    o=np.clip(h/2.2,0,1)*t;o=cv2.GaussianBlur(o,(0,0),1.)*.8+cv2.GaussianBlur(o,(0,0),6)*.5;dump('vein',o.astype(f4));cv2.imwrite('tx/vein.jpg',255-o[::3,::3]*255)
def scene():
    # the outside world: sunset hill, tree, child with balloon. 2048 sq, linear HDR
    N=2048;y,x=np.mgrid[0:N,0:N].astype(f4)/N;r=np.random.RandomState(3);c=np.zeros((N,N,3),f4);hz=.66
    g=np.clip(y/hz,0,1)[...,None];A=np.array([.20,.26,.62]);B=np.array([.95,.50,.50]);C=np.array([2.3,1.05,.32]);c=np.where(g<.6,A+(B-A)*(g/.6)**1.3,B+(C-B)*((g-.6)/.4)).astype(f4)
    cl=fbm(N,N,5,2.7,2,500,ax=1.4,ay=.4);cl=ss(-.1,1.5,cl)*ss(.66,.45,y)*.9;c=c*(1-cl[...,None]*.75)+cl[...,None]*np.array([2.0,1.02,.80])*.8
    sx,sy=.70,.585;d=np.hypot(x-sx,y-sy);c+=np.exp(-(d/.17))[...,None]*np.array([2.4,1.1,.3])+(d<.042)[...,None]*np.array([16.,10.,4.])
    for i,(b,am,co) in enumerate(((.63,.035,(.75,.33,.30)),(.665,.03,(.42,.17,.16)),(.72,.05,(.10,.062,.030)))):
        rr=np.random.RandomState(20+i);X=x[0];l=b+sum(am/f*np.sin(X*6.28*f*.8+rr.rand()*6.28) for f in (1,2,3,5));
        if i==2:l=.735-.075*np.exp(-((X-.36)/.24)**2)
        m=ss(-.001,.001,y-l[None]);tex=1+.4*fbm(N,N,30+i,1.6,40,900)*(i==2);c=c*(1-m[...,None])+m[...,None]*np.array(co)*tex[...,None]
    S=2;m=np.zeros((N*S,N*S),np.uint8);lv=[]
    def br(px,py,a,L,w):
        qx,qy=px+np.cos(a)*L,py+np.sin(a)*L;cv2.line(m,(int(px*N*S),int(py*N*S)),(int(qx*N*S),int(qy*N*S)),255,max(1,int(w*N*S)),cv2.LINE_AA)
        if w<.0016:lv.append((qx,qy));return
        for s in ((-1,1) if r.rand()<.6 else (-1,.2,1)):br(qx,qy,a+s*r.uniform(.22,.55)+.03*r.normal(),L*r.uniform(.72,.90),w*r.uniform(.60,.72))
    br(.33,.672,-1.60,.105,.026)
    for a,b in lv:
        for _ in range(7):cv2.ellipse(m,(int((a+r.normal(0,.010))*N*S),int((b+r.normal(0,.010))*N*S)),(int(r.uniform(4,10)*S),int(r.uniform(3,6)*S)),r.uniform(0,180),0,360,255,-1,cv2.LINE_AA)
    # child
    bx,by,k=.60,.703,.115;P=lambda *q:np.array([[(bx+a*k)*N*S,(by+(b-1)*k)*N*S] for a,b in q],np.int32)
    cv2.circle(m,tuple(P((0,.13))[0]),int(.115*k*N*S),255,-1,cv2.LINE_AA);cv2.fillPoly(m,[P((-.09,.25),(.09,.25),(.17,.66),(-.17,.66))],255,cv2.LINE_AA)
    for q,w in ((((-.06,.6),(-.08,1.05)),.07),(((.06,.6),(.10,1.05)),.07),(((-.08,.29),(-.20,.56)),.055),(((.08,.29),(.27,.12)),.055)):a=P(*q);cv2.line(m,tuple(a[0]),tuple(a[1]),255,int(w*k*N*S),cv2.LINE_AA)
    a=P((.27,.12),(.40,-.72));cv2.line(m,tuple(a[0]),tuple(a[1]),255,3,cv2.LINE_AA)
    M=cv2.resize(m,(N,N),interpolation=cv2.INTER_AREA).astype(f4)[...,None]/255;c=c*(1-M)+M*np.array([.045,.026,.018])
    q=np.hypot((x-(bx+.42*k))/1.,(y-(by-1.98*k))/1.12)/(.30*k);b=ss(1.03,.97,q)[...,None];sh=(1.15-.55*q+1.2*np.exp(-((x-(bx+.50*k))**2+(y-(by-2.08*k))**2)/(.006*k)**1.0/.9))[...,None];c=c*(1-b)+b*np.clip(sh,.3,2)*np.array([1.9,.10,.08])
    dump('scene',np.ascontiguousarray(c.astype(f4)));from tm import film;cv2.imwrite('tx/scene.jpg',film(c*.8)[::2,::2,::-1])
def lic(n,vx,vy,L,step=1.):
    h,w=n.shape;y,x=np.mgrid[0:h,0:w].astype(f4);o=n.copy()
    for sg in (1,-1):
        X,Y=x.copy(),y.copy()
        for _ in range(L):
            a=cv2.remap(vx,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);b=cv2.remap(vy,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);X+=sg*a*step;Y+=sg*b*step;o+=cv2.remap(n,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return o/(2*L+1)
# retina plane in mm, origin = the spot we dive into; fovea and optic disc given relative to it
FO=np.array([-1.0,-.9]);DI=FO+np.array([-4.3,-.55])
def flow(x,y):
    "direction of nerve fibres / arcades leaving the disc"
    dx,dy=x-DI[0],y-DI[1];fx,fy=x-FO[0],y-FO[1];r=np.hypot(dx,dy)+1e-3;rx,ry=dx/r,dy/r;q=np.hypot(fx/1.25,fy)+1e-3;s=np.where(fy<0,1.,-1.);tx,ty=-fy/q*1.0*s*-1,fx/q*s*-1
    tx,ty=(-fy*s,fx*s);n=np.hypot(tx,ty)+1e-3;tx,ty=tx/n,ty/n;w=ss(.4,3.,r)*np.exp(-(q/5.2)**4)*(fx>-6);vx,vy=rx*(1-w)+tx*w,ry*(1-w)+ty*w;n=np.hypot(vx,vy)+1e-3;return vx/n,vy/n
def tree():
    r=np.random.RandomState(12);V=[]
    def go(x,y,a,w,art,dep,L):
        P=[];d=0;wob=r.rand()*6.28;nx=r.uniform(.5,1.2)
        while d<L and w>.0035:
            st=.05;vx,vy=flow(x,y);ta=np.arctan2(vy,vx);da=(ta-a+np.pi)%(2*np.pi)-np.pi;q=np.hypot(x-FO[0],y-FO[1]);k=.050 if dep==0 else .012
            if dep and q<2.2: # head to the fovea then stop
                fa=np.arctan2(FO[1]-y,FO[0]-x);da=(fa-a+np.pi)%(2*np.pi)-np.pi;k=.03
            if dep and q<.35:break
            a+=k*da+r.normal(0,.055+.06*(dep>0))+.02*np.sin(d*4+wob);x+=np.cos(a)*st;y+=np.sin(a)*st;d+=st;P.append((x,y,w));w*=.9972 if dep==0 else .992
            nx-=st
            if nx<0 and dep<4:
                nx=r.uniform(.45,1.3)*(1 if dep==0 else .7);s=r.choice([-1,1]);go(x,y,a+s*r.uniform(.5,1.05),w*r.uniform(.45,.72),art,dep+1,L*.6);w*=.93
        if len(P)>3:V.append((np.array(P),art,dep))
    for a,w,ar in ((-1.15,.085,0),(-.80,.060,1),(1.05,.088,0),(.72,.062,1),(-2.3,.055,0),(-2.75,.042,1),(2.2,.055,0),(2.7,.042,1),(3.1,.05,0),(-3.4,.03,1),(-1.75,.05,0),(1.65,.045,1),(-.25,.018,1),(.25,.02,0)):go(DI[0]+.25*np.cos(a),DI[1]+.25*np.sin(a),a,w,ar,0 if w>.04 else 1,17)
    return V
def hexm(x,y,sp,seed):
    "nearest jittered hex cell: distance/sp, hash"
    a=sp;b=sp*.8660254;j=np.round(y/b).astype(np.int32);best=np.full(x.shape,9e9,f4);hh=np.zeros(x.shape,f4);sec=np.full(x.shape,9e9,f4)
    for dj in (-1,0,1):
        J=j+dj;i=np.round(x/a-.5*(J&1)).astype(np.int32)
        for di in (-1,0,1):
            I=i+di;u=((I*73856093)^(J*19349663)^seed)&0x7fffffff;u=((u^(u>>13))*1274126177)&0x7fffffff;r1=(u&1023)/1023;r2=((u>>10)&1023)/1023;cx=(I+.5*(J&1)+(r1-.5)*.22)*a;cy=(J+(r2-.5)*.22)*b;d=((x-cx)**2+(y-cy)**2).astype(f4);m=d<best;sec=np.where(m,best,np.minimum(sec,d));best=np.where(m,d,best);hh=np.where(m,((u>>20)&255)/255,hh)
    return np.sqrt(best)/sp,np.sqrt(sec)/sp,hh.astype(f4)
def retina():
    N=4096;V=tree();print('vessels',len(V))
    for lv,ext in enumerate((16.,3.6,.60)):
        if os.environ.get('LV') and str(lv) not in os.environ['LV']:continue
        k=N/2/ext;y,x=((np.mgrid[0:N,0:N].astype(f4)+.5)/k-ext);r=np.random.RandomState(lv+50);dF=np.hypot(x-FO[0],y-FO[1]);dD=np.hypot((x-DI[0])*1.08,y-DI[1])
        # choroid net under the pigment layer
        lo=max(2,ext*.7);n0=fbm(N,N,lv+1,2.6,lo,ext*60);wv=.0
        ch=1-np.abs(fbm(N,N,lv+5,2.6,ext*1.5,ext*9))**.7;ch=cv2.GaussianBlur(ch.astype(f4),(0,0),3)
        c=np.empty((N,N,3),f4);c[:]=(.62,.150,.042);c*=(1+.10*n0)[...,None];ch=np.clip(ch,-1,1);w=.34*ss(1.5,6,dF);c*=(1+w*ch)[...,None];c[...,1]*=1+.25*w*ch
        mac=np.exp(-(dF/1.15)**2);c*=(1-.50*mac)[...,None]*np.array([1,.92,.85],f4)*(1-0*mac[...,None])+mac[...,None]*0;c*=(1-.45*np.exp(-(dF/.24)**2))[...,None]
        # nerve fibre sheen
        vx,vy=flow(x,y);nf=lic(fbm(N,N,lv+9,.6,ext*8 if lv==0 else 60,2400).astype(f4),vx.astype(f4),vy.astype(f4),34,2.);nf/=nf.std();am=ss(.35,.9,dD)*(np.exp(-((dD-1.5)/3.2)**2)*.8+.16)*ss(.3,1.4,dF);c+=(np.clip(nf*.5+.5,0,3)*am*.13)[...,None]*np.array([1.,.72,.45],f4)
        if lv==2: # the real mosaic starts to show
            a,b,h=hexm(x-1.5*0,y,.0060,7);cell=ss(.62,.18,a);c=c*(.45+.95*cell*(.7+.5*h))[...,None];cone=(h>.74);c+=(cone*ss(.5,.1,a)*.20)[...,None]*np.array([1.,.75,.45],f4)
        # disc
        rim=ss(.98,.80,dD+.03*n0);cup=ss(.50,.30,np.hypot(x-DI[0]-.06,y-DI[1]));D=np.array([1.25,.70,.33],f4)*(1+.10*nf*.6)[...,None]+cup[...,None]*np.array([.55,.60,.42],f4);c=c*(1-.35*np.exp(-((dD-1.02)/.09)**2))[...,None];c=c*(1-rim[...,None])+D*rim[...,None]
        h=np.zeros((N,N),f4);t=np.zeros((N,N),f4);
        for P,art,dep in sorted(V,key=lambda q:-q[2]):
            p=P.copy();p[:,:2]=(p[:,:2]+ext)*k-.5;p[:,2]*=k*(1. if art==0 else .95);m=(np.abs(P[:,:2])<ext*1.1).any()
            if m:T.tube(h,t,N,N,len(p),np.ascontiguousarray(p,f4),1. if art==0 else 2.,1.)
        hm=h/k;a=np.clip(h/1.0,0,1);sh=cv2.GaussianBlur(np.roll(a,(int(.05*k*1),int(.04*k)),(0,1)),(0,0),max(1,.045*k));c*=(1-.50*np.clip(sh,0,1))[...,None]
        va=np.where(t[...,None]>1.5,np.array([.60,.055,.022],f4),np.array([.27,.018,.022],f4));a=a[...,None]*.93;c=c*(1-a)+va*a;c=cv2.GaussianBlur(c,(0,0),.7)
        rel=hm+.004*cv2.GaussianBlur(nf,(0,0),1.2)*am*(1 if lv<2 else .2)
        if lv==2:rel=rel*.5+.0016*np.sqrt(np.clip(1-(a_:=0)-0,0,1))*0+.0022*cell
        o=np.dstack([np.clip(c,0,4),rel]).astype(f4);dump(f'ret{lv}',o);from tm import film;cv2.imwrite(f'tx/ret{lv}.jpg',film(np.ascontiguousarray(c[::4,::4]*1.6))[...,::-1])
if __name__=='__main__':
    for n in sys.argv[1:]:globals()[n]()
