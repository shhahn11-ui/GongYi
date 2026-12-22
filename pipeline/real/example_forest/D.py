# leaf interior -> cell -> nucleus pore.  1 unit = 1 um
from bl import *
rs=np.random.RandomState(3);s=reset(int(os.environ.get('SPP','20')));s.cycles.transparent_max_bounces=24;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
s.cycles.use_fast_gi=True;s.cycles.fast_gi_method='REPLACE';s.cycles.ao_bounces_render=1
s.view_layers[0].pass_alpha_threshold=.35
def ico(sub,f=None):
    import bmesh
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1);v=np.array([x.co[:] for x in b.verts]);fc=np.array([[q.index for q in x.verts] for x in b.faces]);b.free();return v,fc
from scipy.ndimage import map_coordinates
G=[rs.rand(24,24,24) for _ in range(3)]
def n3(p,sc,o=3,g=0):
    r=0;a=.5
    for i in range(o):r=r+a*(map_coordinates(G[g],(p*sc*2**i+i*5.3).T,order=3,mode='grid-wrap')-.5);a*=.5
    return r*2
def film(name,col,dens,rim,rough=.18,tex=None):
    M=N(name);lw=M.n('ShaderNodeLayerWeight',Blend=.35).outputs['Facing'];co=M.coord()
    nz=M.noise(tex or 1.2,4,co);b=M.bump(nz,.35,.35)
    p=M.n('ShaderNodeBsdfPrincipled',Base_Color=(*col,1),Roughness=rough,Normal=b);p.inputs['Subsurface Weight'].default_value=0
    t=M.n('ShaderNodeBsdfTransparent',Color=(*[1-(1-c)*.25 for c in col],1));em=M.n('ShaderNodeEmission',Color=(*col,1),Strength=rim)
    f=M.math('ADD',M.math('MULTIPLY',M.math('POWER',lw,2.6),.9),dens)
    if os.environ.get('DZ'):return M.surf(M.mixs(1. if name in('er','ves') else M.math('GREATER_THAN',f,.33),M.n('ShaderNodeBsdfTransparent').outputs[0],M.n('ShaderNodeEmission').outputs[0]))
    return M.surf(M.mixs(f,t.outputs[0],M.add(p.outputs[0],em.outputs[0])))
def solid(name,c1,c2,sc,rough=.35,em=.0,bs=.6,bd=.1,sss=.0):
    M=N(name);co=M.coord();nz=M.noise(sc,5,co);r=M.n('ShaderNodeObjectInfo').outputs['Random'];c=M.mix(nz,c1,c2);c=M.mix(M.math('MULTIPLY',r,.35),c,(c1[0]*.4,c1[1]*.45,c1[2]*.4))
    p=M.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=rough,Normal=M.bump(nz,bs,bd))
    lw=M.n('ShaderNodeLayerWeight',Blend=.4).outputs['Facing'];e=M.n('ShaderNodeEmission',Color=c,Strength=M.math('MULTIPLY',M.math('POWER',lw,2.),em))
    return M.surf(M.add(p.outputs[0],e.outputs[0]))
WALL=film('wall',(.50,.80,.34),.045,.22,.25,.5);WALL2=film('wall2',(.55,.85,.42),.02,.10,.2,.25)
# chloroplast with grana dots (visible stacks through envelope)
M=N('chl');co=M.coord();v=M.n('ShaderNodeTexVoronoi',Vector=co,Scale=2.7).outputs[0];g=M.ramp(v,[(.16,(.010,.085,.012)),(.36,(.055,.33,.022)),(.7,(.13,.50,.035))])
nz=M.noise(3,4,co);lw=M.n('ShaderNodeLayerWeight',Blend=.35).outputs['Facing']
p=M.n('ShaderNodeBsdfPrincipled',Base_Color=g,Roughness=.24,Normal=M.bump(M.math('ADD',M.math('MULTIPLY',v,-1.),M.math('MULTIPLY',nz,.4)),.55,.12))
CH=M.surf(M.add(p.outputs[0],M.n('ShaderNodeEmission',Color=M.mix(lw,(.03,.2,.01),(.35,.9,.12)),Strength=M.math('ADD',M.math('MULTIPLY',M.math('POWER',lw,2.),.75),.12)).outputs[0]))
MT=solid('mito',(.75,.20,.05),(.95,.42,.12),2.5,.3,.5);GO=solid('golgi',(.75,.35,.55),(.9,.55,.6),2,.35,.4)
ER=film('er',(.40,.62,.95),.30,.18,.35,1.5);VES=film('ves',(.95,.80,.45),.25,.35,.15)
RB=solid('ribo',(.85,.7,.45),(.95,.85,.6),6,.5,.2)
# nucleus: solid double membrane, violet, with pores
M=N('nuc');co=M.coord();a=M.noise(.9,5,co);b=M.noise(9,5,co);lw=M.n('ShaderNodeLayerWeight',Blend=.35).outputs['Facing']
c=M.mix(a,(.16,.10,.46),(.55,.30,.72));p=M.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=.38,Normal=M.bump(M.math('ADD',a,M.math('MULTIPLY',b,.25)),.6,.12))
NU=M.surf(M.add(p.outputs[0],M.n('ShaderNodeEmission',Color=(.55,.40,1.,1),Strength=M.math('ADD',M.math('MULTIPLY',M.math('POWER',lw,2.),.8),.06)).outputs[0]))
PR=solid('pore',(.85,.55,.75),(1.,.75,.8),14,.35,.35,.5,.01);DK=N('dk');DK=DK.surf(DK.n('ShaderNodeEmission',Color=(.10,.03,.22,1),Strength=.5).outputs[0])
v5,f5=ico(5);v3,f3=ico(3);v4,f4=ico(4);v2,f2=ico(2)
def blob(c,r,mat,seed,amp=.16,sub=5,sc=.28):
    v,f=(v5,f5) if sub==5 else (v3,f3);k=1+amp*2.2*n3(v+seed*3.1,sc*4,2,seed%3);return obj(mesh('b',v*k[:,None],f,mat),loc=c,sc=r),k
chm=[]
for q in range(4):
    k=1+.10*n3(v3+q*7,1.5,2);w=v3*k[:,None]*[1.,1.,.42];w[:,2]+=.10*(w[:,0]**2);chm.append(mesh('chl',w*2.5,f3,CH))
def cell(c,r,seed,nch,mat=WALL,skip=None,sub=5):
    c=np.array(c,float);r=np.array(r,float);k=1+.16*2.2*n3(v5+seed*3.1,1.12,2,seed%3);obj(mesh('w',v5*k[:,None],f5,mat),loc=c,sc=r)
    pts=[];t=0
    while len(pts)<nch and t<nch*60:
        t+=1;i=rs.randint(len(v5));p=c+v5[i]*k[i]*r*.86
        if any(np.linalg.norm(p-q)<4.2 for q in pts):continue
        if skip and skip(p):continue
        pts.append(p);n=v5[i]/r;n/=np.linalg.norm(n);e=Vector(n).to_track_quat('Z','Y').to_euler();o=obj(chm[rs.randint(4)],loc=p,rot=e,sc=rs.uniform(.8,1.1));o.rotation_euler.rotate_axis('Z',rs.uniform(0,6))
    return k
# hero cell: centre (3,2,-1) radii; nucleus front at origin, centre y=+3.4
NR=3.5
front=lambda p:(p[1]<3 and np.hypot(p[0],p[2])<3.0+max(0,-p[1])*.13)
cell((2,3,-1),(15,17,24),1,95,skip=front)
others=[((-27,14,20),(15,15,17),2,45),((30,16,16),(14,16,18),3,45),((-24,10,-26),(14,14,17),4,42),((30,12,-27),(15,15,16),5,42),((2,44,6),(20,16,24),6,50),((-34,44,-4),(17,16,20),7,34),((36,48,-6),(17,16,20),8,34),((4,46,48),(20,18,18),9,30),((0,48,-46),(20,18,18),10,30),
 ((-30,-24,2),(13,13,17),11,38),((31,-30,-4),(13,14,18),12,38),((-24,-52,40),(14,14,14),13,30),((27,-58,38),(13,13,15),14,30),((-27,-62,-36),(14,14,15),15,30),((24,-64,-42),(13,14,15),16,30),((6,20,62),(20,16,16),17,25),((-6,24,-64),(20,16,16),18,25)]
for c,r,sd,n in others:cell(c,r,sd,n)
# vacuole
blob((5,8.5,-9),(8.5,7,9.5),WALL2,21,.10)
# nucleus with pores as displaced dense patch
kN=1+.05*n3(v5,1.4,2);
def nr(d):return NR*(1+.05*n3(np.atleast_2d(d),1.4,2))
import bmesh
v7,f7=ico(7);cN=np.array([0,NR,0]);
# choose pores
P=[np.array([0,-1.,0])];t=0
while t<60000 and len(P)<620:
    t+=1;d=rs.normal(0,1,3);d/=np.linalg.norm(d)
    if d[1]>.35:continue
    if min(np.sum((np.array(P)-d)**2,1))<(.19/NR*1.35)**2:continue
    P.append(d)
P=np.array(P)
base=nr(P[0])[0];cN=np.array([0,base,0])
# front dense patch around origin pore
def surf(d):
    r=nr(d)[:,None]*d
    from scipy.spatial import cKDTree
    ds,_=cKDTree(P).query(d);x=ds*NR
    return r*(1+(.018*np.exp(-((x-.066)/.022)**2)-.10*(1/(1+np.exp((x-.036)/.004))))[:,None]/NR*1.0), x
vv,x=surf(v7);f7=f7[~((v7[f7]@P[0]).min(1)>math.cos(.8/NR))];obj(mesh('nuc',vv,f7,NU),loc=cN)
gr=np.concatenate([np.linspace(0,.16,120),np.geomspace(.16,1.0,90)[1:]]);g=np.concatenate([-gr[:0:-1],gr]);X,Y=np.meshgrid(g,g);d=np.stack([X/NR,-np.ones_like(X),Y/NR],-1).reshape(-1,3);d/=np.linalg.norm(d,axis=1,keepdims=True)
vv,x=surf(d);vv*=1.0015;n=len(g);I=np.arange(n*n).reshape(n,n);F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);obj(mesh('nucp',vv,F,NU),loc=cN)
# pore complexes: 8 subunits + dark floor
V=[]
for i in range(8):
    a=i*math.pi/4
    for rr,zz,sz in ((.047,.012,.0175),(.040,-.012,.014),(.060,.004,.012)):
        V.append((v4*(1+.42*n3(v4*1.0+i*1.7+rr*90,1.5,4))[:,None]*sz+[rr*math.cos(a),rr*math.sin(a),zz],f4))
pm=mesh('pore',*join(V),PR)
for d in P:
    o=obj(pm,loc=cN+d*nr(d)[0]);o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
    q=o.copy();
dk=mesh('dk',v4*[.036,.036,.004]-[0,0,.05],f4,DK)
for d in P[:1]:
    obj(dk,loc=cN+d*nr(d)[0],rot=Vector(d).to_track_quat('Z','Y').to_euler())
# ER sheets around nucleus
for i in range(9):
    u=np.linspace(0,1,70);w=np.linspace(0,1,16);U_,W_=np.meshgrid(u,w);a0=rs.uniform(0,6.28);R0=4.5+.42*(i%5)+rs.uniform(-.1,.1);th=a0+U_*rs.uniform(1.2,2.2);ph=(W_-.5)*rs.uniform(.35,.8)+rs.uniform(-.3,.3)
    rr=R0+.22*np.sin(th*7+i)+.15*np.sin(ph*11+i*2)
    p=np.stack([rr*np.cos(th)*np.cos(ph),.9+rr*np.sin(ph)*.85+1.6,rr*np.sin(th)*np.cos(ph)],-1).reshape(-1,3);I=np.arange(p.shape[0]).reshape(U_.shape);F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
    o=obj(mesh('er',p,F,ER),loc=(0,base*.4,0));md=o.modifiers.new('s','SOLIDIFY');md.thickness=.10
    ii=rs.choice(len(p),160);V=[(v2*.045+p[j]+rs.normal(0,.05,3),f2) for j in ii];obj(mesh('rb',*join(V),RB),loc=(0,base*.4,0))
# mitochondria
def capsule(L,r,seed):
    P_=np.array([[math.sin(t*1.3+seed)*.25,(t)*L,math.cos(t*1.7+seed)*.2] for t in np.linspace(-.5,.5,18)]);t=np.linspace(-1,1,18);R_=r*np.sqrt(np.clip(1-np.abs(t)**4,0.0004,1));return tube(P_,R_,14)
mm=[mesh('mt',*capsule(2.3,.42,i),MT) for i in range(4)]
for i in range(46):
    d=rs.normal(0,1,3);d/=np.linalg.norm(d);p=np.array([1,3,-1])+d*rs.uniform(5.2,12.5)*[1,1,1.5]
    if p[1]<2.5 and np.hypot(p[0],p[2])<2.6+max(0,-p[1])*.16:continue
    obj(mm[i%4],loc=p,rot=rs.uniform(0,6.3,3),sc=rs.uniform(.7,1.05))
# golgi
for gx_,gz_ in ((-5.6,3.5),(5.2,5.6)):
    for i in range(6):
        w=v3*[1.35-.1*i,.10,.8-.05*i];w[:,1]+=.35*w[:,0]**2*.5;obj(mesh('go',w,f3,GO),loc=(gx_,-1.2+i*.27,gz_),rot=(.3,.2,.5))
# vesicles / free particles
vm=mesh('ves',v3,f3,VES);rm=mesh('rib',v2,f2,RB)
for i in range(240):
    p=rs.normal(0,1,3)*[6,6,9]+[0,-1,0]
    if np.linalg.norm(p-cN)<4.3 or (p[1]<0 and np.hypot(p[0],p[2])<.55+.10*-p[1]):continue
    obj(vm if i%3==0 else rm,loc=p,sc=rs.uniform(.12,.34) if i%3==0 else rs.uniform(.035,.08))
for i in range(260):
    p=np.array([rs.normal(0,1.3),-rs.uniform(.05,2.2),rs.normal(0,1.6)])
    if np.hypot(p[0],p[2])<.10+.16*-p[1] or np.linalg.norm(p-cN)<NR*1.05:continue
    obj(rm,loc=p,sc=rs.uniform(.012,.03))
world((.45,.75,.62),.38)
nt=bpy.context.scene.world.node_tree;bg=[n for n in nt.nodes if n.type=='BACKGROUND'][0];lp=nt.nodes.new('ShaderNodeLightPath');mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA'
A_=[i for i in mx.inputs if i.type=='RGBA'];A_[0].default_value=(.45,.75,.62,1);A_[1].default_value=(.05,.17,.06,1);nt.links.new(lp.outputs[0],mx.inputs[0]);nt.links.new([o for o in mx.outputs if o.type=='RGBA'][0],bg.inputs[0])
lamp('SUN',4.2,(1,.95,.80),size=.3,dir=(.55,.75,-.75));lamp('SUN',2.6,(.55,.95,.75),size=.3,dir=(-.5,-.9,.25)).data.use_shadow=False
lamp('SUN',1.1,(.75,.8,1.),size=.3,dir=(-.6,.6,.5)).data.use_shadow=False
R=1.5;D0=105.
if __name__=='__main__':
    ks=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(0,17)
    for k in ks:
        D=D0*R**-k;
        if os.environ.get('DZ'):
            s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False;s.cycles.samples=1;s.cycles.pixel_filter_type='BOX';s.cycles.filter_width=.01;s.view_layers[0].pass_alpha_threshold=.5
            shoot(s,f'DZ{k:02d}',D,near=.12 if D>20 else .05)
        else:shoot(s,f'D{k:02d}',D,fstop=.010,near=.12 if D>20 else .05)
