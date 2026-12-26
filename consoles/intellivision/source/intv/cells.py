"""cells.py : pictures of 8 by 8 cells with two colours each and a limited number of patterns, for consoles whose picture is made of signs"""
import sys,os; os.environ['PLAIN']='1'; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np; from lab import lab
STIC=np.array([[0x0C,0,5],[0,0x2D,0xFF],[0xFF,0x3E,0],[0xC9,0xD4,0x64],[0,0x78,0x0F],[0,0xA7,0x20],[0xFA,0xEA,0x27],[0xFF,0xFC,0xFF],[0xA7,0xA8,0xA8],[0x5A,0xCB,0xFF],[0xFF,0xA6,0],[0x3C,0x58,0],[0xFF,0x32,0x76],[0xBD,0x95,0xFF],[0x6C,0xCD,0x30],[0xC8,0x1A,0x7D]],np.uint8)
LAB=lab(STIC.astype(float))
def split(D): # h,w,n -> cells,64,n
    h,w,n=D.shape; return D.reshape(h//8,8,w//8,8,n).transpose(0,2,1,3,4).reshape(-1,64,n)
def fit(C,P,F=8):
    """C cells,64,16 cost; P patterns,64 of 0 and 1 -> cost[cells,patterns], fg, bg"""
    on=np.einsum('qk,ikc->iqc',P.astype(np.float32),C); off=C.sum(1)[:,None]-on; return on[...,:F].min(2)+off.min(2),on[...,:F].argmin(2),off.argmin(2)
def best(C,F=8):
    """the best pattern of its own for each cell"""
    n=C.shape[2]; b=(None,)
    r=np.full(len(C),1e18); f=np.zeros(len(C),int); g=f.copy()
    for i in range(F):
        for j in range(n):
            e=np.minimum(C[...,i],C[...,j]).sum(1); m=e<r-1e-6; r[m]=e[m]; f[m]=i; g[m]=j
    k=np.arange(len(C)); return (C[k,:,f]<C[k,:,g]).astype(np.uint8),r
def vq(C,K,F=8,it=12,seed=0,keep=None,solid=True):
    """K patterns for all cells. keep: patterns that stay as they are. Pattern 'nothing' (only bg) is free"""
    rng=np.random.default_rng(seed); own,_=best(C,F); fixed=np.zeros((1,64),np.uint8)
    if keep is not None and len(keep): fixed=np.vstack([fixed,keep])
    P=fixed.copy(); 
    while len(P)<len(fixed)+K: # the pattern that is missed most
        e,_,_=fit(C,P,F); g=e.min(1); r,_,_=(None,None,None); j=int(g.argmax()); 
        if g[j]<=0: break
        w=own[j]; P=np.vstack([P,w]); 
        if len(P)%6==0: P=upd(C,P,len(fixed),F)
    for _ in range(it): P=upd(C,P,len(fixed),F)
    e,f,b=fit(C,P,F); a=e.argmin(1); k=np.arange(len(C)); return P,a,f[k,a],b[k,a],e[k,a]
def upd(C,P,n0,F):
    e,f,b=fit(C,P,F); a=e.argmin(1); k=np.arange(len(C)); f=f[k,a]; b=b[k,a]; P=P.copy(); d=C[k,:,f]-C[k,:,b]
    for q in range(n0,len(P)):
        m=a==q
        if m.any(): P[q]=(d[m].sum(0)<0)
        else: g=e.min(1); own=int(g.argmax()); o,_=best(C[own:own+1],F); P[q]=o[0]
    return P
def paint(P,a,f,b,w=20,pal=STIC):
    c=np.where(P[a].astype(bool),f[:,None],b[:,None]); return pal[c.reshape(-1,w,8,8).transpose(0,2,1,3).reshape(-1,w*8)]
