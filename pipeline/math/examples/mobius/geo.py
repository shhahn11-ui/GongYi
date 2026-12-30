"""뫼비우스 띠: R=1, 반폭 HW. 두 바퀴 도는 띠를 큰 고리로 푸는 변형을 만들고 스스로 지나가지 않는지 검사"""
import numpy as np,os
PI=np.pi;HW=.30
nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
mix=lambda a,b,t:a+(b-a)*t
sm=lambda t:t*t*(3-2*t);ss=lambda a,b,x:sm(np.clip((x-a)/(b-a),0,1))
def er(t):return np.stack([np.cos(t),np.sin(t),0*t],-1)
Z=np.array([0,0,1.])
def Wd(t):return np.cos(t/2)[:,None]*er(t)+np.sin(t/2)[:,None]*Z
N=721;U=np.linspace(0,2*PI,N)
def curve(k,a0,end):
    """k 0→1. A e^2iu + B e^3iu + C e^iu + K, z=D sin u. 먼저 B를 없애고(달팽이꼴) C를 키우면 고리가 저절로 풀린다"""
    cx,cy,K,Dz=end;B=a0/2*(1-ss(0,.25,k));q=ss(.0,.9,k);A=1-ss(.12,.80,k);C=np.array([mix(a0/2,cx,q),mix(a0/2,cy,q)]);D=a0+(1.0-a0)*ss(0,.42,k)+(Dz-1.0)*ss(.60,1,k)
    e=lambda n:np.stack([np.cos(n*U),np.sin(n*U)],-1);P=A*e(2)+B*e(3)+C*e(1);x=A-B-C[0]
    if K:P[:,0]+=mix(1-a0,0.05+.0*k,ss(0,.5,k))*0+ (max(x,.05)-x if k<.5 else .05-x) # u=π 점은 늘 작은 고리 안
    return np.c_[P,np.sin(U)*D]
def resample(P,L=None):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];x=np.linspace(0,d[-1],N);return np.stack([np.interp(x,d,P[:,j]) for j in range(3)],-1),d[-1]
def make(a0,end,scale,n=150):
    Cs,Ds=[],[];d=Wd(2*U)
    for i in range(n+1):
        k=i/n;P=curve(k,a0,end);P,L=resample(P)
        if scale:f=4*PI/L;P=P*(1+(f-1)*ss(0,.25,k))
        T=np.gradient(P,axis=0);T[0]=T[-1]=P[1]-P[-2];T=nz(T);d=d-(d*T).sum(1,keepdims=True)*T;assert np.linalg.norm(d,axis=1).min()>.3;d=nz(d)
        for _ in range(int(60*ss(0,.4,k))):
            l=np.roll(d[:-1],1,0)+np.roll(d[:-1],-1,0);l=np.vstack([l,l[:1]]);d=d*.2+l*.4;d-=(d*T).sum(1,keepdims=True)*T;d=nz(d)
        Cs.append(P);Ds.append(d.copy())
    return np.array(Cs),np.array(Ds)
def link(A,B):
    a=(A[1:]+A[:-1])/2;b=(B[1:]+B[:-1])/2;da=np.diff(A,axis=0);db=np.diff(B,axis=0);r=a[:,None]-b[None];return (np.cross(da[:,None],db[None])*r).sum(-1).__truediv__(np.linalg.norm(r,axis=-1)**3).sum()/(4*PI)
E1=(2.0,2.0,0,.30);E2=(1.55,1.85,1.45,.72)
if __name__=='__main__':
    from scipy.spatial import cKDTree
    for nm,a0,end,h,sc in (('one',HW/2+.02,E1,HW/2,True),('two',HW*2/3+.02,E2,HW/3,True)):
        C,D=make(a0,end,sc);np.savez(nm+'.npz',C=C.astype('f4'),D=D.astype('f4'));f=3
        for i in range(0,151,10):
            P=C[i];x=np.linspace(-1,1,7);Q=(P[::f,None]+D[i][::f,None]*x[:,None]*h);n=len(Q);q=Q.reshape(-1,3);iu=np.repeat(np.arange(n)*f,7);m=9
            t=cKDTree(q);pr=t.query_pairs(.12,output_type='ndarray');g=np.abs(iu[pr[:,0]]-iu[pr[:,1]]);g=np.minimum(g,N-1-g);b=pr[g>70];md=np.linalg.norm(q[b[:,0]]-q[b[:,1]],axis=1).min() if len(b) else 9
            e1=P+D[i]*h;s=f'{nm} {i} 자기거리 {md:.3f} 가장자리 연결수 {link(P,e1):.2f}'
            if nm=='two':
                th=np.linspace(0,2*PI,361);c=er(th);c2=(c[:,None]+Wd(th)[:,None]*x[:,None]*HW/3).reshape(-1,3);s+=f' 작은고리와 거리 {t.query(c2)[0].min():.3f} 연결수 {link(P,c):.2f}'
            L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum();print(s,f'길이/2pi {L/2/PI:.3f}',P.min(0).round(2),P.max(0).round(2))
