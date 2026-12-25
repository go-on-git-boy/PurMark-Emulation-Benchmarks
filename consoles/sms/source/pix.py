# pix.py : from pictures with all colours to what the console has: 16 colours for a square of 8 by 8, few of them different
import numpy as np,os
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); REN=os.environ.get('REN',HERE+'/ren')
BAY=(np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])+.5)/64-.5
_c={}
def ren(n):
    if n not in _c: a=np.asarray(Image.open(f'{REN}/{n}.png').convert('RGBA')).astype(np.float32)/255; a=a.copy(); a[...,:3]*=a[...,3:]; _c[n]=a
    return _c[n]
def crop(n):
    a=ren(n); ys=np.where(a[...,3].max(1)>.1)[0]; xs=np.where(a[...,3].max(0)>.1)[0]; return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def size(a,w,h): # premultiplied RGBA to w by h, by areas
    H,W=a.shape[:2]; o=a
    f=lambda c: np.asarray(Image.fromarray(c).resize((w,h),Image.BOX if w<W else Image.BILINEAR))
    return np.stack([f(np.ascontiguousarray(o[...,k])) for k in range(4)],2)
def canvas(w,h,c=None): a=np.zeros((h,w,4),np.float32); 
def new(w,h,c=None):
    a=np.zeros((h,w,4),np.float32)
    if c is not None: a[...,:3]=np.array(rgb(c)); a[...,3]=1
    return a
def rgb(c): return [((c>>16)&255)/255,((c>>8)&255)/255,(c&255)/255] if isinstance(c,int) else list(c)
def over(a,b,x,y): # b on a
    x,y=int(round(x)),int(round(y)); H,W=a.shape[:2]; h,w=b.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return a
    s=b[y0-y:y1-y,x0-x:x1-x]; a[y0:y1,x0:x1]=s+a[y0:y1,x0:x1]*(1-s[...,3:]); return a
def tone(a,gain=1.,gamma=1.,sat=1.,add=0):
    o=a.copy(); al=np.maximum(o[...,3:],1e-4); c=np.clip(o[...,:3]/al,0,1); l=c.mean(2,keepdims=True); c=np.clip(l+(c-l)*sat,0,1); c=np.clip(c**gamma*gain+add,0,1); o[...,:3]=c*o[...,3:]; return o
def outline(a,c=0x100008,th=.45): # a dark line round it, one point wide; the picture needs an empty edge
    m=a[...,3]>th; g=m.copy(); g[1:]|=m[:-1]; g[:-1]|=m[1:]; g[:,1:]|=m[:,:-1]; g[:,:-1]|=m[:,1:]; o=a.copy(); al=np.maximum(o[...,3:],1e-3); o[...,:3]=np.where(m[...,None],o[...,:3]/al,np.array(rgb(c))); o[...,3]=g; o[...,:3]*=o[...,3:]; return o
def fit(n,w,h,l=0,ln=True,flip=0,dy=0,**k): # a render into a box, standing on its lower edge
    a=crop(n) if isinstance(n,str) else n; H,W=a.shape[:2]; e=1 if ln else 0; s=min((w-2*e)/W,(h-e)/H); nw,nh=max(1,round(W*s)),max(1,round(H*s)); b=tone(size(a,nw,nh),**k)
    if flip: b=b[:,::-1]
    o=new(w,h); over(o,b,(w-nw)//2,h-nh-dy); return outline(o) if ln else o
LV=4
def snap(c,gg): n=15 if gg else 3; return np.round(np.clip(c,0,1)*n)/n
W3=np.array([.30,.50,.20])*3
def dist(p,q): # p: n,3  q: m,3
    d=p[:,None]-q[None]; return (d*d*W3).sum(2)+2.*((d*W3/3).sum(2))**2
def palette(pics,n,gg,fixed=(),weights=None,first=None):
    """the n colours of the console that fit these pictures best. fixed: some that have to be there"""
    P=[]; Wt=[]
    for i,a in enumerate(pics):
        a=a.reshape(-1,a.shape[-1]); q=a[a[:,3]>.5]; q=q[:,:3]/q[:,3:]; r=np.random.RandomState(i); q=q[r.permutation(len(q))[:1500]]; P.append(q); Wt.append(np.full(len(q),(weights[i] if weights else 1)/len(q)))
    P=np.concatenate(P); Wt=np.concatenate(Wt); R=[list(snap(np.array(rgb(c)),gg)) for c in fixed]
    if gg:
        g=snap(P,1); C=np.unique(g,axis=0)
        if len(C)>700: C=C[np.random.RandomState(1).permutation(len(C))[:700]]
    else: v=np.arange(4)/3; C=np.stack(np.meshgrid(v,v,v,indexing='ij'),3).reshape(-1,3)
    D=dist(P,C); best=dist(P,np.array(R)).min(1) if R else np.full(len(P),9.)
    while len(R)<n: k=int((np.minimum(best[:,None],D)*Wt[:,None]).sum(0).argmin()); R.append(list(C[k])); best=np.minimum(best,D[:,k])
    # change one for a better one until nothing gets better
    f=len(fixed); 
    for _ in range(3):
        for i in range(f,n):
            o=dist(P,np.array(R[:i]+R[i+1:])).min(1); k=int((np.minimum(o[:,None],D)*Wt[:,None]).sum(0).argmin()); R[i]=list(C[k])
    return np.array(R)
def quant(a,pal,base=0,dither=.12,clear=0,only=None):
    """numbers of the colours in pal (n,3). Where nothing is: 0. base: number of the first"""
    h,w=a.shape[:2]; al=a[...,3]; c=a[...,:3]/np.maximum(al[...,None],1e-3); b=np.tile(BAY,(h//8+1,w//8+1))[:h,:w,None]*dither; r=np.empty((h,w),int)
    d=dist((c+b).reshape(-1,3),pal); 
    if only is not None: m=np.full(len(pal),9.); m[list(only)]=0; d=d+m
    r=d.argmin(1).reshape(h,w)+base; r[al<.5]=clear; return r.astype(np.uint8)
def look(ix,pal,z=3): return Image.fromarray((np.array(pal)[ix]*255).astype('u1')).resize((ix.shape[1]*z,ix.shape[0]*z),Image.NEAREST)
def code(t): # 8 by 8 numbers -> 32 bytes
    W8=np.array([128,64,32,16,8,4,2,1]); return np.stack([((t>>k&1)*W8).sum(1) for k in range(4)],1).astype('u1').tobytes()
def cells(a): h,w=a.shape; return a.reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,8,8)
def pairs(a): # things in front, 8 by 16 each: rows of them
    h,w=a.shape; return b"".join(code(a[y+k:y+k+8,x:x+8]) for y in range(0,h,16) for x in range(0,w,8) for k in (0,8))
def few(C,n,pal,sign=''):
    """squares C to at most n different ones: mirrored ones count as the same, then the most alike are made the same. Gives the squares and for each place its number with the bits for mirroring"""
    U=[]; idx=[]; key={}; cnt=[]
    for c in C:
        hit=None
        for f,t in ((0,c),(2,c[:,::-1]),(4,c[::-1]),(6,c[::-1,::-1])):
            k=t.tobytes()
            if k in key: hit=(key[k],f); break
        if hit is None: key[c.tobytes()]=len(U); hit=(len(U),0); U.append(c); cnt.append(0)
        idx.append(hit); cnt[hit[0]]+=1
    U=np.array(U); m=len(U); full=m; cnt=np.array(cnt,float); pal=np.array(pal)
    if m>n:
        col=pal[np.minimum(U,len(pal)-1)]; V=[col,col[:,:,::-1],col[:,::-1],col[:,::-1,::-1]]; f2=lambda q: np.concatenate([q.reshape(m,-1)*.6,(q.reshape(m,4,2,4,2,3).mean((2,4))).reshape(m,-1)*2.2],1)
        A=f2(V[0]); D=np.stack([((A*A).sum(1)[:,None]+(f2(v)**2).sum(1)[None]-2*A@f2(v).T) for v in V]); how=D.argmin(0); D=D.min(0); np.fill_diagonal(D,1e9); to=np.arange(m); fl=np.zeros(m,int); live=np.ones(m,bool)
        while live.sum()>n:
            K=D*np.minimum(cnt[:,None],cnt[None]); K[~live]=1e12; K[:,~live]=1e12; i,j=divmod(int(K.argmin()),m)
            if cnt[i]<cnt[j]: i,j=j,i
            g=how[i,j]; who=to==j; to[who]=i; fl[who]^=g; cnt[i]+=cnt[j]; live[j]=False
        nw=np.cumsum(live)-1; B=[0,2,4,6]; idx=[(int(nw[to[k]]),f^B[fl[k]]) for k,f in idx]; U=U[live]
    print(f"   {sign:8s} squares {len(C)}, different {full}, kept {len(U)}"); return U,np.array([k|f<<8 for k,f in idx])
def rebuild(U,ix,w): # what it looks like then
    o=[]
    for v in ix: t=U[v&511]; t=t[:,::-1] if v&0x200 else t; o.append(t[::-1] if v&0x400 else t)
    o=np.array(o); h=len(o)//w; return o.reshape(h,w,8,8).transpose(0,2,1,3).reshape(h*8,w*8)
