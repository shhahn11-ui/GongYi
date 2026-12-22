import bpy,math,numpy as np,random,os,sys,time
from mathutils import Vector,Matrix
W,HH=1080,1920
FL=1.55 # focal in units of image height/2 -> f px = FL*960
def reset(spp=40):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=4;c.transparent_max_bounces=12
    c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;c.sample_clamp_direct=20
    s.render.resolution_x=W;s.render.resolution_y=HH;s.render.resolution_percentage=int(os.environ.get('PCT','100'));s.render.use_persistent_data=True
    s.view_layers[0].use_pass_z=True;s.view_layers[0].pass_alpha_threshold=.5
    im=s.render.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception as e: pass
    im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='ZIP'
    cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);s.collection.objects.link(o);s.camera=o
    cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=12*FL;o.rotation_euler=(math.pi/2,0,0)
    return s
def shoot(s,name,D,fstop=None,focus=None,near=.02):
    f=f'keys/{name}.exr'
    if os.path.exists(f) and not os.environ.get('FORCE'): return
    o=s.camera;o.location=(0,-D,0);o.data.clip_start=D*near;o.data.clip_end=max(D*50,2000)
    if fstop: 
        o.data.dof.use_dof=True;o.data.dof.focus_distance=focus or D
        # fstop here: aperture radius as fraction of D
        o.data.dof.aperture_fstop=(o.data.lens/1000)/(2*fstop*D)
    else:o.data.dof.use_dof=False
    t=time.time();s.render.filepath=os.path.abspath(f'keys/tmp_{name}.exr');bpy.ops.render.render(write_still=True)
    os.rename(f'keys/tmp_{name}.exr',f);print('KEY',name,D,round(time.time()-t,1),flush=True)
def mesh(name,v,f,mat=None,smooth=True):
    m=bpy.data.meshes.new(name);v=np.asarray(v,np.float32)
    if isinstance(f,np.ndarray):
        k=f.shape[1];m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel().astype(np.int32))
        m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32));m.update(calc_edges=True)
    else:m.from_pydata(v.tolist(),[],f)
    if smooth:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    if mat:
        for q in (mat if isinstance(mat,list) else [mat]):m.materials.append(q)
    return m
def obj(m,coll=None,loc=(0,0,0),rot=(0,0,0),sc=1):
    o=bpy.data.objects.new(m.name,m);(coll or bpy.context.scene.collection).objects.link(o);o.location=loc;o.rotation_euler=rot
    o.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc;return o
def tube(P,Rr,n=8):
    P=np.asarray(P,float);k=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12
    u=np.cross(T[0],[.3,.9,.2]);u/=np.linalg.norm(u);V=[]
    a=np.linspace(0,2*np.pi,n,endpoint=False);Rr=np.broadcast_to(Rr,(k,))
    for i in range(k):
        u=u-T[i]*np.dot(u,T[i]);u/=np.linalg.norm(u)+1e-12;w=np.cross(T[i],u)
        V.append(P[i]+Rr[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    V=np.concatenate(V);i=np.arange(k-1)[:,None]*n;j=np.arange(n)[None];q=(j+1)%n
    F=np.stack([i+j,i+q,i+n+q,i+n+j],-1).reshape(-1,4);return V,F
def join(L):
    V=[];F=[];o=0
    for v,f in L:V.append(v);F.append(np.asarray(f)+o);o+=len(v)
    return np.concatenate(V),np.concatenate(F)
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);
        try:s.m.use_nodes=True
        except:pass
        s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.n('ShaderNodeOutputMaterial')
    def n(s,ty,_p={},**k):
        x=s.t.nodes.new(ty)
        for a,b in _p.items():setattr(x,a,b)
        for a,b in k.items():
            a=a.replace('_',' ');s.set(x,a,b)
        return x
    def set(s,x,a,b):
        i=x.inputs[int(a[1:])] if a[0]=='i' and a[1:].isdigit() else x.inputs[a]
        if isinstance(b,bpy.types.NodeSocket):s.t.links.new(b,i)
        elif isinstance(b,bpy.types.Node):s.t.links.new(b.outputs[0],i)
        else:i.default_value=b
    def math(s,op,*a):
        x=s.t.nodes.new('ShaderNodeMath');x.operation=op
        for i,b in enumerate(a):s.set(x,f'i{i}',b)
        return x.outputs[0]
    def ramp(s,f,stops):
        x=s.t.nodes.new('ShaderNodeValToRGB');s.set(x,'i0',f);e=x.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for q,(p,c) in zip(e,stops):q.position=p;q.color=(*c,1)
        return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=mode
        A=[i for i in x.inputs if i.type=='RGBA'];
        for sk,v in ((x.inputs[0],f),(A[0],a),(A[1],b)):
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,sk)
            elif isinstance(v,tuple):sk.default_value=(*v,1)
            else:sk.default_value=v
        return [o for o in x.outputs if o.type=='RGBA'][0]
    def noise(s,scale,detail=4,vec=None,rough=.55):
        x=s.t.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=scale;x.inputs['Detail'].default_value=detail;x.inputs['Roughness'].default_value=rough
        if vec:s.t.links.new(vec,x.inputs['Vector'])
        return x.outputs[0]
    def coord(s,k='Object'):return s.n('ShaderNodeTexCoord').outputs[k]
    def bump(s,h,st,dist):return s.n('ShaderNodeBump',Height=h,Strength=st,Distance=dist).outputs[0]
    def surf(s,x):s.set(s.out,'Surface',x);return s.m
    def add(s,a,b):return s.n('ShaderNodeAddShader',i0=a,i1=b).outputs[0]
    def mixs(s,f,a,b):return s.n('ShaderNodeMixShader',i0=f,i1=a,i2=b).outputs[0]
def lamp(ty,energy,col,rot=None,size=.01,loc=(0,0,0),dir=None):
    l=bpy.data.lights.new('l',ty);l.energy=energy;l.color=col
    if ty=='SUN':l.angle=size
    elif ty=='AREA':l.size=size
    else:l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l);bpy.context.scene.collection.objects.link(o);o.location=loc
    if dir is not None:o.rotation_euler=Vector(dir).to_track_quat('-Z','Y').to_euler()
    return o
def world(col,st,sky=None):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w
    try:w.use_nodes=True
    except:pass
    b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground');b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=st
    return w,b
