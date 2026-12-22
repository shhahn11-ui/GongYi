from bl import *;from leafmat import heroleaf
s=reset(int(os.environ.get("SPP","16")));s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;heroleaf(1.,True);w,bg=world((.6,.78,1.),.9)
sd=Vector((.36,-1,-.62)).normalized()
lamp('SUN',7,(1,.84,.58),size=.03,dir=sd)
rk=lamp('SUN',1,(1,.95,.86),size=.05,dir=(.80,.33,-.62));rk2=lamp('SUN',.5,(.6,.85,1.),size=.2,dir=(-.7,.5,.4))
R=1.55;D0=72.
if __name__=='__main__':
    ks=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(0,20)
    for k in ks:
        D=D0*R**-k;a=min(1,max(0,math.log(60/D)/math.log(30)));rk.data.energy=1+5*a;rk2.data.energy=.3+1.4*a
        shoot(s,f'B{k:02d}',D,fstop=.012)
