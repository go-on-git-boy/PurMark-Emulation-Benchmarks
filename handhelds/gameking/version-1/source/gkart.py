# gkart.py : the pictures of the GameKing. 48 by 32 points in four greys, 0 is light and 3 is dark. The same small drawings as on the PV-1000 (pvart.py)
from pvart import *
from pics import FONT as TINY
#      .kcgwry  which grey each colour becomes, behind and in front
BEHIND=("0301122","0301121","0210030","0301122")
FRONT=(".302321",".302033",".013032",".010302")
def scenes(g):
    H,LAND,arr,define=(g[k] for k in ("H","LAND","arr","define")); Bs=g["Bs"]
    for n,P in enumerate(pictures(LAND,H,Bs,g["floors"])): arr(f"PIC{n}","u8",[int(BEHIND[n][c]) for r in P for c in r])
    idx=[]; mir=[]; data=[]; bs=[box(q) for q in SIZES]
    for n in range(4):
        for nm,Ls in OBS[n]:
            define(nm,len(idx))
            for ai,a in enumerate(Ls):
                bx_=(BOX.get(nm) or bs)[ai if nm not in ONE else 0]//4; w=len(a[0])
                for m in ((0,1) if nm in("FOE","CRIT") else (0,)):
                    q=flip(a) if m else a; o=len(data); data+=[w,len(a),(bx_-w+1)//2&255,((bx_-len(a)) if nm in LOW else (bx_-len(a))//2)&255]+[255 if FRONT[n][K.index(c)]=="." else int(FRONT[n][K.index(c)]) for r in q for c in r]
                    if m: mir.append(o)
                    else: idx.append(o)
                if nm not in("FOE","CRIT"): mir.append(o)
    arr("objo","u16",idx); arr("objm","u16",mir); arr("objl","u8",data)
    LH=g["LH"]; wide=g["wide"]; arr("LSP","u8",[max(3,round(3+l*12/(LH//4))) for l in range(LH//4)]); arr("RWI","u8",[max(1,round(wide(l*4+2)/4)) for l in range(LH//4)])
    arr("TINY","u8",[v for i in range(32,96) for v in TINY.get(chr(i),[0]*5)])
    src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"letters.py")).read(); L={}; exec(src[src.index("L={"):src.index("def rows")],L); L=L["L"]
    t="GAMEKING"; arr("BIGF","u8",[int(v,16) for c in t for v in L[c].split()])
