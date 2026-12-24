# meadow around the shaft, seen from above; hole radius 1 at origin; camera looks along -Z (rotated: bl camera looks +Y so world s=-> +Y)
from bl import *
rs=np.random.RandomState(4);s=reset(int(os.environ.get('SPP','24')));s.render.film_transparent=True
s.cycles.use_fast_gi=True;s.cycles.fast_gi_method='REPLACE';s.cycles.ao_bounces_render=1;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1
def lm(name,cols,tr=.45):
    M=N(name);oi=M.n('ShaderNodeObjectInfo').outputs['Random'];geo=M.n('ShaderNodeNewGeometry').outputs['Random Per Island'];c=M.ramp(M.math('FRACT',M.math('ADD',oi,geo)),[(i/(len(cols)-1),x) for i,x in enumerate(cols)])
    t=M.n('ShaderNodeBsdfTranslucent',Color=M.mix(1.,c,(1.7,1.7,.7),'MULTIPLY'));d=M.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=.5);return M.surf(M.mixs(tr,d.outputs[0],t.outputs[0]))
G1=lm('g',[(.045,.115,.012),(.085,.19,.02),(.13,.24,.03),(.06,.15,.015),(.24,.24,.07)]);CL=lm('c',[(.03,.12,.02),(.05,.17,.03)]);WH=lm('w',[(.80,.80,.78),(.9,.9,.88)],.3);YL=lm('y',[(.85,.50,.02),(.95,.62,.04)],.2);PK=lm('p',[(.50,.16,.55),(.62,.25,.60)],.35)
# local frame: up = z, later rotate so up -> -Y
def blade(r,L):
    n=5;a=r.uniform(0,6.283);b=r.uniform(.25,1.15);w=r.uniform(.006,.011);u=np.linspace(0,1,n+1);x=L*b*u**2*.75;z=L*(u-.28*b*u**2);W_=w*(1-u**1.6)+.0004;d=np.array([np.cos(a),np.sin(a)]);q=np.array([-d[1],d[0]])
    V=[];o=r.uniform(-.055,.055,2)
    for i in range(n+1):
        for sd in (-1,1):V.append([*(o+d*x[i]+q*W_[i]*sd),z[i]])
    F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)];return np.array(V),np.array(F)
def coll(n):return bpy.data.collections.new(n)
T=[]
for k in range(7):
    r=np.random.RandomState(k);c=coll(f't{k}');obj(mesh('t',*join([blade(r,r.uniform(.10,.24)) for _ in range(46)]),G1),c);T.append(c)
def disc(r0,n=10,z=0):
    a=np.linspace(0,2*np.pi,n,endpoint=False);return np.array([[0,0,z+r0*.12]]+[[r0*np.cos(q),r0*np.sin(q),z] for q in a]),np.array([(0,1+i,1+(i+1)%n,1+(i+1)%n) for i in range(n)])
def petals(n,L,w,z,up=.15):
    G=[]
    for k in range(n):
        a=k/n*2*np.pi;d=np.array([np.cos(a),np.sin(a),0]);q=np.array([-d[1],d[0],0]);e=np.array([0,0,1.]);P=[d*.2*L-q*w*.3,d*.2*L+q*w*.3,d*.7*L+q*w+e*up*L,d*L+q*w*.4+e*up*L*.8,d*L-q*w*.4+e*up*L*.8,d*.7*L-q*w+e*up*L];G.append((np.array(P)+[0,0,z],np.array([(0,1,2,5),(5,2,3,4)])))
    return join(G)
FL=[]
for nm_,np_,L,w,m,cR in (('daisy',15,.050,.0062,WH,.016),('butter',5,.030,.014,YL,.008),('clover',22,.022,.004,PK,.010)):
    c=coll(nm_);z=.21;obj(mesh('p',*petals(np_,L,w,z,.12 if nm_!='butter' else .5),m),c);
    if nm_=='clover':obj(mesh('p2',*petals(16,L*.7,.004,z+.008,.8),m),c)
    obj(mesh('d',*disc(cR,10,z+.002),YL),c);obj(mesh('s',*tube([[0,0,0],[.004,0,.1],[0,0,z]],.0028,5),G1),c);FL.append(c)
c=coll('clv');G=[];r=np.random.RandomState(9)
for k in range(8):
    o=r.uniform(-.07,.07,2);z=r.uniform(.07,.12)
    for j in range(3):
        a=j*2.094+r.uniform(0,6);p=np.array([*o,0])+np.array([np.cos(a),np.sin(a),0])*.017;v,f=disc(.018,8,z);G.append((v+p,f))
obj(mesh('cl',*join(G),CL),c);CV=c
ROOT=bpy.data.objects.new('root',None);s.collection.objects.link(ROOT);ROOT.rotation_euler=(math.pi/2,0,0) # z-up -> -Y ; local(x,y,z)->(x,-z,y)
def inst(c,x,y,z,rz,sc,rx=0,ry=0):
    o=bpy.data.objects.new('i',None);o.instance_type='COLLECTION';o.instance_collection=c;o.location=(x,y,z);o.rotation_euler=(rx,ry,rz);o.scale=(sc,)*3;s.collection.objects.link(o);o.parent=ROOT
def gz(x,y):return .05*math.sin(x*1.3+1)+.05*math.sin(y*1.1+x*.4)
n=0
for i in range(26000):
    x,y=rs.uniform(-2.1,2.1),rs.uniform(-3.4,3.4);r_=math.hypot(x,y);e=1.012+.012*math.sin(5*math.atan2(y,x)+1)
    if r_<e:continue
    ln=0
    k=rs.uniform(.75,1.25)*(.55 if r_<1.12 else 1);rx=ry=0
    if r_<1.13 and rs.rand()<.75: # flop over the edge
        rx=.8*y/r_;ry=-.8*x/r_
    inst(T[rs.randint(7)],x,y,gz(x,y)*min(1,(r_-1)*2),rs.uniform(0,6.28),k,rx,ry);n+=1
    if n>13500:break
pt=rs.uniform(-1,1,(6,2))*[2,3.2]
for i in range(900):
    q=rs.randint(3)
    if rs.rand()<.65:c0=pt[rs.randint(6)];x,y=c0+rs.normal(0,.45,2)
    else:x,y=rs.uniform(-2,2),rs.uniform(-3.3,3.3)
    if math.hypot(x,y)<1.1:continue
    inst(FL[q],x,y,gz(x,y)+rs.uniform(-.05,.04),rs.uniform(0,6),rs.uniform(.8,1.45),rs.normal(0,.25),rs.normal(0,.25))
for i in range(1600):
    x,y=rs.uniform(-2,2),rs.uniform(-3.3,3.3)
    if math.hypot(x,y)>1.08:inst(CV,x,y,gz(x,y),rs.uniform(0,6),rs.uniform(.9,1.5))
# soil under the grass: annulus and rim lip
M=N('soil');co=M.coord();b=M.noise(22,6,co,.7);SO=M.surf(M.n('ShaderNodeBsdfPrincipled',Base_Color=M.mix(b,(.05,.028,.014),(.17,.10,.055)),Roughness=.95,Normal=M.bump(b,1.,.05)))
a=np.linspace(0,2*np.pi,240,endpoint=False);rr=np.concatenate([[.985,.99,1.0,1.02,1.05],np.linspace(1.12,4.2,30)]);zz=lambda R_,A:-.10 if R_<.988 else (-.03 if R_<.995 else 0)
V=[];wob=sum(.016/k**.8*np.sin(k*a+q) for k,q in zip((3,5,8,13,19,28,41,60),rs.uniform(0,6,8)))
for R_ in rr:
    q=R_+wob*(R_<1.1);x=q*np.cos(a);y=q*np.sin(a);z=np.array([gz(u,v) for u,v in zip(x,y)])*min(1,max(0,(R_-1)*2))+zz(R_,0);V.append(np.stack([x,y,z],1))
V=np.concatenate(V);I=np.arange(len(rr)-1)[:,None]*240;J=np.arange(240)[None];Jn=(J+1)%240
o=obj(mesh('gr',V,np.stack([I+J,I+Jn,I+240+Jn,I+240+J],-1).reshape(-1,4),SO));o.parent=ROOT
w,bg=world((.50,.72,1.),1.15);bg.inputs[1].default_value=1.9
# sun travelling direction in bl coords: comp dir to sun (-.402,-.42 [y down],-.814) -> bl to-sun (x,-s->... )= (-.402, -.814 , +.42)
lamp('SUN',9.5,(1,.86,.62),size=.012,dir=(.402,.814,-.42))
D0=[float(x) for x in sys.argv[1].split(',')]
for D in D0:shoot(s,f'G{D:.3f}',D,near=.01)
