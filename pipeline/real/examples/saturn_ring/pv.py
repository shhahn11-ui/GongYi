import cam as CM,numpy as np,cv2,OpenEXR,sys
from tm import film
def alpha(p):
    f=OpenEXR.File(p,separate_channels=True);c={k:v for q in f.parts for k,v in q.channels.items()};g=lambda e:[c[k].pixels for k in c if 'Combined' in k and k.endswith(e)][0]
    return np.dstack([g('.'+x) for x in 'RGB']).astype(np.float32),g('.A').astype(np.float32),[c[k].pixels for k in c if k.endswith('.Z')][0].astype(np.float32)
if __name__=='__main__':
    L=[]
    for k in map(int,sys.argv[1].split(',')):
        c,a,z=alpha(f'keys/P{k:02d}.exr');h,w=a.shape;D=.7*1.13**-k;B=CM.basis(*CM.PE)
        o,zz,_=CM.saturn(CM.TG-D*B[2],B,1.55*h/2,w,h,hide=(2.,12.));L.append(film(c+o*(1-a[...,None])))
    cv2.imwrite('p.jpg',np.hstack(L)[...,::-1])
