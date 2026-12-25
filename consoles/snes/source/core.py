# core.py : what gen.py needs for every scene: colours, tiles, banks, pictures that the Super FX chip enlarges, figures made of sprites, and lists of pictures for the painted ground
import math,re,sys,os
import numpy as np
SX,SY=.4,224/480 # from the 640x480 of the Dreamcast to the 256x224 of this console
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def kmeans(p,n,it=16,wp=.6):
    p=np.asarray(p,np.float32).reshape(-1,3); q=(p/8).round().clip(0,31).astype(int); k=q[:,0]*1024+q[:,1]*32+q[:,2]; c=np.bincount(k,minlength=32768); u=np.flatnonzero(c); w=c[u]**wp; u=np.stack([u>>10,u>>5&31,u&31],1).astype(np.float32)*8
    if len(u)<=n: return np.vstack([u,np.repeat(u[:1] if len(u) else np.zeros((1,3)),n-len(u),0)])
    m=[(u*w[:,None]).sum(0)/w.sum()]; d=((u-m[0])**2).sum(1)
    for _ in range(n-1): m.append(u[np.argmax(d*w)]); d=np.minimum(d,((u-m[-1])**2).sum(1))
    m=np.array(m)
    for _ in range(it):
        g=((u[:,None]-m[None])**2).sum(2).argmin(1)
        for k in range(n):
            q=g==k
            if q.any(): m[k]=(u[q]*w[q,None]).sum(0)/w[q].sum()
    return (m/8).round().clip(0,31)*8
def shades(a,cut=.5):
    """from the Dreamcast's picture (colours times alpha, 0 to 1) to 0..255 with a hard edge"""
    if (a[...,3]<.9).any() and (a[...,3]>=.9).any(): # half covered points at an edge would get too much of the light behind: they take the colour beside them
        f=(a[...,3]>=.9)[...,None]*1.; n=f.copy(); q=a[...,:3]*f
        for ax in (0,1):
            for d in (1,-1): r=np.roll(f,d,ax); q=q+np.roll(a[...,:3]*f,d,ax); n=n+r
        a=a.copy(); w=(a[...,3]<.9)&(a[...,3]>=cut)&(n[...,0]>0); a[w,:3]=np.minimum(a[w,:3]/a[w,3:],q[w]/n[w]*1.15)*a[w,3:]
    m=a[...,3:]; c=np.where(m>.05,a[...,:3]/np.maximum(m,.05),0)*255; return np.dstack([np.clip(c,0,255),np.where(m[...,0]>=cut,255,0)])
def near(a,pal,dither=0):
    c=a[...,:3]
    if dither: h,w=a.shape[:2]; c=c+(np.tile(BAYER,(h//4+1,w//4+1))[:h,:w,None])*dither
    d=((c[...,None,:]-pal)**2).sum(-1); return d.argmin(-1),d.min(-1)
def index(a,pal,dither=0): i,_=near(a,pal,dither); return np.where(a[...,3]>0,i+1,0).astype(np.uint8)
def bgr(p): p=(np.asarray(p)/8).round().astype(int).clip(0,31); return b"".join(int(r|g<<5|b<<10).to_bytes(2,"little") for r,g,b in p)
class Colours:
    def __init__(s): s.b=bytearray(512)
    def put(s,at,p): d=bgr(p); s.b[at*2:at*2+len(d)]=d
    def obj(s,k,p): s.put(128+k*16+1,p)
    def bg(s,k,p): s.put(k*16+1,p)
def planes(t,bpp):
    t=np.asarray(t).astype(int); o=bytearray(); w=1<<np.arange(7,-1,-1)
    for p in range(0,bpp,2):
        a=((t>>p&1)*w).sum(1); b=((t>>p+1&1)*w).sum(1); o+=np.stack([a,b],1).astype(np.uint8).tobytes()
    return bytes(o)
def back(a,pals,first,limit,bpp=4,dither=10,prio=0,tile0=0,same=0):
    """a background: every tile takes one of the palettes; equal tiles, turned round too, only once; the most alike become one until they fit. -> tiles, map (numbers), palettes"""
    H,W=a.shape[0]//8,a.shape[1]//8; T=a.reshape(H,8,W,8,4).transpose(0,2,1,3,4).reshape(-1,8,8,4); nc=(1<<bpp)-1; use=T[...,3].any((1,2)); m=np.array([t[t[...,3]>0][:,:3].mean(0) if u else (0,0,0) for t,u in zip(T,use)]); g=np.zeros(len(T),int)
    if pals>1: c=kmeans(m[use],pals); g=((m[:,None]-c[None])**2).sum(2).argmin(1)
    for it in range(6):
        P=[]
        for k in range(pals): q=T[use&(g==k)]; q=q[q[...,3]>0][:,:3]; P.append(kmeans(q,nc) if len(q) else np.zeros((nc,3)))
        if pals==1: break
        e=np.stack([(near(T.reshape(-1,8,4),p)[1].reshape(-1,8,8)*(T[...,3]>0)).sum((1,2)) for p in P],1); g=e.argmin(1)
    full=np.zeros((len(T),8,8),np.uint8)
    for k in range(pals): i=index(a,P[k],dither).reshape(H,8,W,8).transpose(0,2,1,3).reshape(-1,8,8); full[g==k]=i[g==k]
    tiles=[np.zeros((8,8),np.uint8)]; look=[np.zeros((8,8,4))]; seen={}; mp=[]; cnt=[0]
    for t,z in zip(full,g):
        if not t.any(): mp.append([0,0,0]); continue
        for f in range(4):
            x=t[::-1] if f&2 else t; x=x[:,::-1] if f&1 else x
            if (z,x.tobytes()) in seen: k=seen[z,x.tobytes()]; mp.append([k,f,z]); cnt[k]+=1; break
        else: seen[z,t.tobytes()]=len(tiles); mp.append([len(tiles),0,z]); tiles.append(t); look.append(np.dstack([P[z][t.astype(int)-1]*(t[...,None]>0),(t>0)*200.])); cnt.append(1)
    n=len(tiles)
    if n>limit: # which can take the place of another: seen with its own colours, a bit blurred
        F=np.array(look); B=(F+np.roll(F,1,1)+np.roll(F,1,2)+np.roll(np.roll(F,1,1),1,2))/4; F=(B*.8+F*.2).reshape(n,-1).astype(np.float32); alive=np.ones(n,bool); to=list(range(n)); cnt=np.array(cnt,float); pz=np.zeros(n,int)
        for k,f,z in mp: pz[k]=z
        s=(F**2).sum(1); D=(s[:,None]+s[None]-2*F@F.T).clip(0)*np.minimum(cnt[:,None],99); D[pz[:,None]!=pz[None]]*=2; np.fill_diagonal(D,1e18); D[0]=1e18
        for _ in range(n-limit):
            i,j=np.unravel_index(D.argmin(),D.shape); alive[i]=False; D[i]=1e18; D[:,i]=1e18; to[i]=j; D[j]*=(cnt[j]+cnt[i])/max(1,cnt[j]); cnt[j]+=cnt[i]
        def end(k):
            while to[k]!=k: k=to[k]
            return k
        new={}; o=[]
        for k in range(n):
            if alive[k]: new[k]=len(o); o.append(tiles[k])
        for e in mp: k=end(e[0]); e[2]=pz[k] if k else 0; e[0]=new[k]
        tiles=o
    one={}; o=[]; new=[] # the same points in other colours: only once
    for t in tiles: k=one.setdefault(t.tobytes(),len(o)); k==len(o) and o.append(t); new.append(k)
    for e in mp: e[0]=new[e[0]]
    tiles=o
    print(f"  background {W}x{H}: {n} tiles, {len(tiles)} kept")
    words=np.array([[ (k+tile0)|(z+first)<<10|prio<<13|f<<14 if k else tile0 for k,f,z in mp]]).reshape(H,W); return b"".join(planes(t,bpp) for t in tiles),words,P
def screens(w,rows=32,fill=0): # a map of 64 or 32 across in the order of the picture unit
    W=64 if w.shape[1]>32 else 32; m=np.full((rows,W),fill,int); m[:w.shape[0],:w.shape[1]]=w
    return b"".join(m[:,k:k+32].astype("<u2").tobytes() for k in range(0,W,32))
# ---- banks of 32 KB
banks=[]; head=[]; PACK=[]
def bank(b=None): banks.append(bytearray(b or b"")); return len(banks) # bank 0 is the program
def place(b):
    b=bytes(b); assert len(b)<=32768,len(b)
    for k in PACK:
        if len(banks[k-1])+len(b)<=32768: break
    else: k=bank(); PACK.append(k)
    a=len(banks[k-1])+0x8000; banks[k-1]+=b; return k,a
def put(name,b): k,a=place(b); head.append(f"#define {name} {k},{a},{len(b)}"); return k,a
# ---- pictures for the Super FX chip: 256 by 128 points a bank, two layers of 16 colours in one byte
class Atlas:
    def __init__(s): s.pages=[]; s.seen={}
    def page(s): k=bank(); s.pages.append([k,0,np.zeros((128,256),np.uint8),[]]); s.pages.append([k,4,np.zeros((128,256),np.uint8),[]]); return s.pages[-2]
    def add(s,p):
        """p: numbers of colours. -> bank, flag for the layer, u, v"""
        h,w=p.shape; key=(h,w,p.tobytes())
        if key in s.seen: return s.seen[key]
        assert w<=256 and h<=128,(w,h); best=None
        for q in s.pages:
            for r in q[3]: # shelves: y, height, filled to
                if r[1]>=h and r[2]+w<=256 and (best is None or r[1]-h<best[0]): best=(r[1]-h,q,r)
        if best is None or best[0]>max(4,h//4):
            for q in s.pages:
                y=sum(r[1] for r in q[3])
                if y+h<=128: r=[y,h,0]; q[3].append(r); best=(0,q,r); break
            else:
                if best is None: q=s.page(); r=[0,h,0]; q[3].append(r); best=(0,q,r)
        _,q,r=best; q[2][r[0]:r[0]+h,r[2]:r[2]+w]=p; o=(q[0],q[1],r[2],r[0]); r[2]+=w; s.seen[key]=o; return o
    def close(s):
        for a,b in zip(s.pages[::2],s.pages[1::2]): banks[a[0]-1][:]=(a[2]|b[2]<<4).tobytes()
        d={}
        for q in s.pages:
            for r in q[3]: d[r[1]]=d.get(r[1],0)+r[2]
        print("  heights:"," ".join(f"{h}x{w}" for h,w in sorted(d.items())))
        print("  pictures:",len(s.pages)/2,"banks, filled",round(sum(sum(r[1]*r[2] for r in q[3]) for q in s.pages)/max(1,len(s.pages))/32768,2))
class Pic: # a picture that gets its colours later
    def __init__(s,a,pal): s.a=a; s.pal=pal; s.i=None
    def cut(s,h): return [(k,Pic(s.a[max(0,k-2):k+h],s.pal)) for k in range(0,s.a.shape[0],h)]
w16=lambda v:int(v)&65535
def le(*v): return b"".join(w16(x).to_bytes(2,"little") for x in v)
class Figures:
    """figures made of cells of 16 by 16. A group has rows of 8 cells in the memory for sprites; at each of its events its cells are drawn anew. pieces: (Pic, magnify, x, y of the left upper corner of the picture on the screen, extra bits) and where each is at the next event"""
    MOST=6700
    def __init__(s): s.g=[]
    def group(s,most=16): s.g.append((most,[])); return len(s.g)-1 # places in the memory for sprites are given out in build; at most two rows are sent at once
    def event(s,g,step,pieces,speed): s.g[g][1].append((step,pieces,speed))
    def build(s,atlas,pals,name):
        """-> bank and address of the lists"""
        def split(e): # at most 120 points high; the second part begins two points earlier, so that no gap can open
            pic,mag,x,y,extra=e
            if pic.a.shape[0]<=112: return [e]
            if not hasattr(pic,"parts"): pic.parts=pic.cut(100)
            return [(p,mag,x,y+max(0,k-2)*mag,extra) for k,p in pic.parts]
        size=lambda p,mag:(-(-int(math.ceil(p.a.shape[1]*mag))//16),-(-int(math.ceil(p.a.shape[0]*mag))//16),round(256/mag))
        for _,ev in s.g:
            for k,(step,pieces,speed) in enumerate(ev):
                L=[(q,v) for e,v in zip(pieces,speed) for q in split(e)]; ev[k]=(step,[q for q,v in L],[v for q,v in L])
                for p,mag,*_ in ev[k][1]: nx,ny,sc=size(p,mag); w,h=getattr(p,"room",(0,0)); p.room=(max(w,(nx*16*sc>>8)+1),max(h,(ny*16*sc>>8)+1))
        if atlas is None:
            u={}
            for _,ev in s.g:
                for step,pieces,speed in ev:
                    for p,*_ in pieces:
                        if p.i is None: i=index(p.a,pals[p.pal]); p.i=np.zeros((min(128,p.room[1]),p.room[0]),np.uint8); p.i[:i.shape[0],:i.shape[1]]=i
                        if not hasattr(p,"at"): u[id(p)]=p
            return list(u.values())
        # what is sent in one picture must fit into the dark time: events move a few steps where too much meets
        load={}; late=[]; rows=lambda L:-(-min(16,sum(((np.add.reduceat(np.add.reduceat(1*(p.i>0),np.arange(0,p.i.shape[0],max(1,int(16/mag))),0),np.arange(0,p.i.shape[1],max(1,int(16/mag))),1))>3).sum() for p,mag,*_ in L))//8)
        sheet=getattr(s,"sheet",[0]*3); sh=lambda t:0 if t in getattr(s,'free',()) else sheet[t%3]; free=lambda t:s.MOST-sh(t)-load.get(t,0); cut=getattr(s,'cut',9999); at_={}; bytes_={}; gone=[]
        def span(g,k):
            ev=s.g[g][1]; a,b=(at_.get((g,k-1),ev[k-1][0])+1 if k else 0),((at_.get((g,k+1),ev[k+1][0])-1) if k+1<len(ev) else 640)
            return (a,b) if g in getattr(s,'stay',()) else (max(a,cut),b) if ev[k][0]>=cut else (a,min(b,cut-1))
        def fit(g,k,t0,deep,ban):
            r=bytes_[g,k]; lo,hi=span(g,k); near=sorted(range(max(lo,t0-9),min(hi,t0+9)+1),key=lambda t:abs(t-t0))
            for t in near:
                if free(t)>=r: return t
            if deep:
                for t in near:
                    for (g2,k2),t2 in list(at_.items()):
                        if t2==t and (g2,k2) not in ban and free(t)+bytes_[g2,k2]>=r:
                            load[t]-=bytes_[g2,k2]; load[t]+=r; n=fit(g2,k2,t,deep-1,ban|{(g,k),(g2,k2)})
                            if n is not None: at_[g2,k2]=n; load[n]=load.get(n,0)+bytes_[g2,k2]; load[t]-=r; return t
                            load[t]+=bytes_[g2,k2]; load[t]-=r
            return None
        for step,g,k in sorted((e[0],g,k) for g,(_,ev) in enumerate(s.g) for k,e in enumerate(ev)):
            L=s.g[g][1][k][1]; bytes_[g,k]=rows(L)*1024 if L else 0; t=fit(g,k,step,3,frozenset())
            if t is None and cut-7<step<cut: gone.append((g,k)); bytes_[g,k]=0; t=min(max(span(g,k)[0],step),cut-1) # the cut comes: the old picture stays
            if t is None: t=min(range(span(g,k)[0],min(640,max(span(g,k)))+1),key=lambda t:abs(t-step)); late.append((g,step))
            at_[g,k]=t; load[t]=load.get(t,0)+bytes_[g,k]
        for (g,k),t in at_.items():
            ev=s.g[g][1]; st,L,V=ev[k]; d=t-st
            if d: ev[k]=(t,[(p,m,x+v[0]*d,y+v[1]*d,e) for (p,m,x,y,e),v in zip(L,V)],V)
        print("  rows and events of the groups:",[(sum(bytes_[g,k] for k in range(len(ev)))//1024,len(ev)) for g,(_,ev) in enumerate(s.g)],"steps too full",[t for t in load if free(t)<0])
        for g,k in sorted(gone,reverse=True): del s.g[g][1][k]
        for g,(_,ev) in enumerate(s.g): # at a cut everything old goes at once
            k=next((k for k,e in enumerate(ev) if e[0]>=cut),None)
            if k is not None and ev[k][0]>cut and g not in getattr(s,'stay',()): ev.insert(k,(cut,[],[]))
        for _,ev in s.g: assert all(a[0]<b[0] for a,b in zip(ev,ev[1:]))
        print("  sent in one picture, most:",max(v+sh(k) for k,v in load.items()),"too much at",late[:9],len(late))
        lists=[]; seen={}; at=0; tell=[]
        for most,ev in s.g:
            todo=[]; need=0
            for step,pieces,speed in ev: # which cells of every piece have something to show
                L=[]; n=0
                for (pic,mag,x,y,extra),(vx,vy) in zip(pieces,speed):
                    nx,ny,sc=size(pic,mag); yy=((np.arange(ny*16)*sc+sc//2)>>8).clip(0,pic.i.shape[0]-1); xx=((np.arange(nx*16)*sc+sc//2)>>8).clip(0,pic.i.shape[1]-1); full=(pic.i[yy][:,xx].reshape(ny,16,nx,16)>0).sum((1,3))>3; cells=[(z,j) for j in range(ny) for z in range(nx) if full[j,z] and x+z*16+max(0,vx*12)>-16 and x+z*16+min(0,vx*12)<256 and y+j*16+max(0,vy*12)>-9 and y+j*16+min(0,vy*12)<224]
                    if len(cells)>most-n: cells=cells[:most-n]; tell.append((len(lists),step))
                    if cells: L.append((pic,x,y,vx,vy,extra,sc,cells)); n+=len(cells)
                todo.append((step,L)); need=max(need,n)
            if at%8+need>16: at=(at+7)//8*8
            l=b""
            for step,L in todo:
                o=bytearray([len(L)]); n=0
                for pic,x,y,vx,vy,extra,sc,cells in L:
                    bk,fl,u,v=pic.at; o+=le(round(x*64),round(y*64),round(vx*64),round(vy*64),(pic.pal<<9)|0x2000|extra,sc,(u<<8)+sc//2,(v<<8|0x8000)+sc//2)+bytes([bk,1|fl,len(cells)])
                    for z,j in cells: assert z<16 and j<16; o+=bytes([z|j<<4,at+n]); n+=1
                o=bytes(o)
                if o not in seen: seen[o]=place(o)
                b,a=seen[o]; l+=le(step,a)+bytes([b,at//8,(at+n+7)//8-at//8 if n else 0])
            lists.append(l+le(0x7FFF)); print(f"  group {len(lists)-1}: cells {at} to {at+need}"); at+=need
        print("  no room for all cells at",tell[:12],len(tell)) if tell else 0; assert at<=120,at
        o=b""; heads=[]
        for l in lists: heads.append(len(o)); o+=l
        b,a=place(o); return b,[a+h for h in heads]
class Ground:
    """pictures that are painted into a background: for every painting three parts, each a list of (Pic, magnify, x, y[, lowest line]). All scenes share the list of pictures at the start of every bank"""
    num={}; tab=bytearray(); mine=[]; cur=None
    INV=[min(65535,round(256*2**(-(k-128)/32))) for k in range(256)]
    def __init__(s,h): s.h=h; s.f=[]
    def paint(s,parts): s.f.append(parts)
    def prepare(s,atlas,pal):
        G=Ground
        for pic in [e[0] for parts in s.f for part in parts for e in part]+getattr(s,'extra',[]):
            if id(pic) not in G.num:
                pic.i=index(pic.a,pal); full=hasattr(pic,'whole'); ys=np.flatnonzero(pic.i.any(1)|full); xs=np.flatnonzero(pic.i.any(0)|full); pic.o=(xs[0],ys[0]); pic.i=pic.i[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; G.num[id(pic)]=len(G.num); G.mine.append(pic)
        return
    def enter(s,atlas):
        for pic in Ground.mine: b,f,u,v=pic.at; Ground.tab+=bytes([u,v|0x80,b,f,min(255,pic.i.shape[1]),pic.i.shape[0],0,0])
    def build(s,raw=None):
        out=[]; worst=0; G=Ground; own=set()
        for parts in s.f:
            for part in parts:
                o=bytearray(); n=0
                for pic,mag,x,y,*low in part:
                    own.add(id(pic))
                    k=max(0,min(255,round(math.log2(1/mag)*32)+128)); sc=2**((k-128)/32); x+=pic.o[0]/sc; y+=pic.o[1]/sc; H,W=pic.i.shape; W=min(W,255); x0,y0=round(x),round(y); w,h=max(1,W*G.INV[k]>>8),max(1,H*G.INV[k]>>8); x1,y1=min(256,x0+w),min(s.h,y0+h,*[int(v) for v in low]); cu=cv=0
                    if x0<0: cu=int(-x0*sc); x0=0
                    if y0<0: cv=int(-y0*sc); y0=0
                    if x1<=x0 or y1<=y0: continue
                    worst+=(x1-x0)*(y1-y0); n+=1
                    if (x1-x0,y1-y0,cu,cv)==(w,h,0,0) and w<256: o+=bytes([x0,y0,G.num[id(pic)],k])
                    else: o+=bytes([x0,y0,G.num[id(pic)]|128,k,min(x1-x0,255),y1-y0,cu,cv])
                assert n<255; out.append(bytes([n])+bytes(o))
        out=raw or out; assert len(G.num)<=128,len(G.num); first=None
        for o in out:
            if G.cur is None or len(banks[G.cur-1])+len(o)+1>32768:
                if G.cur: banks[G.cur-1].append(255); assert G.cur==len(banks)
                G.cur=bank(b"\0"*2048); G.all=getattr(G,"all",[])+[G.cur]
            if first is None: first=(G.cur,0x8000+len(banks[G.cur-1]))
            banks[G.cur-1]+=o
        print(f"  ground: {len(s.f)} paintings, {len(own)} pictures, up to bank {G.cur}, {worst//max(1,len(s.f))} points each"); return first
    @staticmethod
    def close():
        t=bytes(Ground.tab).ljust(1024,b"\0")+le(*[round(256*2**((k-128)/32)) for k in range(256)])+le(*Ground.INV)
        for k in getattr(Ground,"all",[]): banks[k-1][:2048]=t
        if Ground.cur: banks[Ground.cur-1].append(255)
