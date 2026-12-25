# flat.py : pictures made of the console's own colors (numbers of colors, 255 is nothing) become 4 sets of 3 colors and one behind them, one set for each square of 16 points. No dots
import numpy as np
from cat import RGB
def on(a,*l):
    a=a.copy()
    for b in l: a=np.where(b!=255,b,a)
    return a
def flat(o,bg,pals,fix=None,W=(3,5,2)):
    """numbers of colours to 0-3 and one set for each square of 16"""
    h,w=o.shape; H,Q=-(-h//16),w//16; A=np.zeros((H,Q),int); r=np.zeros((h,w),np.uint8); C=RGB.astype(float); d=lambda x,y:(((C[x]-C[y])**2)*W).sum()
    T=[]; 
    for p in pals:
        l=[bg]+list(p); m=np.zeros(256,np.uint8); e=np.zeros(256)
        for c in np.unique(o): v=[d(c,q) for q in l]; m[c]=int(np.argmin(v)); e[c]=min(v)
        T.append((m,e))
    for y in range(H):
        for x in range(Q):
            s=(slice(y*16,y*16+16),slice(x*16,x*16+16)); A[y,x]=fix[y,x] if fix is not None and fix[y,x]>=0 else int(np.argmin([T[k][1][o[s]].sum() for k in range(len(pals))])); r[s]=T[A[y,x]][0][o[s]]
    return r,A
