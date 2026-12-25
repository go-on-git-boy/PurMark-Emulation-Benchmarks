# gen.py : draws everything the game shows and calculates its tables: assets.h, chr.bin (the pictures of the cartridge), notes.s. Own drawings, made by the lines below
import math,random,re,sys,subprocess,numpy as np
from cat import *
from PIL import Image
OUT_=["/* made by gen.py */"]; CHR=[]; BANK={}; LOOK={} # LOOK: only for looking at the drawings
def arr(n,t,v,at=""): v=list(v); OUT_.append(f"static const {t} {at} {n}[{len(v)}]={{{','.join(str(int(x)) for x in v)}}};")
def bank(name,b):
    """a piece of the picture memory, in steps of 1 KB"""
    b=bytes(b); b+=bytes(-len(b)%1024)
    if name.startswith("t_") and len(CHR)&1: CHR.append(bytes(1024)) # the chip takes these in pieces of 2 KB
    BANK[name]=len(CHR); CHR.extend(b[i:i+1024] for i in range(0,len(b),1024)); OUT_.append(f"#define B_{name} {BANK[name]}"); print(f"{name:10s} at {BANK[name]:3d}, {len(b)//1024} KB",file=sys.stderr)
W8=np.array([128,64,32,16,8,4,2,1])
def code(t): return bytes(((t&1)*W8).sum(1).astype("u1"))+bytes(((t>>1)*W8).sum(1).astype("u1")) # 8 by 8 numbers from 0 to 3 -> 16 bytes
def cells(a): h,w=a.shape; return a.reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,8,8)
def allc(a): return b"".join(code(t) for t in cells(a))
def tall(a): h,w=a.shape; return b"".join(code(a[y+k:y+k+8,x:x+8]) for y in range(0,h,16) for x in range(0,w,8) for k in (0,8)) # things in front: 8 by 16 each
def few(C,n,fix=0):
    """cells C to at most n different ones: the most alike are made the same. The first is always empty"""
    U=[np.zeros((8,8),np.uint8)]; idx=[]; cnt=[9999]; key={U[0].tobytes():0}
    for c in C:
        k=c.tobytes()
        if k not in key: key[k]=len(U); U.append(c); cnt.append(0)
        idx.append(key[k]); cnt[key[k]]+=1
    U=np.array(U); m=len(U); cnt=np.array(cnt,float); idx=np.array(idx); full=m
    if m>n:
        lum=np.array([0,1,2,3.2]); F=lum[U].reshape(m,64); B=np.stack([F.reshape(m,8,8)[:,y:y+4,x:x+4].mean((1,2)) for y in (0,4) for x in (0,4)],1)
        D=((F[:,None]-F[None])**2).sum(2)+16*((B[:,None]-B[None])**2).sum(2)*2; np.fill_diagonal(D,1e9); to=np.arange(m); live=np.ones(m,bool)
        while live.sum()>n:
            K=D*np.minimum(cnt[:,None],cnt[None]); K[~live]=1e12; K[:,~live]=1e12; i,j=divmod(int(K.argmin()),m); 
            if cnt[i]<cnt[j]: i,j=j,i
            to[to==j]=i; cnt[i]+=cnt[j]; live[j]=False
        new=np.cumsum(live)-1; idx=new[to[idx]]; U=U[live]
    print("   cells",len(C),"different",full,"kept",len(U),file=sys.stderr); return b"".join(code(u) for u in U),idx,U
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def bayer(h,w): return np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
def ramp(a,y0,y1,c,x0=0,x1=None): # from nothing at y0 to colour c at y1
    h,w=a.shape; x1=x1 or w; y=np.arange(h)[:,None]; t=np.clip((y-y0)/(y1-y0),0,1); m=(t>bayer(h,w)); m[:,:x0]=False; m[:,x1:]=False; a[m]=c
# ---- letters: 8 by 8 for the pages
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
FONT=[np.array([[F[i][2+y]>>x&1 for x in range(8)] for y in range(8)],np.uint8) for i in range(64)]; Z=np.zeros((8,8),np.uint8)
bank("font",b"".join(code(f) for f in FONT)+b"".join(code(np.vstack([Z[:4],f[:4]])) for f in FONT)+b"".join(code(np.vstack([f[4:],Z[:4]])) for f in FONT)) # whole, and the upper and lower half for lines of text that stand between two rows
bank("dark",code(np.ones((8,8),np.uint8))*64)
import os
for f in ("scenes.py","scenes2.py","pages.py"): exec(open(f).read())
