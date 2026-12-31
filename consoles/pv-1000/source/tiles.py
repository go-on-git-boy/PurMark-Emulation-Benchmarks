"""tiles.py : the scenes of targ.py with at most N[k] different squares of 8 x 8 points -> tk.npz"""
import numpy as np, post as P, targ as T, sys
LAB=P.lab(P.PAL)
def feat(t,raw=.45,blur=1.0):
    """what an eye sees of a square: its points, and their mean over 2 x 2 (a pattern is a mean)"""
    n=len(t); L=LAB[t]; g=P.lin(P.PAL[t]); o=[raw*L.reshape(n,-1)]
    m=(g[:,::2,::2]+g[:,1::2,::2]+g[:,::2,1::2]+g[:,1::2,1::2])/4; m=np.clip(m,0,1); v=P.lab(np.where(m<=.0031308,m*12.92,1.055*m**(1/2.4)-.055)*255); o.append(2*blur*v.reshape(n,-1)); return np.concatenate(o,1).astype(np.float32)
def dist(a,b): return np.maximum((a*a).sum(1)[:,None]+(b*b).sum(1)[None]-2*a@b.T,0)
def choose(F,w,n,fixed=(),seed=0,rounds=25):
    """n squares that stand for all: the best middle ones"""
    r=np.random.default_rng(seed); D=dist(F,F); C=list(fixed) or [int((D*w[:,None]).sum(0).argmin())]; d=D[:,C].min(1)
    while len(C)<n:
        p=d*w
        if p.sum()<=1e-3: break
        c=r.choice(len(F),12,p=p/p.sum()); g=np.minimum(d[:,None],D[:,c]); b=(g*w[:,None]).sum(0).argmin(); C.append(int(c[b])); d=g[:,b]
    C=np.array(C)
    for it in range(rounds):
        a=D[:,C].argmin(1); N=C.copy()
        for j in range(len(fixed),len(C)):
            i=np.flatnonzero(a==j)
            if len(i): N[j]=i[(D[np.ix_(i,i)]*w[i][:,None]).sum(0).argmin()]
        if (N==C).all(): break
        C=N
    # squares that do little go where most is wrong
    for it in range(60):
        DC=D[:,C]; a=DC.argmin(1); s=np.partition(DC,1,1)[:,1]; loss=np.bincount(a,(s-DC.min(1))*w,len(C)); loss[:len(fixed)]=1e30; j=loss.argmin(); R=np.delete(C,j); d=D[:,R].min(1); g=(np.minimum(d[:,None],D)*w[:,None]).sum(0); b=g.argmin()
        if g[b]>=(DC.min(1)*w).sum()-1e-3: break
        C[j]=b
    a=D[:,C].argmin(1); return C,a,(D[np.arange(len(F)),C[a]]*w).sum()
def scene(k,n,z):
    base,parts=T.load(k,z); seen={}; W=[]; L=[]
    def add(t,w):
        i=seen.setdefault(t.tobytes(),len(seen))
        if i==len(W): W.append(0); L.append(t)
        W[i]+=w; return i
    who=np.full(672,-1)
    for j,p in enumerate(parts): who[p[3]]=j
    idx={-1:[add(base[c],1.) for c in range(672)]}; 
    for j,(name,a,e,m) in enumerate(parts):
        w=T.WEIGHT[name]
        for c in np.flatnonzero(m): W[idx[-1][c]]-=1
        for s in range(len(a)): idx[j,s]=[add(a[s][c],w/len(a)**.5) for c in np.flatnonzero(m)]
    X=np.stack(L); w=np.maximum(np.array(W),0); keep=w>0; F=feat(X)
    C,a,e=choose(F,w,n); print(k,'squares',len(X),'->',len(C),'wrong',int(e)); 
    return X[C],a,idx,parts
def view(tl,ma,idx,parts,s):
    m=np.array([ma[i] for i in idx[-1]])
    for j,(name,a,e,mm) in enumerate(parts): m[np.flatnonzero(mm)]=[ma[i] for i in idx[j,s%len(a)]]
    return P.PAL[tl[m].reshape(24,28,8,8).swapaxes(1,2).reshape(192,224)]
