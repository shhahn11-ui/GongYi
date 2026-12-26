import numpy as np,cv2
from scipy.interpolate import splprep,splev
from scipy.ndimage import distance_transform_edt as edt
f4=np.float32;S=28;U0,V0=-4.,-44.;WW,HH=2016,2968 # u -4..68, v -44..62
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
vv,uu=np.mgrid[0:HH,0:WW].astype(f4);uu=uu/S+U0;vv=vv/S+V0
r=np.random.RandomState(2)
def fbm(sc,o=5,seed=0,ax=1,ay=1):
    q=np.random.RandomState(seed);z=0
    for k in range(o):
        n=q.normal(0,1,(int(HH/S/sc*2**k*ay)+4,int(WW/S/sc*2**k*ax)+4)).astype(f4);z=z+cv2.resize(n,(WW,HH),interpolation=cv2.INTER_CUBIC)*.55**k
    return z/z.std()
px=lambda P:np.round((np.asarray(P,float)-[U0,V0])*S*16).astype(np.int32)
def closed(P,s=0):
    P=np.array(P,float);t,_=splprep([np.r_[P[:,0],P[0,0]],np.r_[P[:,1],P[0,1]]],s=s,per=1);return np.stack(splev(np.linspace(0,1,1500),t),1)
def curve(P,n=90):
    P=np.array(P,float);k=min(3,len(P)-1);t,_=splprep(P.T,s=0,k=k);return np.stack(splev(np.linspace(0,1,n),t),1)
def stroke(im,C,w0,w1,val=1.):
    for i in range(len(C)-1):
        w=w0+(w1-w0)*i/len(C);cv2.line(im,tuple(px(C[i])),tuple(px(C[i+1])),val,max(1,int(round(w*S))),cv2.LINE_AA,4)
FW=dict(out=[(1,-3),(12,-13),(26,-24),(40,-32.5),(52,-37),(58.5,-37.2),(61.5,-34),(60.5,-27),(57.5,-18),(55.5,-9),(54,-1),(51,6),(45,9.5),(34,9),(20,7),(8,5),(1,3)],
 cell=[(3,-2),(16,-11),(29,-17.5),(33,-16),(33,-12),(29,-9),(16,-4),(3,-.5)],
 veins=[[(2,-3),(16,-14.5),(30,-24),(40,-31)],[(22,-17),(34,-25),(47,-34.5)],[(29,-17.5),(42,-27.5),(54,-36.6)],[(29,-17.5),(44,-26.5),(59.5,-35.5)],[(33,-16),(46,-23),(60.6,-27.5)],[(33,-14),(46,-17),(58,-19.5)],[(33,-12),(45,-11.5),(55.8,-10.5)],[(27,-8.4),(40,-5),(54,-1.5)],[(18,-4.6),(34,.8),(50,6)],[(2,.5),(20,4),(40,8.8)]])
HW=dict(out=[(1,-1),(12,-3),(28,-3),(42,1),(50,8),(52.5,17),(51,26),(47.5,34),(42,41),(35,46.5),(28,50.5),(22,54.5),(17,54),(14,48),(10.5,38),(6.5,24),(3,10)],
 cell=[(3,3),(14,5),(26,9),(28,14),(24,18),(13,11),(4,6)],
 veins=[[(2,0),(20,1),(36,2.5),(49,7)],[(14,5),(32,7),(52,17)],[(26,9),(39,14.5),(51,26)],[(28,14),(38,22),(47.6,34)],[(27,16),(34.5,28),(41.5,41)],[(24,18),(29,32),(34.5,46.5)],[(17,14),(21.5,32),(27.5,50)],[(9,9),(14,28),(20,53.5)],[(3,5),(8,24),(14,46)]])
def eye(A,c,R,q=1.):
    d=np.hypot((uu-c[0]),(vv-c[1])*q)/R
    d=d*(1+.02*fbm(3,3,int(c[0])))
    for a,b,col in ((1.62,1.48,(.30,.21,.12)),(1.45,1.28,(.085,.045,.022)),(1.22,1.08,(.55,.42,.24)),(1.04,.86,(.70,.45,.10)),(.84,.80,(.015,.010,.010))):
        k=1-ss(b,a,d) if a>b else 0;A[:]=A*(1-k[...,None])+np.array(col,f4)*k[...,None]
    k=np.exp(-(((uu-c[0])/(R*.42))**2+((vv-c[1])/(R*.5))**2)**1.5*1.4)*(.4+.6*(fbm(.25,3,5)>-.2));A[:]=A*(1-.75*k[...,None])+np.array((.40,.14,.06),f4)*.75*k[...,None]
    k=np.exp(-(np.hypot(uu-c[0]-.05*R,vv-c[1]+.05*R)/(R*.17))**4);A[:]=A*(1-k[...,None])+np.array((.92,.94,.98),f4)*k[...,None]
for nm,Wg in (('fore',FW),('hind',HW)):
    C=closed(Wg['out']);m=np.zeros((HH,WW),np.uint8);cv2.fillPoly(m,[px(C)],255,cv2.LINE_8,4)
    # scalloped outer edge between veins
    di=edt(m>0).astype(f4)/S;do=edt(m==0).astype(f4)/S;sd=di-do
    ends=[v[-1] for v in Wg['veins']];dv=np.full((HH,WW),1e3,f4)
    for e in ends:dv=np.minimum(dv,np.hypot(uu-e[0],vv-e[1]))
    sd=sd+(.55 if nm=='hind' else .28)*np.exp(-(dv/2.2)**2)-(.45 if nm=='hind' else .2)+.05*fbm(.7,3,3)
    alpha=ss(-.03,.03,sd)
    V=np.zeros((HH,WW),f4);cell=curve(Wg['cell'][:],160)
    for v in Wg['veins']:stroke(V,curve(v),.42,.20)
    stroke(V,curve(Wg['cell']),.36,.30);stroke(V,C,.5,.5)
    V=cv2.GaussianBlur(V,(0,0),1.8);Vd=edt(V<.4).astype(f4)/S
    # distances to margins
    outer=C[(C[:,0]>(38 if nm=='fore' else 14))&((C[:,1]>-36.5) if nm=='fore' else (C[:,1]>4.5))];M=np.ones((HH,WW),np.uint8);cv2.polylines(M,[px(outer)],False,0,2,cv2.LINE_8,4);dm=edt(M).astype(f4)/S
    n1=fbm(4,5,11);n2=fbm(.9,4,12)
    if nm=='fore':
        ap=ss(40,60,uu)*ss(-12,-34,vv);bw=6.2+9*ap+1.6*np.cos(np.clip(Vd,0,4)*1.1)*-.9
        cost=C[(C[:,1]<-3)&(C[:,0]<58)];M[:]=1;cv2.polylines(M,[px(cost)],False,0,2,cv2.LINE_8,4);dc=edt(M).astype(f4)/S
        dark=np.maximum(1-ss(bw-1.1,bw+1.4,dm+.4*n1+.35*n2),1-ss(.9+2.2*ap,2.2+4.5*ap,dc+.25*n2))
    else:
        bw=6.0-2.0*np.clip(Vd/3.,0,1);dark=1-ss(bw-1.,bw+1.2,dm+.35*n1+.3*n2)
        inner=1-ss(3.5,9.5,uu-.17*np.maximum(vv,0)+.4*n1);dark=np.maximum(dark,inner*.92)
    base=1-ss(6,17,np.hypot(uu,vv*1.1)+.8*n1);dark=np.maximum(dark,.55*base)
    white=np.zeros((HH,WW),f4)
    E=np.array(sorted(ends,key=lambda e:e[1])) if nm=='fore' else np.array(ends)
    for i in range(len(E)-1):
        a,b=E[i],E[i+1];c=(a+b)/2
        if nm=='fore' and c[1]<-34.5:continue
        t=(b-a)/np.hypot(*(b-a));nn=np.array([-t[1],t[0]]);ct=np.array([25.,-10.]) if nm=='fore' else np.array([20.,18.]);nn*=np.sign((ct-c)@nn)
        for off,w,h,g in ((1.7,1.0,.42,.75),(4.4,.75,.62,.95 if nm=='fore' else .0)):
            for sg in ((-1,1) if off<2 else (0,)):
                p=c+nn*off+t*sg*1.15*(np.hypot(*(b-a))/6.5);x=(uu-p[0])*t[0]+(vv-p[1])*t[1];y=(uu-p[0])*nn[0]+(vv-p[1])*nn[1];white=np.maximum(white,g*np.exp(-((x/w)**2+(y/h)**2)**1.6*(1+.15*n2)))
    if nm=='fore':
        for p,a_,w,h in (((42,-27.6),.55,2.5,.8),((47.5,-27.0),.5,1.3,.75),((50.2,-22.5),.4,1.,.7)):
            x=(uu-p[0])*np.cos(a_)-(vv-p[1])*np.sin(a_)*-1;x=(uu-p[0])*np.cos(-a_)+(vv-p[1])*np.sin(-a_);y=-(uu-p[0])*np.sin(-a_)+(vv-p[1])*np.cos(-a_);white=np.maximum(white,.95*np.exp(-((x/w)**2+(y/h)**2)**1.5))
    blue=(1-dark)*(1-.62*np.clip(V*1.1,0,1))*(1-white);blue=np.clip(blue*(1+.05*n1),0,1.15)
    # underside
    A=np.empty((HH,WW,3),f4);A[:]=(.150,.088,.045);A*=(1+.12*n1+.10*n2)[...,None]
    dd=dm+.5*n1*.6
    for a,b,col,k_ in ((.0,1.1,(.05,.028,.015),.8),(1.3,2.2,(.42,.30,.17),.85),(2.5,3.1,(.06,.033,.018),.7),(3.4,4.3,(.36,.25,.14),.75),(14.5,16.,(.40,.31,.19),.55),(16.,20.,(.085,.05,.027),.45)):
        k=k_*ss(a-.2,a+.2,dd)*(1-ss(b-.25,b+.25,dd));A=A*(1-k[...,None])+np.array(col,f4)*k[...,None]
    for (e,R) in (((( 47,-22.5),2.5),((46.8,-12.5),2.7),((44.5,-3.5),3.6)) if nm=='fore' else (((42.,8.5),3.9),((38.5,26),3.4),((32,33.8),3.6),((25.2,39.2),3.2))):eye(A,e,R)
    A*=(1-.35*np.clip(V,0,1))[...,None];A=np.clip(A,.004,1)
    pl=np.clip(Vd,0,3);H=.55*V-.16*np.cos(pl*1.05)+.02*n2 # mm: veins + pleats
    H=cv2.GaussianBlur(H.astype(f4),(0,0),4)
    o=np.dstack([blue,white,alpha,H,A,dark]).astype(f4);o.tofile(f'tx/{nm}.bin')
    ig=np.dstack([white*.9+.01,blue*.25+white*.9+.01,blue*.95+white*.9+.01])*alpha[...,None]+(1-alpha[...,None])*.3;cv2.imwrite(f'tx/{nm}.jpg',np.hstack([ig[::3,::3,::-1],(A*alpha[...,None]+(1-alpha[...,None])*.3)[::3,::3,::-1]])**.4545*255)
