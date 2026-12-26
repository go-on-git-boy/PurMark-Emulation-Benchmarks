"""layer.py : one picture of the Intellivision: 240 cells with two colours, a limited number of patterns, and up to 8 figures that lie behind the drawn lines and give a third colour"""
from cells import *
def cum(a): return np.pad(a,((1,0),(1,0),(0,0))).cumsum(0).cumsum(1)
SIZES=[(1,1),(2,1),(2,2),(1,2),(2,4)] # width of a point, height of a point; 8 by 16 points
def bestmob(G,colors=range(16),sizes=SIZES,minus=0):
    """G h,w,16 : what is won when this point gets this colour. -> gain,(x,y,sx,sy,c,bits 16,8)"""
    H,W,_=G.shape; top=(0,None); cs=list(colors); G=G[...,cs]
    for sx,sy in sizes:
        for ox in range(sx):
            for oy in range(sy):
                g=G[oy:,ox:]; h,w=g.shape[0]//sy*sy,g.shape[1]//sx*sx; b=g[:h,:w].reshape(h//sy,sy,w//sx,sx,-1).sum((1,3)); p=cum(np.maximum(b,0)); 
                hh=min(16,b.shape[0]); s=p[hh:,8:]-p[:-hh,8:]-p[hh:,:-8]+p[:-hh,:-8]; k=int(s.argmax()); y,x,c=np.unravel_index(k,s.shape)
                if s[y,x,c]-minus>top[0]: top=(s[y,x,c]-minus,(x*sx+ox,y*sy+oy,sx,sy,cs[c],(b[y:y+hh,x:x+8,c]>0).astype(np.uint8)))
    return top
def lay(m,H=96,W=160):
    x,y,sx,sy,c,b=m; o=np.zeros((H,W),bool); e=np.repeat(np.repeat(b,sy,0),sx,1); o[y:y+e.shape[0],x:x+e.shape[1]]=e[:H-y,:W-x]; return o
def mobmap(M,H=96,W=160):
    a=np.full((H,W),-1); 
    for m in M: a[(a<0)&lay(m,H,W)]=m[4]
    return a
def offcost(D,mm):
    """what a point costs when its line is not drawn: the colour behind, or the figure"""
    E=D.copy(); y,x=np.where(mm>=0); E[y,x]=D[y,x,mm[y,x]][:,None]; return E
def fit2(C,O,P,F=8):
    on=np.einsum('qk,ikc->iqc',P.astype(np.float32),C[...,:F]); off=O.sum(1)[:,None]-np.einsum('qk,ikc->iqc',P.astype(np.float32),O); return on.min(2)+off.min(2),on.argmin(2),off.argmin(2)
def best2(C,O,F=8):
    r=np.full(len(C),1e18); f=np.zeros(len(C),int); g=f.copy()
    for i in range(F):
        e=np.minimum(C[...,i:i+1],O).sum(1); j=e.argmin(1); v=e.min(1); m=v<r-1e-6; r[m]=v[m]; f[m]=i; g[m]=j[m]
    k=np.arange(len(C)); return (C[k,:,f]<O[k,:,g]).astype(np.uint8),r,f,g
def vq2(C,O,K,F=8,it=6,start=None,fixed=None):
    N=np.zeros((1,64),np.uint8); X=N if fixed is None else np.vstack([N,fixed]); P=X if start is None else np.vstack([X,start]); own,r0,_,_=best2(C,O,F)
    def upd(P,re=True):
        e,f,b=fit2(C,O,P,F); a=e.argmin(1); k=np.arange(len(C)); d=C[k,:,f[k,a]]-O[k,:,b[k,a]]; P=P.copy(); g=e.min(1)-r0
        for q in range(len(X),len(P)):
            m=a==q
            if m.any(): P[q]=d[m].sum(0)<0
            elif re: j=int(g.argmax()); P[q]=own[j]; g[j]=0
        return P
    while len(P)<len(X)+K:
        e,_,_=fit2(C,O,P,F); g=e.min(1)-r0; n=min(6,len(X)+K-len(P)); j=np.argsort(-g)[:n]; P=np.vstack([P,own[j]]); P=upd(P)
    for _ in range(it): P=upd(P)
    e,f,b=fit2(C,O,P,F); a=e.argmin(1); k=np.arange(len(C)); return P,a,f[k,a],b[k,a],e[k,a]
def unsplit(a,w=20): return a.reshape(-1,w,8,8).transpose(0,2,1,3).reshape(-1,w*8)
def solve(D,K=46,nm=8,F=8,rounds=3,start=None,fixed=None,colors=range(16),minus=1500,M=(),it=4):
    C=split(D); M=list(M)
    def cells(M,it,s=None): return vq2(C,split(offcost(D,mobmap(M))),K,F,it,s,fixed)
    def ideal(M): # first without the limit of patterns
        O=split(offcost(D,mobmap(M))); return best2(C,O,F)
    def addm(M,bits,f,b):
        B=unsplit(np.where(bits.astype(bool),1,0)); cb=unsplit(np.repeat(b[:,None],64,1)); mm=mobmap(M); y,x=np.indices(B.shape); now=np.where(mm>=0,D[y,x,np.maximum(mm,0)],D[y,x,cb]); G=(now[...,None]-D)*(B==0)[...,None]; g,m=bestmob(G,colors,minus=minus); return m
    while len(M)<nm:
        b,_,f,g=ideal(M); m=addm(M,b,f,g)
        if m is None: break
        M.append(m)
    for r in range(rounds):
        for i in range(len(M)):
            N=M[:i]+M[i+1:]; b,_,f,g=ideal(N); m=addm(N,b,f,g)
            if m is not None: 
                c=N+[m]
                if ideal(c)[1].sum()<=ideal(M)[1].sum(): M=c
    P,a,f,b,e=cells(M,it,start)
    return dict(M=M,P=P,a=a,f=f,b=b,e=e)
def show(s,pal=STIC):
    B=unsplit(s['P'][s['a']]); mm=mobmap(s['M']); f=unsplit(np.repeat(s['f'][:,None],64,1)); b=unsplit(np.repeat(s['b'][:,None],64,1)); return pal[np.where(B==1,f,np.where(mm>=0,mm,b))]
