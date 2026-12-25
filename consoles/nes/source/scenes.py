# scenes.py : the four scenes, taken from the pictures of the Dreamcast game (plain.npz: drawn without texture and with outlines). Part of gen.py
from flat import *
D=np.load("plain.npz"); Z4=np.zeros((240,256,4),np.uint8); BG=0x0F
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
def near(img,ref,W=(1,1.2,1)): # every colour of the drawing -> the console's colour that stands for it
    p=np.asarray(img)[...,:3].astype(float); R=np.array([r for r,_ in ref],float); C=np.array([c for _,c in ref],np.uint8); return C[((p[...,None,:]-R)**2*np.array(W)).sum(-1).argmin(-1)]
def fig(L,ref,cut=128): return np.where(L[...,3]>cut,near(L,ref),255).astype(np.uint8)
def tidy(o,k=2): # single points in a surface go
    o=o.copy()
    for _ in range(k):
        n=np.stack([np.roll(o,d,a) for d,a in ((1,0),(-1,0),(1,1),(-1,1))]); c=(n==o).sum(0)==0; o=np.where(c,n[0],o)
    return o
def panel(w,h,look,lid=0,skin=0x25,white=0x36,line=0x0F,sq=1.): # an eye on a screen, as in the Dreamcast version: skin, open eye, green ring
    P=Pic(w,h,line); P.box(1,1,w-1,h-1,skin); x,y=w/2,h/2; a,b=w*.42,h*.25
    if lid<1:
        q=[(x+a*math.cos(t*math.pi/12),y-b*1.05*math.sin(t*math.pi/12)**.9*(1-lid)) for t in range(12,-1,-1)]+[(x+a*math.cos(t*math.pi/12),y+b*math.sin(t*math.pi/12)**.9) for t in range(1,12)]; P.poly(q,white); P.line(q+q[:1],1.1,line); r=b*.80; ex=x+look*a*.34
        P.oval(ex,y,r*.95*sq,r,0x1B); P.oval(ex,y,r*.55*sq,r*.58,0x0F); P.box(int(ex+.3*r),int(y-r*.45),int(ex+.3*r)+1.2,int(y-r*.45)+1.2,0x30)
    else: q=[(x+a*math.cos(t*math.pi/12),y+b*.5*math.sin(t*math.pi/12)) for t in range(13)]; P.line(q,1.5,line)
    b_=P.small(); o=np.zeros((h,w),np.uint8)
    for Y in range(h):
        for X in range(w): v,c=np.unique(b_[Y,X],return_counts=True); c=c*np.where(v==line,1.25,1); o[Y,X]=v[c.argmax()]
    return o
def sets(F,bg,pals,may=None,W=(3,5,2)): # the set of each square that fits all pictures F best. may: for each square the ones allowed
    C=RGB.astype(float); H,Q=-(-F[0].shape[0]//16),F[0].shape[1]//16; E=np.array([[min((((C[c]-C[q])**2)*W).sum() for q in [bg]+list(p)) if c<64 else 0 for c in range(256)] for p in pals]); A=np.zeros((H,Q),int)
    for y in range(H):
        for x in range(Q):
            e=[sum(E[k][f[y*16:y*16+16,x*16:x*16+16]].sum() for f in F)*(1+.01*k) for k in range(len(pals))]; m=may[y][x] if may is not None else range(len(pals)); A[y,x]=min(m,key=lambda k:e[k])
    return A
# ---- FLIGHT: the chain of cats. 23 rows are a film, the 48 lines below move by themselves
NCH=int(os.environ.get("NCH",26)); FROWS=24; P_F=[(0x00,0x05,0x27),(0x25,0x05,0x27),(0x25,0x05,0x00),(0x25,0x05,0x10)]
bgl=up(D["fl_bg"],16)[...,:3]; fb=near(bgl,[((190,95,90),0x25),((135,60,65),0x05),((195,110,90),0x25),((85,50,50),0x0F),((105,65,65),0x0F),((15,8,16),0x0F),((60,45,50),0x0F),((120,80,85),0),((150,105,105),0)]); yy,xx=np.mgrid[0:240,0:256]
hor=128; S_=np.full((240,256),0x05,np.uint8); w1=10+3*np.sin(xx*2*math.pi/64); S_[yy<w1]=0x0F; S_[(yy>=w1+4)&(yy<w1+7)]=0x0F # night above
for x,y,k in ((8,40,1),(200,32,1),(160,64,0),(16,88,0),(208,104,0),(48,112,0),(232,56,0)): # clouds, two shapes
    w=(32,48)[k]; X=(xx-x-w/2+.5)/(w/2); Y=(yy-y-3.5)
    for dx,dw,h in ((0,1.,1.6),(-.25,.5,3.4),(.2,.35,2.6)): m=(((X-dx)/dw)**2+(Y/h)**2<1)&(abs(yy-y-3.5)<4); S_[m]=0x25
pe=np.zeros((240,256),bool)
for x,h,w in ((36,24,14),(76,24,14),(108,24,14),(212,24,14),(244,24,14)): # six people are the mountains
    P=Pic(256,240); e=[(x+w*1.12*math.cos(t*math.pi/16)*(1 if t%16 else 1),150-(h+1.3)*math.sin(t*math.pi/16)**.75) for t in range(17)]; P.poly(e+[(x-w*1.12,160),(x+w*1.12,160)],0x0F); e=[(x+w*math.cos(t*math.pi/16),150-h*math.sin(t*math.pi/16)**.75) for t in range(17)]; P.poly(e+[(x-w,160),(x+w,160)],0x25)
    for q in (-1,1): P.line([(x+q*w*.42-2.5,150-h*.38),(x+q*w*.42,150-h*.38-1.6),(x+q*w*.42+2.5,150-h*.38)],1.1,0x05)
    v=P.small(); m=(v!=255).sum(2)>32; k=np.where((v==0x05).sum(2)>14,0x05,np.where((v==0x0F).sum(2)>24,0x0F,0x25)); S_=np.where(m,k,S_)
am=np.zeros((240,256),np.uint8)+255
def box_(x,y,w,h): # a loudspeaker far away
    am[y:y+h,x:x+w]=0x0F; am[y+1:y+h-1,x]=0; r=w//2-1; am[y+2:y+4,x+w//2-1:x+w//2+1]=0; c=y+h-1-r-1
    for X in range(-r,r+1):
        for Y in range(-r,r+1):
            if r*r-r*1.4<=X*X+Y*Y<=r*r+.5: am[c+Y,x+w//2+X]=0
for i,x in enumerate(range(0,256,8)): box_(x,138+(i&1)*2,8,11)
S_[146:]=0x25; S_=np.where(am!=255,am,S_)
for x in range(256): S_[150:,x]=0x25
for x,y,l in ((8,160,14),(80,176,10),(136,168,12),(200,160,14),(224,176,10),(24,184,12),(176,184,10)): S_[y+3,x:x+l]=0x05
AS=np.full((15,16),2); sc,_=flat(S_,BG,P_F,AS); fq=sc[:FROWS*8]
S0,ix0,n0=limit(cells(fq),64); print("   sky",n0,"->",len(S0),file=sys.stderr); fq=S0[ix0].reshape(FROWS,32,8,8).transpose(0,2,1,3).reshape(FROWS*8,256)
CATS=[((165,95,35),0x27),((120,70,30),0x27),((190,120,60),0x27),((112,105,112),0),((85,80,85),0),((60,48,58),0),((205,175,150),0x10),((165,140,125),0x10),((135,112,105),0x10),((165,60,65),0x05),((120,40,48),0x05),((215,110,110),0x25),((225,145,130),0x25),((35,10,16),0x0F),((10,4,14),0x0F),((235,215,175),0x30),((210,150,40),0x27)]
def chain(i):
    c=D[f"fl_chain{int(i*32/NCH+.5*32/NCH)}"]; c=np.vstack([c[16:],np.zeros((16,256,4),np.uint8)]); o=tidy(fig(c,CATS)); f=on(S_,o); a=o!=255; A=np.where(cell_(a)>0,sets([np.where((f==0x30)|(f==0x0F),255,f)],BG,P_F),AS)
    r,_=flat(f,BG,P_F,A); r=r[:FROWS*8]; k=np.kron(A!=AS,np.ones((16,16),bool))[:FROWS*8]|(a[:FROWS*8]); C=cells(r); on_=cells(k).any((1,2)); T,ix,n=limit(C[on_],192); M=ix0.copy(); M[on_]=64+ix; return r,A,T,M,n
CHN=[chain(i) for i in range(NCH)]; print("   chain",[c[4] for c in CHN],file=sys.stderr)
# the land: two pictures of 512 points, light and dark; every line takes the one that its distance asks for
def land(dark):
    r=np.random.RandomState(5+dark); p=np.full((48,512),1,np.uint8)
    for k in range(70 if dark else 26): y=r.randint(1,48); x=r.randint(0,512); l=r.randint(5,13)+y//5; p[y,np.arange(x,x+l)%512]=2
    return p
LAND=[land(0),land(1)]
# ---- RACE: the road between teeth, 512 points wide, straight: the lines are moved. 120 lines from the horizon on
RSH=13; RTOP=120; NRD=3; P_R=[(0x04,0x05,0x25),(0x04,0x25,0x36),(0x05,0x36,0x25),(0x25,0x36,0x1B)]
sky_=np.full((240,512),0x04,np.uint8); Y_=np.arange(240)[:,None]; sky_[Y_[:,0]<30]=0x0F
for y in (34,35,40): sky_[y]=0x0F
ROADC=[((190,95,90),0x25),((170,80,85),0x25),((130,60,70),0x05),((150,45,55),0x05),((115,35,45),0x05),((190,160,115),0x36),((205,175,130),0x36),((150,120,110),0x36),((10,4,14),0x0F)]
def road(i):
    r=D[f"road{i}"]; r=np.vstack([np.zeros((RSH,512,4),np.uint8),r[:240-RSH]]); o=tidy(fig(r,ROADC)); l=D[f"roadl{i}"]; l=np.vstack([np.zeros((RSH,512,4),np.uint8),l[:240-RSH]]); o[(l[...,:3].max(2)<20)&(l[...,3]>128)&(o==0x36)]=0x0F; t=o==0x36; a=o!=255; X=abs(np.arange(512)-256)[None]*np.ones((240,1)); z=np.maximum(Y_-RTOP+1.2,.5); zc=5.4*192/z; u=X/z; o[(o==0x05)&(u<1.0)&(Y_>=RTOP)]=0x25 # the groove and the small bumps of the tongue
    o[(o==0x25)&(u<.035)&(Y_>=RTOP)]=0x05; k=np.floor((zc-i*2.5/3)/2.5); f=(zc-i*2.5/3)/2.5-k; sd=np.sign(np.arange(512)-255.5)[None]
    for q in (.28,.62): o[(o==0x25)&(f>.42)&(f<.60)&(abs(u-q-.07*np.sin(k*2.1+q*9+sd))<.055)&(z>9)]=0x05
    return on(sky_,o),t,a
RM=[road(i) for i in range(NRD)]; RF=sets([x[0] for x in RM],BG,P_R,[[(0,1,2)]*32]*15)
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
P_C=[(0x08,0x07,0x17),(0x07,0x05,0x15),(0x17,0x00,0x10),(0x07,0x17,0x36)]
AC=np.zeros((15,16),int); AC[:9,:4]=1; AC[:9,12:]=1; AC[3:9,7:9]=2; AC[9:]=3
def wall_():
    o=np.full((240,256),0x0F,np.uint8); x,y=xx,yy; r=y//8; m=(y%8==7)|((x+(r&1)*8)%16==15); d=((x-128)/62)**2+((y-92)/78)**2; d2=((x-128)/42)**2+((y-96)/58)**2; o[8:144]=np.where(m,0x0F,np.where(d2<1,0x17,np.where(d<1,0x07,0x08)))[8:144]
    P=Pic(256,240); P.oval(128,150,64,18,0x0F); P.oval(128,150,62.5,16.5,0x07); P.box(65.5,138,190.5,150,0x07); P.oval(128,138,64,13,0x0F); P.oval(128,138,62.5,11.6,0x17); 
    for k in (.78,.52,.26): P.oval(128,138,62*k,11.6*k,0x07); P.oval(128,138,62*k-1.4,11.6*k-.9,0x17)
    for k in range(-4,5): X=128+62*math.sin(k*.33); P.line([(X,138+11.6*math.cos(k*.33)),(X,150+16*math.cos(k*.33))],.9,0x0F)
    v=P.small(); m=(v!=255).sum(2)>32; b=np.array([[np.bincount(v[j,i],minlength=256)[:255].argmax() for i in range(256)] for j in range(120,172)]); o[120:172]=np.where(m[120:172],b,o[120:172])
    for X in range(256): # curtains, in folds
        e=X if X<128 else 255-X
        if e<60:
            k=(e+0)%12; hem=140+(2 if k<6 else 0)-(1 if k in (2,3) else 0)
            for Y in range(6,hem): q=(e+2*math.sin(Y/23.))%12; o[Y,X]=0x0F if q<1.2 else 0x07 if q<3 else 0x05 if q<7.2 else 0x15 if q<9 else 0x05
            o[hem:hem+1,X]=0x0F
    return o
WL=wall_()
COM=[((115,122,125),0x10),((150,155,155),0x10),((80,85,88),0),((95,95,100),0),((55,58,62),0),((10,4,14),0x0F),((25,22,28),0x0F),((190,150,40),0x17),((150,60,65),0x17),((210,120,120),0x17),((220,190,175),0x10)]
def comic(i): L=up(D[f"comic{i}"],8); o=fig(L,COM); return o
AUD=[((110,55,25),0x17),((135,75,35),0x17),((75,38,20),0x07),((60,30,18),0x07),((165,130,120),0x36),((130,95,95),0x36),((75,62,75),0x07),((60,42,52),0x0F),((10,4,14),0x0F)]
LP=up(D["lpos"],8)
def aud(i): # from cats5 on they look at you: every eye that shows gets two points by two, else it would be lost
    a=D[f"cats{i}"]; o=fig(up(a,8),AUD); c=up(a,8)[...,:3].astype(int); e=(c[...,1]>c[...,0]+30)|(c.min(2)>125)
    e|=np.roll(e,1,1); e|=np.roll(e,1,0)
    if i>=5: o[e&(o!=255)]=0x36
    return o
def crowd_(i,j): o=on(WL,comic(i),aud(j)); return flat(o,BG,P_C,AC)[0]
CU=[crowd_(i,0) for i in range(4)]; CL=[crowd_(0,i)[144:232] for i in (0,2,3,5,6,7)]
c1=part("club",CU,1,11,3); c2=part("clublow",CU[:1]*4,11,18,3); upper("club",2,[(c1,(1,11)),(c2,(11,18))],AC); lower("cats",CL)
# ---- BATTLE
P_B=[(0x05,0x00,0x10),(0x25,0x36,0x1B),(0x07,0x17,0x36),(0x05,0x16,0x37)]; NB=4
BAN=[((62,45,60),0x0F),((40,25,38),0x0F),((12,4,20),0x0F),((95,62,72),0),((130,100,115),0),((112,85,95),0),((175,145,160),0x10),((120,12,28),0x05),((165,25,30),0x05),((85,38,38),0x07),((112,55,45),0x17),((65,28,28),0x07),((125,65,22),0x17),((170,70,30),0x17),((75,40,48),0x07),((205,165,140),0x36),((235,195,170),0x36),((250,20,20),0x16),((120,15,45),0x05),((255,130,40),0x37),((255,250,20),0x37),((225,110,30),0x16),((190,140,40),0x37),((45,22,14),0x07),((70,35,85),0x05),((130,95,75),0x17)]
def band(i):
    L=up(D[f"bandn{i}"],8); o=near(L,BAN); m=((L[...,0]>150)&(L[...,2]>95)&(yy>70)&(yy<116)&(xx>70)&(xx<186)) # the screens are drawn anew
    e=(.7,.3,-.3,-.7); W_=((73,28,77),(100,27,78),(130,26,78),(156,28,77)); neck=L[...,:3].max(2)<75
    E=np.full((240,256),255,np.uint8)
    for k,(x,w,y) in enumerate(W_): E[y:y+36,x:x+w]=panel(w,36,(.6,.9,-.3,.5)[(k+i//2)%4],1 if (k*3+i)%8==0 else 0)
    g=(abs(xx-(124.5-(110-yy)*.05))<5.5)&(yy>40)&(yy<130); o=np.where((E!=255)&~g,E,o); o=np.where(g&(yy>50),np.where(abs(xx-(124.5-(110-yy)*.05))<4.2,np.where((yy%4==0),0x10,0x07),0x0F),o)
    for y in (189,197,205): o[y][o[y]==0x07]=0x0F
    return o.astype(np.uint8)
BM=[band(i) for i in range(NB)]; AB=np.zeros((15,16),int); AB[:]=2; AB[:3]=0; AB[1:10,:4]=0; AB[1:10,12:]=0; AB[3:5,4:12]=0; AB[5:7,4:12]=1; AB[7:9,4:12]=3; AB[9,6:10]=3
M_=[[(int(AB[y,x]),) if not (7<=y<=11 and 3<=x<=12) else (1,2,3) if y>7 and 4<=x<12 else (2,) if y>9 else (0,) if x in(3,12) else (2,3) for x in range(16)] for y in range(15)]; AB=sets(BM,BG,P_B,M_)
BU=[flat(m,BG,P_B,AB)[0] for m in BM]
b1=part("band",BU,1,8,10); b2=part("bandlow",BU,8,18,10); upper("band",3,[(b1,(1,8)),(b2,(8,18))],AB); lower("deck",[f[144:232] for f in BU])
