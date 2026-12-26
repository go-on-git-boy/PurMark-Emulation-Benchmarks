# enc.py OUTDIR : everything the game plays, in the form the console reads. See FORMAT below
# fixed half megabyte: programs of every step. The other 2 MB: tiles, packed sprite cells, music.
# A step's program: flags, then in this order
#  1 map block (bank,lo,hi)  2 sixteen places for the sideways scroll  4 sixteen for the lines  8 tile block (bank,lo,hi)  16 cells here  32 things here
#  map block: n, address, n entries, ... 0      tile block: n, n times (tile, address), ... 0      cells: n, n times (part and bank, lo, hi, address)
#  things: events (slot, bit 7 with cells: x, y, n, n times dx dy pattern attributes) ... 255, then a bit for every slot, then a byte (dx high, dy low half) for each set bit
import sys,pickle,struct,numpy as np
from scroll import tables,mask,STEP,LOOP
OUT=sys.argv[1]; TB=int(__import__('os').environ.get('TB','11')); CODE=3 # banks of the program
CD=int(__import__('os').environ.get('CD','0')) # the disc: tiles, cells and the scenes' programs lie in the Arcade Card, a scene's programs are copied to memory before it begins, title and result page stay in memory
if CD: TB=0
RB,RS=0x6B,0x70; ORG=[0,RB]; SEG={}
SGX=int(__import__('os').environ.get('SGX','0')) # SuperGrafx: the figures have a picture chip of their own
KD='/tmp/k/'+('g/' if SGX else ''); KS=KD
stream=bytearray(); tiles={}; tl=bytearray(); packed={}; pk=[]; GAP=dict(f=3,r=99,c=2,b=1,t=1,e=3) if not __import__('os').environ.get('SGX') else dict(f=6,r=99,c=6,b=5,t=1,e=3); report=[]
P8=np.array([128,64,32,16,8,4,2,1])
def tile(px): # 8x8 -> 32 bytes
    px=px.reshape(8,8); k=px.tobytes()
    if k not in tiles:
        b=bytearray(32)
        for y in range(8):
            for p in range(4): b[y*2+(p&1)+(p>>1)*16]=int(((px[y]>>p&1)*P8).sum())
        tiles[k]=len(tl)//32+TB*256; tl.extend(b)
    return tiles[k]
def cell(ix): # 16x16 -> its number among the packed ones
    k=ix.tobytes()
    if k not in packed:
        o=bytearray(); w=1<<np.arange(15,-1,-1)
        b=b''.join(struct.pack('<H',int(((ix[y]>>p&1)*w).sum())) for p in range(4) for y in range(16))
        for i in range(0,128,8):
            m=0; q=bytearray()
            for j in range(8):
                m=m<<1|(b[i+j]!=0); 
                if b[i+j]: q.append(b[i+j])
            o.append(m); o+=q
        packed[k]=len(pk); pk.append(bytes(o))
    return packed[k]
def put(b): # a block that others point to; never longer than 8 KB
    assert len(b)<8192,len(b); a=len(stream); stream.extend(b); return a
BIGMAPS='' if CD else 'c'; bigmaps=bytearray()
def putbig(b):
    if (len(bigmaps)&8191)+len(b)>8192: bigmaps.extend(bytes(8192-(len(bigmaps)&8191)))
    a=len(bigmaps); bigmaps.extend(b); return -a-1
def far(a):
    if a<0: a=-a-1; return bytes((64+(a>>13&63),a&255,0x80|(a>>19)<<5|(a>>8&31))) # the maps are the first thing in the 2 MB
    return far_(a)
def far_(a):
    if CD: a-=ORG[0]; assert a>=0; return bytes((ORG[1]+(a>>13),a&255,0x40+(a>>8&31)))
    return bytes((CODE+(a>>13),a&255,0x40+(a>>8&31)))
cellfix=[] # places in the stream that get the address of a packed cell later
def scene(n,W=512,steps=600):
    if CD and n not in 'te': stream.extend(bytes(-len(stream)%8192)); ORG[:]=[len(stream),RS]; SEG[n]=len(stream)
    N=(KD+'cd/' if CD and n in 'te' else KD)+n.upper(); two=n in 'te'; H=256 if not two else 240; CX,CY=W//8,H//8; S=STEP.get(n) or dict(t=20,e=10)[n]; L=LOOP.get(n,0); m=np.fromfile(N+'.map','<u2').reshape(-1,CY,CX,2).astype(int); K=len(m); T=np.fromfile(N+'.tiles','u1').reshape(-1,64); pal=np.fromfile(N+'.pal','<u2').reshape(16,16)
    vis=np.fromfile('/tmp/k/%s.mask'%n,'u1').reshape(K,CY,CX)>0 if not two else np.ones((K,CY,CX),bool); G=GAP[n]
    use={}
    for k in range(K):
        for t in np.unique(m[k,...,0][vis[k]]): use.setdefault(int(t),[]).append(k)
    iv=[] # tile, key it is loaded in (-1: before the start), last key, bits
    for t,u in use.items():
        g=[[u[0]]]
        for k in u[1:]:
            if k-g[-1][-1]<=G: g[-1].append(k)
            else: g.append([k])
        if L and len(g)>1 and g[0][0]+K-g[-1][-1]<=G: a=g.pop(); g[0]=[k-K for k in a]+g[0]
        for q in g:
            a,b=q[0],q[-1]
            if L and (b-a+1+1>=K or n=='r'): a,b=0,K-1; bits=(1<<K)-1; iv.append((t,None,b,bits,a)); continue
            bits=0
            for k in range(a-1,b+1):
                if L: bits|=1<<(k%K)
                elif k>=0: bits|=1<<k
            iv.append((t,a-1,b,bits,a))
    iv.sort(key=lambda q:(q[1] is not None,-(bin(q[3]).count('1')) if L else q[4])); busy=[]; at={} # (tile,key) -> slot
    ups=[[] for _ in range(K)]; init=[]
    for t,l,b,bits,a in iv:
        for s in range(len(busy)):
            if not busy[s]&bits: break
        else: s=len(busy); busy.append(0)
        busy[s]|=bits
        for k in range(a,b+1): at[t,k%K if L else k]=s
        if l is None or (not L and l<0): init.append((t,s))
        else:
            ups[l%K].append((t,s))
            if L and bits&1 and l%K!=0: init.append((t,s)) # there already when key 0 is shown
    NB=len(busy); assert NB<=1920,NB; report.append('%s: %d tiles in memory for the background'%(n,NB))
    ent=np.zeros((K,CY,CX),int); base=128
    for k in range(K):
        for y in range(CY):
            for x in range(CX):
                if vis[k,y,x]: ent[k,y,x]=base+at[int(m[k,y,x,0]),k]|m[k,y,x,1]<<12
                else: ent[k,y,x]=-1
    blank=None
    # places that aren't seen keep what they had
    for rnd in range(2 if L else 1):
        for k in range(K):
            pr=ent[(k-1)%K] if (k or L) else None
            for y in range(CY):
                for x in range(CX):
                    if ent[k,y,x]<0 and pr is not None: ent[k,y,x]=pr[y,x]
    ent[ent<0]=base
    def runs(new,old):
        o=bytearray()
        for y in range(CY):
            x=0
            while x<CX:
                if old is None or new[y,x]!=old[y,x]:
                    e=x+1; last=x
                    while e<CX and e-x<16 and e-last<=2:
                        if old is None or new[y,e]!=old[y,e]: last=e
                        e+=1
                    c=last-x+1; o+=struct.pack('<BH',c,y*64+x)+new[y,x:x+c].astype('<u2').tobytes(); x+=c
                else: x+=1
        return bytes(o)+b'\0'
    def up(l):
        o=bytearray()
        for i in range(0,len(l),255):
            q=l[i:i+255]; o.append(len(q)); 
            for t,s in q: o+=struct.pack('<HH',tile(T[t]),(base+s)*16)
        return bytes(o)+b'\0'
    pm=putbig if n in BIGMAPS else put
    maps=[pm(runs(ent[k],ent[(k-1)%K])) if (k or L) else None for k in range(K)]; map0=pm(runs(ent[0],None)); parts=[]
    for k in range(K):
        l=sorted(ups[k],key=lambda q:tile(T[q[0]])); c=-(-len(l)//S) if l else 0; parts.append([put(up(l[i*c:i*c+c])) if c and l[i*c:i*c+c] else None for i in range(S)])
    init.sort(key=lambda q:tile(T[q[0]])); inits=[put(up(init[i:i+250])) for i in range(0,len(init),250)]
    report.append('  tiles a step, most %d'%(max(-(-len(u)//S) for u in ups)))
    # ---- things
    slots=[]; spal=np.zeros((16,16),int); ev=[dict() for _ in range(steps+1)]; pos=np.zeros((0,0)); cells_at=[[] for _ in range(steps+1)]
    if not two:
        d=pickle.load(open(KS+n+'.spr','rb')); spal[:]=d['pal']; res=d['res']; ix=d['ix']; gp=d['gp']; spal[15]=0; spal[15][1]=1<<3|0<<6|1; spal[15][2]=7<<3|6<<6|1; spal[15][3]=7<<3|6<<6|5; spal[15][4]=7<<3|7<<6|7; spal[15][5]=4<<3|3<<6|3; spal[15][6]=5<<3|2<<6|1; spal[15][7]=7<<3|4<<6|1; spal[15][8]=6<<3|4<<6|4; spal[15][9]=7<<3|5<<6|5
        low=0 if SGX else 128+NB; ncell=(2032-low)//4; full=(1<<(steps+8))-1; use_=[0]*ncell # a cell of memory: which steps it is in use. Counted from the top
        def addr(c): return 2032-4*(c+1) # tile number
        def find(k,bits): # k cells in a row, on a place divisible by k
            hi=508-1 # cell numbers of the whole memory
            for q in range((2032//4)//k-1,-1,-1):
                lo=q*k
                if lo*4<low: return None
                r=[507-(lo+i) for i in range(k)]
                if min(r)<0 or lo+k>508: continue
                if all(not use_[c]&bits for c in r):
                    for c in r: use_[c]|=bits
                    return lo
            return None
        spare=[find(1,full) for _ in range(12)]; CAP=10 if SGX else 8; load=[0]*(steps+1) # cells loaded in step t (index t+1, 0: before the start)
        plan=[] # (time wanted, thing, key number)
        slot={o:i+3 for i,o in enumerate(res)}; x=np.zeros((steps,64),int); y=np.zeros((steps,64),int); on=np.zeros((steps,64),bool); nslot=3+len(res); late=0; lost=0; put_={}
        for o,r in res.items():
            ks=r['keys']
            if r['loop']: # its pictures stay in memory
                pics=[]
                for t0,bl in ks:
                    l=[]
                    for bx,by,w,h,g,cs in bl:
                        c=find(w*h,full); assert c is not None,'no room for '+str(o); 
                        for i,q in enumerate(cs): cells_at[0].append((cell(ix[q]),(c+i)*64))
                        load[0]+=w*h; l.append((bx,by,w,h,gp[g],c))
                    pics.append((t0,l))
                for t in range(0,steps,5): t0,l=pics[(t//5)%len(pics)]; put_[o,t]=(t0,l)
        jobs=sorted((k[0],o,i) for o,r in res.items() if not r['loop'] for i,k in enumerate(r['keys'])); shown={o:0 for o in res}; pend={}
        # last step that needs a picture: until the next one of the same thing is up. Decide the times first
        times={}
        fill=[0]*(steps+1); pv={}; skip=[0,0]
        for t,o,i in jobs:
            bl=res[o]['keys'][i][1]; prev=pv.get(o,-1); t0_=t; t=max(t,prev+1); spin=n=='r' and o<90 and ((o-10)//4+(o-10)%4)%3==2
            if not bl: times[o,i]=(t,[]); pv[o]=t; continue
            nc=sum(b[2]*b[3] for b in bl)
            if t==0: times[o,i]=(0,[0]*len(bl)); pv[o]=0; continue
            skip[1]+=spin
            # spread its cells over the steps before
            tt=t
            while tt<steps:
                where=[]; tmp={}; q=tt-1; ok=1
                for b in bl:
                    c=b[2]*b[3]
                    while q>=0 and q>=tt-10 and fill[q+1]+tmp.get(q,0)+c>CAP and not (c>=CAP and fill[q+1]+tmp.get(q,0)==0): q-=1
                    if q<max(0,tt-10): ok=0; break
                    where.append(q+1); tmp[q]=tmp.get(q,0)+c
                if ok: break
                tt+=1
            if tt>=steps: times[o,i]=(steps,None); continue
            if spin and tt>t0_+2: times[o,i]=(steps,None); skip[0]+=1; continue
            pv[o]=tt
            late=max(late,tt-t)
            for q,c in tmp.items(): fill[q+1]+=c
            times[o,i]=(tt,where)
        order=sorted(times.items(),key=lambda q:q[1][0]); fails=0
        for (o,i),(t,where) in order:
            if where is None or t>=steps: continue
            t0,bl=res[o]['keys'][i]; 
            if not bl: put_[o,t]=(t0,None); continue
            e=steps
            for j in range(i+1,len(res[o]['keys'])):
                if times[o,j][1] is not None: e=times[o,j][0]; break
            l=[]; bad=0
            for b,w in zip(bl,where):
                bits=0
                for q in range(w-1,e): bits|=1<<(q+1)
                c=find(b[2]*b[3],bits)
                if c is None: bad+=1; continue
                for u,q in enumerate(b[5]): cells_at[w].append((cell(ix[q]),(c+u)*64))
                l.append((b[0],b[1],b[2],b[3],gp[b[4]],c))
            fails+=bad; put_[o,t]=(t0,l)
        report.append('  sprites: pictures late by up to %d steps, pieces without room %d, cells a step at most %d, free cells %d of %d, turns left out %s'%(late,fails,max(len(c) for c in cells_at[1:]),sum(1 for c in use_ if not c),ncell,skip))
        # places
        for o,r in res.items():
            s=slot[o]; cur=None
            for t in range(steps):
                if (o,t) in put_:
                    t0,l=put_[o,t]
                    if not l: cur=None; ev[t][s]=(None,None,[]); on[t,s]=0; continue
                    x0=min(b[0] for b in l); y0=min(b[1] for b in l); cur=(t0,x0,y0); first=l
                if cur:
                    dd=np.round(r['an'][t]-r['an'][cur[0]]).astype(int); x[t,s]=cur[1]+dd[0]+32; y[t,s]=cur[2]+dd[1]+64; on[t,s]=1
                    if (o,t) in put_: ev[t][s]=[int(x[t,s]),int(y[t,s]),[(b[0]-x0,b[1]-y0,b[5]*2,int(b[4])|0x80|(0x100 if b[2]==2 else 0)|(0x3000 if b[3]==4 else 0x1000 if b[3]==2 else 0)) for b in l]]
        # the bar, and small lights
        def small(ix_): 
            c=spare[6+have.setdefault('s',0)]; have['s']+=1; cells_at[0].append((cell(ix_),c*64)); return c
        bar=np.zeros((16,48),'u1'); bar[0:5,0:46]=1; last=[None]*3; have={}
        for t in range(steps):
            f=t*112/600*.4; b=bar.copy(); b[1:4,1:1+int(round(f))]=2
            for i in range(3):
                q=b[:,i*16:i*16+16]; 
                if last[i]==q.tobytes(): on[t,i]=1; x[t,i]=x[t-1,i]; y[t,i]=y[t-1,i]; continue
                last[i]=q.tobytes(); w=0 if t==0 else t
                # two places of memory by turns
                c=spare[i*2+have.get(i,0)%2]; have[i]=have.get(i,0)+1
                cells_at[w].append((cell(q),c*64)); x[t,i]=200+i*16+32; y[t,i]=13+64; on[t,i]=1; ev[t][i]=[int(x[t,i]),int(y[t,i]),[(0,0,c*2,0x8F)]]
        def glow(r,a): A,B,C=(6,7,3) if n=='b' else (5,8,9); g=np.zeros((16,16),'u1'); yy,xx=np.mgrid[:16,:16]; d=np.hypot(xx-7.5,yy-7.5); g[d<=r]=A; g[d<=r*.66]=B; g[d<=r*.3]=C if a else B; return g
        def eye(r): g=np.zeros((16,16),'u1'); yy,xx=np.mgrid[:16,:16]; d=np.hypot(xx-7.5,(yy-7.5)*1.25); g[d<=r]=5; g[d<=r*.7]=3; g[d<=r*.4]=1; return g
        dots=[small(glow(r,a)) for r,a in dict(f=((2.3,1),(1.6,1),(.9,0)),r=((.9,1),(.8,0),(.8,0)),c=((.9,1),(.8,0),(.8,0)),b=((1.7,1),(1.2,1),(.8,0)))[n]]; eyes=[small(eye(r)) for r in (2.6,2.1,1.6)] if n=='c' else []
        hk2=d['hk2']; want=dict(f=[(i,'d') for i in range(0,96)],r=[(i,'d') for i in range(96)],c=[(200+i,'e') for i in range(14)]+[(100+i,'s') for i in range(0,40,4)]+[(i,'d') for i in range(96)],b=[(i,'d') for i in range(72)])[n]; MAXD=(dict(f=22,r=15,c=34,b=20) if SGX or CD else dict(f=16,r=10,c=26,b=14))[n]; own=[None]*MAXD
        for t in range(steps):
            al={}
            for i,kind in want:
                q=hk2[t,i]
                if q[2]<=0 or not (2<q[0]<637 and 2<q[1]<477): continue
                if kind=='e' and not (3.3<t/60<5 or t/60>9.2): continue
                a=q[3]
                if kind=='d' and a<.08: continue
                al[i]=(q[0]*.4,q[1]*.5,(dots[0 if a>.6 else 1 if a>.3 else 2]) if kind!='e' else eyes[0 if a<.35 else 1 if a<.7 else 2])
            for j in range(MAXD):
                if own[j] and own[j][0] not in al: own[j]=None; ev[t][nslot+j]=(None,None,[])
            has={o[0] for o in own if o}; new=[i for i,_ in want if i in al and i not in has and (hk2[t,i,3]>.9 or t==0 or i>=100)]
            for j in range(MAXD):
                if not own[j] and new: own[j]=[new.pop(0),None]
                if own[j]:
                    X,Y,c=al[own[j][0]]; s=nslot+j; x[t,s]=int(round(X-8))+32; y[t,s]=int(round(Y-8))+64; on[t,s]=1
                    if own[j][1]!=c: own[j][1]=c; ev[t][s]=[int(x[t,s]),int(y[t,s]),[(0,0,c*2,0x8F)]]
        nslot+=MAXD; assert nslot<=48; report.append('  %d slots'%nslot)
        bx,by=tables(n)
    else: nslot=0
    # ---- the programs of the steps
    nb=(nslot+7)//8; lx=ly=None; progs=0; size0=len(stream)
    def things(t): # what changes for step t
        if two or t>=steps: return b''
        o=bytearray(); d=[]
        for s in sorted(ev[t]): 
            X,Y,l=ev[t][s]; 
            if X is None: o+=bytes((s|128,0,0,0,0,0)); continue
            o+=struct.pack('<BHHB',s|128,X&1023,Y&1023,len(l)); 
            for q in l: o+=struct.pack('<BBHH',*q)
        mask_=0
        for s in range(nslot):
            if on[t,s] and s not in ev[t] and t:
                dx,dy=int(x[t,s]-x[t-1,s]),int(y[t,s]-y[t-1,s])
                if dx or dy:
                    if -8<=dx<8 and -8<=dy<8: mask_|=1<<s; d.append((dx&15)<<4|dy&15)
                    else: o+=struct.pack('<BHH',s,int(x[t,s])&1023,int(y[t,s])&1023)
        return bytes(o)+b'\xff'+mask_.to_bytes(nb,'little')+bytes(d)
    def lines(t):
        nonlocal lx,ly
        if two or t>=steps: return 0,b''
        q=[min(i*16,239) for i in range(16)]; f=0; o=b''; a=bx[t].astype(float); b=by[t].astype(float)-np.arange(240)
        ex=lambda v,sub: bytes(int(np.clip(round(v[min(i*16,239)]),0,255)) for i in range(16))
        X=ex(a,0); Y=ex(b+8*0+64,0) # lines: as a distance from the usual line, plus 64
        if X!=lx: f|=2; o+=X; lx=X
        if Y!=ly: f|=4; o+=Y; ly=Y
        return f,o
    def cells(w):
        l=cells_at[w] if not two else []; 
        if not l: return b''
        o=bytearray(); assert len(l)<256; o.append(len(l))
        for c,a in l: cellfix.append((c,None)); o+=struct.pack('<3sH',b'\xEE\xEE\xEE',a)
        return o
    def emit(f,parts_):
        a=len(stream); stream.append(f)
        for p in parts_:
            if isinstance(p,tuple): cb=p[0]; b0=len(stream); stream.extend(cb); [CF.append((b0+1+i*5,p[1][i][0])) for i in range(len(p[1]))]
            else: stream.extend(p)
        assert len(stream)-a<8000; return a
    global CF
    start=None
    for i,b in enumerate(inits): # the beginning, in several programs
        a=emit(8,[far(b)]); start=start if start is not None else a
    if not two:
        l=cells_at[0]
        for i in range(0,len(l),100): cells_at[0]=l[i:i+100]; emit(16,[(cells(0),cells_at[0])])
        cells_at[0]=[]
    f,o=lines(0); th=things(0); emit(1|f|(32 if not two else 0),[far(map0),o,th]); ninit=len(inits)+(-(-len(l)//100) if not two else 0)+1
    for t in range(steps):
        k=(t%L if L else t)//S; j=(t%L if L else t)%S; k=min(k,K-1); f=0; p=[]
        if j==0 and t>0 and (t//S<K or L): f|=1; p.append(far(maps[k]))
        g,o=lines(t+1); f|=g; p.append(o)
        if (t//S<K or L) and parts[k][j] is not None: f|=8; p.append(far(parts[k][j]))
        c=cells_at[t+1] if not two and t+1<=steps else []
        if c: f|=16; p.append((cells(t+1),c))
        if not two and t+1<steps: f|=32; p.append(things(t+1))
        emit(f,p)
    report.append('  programs %d KB, with maps %d KB'%((len(stream)-size0)>>10,(len(stream)-S0[0])>>10)); S0[0]=len(stream)
    bgp=pal; pa=put(b''.join(struct.pack('<H',int(v)) for v in bgp.reshape(-1))+b''.join(struct.pack('<H',int(v)) for v in spal.reshape(-1)))
    if n=='t': SEG['t']=len(tl)
    return dict(start=far(start),ninit=ninit,steps=steps,pal=far(pa),slots=nslot,nb=nb)
CF=[]; S0=[0]; info={}
if __name__=='__main__':
    only=sys.argv[2] if len(sys.argv)>2 else 'tefrcb' if CD else 'tfrcbe'
    for n in only: info[n]=scene(n,256 if n in 'te' else 512,dict(t=239,e=200).get(n,600))
    # digits: tiles for the numbers, 17 signs, upper and lower half
    g=np.fromfile('/tmp/k/digits','u1').reshape(-1,16,8); 
    if len(tl)//32%1: pass
    dg=len(tl)//32+TB*256
    for q in g:
        for h in (q[:8],q[8:]): b=bytearray(32); b[:16:2]=bytes(int((r*P8[::1]).sum()) for r in h); tl.extend(b)
    # the 2 MB: tiles, cells, then music from the next whole KB
    big=bytearray(bigmaps)+bytes(TB*8192-len(bigmaps))+tl if TB else bytearray(tl); at=[]; MB=len(bigmaps); assert MB<=8192*TB
    for c in pk:
        if not CD and (len(big)&8191)+len(c)>8192: big.extend(bytes(8192-(len(big)&8191)))
        at.append(len(big)); big.extend(c)
    for p,c in CF: a=at[c]; stream[p:p+3]=bytes((a&255,a>>8&255,a>>16)) if CD else bytes((a>>13,a&255,0x80+(a>>8&31)))
    if CD:
        stream.extend(bytes(-len(stream)%8192)); big.extend(bytes(-len(big)%2048)); f0=SEG['f']; assert f0<=(RS-RB)*8192,f0; q=[SEG[c] for c in 'frcb']+[len(stream)]; segs=[(len(big)+a-f0,b-a>>13) for a,b in zip(q,q[1:])]; big+=stream[f0:]; del stream[f0:]; assert max(b for a,b in segs)<=24; assert len(big)<=2097152,len(big); print('scenes in the Arcade Card',segs,'title tiles',SEG['t'],'all',len(big)>>10,'KB')
        open(OUT+'/stream.bin','wb').write(stream); open(OUT+'/big.bin','wb').write(big); pickle.dump(dict(info=info,digits=dg,music=0,segs=segs,first=SEG['t']),open(OUT+'/info','wb')); print('\n'.join(report)); sys.exit()
    big.extend(bytes(-len(big)%8192)); mus=open('/tmp/k/music.bin','rb').read() if len(only)==6 else b''; mu=len(big); big.extend(mus)
    print('\n'.join(report)); print('maps in the second part %d KB of %d'%(len(bigmaps)>>10,TB*8)); print('tiles %d KB, cells %d KB (%d), music %d KB: %d of 2048 KB; programs %d of %d KB'%(len(tl)>>10,sum(map(len,pk))>>10,len(pk),len(mus)>>10,len(big)>>10,len(stream)>>10,512-CODE*8))
    open(OUT+'/stream.bin','wb').write(stream); open(OUT+'/big.bin','wb').write(big); pickle.dump(dict(info=info,digits=dg,music=mu),open(OUT+'/info','wb'))
