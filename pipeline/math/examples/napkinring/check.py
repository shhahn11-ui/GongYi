import numpy as np
for R in (3,4.5,6.9,100):
    a=np.sqrt(R*R-9);y=np.linspace(-3,3,2000001);A=np.pi*((R*R-y*y)-a*a);print(R,'hole',a,'V',np.trapezoid(A,y),'mid width',R-a)
print('ball',4/3*np.pi*27)
# 몬테카를로(단면 공식 없이)
g=np.random.default_rng(1)
for R in (3,4.5,6.9):
    p=g.uniform(-1,1,(20000000,3))*[R,R,3];r2=p[:,0]**2+p[:,1]**2;print('MC',R,((r2+p[:,2]**2<R*R)&(r2>R*R-9)).mean()*(2*R)**2*6)
from mpmath import mp,mpf,sqrt;mp.dps=50
R=mpf('6.371e6');print('earth width nm',(R-sqrt(R*R-mpf('.03')**2))*10**9)
