"""fit.py: scenes as the Super Cassette Vision holds them: squares of 8 by 8 points in 16 colours, over them shapes of 16 by 16 points in one colour each"""
from render import lab; import numpy as np; from PIL import Image
W,H=200,224
PAL=np.array([(0,0,136),(8,8,8),(0,0,224),(208,0,248),(0,240,0),(128,232,120),(0,224,216),(0,216,0),(232,0,0),(240,160,32),(240,64,232),(248,184,200),(232,232,0),(208,184,16),(168,168,168),(232,232,232)]+[(60,90,60)]*240,np.uint8)
D=np.sqrt(((lab(PAL[:16].astype(float)[None])[0][:,None]-lab(PAL[:16].astype(float)[None])[0][None])**2).sum(2)); D=np.minimum(D/D[D>0].mean(),1.4)
def cls(im,s):
    p=[x.split(':') for x in s.split()]; L=lab(np.array([[int(q) for q in a.split(',')] for a,_ in p],float)); c=np.array([int(b) for _,b in p])
    r=c[((lab(im[...,:3].astype(float))[:,:,None]-L)**2).sum(3).argmin(2)].astype(np.uint8); return np.where(im[...,3]>127,r,255).astype(np.uint8) if (im[...,3]<128).any() else r
def box(a,n=16): # sums over n by n windows, place = upper left, padded so that shapes may hang over the edge
    p=np.pad(a,((n,n),(n,n))); c=np.pad(p.cumsum(0).cumsum(1),((1,0),(1,0))); return c[n:,n:]-c[:-n,n:]-c[n:,:-n]+c[:-n,:-n]
def blocks(T,cov=None,w=None): # best colour for each square, of what no shape covers
    w=np.ones((H,W)) if w is None else w; w=np.where(cov,0.02,w) if cov is not None else w
    E=np.stack([D[c][np.where(T==255,1,T)]*w for c in range(16)],2).reshape(H//8,8,W//8,8,16).sum((1,3)); return E.argmin(2).astype(np.uint8)
def grow(b): return np.kron(b,np.ones((8,8),np.uint8))
def fit(T,n,w=None,step=2,least=14,squares=True,pat=None,log=False):
    """n shapes at most; pat: patterns that may be used again. Returns squares, [(x,y,colour,16x16 mask)], picture"""
    w=np.ones((H,W)) if w is None else w; clear=T==255; Tz=np.where(clear,1,T); S=[]; cov=np.zeros((H,W),bool)
    B=blocks(T,w=w) if squares else None; cur=grow(B) if squares else np.full((H,W),255,np.uint8)
    EC=np.stack([D[c][Tz]*w for c in range(16)]); EC[:,clear]=np.where(squares,0,3.)
    for k in range(n):
        ec=np.where(cur==255,np.where(clear,0,1.2*w),np.take_along_axis(EC,np.where(cur==255,0,cur)[None].astype(int),0)[0]) if not squares else np.take_along_axis(EC,cur[None].astype(int),0)[0]
        best=None
        for c in range(1,16):
            g=np.maximum(ec-EC[c],0)
            if g.sum()<least: continue
            s=box(g)[::step,::step]; i=int(s.argmax()); v=s.flat[i]
            if best is None or v>best[0]: y,x=np.unravel_index(i,s.shape); best=(v,c,x*step-16,y*step-16,g)
        if best is None or best[0]<least: break
        v,c,x,y,g=best; m=np.zeros((16,16),bool); y0,y1,x0,x1=max(0,y),min(H,y+16),max(0,x),min(W,x+16); q=g[y0:y1,x0:x1]>0
        m[y0-y:y1-y,x0-x:x1-x]=q; S.append([x,y,c,m]); cur[y0:y1,x0:x1][q]=c; cov[y0:y1,x0:x1]|=q
        if squares and k%16==15: B=blocks(T,cov,w); cur=draw(B,S)
    if squares: B=blocks(T,cov,w)
    return B,S,draw(B,S)
def draw(B,S,cur=None):
    cur=(grow(B) if B is not None else np.full((H,W),255,np.uint8)) if cur is None else cur.copy()
    for x,y,c,m in S:
        y0,y1,x0,x1=max(0,y),min(H,y+16),max(0,x),min(W,x+16)
        if y1>y0 and x1>x0: cur[y0:y1,x0:x1][m[y0-y:y1-y,x0-x:x1-x]]=c
    return cur
def pic(a,k=2): return np.kron(PAL[a],np.ones((k,k*3//2 if k%2==0 else k,1),np.uint8))
