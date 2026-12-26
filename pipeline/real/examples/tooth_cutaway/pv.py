import numpy as np,ctypes,cv2,time
fl=np.ctypeslib.ndpointer(np.float32,flags='C');C=ctypes.CDLL('./tooth.so');ci=ctypes.c_int;cf=ctypes.c_float
C.setsdf.argtypes=[fl];C.draw.argtypes=[fl,ci,ci,cf,cf,cf,cf,fl];SD=np.fromfile('sdf.bin',np.float32);C.setsdf(SD)
N='T EN DN WS RM INF DEAD AB PUL CLN FIL CRY GOO COLD ACD NIGHT BRU DEMZ'.split()
def shade(cx,cy,wd,w=1080,h=1920,rot=0,**k):
    p=np.zeros(32,np.float32)
    for a,b in k.items():p[N.index(a)]=b
    o=np.zeros((h,w,3),np.float32);C.draw(o,w,h,cx,cy,w/wd,rot,p);return o
if __name__=='__main__':
    L=[]
    for a in (dict(cx=0,cy=3.2,wd=15.5),dict(cx=-.2,cy=2.2,wd=4),dict(cx=-.2,cy=2.2,wd=1.1,DEMZ=1,NIGHT=.8),dict(cx=0,cy=3.5,wd=8,WS=1),dict(cx=0,cy=4.5,wd=9,EN=1,DN=.55,COLD=1,T=.2),dict(cx=0,cy=6.5,wd=11,EN=1,DN=1.02,INF=1,PUL=1),dict(cx=-3,cy=19,wd=10,EN=1,DN=1,DEAD=1,AB=1),dict(cx=0,cy=8,wd=15,EN=1,DN=1,CLN=1,FIL=.6)):
        t=time.time();a=dict(a);o=shade(a.pop('cx'),a.pop('cy'),a.pop('wd'),540,960,**a);print(round(time.time()-t,2));L.append(np.clip(o,0,1)**(1/2.2)*255)
    cv2.imwrite('p.jpg',np.vstack([np.hstack(L[:4]),np.hstack(L[4:])])[...,::-1])
