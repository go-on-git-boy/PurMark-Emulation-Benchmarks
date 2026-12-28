# gamart.py : the pictures of the Gamate. Its chip only shows a memory of 256 by 200 points in two planes: the program puts every picture together itself,
# eight lines and one plane at a time. 0 is light and 3 is dark. The cartridge has 32 blocks of 16 KB
from art import *
LEV=("2" "2113" "2" "2" "2" "3" "1" "2" "1" "3" "0" "0" "3","2" "2331" "2" "3" "3" "3" "1" "1" "0" "1" "0" "0" "3","0" "0123" "1" "1" "1" "2" "2" "1" "1" "3" "0" "0" "3")
def pack(r,p): return bytes(sum((r[i+k]>>p&1)<<(7-k) for k in range(8)) for i in range(0,len(r),8))
def scenes(g):
    H,LAND,arr,define=(g[k] for k in ("H","LAND","arr","define")); OB=g["OB"]; V=H-8; Bs=g["Bs"]; nid=0; lo=[]; hi=[]; iw=[]; ih=[]; ib=[]; mir=[]
    B=[bytearray() for _ in range(32)]
    for n in range(4):
        if n<3:
            P=list(dots(g["PICT"][n])); row=lambda y:P[y*256:y*256+256]; first=LAND if n<2 else Bs[2]; m={i:3-int(c) for i,c in enumerate(LEV[n])}
            if n<2: code={1:0,5:0,2:1,3:2,4:3}; A=([1,2,2,0],[1,0,0,2])[n]; C=([2,3,3,1],[0,3,2,2])[n]
            else: code={1:3,2:2,3:1,4:0}; A=C=[0,1,2,3]
            for b,t in enumerate((A,C) if n<2 else (A,)):
                for p in (0,1):
                    d=B[2+n*4+b*2+p] if n<2 else B[12+p]
                    if n==2: define("WATER",len(d)) if p==0 else None
                    for y in range(first,V,2):
                        r=[t[code.get(c,0)] for c in row(y)]*2
                        for s in range(8): d+=pack(r[s:s+416],p)[:52]
            for p in (0,1):
                for y in range(first):
                    r=[m[c] for c in row(y)[:128]]*4
                    for s in (0,2,4,6): B[10+n*2+p]+=pack(r[s:s+288],p)
        for nm,L in OB[n]:
            define(nm,nid+len(mir)*0)
            for im in L:
                w,h=im.size; hb=h; px=list(dots(im)); nid+=1
                lums=sorted((p[0]*3+p[1]*6+p[2])/10 for p in px if p[3]>127); l0,h0=lums[len(lums)*3//10],lums[len(lums)*7//10]
                q=[[0 if p[3]<128 else 1+(l<=h0)+(l<l0) for p in px[y*w:y*w+w] for l in ((p[0]*3+p[1]*6+p[2])/10,)] for y in range(h)]
                while not any(q[0]) and h>1: q.pop(0); h-=1 # empty lines above are left out
                o=[[0]+r+[0] for r in q]; o=[[0]*(w+2)]*(h>8)+o; h=len(o); e=[r[:] for r in o]
                if h>8: # a dark edge, so that it can be seen on anything
                    for y in range(h):
                        for x in range(w+2):
                            if o[y][x]==0 and any(0<=y+b<h and 0<=x+a<w+2 and o[y+b][x+a] for a,b in ((1,0),(-1,0),(0,1),(0,-1))): e[y][x]=4
                for f in (0,1) if nm in ("FOE","CRIT") else (0,):
                    k=len(lo); at=len(B[16+n*4]); wb=(w+2+6+7)//8
                    if f: mir[-1]=k
                    else: mir.append(k); g.setdefault("PRIME",[]).append(k)
                    ib.append(hb-h); lo.append(at&255); hi.append((at>>8)+0xA0); iw.append(wb); ih.append(h)
                    for s in range(4):
                        rr=[([0]*(2*s)+(r[::-1] if f else r)+[0]*16)[:wb*8] for r in e]; d=B[16+n*4+s]
                        for c in range(wb):
                            cut=[r[c*8:c*8+8] for r in rr]
                            d+=bytes(255-sum((v>0)<<(7-i) for i,v in enumerate(r)) for r in cut)
                            for p in (0,1): d+=bytes(sum((min(v,3)>>p&1)<<(7-i) for i,v in enumerate(r)) for r in cut)
    arr("im_n","u8",g["PRIME"]); arr("im_m","u8",mir)
    for n_,v in (("im_l",lo),("im_h",hi),("im_w",iw),("im_y",ih),("im_b",[v&255 for v in ib])): arr(n_,"u8",v,"")
    font=b"".join(bytes(sum(v<<(7-x) for x,v in enumerate(glyph(chr(32+i))[y*8:y*8+8])) for y in range(8)) for i in range(64)); arr("FONT","u8",font,"__attribute__((section(\".farc\"))) ")
    print("blocks",[len(b) for b in B]); assert max(map(len,B))<=0x4000
    for b in B: g["DATA"].extend(b+bytes(0x4000-len(b)))
    define("BIG_TITLE",'large(10,"GAMATE"); large(32,"BENCHMARK");')
