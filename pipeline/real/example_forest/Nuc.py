# carbon-12 nucleus, 1 unit = 1 fm
from bl import *
rs=np.random.RandomState(4);s=reset(int(os.environ.get('SPP','20')));s.cycles.max_bounces=3
import bmesh
b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=6,radius=1);v=np.array([x.co[:] for x in b.verts]);f=np.array([[q.index for q in x.verts] for x in b.faces]);b.free()
p=rs.normal(0,1.2,(12,3))
for i in range(4000):
    d=p[:,None]-p[None];r=np.linalg.norm(d,axis=2)+np.eye(12)*9;push=np.clip(1.62-r,0,None);p+=(d/r[...,None]*push[...,None]).sum(1)*.25-p*.012
# front nucleon to axis
kind=np.array([0,1]*6)
def mat(n,c1,c2,g):
    M=N(n);co=M.coord();a=M.noise(1.6,5,co);b_=M.noise(5,4,co);p_=M.n('ShaderNodeBsdfPrincipled',Base_Color=M.mix(a,c1,c2),Roughness=.32,Normal=M.bump(M.math('ADD',a,M.math('MULTIPLY',b_,.3)),.35,.15));p_.inputs['Coat Weight'].default_value=.4
    lw=M.n('ShaderNodeLayerWeight',Blend=.35).outputs['Facing'];e=M.n('ShaderNodeEmission',Color=(*g,1),Strength=M.math('ADD',M.math('MULTIPLY',M.math('POWER',lw,2.),1.5),M.math('MULTIPLY',M.math('POWER',a,3.),.8)))
    return M.surf(M.add(p_.outputs[0],e.outputs[0]))
m=[mesh('p',v,f,mat('p',(.75,.05,.02),(1.,.22,.04),(1.,.25,.05))),mesh('n',v,f,mat('n',(.10,.18,.38),(.30,.48,.80),(.25,.5,1.)))]
for i in range(12):obj(m[kind[i]],loc=p[i],sc=.90,rot=rs.uniform(0,6,3))
world((.3,.4,.8),.12)
wn=bpy.context.scene.world.node_tree;lp=wn.nodes.new('ShaderNodeLightPath');bg=[n for n in wn.nodes if n.type=='BACKGROUND'][0];x=wn.nodes.new('ShaderNodeMath');x.operation='MULTIPLY';x.inputs[1].default_value=1;y=wn.nodes.new('ShaderNodeMath');y.operation='SUBTRACT';y.inputs[0].default_value=1;wn.links.new(lp.outputs[0],y.inputs[1]);wn.links.new(y.outputs[0],bg.inputs[1])
lamp('SUN',3.5,(1,.92,.8),size=.2,dir=(.6,.7,-.8));lamp('POINT',900,(1,.55,.3),size=.6,loc=(0,0,0))
R=1.7;D0=90.
for k in ([int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(0,6)):shoot(s,f'N{k:02d}',D0*R**-k,near=.05)
