import sys;from drv import *
render=frame
from multiprocessing import Pool
def f(i):return cv2.resize(render(i/15,6),(180,320),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    N=int(DUR*15)
    with Pool(2) as p:L=p.map(f,range(N),chunksize=8)
    d=[float(np.abs(L[i].astype(int)-L[i-1]).mean()) for i in range(1,N)]
    m=np.median(d);print([(round((i+1)/15,2),round(x,1)) for i,x in enumerate(d) if x>1.6*np.mean(d[max(0,i-6):i+7]) and x>3])
    print([round(np.mean(d[i:i+15]),1) for i in range(0,N,15)])
    S=[l[...,::-1] for l in L[::11]];
    while len(S)%11:S.append(S[0]*0)
    cv2.imwrite('pv.jpg',np.vstack([np.hstack(S[i:i+11]) for i in range(0,len(S),11)]))
