# the picture on the phone: back-lit lemon slices on black, one texel per screen pixel (linear light)
import numpy as np,cv2
from scipy.spatial import cKDTree
f4=np.float32;PX=.055;NW,NH=1236,2672;SS=2
r=np.random.RandomState(7);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def noise(h,w,s,seed):
    q=np.random.RandomState(seed);o=np.zeros((h,w),f4);a=1
    for k in range(5):
        n=q.standard_normal((int(h/s)+3,int(w/s)+3)).astype(f4);o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);a*=.55;s=max(s/2.1,1.01)
    return o/o.std()
W,H=NW*SS,NH*SS
yy,xx=np.mgrid[0:H,0:W].astype(f4);X=(xx+.5)/SS*PX-NW*PX/2;Y=-((yy+.5)/SS*PX-NH*PX/2) # mm, y up
IM=np.zeros((H,W,3),f4)
def slice_(cx,cy,R,rot,seed,ns,bright):
    global IM
    q=np.random.RandomState(seed);dx,dy=X-cx,Y-cy;m=(dx*dx+dy*dy<(R*1.06)**2);ys,xs=np.where(m);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    dx=dx[y0:y1,x0:x1];dy=dy[y0:y1,x0:x1];h,w=dx.shape
    n1=noise(h,w,260,seed);n2=noise(h,w,40,seed+1);n3=noise(h,w,9,seed+2)
    th=np.arctan2(dy,dx)+rot;rr=np.hypot(dx,dy);ph=[(k,q.uniform(-.010,.010),q.rand()*6.28) for k in (2,3,5)]
    Rl=R*(1+sum(a*np.cos(k*th+p) for k,a,p in ph));rn=rr/Rl*R
    # segments
    edges=(np.arange(ns)+q.uniform(-.13,.13,ns))/ns*2*np.pi;edges=np.sort(edges);tt=(th+.006*n1)%(2*np.pi)
    dm=np.full((h,w),9.,f4);seg=np.zeros((h,w),int)
    for i,e in enumerate(edges):
        d=(tt-e+np.pi)%(2*np.pi)-np.pi;dm=np.minimum(dm,np.abs(d)*np.maximum(rr,.2));seg+= (tt>e)
    seg%=ns
    ri=R-4.3+.35*n1*.5 # pulp outer radius
    # rounded segment corners : smooth max of side and outer distance
    a=.42+.05*n2-dm;b=rn-ri;c=2.1-rr;k=1.5
    def smx(a,b,k):h_=np.maximum(k-np.abs(a-b),0)/k;return np.maximum(a,b)+h_*h_*k*.25
    sd=smx(smx(a,b,2.6),c,1.0) # <0 in pulp
    # juice vesicles: stretched along the radius
    P=[];N=int(230*ns/9)
    for s in range(ns):
        a0=edges[s];a1=edges[(s+1)%ns]+(2*np.pi if s==ns-1 else 0);u=q.rand(N);rad=np.sqrt(q.uniform(.015,1.06,N))*(R-4.);an=a0+(a1-a0)*u;P.append(np.stack([np.full(N,s*50.),rad,an],1))
    P=np.concatenate(P)
    # metric: along local direction (slightly fanning) compress radius by 3.4
    am=P[:,2];pts=np.stack([P[:,1]*np.cos(am),P[:,1]*np.sin(am)],1)
    midang=np.array([(edges[s]+(edges[(s+1)%ns]+(2*np.pi if s==ns-1 else 0)))/2 for s in range(ns)])
    px=np.stack([rr*np.cos(th),rr*np.sin(th)],-1)+np.stack([n1*.25+n2*.10,noise(h,w,40,seed+5)*.10],-1)
    d1=np.full((h,w),9.,f4);d2=d1.copy();ID=np.zeros((h,w),int)
    for s in range(ns):
        ms=(seg==(s+1)%ns)&(sd<.4)
        if not ms.any():continue
        c_,s_=np.cos(midang[s]),np.sin(midang[s]);sel=P[:,0]==s*50.;A=pts[sel];U=np.stack([(A@[c_,s_])/3.6,A@[-s_,c_]],1);Q=px[ms];Qu=np.stack([(Q@[c_,s_])/3.6,Q@[-s_,c_]],1)
        D,I=cKDTree(U).query(Qu,k=2,workers=2);d1[ms]=D[:,0];d2[ms]=D[:,1];ID[ms]=I[:,0]+s*N
    e=d2-d1;wall=np.exp(-(e/.055)**2);tone=q.rand(N*ns)[ID];body=ss(0,.45,e)
    pulp=np.stack([1.0-.06*tone,.66+.16*tone-.10*body,.012+.03*tone],-1)
    L=(.66+.28*tone+.24*body+.06*n3*.6)*(1-.0*wall);L=L*(1-.22*np.exp(-(e/.035)**2))+.38*np.exp(-((e-.10)/.05)**2)
    gl=np.clip(noise(h,w,14,seed+9)-1.9,0,1)*body;depth=ss(0,1.6,-sd)
    pulp=pulp*(L*(.72+.38*depth)*(1+.10*n1))[...,None]
    pulp=pulp+(wall*.30)[...,None]*np.array([1,.74,.08],f4)+gl[...,None]*np.array([1.,.80,.05],f4)*1.0
    pith=np.stack([np.ones_like(n1),.955+.01*n2,.80+.03*n2],-1)*(.80+.045*n2+.05*n3*.6)[...,None]
    # membranes between segments glow, a bit yellow; pith towards rind white
    mem=ss(R-3.2,R-6.,rn);pith=pith*(1-mem[...,None]*np.array([.03,.12,.50],f4))
    o=pith+(pulp-pith)*ss(.10,-.16,sd)[...,None]
    rind=np.stack([np.ones_like(n1),.60+.03*n2,.012+0*n1],-1)*(.80+.10*n3*.5+.08*n2)[...,None];pore=ss(1.5,2.2,noise(h,w,16,seed+20));rind=rind*(1-.3*pore[...,None])
    kr=ss(R-1.75,R-1.25,rn+.10*n2);o=o+(rind-o)*kr[...,None];o*=(1-.45*ss(R-.7,R,rn))[...,None]
    al=ss(R+.03,R-.03,rn)[...,None]*1.;o=np.maximum(o,0)*bright
    IM[y0:y1,x0:x1]=IM[y0:y1,x0:x1]*(1-al)+o*al
slice_(26,58,21,.3,31,9,.38);slice_(-27,-56,22,1.1,41,10,.45)
slice_(0,0,29.,.17,11,10,1.0)
im=cv2.resize(IM,(NW,NH),interpolation=cv2.INTER_AREA);im=np.clip(im,0,1.);im[im.max(-1)<.004]=0
np.save('img.npy',np.ascontiguousarray(im.astype(f4)));cv2.imwrite('img.png',(im[...,::-1]**(1/2.2)*255).astype(np.uint8))
