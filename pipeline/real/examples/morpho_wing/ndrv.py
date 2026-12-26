from drv import *
G_=ctypes.CDLL('./nano.so');G_.frame.argtypes=[fl,fl,ci,ci,cf,fl]
# camera: x,y,z, pitch (90 = straight down, 0 = along +y), yaw, roll
T_=[14.2,14.7,15.5,16.4,17.4,18.6,20,22,24,26,27.6,28.3,28.9,29.5]
CZ=PI_(T_,[20.5,17.2,11.2,6.2,3.2,2.0,1.70,1.60,1.45,1.20,1.55,3.6,9.5,20.5]);CY=PI_(T_,[14,13.2,8.2,1.4,-3.6,-4.5,-4.0,-3.5,-3.3,-3.4,-4.2,-3.,5,14]);CX=PI_(T_,[0,0,.1,.4,.75,.7,.35,.0,-.10,.1,.5,.5,.2,0])
PI2=PI_(T_,[90,89,74,48,25,13.5,10,8,5,2.5,8,32,76,90]);YW=PI_(T_,[0,0,-1,-4,-10,-9,-4,1,3,1,-5,-4,-1,0]);RL=PI_(T_,[0,1,5,6,1,-1,0,1,0,-1,0,2,1,0])
def ncam(t):
    p,y,r=np.radians([PI2(t),YW(t),RL(t)]);fw=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),-np.sin(p)]);rt=np.array([np.cos(y),-np.sin(y),0]);dn=np.cross(fw,rt);a=rt*np.cos(r)+dn*np.sin(r);b=-rt*np.sin(r)+dn*np.cos(r)
    return np.array([CX(t),CY(t),CZ(t)],float),a,b,fw
TL=19.3 # light arrives
GLt=K((14,1.4),(15.5,.9),(17,.34),(18.8,.26),(19.9,.30),(21.4,1.25),(23.4,1.55),(24.4,1.1),(26.5,.85),(27.6,1.05),(28.3,1.35),(29.5,1.4))
def nanoframe(t,q=1):
    P,a,b,fw=ncam(t);w,h=W//q,H//q;im=np.zeros((h,w,3),f4);z=np.zeros((h,w),f4);td=float(ss(14,50,PI2(t)));wet=float(ss(26.9,27.1,t));zl=float(np.interp(t,[27.0,28.3],[-1.3,2.05]))
    dk=float(np.interp(t,[14,17,18.8,19.4,24,26,27],[1,1,1,.62,.55,.7,.9]))
    G_.setx(3 if q==1 else 1);G_.frame(im,z,w,h,F0/q,np.array([*P,*a,*b,*fw,t,GLt(t),wet,zl,.09*(1-td)+.0,dk,td],f4));return np.ascontiguousarray(np.nan_to_num(im,nan=0.,posinf=30)),z,(P,a,b,fw)
# ---- light packets: comets. white = r+g+b together
rp=np.random.RandomState(12);R_,Gn,Bl,WHT=np.array([1.,.10,.04]),np.array([.10,.85,.08]),np.array([.03,.28,1.]),np.array([1.,.95,.88])
def packets():
    L=[]
    for i,(t0,x) in enumerate([(19.2,0),(19.9,.7),(20.5,-.7),(21.1,0),(21.6,1.4),(21.9,-.7),(22.3,.7),(22.7,0),(23.1,-1.4),(23.4,.7),(23.9,0),(24.4,-.7),(24.7,.7),(25.2,0)]):L.append((t0,x+.16*(1 if i%2 else -1)))
    return L
PK=packets();SP=3.1 # um/s of screen time
def splat(im,zb,cam,P,R,A,col,f):
    h,w=zb.shape;o,a,b,fw=cam;q=P-o;z=q@fw
    for k in range(len(P)):
        if z[k]<.1:continue
        x,y=w/2+q[k]@a/z[k]*f,h/2+q[k]@b/z[k]*f;r=max(R[k]/z[k]*f,.7);n=int(r*2.7)+1;i,j=int(x),int(y)
        if i<n or j<n or i>=w-n or j>=h-n:continue
        yy,xx=np.mgrid[j-n:j+n+1,i-n:i+n+1];g=np.exp(-((xx+.5-x)**2+(yy+.5-y)**2)/(r*r))*A[k];im[j-n:j+n+1,i-n:i+n+1]+=(g[...,None]*col).astype(f4)
def comet(im,zb,cam,x,z,dirz,col,amp,f,tail=.55,wob=.05,fr=14.):
    n=44;u=np.linspace(0,1,n);zz=z-dirz*u*tail;X=x+wob*np.sin(zz*fr);P=np.stack([X,np.full(n,-.12),zz],1);splat(im,zb,cam,P,.034*(1-.45*u)+0*u,amp*(1-u)**1.5,col,f);splat(im,zb,cam,P[:1],np.array([.11]),np.array([amp*.32]),col,f)
def light(im,zb,cam,t,f):
    for t0,x in PK:
        s=(t-t0)*SP;z=3.6-s
        if s<0:continue
        if z>1.86:comet(im,zb,cam,x,z,-1,WHT,2.2,f)
        else:
            k=float(np.clip((1.86-z)/1.7,0,1)) # share of blue already sent back
            fade=float(ss(-1.45,-.75,z))
            if fade>0:
                for c_,dx,a_ in ((R_,-.085,1.35),(Gn,.085,.95)):comet(im,zb,cam,x+dx*min(1,(1.86-z)*2),z,-1,c_,a_*fade,f)
                if k<1:comet(im,zb,cam,x,z,-1,Bl,1.5*(1-k),f)
            for j in range(9): # reflections from every shelf, in step -> add up
                zs=.22+j*.196;s0=(3.6-zs)
                zz=zs+(s-s0)
                if s>s0 and zz<4.2:comet(im,zb,cam,x+(j-4)*.012,zz,1,Bl,.95*float(1-ss(3.2,4.2,zz)),f,tail=.4)
def nanofinal(t,q=1):
    im,z,cam=nanoframe(t,q);f=F0/q
    fo=float(np.interp(t,[14.2,15.5,16.4,17.4,18.6,22,26,27.6,28.3,28.9,29.5],[18.6,10.5,6.6,4.8,4.7,3.8,3.6,4.4,5.,8.6,18.6]));k=float(np.interp(t,[14.2,15.5,17,19,26,28,29.4],[0,5,12,13,13,8,0]));im=dof(im,np.minimum(z,60).astype(f4),fo,k,14)
    if TL-.2<t<27.4:light(im,z,cam,t,f)
    return im.astype(f4),.45
if __name__=='__main__':
    q=int(sys.argv[2]);L=[]
    for x in sys.argv[1].split(','):
        t0=time.time();im,k=nanofinal(float(x),q);print(x,round(time.time()-t0,1),flush=True);L.append(grade(film(bloom(im,k,.85).astype(f4)))[...,::-1])
        if q==1:cv2.imwrite(f's_{x}.jpg',L[-1],[1,93])
    sheet(L,int(sys.argv[3]))
