# winter village at dusk. 1 unit = 1 m
from bl import *
rs=np.random.RandomState(3);random.seed(3)
s=reset(int(os.environ.get('SPP','24')));s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.use_fast_gi=False
MODE=os.environ.get('MODE','sharp')
def ter(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float)
    return .35*np.sin(x*.13+1)*np.sin(y*.11+.5)+.12*np.sin(x*.41+y*.23)+.05*np.sin(x*1.1-y*.8)+np.maximum(y-60,0)**1.3*.016+np.maximum(np.abs(x)-14,0)**1.2*.05
# snow
M=N('snow');co=M.coord();nz=M.noise(1.6,8,co,.6);SN=M.surf(M.n('ShaderNodeBsdfPrincipled',Base_Color=(.86,.90,.96,1),Roughness=.5,Normal=M.bump(M.math('ADD',nz,M.math('MULTIPLY',M.noise(38,4,co),.10)),.8,.16)))
M=N('snow2');co=M.coord();SP=M.surf(M.n('ShaderNodeBsdfPrincipled',Base_Color=(.84,.89,.96,1),Roughness=.6,Normal=M.bump(M.noise(5,5,co),.5,.06)))
M=N('ndl');c=M.ramp(M.n('ShaderNodeNewGeometry').outputs['Random Per Island'],[(0,(.012,.030,.018)),(.5,(.020,.050,.028)),(.85,(.03,.065,.035)),(1.,(.25,.30,.34))]);ND=M.surf(M.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=.6))
M=N('wood');co=M.coord();w=M.n('ShaderNodeTexWave',{'bands_direction':'Z'},Vector=co,Scale=1.6,Distortion=1.,Detail=3.);c=M.mix(w.outputs[1],(.030,.014,.007),(.11,.052,.026));WD=M.surf(M.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=.7,Normal=M.bump(w.outputs[1],.8,.05)))
M=N('trunk');TK=M.surf(M.n('ShaderNodeBsdfPrincipled',Base_Color=(.03,.02,.014,1),Roughness=.9))
def emit(n,c,st):M=N(n);return M.surf(M.n('ShaderNodeEmission',Color=(*c,1),Strength=st))
WN=emit('win',(1.,.50,.16),9.);BU=emit('bulb',(1.,.55,.18),55.);BR=emit('b2',(1.,.18,.08),30.);STR=emit('star',(1.,.72,.30),40.)
# ground
xs=np.concatenate([-np.geomspace(260,2.6,170),np.linspace(-2.5,2.5,170),np.geomspace(2.6,260,170)]);ys=np.concatenate([np.linspace(1.,33,640),np.geomspace(33.2,420,220)])
X,Y=np.meshgrid(xs,ys);Z=ter(X,Y);path=np.exp(-((X-1.2*np.sin(Y*.09))/1.1)**2)*(Y<40);foot=0
for k in range(70):
    fy=3+k*.42;fx=1.2*np.sin(fy*.09)+(.13 if k%2 else -.13);foot=foot+np.exp(-(((X-fx)/.075)**2+((Y-fy)/.14)**2)**2)
qq=np.random.RandomState(8);mnd=sum(a*np.exp(-(((X-x)/w)**2+((Y-y)/(w*1.3))**2)) for x,y,w,a in zip(qq.uniform(-12,12,60),qq.uniform(4,30,60),qq.uniform(.5,1.8,60),qq.uniform(.05,.35,60)))
Z=Z-.20*path-.10*foot+mnd*(1-path)
nx,ny=len(xs),len(ys);i=np.arange(ny-1)[:,None]*nx+np.arange(nx-1)[None];F=np.stack([i,i+1,i+nx+1,i+nx],-1).reshape(-1,4)
obj(mesh('g',np.stack([X,Y,Z],-1).reshape(-1,3),F,SN))
# mountains
def ridge(y,h,seed,x0=400,mat=None):
    q=np.random.RandomState(seed);n=500;x=np.linspace(-x0,x0,n);z=np.zeros(n)
    for k in range(9):z+=h*.62**k*np.interp(x,np.linspace(-x0,x0,5*2**k//1+2),q.rand(5*2**k+2))
    L=60;t=np.linspace(0,1,L)[:,None];XX=np.broadcast_to(x,(L,n));ZZ=t*z*.62;ZZ=ZZ+.05*h*np.random.RandomState(seed+9).normal(0,1,(L,n))*t*(1-t)*.4;YY=y+80*t+0*x+12*np.sin(x*.05+t*6)
    i=np.arange(L-1)[:,None]*n+np.arange(n-1)[None];obj(mesh('m',np.stack([XX,YY,ZZ],-1).reshape(-1,3),np.stack([i,i+1,i+n+1,i+n],-1).reshape(-1,4),mat or SN))
ridge(420,150,4,800);ridge(330,75,9,700)
# spruce
def branch(L,q):
    V=[];n=int(L*210);u=q.uniform(.06,1,n)**.8;side=q.choice([-1,1],n)
    # needle-twigs: small blades around side twigs
    w=(1-u)*.42*L+.05;r=q.rand(n)**.7*w;x=u*L+r*.45;y=side*r;z=-.18*L*u**2-.10*r+q.normal(0,.02,n)
    P=np.stack([x,y,z],1);out=[]
    m=9;P=np.repeat(P,m,0);d=np.stack([.5+0*P[:,0],np.repeat(side,m)*.5,0*P[:,0]],1)+q.normal(0,.55,(len(P),3));d/=np.linalg.norm(d,axis=1,keepdims=True)
    P=P+q.normal(0,.022,P.shape);l=q.uniform(.035,.075,len(P))[:,None];t=np.cross(d,q.normal(0,1,d.shape));t/=np.linalg.norm(t,axis=1,keepdims=True)
    V=np.stack([P-t*.0045,P+t*.0045,P+d*l],1).reshape(-1,3);return V
def pad(L,q):
    n,m=12,10;t=np.linspace(0,1,n);a=np.linspace(0,2*np.pi,m,endpoint=False);w=(np.sin(np.pi*(t*.9+.08))**.7)*(.30*L*(1-.55*t)+.03);x=t*L*.98;zc=-.18*L*t**2+.03
    X=x[:,None]+0*a;Yq=w[:,None]*np.cos(a)*(1+q.normal(0,.16,(n,m)));Zq=zc[:,None]-.08*np.abs(Yq)+np.where(np.sin(a)>0,.17*L**.5*np.sin(a),.02*np.sin(a))*np.sqrt(w/w.max())[:,None]*(1+q.normal(0,.16,(n,m)))
    V=np.stack([X,Yq,Zq],-1).reshape(-1,3);i=np.arange(n-1)[:,None]*m;j=np.arange(m)[None];k=(j+1)%m;return V,np.stack([i+j,i+k,i+m+k,i+m+j],-1).reshape(-1,4)
def tree(H,seed,bulbs=False):
    q=np.random.RandomState(seed);NV=[];PD=[];B=[];z=.07*H
    while z<H*.985:
        k=z/H;L=(1-k)**.85*H*.24*q.uniform(.85,1.1)+.12;n=q.randint(6,9);a0=q.rand()*6.28
        for j in range(n):
            a=a0+j*6.28/n+q.normal(0,.18);l=L*q.uniform(.78,1.12);ti=(.55*k-.12)+q.normal(0,.07);ca,sa,ct,st=np.cos(a),np.sin(a),np.cos(ti),np.sin(ti)
            R=np.array([[ca*ct,-sa,-ca*st],[sa*ct,ca,-sa*st],[st,0,ct]]);v=branch(l,q);NV.append(v@R.T+[0,0,z])
            if q.rand()<.93:
                v,f=pad(l*q.uniform(.75,1.),q);PD.append((v@R.T+[0,0,z],f))
            if bulbs:
                for u in np.arange(.35,1.02,.24/ max(l,.3)):
                    p=np.array([u*l,q.normal(0,.12*l*(1.1-u)),-.18*l*u*u-.05]);B.append(p@R.T+[0,0,z])
        z+=.052*H*(1-.62*k)*q.uniform(.85,1.15)*(8/H)**.35
    v=np.concatenate(NV);F=np.arange(len(v)).reshape(-1,3);tk=tube(np.stack([0*np.linspace(0,1,9),0*np.linspace(0,1,9),np.linspace(-.5,H,9)],1),np.linspace(.022*H,.004,9),8)
    return [mesh('n',v,F,ND,False),mesh('p',*join(PD),SP),mesh('t',*tk,TK)],np.array(B) if bulbs else None
def place(T,x,y,sc=1,r=None):
    for m in T:obj(m,None,(x,y,float(ter(x,y))-.1),(0,0,rs.rand()*6.28 if r is None else r),sc)
HT,B=tree(9.,11,True);HX,HY=-3.9,25.;place(HT,HX,HY,1,.3)
import bmesh
b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=2,radius=1);sv=np.array([v.co[:] for v in b.verts]);sf_=np.array([[v.index for v in f.verts] for f in b.faces]);b.free()
c,s_=np.cos(.3),np.sin(.3);Bw=B@np.array([[c,s_,0],[-s_,c,0],[0,0,1]])+[HX,HY,float(ter(HX,HY))-.1];pk=rs.rand(len(Bw))
for sel,mt in((pk<.86,BU),(pk>=.86,BR)):obj(mesh('bulbs',*join([(sv*.034+p,sf_) for p in Bw[sel]]),mt))
print('bulbs',len(Bw))
for p in Bw[::max(1,len(Bw)//14)]:lamp('POINT',14,(1.,.5,.18),loc=p+np.array([0,-.3,.0]),size=.2)
TS=[tree(h,k)[0] for h,k in((9,21),(12,22),(7,23))]
def keep(x,y):
    if abs(x-HX)<3.6 and abs(y-HY)<4:return False
    if abs(x)<4.6+.12*y and y<34:return False
    for hx,hy,_,_ in HS:
        if abs(x-hx)<6.5 and -14<y-hy<6:return False
    return y>11
HS=[(4.6,31,-.35,1.),(-13.5,42,.45,1.1),(14.5,47,-.5,1.05),(-1.5,62,.1,1.1),(26,60,-.7,1.),(-27,58,.7,1.)]
n=0
while n<520:
    y=11+260*rs.rand()**(1.2 if n<130 else .7);x=rs.uniform(-1,1)*(10+y*.95)
    if not keep(x,y):continue
    place(TS[rs.randint(3)],x,y,rs.uniform(.65,1.25));n+=1
for x,y,k,sc in((-8.2,13.5,1,.72),(8.6,15,1,.8),(-12.5,20,0,1.1),(12.6,24,1,1.)):place(TS[k],x,y,sc)
# cabins
def box(a,b):
    a,b=np.array(a),np.array(b);v=np.array([[(a,b)[i>>k&1][k] for k in range(3)] for i in range(8)]);return v,np.array([[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]])
def cabin(x,y,r,sc):
    z=float(ter(x,y))-.1;W_,D_,Hh=3.2,2.6,2.5;P=[];
    P.append(box((-W_,-D_,-.6),(W_,D_,Hh)));rf=2.2
    g=np.array([[-W_,-D_,Hh],[-W_,D_,Hh],[-W_,0,Hh+rf],[W_,-D_,Hh],[W_,D_,Hh],[W_,0,Hh+rf]]);loc=(x,y,z);rot=(0,0,r)
    obj(mesh('b',*join(P),WD,False),None,loc,rot,sc);obj(mesh('gb',g,[[0,1,2],[3,5,4]],WD,False),None,loc,rot,sc)
    # snow roof: thick rounded slabs
    n,m=40,24;u=np.linspace(-W_-.5,W_+.5,n);v=np.linspace(-1,1,m);U,Vv=np.meshgrid(u,v,indexing='ij');yy=Vv*(D_+.6);e=np.minimum(1-np.abs(Vv),(1-np.abs(U)/(W_+.5))*W_/D_)*3.;th=.48*np.sqrt(np.clip(1-(1-np.clip(e,0,1))**2,0,1))
    zt=Hh+rf*(1-np.sqrt(yy**2+.05)/D_)+.10+th+.04*np.sin(U*2.1+x)*np.sin(yy*2.7);zb=Hh+rf*(1-np.abs(yy)/D_)+.02
    i=np.arange(n-1)[:,None]*m+np.arange(m-1)[None];q=np.stack([i,i+m,i+m+1,i+1],-1).reshape(-1,4)
    obj(mesh('r',np.stack([U,yy,zt],-1).reshape(-1,3),q,SP),None,loc,rot,sc);obj(mesh('rb',np.stack([U,yy,zb],-1).reshape(-1,3),q[:,::-1].copy(),WD),None,loc,rot,sc)
    L=[];G=[]
    for wx in(-1.9,.1,2.0):
        if abs(wx-.1)<.05:L.append(box((wx-.42,-D_-.04,0),(wx+.42,-D_-.0,1.95)));continue
        L.append(box((wx-.62,-D_-.07,.75),(wx+.62,-D_-.01,1.95)));G.append(box((wx-.52,-D_-.09,.85),(wx-.03,-D_-.075,1.85)));G.append(box((wx+.03,-D_-.09,.85),(wx+.52,-D_-.075,1.85)))
    for sd in(-1,1):
        x1=sd*(W_+.09);G.append(box((min(x1,x1-sd*.01),-.5,.85),(max(x1,x1-sd*.01),.5,1.85)))
    G.append(box((-W_-.03,-.3,Hh+.35),(-W_-.02,.3,Hh+.95)))
    obj(mesh('f',*join(L),TK,False),None,loc,rot,sc);obj(mesh('w',*join(G),WN,False),None,loc,rot,sc)
    obj(mesh('ch',*box((1.2,.5,Hh+.8),(1.8,1.1,Hh+rf+.9)),TK,False),None,loc,rot,sc);obj(mesh('chs',*box((1.12,.42,Hh+rf+.9),(1.88,1.18,Hh+rf+1.12)),SP,False),None,loc,rot,sc)
    f=np.array([np.sin(r),-np.cos(r)]);lamp('POINT',55,(1.,.5,.18),loc=(x+f[0]*3.6*sc,y+f[1]*3.6*sc,z+1.3),size=.3)
for h in HS:cabin(*h)
# lamp posts along path
for x,y in((2.9,12.5),(-2.3,18.),(3.4,23.)):
    z=float(ter(x,y));obj(mesh('lp',*tube([[x,y,z-.3],[x,y,z+1.2],[x,y,z+2.3]],.045,8),TK));obj(mesh('ll',sv*[.13,.13,.17]+[x,y,z+2.42],sf_,emit('lamp',(1.,.55,.2),45.)));obj(mesh('lc',sv*[.24,.24,.12]+[x,y,z+2.68],sf_,SP));lamp('POINT',70,(1.,.55,.22),loc=(x,y-.0,z+2.15),size=.14)
# dusk sky gradient
w=bpy.data.worlds.new('w');s.world=w
try:w.use_nodes=True
except:pass
t=w.node_tree;bg=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground');tc=t.nodes.new('ShaderNodeTexCoord');sx=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sx.inputs[0]);r=t.nodes.new('ShaderNodeValToRGB');t.links.new(sx.outputs[2],r.inputs[0]);e=r.color_ramp.elements
while len(e)<5:e.new(.5)
for q,(p,c) in zip(e,[(0.,(.95,.50,.42)),(.10,(.62,.42,.55)),(.24,(.22,.29,.58)),(.5,(.055,.11,.32)),(1.,(.018,.04,.15))]):q.position=p;q.color=(*c,1)
t.links.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.62
lamp('SUN',.6,(.55,.68,1.),size=.4,dir=(.5,.6,-.6))
o=s.camera;o.location=(0,0,2.1);o.rotation_euler=(math.pi/2+.075,0,0);o.data.clip_start=.1;o.data.clip_end=3000
if MODE=='wide':
    s.render.resolution_x=1400;s.render.resolution_y=1400;o.data.lens=12/math.tan(math.radians(57))
s.render.filepath=os.path.abspath(f'keys/V_{MODE}{os.environ.get("PCT","100")}.exr');T0=time.time();bpy.ops.render.render(write_still=True);print('done',time.time()-T0)
