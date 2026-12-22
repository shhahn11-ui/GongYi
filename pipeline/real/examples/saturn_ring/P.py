# ring particles. 1 unit = 1 m, target boulder at origin, camera space X=right Y=forward Z=up
from bl import *
import cam as CM,bmesh
from scipy.ndimage import map_coordinates
s=reset(int(os.environ.get('SPP','24')));s.render.film_transparent=True;s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1
s.view_layers[0].pass_alpha_threshold=.5
rs=np.random.RandomState(5);B=np.array(CM.basis(*CM.PE));toC=lambda w:np.asarray(w)@B[[0,2,1]].T
def ico(sub):
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1);v=np.array([x.co[:] for x in b.verts]);f=np.array([[q.index for q in x.verts] for x in b.faces]);b.free();return v,f
G=rs.rand(32,32,32)
def n3(p,sc,o=4,ridge=False,g=.5):
    r=0;a=.5
    for i in range(o):
        q=map_coordinates(G,(p*sc*2**i+i*5.3+3).T,order=3,mode='grid-wrap')-.5
        r=r+a*((.25-np.abs(q))*2 if ridge else q);a*=g
    return r*2
def rock(v,seed,nl=34,lump=.42,fine=1.):
    q=np.random.RandomState(seed);R=np.full(len(v),.72)
    R=R+.20*n3(v+seed*1.7,.9,2)
    for i in range(nl):
        c=q.normal(0,1,3);c/=np.linalg.norm(c);sz=lump*q.uniform(.45,1.)**1.4;c=c*(.88-.80*sz)*q.uniform(.9,1.05);sz*=1+.0*i
        dc=v@c;k=sz*sz-c@c+dc*dc;h=np.where(k>0,dc+np.sqrt(np.maximum(k,0)),0);w=.07;x=np.clip(.5+.5*(h-R)/w,0,1);R=R*(1-x)+h*x+w*x*(1-x)
    R=R+fine*(.075*n3(v+seed,2.6,3)+.05*n3(v*1.0+seed*2.1,5.,4,True)+.022*n3(v+seed*.7,19.,4,g=.62))
    st=q.uniform(.75,1.2,3);return v*R[:,None]*st
def icemat(name,hero=False):
    M=N(name);co=M.coord();rd=M.n('ShaderNodeObjectInfo').outputs['Random']
    a=M.noise(2.2,6,co,.62);b=M.noise(14,8,co,.7);c=M.noise(70,6,co,.7)
    base=M.mix(M.ramp(a,[(.36,(0,0,0)),(.62,(1,1,1))]),(.80,.74,.66),(.95,.94,.92));base=M.mix(M.ramp(b,[(.30,(1,1,1)),(.50,(0,0,0))]),base,(.66,.58,.48))
    tint=M.ramp(rd,[(0.,(.84,.73,.60)),(.22,(.97,.93,.87)),(.7,(1.,.99,.97)),(1.,(.82,.93,1.))]);base=M.mix(1.,base,tint,'MULTIPLY')
    h=M.math('ADD',M.math('MULTIPLY',b,1.),M.math('MULTIPLY',c,.35));bp=M.bump(h,.75,.055)
    p=M.n('ShaderNodeBsdfPrincipled',Base_Color=base,Roughness=.62,Normal=bp);p.inputs['Specular IOR Level'].default_value=.55
    # exposed clear ice facets: bluish, glossy
    g=M.n('ShaderNodeBsdfPrincipled',Base_Color=(.50,.72,.88,1),Roughness=.14,Normal=M.bump(M.noise(6,3,co),.35,.05));m=M.ramp(M.noise(1.5,5,co,.6),[(.55,(0,0,0)),(.66,(.8,.8,.8))])
    return M.surf(M.mixs(m,p.outputs[0],g.outputs[0]))
ICE=icemat('ice');v6,f6=ico(6);v7,f7=ico(7 if os.environ.get('PCT') else 8);NV=9
cl=bpy.data.collections.new('rocks')
for i in range(NV):obj(mesh('r%02d'%i,rock(v6,10+i,30+4*i,.34+.03*i),f6,ICE),cl)
HR=2.6
hv=rock(v7,33,46,.46);obj(mesh('hero',hv*HR,f7,ICE),loc=(0,0,0),rot=(.4,.3,1.1))
# ---- particle positions in ring frame: (azimuth, outward radial=-y world -> keep world axes), z normal
def field():
    P=[];S_=[];ed=np.r_[0,np.geomspace(14,6500,90)]
    for r0,r1 in zip(ed[:-1],ed[1:]):
        rm=(r0+r1)/2;lo=max(.13,rm*.0042) if rm<1500 else 6.3*(rm/1500)**.3;hi=max(3.4+min(rm/300,1)*1.4,lo*1.35);q=2.7
        u=np.linspace(0.0005,.9995,2000);e=1-q;f=lambda u:(lo**e+u*(hi**e-lo**e))**(1/e);E2=np.mean(f(u)**2)
        n=int(1.25*(r1**2-r0**2)/E2/.55*.62*(1 if rm<1500 else .6));ang=rs.uniform(0,2*np.pi,n);ph=np.arctan2(np.cos(ang),np.sin(ang))
        rr=np.sqrt(rs.uniform(r0**2,r1**2,n));x=rr*np.cos(ang);y=rr*np.sin(ang)
        q_=toC(np.stack([x,y,0*x],1));k=(q_[:,1]>-705)&(np.abs(q_[:,0])<.42*(q_[:,1]+700)+12)
        if rm<60:k[:]=True
        x,y,rr=x[k],y[k],rr[k];n=len(x)
        sz=f(rs.uniform(0,1,n));z=rs.normal(0,1,n)*3.6*(1.15-.6*np.minimum(sz/4,1))
        ca,sa=.927,.375;al=x;rl=-y;U_=al*ca+rl*sa;V_=-al*sa+rl*ca
        w=n3(np.stack([U_/300,V_/60,np.zeros(n)],1),1.0,3) if n else 0;keep=rs.uniform(0,1,n)<np.clip(.58+1.5*w,.10,1)
        P.append(np.stack([x,y,z],1)[keep]);S_.append(sz[keep])
    return np.concatenate(P),np.concatenate(S_)
P,SZ=field()
if os.environ.get('EXT'): # extra particles seen only from D 700..1300 (keys Q1..Q5)
    st=rs.get_state();r2=np.random.RandomState(99);DX=1310;q=2.7;L_=[];X_=[];ed=np.geomspace(20,6500,70)
    for r0,r1 in zip(np.r_[0,ed[:-1]],ed):
        rm=(r0+r1)/2;lo=1.7 if rm<400 else (max(1.7,rm*.0042) if rm<1500 else 6.3*(rm/1500)**.3);hi=max(3.4+min(rm/300,1)*1.4,lo*1.35);e=1-q;f=lambda u:(lo**e+u*(hi**e-lo**e))**(1/e);E2=np.mean(f(np.linspace(.0005,.9995,2000))**2)
        n=int(1.25*(r1**2-r0**2)/E2/.55*.62*(1 if rm<1500 else .6));ang=r2.uniform(0,2*np.pi,n);rr=np.sqrt(r2.uniform(r0**2,r1**2,n));x=rr*np.cos(ang);y=rr*np.sin(ang);q_=toC(np.stack([x,y,0*x],1))
        k=(q_[:,1]>-DX)&(np.abs(q_[:,0])<.40*(q_[:,1]+DX)+12)&~((q_[:,1]>-705)&(np.abs(q_[:,0])<.42*(q_[:,1]+700)+12));x,y=x[k],y[k];n=len(x)
        if not n:continue
        sz=f(r2.uniform(0,1,n));z=r2.normal(0,1,n)*3.6*(1.15-.6*np.minimum(sz/4,1));U_=x*.927-y*.375;V_=-x*.375-y*.927;w=n3(np.stack([U_/300,V_/60,np.zeros(n)],1),1.0,3);keep=r2.uniform(0,1,n)<np.clip(.58+1.5*w,.10,1);L_.append(np.stack([x,y,z],1)[keep]);X_.append(sz[keep])
    NX=sum(map(len,X_));print('extra',NX,flush=True);rs.set_state(st)
Q=toC(P)
d=-Q[:,1];rho=np.hypot(Q[:,0],Q[:,2]);front=d>-4
bad=front&(d<70)&(rho<.17*np.maximum(d,0)+SZ*1.1+1.);bad|=np.linalg.norm(Q,axis=1)<HR*1.05+SZ;bad|=(d>5)&(SZ>.12*d+.5)&(d<60)
sd=toC(CM.SUN);sd=sd/np.linalg.norm(sd);al=Q@sd;bad|=(al>0)&(al<60)&(np.linalg.norm(Q-al[:,None]*sd,axis=1)<HR*.8+SZ)
Q,SZ=Q[~bad],SZ[~bad];n=len(Q);print('particles',n,flush=True)
IXB=rs.randint(0,NV,n).astype(np.int32);ROB=rs.uniform(0,6.28,(n,3)).astype(np.float32)
if os.environ.get('EXT'):Q=np.concatenate([Q,toC(np.concatenate(L_))]);SZ=np.concatenate([SZ,*X_]);n=len(Q);IXB=np.r_[IXB,r2.randint(0,NV,NX).astype(np.int32)];ROB=np.concatenate([ROB,r2.uniform(0,6.28,(NX,3)).astype(np.float32)])
pm=bpy.data.meshes.new('pts');pm.vertices.add(n);pm.vertices.foreach_set('co',Q.astype(np.float32).ravel())
a=pm.attributes.new('sz','FLOAT','POINT');a.data.foreach_set('value',SZ.astype(np.float32));a=pm.attributes.new('ix','INT','POINT');a.data.foreach_set('value',IXB)
a=pm.attributes.new('ro','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',ROB.ravel())
po=obj(pm);ng=bpy.data.node_groups.new('g','GeometryNodeTree');ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
nn=ng.nodes.new;I=nn('NodeGroupInput');O=nn('NodeGroupOutput');ci=nn('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=cl;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
ip=nn('GeometryNodeInstanceOnPoints');ip.inputs['Pick Instance'].default_value=True;mp=nn('GeometryNodeMeshToPoints')
def at(nm,ty):
    x=nn('GeometryNodeInputNamedAttribute');x.data_type=ty;x.inputs[0].default_value=nm;return [o for o in x.outputs if o.enabled and o.name=='Attribute'][0]
L=ng.links.new;L(I.outputs[0],mp.inputs[0]);L(mp.outputs[0],ip.inputs['Points']);L(ci.outputs[0],ip.inputs['Instance']);L(at('ix','INT'),ip.inputs['Instance Index']);L(at('sz','FLOAT'),ip.inputs['Scale'])
er=nn('FunctionNodeEulerToRotation');L(at('ro','FLOAT_VECTOR'),er.inputs[0]);L(er.outputs[0],ip.inputs['Rotation']);L(ip.outputs[0],O.inputs[0])
md=po.modifiers.new('g','NODES');md.node_group=ng
sun=toC(CM.SUN);lamp('SUN',4.3,(1,.97,.92),size=.003,dir=-sun)
pl=toC(np.array([0,1.,.12]));l=lamp('SUN',.75,(1.,.80,.52),size=1.1,dir=-pl);world((.6,.66,.78),.10)
R=1.13;D0=700.;NK=37
if __name__=='__main__':
    if os.environ.get('EXT'):
        for j in map(int,os.environ['EXT'].split(',')):shoot(s,f'Q{j}',D0*R**j,near=.01)
        sys.exit()
    ks=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(NK)
    for k in ks:shoot(s,f'P{k:02d}',D0*R**-k,near=.01)
