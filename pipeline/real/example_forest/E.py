# chromatin -> DNA -> atom. 1 unit = 1 nm ; target atom at origin
from bl import *
from scipy.spatial import cKDTree
rs=np.random.RandomState(8);s=reset(int(os.environ.get('SPP','14')));s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.transparent_max_bounces=6
s.cycles.use_fast_gi=True;s.cycles.fast_gi_method='REPLACE';s.cycles.ao_bounces_render=1
import bmesh
def ico(sub):
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1);v=np.array([x.co[:] for x in b.verts]);f=np.array([[q.index for q in x.verts] for x in b.faces]);b.free();return v,f
from scipy.ndimage import map_coordinates
G=rs.rand(24,24,24)
def n3(p,sc,o=3):
    r=0;a=.5
    for i in range(o):r=r+a*(map_coordinates(G,(p*sc*2**i+i*5.3).T,order=3,mode='grid-wrap')-.5);a*=.5
    return r*2
# ---- B-DNA atoms (angstrom)
base={'A':[('N',-1.291,4.498),('C',.024,4.897),('N',.877,3.902),('C',.071,2.771),('C',.369,1.398),('N',1.611,.909),('N',-.668,.532),('C',-1.912,1.023),('N',-2.320,2.290),('C',-1.267,3.124)],
'T':[('N',-1.284,4.5),('C',-1.462,3.135),('O',-2.562,2.608),('N',-.298,2.407),('C',.994,2.897),('O',1.944,2.119),('C',1.106,4.338),('C',2.466,4.961),('C',-.024,5.057)],
'G':[('N',-1.289,4.551),('C',.023,4.962),('N',.870,3.969),('C',.071,2.833),('C',.424,1.460),('O',1.554,.955),('N',-.7,.641),('C',-1.999,1.087),('N',-2.949,.139),('N',-2.342,2.364),('C',-1.265,3.177)],
'C':[('N',-1.285,4.542),('C',-1.472,3.158),('O',-2.628,2.709),('N',-.391,2.344),('C',.837,2.868),('N',1.875,2.027),('C',1.056,4.275),('C',-.023,5.068)]}
bb=[('P', 0.454, 9.212, -1.857), ('O', -0.372, 10.444, -1.853), ('O', 1.585, 9.128, -0.907), ('O', -0.522, 7.968, -1.603), ('C', -1.669, 7.842, -2.446), ('C', -2.859, 7.292, -1.704), ('O', -2.624, 5.853, -1.492), ('C', -3.088, 7.714, -0.254), ('O', -4.481, 7.831, 0.036), ('C', -2.393, 6.681, 0.622), ('C', -2.478, 5.365, -0.151)]
comp=dict(A='T',T='A',G='C',C='G');seq='GCATTACGGATCCATGCTAAGCTGACTTCGAGCATGCAATCGG'
nb=len(seq);AT=[]
def strand(l):
    L=[(e,x,y,0.) for e,x,y in base[l]]
    for e,x,y,z in bb:L.append((e,x,y,z))
    return L
for i,l in enumerate(seq):
    t=math.radians(36*(i-nb//2));z0=3.38*(i-nb//2);c,sn=math.cos(t),math.sin(t)
    for k,(LL,sg) in enumerate(((strand(l),1),(strand(comp[l]),-1))):
        for q,(e,x,y,z) in enumerate(LL):
            y*=sg;z*=sg;AT.append((e,c*x-sn*y,sn*x+c*y,z0+z,i,k,q-len(LL)))
P=np.array([a[1:4] for a in AT])/10;EL=np.array([a[0] for a in AT]);d=cKDTree(P*10).query(P*10,k=2)[0][:,1];print('nn dist A',np.percentile(d,[0,5,50,95,100]))
# rotate: axis vertical tilted; choose C5' atom (index -7) nearest facing camera
TI=Matrix.Rotation(.42,3,'Y')@Matrix.Rotation(-.12,3,'X')
best=None
for rot in np.linspace(0,2*np.pi,72,endpoint=False):
    M3=np.array(TI@Matrix.Rotation(rot,3,'Z'));Q=P@M3.T
    for j,a in enumerate(AT):
        if a[0]=='C' and a[6] in(-7,) and abs(a[4]-nb//2)<=2:
            rad=np.hypot(*(Q[:,[0,2]]-Q[j,[0,2]]).T);front=(Q[:,1]<Q[j,1]-.02)&(rad<.30);sc=front.sum()*10+abs(P[j,0]*0)+abs(Q[j,0])*2-Q[j,1]*-1.0
            if best is None or sc<best[0]:best=(sc,rot,j)
print(best,AT[best[2]]);M3=np.array(TI@Matrix.Rotation(best[1],3,'Z'));Q=P@M3.T;T0=Q[best[2]].copy();Q-=T0
ax=M3@np.array([0,0,1.]);cen=-T0
col=dict(C=(.055,.064,.072),N=(.02,.10,.62),O=(.62,.025,.018),P=(.90,.28,.02));rad=dict(C=.155,N=.148,O=.142,P=.175)
v5,f5=ico(5);v3,f3=ico(3);v2,f2=ico(2);v4,f4=ico(4)
def amat(e):
    M=N('at'+e);co=M.coord();b=M.bump(M.noise(3.,4,co),.12,.05);c=col[e]
    p=M.n('ShaderNodeBsdfPrincipled',Base_Color=(*c,1),Roughness=.30,Normal=b);p.inputs['Coat Weight'].default_value=.5;p.inputs['Coat Roughness'].default_value=.12
    lw=M.n('ShaderNodeLayerWeight',Blend=.3).outputs['Facing'];gl=tuple(min(1,x*1.4+.10) for x in c)
    return M.surf(M.add(p.outputs[0],M.n('ShaderNodeEmission',Color=(*gl,1),Strength=M.math('MULTIPLY',M.math('POWER',lw,2.5),.7)).outputs[0]))
am={e:mesh('at'+e,v5,f5,amat(e)) for e in col}
for j in range(len(Q)):obj(am[EL[j]],loc=Q[j],sc=rad[EL[j]])
# ---- tube DNA for the rest
def dmat(name,c1,c2,em):
    M=N(name);co=M.coord();a=M.noise(1.2,4,co);p=M.n('ShaderNodeBsdfPrincipled',Base_Color=M.mix(a,c1,c2),Roughness=.36,Normal=M.bump(a,.5,.2))
    lw=M.n('ShaderNodeLayerWeight',Blend=.35).outputs['Facing'];return M.surf(M.add(p.outputs[0],M.n('ShaderNodeEmission',Color=(*c2,1),Strength=M.math('MULTIPLY',M.math('POWER',lw,2.2),em)).outputs[0]))
SA=dmat('sa',(.55,.13,.03),(1.,.42,.10),.6);SB=dmat('sb',(.05,.16,.55),(.18,.45,1.),.5);HI=dmat('hi',(.20,.09,.40),(.55,.30,.75),.45);BP=dmat('bp',(.35,.38,.42),(.6,.65,.7),.3)
def frames(C):
    T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);u=np.cross(T[0],[.3,.9,.2]);u/=np.linalg.norm(u);U=[]
    for i in range(len(C)):u=u-T[i]*(u@T[i]);u/=np.linalg.norm(u);U.append(u)
    U=np.array(U);return T,U,np.cross(T,U)
def resample(C,st):
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];n=int(l[-1]/st)+2;x=np.linspace(0,l[-1],n);return np.stack([np.interp(x,l,C[:,k]) for k in range(3)],1),x
def dna(C,st=.36,n=6,rungs=True,ph=0):
    C,l=resample(np.asarray(C,float),st);T,U,W_=frames(C);a=l/3.38*2*np.pi+ph
    o=[C+.92*(np.cos(a+q)[:,None]*U+np.sin(a+q)[:,None]*W_) for q in (0,2.3)]
    A=[tube(o[0],.30,n),tube(o[1],.30,n)];R_=[]
    if rungs:
        rr=np.arange(0,l[-1],.34)
        for x in rr:
            i=min(int(x/l[-1]*(len(C)-1)),len(C)-1);R_.append(tube([o[0][i],o[1][i]],.13,4))
    return A,R_
# nucleosome : histone core + 1.65 turns
t=np.linspace(-1.65*np.pi,1.65*np.pi,130);NC=np.stack([4.3*np.cos(t),4.3*np.sin(t),t/(1.65*np.pi)*1.55],1)
cN=bpy.data.collections.new('nuc');A,R_=dna(NC,.45,6)
v=v4*(1+.55*n3(v4+3,1.6,3))[:,None]*[3.25,3.25,2.5];obj(mesh('h',v,f4,HI),cN);obj(mesh('sa',*join([A[0]]),SA),cN);obj(mesh('sb',*join([A[1]]),SA),cN);obj(mesh('rg',*join(R_),BP),cN)
IN=NC[0];OUT=NC[-1]
def ninst(p,R3):
    o=bpy.data.objects.new('i',None);o.instance_type='COLLECTION';o.instance_collection=cN;o.matrix_world=Matrix([[*R3[i],p[i]] for i in range(3)]+[[0,0,0,1]]);s.collection.objects.link(o)
def rrot():
    q=rs.normal(0,1,(3,3));q,_=np.linalg.qr(q);q[:,0]*=np.sign(np.linalg.det(q));return q
def dist_axis(p):
    w=p-cen;return np.linalg.norm(w-ax*(w@ax))
def bez(a,ta,b,tb,n=24):
    u=np.linspace(0,1,n)[:,None];return (1-u)**3*a+3*(1-u)**2*u*(a+ta)+3*(1-u)*u*u*(b+tb)+u**3*b
LA=[];LR=[]
def link(a,ta,b,tb,ph=0):A,R_=dna(bez(a,ta,b,tb),.5,5,True,ph);LA.extend(A);LR.extend(R_)
used=[]
def ok(p,g=10.5):
    if p[1]<14 and np.hypot(p[0],p[2])<3.6+max(0,-p[1])*.17+5.5:return False
    return all(np.linalg.norm(p-q)>g for q in used)
# hero strand continues into nucleosomes each end
HL=.338*nb/2
for sg in(1,-1):
    a=cen+ax*sg*(HL-.1);c=a+ax*sg*13+np.array([sg*3.,7.,0]);R3=rrot();ninst(c,R3);used.append(c);ent=c+R3@IN;link(a,ax*sg*5,ent,(R3@np.array([-IN[1],IN[0],0]))*-.0+(ent-c)*1.1)
# fibres: random walks through volume
nf=0
for w in range(400):
    p=np.array([rs.normal(0,45),rs.uniform(-130,120),rs.normal(0,75)]);prev=None;dr=rs.normal(0,1,3);dr/=np.linalg.norm(dr);c=0
    for k in range(26):
        if ok(p):
            used.append(p.copy());R3=rrot();ninst(p,R3);nf+=1
            e=p+R3@IN;x=p+R3@OUT
            if prev is not None and np.linalg.norm(prev[0]-e)<22 and min(np.hypot(prev[0][0],prev[0][2]),np.hypot(e[0],e[2]))>6:link(prev[0],prev[1],e,(e-p)*.9)
            prev=(x,(x-p)*.9);c=0
        else:prev=None
        dr=dr+rs.normal(0,.55,3);dr/=np.linalg.norm(dr);p=p+dr*11.5
    if nf>1000:break
print('nucleosomes',nf)
obj(mesh('LA',*join(LA),SA));obj(mesh('LR',*join(LR),BP))
# free proteins
pm=[mesh('pr',v4*(1+.55*n3(v4+i*3,.95,4))[:,None],f4,m) for i,m in enumerate((HI,SB,BP))]
for i in range(500):
    p=np.array([rs.normal(0,30),rs.uniform(-60,60),rs.normal(0,45)])
    if p[1]<6 and np.hypot(p[0],p[2])<2+max(0,-p[1])*.16:continue
    if dist_axis(p)<2.6:continue
    obj(pm[i%3],loc=p,sc=rs.uniform(.5,1.7),rot=rs.uniform(0,6,3))
w,bg=world((.35,.42,.75),.55);nt=w.node_tree;lp=nt.nodes.new('ShaderNodeLightPath');mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';A_=[i for i in mx.inputs if i.type=='RGBA'];A_[0].default_value=(.40,.46,.75,1);A_[1].default_value=(.045,.02,.13,1);nt.links.new(lp.outputs[0],mx.inputs[0]);nt.links.new([o for o in mx.outputs if o.type=='RGBA'][0],bg.inputs[0])
lamp('SUN',4.6,(1,.93,.82),size=.12,dir=(.6,.7,-.75));lamp('SUN',1.7,(.45,.6,1.),size=.3,dir=(-.8,-.35,.35)).data.use_shadow=False
R=1.5;D0=230.
if __name__=='__main__':
    ks=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(0,17)
    for k in ks:
        D=D0*R**-k;shoot(s,f'E{k:02d}',D,fstop=.010,near=.1)
