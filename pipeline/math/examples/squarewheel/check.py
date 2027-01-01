import numpy as np
# 정n각형(내접반지름1): 길 y=-cosh x, 중심(x,0). 법선 기울기 tanθ=sinh x
for n in (3,4,5,6):
    h=np.tan(np.pi/n); xm=np.arcsinh(h); R=1/np.cos(np.pi/n)
    w=0
    for x in np.linspace(-xm,xm,401):
        th=np.arctan(np.sinh(x)) # 변의 기울기: 길 접선 -sinh x
        # 접점: 중심에서 cosh 아래. 변 위 위치 s=sinh x = 호의 길이
        d=np.cosh(x)*np.cos(th); s=np.cosh(x)*np.sin(th)
        w=max(w,abs(d-1),abs(s-np.sinh(x)))
        # 관통: 다각형 둘레점이 길 아래로 가는 깊이
    pen=0
    for x in np.linspace(-xm,xm,401):
        th=np.arctan(np.sinh(x)); vs=[(-np.pi/2-th+np.pi/n+2*np.pi*k/n) for k in range(n)]
        # 변의 아래 법선방향: 접선기울기 -sinh → 법선각 -pi/2 - th
        V=np.array([[x+R*np.cos(a),R*np.sin(a)] for a in vs])
        for i in range(n):
            u=np.linspace(0,1,200)[:,None];P=V[i]*(1-u)+V[(i+1)%n]*u
            xx=(P[:,0]+xm)%(2*xm)-xm; pen=max(pen,(-np.cosh(xx)-P[:,1]).max())
    print(n,'err',w,'span',2*xm,'bump',R-1,'penetration',pen)
