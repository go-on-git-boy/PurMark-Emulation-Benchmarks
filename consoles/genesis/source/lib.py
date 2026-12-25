# lib.py : turns pictures into what the Genesis can show
import re,os,sys,math,subprocess,numpy as np
from PIL import Image
import logo
R=np.random.RandomState(7)
blob=bytearray(); H=['/* made by gen.py */']
def put(b):
    global blob
    b=bytes(b); 
    if len(blob)&1: blob.append(0)
    a=len(blob); blob.extend(b); return a
def arr(n,t,v): H.append(f"static const {t} {n}[]={{"+",".join(str(int(x)) for x in v)+"};")
def data(n,b): a=put(b); H.append(f"#define {n} (blob_+{a})"); H.append(f"#define {n}_SIZE {len(b)}")
# ---- colours: eight steps of red, green and blue
W=np.array([1.,1.35,.8]); LV=np.arange(8)*255/7
def snap(c): return np.clip(np.round(np.asarray(c,float)*7/255),0,7).astype(int)
def word(c): r,g,b=snap(c); return int(b)<<9|int(g)<<5|int(r)<<1
def pick15(px,n,seed=1,chroma=1.): # n colours that fit the points best, each one the console can make
    r=np.random.RandomState(seed); px=px.reshape(-1,3).astype(np.float32); px=px[r.randint(0,len(px),24000)] if len(px)>24000 else px
    c=[px[0]]; d=((px-c[0])**2*W).sum(1)
    for _ in range(n-1): c.append(px[int(np.argmax(d*(.3+.7*r.rand(len(px)))))]); d=np.minimum(d,((px-c[-1])**2*W).sum(1))
    c=np.array(c,np.float32)
    for it in range(14):
        q=np.argmin(((px[:,None]-c[None])**2*W).sum(2),1)
        for k in range(n):
            m=px[q==k]
            if len(m): c[k]=m.mean(0)
    # then every colour is tried against all 512 the console has: the eye minds a wrong tint more than a wrong brightness
    Y_=np.array([[.30,.59,.11],[1.0,-.84,-.16],[-.34,-.66,1.0]],np.float32).T; A=np.stack(np.meshgrid(LV,LV,LV,indexing='ij'),-1).reshape(-1,3).astype(np.float32)@Y_; q=px[r.randint(0,len(px),2500)]@Y_; D_=((q[:,None]-A[None])**2*np.array([1.,.8*chroma,.5*chroma],np.float32)).sum(2)
    ch=[int(np.argmin(((A-v@Y_)**2).sum(1))) for v in c]
    for it in range(3):
        for k in range(n):
            o=ch[:k]+ch[k+1:]; m=D_[:,o].min(1); g=np.minimum(D_,m[:,None]).sum(0); g[o]=1e30; ch[k]=int(np.argmin(g))
    return np.array([[LV[v//64],LV[v//8%8],LV[v%8]] for v in ch],float)
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
# ---- drawn for this console: where the master's pictures would turn into dots they become flat colours with clean edges, and figures get a dark rim
DOTS=0 if os.environ.get('PLAIN','1')=='1' else .3 # how much of the dots is left: only a narrow seam between two colours
def calm(p,times=2): # evens out hair, grain and noise, and keeps edges
    a=p[...,:3].astype(np.float32); m=p[...,3]>127 if p.shape[-1]==4 else np.ones(p.shape[:2],bool)
    for _ in range(times):
        A=np.pad(a,((1,1),(1,1),(0,0)),'edge'); M=np.pad(m,1); h,w=m.shape; q=np.stack([np.where(M[y:y+h,x:x+w,None],A[y:y+h,x:x+w],a) for y in range(3) for x in range(3)]); L=q@np.array([.3,.59,.11],np.float32); o=np.argsort(L,0)[3:6]; a=np.take_along_axis(q,o[...,None],0).mean(0)
    return np.dstack([a,np.where(m,255,0)]) if p.shape[-1]==4 else a
def alone_(i,keep=()): # a point whose neighbours are all different takes the colour most of them have
    P=np.pad(i,1,'edge'); h,w=i.shape; q=np.stack([P[y:y+h,x:x+w] for y in range(3) for x in range(3) if (y,x)!=(1,1)]); same=(q==i).sum(0); n=np.stack([(q==v).sum(0) for v in range(17)]); b=n.argmax(0); return np.where((same<=1)&(n.max(0)>=4)&(i>0)&(b>0),b,i)
def rim_(p,k=.45): # the outermost points of a figure are dark
    m=p[...,3]>127; M=np.pad(m,1); r=m&~(M[:-2,1:-1]&M[2:,1:-1]&M[1:-1,:-2]&M[1:-1,2:]); q=p.astype(np.float32).copy(); q[r,:3]*=k; return q
def near(rgb,pal,dith=0,x0=0,y0=0): # which colour of the list; dith: how strong the dots are
    h,w=rgb.shape[:2]; a=rgb[...,:3].astype(np.float32)
    dith*=DOTS
    if dith: a=a+(BAY[(np.arange(h)[:,None]+y0)%4,(np.arange(w)[None]+x0)%4]*dith)[...,None]
    return np.argmin(((a[:,:,None]-np.asarray(pal,np.float32)[None,None])**2*W).sum(3),2)
class Pal: # 15 colours: some fixed, the rest found
    def __init__(s,fixed=(),n=15): s.c=[list(map(float,LV[snap(c)])) for c in fixed]; s.n=n
    def fill(s,pics,n=None,chroma=1.):
        px=[p[...,:3][p[...,3]>127] if p.shape[-1]==4 else p.reshape(-1,3) for p in pics]; k=min(len(x) for x in px)*3+200; px=[x[R.randint(0,len(x),min(len(x),k))] for x in px]; a=len(s.c); s.c+=pick15(np.concatenate(px),(n or s.n-len(s.c)),chroma=chroma).tolist(); return a
    def words(s): return [0]+[word(c) for c in s.c]+[0]*(15-len(s.c))
def index(p,pal,first=0,last=None,dith=0,rim=0,times=0):
    if p.shape[-1]==4 and times: p=calm(p,times); p=rim_(p,rim) if rim else p
    i=near(p,pal.c[first:last],dith)+1+first; i=np.where(p[...,3]>127,i,0) if p.shape[-1]==4 else i; return alone_(i) if times else i
def pack(t): t=t.reshape(-1,8); return bytes((t[:,0::2]<<4|t[:,1::2]).astype(np.uint8).ravel())
# ---- things in front: cut into pieces of at most 4 by 4 squares, empty edges dropped
IM={}
def cutter(idx,tight,each,pcs): # counts only
    h,w=idx.shape; H8=(h+7)//8*8; W8=(w+7)//8*8; a=np.zeros((H8,W8),int); a[:h,:w]=idx; left=a.reshape(H8//8,8,W8//8,8).any((1,3)); R_,C_=left.shape; n=0
    while left.any():
        y=int(np.argmax(left.any(1))); x=int(np.argmax(left[y])); best=None
        for x0 in range(max(0,x-3),x+1):
            for m_ in range(x-x0+1,min(4,C_-x0)+1):
                for r_ in range(1,min(4,R_-y)+1):
                    g_=int(left[y:y+r_,x0:x0+m_].sum()); v_=g_*(1.+tight)-tight*m_*r_-each
                    if best is None or v_>best[0]: best=(v_,x0,m_,r_)
        _,x0,m,r=best; pcs.append((m,r)); n+=m*r; left[y:y+r,x0:x0+m]=False
    return n
def thing(name,idx,ax,ay,tight=1.5,each=3.,fit=0): # ax,ay: the point it is held at. fit: tries where the grid of squares lies best
    if fit:
        ys,xs=np.where(idx>0); y0,x0=ys.min(),xs.min(); idx=idx[y0:ys.max()+1,x0:xs.max()+1]; ax-=int(x0); ay-=int(y0); ys-=y0; xs-=x0; C_=[]
        for oy in range(8):
            for ox in range(8): C_.append((len(np.unique((ys+oy)//8*64+(xs+ox)//8)),oy,ox))
        C_.sort(); best_=None
        for n_,oy,ox in C_[:fit]:
            e=[]; k=cutter(np.pad(idx,((oy,0),(ox,0))),tight,each,e); v=len(e)*each+k
            if best_ is None or v<best_[0]: best_=(v,oy,ox)
        _,oy,ox=best_; idx=np.pad(idx,((oy,0),(ox,0))); ax+=ox; ay+=oy
    h,w=idx.shape; H8=(h+7)//8*8; W8=(w+7)//8*8; a=np.zeros((H8,W8),int); a[:h,:w]=idx; full=a.reshape(H8//8,8,W8//8,8).transpose(0,2,1,3).any((2,3)); out=[]; pcs=[]; n=0
    left=full.copy(); R_,C_=full.shape
    while left.any(): # the piece that begins at the first square that is still open, and holds most of them for its size
        y=int(np.argmax(left.any(1))); x=int(np.argmax(left[y])); best=None
        for x0 in range(max(0,x-3),x+1):
            for m_ in range(x-x0+1,min(4,C_-x0)+1):
                for r_ in range(1,min(4,R_-y)+1):
                    f=left[y:y+r_,x0:x0+m_]; g_=int(f.sum()); v_=g_*(1.+tight)-tight*m_*r_-each; v_=v_ if best is None or v_>best[0] else None
                    if v_ is not None: best=(v_,x0,m_,r_)
        _,x0,m,r=best; q=a[y*8:(y+r)*8,x0*8:(x0+m)*8]; out.append(q.reshape(r,8,m,8).transpose(2,0,1,3).reshape(-1,8)); pcs.append((x0*8-ax,y*8-ay,m,r,n)); n+=m*r; left[y:y+r,x0:x0+m]=False
    assert n and len(pcs)<41,name; d=pack(np.concatenate(out)); pc=lambda f:",".join("PC(%d,%d,%d,%d)"%(y,(m-1)<<2|(r-1),t,-(x+m*8) if f else x) for x,y,m,r,t in pcs)
    IM[name]=(len(pcs),n,put(d)); H.append(f"static const Pc {name}_p[]={{{pc(0)}}},{name}_q[]={{{pc(1)}}};"); return n
def ref(name): n,t,a=IM[name]; return f"{{{n},{t},blob_+{a},{name}_p,{name}_q}}"
def table(name,L): H.append(f"static const Img {name}[]={{"+",".join(ref(x) for x in L)+"};")
# ---- pictures behind: squares, every one once, also mirrored
class Squares:
    def __init__(s,base): s.b=base; s.d={}; s.t=[]
    def one(s,q):
        q=q.astype(np.uint8)
        for k,v in ((0,q),(0x800,q[:,::-1]),(0x1000,q[::-1]),(0x1800,q[::-1,::-1])):
            if v.tobytes() in s.d: return s.d[v.tobytes()]|k
        s.d[q.tobytes()]=s.b+len(s.t); s.t.append(q); return s.b+len(s.t)-1
    def alone(s,q): s.t.append(q.astype(np.uint8)); return s.b+len(s.t)-1 # never shared: its content is changed later
    def map(s,idx,pal=0): h,w=idx.shape; return np.array([[s.one(idx[y:y+8,x:x+8])|(pal if np.isscalar(pal) else int(pal[y//8,x//8]))<<13 for x in range(0,w,8)] for y in range(0,h,8)])
    def bytes(s): return b"".join(pack(q) for q in s.t)
def fewer(s,maps,n,pal): # squares that look nearly alike become one, until n are left. The clear points have to be the same
    P=np.zeros((16,3)); P[1:1+len(pal.c)]=pal.c; Y=np.array([[.30,.59,.11],[1.0,-.84,-.16],[-.34,-.66,1.0]]).T; T_=np.array(s.t); N=len(T_)
    def feat(t): # what the eye sees: the colours of 2x2 points, and a little of every point
        q=P[t]@Y*np.array([1,.8,.5])/16; b=(q[:,::2,::2]+q[:,1::2,::2]+q[:,::2,1::2]+q[:,1::2,1::2])/4; return np.concatenate([b.reshape(len(t),-1)*2,q.reshape(len(t),-1)*.25,(t==0).reshape(len(t),-1)*90.],1).astype(np.float32)
    F=feat(T_); fl=[(0,T_),(0x800,T_[:,:,::-1]),(0x1000,T_[:,::-1]),(0x1800,T_[:,::-1,::-1])]; D=[]
    for k,t in fl: G=feat(t); D.append((F**2).sum(1)[:,None]+(G**2).sum(1)[None]-2*F@G.T) # D[k][i,j]: i shown as j turned by k
    D=np.stack(D); K=D.argmin(0); D=D.min(0); use=np.zeros(N)
    for m in maps: np.add.at(use,(np.asarray(m).ravel()&0x7FF)-s.b,1)
    live=np.ones(N,bool); to=np.arange(N); np.fill_diagonal(D,1e30); cost=D*np.maximum(use,.5)[:,None]; left=N
    while left>n:
        i,j=np.unravel_index(np.argmin(cost),cost.shape); q=np.where(to==i)[0]; to[q]=j; use[j]+=use[i]; live[i]=False; cost[i]=1e30; cost[:,i]=1e30; o=np.isfinite(cost[j])&(cost[j]<1e29); cost[j,o]=D[j,o]*use[j]; left-=1
    new=np.cumsum(live)-1; out=[]
    for m in maps:
        a=np.asarray(m); i=(a&0x7FF)-s.b; j=to[i]; k=np.where(i==j,0,K[i,j]*0x800); out.append((a&~0x7FF)^k|(new[j]+s.b))
    s.t=[t for t,l in zip(s.t,live) if l]; s.d={}; return out
def thin(s,m,groups): # the same for squares that belong to different lists of colours. groups: (where, list, how many)
    out=np.array(m); T_=[]; b=s.b
    for where,pal,n in groups:
        u=np.unique((m[where]&0x7FF)-b); q=Squares(b+len(T_)); q.t=[s.t[i] for i in u]; r=np.where(where,(m&~0x7FF)|(np.searchsorted(u,np.clip((m&0x7FF)-b,0,u.max()))+q.b),q.b); r,=fewer(q,[r],n,pal) if n<len(q.t) else (r,); out[where]=r[where]; T_+=q.t
    s.t=T_; s.d={}; return out
def words(m): return np.asarray(m).astype('>u2').tobytes()
def many(rgb,pals,dith=22): # every square takes the list of colours that suits it best. pals: number -> (Pal, first, last)
    h,w=rgb.shape[:2]; I={}; E={}
    for k,(p,a,b) in pals.items(): i=near(rgb,p.c[a:b],dith); e=((np.asarray(p.c[a:b])[i]-rgb[...,:3])**2*W).sum(2); I[k]=i+1+a; E[k]=e.reshape(h//8,8,w//8,8).sum((1,3))
    ks=list(pals); best=np.argmin(np.stack([E[k] for k in ks]),0); idx=np.zeros((h,w),int); pm=np.array(ks)[best]
    for n,k in enumerate(ks): idx=np.where(np.kron(best==n,np.ones((8,8),bool)),I[k],idx)
    return idx,pm
def over(bg,p,x,y): # lays a picture with clear parts on another
    h,w=p.shape[:2]; X0,Y0=max(0,x),max(0,y); X1,Y1=min(bg.shape[1],x+w),min(bg.shape[0],y+h); q=p[Y0-y:Y1-y,X0-x:X1-x]; a=q[...,3:].astype(float)/255; bg[Y0:Y1,X0:X1]=bg[Y0:Y1,X0:X1]*(1-a)+q[...,:3]*a
def grad(h,w,L): # colours from top to bottom
    y=np.linspace(0,1,h); a=np.array([[np.interp(v,[l[0] for l in L],[l[1][c] for l in L]) for c in range(3)] for v in y]); return np.repeat(a[:,None],w,1)
def hx(s): return [int(s[i:i+2],16) for i in (0,2,4)]
def noise(w,h,px,py,seed):
    r=np.random.RandomState(seed).rand(py,px); y,x=np.mgrid[0:h,0:w]; a=x*px/w; b=y*py/h; i=a.astype(int); j=b.astype(int); a=a-i; b=b-j; a=a*a*(3-2*a); b=b*b*(3-2*b); g=lambda p,q:r[q%py,p%px]
    return (g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b
def dbl(a,k): return np.asarray(Image.fromarray(a).resize((round(a.shape[1]*k),round(a.shape[0]*k)),Image.BICUBIC))
def pals(name,L): data(name,words([w for p in L for w in (p.words() if p else [0]*16)]))
WIRE=[hx(c) for c in ('DBDBDB','B6B6B6','6D6D92','FFDB49','DB9224','926D00')] # the strings: steel and gold

os.environ.setdefault('PLAIN','1'); sys.path.insert(0,os.environ.get('REF',os.path.join(os.path.dirname(os.path.abspath(__file__)),'render'))); import cut
def rgba(a,cover=127): return a # height x width x 4
def solid_(p,t=110): q=p.copy(); q[...,3]=np.where(p[...,3]>t,255,0); return q # a point is there or not
def cap(p): ys,xs=np.where(p[...,3]>127); return (xs.min(),ys.min(),xs.max()+1,ys.max()+1) if len(xs) else (0,0,1,1)
def longs(a): return np.asarray(a).astype('>i4').tobytes()
def shorts(a): return np.asarray(a).astype('>i2').tobytes()
def sin1(x): return math.sin(x*2*math.pi)
def cos1(x): return math.cos(x*2*math.pi)
def cut_hash(x,y): h=(x*374761393+y*668265263)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536
def near_(rgb,p,dith): return near(rgb,p.c,dith)+1
def bg_at(bg,shape): o=np.zeros((shape[0],shape[1],3)); o[:bg.shape[0]]=bg; o[bg.shape[0]:]=bg[-1:]; return o
def put_camera(name,cam): # for x, y, z in 64ths of a unit: X = (a x + b y + c z)/64/64 + d, depth the same with 16384. Three long numbers and nine short ones
    o=b''
    for v in cam:
        rx=[a/2 for a in v[:4]]; ry=[a*224/480 for a in v[4:8]]; o+=shorts([round(a*64) for a in rx[:3]]+[round(a*64) for a in ry[:3]]+[round(a*16384) for a in v[8:11]]+[0])+longs([round(rx[3]*4096),round(ry[3]*4096),round(v[11]*1048576)])
    data(name,o)
def noise_(x,y,m): # the master's own noise
    i=np.floor(x).astype(int); j=np.floor(y).astype(int); a=x-i; b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b)
    T=np.array([[cut_hash(p,q) for p in range(m)] for q in range(m)]); h=lambda p,q:T[q&(m-1),p&(m-1)]
    return (h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b
def tongue(): # its picture of leather, tongue and gums
    y,x=np.mgrid[0:256,0:256].astype(float); n=noise_(x/16,y/16,16)*.5+noise_(x/4,y/4,64)*.5; k=np.abs(noise_(x/8+3,y/8,32)-noise_(x/8,y/8+7,32)); k=np.where(k<.03,.74,np.where(k<.06,.86,.92))*(.8+n*.32); return np.clip(np.stack([k*1.02,k*.58,k*.64],-1),0,1)*255
