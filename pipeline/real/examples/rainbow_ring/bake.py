import numpy as np,ctypes
from lib import *
if __name__=='__main__':
    h=np.zeros((4096,4096),f4);m=np.zeros((4096,4096),np.uint8);E.bake(h,m.ctypes.data);np.save('hm.npy',h);np.save('mk.npy',m);print(h.min(),h.max(),(m>128).mean())
