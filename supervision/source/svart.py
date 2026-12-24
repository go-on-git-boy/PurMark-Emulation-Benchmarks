# svart.py : the pictures of the Supervision. No chip helps here: the program itself puts every picture together in memory, four points in a byte.
# 0 is light and 3 is dark. In things in front 0 lets through what is behind. Each scene has two blocks of 16 KB: land, and sky with the things
from art import *
# how light each of art.py's colours is, 0 dark to 3 light: sky, land, ...
LEV=("2" "2113" "2" "2" "2" "3" "1" "2" "1" "3" "0" "0" "3","2" "2331" "2" "3" "3" "3" "1" "1" "0" "1" "0" "0" "3","0" "0123" "1" "1" "1" "2" "2" "1" "1" "3" "0" "0" "3")
pack=lambda r:bytes(r[i]|r[i+1]<<2|r[i+2]<<4|r[i+3]<<6 for i in range(0,len(r),4))
def scenes(g):
    W,H,LAND,arr,define,near=(g[k] for k in ("W","H","LAND","arr","define","near")); OB=g["OB"]; V=H-8; Bs=g["Bs"]; nid=0; ob=[]; om=[]
    def block(parts): # name, bytes
        b=bytearray()
        for n,d in parts:
            if n[:6]=="TABLES": b+=bytes(0x3E00-len(b)) # the same place in every block
            define(n,0x8000+len(b)); b+=d
        assert len(b)<=0x4000,(parts[0][0],len(b)); print(parts[0][0],len(b)); g["DATA"].extend(b+bytes(0x4000-len(b)))
    page=lambda f:bytes(f(d) for d in range(256))
    four=lambda f:page(lambda d:sum(f(d>>(2*i)&3)<<(2*i) for i in range(4)))
    shifts=b"".join(page(lambda d:(d<<(2*s))&255)+page(lambda d:d>>(8-2*s)) for s in (1,2,3))+four(lambda v:0 if v else 3)
    for n in range(4):
        land=b""
        if n<3:
            P=list(dots(g["PICT"][n])); row=lambda y:P[y*256:y*256+256]; first=LAND if n<2 else Bs[2]; m={i:3-int(c) for i,c in enumerate(LEV[n])}
            if n==0: code={1:0,5:0,2:1,3:2,4:3}; A=[1,2,2,0]; B=[2,3,3,1]
            elif n==1: code={1:0,5:0,2:1,3:2,4:3}; A=[1,0,0,2]; B=[0,3,2,2]
            else: code={1:3,2:2,3:1,4:0}; A=[0,1,2,3]; B=A
            strips=b""
            for y in range(first,V,2): r=[code.get(c,0) for c in row(y)]; r=r+r[:163]; strips+=b"".join(pack((r[s:]+[0]*4)[:416]) for s in range(4))
            tabs=four(lambda v:A[v])+four(lambda v:B[v]); far=[m[c] for y in range(first) for c in row(y)]
            sky=b"".join(pack((far[y*256:y*256+128]*3)[s:s+288]) for y in range(first) for s in (0,2))
        things=b""; at=[]
        for nm,L in OB[n]:
            define(nm,nid)
            for im in L:
                w,h=im.size; px=list(dots(im)); W2=-(-w//4)*4; nid+=1
                lums=sorted((p[0]*3+p[1]*6+p[2])/10 for p in px if p[3]>127); lo,hi=lums[len(lums)*3//10],lums[len(lums)*7//10]
                q=[[0 if p[3]<128 else 1+(l<=hi)+(l<lo) for p in px[y*w:y*w+w] for l in ((p[0]*3+p[1]*6+p[2])/10,)]+[0]*(W2-w) for y in range(h)]
                o=[r[:] for r in q]
                if h>8: # a dark edge, so that it can be seen on anything
                    for y in range(h):
                        for x in range(W2):
                            if q[y][x] and any(not(0<=y+b<h and 0<=x+a<W2) or not q[y+b][x+a] for a,b in ((1,0),(-1,0),(0,1),(0,-1))): o[y][x]=3
                for mir in range(2 if nm in ("FOE","CRIT") else 1):
                    (om if mir else at).append((len(things),W2//4,h)); things+=b"".join(b"\0"+pack(r[::-1] if mir else r)+b"\0" for r in o)
                if nm not in ("FOE","CRIT"): om.append(at[-1])
        ob+=at
        if n<2: block([(f"LAND{n}",strips),(f"TABLES{n}",tabs)]); block([(f"SHIFTS{n}",shifts),(f"SKY{n}",sky),(f"THINGS{n}",things)])
        elif n==2: block([(f"SKY2",sky)]); block([(f"SHIFTS2",shifts),(f"LAND2",strips),(f"THINGS2",things),(f"TABLES2",tabs)])
        else:
            font=b"".join(bytes(sum(v<<x for x,v in enumerate(glyph(chr(32+i))[y*8:y*8+8])) for y in range(8)) for i in range(64))
            block([("SHIFTS3",shifts),("THINGS3",things),("FONT",font)])
    arr("ob_l","u8",[a&255 for a,w,h in ob]); arr("ob_h","u8",[a>>8 for a,w,h in ob]); arr("om_l","u8",[a&255 for a,w,h in om]); arr("om_h","u8",[a>>8 for a,w,h in om]); arr("ob_w","u8",[w for a,w,h in ob]); arr("ob_y","u8",[h for a,w,h in ob])
    define("BIG_TITLE",'large(10,"SUPERVISION"); large(32,"BENCHMARK");')
    open("sv_assets.h","w").write("\n".join(l for l in g["O"] if l.startswith(("#define SHIFTS","#define TABLES")))+"\n") # for the assembler
