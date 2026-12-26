# signed distance maps (mm, + inside) of the tooth layers: 80 px/mm, x -8..8, y -2..24
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
P=80;X0,Y0,W,H=-8.,-2.,16*80,26*80
TO=[(-4.6,8.2),(-5.4,6),(-5.7,3.8),(-5.1,1.6),(-3.9,.15),(-2.6,0),(-1.3,.9),(-.2,1.85),(.9,1.0),(2.3,.05),(3.7,.1),(5.0,1.5),(5.7,3.7),(5.4,6),(4.6,8.2),(4.5,10.5),(4.9,13.5),(5.0,16.5),(4.4,19.2),(3.6,20.6),(2.9,19.2),(2.3,16),(1.6,13.2),(.4,11.6),(-.8,12),(-1.7,13.6),(-2.2,16),(-2.9,19.4),(-3.6,21),(-4.5,19.4),(-5,16.5),(-4.8,13.5),(-4.5,10.5)]
DE=[(-4.62,8.1),(-4.3,6.2),(-3.9,4.4),(-3.2,2.95),(-2.5,2.4),(-1.3,2.95),(-.2,3.5),(.9,3.0),(2.2,2.4),(3.2,2.9),(3.9,4.4),(4.3,6.2),(4.62,8.1),(6.2,10.5),(6.6,16),(6,23),(0,23.6),(-6,23),(-6.6,16),(-6.2,10.5)]
PU=[(-2.1,4.75),(-1.3,5.65),(0,5.9),(1.2,5.6),(2.0,4.7),(2.45,5.7),(2.6,7.5),(3.0,9.5),(3.55,12.5),(3.85,16),(3.68,20.3),(3.42,20.3),(3.2,16),(2.6,12.6),(1.7,10.2),(.2,9.4),(-1.4,10.2),(-2.4,12.6),(-3.0,16),(-3.5,20.7),(-3.76,20.7),(-3.8,16),(-3.5,12.5),(-3.0,9.5),(-2.7,7.5),(-2.55,5.7)]
def curve(p,n=9000):
    p=np.array(p+[p[0]],float);s=np.r_[0,np.cumsum(np.sqrt(np.hypot(*np.diff(p,axis=0).T)))];c=CubicSpline(s,p,bc_type='periodic');u=np.linspace(0,s[-1],n,endpoint=False);return c(u),c(u,1)
if __name__=='__main__':
    y,x=np.mgrid[0:H,0:W];q=np.stack([X0+(x+.5)/P,Y0+(y+.5)/P],-1).reshape(-1,2);o=[]
    for p in (TO,DE,PU):
        c,d=curve(p);d/=np.linalg.norm(d,axis=1)[:,None];n=np.stack([-d[:,1],d[:,0]],1);D,i=cKDTree(c).query(q,workers=2);v=((q-c[i])*n[i]).sum(1);import cv2
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(np.round((c-[X0,Y0])*P*16))],1,shift=4);s=np.where(D<.05,v,np.where(m.ravel()>0,D,-D));o.append(s.reshape(H,W).astype(np.float32))
    o=np.stack(o,-1);print(o[int((5+2)*P),8*P],o[int((-1+2)*P),8*P],o[int((3+2)*P),8*P+int(-2.6*P)]);o=np.ascontiguousarray(o);o.tofile('sdf.bin')
