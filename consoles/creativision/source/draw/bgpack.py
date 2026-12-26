"""pack.py: a background of 128 by 96 colour numbers -> two streams of one byte per 4 dots (which of two colours; the two colours)"""
import numpy as np
def split(T,two,DD):
    b,F,Bk=two(np.repeat(T,2,1))              # 48 rows of 32 squares, each square 4 dots of 2 points
    n=np.packbits(b,axis=-1)[...,0]; c=(F<<4|Bk)
    # one colour only: no matter which bits; keep the colour byte of the neighbour
    for y in range(T.shape[0]):
        for x in range(32):
            if b[y,x].all() or not b[y,x].any():
                col=F[y,x] if b[y,x].all() else Bk[y,x]
                for q in ([c[y,x-1]] if x else [])+([c[y-1,x]] if y else []):
                    if q>>4==col: c[y,x]=q; n[y,x]=255; break
                    if q&15==col: c[y,x]=q; n[y,x]=0; break
    return n.astype(np.uint8),c.astype(np.uint8)
def lz(d,back=(1,2,32,64),win=64):
    """tokens: 0..63: n+1 literals; 64+: (kind<<?) copy of length 2..  from one of the offsets 1,2,32,64"""
    n=len(d); cost=[0]*(n+1); choice=[None]*n
    for i in range(n-1,-1,-1):
        best=(1e9,None)
        for l in range(1,33):
            if i+l>n: break
            c=cost[i+l]+1+l
            if c<best[0]: best=(c,('l',l))
        for k,o in enumerate(back):
            if o>i: continue
            l=0
            while l<32 and i+l<n and d[i+l]==d[i+l-o]:
                l+=1; c=cost[i+l]+1
                if c<best[0]: best=(c,('c',k,l))
        cost[i],choice[i]=best
    out=bytearray(); i=0
    while i<n:
        t=choice[i]
        if t[0]=='l': l=t[1]; out.append(l-1); out+=bytes(d[i:i+l]); i+=l
        else: _,k,l=t; out.append(0x80|k<<5|(l-1)); i+=l
    out.append(0x7F)     # end
    return bytes(out)
