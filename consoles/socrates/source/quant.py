"""quant.py: a scene of the Dreamcast version -> for each line 8 colours of its own, and every picture in the 16 colours of its lines.
The console has no dark reds, browns and blues, so these are mixed from two colours in a fine fixed pattern"""
import sys,os; sys.path.insert(0,os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools')); import make as M,numpy as np; from pal import *
K_=int(os.environ.get('SCENE','9')); W,H=240,200; STEPS=[int(x) for x in os.environ.get('STEPS','6 6 5 5').split()]; LAM=float(os.environ.get('LAM','.035')); STAY=float(os.environ.get('STAY','.012')); AB=float(os.environ.get('AB',{0:'.15',1:'.3'}.get(K_,'.6'))); CW=float(os.environ.get('CW',{0:'2.4',1:'2.6',2:'3.5',3:'3.5'}.get(K_,'2')))
def bins(a): return ((a[...,0]>>3).astype(np.int32)<<10)|((a[...,1]>>3).astype(np.int32)<<5)|(a[...,2]>>3)
_v=np.arange(32768); _C=np.stack([(_v>>10)*8+4,(_v>>5&31)*8+4,(_v&31)*8+4],1); _C[0]=0; _L=lab(_C).astype(np.float32)
lin=lambda c:np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92); gam=lambda c:np.where(c>.0031308,1.055*c**(1/2.4)-.055,12.92*c)
# colours that are worth trying: no two that look the same
CAND=[]
for c in FIX+[n for n in range(256) if n not in FIX]:
    if all(((LAB[c]-LAB[d])**2).sum()>16 for d in CAND): CAND.append(c)
NC=len(CAND); R_=lin(PAL[CAND]/255.); F_=(0,1,2,3) # quarters of the second colour
MIX=np.stack([lab(gam((R_[:,None]*(4-f)+R_[None]*f)/4)*255) for f in F_],2).astype(np.float32)      # a,b,f,3
CON=np.stack([(LAB[CAND][:,None]-LAB[CAND][None])[...,0]**2*LAM*(0,.9,.8,.9)[f]+((LAB[CAND][:,None]-LAB[CAND][None])[...,1:]**2).sum(2)*LAM*AB*(0,1,1,1)[f] for f in F_],2).astype(np.float32); WL=np.array([1,CW,CW],np.float32)
def table(u): # best error for every pair of colours: u,a,b
    t=np.full((len(u),NC,NC),np.inf,np.float32)
    for f in F_[:3]: # 3 quarters = the other way round
        e=((_L[u][:,None,None]-MIX[None,:,:,f])**2*WL).sum(3)+CON[None,:,:,f]; np.minimum(t,e,out=t)
    return np.minimum(t,t.transpose(0,2,1))
FI=list(range(8))
def lines(b,win=3,pw=float(os.environ.get('PW','.9' if K_==0 else '.75'))):
    h=b.shape[1]; hist=[np.bincount(b[:,y].ravel(),minlength=32768).astype(np.float32) for y in range(h)]; P=np.zeros((h,8),int); S=None
    for y in range(0,h,2): # two lines share their colours
        q=sum(hist[y+d]*(1.,1.,.5,.25)[abs(d-(d>0))] for d in range(-win+1,win+1) if 0<=y+d<h); u=np.argsort(-q)[:200]; u=u[q[u]>0]; w=q[u]**pw; T=table(u)*w[:,None,None]
        def best(I): return T[:,I][:,:,I].min((1,2))
        def add(I): # cost of adding each colour to I
            m=best(I); e=np.minimum(T[:,I].min(1),T[:,np.arange(NC),np.arange(NC)]); return np.minimum(m[:,None],e).sum(0)
        if S is None:
            S=[]
            for _ in range(8): S.append(int(add(FI+S).argmin()))
        cur=best(FI+S).sum()
        for r in range(4):
            ch=False
            for i in range(8):
                e=add(FI+S[:i]+S[i+1:]); c=int(e.argmin())
                if e[c]<cur*(1-STAY): S[i]=c; cur=e[c]; ch=True
            if not ch: break
        P[y:y+2]=[CAND[i] for i in S]
    return P
IDX={c:i for i,c in enumerate(CAND)}
def nearest(b,P,flat=None):
    n,h,w=b.shape; o=np.zeros(b.shape,np.uint8); X=np.arange(w)
    for y in range(h):
        I=[IDX[c] for c in FIX+list(P[y])]; u,i=np.unique(b[:,y],return_inverse=True); i=i.reshape(n,w)
        e=np.stack([((_L[u][:,None,None]-MIX[I][:,I][None,:,:,f])**2*WL).sum(3)+CON[I][:,I][None,:,:,f] for f in F_[:3]],3).reshape(len(u),-1); k=e.argmin(1); A,B,Fq=k//48,k//3%16,k%3
        thr=np.array([[0,2],[3,1]])[y&1][X&1]; o[:,y]=np.where(thr[None]<Fq[i],B[i],A[i])
    return o
def show(o,P): F=np.concatenate([np.tile(FIX,(len(P),1)),P],1); return PAL[F[np.arange(len(P))[:,None],o]]
def opened(m): # only spots of 2 by 2 and more
    e=m[:,1:,1:]&m[:,:-1,1:]&m[:,1:,:-1]&m[:,:-1,:-1]; o=np.zeros_like(m); o[:,1:,1:]|=e; o[:,:-1,1:]|=e; o[:,1:,:-1]|=e; o[:,:-1,:-1]|=e; return o
def settle(a,span=0,lim=40):
    """what only trembles by less than a point stands still: the usual colour of the place, unless a spot of 2 by 2 points really differs"""
    n=len(a); o=a.copy(); w=span or n
    for s in range(0,n,w//2 if span else n):
        e=min(n,s+(w//2 if span else n)); c=a[max(0,s-w//4):e+w//4] if span else a; m=np.median(c[::2],0).astype(np.uint8); r=c[len(c)//2]; m=np.where(opened((np.abs(r.astype(int)-m).sum(2)>lim)[None])[0][...,None],m,r); d=np.abs(a[s:e].astype(int)-m).sum(3)>lim; k=opened(d); o[s:e]=np.where(k[...,None],a[s:e],m)
    return o
def strings():
    """where the strings hang: found at 4 times the size, so that they don't break into dots"""
    os.environ['PLAIN']='1'; sys.path.insert(0,os.environ.get('RENDER') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sg1000/source')); from master import shot
    a=shot(0,0,W*4,H*4,1<<4,shadow=0,NOBITS=1,INK=99,LOOPK=2,CT=1,SHAKE=0,GT=2,ET=2)[...,3]>127; n=a.reshape(H,4,W,4).sum((1,3)); m=n>=2; m[int(H*.4):int(H*.62),int(W*.67):int(W*.86)]=0; l,r,u,d=np.roll(n,1,1),np.roll(n,-1,1),np.roll(n,1,0),np.roll(n,-1,0); return m&~((np.maximum(u,d)>=2)&((l>n)|(r>=n)&(r>n)))
CAM=os.environ.get('CAM','still moves still still').split() # the camera of the Dreamcast version moves a little in FLIGHT, CROWD and BATTLE too: too much for this console
def scene(k,cam='moves',every=None):
    every=every or STEPS[k]
    L=dict(screen=dict(size=[W,H]),show=dict(camera=cam,draw=dict(SHAKE=0)),name='X'); s=list(range(0,600,every)); a=M.render(L,k,s)
    if k==0:
        t=a[:,:118].astype(int); b=np.median(t[::2],0); a[:,:118]=settle(a[:,:118]); s_=strings()[:118]
        for i in range(len(a)): a[i,:118][s_&(b[...,0]>b[...,1]+30)&(np.abs(a[i,:118]-b).sum(2)<60)]=(52,14,36) # the strings from the sky as whole lines
    elif cam=='still': a=settle(a)
    M.bar(a,s,W,H); return a
if __name__=='__main__':
    from PIL import Image
    from concurrent.futures import ProcessPoolExecutor as X
    k=int(sys.argv[1]); a=scene(k,CAM[k]); b=bins(a); P=lines(b); o=nearest(b,P); np.savez_compressed(f'q{k}.npz',o=o,P=P); z=o[...,::2]|o[...,1::2]<<4; print(k,'bytes changed, two pictures back',int((z[2:]!=z[:-2]).sum((1,2)).mean()),flush=True)
