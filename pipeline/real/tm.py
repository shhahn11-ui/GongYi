import OpenEXR,numpy as np,cv2,sys
def load(p):
    f=OpenEXR.File(p,separate_channels=True);c=f.parts[0].channels if len(f.parts)==1 else {k:v for q in f.parts for k,v in q.channels.items()}
    g=lambda s:[c[k].pixels for k in c if k.endswith(s)][0]
    b=[k for k in c if 'Combined' in k and k.endswith('.R')][0][:-1]
    return np.dstack([c[b+x].pixels for x in 'RGB']).astype(np.float32),g('Depth.Z' if any(k.endswith('Depth.Z') for k in c) else '.Z').astype(np.float32)
def film(x,sat=1.08):
    l=(x@np.array([.2126,.7152,.0722],np.float32))[...,None];x=np.maximum(l+(x-l)*sat,0)
    M=np.array([[.59719,.35458,.04823],[.076,.90834,.01566],[.0284,.13383,.83777]],np.float32);x=x@M.T
    x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081)
    M=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]],np.float32);x=np.clip(x@M.T,0,1)
    return (np.where(x<.0031308,x*12.92,1.055*x**(1/2.4)-.055)*255+.5).astype(np.uint8)
def save(p,i):cv2.imwrite(p,i[...,::-1])
