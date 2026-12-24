# ps.py OUT.c [CHECK] [ONLY] : the PocketStation's version of the logic and its tables as C. ONLY 0 to 3 repeats one scene without an end, for measuring
import sys,os
from common import *
from logic import LOGIC,ROWS,RAY
import cgen
CHECK=int(sys.argv[2],16) if len(sys.argv)>2 else 0x01926525; ONLY=int(sys.argv[3]) if len(sys.argv)>3 else 9
W,H,HZ=32,32,12; HZT=32; PACE=eval(os.environ.get("PACE","[2,2,2,2]")); STEPS=[336//p for p in PACE]
HILL=6; T=tables(W,H,HZ,0,fov=64); G=H-HZ; BW=4; NR=8
m=cgen.C()
PN=dict(ship="sship",ufo0="ufo0",ufo1="ufo0",tree0="tree0",tree1="tree1",cloud="scloud",shot="shot",dot="dot",boom="boom0",me="sme",car0="car0",car1="car1",man0="sman0",man1="sman1",fan="sfan",rob0="rob0",rob1="rob1")
bits=lambda r: sum(1<<(7-i) for i,v in enumerate(r) if v)
pics=[]
for n in PN.values(): # for every line what stays and what is set
    for r in cell(n,8): pics+=[bits([v==" " for v in r]),bits([v=="#" for v in r])]
tab=dict(T); land=tab.pop("land"); hv=hills(256,HILL); tab["HILLS"]=[bits(hv[y][x:x+8]) for y in range(HILL) for x in range(0,256,8)]
tab["LAND"]=[v for l in land for v in [bits(l[x:x+8]) for x in range(0,W,8)]]; tab["LH"]=[d*32>>8 for d in range(G)]; tab["LL"]=[d*32&255 for d in range(G)]
fl=["#.#.#.#.","........","#.......","........","#.......","........","#.......","........"]; tab["FLOOR"]=[bits([fl[r][(x+t)&7]=="#" for x in range(8)]) for t in range(8) for r in range(8)]
tab["BIT"]=[128>>k for k in range(8)]; tab["LEFT"]=[255^(255>>k) for k in range(8)]; tab["MESH"]=[0x88,0x22]; tab["DARK"]=[0x55,0xAA]; tab["PALE"]=[0x88,0,0x22,0]
tab["WALLA"]=[0xFF,0xAA]; tab["WALLB"]=[0x77,0x55]; tab["FLOORA"]=[0x88,0,0x22,0]; tab["PICS"]=pics
tab["FONT"]=[v<<1 for c in LETTERS for v in FONT[c]]
tab["MIRROR"]=[int(f"{v:08b}"[::-1],2) for v in range(256)]
S={}; TX=[]
def say(s): # place and length of a text
    if len(s)&1: s+=" "
    if s not in S: S[s]=len(TX); TX.extend(LETTERS.index(c) for c in s)
    return f"{len(s)},{S[s]}"
for n in NAMES: say(n)
TITLE=f"text(0,1,{say('POCKET')}); text(0,9,{say('STATION')}); text(0,17,{say('BENCH-')}); text(0,25,{say('MARK 1')})"
RES="two(lowest[0]); hexa(0,1,num); two(lowest[1]); hexa(2,1,num); two(lowest[2]); hexa(0,9,num); two(lowest[3]); hexa(2,9,num)\n"
RES+=f"    hexa(0,17,c0); hexa(1,17,c1); hexa(2,17,c2); hexa(3,17,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(0,25,{say('RIGHT')})\n    else: text(0,25,{say('WRONG')})\n    text(3,25,{say('V1')})"
NM=5
C=dict(ALL=H,W=W,H=H,HZ=HZ,HILL=HILL,LOGW=5,WAVE=32,LOGB=2,BW=BW,BAR=0,NAMED=16,CX=W//2+32,GROUND=G,NT=8,GAP=8,NU=2,UY=6,REACH=19,SHY=32+29,FOOT=1,NC=2,NM=NM,NF=1,NB=2,NR=NR,DEEP=40,MID=16,WALK=1,PAUSE=4*HZT,ONLY=ONLY,LEFTM=4,RIGHTM=28,TOPM=9,LOWM=31,NEAR=6,NOISE=24,HZT=HZT,**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)})
i=lambda n:C["P_"+n]
tab.update(UFO=[i("ufo0")]*4,TREE=[i("tree0"),i("tree0"),i("tree0"),i("tree1")],CAR=[i("car0"),i("car0"),i("car0"),i("car1")],ROBOT=[i("rob1"),i("rob0"),i("rob0"),i("rob0")],
    CLX=[20,50,85],CLY=[4,7,5],UX=[b8(-20),16],GAPS=[8*k for k in range(8)],SHOT=[round(14*(1-k/16)) for k in range(16)],PACE=PACE,STEPS=STEPS,BARN=[s//10 for s in STEPS],TUNEV=[p for p in PACE],FANX=[5],FANY=[14],TEXT=TX,PARTP=[0,6,12,18])
tab["HOPS"]=[v//2 for v in tab["HOPS"]]
tab["PERH"]=[round(1998848/(4*f))>>8 for f in NOTE]+[0]*3; tab["PERL"]=[round(1998848/(4*f))&255 for f in NOTE]+[0]*3
m.arr={k+"_":n for k,n in dict(tx=8,uz=2,boom=2,cz=2,lane=2,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,hh=NR+1,how=NR+1,seen=2,at_c=2,rob=2,hit=2,hx_=2,lowest=4).items()}
src=(LOGIC+ROWS+RAY).replace("TITLE",TITLE).replace("RESULT",RES).replace("part*6","PARTP[part]")
src+="""
def wait(n):
    while ticks()<n: halt()
    sc+=ticks(); tick0()
    if sc>=HZT:
        sc-=HZT
        if count<low: low=count
        count=0
"""
m.const=C; m.tab=tab; m.code(logic(src,set(C)|set(tab)|set(FN)))
open(sys.argv[1],"w").write(m.text())
