from bl import *;from leafmat import heroleaf
random.seed(5);np.random.seed(5);rs=np.random.RandomState(5)
s=reset(int(os.environ.get('SPP','36')))
GZ=-1.75
s.cycles.use_fast_gi=True;s.cycles.fast_gi_method='REPLACE';s.cycles.ao_bounces_render=1;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=1
# --- materials
def leafm(name,cols,tr=.5):
    M=N(name);oi=M.n('ShaderNodeObjectInfo').outputs['Random'];geo=M.n('ShaderNodeNewGeometry').outputs['Random Per Island']
    c=M.ramp(M.math('FRACT',M.math('ADD',oi,geo)),[(i/(len(cols)-1),x) for i,x in enumerate(cols)])
    t=M.n('ShaderNodeBsdfTranslucent',Color=M.mix(1.,c,(1.9,1.75,.75),'MULTIPLY'));d=M.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=.42)
    return M.surf(M.mixs(tr,d.outputs[0],t.outputs[0]))
LG=leafm('lg',[(.035,.10,.012),(.07,.17,.018),(.12,.23,.02),(.05,.13,.015)])
LF=leafm('fern',[(.04,.12,.02),(.08,.2,.025),(.06,.15,.015)])
LD=leafm('dead',[(.034,.014,.006),(.06,.026,.008),(.026,.012,.005),(.05,.03,.008)],.2)
M=N('bark');co=M.coord();mp=M.n('ShaderNodeMapping',Vector=co,Scale=(1,1,.13));v=M.n('ShaderNodeTexVoronoi',{'feature':'DISTANCE_TO_EDGE'},Vector=M.mix(.2,mp.outputs[0],M.n('ShaderNodeTexNoise',Scale=5.,Detail=6.).outputs[1],'ADD'),Scale=34.)
nz=M.noise(9,7,co,.65);h=M.math('ADD',M.math('MULTIPLY',M.math('SMOOTH_MIN',v.outputs[0],.25,.1),2.2),M.math('MULTIPLY',nz,1.1))
c=M.ramp(h,[(.35,(.014,.010,.007)),(.7,(.075,.052,.036)),(1.,(.16,.125,.095))])
sz=M.n('ShaderNodeSeparateXYZ',i0=M.coord());ms=M.n('ShaderNodeMapRange',i0=M.math('ADD',sz.outputs[2],M.math('MULTIPLY',M.noise(2.2,5,co),-4.)),i1=-2.6,i2=-.6,i3=.95,i4=0.).outputs[0]
c=M.mix(ms,c,M.mix(M.noise(40,3,co),(.02,.05,.006),(.09,.15,.012)))
BK=M.surf(M.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=.85,Normal=M.bump(h,.9,.035)))
M=N('twig');TW=M.surf(M.n('ShaderNodeBsdfPrincipled',Base_Color=(.07,.045,.028,1),Roughness=.7,Normal=M.bump(M.noise(300,4,M.coord()),.5,.002)))
M=N('ground');co=M.coord();a=M.noise(1.1,6,co);b=M.noise(28,6,co,.7)
c=M.mix(M.ramp(a,[(.45,(0,0,0)),(.58,(1,1,1))]),M.mix(b,(.02,.011,.006),(.11,.06,.03)),M.mix(b,(.012,.035,.004),(.08,.14,.012)))
GR=M.surf(M.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=.95,Normal=M.bump(b,1.,.08)))
def coll(n):
    c=bpy.data.collections.new(n);return c
def inst(c,loc,rz=0,sc=1,rx=0,ry=0):
    o=bpy.data.objects.new('i',None);o.instance_type='COLLECTION';o.instance_collection=c;o.location=loc;o.rotation_euler=(rx,ry,rz);o.scale=(sc,)*3;s.collection.objects.link(o);return o
# --- leaf blade
def blade(L,Wd,nu=6):
    V=[];F=[]
    for i in range(nu+1):
        u=i/nu;w=Wd*math.sin(math.pi*min(1,u**.75*1.0))*.5+.0004*0;z=-.22*L*u*u
        V+=[(-w,u*L,z+w*.35),(0,u*L,z),(w,u*L,z+w*.35)]
    for i in range(nu):
        a=3*i;F+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    return np.array(V),np.array(F)
def xf(V,R,p,sc=1):return (V*sc)@np.array(R).T+np.array(p)
def eul(x,y,z):return np.array(Matrix.Rotation(z,3,'Z')@Matrix.Rotation(y,3,'Y')@Matrix.Rotation(x,3,'X'))
def twig(seed,L=.75,nl=26):
    r=np.random.RandomState(seed);P=[np.zeros(3)];d=np.array([0,1,.1])
    for i in range(9):
        d=d+r.normal(0,.10,3)+[0,0,-.03];d/=np.linalg.norm(d);P.append(P[-1]+d*L/9)
    P=np.array(P);W_=[tube(P,np.linspace(.006,.0015,10),5)];LV=[]
    bl=blade(1,.52)
    ends=[(P,1)]
    for k in range(5):
        i=2+k;sd=1 if k%2 else -1;q=[P[i]];dd=eul(0,0,sd*.8)@(P[i]-P[i-1]);dd/=np.linalg.norm(dd)
        for j in range(5):dd=dd+r.normal(0,.12,3);dd/=np.linalg.norm(dd);q.append(q[-1]+dd*L*.09)
        q=np.array(q);W_.append(tube(q,np.linspace(.003,.001,6),4));ends.append((q,.8))
    for q,k in ends:
        for i in range(1,len(q)):
            for sd in (-1,1):
                if r.rand()<.1:continue
                t=q[i]-q[i-1];yaw=math.atan2(-t[0],t[1])
                R=eul(r.normal(-.35,.35),r.normal(0,.45),yaw+sd*r.uniform(.6,1.2)*(i<len(q)-1));LV.append((xf(bl[0],R,q[i],r.uniform(.075,.125)*k),bl[1]))
    c=coll('tw%d'%seed);obj(mesh('w',*join(W_),TW),c);obj(mesh('l',*join(LV),LG),c);return c
TWG=[twig(i) for i in range(5)]
def tree(seed,H=17,R0=.24,low=5.5,ntw=120,crown=3.6):
    r=np.random.RandomState(seed);c=coll('tree%d'%seed);z=np.linspace(-.4,H,46);wx=np.cumsum(r.normal(0,.045,46));wy=np.cumsum(r.normal(0,.045,46))
    P=np.stack([wx-wx[2],wy-wy[2],z],1);R=R0*(1-z/H*.86)+R0*1.1*np.exp(-np.maximum(z+.2,0)*2.6)
    V,F=tube(P,R,40);a=np.arctan2(V[:,1],V[:,0]);V[:,:2]*=(1+.09*np.sin(a*5+seed)*np.exp(-np.maximum(V[:,2],0)*1.2))[:,None]
    G=[(V,F)];tips=[]
    nb=26
    for b in range(nb):
        zz=low+(H-low)*(b/nb)**.9;p=np.array([np.interp(zz,z,P[:,0]),np.interp(zz,z,P[:,1]),zz]);an=b*2.4+r.normal(0,.3);Lb=crown*(1-.65*(zz-low)/(H-low))*r.uniform(.75,1.2)
        d=np.array([math.cos(an),math.sin(an),r.uniform(.15,.6)]);q=[p];n=10
        for i in range(n):d=d+r.normal(0,.13,3)+[0,0,.02];d/=np.linalg.norm(d);q.append(q[-1]+d*Lb/n)
        q=np.array(q);rb=R0*.32*(1-.6*(zz-low)/(H-low));G.append(tube(q,np.linspace(rb,rb*.12,n+1),7))
        for i in range(3,n+1):
            dd=q[i]-q[i-1];tips.append((q[i],math.atan2(-dd[0],dd[1])+r.normal(0,.9)))
            if i%2==0:
                e=eul(0,0,r.choice([-1,1])*r.uniform(.6,1.1))@dd;e/=np.linalg.norm(e);w=[q[i]]
                for j in range(5):e=e+r.normal(0,.15,3);e/=np.linalg.norm(e);w.append(w[-1]+e*Lb*.07)
                w=np.array(w);G.append(tube(w,np.linspace(rb*.3,rb*.08,6),5));tips+=[(w[j],math.atan2(-e[0],e[1])+r.normal(0,.8)) for j in (2,3,5)]
    # triangulate sizes equal (quads)
    obj(mesh('trunk',*join(G),BK),c)
    r.shuffle(tips)
    for p,yaw in tips[:ntw]:
        o=bpy.data.objects.new('t',None);o.instance_type='COLLECTION';o.instance_collection=TWG[r.randint(5)];o.location=p;o.rotation_euler=(r.normal(-.1,.35),r.normal(0,.4),yaw);o.scale=(r.uniform(1.2,1.9),)*3;c.objects.link(o)
    return c
TR=[tree(1),tree(2,20,.33,7.),tree(3,14,.17,5.),tree(4,18,.28,5.5)]
SAP=[tree(11,3.2,.022,.9,34,.9),tree(12,2.4,.018,.5,26,.8)]
# fern
def fern(seed):
    r=np.random.RandomState(seed);G=[];bl=blade(1,.24,4)
    for k in range(11):
        an=k*2*math.pi/11+r.normal(0,.2);L=r.uniform(.55,.85);el=r.uniform(.8,1.15);P=[];p=np.zeros(3);n=26
        for i in range(n+1):
            e=el-2.0*(i/n)**1.5;P.append(p.copy());p=p+np.array([math.cos(an)*math.cos(e),math.sin(an)*math.cos(e),math.sin(e)])*L/n
        P=np.array(P);G.append(tube(P,np.linspace(.004,.001,n+1),4))
        for i in range(4,n+1):
            u=(i-4)/(n-4);sz=.17*math.sin(math.pi*(.18+.82*u))**.8*(1-.25*u)+.012
            for sd in (-1,1):G.append((xf(bl[0],eul(-.25,0,an-math.pi/2+sd*1.25),P[i],sz),bl[1]))
    c=coll('fern%d'%seed);obj(mesh('f',*join(G),LF),c);return c
FE=[fern(i) for i in range(3)]
def gz(x,y):return GZ+.16*math.sin(x*.5+1)+.14*math.sin(y*.37+x*.2)+.10*math.sin(x*1.3+y*.9)+.02*max(0,abs(x)-3)
gx=np.linspace(-45,45,260);gy=np.linspace(-20,85,300);X,Y=np.meshgrid(gx,gy);Z=np.vectorize(gz)(X,Y)
I=np.arange(X.size).reshape(X.shape);obj(mesh('ground',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4),GR))
# litter mesh
bl_=blade(1,.55,3);G=[]
for i in range(9000):
    y=rs.uniform(-15,22);x=rs.normal(0,3.2)*(1+max(0,y+13)*.06);G.append((xf(bl_[0],eul(rs.normal(0,.35),rs.normal(0,.35),rs.uniform(0,6.3)),(x,y,gz(x,y)+.015),rs.uniform(.06,.12)),bl_[1]))
obj(mesh('litter',*join(G),LD))
pts=[]
def free(x,y,d):return all((x-a)**2+(y-b)**2>d*d for a,b in pts)
# framing trees
for x,y,k,sc in [(-1.9,-7.5,1,1.),(2.6,-4.6,0,1.),(-3.1,-1.0,3,1.),(1.75,3.4,1,.95),(-1.5,6.5,0,.9),(4.4,2.5,2,1.),(-4.8,3.5,1,1.),(.5,12.5,3,1.)]:
    inst(TR[k],(x,y,gz(x,y)),rs.uniform(0,6),sc);pts.append((x,y))
for i in range(900):
    y=rs.uniform(-14,75);x=rs.uniform(-1,1)*(5+.45*(y+16))
    if (y<9 and abs(x)<2.6) or not free(x,y,3.4):continue
    inst(TR[rs.randint(4)],(x,y,gz(x,y)),rs.uniform(0,6),rs.uniform(.75,1.15));pts.append((x,y))
    if len(pts)>80:break
for i in range(420):
    y=rs.uniform(-13.2,26);x=rs.normal(0,2.8)*(1+max(0,y+13)*.05)
    if y<-1 and abs(x)<.55:continue
    inst(FE[rs.randint(3)],(x,y,gz(x,y)),rs.uniform(0,6),rs.uniform(.55,1.25))
for i in range(26):
    y=rs.uniform(-9,28);x=rs.uniform(-1,1)*(1.6+.4*(y+12))
    if y<5 and abs(x)<2.4:continue
    inst(SAP[rs.randint(2)],(x,y,gz(x,y)),rs.uniform(0,6),rs.uniform(.7,1.2))
# hero leaf + its twig
o,b,dr=heroleaf(.001)
pet=[b+dr*.0+np.array([0,.0005,0]),b+dr*.012+[0,.002,0],b+dr*.028+[.002,.006,-.001],b+np.array([.028,.012,-.034])]
obj(mesh('pet',*tube(pet,[.0010,.0010,.0012,.0016],8),TW))
q=[pet[-1]+np.array(v) for v in [(-.20,.05,.08),(-.09,.02,.035),(0,0,0),(.12,-.0,-.03),(.30,.03,-.075),(.7,.12,-.17),(1.75,.5,-.3)]]
from scipy.interpolate import CubicSpline
cs=CubicSpline(range(7),np.array(q));tt=np.linspace(0,6,70);Q=cs(tt);obj(mesh('hb',*tube(Q,np.interp(tt,[0,2,6],[.0012,.0022,.011]),10),TW))
bl2=blade(1,.55,10)
def side(t,yaw,rx,ry,sz):
    e=obj(o.data);Rm=eul(rx+.5,ry*.5,yaw)@np.array([dr*0+[0,-1,0],[0,0,0],[0,0,0]]) if 0 else None
    d2=np.array([-dr[0],0,-dr[2]]);A=np.stack([np.cross(d2,[0,1,0]),d2,[0,1,0]],1);T=eul(rx,ry,yaw)@A.T;k=sz/.115
    m4=Matrix([[*(T[i]*k),(cs(t)-T@(b*k))[i]] for i in range(3)]+[[0,0,0,1]]);e.matrix_world=m4
for t,yaw,rx,ry,sz in [(0,1.4,-.7,1.0,.09),(.6,.5,.9,.5,.10),(1.2,2.6,-1.1,.8,.085),(2.9,-.5,1.0,.6,.11),(3.3,3.4,-.8,.6,.10),(3.8,.3,.9,.2,.12),(4.2,-2.6,-.9,.5,.11),(4.5,.0,.7,.3,.12),(4.8,3.,-.6,.4,.11),(5.1,-.3,.8,.3,.12)]:side(t,yaw,rx,ry,sz)
for t,y in [(4.4,.2),(4.9,2.8),(5.3,.4),(5.6,-2.7),(5.8,1.)]:
    i=inst(TWG[int(t*10)%5],cs(t),y,.8);
# light
w,bg=world((.55,.75,1.),1.)
nt=w.node_tree;g=nt.nodes.new('ShaderNodeTexGradient');tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,math.pi/2,0);nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],g.inputs[0])
r=nt.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=0;e[0].color=(1.0,.93,.75,1);e[1].position=.6;e[1].color=(.42,.66,1.,1);nt.links.new(g.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=3.2
SUN=(.36,-1,-.62)
lamp('SUN',42,(1,.80,.50),size=.02,dir=SUN)
fl=lamp('SUN',3.2,(1,.88,.62),size=.02,dir=SUN);fl.data.use_shadow=False
fl=lamp('SUN',.9,(.7,.85,1.),size=.02,dir=(-.3,1,-.8));fl.data.use_shadow=False
# guaranteed sun on hero leaf + raking front light (tiny spot area)
sd=Vector(SUN).normalized();lk=lamp('SPOT',0,(1,.86,.62),size=.004,loc=tuple(-sd*.35),dir=SUN);lk.data.spot_size=.55;lk.data.spot_blend=.6
rk=lamp('SPOT',0,(1,.97,.9),size=.01,loc=(-.30,-.13,.24),dir=(.30,.13,-.24));rk.data.spot_size=.5
XD=[12.3,11.2,10.2,9.3,7.6,6.8,6.0,4.7,4.1,2.6];R=1.6;D0=13.5
def Dk(k):return D0*R**-k
if __name__=='__main__':
    ks=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(0,13)
    for k in ks:
        D=Dk(k) if k<50 else XD[k-50];a=min(1,max(0,(1.6-D)/1.2));lk.data.energy=6*a;rk.data.energy=2.2*a
        shoot(s,f'A{k:02d}',D,fstop=.0018 if D>1 else .007,focus=max(D,0) if D<5 else D)
