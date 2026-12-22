from bl import *
def heroleaf(U,fine=False):
    """U = blender units per mm; leaf in XZ plane facing -Y, origin = target stoma"""
    MA=.42;MO=11.
    M=N('hero');tc=M.coord('UV')   # uv stored in mm
    def tex(nm,w,non):
        mp=M.n('ShaderNodeMapping',Vector=tc,Location=(.5,.5,0),Scale=(1/w,1/w,1))
        x=M.n('ShaderNodeTexImage',Vector=mp);x.image=bpy.data.images.load(os.path.abspath(nm));x.extension='EXTEND'
        if non:x.image.colorspace_settings.name='Non-Color'
        return x.outputs[0]
    sx=M.n('ShaderNodeSeparateXYZ',i0=tc)
    m=M.math('MAXIMUM',M.math('ABSOLUTE',sx.outputs[0]),M.math('ABSOLUTE',sx.outputs[1]))
    def fade(w):
        x=M.n('ShaderNodeMapRange',i0=m,i1=w*.40,i2=w*.495,i3=1.,i4=0.);return x.outputs[0]
    c=M.mix(fade(11),tex('w0_c.png',130,0),tex('w1_c.png',11,0));c=M.mix(fade(1.1),c,tex('w2_c.png',1.1,0))
    if fine:c=M.mix(fade(.13),c,tex('w3_c.png',.13,0))
    n=M.mix(fade(11),tex('w0_n.png',130,1),tex('w1_n.png',11,1));n=M.mix(fade(1.1),n,tex('w2_n.png',1.1,1))
    if fine:n=M.mix(fade(.13),n,tex('w3_n.png',.13,1))
    nm=M.n('ShaderNodeNormalMap',Color=n,Strength=1.);
    nm=nm.outputs[0]
    tr=M.n('ShaderNodeBsdfTranslucent',Color=M.mix(1.,c,(1.,.92,.55),'MULTIPLY'),Normal=nm)
    df=M.n('ShaderNodeBsdfPrincipled',Base_Color=M.mix(1.,c,(.62,.72,.9),'MULTIPLY'),Roughness=.38,Normal=nm)
    df.inputs['Specular IOR Level'].default_value=.45
    mat=M.surf(M.mixs(tex('mask.png',130,1),M.n('ShaderNodeBsdfTransparent').outputs[0],M.mixs(.45,tr.outputs[0],df.outputs[0])))
    # dense grid with rings toward centre
    r=np.concatenate([np.linspace(0,.03,200),np.geomspace(.03,75,420)[1:]]) if fine else np.concatenate([np.linspace(0,2,20),np.linspace(2,70,150)[1:]]);g=np.concatenate([-r[:0:-1],r]);n0=len(g)
    X,Y=np.meshgrid(g,g)
    ca,sa=math.cos(MA),math.sin(MA)
    t=ca*X+sa*Y+MO;s=-sa*X+ca*Y;L0,L1=-52,68;u=np.clip((s-L0)/(L1-L0),0,1)
    hw=33*np.power(np.sin(np.pi*u**.78),.85)*(1-.25*u)
    hw2=hw+2.5
    keep=(np.abs(t)<=np.maximum(hw2,.0))&(s>L0-1)&(s<L1+1)
    from scipy.interpolate import RegularGridInterpolator as RI
    H=np.zeros_like(X)
    for nmz,w in (('w0',130),('w1',11),('w2',1.1))+((('w3',.13),) if fine else ()):
        h=np.load(nmz+'_h.npy');k=len(h);a=((np.arange(k)+.5)/k-.5)*w;st=4 if w>1.2 else 2
        hh=RI((a[::st],a[::st]),h[::st,::st],bounds_error=False,fill_value=None)(np.stack([Y,X],-1).clip(-w*.499,w*.499))
        md=np.maximum(abs(X),abs(Y));f=np.clip((w*.495-md)/(w*.095),0,1) if w<100 else 1
        H=H*(1-f)+hh*f
    H=H/1000
    rr=np.hypot(X,Y);curl=-(np.minimum(rr,1e9)**2)*.0011+1.6*np.sin(s*.10)*np.clip(rr/25,0,1)**2*np.abs(t)/20
    big=np.clip((rr-1)/6,0,1);dep=curl*big+(-.0+.10*np.abs(t)-.10*MO)*np.clip(rr/14,0,1)**2
    P=np.stack([X,-(H)-dep,Y],-1).reshape(-1,3)*U
    idx=np.arange(n0*n0).reshape(n0,n0);F=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1)
    k=keep[:-1,:-1]&keep[:-1,1:]&keep[1:,1:]&keep[1:,:-1];F=F[k]
    me=mesh('heroleaf',P,F,mat)
    uv=me.uv_layers.new(name='UVMap');vi=F.ravel();uvs=np.stack([X,Y],-1).reshape(-1,2)[vi].astype(np.float32);uv.uv.foreach_set('vector',uvs.ravel())
    o=obj(me)
    # base of leaf (petiole root) in units
    b=np.array([sa*(-L0)+ca*(-MO),0,-(ca*(-L0))+sa*(-MO)])
    return o,b*U,(np.array([sa,0,-ca]))
