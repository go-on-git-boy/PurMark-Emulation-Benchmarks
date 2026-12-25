"""pal78.py : pictures for the Atari 7800. Squares of 16 by 16 points, each with one of a few palettes of 3 colours; the 4th is the colour behind everything, which may change from line to line"""
import re,numpy as np,os
T=open(os.environ['PALETTE']).read(); RGB=np.array([int(v,16) for v in re.findall(r'0x([0-9A-F]{2})',T[T.index('palette_data'):])][:768]).reshape(256,3).astype(float)
CH=float(os.environ.get("CH","2.2"))
def lab(c):
    c=np.asarray(c,float)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    m=c@np.array([[.4122,.2119,.0883],[.5363,.6807,.2817],[.0514,.1074,.6300]]); m=np.cbrt(np.maximum(m,0))
    o=m@np.array([[.2105,1.9780,.0259],[.7936,-2.4286,.7828],[-.0041,.4506,-.8087]]); return o*np.array([1,CH,CH])*100
W=np.array([1.,0,0])
LAB=lab(RGB)
def near(c): return ((LAB[None]-np.atleast_2d(c)[:,None])**2).sum(2).argmin(1)
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def cost(px,pal,bg): # px n,3; pal colours 3; bg n,3 -> squared distance and which
    d=np.stack([((px-bg)**2).sum(1)]+[((px-LAB[p])**2).sum(1) for p in pal],1); return d.min(1),d.argmin(1)
def fit(img,np_,behind,mask=None,sw=16,sh=16,it=12,seed=0,dither=9,fixed=()):
    """img h,w,3; behind: colour number of every line. mask: False where nothing has to be shown. gives palettes, which one each square takes, and the picture as 0..3"""
    h,w,_=img.shape; L=lab(img); B=np.repeat(LAB[np.asarray(behind)][:,None],w,1); ny,nx=h//sh,w//sw; M=np.ones((h,w),bool) if mask is None else mask
    sq=[(y,x) for y in range(ny) for x in range(nx)]; P=[L[y*sh:y*sh+sh,x*sw:x*sw+sw].reshape(-1,3) for y,x in sq]; Q=[B[y*sh:y*sh+sh,x*sw:x*sw+sw].reshape(-1,3) for y,x in sq]; K=[M[y*sh:y*sh+sh,x*sw:x*sw+sw].reshape(-1) for y,x in sq]
    rng=np.random.default_rng(seed); feat=np.array([np.concatenate([p.mean(0),p.std(0)*1.0]) for p in P]); 
    best=None
    for tr in range(4):
        c=feat[rng.choice(len(sq),np_,replace=False)]
        for _ in range(10): a=((feat[:,None]-c[None])**2).sum(2).argmin(1); c=np.array([feat[a==k].mean(0) if (a==k).any() else feat[rng.integers(len(sq))] for k in range(np_)])
        pals=[None]*np_
        for t in range(it):
            for k in range(np_):
                i=np.where(a==k)[0]
                if len(i)==0: i=np.array([rng.integers(len(sq))])
                px=np.concatenate([P[j][K[j]] for j in i]); bg=np.concatenate([Q[j][K[j]] for j in i])
                if len(px)<4: pals[k]=pals[k] or [0,0,0]; continue
                if len(px)>3000: s=rng.choice(len(px),3000,replace=False); px=px[s]; bg=bg[s]
                cen=LAB[pals[k]].copy() if pals[k] is not None else px[rng.choice(len(px),3)]
                for _ in range(6):
                    d=np.stack([((px-bg)**2).sum(1)]+[((px-q)**2).sum(1) for q in cen],1); m=d.argmin(1)
                    for q in range(3):
                        if (m==q+1).any(): cen[q]=px[m==q+1].mean(0)
                        else: cen[q]=px[d.min(1).argmax()]
                pals[k]=list(near(cen))
            D=np.array([[ (cost(P[j],pals[k],Q[j])[0]*K[j]).sum() for k in range(np_)] for j in range(len(sq))]); n=D.argmin(1)
            if (n==a).all() and t>1: break
            a=n
        e=D.min(1).sum()
        if best is None or e<best[0]: best=(e,a.copy(),[list(map(int,p)) for p in pals])
    e,a,pals=best; o=np.zeros((h,w),np.uint8); dl=np.tile(BAY,(h//4+1,w//4+1))[:h,:w,None]*dither*W
    for (y,x),k in zip(sq,a): s=(slice(y*sh,y*sh+sh),slice(x*sw,x*sw+sw)); o[s]=cost((L[s]+dl[s]).reshape(-1,3),pals[k],B[s].reshape(-1,3))[1].reshape(sh,sw)
    o[~M]=0; return pals,a.reshape(ny,nx),o,(e/h/w)**.5
def view(pals,a,o,behind,sw=16,sh=16):
    h,w=o.shape; A=np.repeat(np.repeat(a,sh,0),sw,1); T=np.array([[0]+p for p in pals]); c=T[A,o]; c=np.where(o==0,np.asarray(behind)[:,None],c); return RGB[c].astype(np.uint8)
