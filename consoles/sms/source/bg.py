# bg.py : turns the moving pictures of the Dreamcast master into what is behind in a scene: few different squares of 8 by 8 with 16 colours, of which RATE are made new in every picture, those first that are most wrong
import numpy as np
from pix import code,cells,few,rebuild,Image
import dcart
RATE=16; MIX=0.; CLEAN=1 # CLEAN: plain colours, two of them are only mixed as a chessboard and only when they are much alike
G=24; _g=(np.arange(G)+.5)/G; CUBE=np.stack(np.meshgrid(_g,_g,_g,indexing='ij'),3).reshape(-1,3).astype(np.float32)
ORD=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
M=np.array([[.30,.55,.15],[.45,-.40,-.05],[-.12,-.22,.34]],np.float32)*1.5 # light, red against green, blue against yellow
def lab(c): return (np.asarray(c,np.float32)@M.T)
def d2(a,b): a,b=lab(a),lab(b); return ((a*a).sum(1)[:,None]+(b*b).sum(1)[None]-2*a@b.T).clip(0)
def mixes(pal,rough): # all pairs of colours in 8 strengths, as the eye mixes them
    n=len(pal); p,q=np.triu_indices(n); r=np.arange(8)/8; P=[];C=[];X=[]
    ds=((lab(pal[p])-lab(pal[q]))**2).sum(1)
    for k in (r if not CLEAN else (0,.5)):
        if k==0: m=p==q
        else: m=(p!=q)&(ds<(MIX if CLEAN else .55))
        mx=((1-k)*pal[p[m]]**2+k*pal[q[m]]**2)**.5; P.append(mx); C.append(ds[m]*k*(1-k)*rough); X.append(np.stack([p[m],q[m],np.full(m.sum(),k*8)],1))
    return np.concatenate(P),np.concatenate(C),np.concatenate(X).astype(int)
_L={}
def lut(pal,rough): # for each colour of the cube and each of 16 places of the pattern the number of the colour
    k=(pal.tobytes(),rough)
    if k not in _L:
        P,C,X=mixes(pal,rough); b=np.concatenate([(d2(CUBE[i:i+2000],P)+C[None]).argmin(1) for i in range(0,len(CUBE),2000)]); x=X[b]; o=ORD.reshape(-1); _L[k]=np.where(o[None]<x[:,2:]/8,x[:,1:2],x[:,:1]).astype(np.uint8)
    return _L[k]
def quantize(v,pal,rough=.25): # v: ...,h,w,3 -> numbers
    L=lut(pal,rough); h,w=v.shape[-3:-1]; c=(np.clip(v,0,.9999)*G).astype(np.int32); i=(c[...,0]*G+c[...,1])*G+c[...,2]; o=np.tile(np.arange(16).reshape(4,4),(h//4+1,w//4+1))[:h,:w]; return L[i,o]
WARM='000 111 222 333 100 200 300 101 201 212 302 211 311 322 332 321 320 310 210 331 121 021 112 312 313 113'.split() # the clean pictures keep out of olive and blue, which stand out as spots
def cands(gg,px,n=64):
    if not gg and CLEAN: return np.array([[int(c) for c in w] for w in sorted(set(WARM)|set('010 323'.split()))],np.float32)/3
    if not gg: v=np.arange(4)/3; return np.stack(np.meshgrid(v,v,v,indexing='ij'),3).reshape(-1,3).astype(np.float32)
    r=np.random.RandomState(0); c=px[r.permutation(len(px))[:n]]
    for _ in range(8): k=d2(px,c).argmin(1); c=np.array([px[k==i].mean(0) if (k==i).any() else px[r.randint(len(px))] for i in range(n)])
    x=np.concatenate([c,px[::max(1,len(px)//40)]]); return np.unique(np.round(x*15)/15,axis=0).astype(np.float32)
def choose(px,n,gg,fixed=(),rough=.25): # px: k,3. The n colours whose mixes come nearest
    if not len(px): return np.concatenate([np.array(fixed,np.float32).reshape(-1,3),np.zeros((n-len(fixed),3),np.float32)])
    r=np.random.RandomState(0); px=px[r.permutation(len(px))[:500]]; f=[np.array(c,np.float32) for c in fixed]; C=cands(gg,px); C=np.concatenate([np.array(f,np.float32).reshape(-1,3),C]); m=len(C); L=lab(C); ds=((L[:,None]-L[None])**2).sum(2); E=np.empty((len(px),m,m),np.float32)
    lp=lab(px); E[:]=((lp[:,None]-L[None])**2).sum(2)[:,:,None]; E=np.minimum(E,E.transpose(0,2,1))
    for k in ((.5,) if CLEAN else (.25,.5,.75)):
        X=lab((((1-k)*C[:,None]**2+k*C[None]**2)**.5).reshape(-1,3)); D=((lp*lp).sum(1)[:,None]+(X*X).sum(1)[None]-2*lp@X.T).reshape(len(px),m,m)+ds[None]*k*(1-k)*rough; D[:,ds>=(MIX if CLEAN else .55)]=9; E=np.minimum(E,D)
    E=np.maximum(E,0)**.7; S=list(range(len(f))); best=E[:,S][:,:,S].min((1,2)) if S else np.full(len(px),9.,np.float32)
    def add(S,best): # best new one
        e=np.minimum(best[:,None],np.minimum(E[:,S].min(1),E[:,range(m),range(m)]) if S else E[:,range(m),range(m)]); e=e.sum(0); e[S]=1e9; return int(e.argmin())
    while len(S)<n: k=add(S,best); S.append(k); best=E[:,S][:,:,S].min((1,2))
    for _ in range(3):
        for i in range(len(f),n): T=S[:i]+S[i+1:]; b=E[:,T][:,:,T].min((1,2)) if T else np.full(len(px),9.); S[i]=add(T,b)
    return C[S]
def feel(u,pal): # squares as the eye sees them: n,8,8 -> n,k
    c=lab(pal[u].reshape(-1,3)); n=len(u); c=c.reshape(n,8,8,3); m=c.reshape(n,4,2,4,2,3).mean((2,4)).reshape(n,-1)*2.; return np.concatenate([m,c.reshape(n,-1)*.35],1).astype(np.float32)
def want(v): # the same for what it should be: n,8,8,3
    c=lab(v.reshape(-1,3)).reshape(v.shape); n=len(v); return np.concatenate([c.reshape(n,4,2,4,2,3).mean((2,4)).reshape(n,-1)*2.,c.reshape(n,-1)*.35],1).astype(np.float32)
def grade(v,gain=1.1,gamma=.88,sat=1.2,add=0): v=v[...,:3]; l=v.mean(-1,keepdims=True); return np.clip(np.clip(l+(v-l)*sat,0,1)**gamma*gain+add,0,1)
def err(px,pal,rough=.25):
    P,C,X=mixes(pal,rough); k=X[:,2]%2==0; e=(d2(CUBE,P[k])+C[k][None]).min(1); c=(np.clip(px.reshape(-1,3),0,.9999)*G).astype(int); return e[(c[:,0]*G+c[:,1])*G+c[:,2]].clip(0)**.7
class Behind:
    def __init__(s,name,v,split,tiles,gg,front=(),rough=.25,maxmove=230,lead=5,busy=None,see=None,force=None,lowq=None,smooth=None,plate=None,figs=(),shape=None,first=0,skip=None,always=None,one=False,must=()):
        """v: graded pictures n,h,w,3 (one every 4 steps). split: first line with the other colours. front: colours the things in front need (number 1 and on of the second palette, 0 is see-through for them)
        see: weight for each square. force: squares that have to use the second palette (bool). lowq: numbers and colours already made for the lower part. smooth: function for the still squares"""
        n,h,w=v.shape[:3]; s.w,s.h=w,h; s.v=v; R,Cc=h//8,w//8; N=R*Cc; sr=split//8; part=np.arange(N)//Cc>=sr; s.part=part
        cv=v.reshape(n,R,8,Cc,8,3).transpose(0,1,3,2,4,5).reshape(n,N,8,8,3); sub=cv[::max(1,n//12)]
        want_=np.stack([want(cv[i]) for i in range(n)]); px=sub[:,:,::2,1::2].reshape(len(sub),N,-1,3)
        use=np.zeros(N,int) if force is None else force.astype(int); f0=[np.zeros(3)]+list(front); P2=None
        A=lambda m: px[:,m].reshape(-1,3)
        top=choose(A(~part),16,gg,fixed=must); low=choose(A(part),16,gg) if lowq is None else lowq[1][0]
        if one: top=choose(A(np.ones(N,bool)),16,gg); low=top.copy()
        for it in range(3):
            e1=np.where(part,err(px,low).reshape(len(sub),N,-1).mean((0,2)),err(px,top).reshape(len(sub),N,-1).mean((0,2)))
            if P2 is None: bad=np.argsort(-e1)[:N//4]; 
            else: bad=np.where(use==1)[0]
            if len(bad)==0: bad=np.argsort(-e1)[:20]
            P2=choose(A(bad),16,gg,fixed=f0) if len(f0)<16 else np.array(f0,np.float32)
            e2=err(px,P2).reshape(len(sub),N,-1).mean((0,2)); use=(e2<e1*.97).astype(int)*(not CLEAN)
            if force is not None: use[force]=1
            if lowq is not None: use[part]=0 if force is None else force[part]
            if one: continue
            top=choose(A(~part&(use==0)),16,gg,fixed=must); 
            if lowq is None and (part&(use==0)).any(): low=choose(A(part&(use==0)),16,gg)
        # the numbers of the two parts are ordered so that the change between them, in the middle of a line, is not seen
        from scipy.optimize import linear_sum_assignment as lsa
        if part.any() and len(top)==len(low)==16 and not one:
            fr=lambda ix: np.bincount(ix.reshape(-1),minlength=16)/ix.size
            ft=fr(quantize(v[::15,split-4:split],top,rough)); fl=fr(quantize(v[::15,split:split+4],low,rough) if lowq is None else lowq[0][split:split+4]); top=top[lsa(d2(low,top)*(.02+ft[None]+fl[:,None]))[1]]
        s.top,s.low,s.two=top,low,P2; s.lowpals=None if lowq is None else lowq[1]; s.use=use; pals=[top,low,P2]; kind=np.where(use==1,2,part.astype(int)); s.kind=kind
        q=np.empty((n,N,8,8),np.uint8); F=np.empty((n,N,240),np.float32)
        for k in range(3):
            m=kind==k
            if m.any(): 
                q[:,m]=quantize(cv[:,m],pals[k],rough)
                if k==1 and lowq is not None: q[:,m]=lowq[0].reshape(R,8,Cc,8).transpose(0,2,1,3).reshape(N,8,8)[m][None]
                for i in range(n): F[i,m]=feel(q[i,m],pals[k])
        ch=((want_[1:]-want_[:-1])**2).sum(2).mean(0)*3+((want_-want_.mean(0,keepdims=True))**2).sum(2).max(0)
        if see is not None: ch=ch*see
        if lowq is not None: ch[part&(use==0)]=0
        if always is not None: ch[always]=1e6
        o=np.argsort(-ch); mv=np.array(sorted(c for c in o[:maxmove] if ch[c]>.35)); print(f'{name}: {(ch>.35).sum()} squares want to move, {(ch>5).sum()} much'); s.mv=mv; inm=np.zeros(N,bool); inm[mv]=1; s.nmove=len(mv)
        # what stands still: the picture nearest to the middle of all
        med=np.median(want_[::3],0); g=((want_-med[None])**2).sum(2).argmin(0); still=np.stack([cv[g[c],c] for c in range(N)]) if plate is None else plate.reshape(R,8,Cc,8,3).transpose(0,2,1,3,4).reshape(N,8,8,3)
        qs=np.empty((N,8,8),np.uint8)
        if smooth is not None: still=smooth(still.reshape(R,Cc,8,8,3).transpose(0,2,1,3,4).reshape(h,w,3)).reshape(R,8,Cc,8,3).transpose(0,2,1,3,4).reshape(N,8,8,3)
        for k in range(3):
            m=kind==k
            if m.any(): qs[m]=quantize(still[m],pals[k],rough) if not(k==1 and lowq is not None) else q[0,m]
        s.nt=np.zeros(N,int); s.nt[mv]=np.arange(len(mv)); at=len(mv); left=tiles-at; U=[]; a=[np.where(~inm&(kind==k)&(True if skip is None else ~skip))[0] for k in range(3)]; need=[len(np.unique(qs[x].reshape(len(x),-1),axis=0)) if len(x) else 0 for x in a]
        # room shared so that all get equally bad
        tot=max(1,sum(need)); share=[min(need[k],max(1,int(left*need[k]/tot))) if need[k] else 0 for k in range(3)]; s.need=need; print(f'{name}: moving {len(mv)}, still {[len(x) for x in a]}, different {need}, room {left} -> {share}')
        for k in range(3):
            if len(a[k]): u,ix=few(qs[a[k]],share[k],pals[k] if not(k==1 and shape is not None) else shape,name+str(k)); s.nt[a[k]]=(ix&0x1ff)+at|(ix&0x600); at+=len(u); U.append(u)
        s.used=at; s.nt|=use<<11
        # figs: pictures n,h,w,4 of figures in front, h a multiple of 16. Their squares stand at the end of the numbers, in pairs
        qm=[q[:,mv]]; Fm=[F[:,mv]]; no=list(range(len(mv))); s.fig=[]; w_=[np.ones(len(mv)) if see is None else see[mv]]; k0=first
        P2x=pals[2].copy()
        for f in figs:
            fn,fh,fw,_=f.shape; al=f[...,3]>.5; c=(np.clip(f[...,:3],0,.9999)*G).astype(int); L=1+d2(CUBE,P2x[1:]).argmin(1); x=np.where(al,L[(c[...,0]*G+c[...,1])*G+c[...,2]],0).astype(np.uint8)
            y=x.reshape(fn,fh//16,2,8,fw//8,8).transpose(0,1,4,2,3,5).reshape(fn,-1,8,8); qm.append(y); FP=P2x.copy(); FP[0]=(.45,.2,.3); Fm.append(np.stack([feel(z,FP) for z in y])); s.fig.append((k0,(y.reshape(fn,fh//16,fw//8,-1)!=0).any(3))); no+=list(range(k0,k0+y.shape[1])); k0+=y.shape[1]; w_.append(np.full(y.shape[1],1.5))
        s.end=k0; qm=np.concatenate(qm,1); Fm=np.concatenate(Fm,1); w_=np.concatenate(w_); s.no=np.array(no); s.tiles=np.concatenate([q[0][mv]]+U); s.figtiles=qm[0,len(mv):]
        cur=qm[0].copy(); cf=Fm[0].copy(); age=np.zeros(len(no)); s.up=[]; s.err=[]; s.shown=[]
        for f in range(4*n):
            room=RATE-(busy[f] if busy is not None else 0); g=min(n-1,(f+lead+2)//4); e=((Fm[g]-cf)**2).sum(1)*w_
            s.err.append(e.sum()); k=np.argsort(-(e*(1+age/40)))[:max(0,room)]; age+=1; age[k]=0; cur[k]=qm[g][k]; cf[k]=Fm[g][k]; s.up.append([(int(s.no[i]),cur[i].copy()) for i in k])
            if f%30==15: s.shown.append(s.picture(cur[:len(mv)]))
        s.pals=pals
    def picture(s,cur=None):
        t=s.tiles.copy(); 
        if cur is not None: t[:len(cur)]=cur
        ix=rebuild(t,s.nt&0x7ff,s.w//8); k=np.repeat(np.repeat(s.kind.reshape(s.h//8,-1),8,0),8,1); return ix|k<<4
    def look(s,ix): p=[np.vstack([x,np.zeros((16-len(x),3))]) for x in s.pals]; return (np.concatenate(p)[ix]*255).astype('u1')
def show(B,f,ks=(1,7,13,19)):
    rows=[np.concatenate([(B.v[min(len(B.v)-1,(k*30+20)//4)]*255).astype('u1'),B.look(B.shown[k])],0) for k in ks]; im=Image.fromarray(np.concatenate(rows,1)); im.resize((im.width*2,im.height*2),Image.NEAREST).save(f)
def curtains(a): # the folds hang straight: the same from top to bottom, so few squares do
    h,w=a.shape[:2]; o=a.copy(); y0,y1=h*24//192,h*126//192
    for x0,x1 in ((0,w*60//256),(w*206//256,w)): c=a[y0+h*20//192:y1-h*10//192,x0:x1].mean(0,keepdims=True); m=c.mean(1,keepdims=True); o[y0:y1,x0:x1]=np.clip(m+(c-m)*2.2,0,1)
    return o
if __name__=='__main__':
    import sys; w,h=256,192; SP=(120,96,128,168)
    for i in [int(c) for c in sys.argv[1]]:
        v=grade(dcart.scenes(w,h,i)); B=Behind('ABCD'[i],v,SP[i],[384,300,384,384][i],False,maxmove=[280,230,180,230][i],smooth=curtains if i==2 else None); show(B,f'/tmp/b{i}.png'); print(np.mean(B.err[::20]),[round(float(B.err[j]),1) for j in (30,200,400,590)])
