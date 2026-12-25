"""build78.py : puts pictures, figures and the plan of every step together for the cartridge. Writes data.bin (31 banks of 16 KB), tables.s and a preview"""
import sys,os,pickle; os.environ['PLAIN']='1'; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pal78, fit78
from concurrent.futures import ProcessPoolExecutor
from pal78 import RGB
CHS=[2.4,2.4,2.4,2.4]
def setch(c): pal78.CH=c; L=pal78.lab(RGB); pal78.LAB=L; fit78.LAB=L
BAR=[0x14,0x1A,0x0E] # the small bar at the top right: dark, yellow, white
def fitz(a): fr,ch,np_,beh=a; setch(ch); return fit78.zone(fr,np_,behind=beh)
# ---- the pool: 124 strips of 4 KB, 256 columns of 16 bytes each
class Pool:
    def __init__(s): s.rom=np.zeros((124,16,256),np.uint8); s.free=[[(0,256)] for _ in range(124)]; s.seen={}
    def put(s,a,lo=0,slots=None): # a: 16,n bytes (top line first). slots: allowed first columns
        a=np.asarray(a,np.uint8); key=(a.tobytes(),a.shape[1],slots); 
        if key in s.seen: return s.seen[key]
        n=a.shape[1]
        best=None
        for k in range(len(s.free)):
            for i,(b,e) in enumerate(s.free[k]):
                c=[q for q in slots if q>=b and q+n<=e] if slots else ([b] if e-b>=n else [])
                if c and (best is None or e-b<best[0]): best=(e-b,k,i,b,e,c[0])
            if slots and best: break
        if best: _,k,i,b,e,c=best; s.free[k][i:i+1]=[q for q in ((b,c),(c+n,e)) if q[1]>q[0]]; s.rom[k,:,c:c+n]=a[::-1]; s.seen[key]=(k,c); return k,c
        raise SystemExit('the cartridge is full')
    def whole(s): return [k for k in range(124) if s.free[k]==[(0,256)]]
def pack(o): return o[...,0::4]<<6|o[...,1::4]<<4|o[...,2::4]<<2|o[...,3::4]
# ---- figures: colours and strips
def group_fit(pix,n=3,seed=1,it=14):
    L=pal78.lab(pix); rng=np.random.default_rng(seed); L=L[rng.choice(len(L),min(len(L),5000),replace=False)]; best=None
    for _ in range(6):
        c=L[rng.choice(len(L),n)]
        for _ in range(it):
            d=fit78.d2(L,c); m=d.argmin(1); c=np.array([L[m==k].mean(0) if (m==k).any() else L[d.min(1).argmax()] for k in range(n)])
        c=pal78.LAB[pal78.near(c)]; e=fit78.d2(L,c).min(1).sum()
        if best is None or e<best[0]: best=(e,c)
    c=best[1]; r=sorted(map(int,pal78.near(c)),key=lambda q:pal78.LAB[q][0])
    if pal78.LAB[r[0]][0]<42: r[0]=0 # the dark line around everything
    return r
def index(p,cut,pal,dither=15):
    return np.where(p[...,3]>cut,1+fit78.d2(pal78.lab(p[...,:3]).reshape(-1,3),pal78.LAB[np.asarray(pal)]).argmin(1).reshape(p.shape[:2]),0).astype(np.uint8)
def strips(ix,ax,ay):
    """picture of numbers -> [(16,n packed, dx, dy)]"""
    ys=np.where(ix.any(1))[0]; o=[]
    if len(ys)==0: return o
    for y in range(0 if len(ix)==16 else ys[0],ys[-1]+1,16):
        s=np.zeros((16,ix.shape[1]),np.uint8); q=ix[y:y+16]; s[:len(q)]=q; xs=np.where(s.any(0))[0]
        if len(xs)==0: continue
        x0,x1=xs[0],xs[-1]+1; n=(x1-x0+3)//4; c=np.zeros((16,n*4),np.uint8); c[:,:min(n*4,s.shape[1]-x0)]=s[:,x0:x0+n*4]
        while n>0:
            m=min(n,31); o.append((pack(c[:,:m*4]),x0-ax,y-ay)); c=c[:,m*4:]; x0+=m*4; n-=m
    return o
class Space:
    """places that are used for a while: columns of the cartridge's memory, or bytes for lists"""
    def __init__(s,parts): s.parts=parts; s.used=[] # (from,to,begin,end)
    def get(s,n,a,b):
        for p0,p1 in s.parts:
            u=sorted((x,y) for x,y,c,d in s.used if not(d<a or c>b)); at=p0
            for x,y in u:
                if y<=at or x>=p1: continue
                if x-at>=n: break
                at=max(at,y)
            if at+n<=p1: s.used.append((at,at+n,a,b+1)); return at
        return None
AREA=[0xC0,0xE0]
class Movie:
    """one scene: slots (figures on the screen in a fixed order), loads, lists"""
    def __init__(m,pool,cap=16,lead=14): m.pool=pool; m.col=Space([(0,256),(256,504)]); m.heap=Space([(0,1984)]); m.loads=[[] for _ in range(601)]; m.first=[]; m.lists=[[] for _ in range(601)]; m.firstlists=[]; m.room=[cap]*601; m.slots=[]; m.pokes=[[] for _ in range(601)]; m.lead=lead; m.shape={}; m.res={}
    def picture(m,ss,pal,a,b):
        """a picture that is shown from step a to b: returns the address of its list"""
        n=sum(s[0].shape[1] for s in ss); lead=min(a,m.lead); t0=a-lead; cs=[]
        for s in ss:
            c=m.col.get(s[0].shape[1],t0 if a>12 else -1,b)
            if c is None: raise SystemExit(f'no room for figures at step {a}, {n} columns, used {sum(y-x for x,y,c,d in m.col.used if not(d<t0 or c>b))} while {[ (y-x,c,d) for x,y,c,d in m.col.used if not(d<t0 or c>b) and y-x>8]}')
            cs.append(c); k,sc=m.pool.put(s[0]); left=s[0].shape[1]
            if a<=12: m.first.append((k,sc,c,left)); continue
            t=t0
            while left:
                if t>=a: raise SystemExit(f'too much to load before step {a}, {n} columns')
                q=min(left,m.room[t]); 
                if q>0: m.loads[t].append((k,sc,c,q)); m.room[t]-=q; left-=q; sc+=q; c+=q
                t+=1
        rec=[len(ss)]
        for s,c in zip(ss,cs): rec+=[c&255,pal<<5|(32-s[0].shape[1]),AREA[c>>8],int(round(s[1]))&255,int(round(s[2]))&255]
        h=m.heap.get(len(rec),t0 if a>12 else -1,b)
        if h is None: raise SystemExit('no room for lists')
        [m.shape.__setitem__((h,t),rec) for t in range(a,b+1)]; (m.firstlists if a<=12 else m.lists[a-1]).append((h,rec)); return h
    def direct(m,s):
        """a small picture of one strip that stays the whole scene, with palette 7: the slot itself says where it is"""
        n=s.shape[1]; c=m.col.get(n,-1,600); k,sc=m.pool.put(s); m.first.append((k,sc,c,n)); h=0x10000|(AREA[c>>8]|n-1)<<8|c&255
        for t in range(600): m.shape[h,t]=[1,0,0,0,0,0]
        return h
    def fig(m,f,pal,pals):
        """f: Fig. pal: number 4..7 of the palette"""
        tl=[None]*600; t=0
        while t<600:
            if f.tl[t] is None: t+=1; continue
            k=f.tl[t][0]; e=t
            while e+1<600 and f.tl[e+1] and f.tl[e+1][0]==k: e+=1
            if (f.name,k) in m.res and m.res[f.name,k][1]>=e: h=m.res[f.name,k][0]; ss=m.res[f.name,k][2]
            else:
                b=e; # stays while it comes back soon
                for u in range(e+1,600):
                    if f.tl[u] and f.tl[u][0]==k and u-b<=getattr(f,'keep',70): b=u
                    elif u-b>getattr(f,'keep',70): break
                p,ax,ay=f.src[k]; ss=[]; ss=strips(index(p,f.cut,pals),ax,ay); sh=[f.tl[u][1:] for u in range(t,b+1) if f.tl[u] and f.tl[u][0]==k]; ss=[q for q in ss if any(-15<=y+q[2]<=222 and -4*q[0].shape[1]<x+q[1]<160 for x,y in sh)]; h=m.picture(ss,pal,t,b) if ss else None; m.res[f.name,k]=(h,b,ss)
            for u in range(t,e+1):
                if h is not None:
                    x,y=f.tl[u][1:]
                    if not any(-16<y+q[2]<223 for q in ss): continue
                    x=int(np.floor(x+.5)); y=int(np.floor(y+.5)); bad=[q for q in ss if not -24<=y+q[2]<=231 and 0<((y+int(round(q[2]))+24)&255)-8<239]
                    if bad: m.ghosts=getattr(m,'ghosts',0)+1; continue
                    y+=24
                    tl[u]=(h,x&255,y&255) # a cat that far above is cut already
            t=e+1
        if any(tl):
            on={t for t in range(600) if tl[t]}; at=len(m.slots)
            while at and not any(m.slots[at-1][t] for t in on): at-=1
            if at<len(m.slots): m.slots[at]=[a or b for a,b in zip(m.slots[at],tl)]
            else: m.slots.append(tl)
    def stream(m,vec):
        """bytes of every step. vec: address of the list of pages for every step"""
        out=[]; now=[(None,0,0)]*len(m.slots); lastv=None
        for t in range(600):
            b=bytearray([0])
            if vec[t]!=lastv: b[0]|=1; b+=bytes([vec[t]&255,vec[t]>>8]); lastv=vec[t]
            if m.loads[t]: b[0]|=2; b.append(len(m.loads[t])); [b.extend((k,sc,c&255,n|(c>>8)<<7)) for k,sc,c,n in m.loads[t]]
            if m.lists[t]: b[0]|=4; b.append(len(m.lists[t])); [b.extend((h+0x1800&255,h+0x1800>>8,len(r),*r)) for h,r in m.lists[t]]
            if m.pokes[t]: b[0]|=8; b.append(len(m.pokes[t])); [b.extend(p) for p in m.pokes[t]]
            s=bytearray()
            for i,tl in enumerate(m.slots):
                w=tl[t] or (None,0,0); o=now[i]
                if w[0]==o[0] and (w[0] is None or w==o): continue
                dx=(w[1]-o[1]+128&255)-128; dy=(w[2]-o[2]+128&255)-128
                if w[0]==o[0] and -7<=dx<=7 and -8<=dy<=7: s+=bytes((i,(dx+8)<<4|(dy+8)))
                elif w[0] is None: s+=bytes((i,1))
                else: h=w[0]+0x1800 if w[0]<0x10000 else w[0]&0xffff; s+=bytes((i,0,h&255,h>>8,w[1],w[2]))
                now[i]=w
            if s: b[0]|=16; b+=s+b'\xff'
            out.append(bytes(b))
        return out
def crowd_check(m,recs):
    """most objects in one strip"""
    w=(0,)
    for t in range(600):
        z=[0]*16
        for tl in m.slots:
            if tl[t]:
                r=recs[t].get(tl[t][0]) if 0 else m.shape[tl[t][0],t]
                for i in range(r[0]):
                    dy=r[5+i*5]; v=((dy+tl[t][2])&255)-8
                    if v<0: continue
                    if v>>4 and v>>4<15: z[(v>>4)-1]+=1
                    if v&15 and v>>4<14: z[v>>4]+=1
        if max(z)>w[0]: w=(max(z),t,z)
    return w
