"""fit78.py : colours for one strip of 16 lines on the Atari 7800: one colour behind and 4 palettes of 3, fitted over all pictures that strip will ever show. Every 16 points take one palette"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pal78 import LAB,RGB,lab,near,BAY
def d2(px,c): return ((px[:,None]-c[None])**2).sum(2)
from pal78 import RGB as _R
LIN=lambda c:(np.asarray(c,float)/255)**1.8
W3=np.array([.9,1.25,.7])
def mix(rgb,cols,y0=0,n=8,power=.75):
    """every point takes one of a few colours so that neighbours together come near the wanted colour. rgb h,w,3; cols: colour numbers -> which one"""
    h,w=rgb.shape[:2]; t=LIN(rgb).reshape(-1,3)*W3; c=LIN(_R[np.asarray(cols)])*W3; first=((t[:,None]-c[None])**2).sum(2).argmin(1); err=np.zeros_like(t); pick=np.zeros((len(t),n),int)
    for k in range(n):
        q=((t[:,None]+err[:,None]*power-c[None])**2).sum(2).argmin(1); pick[:,k]=q; err+=t-c[q]
    lum=(c/W3)@np.array([.3,.6,.1]); o=np.argsort(lum[pick],1); pick=np.take_along_axis(pick,o,1); b=((np.tile((BAY+.47),(h//4+1,w//4+1))[:h,:w]*n).astype(int)).reshape(-1).clip(0,n-1); return pick[np.arange(len(t)),b].reshape(h,w)
def zone(fr,npal=4,seed=0,dither=0,tries=12,behind=None,sw=16,cols=3,bright=None):
    """fr: n,16,w,3 pictures 0..255 -> (behind, palettes, palette of every segment, n,16,w numbers 0..3, error)"""
    n,H,w,_=fr.shape; L=lab(fr); k=w//sw; rng=np.random.default_rng(seed); T=L.reshape(n,H,k,sw,3).transpose(2,0,1,3,4).reshape(k,-1,3); green=lambda t:(lambda q:q/q.sum())(1.+9*(t[:,1]<-6*1)); S=[t[rng.choice(len(t),min(400,len(t)),replace=True,p=green(t))] for t in T]
    A=np.concatenate(S); best=None
    for tr in range(tries):
        b=A[rng.choice(len(A))] if behind is None else LAB[behind]
        P=np.array([S[i][rng.choice(len(S[i]),cols)] for i in rng.choice(k,npal,replace=k<npal)])
        for it in range(9):
            C=[np.array([d2(s,np.concatenate([b[None],p])).min(1).sum() for p in P]) for s in S]; a=np.array([c.argmin() for c in C]); bs=[]
            for q in range(npal):
                i=np.where(a==q)[0]
                if len(i)==0: i=[int(np.argmax([c.min() for c in C]))]; 
                px=np.concatenate([S[j] for j in i])
                for _ in range(3):
                    D=d2(px,np.concatenate([b[None],P[q]])); m=D.argmin(1)
                    for c in range(cols): P[q,c]=px[m==c+1].mean(0) if (m==c+1).any() else px[D.min(1).argmax()]
                bs.append(px[m==0])
            z=np.concatenate(bs)
            if behind is None and len(z): b=z.mean(0)
            if it>3: P=LAB[near(P.reshape(-1,3))].reshape(P.shape); b=LAB[near(b)[0]]
        C=np.array([[d2(s,np.concatenate([b[None],p])).min(1).sum() for p in P] for s in S]); e=C.min(1).sum()
        if best is None or e<best[0]: best=(e,b.copy(),P.copy(),C.argmin(1))
    e,b,P,a=best; o=np.zeros((n,H,w),np.uint8); bi=int(near(b)[0]); pi=near(P.reshape(-1,3)).reshape(npal,cols)
    dl=np.tile(BAY,(H//4,w//4))[:,:,None]*dither*np.array([1.,0,0])
    for i in range(k): q=(L[:,:,i*sw:i*sw+sw]+dl[None,:,i*sw:i*sw+sw]).reshape(-1,3); o[:,:,i*sw:i*sw+sw]=d2(q,np.concatenate([b[None],P[a[i]]])).argmin(1).reshape(n,H,sw)
    return int(near(b)[0]),near(P.reshape(-1,3)).reshape(npal,cols),a,o,(e/len(A))**.5
NIGHT=[0x50,0x41,0x20]
def night(fr,npal,lim=30,**k):
    """like zone, but the dark purple sky, which no colour of the machine meets, is mixed from points of black, purple and dark red"""
    n,H,w,_=fr.shape; m=lab(fr)[...,0].reshape(n,H,w//16,16).max((0,1,3)); dark=m<lim+12
    if not dark.any(): return zone(fr,npal,**k)
    if dark.all(): b,P,a,o,e=0,np.zeros((npal,3),int),np.zeros(w//16,int),np.zeros((n,H,w),np.uint8),0
    else: b,P,a,o,e=zone(fr,npal-1,behind=0,**k); P=np.concatenate([P,P[:1]])
    P[npal-1]=NIGHT
    if not dark.all(): # around the picture: the darkest colour becomes the purple red, so that the sky goes on up to its edge
        LL=lab(fr)[...,0]; B=np.tile(BAY+.5,(H//4,w//4))
        for q in range(npal-1):
            c=int(LAB[P[q]][:,0].argmin()); P[q,c]=0x40; seg=np.repeat((np.array(a)==q)&~dark,16)[None,None]; low=(LL<33)&seg; o=np.where(low,np.where(LL/24>B[None],c+1,0),o)
    a=np.array(a); a[dark]=npal-1; g=np.stack([mix(f,[0]+NIGHT,power=.95) for f in fr]); o=np.where(np.repeat(dark,16)[None,None],g,o).astype(np.uint8); return b,P,a,o,e
def show(b,P,a,o,sw=16):
    n,H,w=o.shape; T=np.concatenate([np.full((len(P),1),b),P],1); return RGB[T[np.repeat(a,sw)[None,None,:],o]].astype(np.uint8)
