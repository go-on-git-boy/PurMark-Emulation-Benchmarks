# scenes.py : the four scenes, taken from the pictures of the Dreamcast game (master.npz, see film.py). Part of gen.py
from film import *
D=np.load("master.npz"); Z4=np.zeros((240,256,4),np.uint8); BG=0x0F
rgba=lambda a:np.dstack([a,np.zeros(a.shape[:2])]) if a.shape[2]==3 else a
def lay(*n): # layers over each other, from black
    a=np.zeros((240,D[n[0]].shape[1],3)); 
    for k in n: a=over(rgba(a),D[k])
    return a
def cell(m): h,w=m.shape; return m.reshape(h//16,16,w//16,16).mean((1,3))
cell_=lambda m:cell(m*1.)
def attr(A): # for one page: sets of each square of 16 -> 64 bytes
    A=np.vstack([A,np.zeros((16-len(A),16),int)]) if len(A)<16 else A[:16]; return [int(A[y,x]|A[y,x+1]<<2|A[y+1,x]<<4|A[y+1,x+1]<<6) for y in range(0,16,2) for x in range(0,16,2)]
def up(a,n): return np.vstack([a[n:],np.repeat(a[-1:],n,0)]) if n>=0 else np.vstack([np.zeros_like(a[:-n]),a[:n]])
FILMS=[] # maps that change while a scene runs: kept in the program's memory, FILM.bin
LUM=np.array([0,1.1,2,3.])
def dist(A,B): # how different two lists of cells are: (a,b)
    F=LUM[A].reshape(len(A),64); G=LUM[B].reshape(len(B),64); b=lambda f:f.reshape(-1,2,4,2,4).mean((2,4)).reshape(-1,4)
    d=lambda x,y:(x*x).sum(1)[:,None]+(y*y).sum(1)[None]-2*x@y.T
    return d(F,G)+48*d(b(F),b(G))
def limit(C,n,weight=None):
    """cells C (m,8,8) to at most n; the most alike share one. Gives pieces and the number of each"""
    U,inv,cnt=np.unique(C.reshape(len(C),64),axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); U=U.reshape(-1,8,8); m=len(U); full=m; to=np.arange(m); live=np.ones(m,bool); c=cnt.astype(float)
    if m>n:
        Q=dist(U,U); np.fill_diagonal(Q,1e9)
        while live.sum()>n:
            K=Q*np.minimum(c[:,None],c[None]); K[~live]=1e12; K[:,~live]=1e12; i,j=divmod(int(K.argmin()),m); 
            if c[i]<c[j]: i,j=j,i
            to[to==j]=i; c[i]+=c[j]; live[j]=False
    new=np.cumsum(live)-1; return U[live],new[to[inv]],full
# ---- FLIGHT: the chain of cats. 23 rows are a film, the 48 lines below move by themselves
NCH=int(os.environ.get("NCH",26)); FROWS=24; P_F=[(0x04,0x05,0x25),(0x25,0x05,0x27),(0x25,0x05,0x00),(0x25,0x05,0x10)]
def tint(a,g): return tone(a,g)
fb=up(tone(D["fl_bg"][...,:3],.92,1,1.35),16) # redder than it is: black between the points takes that away again
w_=np.pad(fb,((0,0),(48,48),(0,0)),"edge"); w_=np.stack([w_[:,i:i+256] for i in range(0,97,4)]).mean(0); y_=np.clip((np.arange(240)-122)/8,0,1)[:,None,None]; fb=fb*y_+w_*(1-y_); fq=fit(fb,[BG]+list(P_F[0]),.05)[0][:FROWS*8]
S0,ix0,n0=limit(cells(fq),64); print("   sky",n0,"->",len(S0),file=sys.stderr); fq=S0[ix0].reshape(FROWS,32,8,8).transpose(0,2,1,3).reshape(FROWS*8,256)
def chain(i):
    c=D[f"fl_chain{int(i*32/NCH+.5*32/NCH)}"]; c=np.vstack([c[16:],np.zeros((16,256,4),np.uint8)]); a=c[...,3]>100; m=np.clip(over(rgba(fb),np.dstack([np.clip(c[...,:3]*1.15,0,255),c[...,3:]])),0,255); r,g,b=[c[...,k].astype(float) for k in range(3)]
    lum=(r+g+b)/3; red=(r>1.7*g)&(r>70); org=a&~red&(r>1.7*b)&(r>60); wht=a&~red&~org&(lum>112); gry=a&~red&~org&~wht
    A=np.zeros((15,16),int); n=np.stack([cell(x*1.) for x in (org*1.1,gry,wht*1.3)],2); A=np.where(cell(a*1.)>.10,1+n.argmax(2),0); A[(n.sum(2)<.03)&(cell(a*1.)>.1)]=2
    K=np.kron(A,np.ones((16,16),int)); o=np.zeros((240,256),np.uint8); cat=a&~red # its fur in the two colours of the set, everything else there black and pink
    for j in (1,2,3): f=np.array([0,3])[fit(m,[BG,P_F[j][2]],.05)[0]]; p=fit(m,[BG,0x25,0x05],.05)[0]; o=np.where(K==j,np.where(cat&(~org|(j==1)),f,p),o)
    o=np.where(K>0,o,np.vstack([fq,np.zeros((240-len(fq),256),np.uint8)]))[:FROWS*8].astype(np.uint8); k=K[:FROWS*8]>0
    C=cells(o); on=cells(k).any((1,2)); T,ix,n=limit(C[on],192); M=ix0.copy(); M[on]=64+ix; return o,A,T,M,n
CHN=[chain(i) for i in range(NCH)]; print("   chain",[c[4] for c in CHN],file=sys.stderr)
# the land: two pictures of 512 points, light and dark; every line takes the one that its distance asks for
def land(dark):
    r=np.random.RandomState(5+dark); p=np.full((48,512),2,np.uint8); src=D["fl_bg"][...,:3].astype(float).mean(2)[184:232]; n=src-np.vstack([src[:1],src[:-1]]); n=np.hstack([n,n[:,::-1]]); th=np.tile(B4,(12,128))/16+1/32
    v=(.80 if not dark else .58)+n*.02+r.rand(48,512)*.05-.025; p[v>th]=3; return p
LAND=[land(0),land(1)]
# ---- RACE: the road between teeth, 512 points wide, straight: the lines are moved. 120 lines from the horizon on
RSH=13; RTOP=120; NRD=3; P_R=[(0x04,0x05,0x25),(0x04,0x25,0x36),(0x05,0x37,0x04),(0x25,0x36,0x1B)]
skyrow=D['rsky'][:100,20:100,:3].mean(1); skyrow=np.vstack([np.repeat(skyrow[:1],RSH,0),skyrow,np.repeat(skyrow[-1:],240,0)])[:240]
def road(i):
    r=D[f"road{i}"].astype(float); r=np.vstack([np.zeros((RSH,512,4)),r[:240-RSH]]); a=r[...,3]>128; y=np.arange(240)[:,None]; m=over(rgba(np.repeat(skyrow[:,None],512,1)),r); w=((m[...,0]>1.45*m[...,1])&a)[...,None]; m=np.where(w,tone(m,1.,1,1.35),tone(m,1.1))
    q=(r[...,0]>r[...,1]*1.55); t=a&~q; fx=np.where(cell_(t)>.16,2,0); fx[cell_(a)<.06]=0; return m,fx,a
RM=[road(i) for i in range(NRD)]; RF=np.where((RM[0][1]==2)|(RM[1][1]==2)|(RM[2][1]==2),2,np.max([x[1] for x in RM],0)) # one set for each square in all three
def night(o,m,sky,A): # where the sky is only black and purple are used, in every set of colours
    f=fit(m,[BG,0x04],.05)[0]; K=np.kron(A,np.ones((16,16),int))[:o.shape[0]]; return np.where(sky[:len(o)],f*np.array([1,1,3,0])[K],o).astype(np.uint8)
# ---- a part of the picture with 256 pieces of its own: rows a to b of all frames F. Its first row takes only pieces 0 to 127 (start.s changes those two banks first). What doesn't change stands in banks that all frames share
def part(name,F,a,b,tol=0):
    C=np.stack([cells(f[a*8:b*8]) for f in F],1).copy(); m=len(C); n=len(F) # (cell, frame, 8, 8)
    for i in range(m):
        if n>1 and max((C[i,k]!=C[i,0]).sum() for k in range(n))<=tol: C[i]=C[i,:1]
    still=np.array([all((C[i,k]==C[i,0]).all() for k in range(n)) for i in range(m)]); nd=int(np.ceil(len(np.unique(C[~still].reshape((~still).sum(),-1),axis=0))/64)) if (~still).any() else 0
    nd=min(nd,4); ns=4-nd; print("   ",name,"changing cells",(~still).sum(),"banks",nd,file=sys.stderr)
    def lim(X,k): # the most alike become one, over all frames
        U,inv,c=np.unique(X.reshape(len(X),-1),axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); full=len(U); V=U.reshape(full,-1,8,8); Q=sum(dist(V[:,j],V[:,j]) for j in range(V.shape[1])); np.fill_diagonal(Q,1e9); to=np.arange(full); live=np.ones(full,bool); c=c.astype(float)
        while live.sum()>k:
            K=Q*np.minimum(c[:,None],c[None]); K[~live]=1e12; K[:,~live]=1e12; i,j=divmod(int(K.argmin()),full); i,j=(i,j) if c[i]>=c[j] else (j,i); to[to==j]=i; c[i]+=c[j]; live[j]=False
        new=np.cumsum(live)-1; print("       ",full,"->",int(live.sum()),file=sys.stderr); return V[live],new[to[inv]]
    M=np.zeros(m,int); B=[[] for _ in F]; sb=[]
    if ns:
        T,ix=lim(C[still][:,:1],ns*64); T=T[:,0]; first=np.unique(ix[np.nonzero(still)[0]<32]); order=list(first)+[i for i in range(len(T)) if i not in set(first)]; pos=np.empty(len(T),int); pos[order]=np.arange(len(T)); assert len(first)<=128
        T=T[order]; M[still]=pos[ix]; bank(name,b"".join(code(t) for t in T)+bytes(ns*1024-len(T)*16)); sb=[BANK[name]+i for i in range(ns)]
    if nd:
        T,ix=lim(C[~still],nd*64); assert ns>=2 or (ix[np.nonzero(~still)[0]<32]<(2-ns)*64).all() or not (~still[:32]).any() or ns>=2; M[~still]=ns*64+ix; bank(name+"_x",b"".join(b"".join(code(t) for t in T[:,k])+bytes(nd*1024-len(T)*16) for k in range(n)))
        assert (M[:32]<128).all() or a<2 or print('FIRST ROW',M[:32]),(name,"first row")
    BK=[sb+[BANK[name+"_x"]+k*nd+i for i in range(nd)] if nd else sb for k in range(n)]; LOOK[name]=(a,b,M,BK); return M,BK
def lower(name,F): # 88 lines, two frames side by side
    p=[np.hstack(F[i:i+2]) for i in range(0,len(F),2)]; bank(name,b"".join(allc(x) for x in p)); return p
def upper(name,n,parts,A): # the map of 18 rows
    m=np.zeros((18,32),int); 
    for (M,_),(a,b) in parts: m[a:b]=M.reshape(b-a,32)
    arr(name+"_m","u8",m.ravel(),f"O{n}")
# ---- CROWD
P_C=[(0x08,0x07,0x17),(0x07,0x05,0x15),(0x17,0x00,0x10),(0x08,0x17,0x36)]
def crowd_(co,ca,g=1.35):
    m=tone(up(lay("club",co,ca),8),g); fx=np.zeros((15,16),int); fx[:9,:4]=1; fx[:9,12:]=1; fx[3:9,7:9]=2; fx[9:]=3; return nes(m,BG,P_C,fx,.05)[0]
AC=np.zeros((15,16),int); AC[:9,:4]=1; AC[:9,12:]=1; AC[3:9,7:9]=2; AC[9:]=3
CU=[crowd_(f"comic{i}","cats0") for i in range(4)]; CL=[crowd_("comic0",f"cats{i}")[144:232] for i in (0,2,3,5,6,7)]
c1=part("club",CU,1,11,3); c2=part("clublow",CU[:1]*4,11,18,3); upper("club",2,[(c1,(1,11)),(c2,(11,18))],AC); lower("cats",CL)
# ---- BATTLE
P_B=[(0x05,0x00,0x10),(0x25,0x36,0x1B),(0x08,0x17,0x36),(0x05,0x16,0x28)]; NB=4
BM=[tone(up(lay(f"bandn{i}"),8),1.45) for i in range(NB)]; AB=nes(np.mean(BM,0),BG,[P_B[1]]+P_B[1:],None,.05)[1]; AB[AB==0]=1; AB[1:10,:4]=0; AB[1:10,12:]=0; AB[1:3]=0; AB[13:]=2; print(AB,file=sys.stderr)
BU=[nes(m,BG,P_B,AB,.05)[0] for m in BM]
b1=part("band",BU,1,8,10); b2=part("bandlow",BU,8,18,10); upper("band",3,[(b1,(1,8)),(b2,(8,18))],AB); lower("deck",[f[144:232] for f in BU])
