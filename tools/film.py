"""film.py : colours, tiles and the film. Used by make.py. A film is a scene as changes from picture to picture, for a console with little memory and a slow way to its picture chip"""
import re,numpy as np
# ---- colours of consoles
def space(c):
    """all colours the console can show, n x 3, 0 to 255"""
    s=c['space']
    if s=='list': return np.array([[int(h[i:i+2],16) for i in (0,2,4)] for h in c['list'].split()],float)
    if s=='grey': return np.linspace(0,255,c.get('greys',4))[:,None].repeat(3,1)
    b=[int(x) for x in re.fullmatch(r'rgb(\d)(\d)(\d)',s).groups()]; l=[np.arange(1<<n)*255/((1<<n)-1) for n in b]; return np.stack(np.meshgrid(*l,indexing='ij'),-1).reshape(-1,3)
def lab(c,ch=1.6):
    c=np.asarray(c,float)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); m=c@np.array([[.4122,.2119,.0883],[.5363,.6807,.2817],[.0514,.1074,.6300]]); m=np.cbrt(np.maximum(m,0))
    return m@np.array([[.2105,1.9780,.0259],[.7936,-2.4286,.7828],[-.0041,.4506,-.8087]])*np.array([1,ch,ch])*100
def near(a,b,part=4096): # for every a the nearest b
    o=np.empty(len(a),int); bb=(b*b).sum(1)
    for i in range(0,len(a),part): o[i:i+part]=(bb-2*a[i:i+part]@b.T).argmin(1)
    return o
def reduce(col,w,n,cand,keep=()):
    """n of the console's colours cand (n x 3 lab) for the colours col (lab) with weight w. keep: numbers that have to be in"""
    snap=near(col,cand); u,inv=np.unique(snap,return_inverse=True); W=np.bincount(inv,w); L=cand[u]; D=((L[:,None]-L[None])**2).sum(2); keep=[int(near(cand[k][None],L)[0]) for k in keep] if len(u) else []
    if len(u)<=n: return [int(x) for x in u]
    ch=list(dict.fromkeys(keep)) or [int((D*W[:,None]).sum(0).argmin())]; fix=len(ch) if keep else 0
    while len(ch)<n: m=D[:,ch].min(1); g=(W[:,None]*np.maximum(0,m[:,None]-D)).sum(0); g[ch]=-1; ch.append(int(g.argmax()))
    for _ in range(12): # better places for each
        a=D[:,ch].argmin(1); new=[ch[k] if k<fix or not (a==k).any() else int(np.where(a==k)[0][(D[np.ix_(a==k,a==k)]*W[a==k][:,None]).sum(0).argmin()]) for k in range(n)]
        if new==ch: break
        ch=new
    return [int(u[k]) for k in ch]
# ---- cells
def cells(a,cw,ch): p,h,w=a.shape[:3]; r=a.shape[3:]; return a.reshape(p,h//ch,ch,w//cw,cw,*r).swapaxes(2,3).reshape(p,(h//ch)*(w//cw),ch*cw,*r)
def uncells(c,h,w,cw,ch): r=c.shape[2:]; return c.reshape(h//ch,w//cw,ch,cw,*r).swapaxes(1,2).reshape(h,w,*r)
def quantize(pics,color,cw,ch,sets=None):
    """pics: p,h,w,3 bytes. Gives dict: idx (p,cell,points) numbers inside the palette, pal (p,cell), palettes (list of lists of console colours), look: lab of palette k colour i"""
    S=space(color); LS=lab(S,0. if color['space']=='grey' else 1.6); p,h,w=pics.shape[:3]; code=(pics[...,0].astype(np.uint32)<<16)|(pics[...,1].astype(np.uint32)<<8)|pics[...,2]; u,inv,cnt=np.unique(code,return_inverse=True,return_counts=True); inv=inv.reshape(code.shape)
    rgb=np.stack([u>>16,u>>8&255,u&255],1).astype(float)
    if color['space']=='grey': g=rgb@[.299,.587,.114]; lo,hi=np.percentile(np.repeat(g,np.minimum(cnt,2000)),[2,98]); o=np.argsort(g); rk=np.empty(len(g)); wc=cnt[o]**.7; rk[o]=(np.cumsum(wc)-wc/2)/wc.sum()*255; e=color.get('even',.35); rgb=(np.clip((g-lo)/max(hi-lo,1)*255,0,255)*(1-e)+rk*e)[:,None].repeat(3,1) # even: spreads the greys, so that dark scenes don't become one black
    if color.get('swap'): # by hand, for consoles with few fixed colours: [["8a8494","CCCCCC"], ...]: this colour of the show, and what is near it, becomes that one
        hx=lambda h:[int(h[i:i+2],16) for i in (0,2,4)]; fr=lab(np.array([hx(a) for a,_ in color['swap']])); to=np.array([hx(b) for _,b in color['swap']],float); d=((lab(rgb)[:,None]-fr[None])**2).sum(2); k=d.argmin(1); m=d.min(1)<color.get('swap_near',12)**2; rgb[m]=to[k[m]]
    L=lab(rgb,0. if color['space']=='grey' else 1.6); mode=color['mode']; n=color['colors']; W=cnt**.62
    if mode=='free':
        pal=sets[0] if sets else reduce(L,W,n,LS); pal=pal+[pal[0]]*(n-len(pal)); m=near(L,LS[pal]).astype(np.uint8); return dict(idx=cells(m[inv],cw,ch),pal=np.zeros((p,h//ch*(w//cw)),int),palettes=[pal],look=LS[np.array([pal])],S=S)
    if mode=='pair': # two of the console's colours in every small block of uw x uh points; the pattern says which, two numbers say the colours
        uw,uh=color['block']; q=near(L,LS); P=[(a,b) for a in range(len(S)) for b in range(a+1,len(S))]; PA=np.array(P); D=((LS[:,None]-LS[None])**2).sum(2); C=np.minimum(D[:,PA[:,0]],D[:,PA[:,1]]); im=q[inv]; b=cells(im,uw,uh); hist=np.stack([(b==k).sum(2) for k in range(len(S))],2).reshape(-1,len(S)); e=hist@C; k=e.argmin(1); a0,b0=PA[k,0],PA[k,1]; f=b.reshape(len(k),-1); bit=D[f,b0[:,None]]<D[f,a0[:,None]]; v=np.where(bit,b0[:,None],a0[:,None]).astype(np.uint8).reshape(b.shape)
        full=np.stack([uncells(x,h,w,uw,uh) for x in v]); return dict(idx=cells(full,cw,ch),pal=np.zeros((p,h//ch*(w//cw)),int),palettes=[list(range(len(S)))],look=LS[None],S=S)
    K=color['sets']; shared=color.get('shared',1); M=min(40,len(LS)); mp=reduce(L,W,M,LS); ML=LS[mp]; M=len(mp); q=near(L,ML)[inv]; c=cells(q,cw*color.get('set_cells',1),ch*color.get('set_cells',1)); hist=np.stack([(c==k).sum(2) for k in range(M)],2).reshape(-1,M).astype(float); D=((ML[:,None]-ML[None])**2).sum(2)
    if sets: T=[[mp.index(x) if x in mp else int(near(LS[x][None],ML)[0]) for x in s] for s in sets]
    else:
        rng=np.random.default_rng(1); hs=hist[rng.permutation(len(hist))[:5000]]**.8; tot=hs.sum(0); back=int((tot*(1+2*(ML[:,0]<25))).argmax()) if shared else None; best=(1e99,None)
        def grow(h): # the n colours that serve these cells best
            t=[back] if shared else [int((D*h[:,None]).sum(0).argmin())]
            while len(t)<n: m=D[:,t].min(1); g=(h[:,None]*np.maximum(0,m[:,None]-D)).sum(0); g[t]=-1; t.append(int(g.argmax()))
            return t
        for tr in range(4):
            a=near(hs/hs.sum(1,keepdims=True)@ML,(hs[rng.integers(len(hs),size=K)]/1.@ML)/hs[rng.integers(len(hs),size=K)].sum(1,keepdims=True)) if tr else np.argsort(np.argsort(hs@ML[:,0]))*K//len(hs)
            for _ in range(8):
                T=[grow(hs[a==k].sum(0) if (a==k).any() else hs[rng.integers(len(hs))]) for k in range(K)]; e=np.stack([hs@D[:,t].min(1) for t in T],1); b=e.argmin(1); stop=(b==a).all(); a=b
                if stop: break
            if e.min(1).sum()<best[0]: best=(e.min(1).sum(),T)
        T=best[1]
    e=np.stack([hist@D[:,t].min(1) for t in T],1); a=e.argmin(1); sc=color.get('set_cells',1); A=a.reshape(p,h//(ch*sc),w//(cw*sc)); A=np.repeat(np.repeat(A,sc,1),sc,2).reshape(p,-1); F=cells(q,cw,ch); tab=np.stack([D[:,t].argmin(1) for t in T]).astype(np.uint8); idx=tab[A[...,None],F]
    pal=[[mp[x] for x in t] for t in T]; return dict(idx=idx,pal=A,palettes=pal,look=LS[np.array(pal)],S=S)
# ---- how the console keeps a tile: numbers of colours (points,) -> bytes
def tilebytes(t,fmt,cw,ch):
    t=np.asarray(t).reshape(ch,cw); bit=lambda b:np.packbits(((t>>b)&1).astype(np.uint8),axis=1)
    if fmt.startswith('rows'): return np.stack([bit(b) for b in range(int(fmt[4:]))],1).tobytes()            # rows2: Game Boy, rows4: Master System. One byte for each bit of the colour, line by line
    if fmt.startswith('planes'): return b''.join(bit(b).tobytes() for b in range(int(fmt[6:])))              # planes2: NES. All lines of bit 0, then all of bit 1
    if fmt=='pairs4': return np.stack([bit(0),bit(1)],1).tobytes()+np.stack([bit(2),bit(3)],1).tobytes()      # Super Nintendo, PC Engine
    if fmt.startswith('left'): n=int(fmt[4:]); k=8//n; f=t.reshape(-1,k); return sum(f[:,i].astype(int)<<(8-n*(i+1)) for i in range(k)).astype(np.uint8).tobytes() # left4: Mega Drive. The left point in the high bits. Also most bitmaps
    if fmt.startswith('right'): n=int(fmt[5:]); k=8//n; f=t.reshape(-1,k); return sum(f[:,i].astype(int)<<(n*i) for i in range(k)).astype(np.uint8).tobytes() # right4: Game Boy Advance with 16 colours
    if fmt=='bytes': return t.astype(np.uint8).tobytes()
    if fmt=='tms': # 8 lines of bits, 8 lines of two colours (TMS9918; the console's colours have to be the 15 of the chip, in order from 1)
        a=t.min(1); b=t.max(1); return np.packbits((t==b[:,None])&(a!=b)[:,None],axis=1).tobytes()+(((b.astype(int)+1)<<4)|(a.astype(int)+1)).astype(np.uint8).tobytes()
    raise SystemExit('unknown tile format '+fmt)
# ---- the film
class Out:
    """data in banks: a piece never goes over the end of a bank. bank 0: one long piece"""
    def __init__(s,bank): s.bank=bank; s.d=bytearray()
    def put(s,b):
        b=bytes(b); b+=b'\0'*(len(b)&1)
        if s.bank and len(s.d)%s.bank+len(b)+2>s.bank: s.d+=b'\3\0'; s.d+=bytes(-len(s.d)%s.bank)
        s.d+=b
def runs(ix,most,gap=0): # sorted numbers -> (first, how many)
    o=[]
    for i in ix:
        if o and i-(o[-1][0]+o[-1][1])<=gap and i-o[-1][0]<most: o[-1][1]=i-o[-1][0]+1
        else: o.append([int(i),1])
    return o
def film(q,out,L,every,first,shown=None):
    """q: from quantize. every: steps a picture stays. first: how many bytes may be sent before the first picture. Gives facts. The pieces: 1 n slot,data: tiles. 4: now the picture may change. 2 n cell,data: map. 0: end of the picture"""
    cw,ch=L['screen']['cell']; fmt=L['tiles']['format']; ts=len(tilebytes(q['idx'][0,0],fmt,cw,ch)); bitmap=L['tiles'].get('bitmap',False); B=L['budget']; tol=B.get('tolerance',14.)*cw*ch; P,N,_=q['idx'].shape; look=q['look']; K=len(q['palettes']); U=max(1,int(every*B['bytes_a_picture']//(ts+1))); U0=int(first//(ts+1)); mapmax=B.get('map_changes',10**6); up=wr=0; er=[]; full=0
    fl=lambda idx,pal: look[pal[:,None],idx].reshape(len(idx),-1).astype(np.float32)
    def tiles(slots,data):
        for a,n in runs(slots,B.get('piece',8)): out.put(bytes([1,n])+int(a).to_bytes(2,'little')+b''.join(data[s] for s in range(a,a+n)))
    if bitmap:
        cur=np.zeros_like(q['idx'][0]); cp=np.zeros(N,int); cv=np.full((N,cw*ch*3),1e3,np.float32); frames=[]
        for p in range(P):
            t=fl(q['idx'][p],q['pal'][p]); e=((t-cv)**2).sum(1); w=np.where(e>tol)[0]; w=w[np.argsort(-e[w])][:U if p else U0]; full+=len(w)==(U if p else U0); w=np.sort(w); tiles(w,{int(k):tilebytes(q['idx'][p,k],fmt,cw,ch) for k in w}); out.put([4,0]); out.put([0,0]); cv[w]=t[w]; cur[w]=q['idx'][p,w]; cp[w]=q['pal'][p,w]; up+=len(w); er.append(((t-cv)**2).sum()/N/cw/ch); frames.append((cur.copy(),cp.copy()))
        return dict(frames=frames,uploads=up/P,writes=0,error=float(np.mean(er))**.5,full=full/P,tile=ts)
    S=L['tiles']['count']; M=L['map']; slot=np.full(N,-1); cpal=np.zeros(N,int); held=np.full((S,cw*ch),255,np.uint8); used=np.full(S,-1); name=[None]*S; where={}; app=np.full((K,S,cw*ch*3),1e3,np.float32); frames=[]
    for p in range(P):
        idx,pal=q['idx'][p],q['pal'][p]; t=fl(idx,pal); uq,inv=np.unique(idx,axis=0,return_inverse=True); inv=inv.ravel(); keys=[u.tobytes() for u in uq]; have=np.array([where.get(k,-1) for k in keys]); show=np.unique(slot[slot>=0]); keep=np.where(slot>=0,((t-app[cpal,np.maximum(slot,0)])**2).sum(1),1e9)
        live=app.reshape(K*S,-1); tt=(t*t).sum(1); d=tt[:,None]+(live*live).sum(1)[None]-2*t@live.T; e0=np.minimum(d.min(1),keep); gain=np.bincount(inv,np.maximum(0,e0),len(uq)); gain[have>=0]=0; hits=np.bincount(inv,None,len(uq)); w=np.where((have<0)&(gain>tol*hits))[0]; w=w[np.argsort(-gain[w])]
        busy=np.zeros(S,bool); busy[show]=True; busy[have[have>=0]]=True; free=np.where(~busy)[0]; free=free[np.argsort(used[free],kind='stable')]; m=min(len(w),len(free),U if p else U0); full+=m<len(w); w=w[:m]; f=together(free,m); new={}
        for u,s in zip(w,f):
            if name[s] is not None: where.pop(name[s],None)
            name[s]=keys[u]; where[keys[u]]=int(s); held[s]=uq[u]; app[:,s]=look[:,uq[u]].reshape(K,-1); new[int(s)]=tilebytes(uq[u],fmt,cw,ch)
        tiles(f,new); have=np.array([where.get(k,-1) for k in keys]); ns=have[inv]; np_=pal.copy(); miss=np.where(ns<0)[0]
        if len(miss): d=tt[miss][:,None]+(live*live).sum(1)[None]-2*t[miss]@live.T; b=d.argmin(1); ns[miss]=b%S; np_[miss]=b//S
        e1=((t-app[np_,ns])**2).sum(1); ch_=np.where((ns!=slot)|(np_!=cpal))[0]; ch_=ch_[keep[ch_]-e1[ch_]>(0 if p else -1)]
        if p and len(ch_)>mapmax: ch_=ch_[np.argsort(e1[ch_]-keep[ch_])][:mapmax]
        ch_=np.sort(ch_); slot[ch_]=ns[ch_]; cpal[ch_]=np_[ch_]; out.put([4,0])
        cols=L['screen']['size'][0]//cw; st=M.get('stride',cols); bits=[r for y in np.unique(ch_//cols) for r in runs(ch_[ch_//cols==y],B.get('map_piece',32),B.get('map_gap',4))] if st!=cols else runs(ch_,B.get('map_piece',32),B.get('map_gap',4))
        for a,n in bits: out.put(bytes([2,n])+int(a//cols*st+a%cols).to_bytes(2,'little')+b''.join(entry(M,int(slot[c]),int(cpal[c])) for c in range(a,a+n)))
        out.put([0,0]); used[np.unique(slot)]=p; up+=m; wr+=len(ch_); er.append(((t-app[cpal,slot])**2).sum()/N/cw/ch); frames.append((held[slot].copy(),cpal.copy()))
    return dict(frames=frames,uploads=up/P,writes=wr/P,error=float(np.mean(er))**.5,full=full/P,tile=ts)
def together(free,m):
    """m of the free places, the longest unused first, but such that they stand side by side: fewer pieces"""
    c=np.sort(free[:min(len(free),m*2)]); r=sorted(np.split(c,np.where(np.diff(c)>1)[0]+1),key=len,reverse=True); o=[]
    for x in r:
        if len(o)>=m: break
        o+=list(x[:m-len(o)])
    return np.sort(np.array(o,int))
def entry(M,slot,pal):
    t=slot+M.get('first',0)
    if M.get('skip') and t>=M['skip']: t+=1 # a tile the console's part keeps for itself
    if M.get('high_bit'): t=(t&511)|(t>>9)<<M['high_bit'] # tile numbers over 511 have their top bit elsewhere (WonderSwan Color)
    return int(t|(pal<<M.get('palette_shift',0) if M.get('palette_shift') else 0)).to_bytes(M['bytes'],M.get('order','little'))
def picture(q,f,h,w,cw,ch): i,p=f; P=np.array(q['palettes']); return uncells(q['S'][P[p[:,None],i]].astype(np.uint8),h,w,cw,ch)
