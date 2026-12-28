# vmu.py OUT.vms [CHECK] [ONLY] : the Dreamcast's VMU. ONLY 0 to 3 repeats one scene without an end, for measuring
import sys,os
from asm import assemble
import lc86k
from common import *
from logic import LOGIC,ROWS,RAY
CHECK=int(sys.argv[2],16) if len(sys.argv)>2 else 0x8A415911; ONLY=int(sys.argv[3]) if len(sys.argv)>3 else 9
W,H,HZ=48,32,12; HZT=30; PACE=eval(os.environ.get("PACE","[4,5,4,9]")); STEPS=[315//p for p in PACE]
HILL=6; T=tables(W,H,HZ,0,fov=64); m=Mini(lc86k.Cpu()); G=H-HZ; BW=6; NR=12
PN=dict(ship="sship",ufo0="ufo0",ufo1="ufo1",tree0="tree0",tree1="tree1",treed="treed",card="card",cloud="scloud",shot="shot",dot="dot",boom="boom0",me="sme",car0="car0",car1="car1",man0="sman0",man1="sman1",fan="sfan",rob0="rob0",rob1="rob1")
bits=lambda r: sum(1<<(7-i) for i,v in enumerate(r) if v)
pics=[]
for n in PN.values(): # eight places each, for every line what stays (two bytes) and what is set
    c=cell(n,8)
    for s in range(8):
        for r in c: M=sum((r[i]==" ")<<(15-i-s) for i in range(8))|(0xFFFF^(0xFF00>>s)); I=sum((r[i]=="#")<<(15-i-s) for i in range(8)); pics+=[M>>8,I>>8,M&255,I&255]
tab=dict(T); land=tab.pop("land"); hv=hills(256,HILL); tab["HILLS"]=[bits(hv[y][x:x+8]) for y in range(HILL) for x in range(0,256,8)]
tab["LAND"]=[v for l in land for v in [bits(l[x:x+8]) for x in range(0,W,8)]+[0,0]]; tab["LH"]=[d*64>>8 for d in range(G)]; tab["LL"]=[d*64&255 for d in range(G)]
fl=["#.#.#.#.","........","#.......","........","#.......","........","#.......","........"]; tab["FLOOR"]=[bits([fl[r][(x+t)&7]=="#" for x in range(8)]) for t in range(8) for r in range(8)]
tab["BIT"]=[128>>k for k in range(8)]; tab["LEFT"]=[255^(255>>k) for k in range(8)]; tab["MESH"]=[0x88,0x22]; tab["DARK"]=[0x55,0xAA]; tab["PALE"]=[0x88,0,0x22,0]
tab["WALLA"]=[0xFF,0x55]; tab["WALLB"]=[0x55,0xAA]; tab["WALLA"]=[0xFF,0xAA]; tab["WALLB"]=[0x77,0x55]; tab["FLOORA"]=[0x88,0,0x22,0]
tab["FONT"]=[v<<1 for c in LETTERS for v in FONT[c]]
S={}; TX=[]
def say(s):
    if len(s)&1: s+=" "
    if s not in S: S[s]=len(TX); TX.extend(LETTERS.index(c) for c in s)
    return f"{len(s)},{S[s]}"
for n in NAMES: say(n)
TITLE=f"text(1,1,{say('VMU')}); text(0,9,{say('BENCHMARK 2')}); text(0,17,{say('42 SECONDS')}); text(0,25,{say('NO BUTTONS')})"
RES=f"text(0,1,{say('FPS')}); two(lowest[0]); hexa(2,1,num); two(lowest[1]); hexa(4,1,num); two(lowest[2]); hexa(2,9,num); two(lowest[3]); hexa(4,9,num)\n"
RES+=f"    text(0,17,{say('CHK')}); hexa(2,17,c0); hexa(3,17,c1); hexa(4,17,c2); hexa(5,17,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(0,25,{say('RIGHT')})\n    else: text(0,25,{say('WRONG')})\n    text(4,25,{say('V 2')})"
NT,NU,NC,NM,NF,NB=knob('NT',16),knob('NU',4),knob('NC',6),knob('NM',9),3,4
C=dict(ALL=H,W=W,H=H,HZ=HZ,HILL=HILL,LOGW=5,WAVE=32,LOGB=3,BW=BW,BAR=0,NAMED=8,CX=W//2+32,GROUND=G,NT=NT,GAP=64//NT,NU=NU,UY=6,REACH=27,SHY=32+29,FOOT=1,NC=NC,NM=NM,NF=NF,NB=NB,NR=NR,DEEP=knob('DEEP',60),MID=16,WALK=1,PAUSE=4*HZT,ONLY=ONLY,LEFTM=4,RIGHTM=44,TOPM=9,LOWM=31,NEAR=6,NOISE=24,HZT=HZT,**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)})
i=lambda n:C["P_"+n]
tab.update(UFO=near8(i("ufo0"),i("ufo0"),i("ufo1")),TREE=near8(i("tree0"),i("tree0"),i("tree1"),i("treed")),CAR=near8(i("car0"),i("car0"),i("car1"),i("card")),ROBOT=[i("rob1"),i("rob0"),i("rob0"),i("rob0")],
    CLX=[30,60,85],CLY=[4,7,5],UX=[b8(v) for v in(-30,20,-5,35,-18,8)][:NU],CARZ=[5+56*k//NC for k in range(NC)],GAPS=[64//NT*k for k in range(NT)],SHOT=[round(14*(1-k/16)) for k in range(16)],PACE=PACE,STEPS=STEPS,BARN=[s//10 for s in STEPS],TUNEV=[p*6//5 for p in PACE],FANX=[5,75,40],FANY=[14,29,22],TEXT=TX,PARTP=[0,6,12,18])
tab["HOPS"]=[v//2 for v in tab["HOPS"]]
arrays=dict(tx=NT,uz=NU,boom=NU,cz=NC,lane=NC,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,hh=NR,how=NR,seen=NB,at_c=NB,rob=NB,hit=NB,hx_=NB,lowest=4)
ext=dict(spr_=["x","y","p"],tone_=["v"])
names=set(C)|set(tab)|set(FN)
m.consts(**C); m.c.extern={**ext,**{k+"_":[] for k in "clear ready flip start quiet halt".split()}}
for k,v in tab.items(): m.table(k,v)
src=(LOGIC+ROWS+RAY).replace("TITLE",TITLE).replace("RESULT",RES).replace("part*6","PARTP[part]")
src+="""
def wait(n):
    while tk<n: halt()
    tk=0
    if sc>=HZT:
        sc-=HZT
        if count<low: low=count
        count=0
"""
for k in arrays: m.names.add(k+"_")
for k in ("tk_","sc_","sl","si","spr__x","spr__y","spr__p","tone__v","pr","pq","pa","pb"): m.var(k)
m.code(logic(src,names))
scal=[v for v in dict.fromkeys(m.vars) if v[0][:-1] not in arrays]
per=[256-round(100000/(2*f)) for f in NOTE]+[0]*3
A="""
ROW = 6
    org 0
    jmp go
    org 3
    reti
    org $0B
    reti
    org $13
    reti
    org $1B
    clr1 BTCR,1
    clr1 BTCR,3
    reti
    org $23 ; the clock of the game
    inc tk_
    inc sc_
    jmp tick
    org $2B
    clr1 T1CNT,1
    clr1 T1CNT,3
    reti
    org $33
    reti
    org $3B
    reti
    org $43
    reti
    org $4B
    clr1 $14E,1
    reti
tick: clr1 T0CNT,1
    clr1 T0CNT,3
    reti
    org $1F0 ; the way back to the menu of the console
    not1 EXT,0
    jmp $1F0
    org $200
HEAD
go: mov #$80,IE
    mov #2,PSW
    mov #$7F,SP
    mov #$81,OCR
    mov #$10,VSEL
    mov #0,VRMAD2
    mov #0,STAD
    mov #9,MCR
    mov #$10,0
@a: mov #0,@r0
    inc 0
    ld 0
    bnz @a
    mov #0,T0CNT ; both clocks stand still first, whatever was in there
    mov #0,T1CNT
    mov #0,BTCR
    mov #0,PCON
    mov #0,XBNK
    mov #0,VRMAD1
    mov #243,T0PRR ; 30 times a second
    mov #0,T0LR
    mov #255,T0HR
    mov #$E4,T0CNT
    mov #0,P1
    mov #$80,P1FCR
    mov #$80,P1DDR
    mov #255,T1LR
    mov #255,T1LC
    mov #$50,T1CNT
    jmp main_
start_: mov #0,tk_
    mov #0,sc_
    ret
halt_: ret
clear_: ret
ready_: ret
quiet_: mov #255,tone__v
tone_: ld tone__v
    be #255,@q
    be #24,@c
@c: bn PSW,7,@n
    mov #lo(PER),TRL
    mov #hi(PER),TRH
    ldc
@s: st T1LR
    ror
    or #$80
    st T1LC
@g: mov #$10,T1CNT ; the emulator takes a new tone only when the clock starts again
    nop
    mov #$50,T1CNT
    ret
@n: ; a low rattle
    xor #$FF
    rol
    rol
    and #$7F
    jmp @s
@q: mov #255,T1LR
    mov #255,T1LC
    jmp @g
spr_: ; x with 32 added, y of the lowest line with 32 added
    ld spr__x
    sub #28 ; 8 more than the left edge
    be #57,@1
@1: bn PSW,7,@no
    st pa
    ld spr__y
    sub #31 ; 8 more than the line under the upper edge
    be #48,@2
@2: bn PSW,7,@no
    st pr ; the first line, with 8 added
    ld pa
    and #7
    ror
    ror
    ror
    st pq ; 32 bytes for each place
    ld spr__p
    add #hi(PICS)
    st TRH
    mov #0,TRL
    ld pa
    ror
    ror
    ror
    and #31
    st pa ; the byte it begins in, with 1 added
    mov #8,pb
@l: ld pr
    sub #8
    be #32,@3
@3: bn PSW,7,@o ; above or below
    rol ; 6 bytes a line
    st C
    rol
    add C
    add pa
    sub #1
    st VRMAD1
    ld pa
    bz @4 ; its left half is outside
    be #7,@4
    ld pq
    ldc
    and VTRBF
    st C
    dec VRMAD1
    ld pq
    inc ACC
    ldc
    or C
    st VTRBF
    jmp @5
@4: inc VRMAD1
@5: ld pa
    be #6,@o
    be #7,@o
    ld pq
    add #2
    ldc
    and VTRBF
    st C
    dec VRMAD1
    ld pq
    add #3
    ldc
    or C
    st VTRBF
@o: ld pq
    add #4
    st pq
    inc pr
    dbnz pb,@l
@no: ret
flip_: ; the finished picture goes to the display
    mov #0,VRMAD1
    mov #0,XBNK
    call half
    mov #1,XBNK
    call half
    ret
half: mov #$80,2
@a: COPY
    ld 2
    add #4
    st 2
    bne #0,@a
    ret
"""
A=A.replace("COPY","\n    ".join(["ld VTRBF\n    st @r2\n    inc 2"]*12))
A=A.replace("    be #24,@c\n@c: bn PSW,7,@n","    be #24,@c\n@c: bn PSW,7,@n")
head=list(b"BENCHMARK       ")+list(b"VMU BENCHMARK VERSION 2".ljust(32))+list(b"BENCHMARK".ljust(16,b"\0"))+[1,0]+[10,0]+[0,0]+[0,0]+[0]*4+[0]*20
pal=[0xF,0xF0]+[0xFF,0xFF]+[0,0]*14; ship=cell("ship",16); icon=[0]*512
for y in range(16):
    for x in range(16):
        c={" ":0,"#":2,".":1}[ship[y][x]]
        for d in(0,16): icon[(y*2)*16+x+d]=c*17
A=A.replace("HEAD","    db "+",".join(map(str,(head+pal+icon))))
data="".join(f"{k}: db "+",".join(map(str,v))+"\n" for k,v in m.tab.items())+"PER: db "+",".join(str(max(0,p)) for p in per)+"\n    align 256\nPICS: db "+",".join(map(str,pics))+"\n"
addr=0x10; V=""
assert G<=2*NR; V+=f"mid_ = {addr+sum(l for _,l in scal)}\n" # the road and the rays are never needed in the same scene: one place for both
for n,l in scal+[(k+"_",l) for k,l in [("hh",NR),("how",NR)]+[q for q in arrays.items() if q[0] not in("hh","how","mid")]]: V+=f"{n} = {addr}\n"; addr+=l
print("memory used to",hex(addr)); assert addr<=0x100
out,sy=assemble(V+A+m.text()+data,lc86k.enc,syms=lc86k.SFR); n=max(out)+1
size=(n+511)//512*512; assert size<=0x10000
if head[0x44-0x44+0]: pass
b=bytearray(out.get(k,0) for k in range(size)); b[0x200+0x48:0x200+0x4C]=(size-0x280-512).to_bytes(4,"little") if False else bytes(4)
open(sys.argv[1],"wb").write(b); open(sys.argv[1]+".sym","w").write("\n".join(f"{v:04x} {k}" for k,v in sy.items())); print("size",size)
