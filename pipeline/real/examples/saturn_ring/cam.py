import numpy as np,ctypes
from scipy.ndimage import gaussian_filter1d as gf
d8=np.ctypeslib.ndpointer(np.float64);fl=np.ctypeslib.ndpointer(np.float32);cd=ctypes.c_double;ci=ctypes.c_int
S=ctypes.CDLL('./sat.so');S.render.argtypes=[d8,d8,d8,d8,ci,ci,cd,cd,cd,d8,d8,fl,fl,ci,fl,ci,cd,cd,cd,cd,fl,fl,fl]
SUN=np.array([.70,-.62,.36]);SUN/=np.linalg.norm(SUN)
SC_=np.array([.50,-.78,.36]);SC_/=np.linalg.norm(SC_)  # planet/ring light: a little more frontal so the ring shadow looks clean
TG=np.array([0.,-105000.,0.])
r=66000+5*np.arange(15200.);rg=np.random.RandomState(4)
def nz(sig,seed):x=np.random.RandomState(seed).normal(0,1,len(r));x=gf(x,sig/5);return x/x.std()
tau=np.zeros_like(r);col=np.zeros((len(r),3))
def reg(a,b,t,c,e=12):
    w=1/(1+np.exp(-np.clip((r-a)/e,-60,60)))/(1+np.exp(np.clip((r-b)/e,-60,60)));global tau,col
    tau=tau*(1-w)+np.maximum(t,0)*w;col=col*(1-w[:,None])+np.asarray(c)*w[:,None]
big=nz(700,1);mid=nz(220,2);fin=nz(60,3);ff=nz(20,5)
reg(66900,74500,.0025+.001*mid,(.5,.45,.4))
reg(74658,92000,.10+.035*mid+.02*fin+.05*np.clip((r-74658)/17342,0,1),(.36,.32,.28))
for a,w,q in((77870,120,0),(87490,190,0),(88700,60,.3),(90150,90,.35),(84800,140,.3),(86400,160,.32),(82000,200,.22)):reg(a-w/2,a+w/2,q,(.4,.36,.31))
x=np.clip((r-92000)/25580,0,1)
bt=1.0+1.2*np.exp(-((x-.55)/.30)**2)+.35*mid*(.5+x)+.28*fin+.12*ff+.25*big
bc=np.array([.80,.66,.50])*(1-x[:,None])+np.array([.93,.81,.64])*x[:,None];bc=bc*(1+.055*mid+.05*fin+.03*ff+.05*big)[:,None]
reg(92000,117580,np.clip(bt,.45,4),bc)
reg(117580,122170,.12+.05*fin+.04*mid,(.52,.47,.41))
for a,w in((117740,330),(118240,60),(119900,250),(121300,80)):reg(a-w/2,a+w/2,0,(.4,.36,.31))
ac=np.array([.72,.63,.52])*(1+.04*mid+.035*fin)[:,None];reg(122170,136780,np.clip(.58+.07*mid+.06*fin+.04*ff,.2,2),ac)
reg(133590-165,133590+165,0,ac,8);reg(136505-22,136505+22,0,ac,5)
reg(140180-60,140180+60,.08,(.7,.65,.6),20)
NR=len(r);SG=[0,1.4,2.8,5.6,11.2,22.4,44.8];tau=np.ascontiguousarray(np.stack([gf(tau,s) if s else tau for s in SG]).astype(np.float32));alb=np.ascontiguousarray(np.stack([gf(col,s,axis=0) if s else col for s in SG]).astype(np.float32))
NB=6000;la=np.linspace(-90,90,NB);k=lambda s,sd:(lambda x:x/x.std())(gf(np.random.RandomState(sd).normal(0,1,NB),s/180*NB,mode='nearest'))
pal=np.array([[-90,.36,.36,.33],[-75,.50,.46,.37],[-60,.62,.53,.38],[-45,.72,.59,.40],[-32,.66,.52,.34],[-20,.80,.66,.45],[-8,.90,.78,.56],[0,.95,.84,.62],[8,.90,.77,.55],[16,.76,.60,.40],[24,.83,.68,.46],[36,.70,.56,.38],[48,.62,.53,.39],[60,.55,.51,.42],[72,.42,.45,.44],[80,.30,.36,.40],[90,.22,.28,.34]])
band=np.stack([np.interp(la,pal[:,0],pal[:,i]) for i in(1,2,3)],1);v=.055*k(2.2,1)+.04*k(.8,2)+.022*k(.28,3)+.012*k(.08,4)
band=band**1.22*np.array([.95,.90,.80])*.86
band=np.ascontiguousarray((band*(1+1.25*v[:,None]*np.array([.8,1.,1.35]))).astype(np.float32))
RD=np.pi/180
def basis(el,az,roll):
    f=np.array([np.sin(az*RD)*np.cos(el*RD),np.cos(az*RD)*np.cos(el*RD),-np.sin(el*RD)]);R=np.cross(f,[0,0,1.]);R/=np.linalg.norm(R);U=np.cross(R,f);c,s=np.cos(roll*RD),np.sin(roll*RD);return R*c+U*s,-R*s+U*c,f
PE=(14.,33.,9.)  # el,az,roll in the particle phase
def saturn(o,B,f,W=1080,H=1920,sx=0,sy=0,fade=0,hide=(0,0),gain=1.):
    out=np.empty((H,W,3),np.float32);z=np.empty((H,W),np.float32);tr=np.empty((H,W),np.float32)
    S.render(np.ascontiguousarray(o,float),*[np.ascontiguousarray(b,float) for b in B],W,H,f,sx,sy,SC_,TG,tau,alb,NR,band,NB,fade,hide[0],hide[1],gain,out,z,tr);return out,z,tr
if __name__=='__main__':
    import cv2,time;from tm import film
    L=[];f=1488*1.05
    for el,az,ro,D,Q,fd in((22,0,-28,340e3,(0,0,0),0),(14,33,9,30e3,TG,0),(14,33,9,1000,TG,0),(14,33,9,30,TG,0),(14,33,9,3,TG,0),(14,33,9,.05,TG,0),(.15,0,0,300e3,(0,0,0),0),(20,0,-20,340e3,(0,0,0),.5)):
        B=basis(el,az,ro);t=time.time();c,z,tr=saturn(np.array(Q)-D*B[2],B,f,fade=fd);print(D,round(time.time()-t,2));L.append(cv2.resize(film(c),(540,960),interpolation=cv2.INTER_AREA))
    cv2.imwrite('p.jpg',np.vstack([np.hstack(L[:4]),np.hstack(L[4:])])[...,::-1])
