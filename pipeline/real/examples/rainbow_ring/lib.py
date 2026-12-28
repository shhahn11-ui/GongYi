import numpy as np,ctypes,os
f4=np.float32
fl=np.ctypeslib.ndpointer(np.float32,flags='C');ci=ctypes.c_int;cf=ctypes.c_float;vp=ctypes.c_void_p
E=ctypes.CDLL('./rb.so')
E.setsun.argtypes=[cf];E.setbow.argtypes=[vp,ci];E.setmap.argtypes=[vp,vp];E.setenv_.argtypes=[vp,ci,ci];E.bake.argtypes=[fl,vp];E.frame.argtypes=[fl,fl,fl,ci,ci,cf,ci,fl];E.setp.argtypes=[fl];E.bakeenv.argtypes=[fl,ci,ci,fl,ci,ci,ci];E.setrays.argtypes=[fl,fl,cf];E.getrays.argtypes=[fl];E.ground.argtypes=[cf,cf];E.ground.restype=cf
SUNEL=np.radians(14.);E.setsun(SUNEL)
AS=np.array([0,np.cos(SUNEL),-np.sin(SUNEL)])
# --- wavelength -> linear sRGB (Wyman fits)
def g(x,m,a,b):s=np.where(x<m,a,b);return np.exp(-.5*((x-m)/s)**2)
def rgb(l):
    X=1.056*g(l,599.8,37.9,31)+.362*g(l,442,16,26.7)-.065*g(l,501.1,20.4,26.2);Y=.821*g(l,568.8,46.9,40.5)+.286*g(l,530.9,16.3,31.1);Z=1.217*g(l,437,11.8,36)+.681*g(l,459,26,13.8)
    M=np.array([[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.2040,1.0570]]);return np.stack([X,Y,Z],-1)@M.T
def nw(l):return 1.3246+3046./l**2   # water
def primary(n):i=np.arccos(np.sqrt((n*n-1)/3));r=np.arcsin(np.sin(i)/n);return np.degrees(4*r-2*i)
def secondary(n):i=np.arccos(np.sqrt((n*n-1)/8));r=np.arcsin(np.sin(i)/n);return np.degrees(np.pi+2*i-6*r)
N=2801;A=np.linspace(0,70,N);tab=np.zeros((N,3))
for l in np.arange(400,701,4.):
    c=rgb(l);n=nw(l)
    for th,sg,w in ((primary(n),1,1.),(secondary(n),-1,.27)):
        x=(th-A)*sg;p=np.zeros(N);sig=.20
        for u in np.linspace(-2,2,17):
            y=x+u*sig;p+=np.exp(-.5*u*u)*np.where(y>0,1/np.sqrt(np.maximum(y,.02))*np.exp(-np.maximum(y,0)/.75)+.05*np.exp(-np.maximum(y,0)/14),0)
        tab+=np.outer(p,c)*w
tab/=np.abs(tab).max()
lum_=(tab@np.array([.2126,.7152,.0722]))[:,None];tab=lum_+(tab-lum_)*1.3;tab=np.maximum(tab,0);tab[:,2]*=1.0;tab[:,1]*=1.25
BT=np.ascontiguousarray(tab.astype(f4));E.setbow(BT.ctypes.data,N)
# --- the light path in the drop (dispersion widened so it can be seen)
def rays(k=1.):
    l=np.linspace(690,410,18);n=nw(l);n=1.3313+(n-n[0])*3.7*k;c=np.maximum(rgb(l),0);c/=c.max(1,keepdims=True);c*=np.interp(l,[410,440,600,690],[.9,1.05,1,.95])[:,None];E.setrays(n.astype(f4),np.ascontiguousarray(c.astype(f4)),.861)
    o=np.zeros((18,16),f4);E.getrays(o);return o
RAY=rays()
if os.path.exists('hm.npy'):
    HM=np.load('hm.npy',mmap_mode='r');MK=np.load('mk.npy',mmap_mode='r');E.setmap(HM.ctypes.data,MK.ctypes.data)
if os.path.exists('env.npy'):
    ENV=np.load('env.npy',mmap_mode='r');E.setenv_(ENV.ctypes.data,ENV.shape[1],ENV.shape[0])
