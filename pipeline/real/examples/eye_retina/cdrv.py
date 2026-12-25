from drv import *
G=ctypes.CDLL('./cell.so');G.setkill.argtypes=[np.ctypeslib.ndpointer(np.uint8,flags='C')];G.frame.argtypes=[fl,fl,ci,ci,cf,fl];G.cinfo.argtypes=[ci,ci,fl]
HI,HJ=2,-15 # hero rod (axial hex index)
HX,HY=HI+.5*HJ+.0,HJ*.8660254;HZ=11.35
TC=28.6
PX=K((27,HX+1.2),(28.6,HX+1.0),(30,HX+.55),(32,HX-.35),(34,HX+.1),(35.4,HX+.10),(38.2,HX+.04));PY=K((27,-.2),(28.7,-.3),(29.8,-1.6),(31.5,-5.0),(33.4,-8.6),(34.9,HY+1.75),(36.0,HY+1.30),(38.2,HY+1.12))
def PZc(t):
    if t<27.7:return -dist(t)/.006
    return float(_pz(t))
_z0=dist(27.7)/.006
_pz=PI_([27.7,28.3,28.9,29.6,30.6,32,33.6,34.9,36,38.2],[-_z0,-5.6,.6,4.6,7.3,8.7,10.2,11.0,11.2,11.25])
TI=K((27,0),(28.3,.03),(29.5,.95),(30.6,1.36),(33,1.42),(35,1.52),(38.2,1.55));YW=K((27,0),(29.5,0),(30.8,.28),(32.4,-.22),(34,-.04),(36,.0),(38.2,-.03));RL=K((27.2,.44),(28.4,.5),(29.6,.18),(31,-.07),(33,.07),(35,0),(38.2,.02))
def ccam(t):return PX(t),PY(t),PZc(t),TI(t),YW(t),RL(t)
def kill():
    k=np.zeros((128,128),np.uint8);o=np.zeros(3,f4);P=np.array([ccam(t)[:3] for t in np.linspace(28.3,38.2,400)])
    for i in range(-64,64):
        for j in range(-64,64):
            if (i,j)==(HI,HJ):continue
            G.cinfo(i,j,o);q=np.hypot(P[:,0]-o[0],P[:,1]-o[1]);r=.36 if o[2]==0 else .50
            if (q[P[:,2]>-1.5]<r+.22).any():k[j+64,i+64]=1
    G.setkill(np.ascontiguousarray(k));return k.sum()
kill()
HT=36.0 # the photon lands
def cpars(t):
    a=28.9;pu=lambda x,w=.55:np.exp(-((t-x)/w)**2);al=ss(31.9,32.6,t)*(1-ss(33.8,34.6,t))
    g=[1+1.5*max(pu(30.6),.6*al),1+1.5*max(pu(31.15),.6*al),1+1.7*max(pu(31.7),.6*al)]
    u=t-HT;am=0 if u<0 else (.9*np.exp(-u*2.6)+.42)*ss(0,.05,u);w=.10+.95*(1-np.exp(-max(u,0)*1.3));hs=-99 if u<0 else HZ-u*4.5
    return [t,*g,HI,HJ,HX,HY,HZ,am,w,hs,.115 if t>29.6 else float(np.interp(t,[27.5,29.6],[.05,.115])),1.]
foc=K((27,20),(27.7,14),(28.5,4.),(29.6,3.),(31,2.6),(33.5,2.9),(35,1.5),(38.2,.95));kd=K((27,0),(28,3),(29,9),(31,12),(34,12),(35.5,17),(38.2,17))
def cellframe(t,q=1):
    w,h=W//q,H//q;c=ccam(t);im=np.zeros((h,w,3),f4);z=np.zeros((h,w),f4);G.setx(3 if q==1 else 0);G.frame(im,z,w,h,F0/q,np.array([*c,*cpars(t)],f4));return np.ascontiguousarray(np.nan_to_num(im,nan=0.,posinf=30)),z,c
if __name__=='__main__':
    q=int(sys.argv[2]);L=[]
    for x in sys.argv[1].split(','):
        t0=time.time();im,z,c=cellframe(float(x),q);print(x,[round(v,2) for v in c],round(time.time()-t0,1),flush=True);L.append(film(bloom(dof(im,z,foc(float(x)),kd(float(x))),.45,.8).astype(f4))[...,::-1])
        if q==1:cv2.imwrite(f's_{x}.jpg',L[-1],[1,93])
    m=int(sys.argv[3]);L=[cv2.resize(l,(540,960),interpolation=cv2.INTER_AREA) for l in L]
    while len(L)%m:L.append(L[0]*0)
    cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
