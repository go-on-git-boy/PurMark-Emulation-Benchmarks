# pm.py OUT.min [CHECK] [ONLY] : the Pokemon mini. ONLY 0 to 3 repeats one scene without an end, for measuring
import sys,os
PB=os.environ.get("PB","6")
from asm import assemble
import s1c88
from common import *
from logic import LOGIC,COLS
CHECK=int(sys.argv[2],16) if len(sys.argv)>2 else 0x0ADBA254; ONLY=int(sys.argv[3]) if len(sys.argv)>3 else 9
W,H,HZ=96,64,24; HZT=36; PACE=[knob('T0',3),knob('T1',4),knob('T2',3),int(PB)]; STEPS=[378//p for p in PACE]
class Pm(s1c88.Cpu): # the picture lies in one of two halves, the other one is shown
    def do_at(s,m,x): s.two(m,x.args[1],x.args[0]); m.e("\tmov l,#ROW\n\tmul l,a\n\tmov a,b\n\tmov b,#0\n\tadd hl,ba\n\tmov ba,[base]\n\tadd hl,ba\n\tmov x,hl")
    def do_andrun(s,m,x): # so many bytes lose the points that the second value lacks
        t=m.temp(); m.ex(x.args[1]); m.c.st(m,t); m.ex(x.args[0]); l=m.lab(); m.e(f"\tmov b,a\n{l}: mov a,[x]\n\tand a,[{t}]\n\tmov [x],a\n\tinc x\n\tjdbnz {l}"); m.free()
T=tables(W,H,HZ,1); m=Mini(Pm()); G=H-HZ
NT,NU,NC,NM,NF,NB=knob('NT',16),knob('NU',6),knob('NC',8),knob('NM',18),4,4
PN=[n for n in P if not n.startswith("s") or n in("ship","shot")]
def col(rows,x): return sum(1<<y for y in range(8) if rows[y][x])
pics=[]
for n in PN:
    c=cell(n,16); q=lambda x0,y0,f: [sum(1<<y for y in range(8) if f(c[y0+y][x0+x])) for x in range(8)]; mask=lambda v:v==" "; ink=lambda v:v=="#"
    for x0 in(0,8): pics+=q(x0,0,mask)+q(x0,8,mask)+q(x0,0,ink)+q(x0,8,ink)
tab=dict(T); land=tab.pop("land")
hv=hills(256,8); tab["HILLS"]=[col(hv,x) for x in range(256)]
LV=[]
for g in range(G//8):
    for ph in range(8): LV+=[col([land[(g*8+d)*8+ph] for d in range(8)],x) for x in range(W)]
tab["LAND"]=LV; tab["LH"]=[(i*W)>>8 for i in range(G)]; tab["LL"]=[(i*W)&255 for i in range(G)]
fl=["#.#.#.#.","........","#.......","........","#.......","........","#.......","........"]
tab["FLOOR"]=[sum(1<<y for y in range(8) if fl[(y+k)&7][x]=="#") for k in range(8) for x in range(8)]
tab["BIT"]=[1<<k for k in range(8)]; tab["DARK"]=[0x55,0xAA,0x55,0xAA]; tab["PALE"]=[0x11,0x00,0x44,0x00]; tab["MASK"]=[(255<<k)&255 for k in range(8)]
tab["WALLA"]=[0x77,0x55]; tab["WALLB"]=[0xFF,0xAA]
tab["FONT"]=sum(([sum(1<<(y+1) for y in range(5) if FONT[c][y]>>(2-x)&1) for x in range(3)]+[0] for c in LETTERS),[])
S={}; TX=[]
def say(s): # place and length of a text
    if s not in S: S[s]=len(TX); TX.extend(LETTERS.index(c) for c in s)
    return f"{len(s)},{S[s]}"
for n in NAMES: say(n)
TITLE=f"text(1,0,{say('POKEMON MINI')}); text(1,1,{say('BENCHMARK')}); text(1,3,{say('4 SCENES 42 SECONDS ')}); text(1,4,{say('PLAYS BY ITSELF')}); text(1,6,{say('VERSION 2')})"
RES=f"text(1,0,{say('RESULTS')}); text(8,0,{say('FPS')})\n"
for k in range(4): RES+=f"    text(1,{k+1},{say(NAMES[k])}); two(lowest[{k}]); hexa(8,{k+1},num)\n"
RES+=f"    text(1,5,{say('CHECK')}); hexa(4,5,c0); hexa(5,5,c1); hexa(6,5,c2); hexa(7,5,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(1,6,{say('AS IT SHOULD BE')})\n    text(1,7,{say('VERSION 2')})"
C=dict(ALL=H//8,W=W,H=H,HZ=HZ,BW=12,CX=W//2+32,GROUND=G,NT=NT,GAP=64//NT,NU=NU,UY=14,REACH=56,SHY=32+58,FOOT=3,NC=NC,NM=NM,NF=NF,NB=NB,NR=24,DEEP=knob('DEEP',60),MID=32,WALK=1,PAUSE=4*HZT,ONLY=ONLY,NEAR=7,LEFTM=8,RIGHTM=88,TOPM=22,LOWM=56,NOISE=24,HZT=HZT,FLOORA=0x11,FLOORB=0x44,**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)})
i=lambda n:C["P_"+n]
tab.update(UFO=[*near8(i("ufo0"),i("ufo1"),i("ufo2"))],TREE=near8(i("tree0"),i("tree1"),i("tree2"),i("treed")),CAR=near8(i("car0"),i("car1"),i("car2"),i("card")),ROBOT=[i("rob2"),i("rob1"),i("rob0"),i("rob0")],
    CLX=[10,50,95],CLY=[7,13,9],UX=[b8(v) for v in(-30,20,-5,35,-18,8,30,-38)][:NU],CARZ=[5+56*k//NC for k in range(NC)],GAPS=[64//NT*k for k in range(NT)],SHOT=[round(26*(1-k/16)) for k in range(16)],PACE=PACE,STEPS=STEPS,BARN=[s//10 for s in STEPS],TUNEV=[4,4,4,6],FANX=[5,40,75,110],FANY=[30,54,42,20],TEXT=TX)
arrays=dict(tx=NT,uz=NU,boom=NU,cz=NC,lane=NC,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,hh=24,how=24,seen=NB,at_c=NB,rob=NB,hit=NB,hx_=NB,lowest=4,grass=4)
ext=dict(spr_=["x","y","p"],tone_=["v"])
names=set(C)|set(tab)|set(FN)|{"range","down","neg"}
m.consts(**C); m.c.extern={**ext,**{k+"_":[] for k in "ray clear ready flip start quiet".split()}}
for k,v in tab.items(): m.table(k,v)
src=(LOGIC+COLS).replace("TITLE",TITLE).replace("RESULT",RES).replace("part*6","PARTP[part]")
src+="""
def wait(n):
    while tk<n: halt()
    tk=0
    if sc>=HZT:
        sc-=HZT
        if count<low: low=count
        count=0
"""
m.table("PARTP",[0,6,12,18]); names|={"PARTP"}
m.c.extern["halt_"]=[]
for k,l in arrays.items(): m.names.add(k+"_")
for k in ("tk_","sc_","spn_"): m.var(k)
m.code(logic(src,names)); scal=m.vars; m.vars=[]; 
for k in ("spr__x","spr__y","spr__p","tone__v"): m.var(k)
scal=[v for v in dict.fromkeys(scal+m.vars) if v[0].rstrip("_") not in arrays and v[0][:-1] not in arrays]
per=[round(2000000/f) for f in NOTE]+[0]*3
ROBS="\n".join(f"    cmp a,[rob_+{k}]\n    jz @r{k}\n@b{k}:" for k in range(NB))
SEEN="\n".join(f"""@r{k}: mov b,a
    mov a,[seen_+{k}]
    cmp a,#255
    jnz @q{k}
    mov a,[n_]
    mov [seen_+{k}],a
    mov a,[c_]
    mov [at_c_+{k}],a
@q{k}: mov a,b
    jmp @b{k}""" for k in range(NB))
A=f"""
ROW = {W}
DEEP = {C["DEEP"]}
pic = $1360
    org $2100
    db 'M','N'
    jmp main_
    org $210E
    jmp tick
    org $21A4
    ds 8
    db 'O','W','N','1'
    org $21B0
    db {",".join(str(ord(c)) for c in "OWNBENCHMARK")}
    org $2200
tick: push hl
    mov hl,#tk_
    inc [hl]
    mov hl,#sc_
    inc [hl]
    mov hl,#$2027
    mov [hl],#$40
    pop hl
    reti
boot:     mov n,#$14
    xor a,a
    mov i,a
    mov xi,a
    mov yi,a
    mov hl,#$1360
@a: mov [hl],a
    inc hl
    inc a
    cmp a,#108
    jnz @a
    mov hl,#$1420
@b: mov [hl],#0
    inc hl
    cmp hl,#$1F00
    jnz @b
    mov hl,#HIGH
    mov [base],hl
    call flip_
    push n
    mov n,#$20
    mov {{$85}},#0
    mov {{$86}},#0
    mov {{$87}},#0
    mov {{$84}},#0
    mov {{$89}},#0
    mov {{$88}},#hi(PICS)
    mov {{$81}},#9
    mov {{$80}},#$0E
    or {{$19}},#$20
    mov {{$1D}},#0
    mov {{$1C}},#8
    mov {{$20}},#$C0
    mov {{$23}},#$40
    mov {{$27}},#$FF
    pop n
    mov f,#0
    ret
start_: xor a,a
    mov [tk_],a
    mov [sc_],a
    ret
halt_: halt
    ret
clear_: ; the things are written into a list first
    xor a,a
    mov [spn_],a
    mov hl,#OBJ+3
    mov b,#24
@a: mov [hl],a
    add hl,#4
    jdbnz @a
    ret
spr_: ; x, y with 32 added, y of the lowest line
    mov a,[spn_]
    cmp a,#24
    jnc @no
    mov a,[spr__x]
    sub a,#24
    jc @no
    cmp a,#113
    jnc @no
    mov b,a
    mov a,[spr__y]
    sub a,#31
    jc @no
    cmp a,#80
    jnc @no
    push ba
    mov a,[spn_]
    inc [spn_]
    mov b,#23 ; the last ones stand in front
    xchg a,b
    sub a,b
    shl a
    shl a
    mov l,a
    mov h,#0
    add hl,#OBJ
    pop ba
    mov [hl],b
    inc hl
    mov [hl],a
    inc hl
    mov a,[spr__p]
    mov [hl],a
    inc hl
    mov [hl],#8
@no: ret
ready_: ret
flip_: ; shows the finished half and takes the other one
    mov hl,#$1300
    mov y,#OBJ
    mov b,#96
@a: mov a,[y]
    mov [hl],a
    inc hl
    inc y
    jdbnz @a
    mov hl,[base]
    push n
    mov n,#$20
    mov {{$82}},l
    mov {{$83}},h
    pop n
    cmp hl,#HIGH
    mov hl,#LOW
    jz @b
    mov hl,#HIGH
@b: mov [base],hl
    ret
ray_: ; one eighth of a cell after the other, X and Y hold the place
    mov l,[gl_]
    mov h,[gh_]
    mov x,hl
    mov l,[il_]
    mov h,[ih_]
    mov y,hl
    mov a,[dl_]
    mov b,[dh_]
    mov [DX],ba
    mov a,[el_]
    mov b,[eh_]
    mov [DY],ba
@l: mov hl,x
    mov [o_],h
    mov ba,[DX]
    add x,ba
    mov ba,[DY]
    add y,ba
    mov hl,y
    mov a,h
    and a,#$F0
    mov b,a
    mov hl,x
    mov a,h
    swap a
    and a,#15
    or a,b
    mov l,a
    mov h,#hi(MAZE)
    tst [hl],#1
    jnz @e
{ROBS}
    inc [n_]
    mov a,[n_]
    cmp a,#DEEP
    jnz @l
@e: mov hl,x
    mov [gh_],h
    mov a,[o_]
    and a,#$F0
    mov [o_],a
    ret
{SEEN}
quiet_: push n
    mov n,#$20
    mov {{$71}},#0
    pop n
    ret
tone_: mov a,[tone__v]
    push n
    mov n,#$20
    cmp a,#24
    jnc @n
    shl a
    mov l,a
    mov h,#0
    add hl,#PER
    mov a,[hl]
    inc hl
    mov b,[hl]
    jmp @p
@n: ; a low rattle
    sub a,#24
    shl a
    shl a
    add a,#$20
    mov b,a
    xor a,a
@p: mov {{$48}},#$80
    mov {{$4A}},a
    mov {{$4B}},b
    shr b
    rorc a
    mov {{$4C}},a
    mov {{$4D}},b
    mov {{$48}},#$86
    mov {{$71}},#1
    pop n
    ret
"""
body=m.text()
data=""
data=" align 256\n"+"".join(f"MAZE: db "+",".join(map(str,m.tab.pop("MAZE")))+"\n" for _ in(0,))
for k,v in m.tab.items(): data+=f"{k}: db "+",".join(map(str,v))+"\n"
data+="PER: "+"\n".join(f" db {p&255},{p>>8}" for p in per)+"\n    align 256\nPICS: db "+",".join(map(str,pics))+"\n"
addr=0x1420; V=""
for n,l in scal+[(k+"_",l) for k,l in arrays.items()]+[("OBJ",96),("base",2),("DX",2),("DY",2)]: V+=f"{n} = {addr}\n"; addr+=l
low=(addr+7)//8*8; V+=f"LOW = {low}\nHIGH = {low+768}\n"; assert low+1536<=0x1F80,hex(low)
def build():
    out,sy=assemble(V+A.replace("jmp main_","jmp go")+"go: mov f,#$C0\n    mov sp,#$2000\n    call boot\n    jmp main_\n"+body+data,s1c88.enc,big=False); n=max(out)+1; assert n<0x10000,hex(n)
    b=bytearray(b"\xff"*65536)
    for k,v in out.items(): b[k]=v
    b[:0x2100]=bytes(0x2100); return bytes(b),sy,n
b,sy,n=build(); open(sys.argv[1],"wb").write(b); open(sys.argv[1]+".sym","w").write("\n".join(f"{v:04x} {k}" for k,v in sy.items())); print("program ends at",hex(n),"variables to",hex(low+1536),"c0",hex(sy["c0_"]))
