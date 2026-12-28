import numpy as np
# 큰 원 반지름 2r 안에서 r이 미끄럼 없이 구름: 중심 C=r(cosθ,sinθ), 회전 -θ → 테두리 점 = C + r(cos(α-θ),sin(α-θ))
th=np.linspace(0,2*np.pi,20001)
for al in np.linspace(0,2*np.pi,9):
    P=np.exp(1j*th)+np.exp(1j*(al-th));q=P*np.exp(-1j*al/2);print(round(al,2),'직선 이탈',abs(q.imag).max(),'끝',q.real.min(),q.real.max())
# 미끄럼 없음: 접점의 물질점 속도 0
C=np.exp(1j*th);T=2*np.exp(1j*th);v=1j*C+(-1j)*(T-C);print('접점 속도',abs(v).max())
