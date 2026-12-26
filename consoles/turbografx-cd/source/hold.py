# BATTLE: everything 3 times a second, the fire 6 times
import numpy as np
a=np.fromfile('/tmp/k/b','u1').reshape(60,256,512,4); f=a[:,:,:,:3].astype(int)
n=np.fromfile('/tmp/k/bn','u1').reshape(a.shape); a[:,170:]=n[:,170:] # the beams of light end at the back of the stage: crossing the floor they would need a new floor every picture
for k in range(1,60,2):
    n=a[k].copy(); a[k]=a[k-1]; a[k,136:176,168:344]=n[136:176,168:344]
a.tofile('/tmp/k/b2')
