import numpy as np,cv2
f4=np.float32
def dof(im,z,foc,k,mxr=22.):
    "thin-lens blur from depth; k = strength in px"
    h,w=z.shape;s=w/1080;coc=np.clip(np.abs(1-foc/np.maximum(z,1e-3))*k,0,mxr)*s;near=(z<foc*.8);nb=cv2.GaussianBlur(np.where(near,coc,0).astype(f4),(0,0),7*s);coc=np.maximum(coc,nb*1.15);coc=cv2.GaussianBlur(coc.astype(f4),(0,0),1.6*s)
    L=[im];R=[0.,1.6,4.,9.,18.]
    x=np.minimum(im,14)
    for r_ in R[1:]:
        r2=r_*s
        if r2>5:d=4;b=cv2.resize(cv2.GaussianBlur(cv2.resize(x,(w//d,h//d),interpolation=cv2.INTER_AREA),(0,0),r2/d),(w,h),interpolation=cv2.INTER_LINEAR)
        else:b=cv2.GaussianBlur(x,(0,0),max(r2,.3))
        L.append(b)
    lv=np.interp(coc/s*.75,R,range(5)).astype(f4);o=im.copy()
    for i in range(1,5):
        a=np.clip(lv-(i-1),0,1)[...,None];o=o*(1-a)+L[i]*a
    return o.astype(f4)
def bloom(c,k,th=.9):
    h,w=c.shape[:2];s=cv2.resize(np.maximum(c-th,0),(w//4,h//4),interpolation=cv2.INTER_AREA);s=np.minimum(s,14);u=w/1080;b=cv2.GaussianBlur(s,(0,0),4*u)*.5+cv2.GaussianBlur(s,(0,0),16*u)*.3+cv2.GaussianBlur(s,(0,0),50*u)*.2;return c+k*cv2.resize(b,(w,h))
def grade(u8):
    "deeper blue: ACES washes strong blue out"
    x=u8.astype(f4);r,g,b=x[...,0],x[...,1],x[...,2];m=np.clip((b-r)/(b+1)*1.9-.45,0,1)*np.clip((b-g)/(b+1)*4,0,1);x[...,0]=r*(1-.72*m);x[...,1]=g*(1-.13*m);x[...,2]=np.minimum(b*(1+.07*m),255);return x.astype(np.uint8)
