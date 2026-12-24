# ti.py MODEL OUT.c [CHECK] [ONLY] : the calculators' version of the logic and its tables as C. MODEL ti83p (96 points wide) or ti85 (128). ONLY 0 to 3 repeats one scene without an end, for measuring
import sys,os
from common import *
from logic import LOGIC,ROWS,RAY
import cgen
MODEL=sys.argv[1]; WIDE_=MODEL=="ti85"; CHECK=int(sys.argv[3],16) if len(sys.argv)>3 else 0; ONLY=int(sys.argv[4]) if len(sys.argv)>4 else 9
W,H,HZ=128 if WIDE_ else 96,64,24; HZT=32; PACE=eval(os.environ.get("PACE","[3,3,3,4]")); STEPS=[336//p for p in PACE]
HILL=8; T=tables(W,H,HZ,0,fov=64); G=H-HZ; BW=W//8; NR=W//4; REACH=W//2+8
m=cgen.C()
PN=[n for n in P if not n.startswith("s") or n in("ship","shot")]
bits=lambda r: sum(1<<(7-i) for i,v in enumerate(r) if v)
pics=[]
for n in PN: # 16 lines: two bytes that stay, two that are set
    for r in cell(n,16): a=[v!=" " for v in r]; b=[v=="#" for v in r]; pics+=[bits(a[:8]),bits(b[:8]),bits(a[8:]),bits(b[8:])]
tab=dict(T); land=tab.pop("land"); hv=hills(256,HILL); tab["HILLS"]=[bits(hv[y][x:x+8]) for y in range(HILL) for x in range(0,256,8)]
tab["LAND"]=[v for l in land for v in [bits(l[x:x+8]) for x in range(0,W,8)]+[0]*(16-BW)]; tab["LH"]=[d*128>>8 for d in range(G)]; tab["LL"]=[d*128&255 for d in range(G)]
fl=["#.#.#.#.","........","#.......","........","#.......","........","#.......","........"]; tab["FLOOR"]=[bits([fl[r][(x+t)&7]=="#" for x in range(8)]) for t in range(8) for r in range(8)]
tab["BIT"]=[128>>k for k in range(8)]; tab["LEFT"]=[255^(255>>k) for k in range(8)]; tab["MESH"]=[0x88,0x22]; tab["DARK"]=[0x55,0xAA]; tab["PALE"]=[0x88,0,0x22,0]
tab["WALLA"]=[0xFF,0xAA]; tab["WALLB"]=[0x77,0x55]; tab["FLOORA"]=[0x88,0,0x22,0]; tab["PICS"]=pics
tab["FONT"]=[v<<1 for c in LETTERS for v in FONT[c]]
S={}; TX=[]
def say(s): # length and place of a text
    if len(s)&1: s+=" "
    if s not in S: S[s]=len(TX); TX.extend(LETTERS.index(c) for c in s)
    return f"{len(s)},{S[s]}"
for n in NAMES: say(n)
o=2 if WIDE_ else 0 # the pages stand in the middle
def line(x,y,s): return f"text({x+o},{y},{say(s)})"
TITLE=line(1,2,"TI-85" if WIDE_ else "TI-83 PLUS")+"; "+line(1,10,"BENCHMARK")+"; "+line(1,24,"4 SCENES 42 SECONDS")+"; "+line(1,32,"PLAYS BY ITSELF")+"; "+line(1,46,"VERSION 1")
RES=line(1,1,"RESULTS")+f"; text({8+o},1,{say('FPS')})\n"
for k in range(4): RES+=f"    text({1+o},{10+7*k},{say(NAMES[k])}); two(lowest[{k}]); hexa({8+o},{10+7*k},num)\n"
RES+=f"    text({1+o},41,{say('CHECK')}); hexa({5+o},41,c0); hexa({6+o},41,c1); hexa({7+o},41,c2); hexa({8+o},41,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: {line(1,48,'AS IT SHOULD BE')}\n    else: {line(1,48,'NOT AS IT SHOULD BE')}\n    {line(1,57,'VERSION 1')}"
NT,NU,NC,NM,NF,NB=knob('NT',16),knob('NU',6),knob('NC',8),knob('NM',18),4,4
C=dict(ALL=H,W=W,H=H,HZ=HZ,HILL=HILL,LOGW=5,WAVE=32,LOGB=4,BW=BW,BAR=1,NAMED=16,CX=W//2+32,GROUND=G,NT=NT,GAP=64//NT,NU=NU,UY=14,REACH=REACH,SHY=32+54,FOOT=9,NC=NC,NM=NM,NF=NF,NB=NB,NR=NR,DEEP=knob('DEEP',60),MID=32,WALK=1,PAUSE=4*HZT,ONLY=ONLY,NEAR=7,LEFTM=8,RIGHTM=W-8,TOPM=22,LOWM=56,NOISE=24,HZT=HZT,**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)})
i=lambda n:C["P_"+n]
tab.update(UFO=near8(i("ufo0"),i("ufo1"),i("ufo2")),TREE=near8(i("tree0"),i("tree1"),i("tree2"),i("treed")),CAR=near8(i("car0"),i("car1"),i("car2"),i("card")),ROBOT=[i("rob2"),i("rob1"),i("rob0"),i("rob0")],
    CLX=[10,50,95],CLY=[7,13,9],UX=[b8(v) for v in(-30,20,-5,35,-18,8,30,-38)][:NU],CARZ=[5+56*k//NC for k in range(NC)],GAPS=[64//NT*k for k in range(NT)],SHOT=[round(26*(1-k/16)) for k in range(16)],PACE=PACE,STEPS=STEPS,BARN=[s//10 for s in STEPS],TUNEV=[4,4,4,6],FANX=[5,40,75,110],FANY=[30,54,42,20],TEXT=TX,PARTP=[0,6,12,18])
m.arr={k+"_":n for k,n in dict(tx=NT,uz=NU,boom=NU,cz=NC,lane=NC,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,hh=NR+1,how=NR+1,seen=NB,at_c=NB,rob=NB,hit=NB,hx_=NB,lowest=4).items()}
src=(LOGIC+ROWS[:ROWS.index("def maze_")]).replace("TITLE",TITLE).replace("RESULT",RES).replace("part*6","PARTP[part]")
def change(a,b):
    global src
    assert src.count(a)==1,a; src=src.replace(a,b)
change("if bar==BARN[part]: bar=0; gone+=1","if bar==BARN[part]:\n            bar=0\n            if gone<6: gone+=1")
change("bar=0; gone+=1","bar=0; gone+=1") if 0 else None
change("for k in range(NB): seen[k]=255\n","for k in range(NB): seen[k]=255\n    marks()\n")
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
low={"MAZE":tab["MAZE"],**{k:tab[k] for k in("LAND","PICS","COSH","COSL","SINH","SINL")}} # these stand in the lower 16 KB
t=m.text().split("\n"); keep=lambda l: any(l.startswith(f"const u8 {k}[") for k in low)
open(sys.argv[2],"w").write("\n".join("extern "+l.split("=")[0]+";" if keep(l) else l for l in t))
open(sys.argv[2][:-2]+"low.c","w").write("#pragma constseg LOW\ntypedef unsigned char u8;\n"+"\n".join(l for l in t if keep(l))+"\n")
