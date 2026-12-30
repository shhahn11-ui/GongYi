import sys;from drv import *
from multiprocessing import Pool
def f(i):return cv2.resize(render(i/15,4),(270,480),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    N=int(DUR*15)
    with Pool(2) as p:L=p.map(f,range(N),chunksize=8)
    d=[float(np.abs(L[i].astype(int)-L[i-1]).mean()) for i in range(1,N)]
    print([(round((i+1)/15,2),round(x,1)) for i,x in enumerate(d) if x>1.7*np.mean(d[max(0,i-6):i+7]) and x>2])
    S=[l[...,::-1] for l in L[::13]]
    while len(S)%13:S.append(S[0]*0)
    cv2.imwrite('pv.jpg',np.vstack([np.hstack(S[i:i+13]) for i in range(0,len(S),13)]))
