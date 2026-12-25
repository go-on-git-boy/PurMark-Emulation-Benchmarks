# film.py : turns the pictures of the Dreamcast game (master.npz) into the console's own: 4 sets of 3 colours and one behind them, one set for each square of 16 points
import numpy as np
from cat import RGB
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])
W_=np.array([.55,1.0,.45])
def lin(c): return np.asarray(c,float)
def fit(img,cols,lam=.10):
    """each point of img (h w 3) as one of cols, two mixed in a fixed pattern where that comes closer. Gives numbers and how wrong each point is"""
    h,w=img.shape[:2]; C=lin([RGB[c] for c in cols]); n=len(cols); K=[(i,i,0) for i in range(n)]+[(i,j,t) for i in range(n) for j in range(i+1,n) for t in (4,8,12)]
    M=np.array([C[i]*(1-t/16)+C[j]*t/16 for i,j,t in K]); pen=np.array([lam*(((C[i]-C[j])*W_)**2).sum()*(t/16)*(1-t/16)*4 for i,j,t in K]); p=lin(img).reshape(-1,3)
    k,inv=np.unique((p//4).astype(int)@[1,64,4096],return_inverse=True); u=np.zeros((len(k),3)); np.add.at(u,inv,p); u/=np.bincount(inv)[:,None]
    E=(((u[:,None]-M[None])*W_)**2).sum(2)+pen; b=E.argmin(1); e=E.min(1)[inv].reshape(h,w); b=b[inv].reshape(h,w); K=np.array(K); th=np.tile(B4,(h//4+1,w//4+1))[:h,:w]
    return np.where(th<K[b,2],K[b,1],K[b,0]).astype(np.uint8),e
def nes(img,bg,pals,fix=None,lam=.10,keep=None):
    """fix: the set of each square (or -1), else the best. Gives numbers 0 to 3 and the sets"""
    h,w=img.shape[:2]; R=[fit(img,[bg]+list(p),lam) for p in pals]; H,W=-(-h//16),w//16; A=np.zeros((H,W),int); o=np.zeros((h,w),np.uint8)
    for y in range(H):
        for x in range(W):
            s=(slice(y*16,y*16+16),slice(x*16,x*16+16)); A[y,x]=fix[y,x] if fix is not None and fix[y,x]>=0 else int(np.argmin([(r[1][s]).sum()*(1 if keep is None or keep[y,x]!=k else .8) for k,r in enumerate(R)])); o[s]=R[A[y,x]][0][s]
    return o,A
def seen(o,A,bg,pals):
    h,w=o.shape; T=np.array([[bg]+list(p) for p in pals]); return RGB[T[np.kron(A,np.ones((16,16),int))[:h,:w],o]].astype('u1')
def over(a,b): k=b[...,3:]/255.; return a[...,:3]*(1-k)+b[...,:3]*k if True else None
def tone(i,g=1.,c=1.,s=1.):
    i=lin(i); m=i@[.3,.59,.11]; i=m[...,None]+(i-m[...,None])*s; return np.clip((i*g-128)*c+128 if c!=1 else i*g,0,255)
