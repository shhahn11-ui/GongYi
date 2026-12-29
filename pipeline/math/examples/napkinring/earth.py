# 지구 겉면 그림(Natural Earth 1:110m, 퍼블릭 도메인) → earth.npy
import shapefile,numpy as np,cv2
W,H=4096,2048;m=np.zeros((H,W),np.uint8)
for s in shapefile.Reader('dl/geopandas/datasets/naturalearth_lowres/naturalearth_lowres.shp').shapes():
    P=np.array(s.points);b=list(s.parts)+[len(P)]
    for i in range(len(b)-1):q=P[b[i]:b[i+1]];cv2.fillPoly(m,[np.round(np.c_[(q[:,0]+180)/360*W,(90-q[:,1])/180*H]*16).astype(np.int32)],255,cv2.LINE_AA,4)
L=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.1);r=np.random.RandomState(3)
def no(*k):
    o=0
    for i,s in enumerate(k):a=r.rand(H//s+3,W//s+3).astype(np.float32);a[:,-3:]=a[:,:3];o=o+cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)/2**i
    return (o-o.mean())/o.std()
lat=np.abs(np.linspace(90,-90,H))[:,None];lon=np.linspace(-180,180,W)[None];la=np.linspace(90,-90,H)[:,None];n=no(160,60,24,9)
dry=np.exp(-((lat-24)/9)**2)*(1+.25*n);sa=np.exp(-((la-22)/9)**2)*((lon>-17)&(lon<58));au=np.exp(-((la+25)/8)**2)*((lon>113)&(lon<150));dry=np.clip(np.maximum(dry*.45,np.maximum(sa,au)*(1.15+.1*n)),0,1)
col=np.array([.07,.22,.05])*(1-dry[...,None])+np.array([.66,.42,.19])*dry[...,None];col=col*(1+.16*n[...,None]);ice=np.clip((lat+3*n-66)/8,0,1)[...,None];col=col*(1-ice)+.85*ice
sh=cv2.GaussianBlur(L,(0,0),14);sea=np.array([.010,.075,.26])+np.array([.02,.17,.20])*np.clip(sh*1.5,0,1)[...,None];sea=sea*(1+.08*no(300,90)[...,None])
o=sea*(1-L[...,None])+col*L[...,None];np.save('earth.npy',np.dstack([o,L]).astype(np.float32))
cv2.imwrite('e.jpg',(np.clip(o,0,1)**(1/2.2)*255)[::4,::4,::-1])
