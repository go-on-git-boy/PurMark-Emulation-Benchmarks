# colours.py : the console's colours are hue (24), strength (3 bits) and brightness (5 bits). Gives the two bytes for the nearest one
import numpy as np
HUE=[(1,0,0),(1,.25,0),(1,.5,0),(1,.75,0),(1,1,0),(.75,1,0),(.5,1,0),(.25,1,0),(0,1,0),(0,1,.25),(0,1,.5),(0,1,.75),(0,1,1),(0,.75,1),(0,.5,1),(0,.25,1),(0,0,1),(.25,0,1),(.5,0,1),(.75,0,1),(1,0,1),(1,0,.75),(1,0,.5),(1,0,.25)]
W=np.array((.299,.587,.114)); T=[];K=[]
for y in range(21):
    for c in range(6):
        for h in range(24 if c else 1):
            v=np.array(HUE[h],float); z=float((v*W).sum()); Y=y/20; k=c/5; k*=Y/z if Y<z else (1-Y)/(1-z) if z<1 else 1; T.append(np.clip((v-z)*k+Y,0,1)*255); K.append((h|c<<5,y))
T=np.array(T); M={}
def code(c):
    c=tuple(int(v) for v in c)
    if c not in M: d=T-np.array(c); m=d.mean(1); M[c]=K[int(((d*d*np.array((3,6,2))).sum(1)).argmin())]
    return M[c]
