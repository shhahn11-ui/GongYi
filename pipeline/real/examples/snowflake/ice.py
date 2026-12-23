import numpy as np
from cr import *
a,c=.4518,.7356;zu=.0622
nx,ny,nz_=3,2,2;LX,LY,LZ=nx*a,ny*a*3**.5,nz_*c
b1=np.array([a,0,0]);b2=np.array([-a/2,a*3**.5/2,0]);b3=np.array([0,0,c]);O=[]
for i in range(-8,9):
    for j in range(-8,9):
        for k in range(-3,5):
            for u,v,w in((1/3,2/3,zu),(2/3,1/3,zu+.5),(2/3,1/3,-zu),(1/3,2/3,.5-zu)):
                p=(i+u)*b1+(j+v)*b2+(k+w)*b3+1e-6
                if 0<=p[0]<LX and 0<=p[1]<LY and 0<=p[2]<LZ:O.append(p)
O=np.array(O);LL=np.array([LX,LY,LZ]);assert len(O)==8*nx*ny*nz_,len(O)
E=[]
for i in range(len(O)):
    d=O-O[i];d-=np.round(d/LL)*LL;r=np.linalg.norm(d,axis=1)
    for j in np.where((r>.1)&(r<.30))[0]:
        if j>i:E.append((i,j,d[j]))
assert len(E)==2*len(O),len(E)
# ice rules: orient bonds along Euler circuits -> two protons in, two out everywhere
adj={i:[] for i in range(len(O))}
for e,(i,j,d) in enumerate(E):adj[i].append((e,j));adj[j].append((e,i))
rg=np.random.RandomState(2);used=set();don={}
for q in adj.values():rg.shuffle(q)
for s0 in range(len(O)):
    while True:
        v=s0;moved=False
        while True:
            nx_=[(e,w) for e,w in adj[v] if e not in used]
            if not nx_:break
            e,w=nx_[0];used.add(e);don[e]=v;v=int(w);moved=True
        if not moved:break
cnt=np.bincount(list(don.values()),minlength=len(O));assert (cnt==2).all()
ph=rg.rand(len(O),3)*6.28;fq=rg.uniform(2.2,4.,(len(O),3))
TN,TR=512,.25;yy,xx=np.mgrid[0:TN,0:TN]*TR
def hexd(x,y):x,y=np.abs(x),np.abs(y);return np.maximum(x,.5*x+.8660254*y)
top=np.zeros((TN,TN),np.float32);q=np.random.RandomState(9);SZ=TN*TR
for i in range(60):
    cx,cy=q.rand(2)*SZ;r=q.uniform(4,17);dx=(xx-cx+SZ/2)%SZ-SZ/2;dy=(yy-cy+SZ/2)%SZ-SZ/2;top-=c/2*(hexd(dx,dy)<r)*(1 if i%2 else -1)
top-=top.max()+.0;top=np.clip(top,-6*c/2,0);cd=np.hypot((xx+SZ/2)%SZ-SZ/2,(yy+SZ/2)%SZ-SZ/2);top[hexd((xx+SZ/2)%SZ-SZ/2,(yy+SZ/2)%SZ-SZ/2)<5]=0
top=np.ascontiguousarray(np.where(top>-.01,.12,top+.12-.12*0).astype(np.float32))
FC=np.array([.085,.22,.58],np.float32)
def build(t,vib=.0075):
    P=O+vib*np.sin(ph+fq*t*2.2);L=[]
    for p in P:L.append([*p,*p,.060,0])
    for e,(i,j,d) in enumerate(E):
        s=don[e];o,dd=(i,d) if s==i else (j,-d);k=j if s==i else i;dv=dd+(P[k]-O[k])-(P[o]-O[o]);u=dv/np.linalg.norm(dv);A=P[o];h=A+u*.101
        L.append([*h,*h,.036,1]);L.append([*A,*h,.019,2]);L.append([*(h+u*.036),*(A+dv-u*.060),.0085,3])
    L=np.ascontiguousarray(np.array(L,np.float32));S.lset(L,len(L),LX,LY,LZ,top,TN,TR)
def lat(D,t,tx=0,ty=0,roll=0,xy=(0,0),aa=1,f=F0,fog=None,w=W,h=H,lamp=.0,puls=0):
    build(t);Rx=np.array([[1,0,0],[0,np.cos(tx),-np.sin(tx)],[0,np.sin(tx),np.cos(tx)]]);Ry=np.array([[np.cos(ty),0,np.sin(ty)],[0,1,0],[-np.sin(ty),0,np.cos(ty)]]);R=Ry@Rx
    r=np.array([np.cos(roll),np.sin(roll),0]);u=np.array([-np.sin(roll),np.cos(roll),0]);fw=np.array([0,0,-1.]);r,u,fw=[(R@v).astype(np.float32) for v in(r,u,fw)]
    o=np.array([*xy,0.])-(fw.astype(float)*D if D>0 else np.array([0,0,-1.])*D)
    if fog is None:fog=max(1.7,abs(D)*.55 if D>0 else 1.7)
    out=np.empty((h,w,3),np.float32);S.lat(o,np.ascontiguousarray(r),np.ascontiguousarray(u),np.ascontiguousarray(fw),w,h,f,fog,FC,aa,puls,lamp,0,h,out);return out
