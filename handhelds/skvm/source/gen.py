# gen.py W,H,HZ,PACE,NAME OUT.c [CHECK] [ONLY] : the logic of the small game and its tables as C, for screens of about 160 by 128 points in few shades. ONLY 0 to 3 repeats one scene without an end, for measuring
import sys,os
from common import *
from logic import LOGIC,ROWS,RAY
import cgen
MODEL=sys.argv[1]; WIDE_=T89=True; CHECK=int(sys.argv[3],16) if len(sys.argv)>3 else 0; ONLY=int(sys.argv[4]) if len(sys.argv)>4 else 9
q=MODEL.split(','); W,H,HZ=map(int,q[:3]); up=lambda v: round(v*H/96); HZT=32; PACE=[int(v) for v in q[3]]; STEPS=[336//p for p in PACE]
HILL=12 if T89 else 8; T=tables(W,H,HZ,0,fov=64); G=H-HZ; BW=W//8; NR=W//4; REACH=W//2+(16 if T89 else 8); SB=32 if T89 else 16; SMALL=16
m=cgen.C()
PN=[n for n in P if not n.startswith("s") or n in("ship","shot")]; NS=len(PN)
if T89: PN+=["B"+n for n in("tree2","ufo2","car2","rob2","ship","me","boom")] # these also in twice the size
bits=lambda r: sum(1<<(7-i) for i,v in enumerate(r) if v)
def twice(c): # twice the size, slanting edges stay slanting
    n=len(c); q=lambda x,y: c[min(n-1,max(0,y))][min(n-1,max(0,x))]; o=[["" for _ in range(2*n)] for _ in range(2*n)]
    for y in range(n):
        for x in range(n):
            e,b,d,f,h=q(x,y),q(x,y-1),q(x-1,y),q(x+1,y),q(x,y+1); k=b!=h and d!=f
            o[2*y][2*x]=d if k and d==b else e; o[2*y][2*x+1]=f if k and b==f else e; o[2*y+1][2*x]=d if k and d==h else e; o[2*y+1][2*x+1]=f if k and h==f else e
    return ["".join(l) for l in o]
big=[]
for n in PN[NS:]: # 32 lines: four bytes that stay, four that are set
    for l in twice(cell(n[1:],16)): big+=[bits([v!=" " for v in l[x:x+8]]) for x in range(0,32,8)]+[bits([v=="#" for v in l[x:x+8]]) for x in range(0,32,8)]
pics=[]
for n in PN[:NS]: # 16 lines: two bytes that stay, two that are set
    for r in cell(n,16): a=[v!=" " for v in r]; b=[v=="#" for v in r]; pics+=[bits(a[:8]),bits(b[:8]),bits(a[8:]),bits(b[8:])]
tab=dict(T); land=tab.pop("land"); hv=hills(256,HILL); tab["HILLS"]=[bits(hv[y][x:x+8]) for y in range(HILL) for x in range(0,256,8)]
tab["LAND"]=[v for l in land for v in [bits(l[x:x+8]) for x in range(0,W,8)]+[0]*(SB-BW)]; tab["LH"]=[d*SB*8>>8 for d in range(G)]; tab["LL"]=[d*SB*8&255 for d in range(G)]
fl=["#.#.#.#.","........","#.......","........","#.......","........","#.......","........"]; tab["FLOOR"]=[bits([fl[r][(x+t)&7]=="#" for x in range(8)]) for t in range(8) for r in range(8)]
tab["BIT"]=[128>>k for k in range(8)]; tab["LEFT"]=[255^(255>>k) for k in range(8)]; tab["MESH"]=[0x88,0x22]; tab["DARK"]=[0xFF,0xDD]; tab["FIELD"]=[0x55,0xAA]; tab["PALE"]=[0x88,0,0x22,0]
tab["WALLA"]=[0xFF,0xAA]; tab["WALLB"]=[0x77,0x55]; tab["FLOORA"]=[0x88,0,0x22,0]; tab["PICS"]=pics
if T89:
    tab["BIG"]=big; v=[0,.35,.9,.5,0,-.4,-1,-.7,-.2,.3,1,.8,.2,-.5,-.9,-.3]; tab["CURVEH"]=[b8(math.floor(q*4.4)>>8) for q in v]; tab["CURVEL"]=[b8(math.floor(q*4.4)) for q in v]
tab["FONT"]=[v<<1 for c in LETTERS for v in FONT[c]]
S={}; TX=[]
def say(s): # length and place of a text
    if len(s)&1: s+=" "
    if s not in S: S[s]=len(TX); TX.extend(LETTERS.index(c) for c in s)
    return f"{len(s)},{S[s]}"
for n in NAMES: say(n)
o=(BW-10)//2; oy=(H-64)//2 # the pages stand in the middle
def line(x,y,s): return f"text({x+o},{y+oy},{say(s)})"
TITLE=line(1,2,q[4])+"; "+line(1,10,"BENCHMARK")+"; "+line(1,24,"4 SCENES 42 SECONDS")+"; "+line(1,32,"PLAYS BY ITSELF")+"; "+line(1,46,"VERSION 1")
RES=line(1,1,"RESULTS")+f"; text({8+o},{1+oy},{say('FPS')})\n"
for k in range(4): RES+=f"    text({1+o},{10+7*k+oy},{say(NAMES[k])}); two(lowest[{k}]); hexa({8+o},{10+7*k+oy},num)\n"
RES+=f"    text({1+o},{41+oy},{say('CHECK')}); hexa({5+o},{41+oy},c0); hexa({6+o},{41+oy},c1); hexa({7+o},{41+oy},c2); hexa({8+o},{41+oy},c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: {line(1,48,'AS IT SHOULD BE')}\n    else: {line(1,48,'NOT AS IT SHOULD BE')}\n    {line(1,57,'VERSION 1')}"
NT,NU,NC,NM,NF,NB=knob('NT',32 if T89 else 16),knob('NU',8 if T89 else 6),knob('NC',12 if T89 else 8),knob('NM',30 if T89 else 18),4,4
C=dict(ALL=H,W=W,H=H,HZ=HZ,HILL=HILL,LOGW=5,WAVE=32,LOGB=5 if T89 else 4,BW=BW,BAR=1,NAMED=16,CX=W//2+32,GROUND=G,NT=NT,GAP=64//NT,NU=NU,UY=up(22),REACH=REACH,SHY=32+up(85),FOOT=9,NC=NC,NM=NM,NF=NF,NB=NB,NR=NR,DEEP=knob('DEEP',60),MID=H//2,WALK=1,PAUSE=4*HZT,ONLY=ONLY,NEAR=7,LEFTM=8,RIGHTM=W-8,TOPM=22,LOWM=H-8,NOISE=24,HZT=HZT,**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)})
i=lambda n:C["P_"+n]; B=lambda n: i("B"+n) if T89 else i(n)
tab.update(UFO=near8(i("ufo0"),i("ufo1"),B("ufo2")),TREE=near8(i("tree0"),i("tree1"),B("tree2"),i("treed")),CAR=near8(i("car0"),i("car1"),B("car2"),i("card")),ROBOT=[B("rob2"),i("rob1"),i("rob0"),i("rob0")],
    CLX=[10,50,95],CLY=[up(v) for v in(10,22,14)],UX=[b8(v) for v in(-30,20,-5,35,-18,8,30,-38)][:NU],CARZ=[5+56*k//NC for k in range(NC)],GAPS=[64//NT*k for k in range(NT)],SHOT=[round(up(40)*(1-k/16)) for k in range(16)],PACE=PACE,STEPS=STEPS,BARN=[s//10 for s in STEPS],TUNEV=[4,4,4,6],FANX=[round(v*W/160) for v in(5,40,75,110)],FANY=[up(v) for v in(30,86,62,20)],TEXT=TX,PARTP=[0,6,12,18])
m.arr={k+"_":n for k,n in dict(tx=NT,uz=NU,boom=NU,cz=NC,lane=NC,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,hh=NR+1,how=NR+1,seen=NB,at_c=NB,rob=NB,hit=NB,hx_=NB,lowest=4).items()}
src=(LOGIC+ROWS[:ROWS.index("def maze_")]).replace("TITLE",TITLE).replace("RESULT",RES).replace("part*6","PARTP[part]")
def change(a,b):
    global src
    assert src.count(a)==1,a; src=src.replace(a,b)
change("if bar==BARN[part]: bar=0; gone+=1","if bar==BARN[part]:\n            bar=0\n            if gone<6: gone+=1")
change("bar=0; gone+=1","bar=0; gone+=1") if 0 else None
change("for k in range(NB): seen[k]=255\n","for k in range(NB): seen[k]=255\n    marks()\n")
if T89: # these three are in game.h, with two shades
    for f in("fill(y,n,v)","land()","floor_()"):
        a=src.index("def "+f+":"); e=src.find("\ndef ",a+5); src=src[:a]+(src[e+1:] if e>0 else "")
    change("spr(shx,shy,P_ship)","spr(shx,shy,P_Bship)"); change("H+32-FOOT,P_me)","H+32-FOOT,P_Bme)")
change("""    fill(0,HZ-HILL,0)
    for r in range(HILL):
        at(HZ-HILL+r,0); t=(r<<LOGW)
        for b in range(BW): put(HILLS[t+((b+hx)&(WAVE-1))])
    for d""","""    sky(); at(HZ,0)
    for d""") # the road in shades
for a,b in(("at(HZ+d,0); a=mid[d]-WIDE[d]","a=mid[d]-WIDE[d]"),("else: g=PALE[d&3]\n        ab=","else: g=FIELD[d&1]\n        ab="),("put(g)\n            elif b==ab","both(0,g)\n            elif b==ab"),("if ab==eb: put(ga&","if ab==eb: both(BIT[a&7]|BIT[e&7],ga&"),("else: put(ga)","else: both(BIT[a&7],ga)"),("elif b==eb: put((g","elif b==eb: both(BIT[e&7],(g"),("            else: put(0)\n            b+=1","            else: both(0,PALE[(d+pos)&3])\n            b+=1")): change(a,b)
src+="""
def wait(n):
    while ticks()<n: halt()
    sc+=ticks(); tick0()
    if sc>=HZT:
        sc-=HZT
        if count<low: low=count
        count=0
"""
C["NSMALL"]=NS; m.const=C; m.tab=tab; m.code(logic(src,set(C)|set(tab)|set(FN)|{'both','sky'}))
open(sys.argv[2],"w").write(m.text())
