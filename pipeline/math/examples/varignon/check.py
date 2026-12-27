import numpy as np
r=np.random.RandomState(0)
for dim in (2,3):
    m=0
    for _ in range(100000//10):
        A,B,C,D=r.normal(size=(4,dim))*3;P,Q,R,S=(A+B)/2,(B+C)/2,(C+D)/2,(D+A)/2
        m=max(m,np.abs((Q-P)-(R-S)).max(),np.abs((Q-P)-(C-A)/2).max(),np.abs((S-P)-(D-B)/2).max())
    print(dim,'max err',m)
