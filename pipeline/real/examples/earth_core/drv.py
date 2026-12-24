import numpy as np,ctypes,os,sys,cv2
from scipy.interpolate import PchipInterpolator as PI
fl=np.ctypeslib.ndpointer(np.float32,flags='C');ci=ctypes.c_int;cf=ctypes.c_float
E=ctypes.CDLL('./e.so');E.setl.argtypes=[ci,ctypes.c_void_p,ci,cf,ci,cf,cf,ci];E.settab.argtypes=[fl]*5;E.setrocks.argtypes=[fl,ci];E.frame.argtypes=[fl,fl,fl,ci,ci,ci,ci,cf,fl,cf,cf]
W,H=1080,1920;F0=1.55*960;f4=np.float32
# name, relief scale, theta repeat, s scale, end, material
LY=[('soil',1.,1,1.,1.6,0),('strata',1.,1,1.,8.5,0),('granite',.42,1,1.,17.,0),('olivine',1.,1,.72,27.,1),('diamond',.8,1,.8,32.,1),('ringw',.95,1,.72,42.,1),('lower',.32,1,1.,47.6,0),('iron',.9,3,.22,99.,2),('core',.5,1,.85,99.,3)]
MM=[]
for i,(n,a,su,sv,e,m) in enumerate(LY):
    if not os.path.exists(f'tx/{n}.bin'):n='strata'
    b=np.memmap(f'tx/{n}.bin',np.uint8,'r');MM.append(b);h,am=open(f'tx/{n}.txt').read().split();E.setl(i,b.ctypes.data,int(h),float(am)*a,su,sv,e,m)
S=np.arange(1024)/8.
kR=PI([0,1.5,14,16.5,18.5,21,24.5,27,29.5,32,34.5,38,41,43.2,46.5,47.6,49,51.5,55,60,128],[1.03,1,1.0,1.08,1.55,1.8,1.7,1.25,1.4,1.12,1.75,1.8,1.55,1.05,.98,1.3,3.6,8,10.5,11,11])
R=kR(S);K=np.abs(np.gradient(R,S));K=np.array([K[max(0,i-28):i+28].max() for i in range(1024)]);K[K<.004]=0
def tab(ks,v):
    v=np.array(v,float);return np.stack([np.interp(S,ks,v[:,i]) for i in range(v.shape[1])],1)
A=tab([0,2,8,9,16.5,18.5,26,28,31,33.5,41,43,47,49,70,71.5,79,128],[[.10,.11,.12],[.15,.135,.12],[.19,.17,.15],[.20,.20,.21],[.18,.19,.19],[.22,.27,.17],[.22,.27,.17],[.17,.18,.16],[.17,.18,.17],[.13,.20,.36],[.12,.18,.36],[.14,.08,.06],[.22,.08,.04],[.35,.14,.05],[.40,.17,.06],[.36,.19,.09],[.42,.24,.12],[.42,.24,.12]])
sky=(1.5/(1+(S/1.15)**2.2))[:,None]*np.array([.80,1.0,1.25])
G=tab([0,15,26,34,40,43.5,47,48.5,52,69,71.5,76,79,128],[[.05,.02,.008],[.10,.05,.02],[.20,.13,.04],[.20,.17,.16],[.40,.19,.12],[.8,.25,.06],[1.5,.42,.07],[1.3,.38,.06],[.8,.22,.035],[.8,.24,.04],[.9,.36,.10],[1.0,.45,.15],[1.1,.52,.19],[1.1,.52,.19]])
FG=np.interp(S,[0,3,16,20,41,46,48.5,53,69,71.5,79,128],[.012,.022,.030,.026,.028,.045,.03,.006,.006,.010,.008,.012])
c_=lambda x:np.ascontiguousarray(x,f4)
_t=[c_(R),c_(K),None,c_(G),c_(FG)]
def tabs(sun):E.settab(_t[0],_t[1],c_(A+sky*sun),_t[3],_t[4])
r=np.random.RandomState(11);NRK=60;RK=[];tries=0
while len(RK)<NRK:
    p=r.normal(0,1,3);p*=r.uniform(.35,2.75)/np.linalg.norm(p);rad=r.choice([.07,.11,.17,.27,.38],p=[.36,.30,.22,.10,.02])*r.uniform(.8,1.2)
    tries+=1
    if np.hypot(p[0],p[1])<rad+.24 or any(np.linalg.norm(p-q[0])<rad+q[1] for q in RK) or np.linalg.norm(p)+rad>2.7:continue
    ty=r.choice([0,1,1,1,2]);col={0:[(.36,.30,.26),(.25,.24,.24)],1:[(.20,.50,.05),(.03,.14,.70),(.82,.88,.94),(.30,.55,.08)],2:[(.86,.62,.30)]}[ty];n=int(r.randint(9,14));v=r.normal(0,1,(n,3));v[:6]=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];v[:6]+=r.normal(0,.28,(6,3));v/=np.linalg.norm(v,axis=1,keepdims=True)
    RK.append((p,rad,ty,col[r.randint(len(col))],v,r.uniform(.42,.80,n),r.normal(0,1,3),r.uniform(.15,.5),r.rand(3)*6.28))
r=np.random.RandomState(29);tries=0 # extra weightless stones beyond the centre, where the camera lingers
while len(RK)<100 and tries<20000:
    tries+=1;an=r.uniform(0,6.283);z=r.uniform(.7,2.5);ro=r.uniform(.24,.95);p=np.array([ro*np.cos(an),ro*np.sin(an),z]);rad=r.uniform(.045,.13)
    if ro<rad+.17 or any(np.linalg.norm(p-q[0])<rad+q[1] for q in RK) or np.linalg.norm(p)+rad>2.6:continue
    ty=r.choice([0,1,1,1,2]);col={0:[(.36,.30,.26),(.25,.24,.24)],1:[(.20,.50,.05),(.03,.14,.70),(.82,.88,.94),(.30,.55,.08)],2:[(.86,.62,.30)]}[ty];n=int(r.randint(9,14));v=r.normal(0,1,(n,3));v[:6]=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];v[:6]+=r.normal(0,.28,(6,3));v/=np.linalg.norm(v,axis=1,keepdims=True)
    RK.append((p,rad,ty,col[r.randint(len(col))],v,r.uniform(.42,.80,n),r.normal(0,1,3),r.uniform(.15,.5),r.rand(3)*6.28))
RK=[k for i,k in enumerate(RK) if i not in [65, 83, 95]] # these would hit the camera
NRK=len(RK)
def rocks(t):
    o=np.zeros((NRK,64),f4)
    for i,(p,rad,ty,col,v,d,ax,w,ph) in enumerate(RK):
        a=ax/np.linalg.norm(ax);an=w*t+ph[0];K_=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);M=np.eye(3)+np.sin(an)*K_+(1-np.cos(an))*K_@K_;q=p+.05*np.sin(t*.5+ph)+np.array([0,0,79.])
        o[i,:9]=[*q,rad,len(v),ty,*col];x=np.concatenate([v@M.T,(d*rad)[:,None]],1);o[i,9:9+4*len(v)]=x.ravel()
    return o
def frame(cam,t,LI,sun,lofs,lc,w=W,h=H,j=(0,0),rk=True,rows=None):
    tabs(sun);E.setrocks(rocks(t) if rk else np.zeros((1,64),f4),NRK if rk else 0)
    o=np.zeros((h,w,3),f4);z=np.zeros((h,w),f4);a=np.zeros((h,w),f4);c=np.array([*cam,t,LI,sun,*lofs,*lc],f4);E.frame(o,z,a,w,h,0,h,F0*w/W,c,*j);return o,z,a
