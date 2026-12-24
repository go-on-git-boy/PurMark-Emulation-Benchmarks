# build.py OUT.bin [CHECK] : the APF MP1000 (6800, picture chip 6847). env ONLY=n repeats from scene n, PACE=[..]
import sys,os,math
import m6800
from mini import Mini
from asm import assemble
from common import *
from logic import LOGIC,MUL
from scenes import SCENES
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
ONLY=os.environ.get("ONLY"); PACE=eval(os.environ.get("PACE","[5,7,6,8]")); STEPS=[620//p for p in PACE]
FN,NC,CN,FL,NT,NR=8,4,12,3,8,3
GREEN,YELLOW,BLUE,RED,WHITE,CYAN,MAGENTA,ORANGE=[0x80|i<<4 for i in range(8)]
ART=dict(SHIP="...XX...|...XX...|..XXXX..|.XX..XX.|XXXXXXXX|X..XX..X",UFOA="..XXX...|.XXXXX..|X.X.X.X.|.XXXXX..",UFOB=".XX.|XXXX|X..X",JETA="X.....X.|XX...XX.|.XXXXX..|...X....",JETB="X.X.|XXX.|.X..",
 SHOT="X|X|X",BOOM="X..X..X.|.X.X.X..|..XXX...|XXX.XXX.|..XXX...|.X.X.X..|X..X..X.",CARA=".XXXXXX.|XX....XX|XXXXXXXX|X.XXXX.X|XXXXXXXX|XX....XX",CARB=".XXX.|XXXXX|XXXXX|X...X",CARC="XXX|X.X",
 TREEA="..XXX...|.XXXXX..|XXXXXXX.|XX.XXXX.|XXXXXXX.|.XX.XX..|...X....|...X....",TREEB=".XX.|XXXX|XXXX|.XX.|.XX.",TREEC=".X.|XXX|.X.",EDGE="XX|XX",LINE="X|X",LAMP=".XX.|XXXX|.XX.",
 MANA="..XX....|..XX....|.XXXX...|X.XX.X..|..XX....|.X..X...|X....X..",MANB="..XX....|..XX....|.XXXX...|.XXXX...|..XX....|..XX....|..XX....",MANC="X.XX.X..|X.XX.X..|.XXXX...|..XX....|..XX....|.X..X...|.X..X...",
 ROBA="..XXXX..|..X..X..|..XXXX..|XXXXXXXX|X.XXXX.X|X.XXXX.X|..X..X..|.XX..XX.",ROBB=".XXXX.|.X..X.|XXXXXX|X.XX.X|.X..X.",ROBC=".X.|XXX|X.X")
PN=list(ART); PB=[]; PO=[]
for n in PN: r=ART[n].split("|"); PO.append(len(PB)); PB+=[len(r)]+[sum(1<<(7-i) for i,c in enumerate(l) if c=="X") for l in r]
ZP=dict(MEMO=77,D1=4,D2=4,D3=4,ARG=4)
# the scenes share the memory of their arrays
SHARE=dict(x=0,vy=12,h=24,vx=36,y=49, LOFF=57, mid=40,ord=53,dist=65, ph=0,qh=4,pl=8,ql=12,way=16,wh=28,zb=60)
m=Mini(m6800.Cpu(set(ZP)|set(SHARE))); m.array(**ZP); m.array(**{k:8 for k in SHARE})
m.c.extern=dict(vb=[],mulh=["u","v"],rowf=["r","v"],strip=["r","g","o"],roadr=["r","l","e","c"],wallc=["c","h","k"],pic=["x","y","p","c"],dot=["x","y","c"],barr=["n"],show=[],title=["n"],mode=["v"],tone=["n"],divide=[],say=["n","x","y"],letter=["x","y","v"],hexa=["v","x"])
for f,a in m.c.extern.items(): # the values handed to our own routines share four bytes, too
    if f!="mulh": SHARE.update({f"{f}_{q}":a.index(q)+4-len(a)-1000 for q in a})
for f,a in m.c.extern.items(): m.var(*[f"{f}_{q}" for q in a])
m.var("tick","q0","q1","q2","total_h","total_l","sc","r0","r1","r2","r3","r4","r5","ran","by","hw")
K=dict(FN=FN,CN=CN,FL=FL,NC=NC,NT=NT,NR=NR,XL=0,XH=228,XR=127,YH=80,YR=63,HX=14,HY=10,SLOW=0,CWID=252,MEET=14,STEP=20,ONLYA=int(ONLY or 0),ONLYW=4 if ONLY else 240,PICTURE=0,
 GREEN=GREEN,YELLOW=YELLOW,BLUE=BLUE,RED=RED,WHITE=WHITE,CYAN=CYAN,MAGENTA=MAGENTA,ORANGE=ORANGE,GRASSA=GREEN|15,GRASSB=GREEN|6)
m.consts(**K,**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":EXP>>(24-8*i)&255 for i in range(4)}); T=m.table; full=lambda c:c|15
T("PO",PO); T("LANE",[-26,-9,9,26]); T("SIN",[63*math.sin(a*math.pi/16) for a in range(40)])
T("BACK",[0x80]*16+[full(BLUE),full(BLUE),full(MAGENTA),full(MAGENTA),full(ORANGE),full(YELLOW)]+[0x80]*10+[0x80]*7+[full(GREEN)]+[0x80]*3+[full(YELLOW)]+[0x80]*2+[full(RED)]+[0x80]+[0x80]*8+[CYAN|6]*7+[0x80])
R=__import__("random").Random(3); LA=[]
for pal in((GREEN|15,GREEN|7,GREEN|13),(GREEN|15,GREEN|15,YELLOW|15),(YELLOW|15,GREEN|15,GREEN|6),(CYAN|15,BLUE|15,CYAN|6),(BLUE|15,BLUE|15,CYAN|15)): LA+=[pal[min(2,int(R.random()*3.2))] for _ in range(16)]
T("LAND",LA); T("LSH",[3,1,1,2,1]); T("SX",[R.randrange(64) for _ in range(12)]); T("SY",[R.randrange(19) for _ in range(12)])
f=lambda g:(g+.5)/9
T("ROADW",[round(2+28*f(g)) for g in range(9)]); T("BENDT",[round(56*(1-f(g))**2) for g in range(9)]); Z=lambda g:12/(f(g)+.045); T("DEPTH",[min(255,round(Z(g)*3)) for g in range(9)])
def row(d): return max(0,min(1,(26/(d+20))-.09))
rr=[row(4*d+2) for d in range(64)]; T("ZROW",[min(8,int(r*9)) for r in rr]); T("ZLINE",[int(r*18) for r in rr]); T("ZSC",[round(34*(.06+.94*r)) for r in rr]); T("ZSIZE",[0 if r>.5 else 1 if r>.18 else 2 for r in rr]); T("SIDEW",[round(4+33*r) for r in rr])
T("CARP",[PN.index("CARA"),PN.index("CARB"),PN.index("CARC")]); T("CARHW",[4,2,1]); T("CARHH",[5,3,1]); T("TREEP",[PN.index("TREEA"),PN.index("TREEB"),PN.index("TREEC")]); T("TREEHW",[3,2,1]); T("TREEHH",[7,4,2])
T("TREED",[8+32*i for i in range(NT)]); T("CARC",[RED,BLUE,YELLOW,MAGENTA]); T("FLOORY",[16+14-7,16+22-7,16+28-7]); T("FLO",[i%3 for i in range(CN)]); T("HOPT",[round(5*(1-((i-7.5)/7.5)**2)) if i else 0 for i in range(16)]); T("MANC",[ORANGE,WHITE,YELLOW,CYAN,MAGENTA,WHITE,RED,CYAN])
fan=[math.atan((c-15.5)/15.5*.66) for c in range(32)]; T("FAN",[round(a*128/math.pi) for a in fan]); T("FLAT",[min(255,round(256*math.cos(a))) for a in fan]); T("DLX",[min(255,round(16/max(1e-6,abs(math.cos(a*math.pi/128))))) for a in range(128)])
T("TALL",[min(15,max(1,round(118/max(1,2*d)))) for d in range(128)]); mz=[int(c) and 1+(x//3+y//3)%3 for y,r in enumerate(MZ) for x,c in enumerate(r)]; T("maze",mz); T("WALLC",[ORANGE,RED,GREEN,BLUE,MAGENTA,WHITE])
T("COLT",sum([[sum(b for b,yy in((8,2*r),(4,2*r),(2,2*r+1),(1,2*r+1)) if 15-hh<=yy<15+hh) for r in range(16)] for hh in range(16)],[]))
T("LEFT",[s&255 for s in STEPS]); T("MORE",[s>>8 for s in STEPS]); T("PAC",PACE); T("BARN",[max(1,s//31) for s in STEPS]); T("TSH",[1,0,0,0])
for k in range(3): T(f"N{k}",[s*600>>8*k for s in STEPS])
pr=[330,392,494,392,440,392,330,294,330,494,587,494,440,494,392,330]; T("TUNE",sum([[round((894886/2/q-14)/6),round((894886/2/q/1.5-14)/6)] for q in pr],[]))
TX=["FLIGHT","RACE","CROWD","BATTLE","","AS IT SHOULD BE","NOT AS IN THIS VERSION"]
def code(c): return ord(c)&63
PAGE={4:{1:"APF MP1000 BENCHMARK",4:"FOUR SCENES, 10 SECONDS EACH",6:"IT PLAYS BY ITSELF",8:"VERSION 1"},5:{0:"APF MP1000 BENCHMARK VERSION 1",2:"SCENE            FPS",9:"42.0 SECONDS = 100 %",11:"CHECK"}}
for i in range(4): PAGE[i]={7:TX[i]}
ps=[]
for i in range(6):
    d=[]
    for y,s in PAGE[i].items(): d+=[y,len(s)]+[code(c) for c in s]
    ps.append(d+[255])
sy=[[len(s)]+[code(c) for c in s] for s in TX]
src=LOGIC.replace("256//NC",str(256//NC))+MUL+SCENES
src=src.replace("(pos>>LSH[g])&31 if g!=1 else (pos>>1)&31","LOFF[g]").replace("    for g in range(5): strip","    LOFF[0]=pos>>3; LOFF[1]=pos>>2; LOFF[2]=pos>>1; LOFF[3]=pos>>2; LOFF[4]=pos>>1\n    for g in range(5): strip")
src=src.replace("i&3|4)","UFOC[i&3])"); T("UFOC",[CYAN,MAGENTA,CYAN,RED]); 
m.code(src)
A='''
; mulh: mulh_u times mulh_v, the upper 8 bits
mulh:	ldab mulh_u
	clra
MULBITS	rts
; vb: has the television begun a new picture? counts it
vb:	tst 0x2003
	bpl vb1
	ldaa 0x2002
	inc tick
vb1:	rts
; ptr: PT to place A of the table at PT
rowf:	ldaa rowf_r
	bsr place
	ldaa rowf_v
	ldab #4
rowf1:	staa 0,x
	staa 1,x
	staa 2,x
	staa 3,x
	staa 4,x
	staa 5,x
	staa 6,x
	staa 7,x
	bsr eight
	decb
	bne rowf1
	bra vb
eight:	inx
	inx
	inx
	inx
	inx
	inx
	inx
	inx
	rts
; place: X to the first square of row A, which lies in this half
place:	suba by
	asla
	asla
	asla
	asla
	asla
	staa PB+1
	ldx PB
	rts
strip:	ldaa strip_r
	suba by
	cmpa #8
	bcs str0
	rts
str0:	ldaa strip_r
	bsr place
	stx r4
	ldaa #32
	staa r0
	ldaa strip_o
	anda #15
	staa r1
str1:	ldaa strip_g
	oraa r1
	clrb
	adda #lo(LAND)
	adcb #hi(LAND)
	staa PT+1
	stab PT
	ldx PT
	ldaa 0,x
	ldx r4
	staa 0,x
	inx
	stx r4
	ldaa r1
	inca
	anda #15
	staa r1
	dec r0
	bne str1
	bra vb
; roadr: grass, and nothing between the squares l and e
roadr:	ldaa roadr_r
	bsr place
	clrb
roa1:	cmpb roadr_l
	bcs roa2
	cmpb roadr_e
	bcc roa2
	ldaa #0x80
	bra roa3
roa2:	ldaa roadr_c
roa3:	staa 0,x
	inx
	incb
	cmpb #32
	bne roa1
	bra vb
; wallc: a column of squares: h: height times 16, k: colour
wallc:	ldaa wallc_h
	oraa by
	clrb
	adda #lo(COLT)
	adcb #hi(COLT)
	staa PT+1
	stab PT
	ldaa wallc_c
	staa PB+1
	ldaa #8
	staa r0
wal1:	ldx PT
	ldaa 0,x
	inx
	stx PT
	tsta
	beq wal2
	oraa wallc_k
	ldx PB
	staa 0,x
wal2:	ldaa PB+1
	adda #32
	staa PB+1
	dec r0
	bne wal1
	rts
dot:	ldaa dot_x
	suba #16
	staa r2
	ldaa dot_y
	suba #16
	staa r0
	ldaa dot_c
	ldaa #0x80
	staa r3
	clr r1
	inc r1
	ldaa #1
	bra pic2
; pic: a picture of up to 8 points in a row; the squares it touches take its colour
pic:	ldaa pic_p
	adda #lo(PO)
	staa PT+1
	ldaa #hi(PO)
	staa PT
	ldx PT
	ldaa 0,x
	clrb
	adda #lo(PICS)
	adcb #hi(PICS)
	staa PT+1
	stab PT
	ldx PT
	ldaa 0,x
	staa r1		; how many rows
	inx
	stx PT
	ldaa pic_y
	suba #16
	staa r0		; the row of points
pic1:	ldx PT
	ldaa 0,x
	inx
	stx PT
	staa r3
	ldaa pic_x
	suba #16
	staa r2
pic2:	ldaa r0
	lsra
	suba by
	cmpa #8
	bcc pic9
	asla
	asla
	asla
	asla
	asla
	staa r4		; the row of squares
	ldab #8
	ldaa r0
	lsra
	bcc pic3
	ldab #2
pic3:	stab r5
pic4:	asl r3
	bcc pic7
	ldaa r2
	cmpa #64
	bcc pic6
	ldab r5
	lsra
	bcc pic5
	lsrb
pic5:	adda r4
	staa PB+1
	ldx PB
	ldaa 0,x
	anda #0xF0
	cmpa pic_c
	bne pic5b
	orab 0,x
	stab 0,x
	bra pic6
pic5b:	orab pic_c
	stab 0,x
pic6:	inc r2
	tst r3
	bne pic4
	bra pic9
pic7:	inc r2
	tst r3
	bne pic4
pic9:	inc r0
	dec r1
	bne pic1
	jmp vb
barr:	ldaa #15
	bsr place
	ldab #32
	ldaa #0x9F
bar1:	tst barr_n
	beq bar2
	dec barr_n
	bra bar3
bar2:	ldaa #0x80
bar3:	staa 0,x
	inx
	decb
	bne bar1
	rts
; show: the finished half to the picture, read with the stack's pointer
show:	bsr vb
	sts r4
	ldx #0x200
	tst by
	beq sho0
	ldx #0x300
sho0:	lds #0xFF
	ldab #16
sho1:
COPY	jsr eight
	jsr eight
	decb
	bne sho1
	lds r4
	jmp vb
mode:	ldaa mode_v
	staa 0x2002
	rts
; tone: waits for the next picture and plays a note as long
tone:	ldaa tick
	cmpa due
	bne ton1
	rts
ton1:	ldaa hw
	eora #8
	staa hw
	staa 0x2003
	ldab tone_n
ton2:	decb
	bne ton2
	tst 0x2003
	bpl tone
	ldaa 0x2002
	inc tick
	bra tone
divide:	ldab sc
	stab PZ+1
	clr q0
	clr q1
	clr q2
	ldx #N0
	bsr divn
	staa r0
	ldx #N1
	bsr divn
	staa r1
	ldx #N2
	bsr divn
	staa r2
div1:	ldaa r0
	suba total_l
	staa r0
	ldaa r1
	sbca total_h
	staa r1
	ldaa r2
	sbca #0
	staa r2
	bcs div9
	inc q2
	ldaa q2
	cmpa #10
	bne div1
	clr q2
	inc q1
	ldaa q1
	cmpa #10
	bne div1
	clr q1
	inc q0
	bra div1
div9:	rts
divn:	ldab sc
	beq divn2
divn1:	inx
	decb
	bne divn1
divn2:	ldaa 0,x
	rts
; title: page n of words
title:	ldx #0x200
	ldaa #0x20
tit1:	staa 0,x
	inx
	cpx #0x400
	bne tit1
	clr 0x2002
	ldab title_n
	aslb
	addb #lo(PAGES)
	stab PT+1
	ldaa #hi(PAGES)
	staa PT
	ldx PT
	ldx 0,x
tit2:	ldab 0,x
	bmi tit9
	clra
	bsr vram
	inx
	bsr words
	inx
	bra tit2
tit9:	rts
; vram: r4 to square A of row B
vram:	psha
	clr r4
	aslb
	aslb
	aslb
	aslb
	rol r4
	aslb
	rol r4
	pula
	aba
	staa r5
	ldaa r4
	adda #2
	staa r4
	rts
words:	ldab 0,x
wor1:	inx
	ldaa 0,x
	stx PT
	ldx r4
	staa 0,x
	inx
	stx r4
	ldx PT
	decb
	bne wor1
	rts
say:	ldab say_n
	aslb
	addb #lo(SAYS)
	stab PT+1
	ldaa #hi(SAYS)
	staa PT
	ldx PT
	ldx 0,x
	ldaa say_x
	adda #0
	ldab say_y
	bsr vram
	bra words
letter:	ldaa letter_x
	ldab letter_y
	bsr vram
	ldx r4
	ldaa letter_v
	anda #63
	staa 0,x
	rts
hexa:	ldaa hexa_x
	ldab #11
	bsr vram
	ldx r4
	ldaa hexa_v
	lsra
	lsra
	lsra
	lsra
	bsr hex1
	ldaa hexa_v
	anda #15
hex1:	adda #48
	cmpa #58
	bcs hex2
	suba #57
hex2:	staa 0,x
	inx
	rts
'''
A="\n".join(l for l in A.split("\n") if l[:1]!=";")
A=A.replace("MULBITS","".join(f"\tlsr mulh_v\n\tbcc ma{i}\n\taba\nma{i}:\trora\n" for i in range(8))).replace("COPY","".join(f"\tpula\n\tstaa {i},x\n" for i in range(16)))
D="PB = 0x0E\nPZ = 0x0C\n"; w=0x10; D="PT = 0x08\nPB = 0x0A\nPZ = 0x0C\n"; w=0x0E
for n,l in m.vars:
    if n in SHARE: D+=f"{n} = {'MEMO' if SHARE[n]>=0 else 'ARG'}+{SHARE[n] if SHARE[n]>=0 else SHARE[n]+1000}\n"; continue
    if n in m.c.IDX: w+=1
    D+=f"{n} = {w}\n"; w+=l
print("memory",hex(w),"stack from there to 0xff")
by=lambda n,v:f"{n}:"+"".join("\tdb "+",".join(str(int(q)&255) for q in v[i:i+16])+"\n" for i in range(0,len(v),16))
tb="".join(f"\troom {len(v)}\n"+by(n,v) for n,v in sorted(m.tab.items(),key=lambda t:-len(t[1])))
tx="\troom 26\nPAGES:\tdw "+",".join(f"pg{i}" for i in range(6))+"\nSAYS:\tdw "+",".join(f"sy{i}" for i in range(len(sy)))+"\n"+"".join(by(f"pg{i}",p) for i,p in enumerate(ps))+"".join(by(f"sy{i}",p) for i,p in enumerate(sy))+by("PICS",PB)
def order(pc): # the tables, each within one page, with as little lost between them as can be
    l=sorted(m.tab,key=lambda n:-len(m.tab[n])); o=[]; rest=[]
    while l:
        r=256-pc%256; n=next((n for n in l if len(m.tab[n])<=r),None)
        if n is None: pc+=r; continue
        l.remove(n); o.append(n); pc+=len(m.tab[n])
    return "".join(f"\troom {len(m.tab[n])}\n"+by(n,m.tab[n]) for n in o)
text=lambda tb:D+"""
	org 0x8000
	db 0xBB
	org 0x8001
	jmp begin
	org 0x8010
begin:	sei
	lds #0xFF
	ldx #0
begin1:	clr 0,x
	inx
	cpx #0xFF
	bne begin1
	ldaa #1
	staa PB
	ldaa #0x38	; the port of the picture gives out
	staa 0x2001
	staa 0x2003
	ldaa #0xFF
	staa 0x2002
	ldaa #0x3C
	staa 0x2001
	ldaa #0x36
	staa hw
	staa 0x2003
	clr 0x2002
	jmp main
"""+m6800.tidy(m.text())+m.c.tables()+"code_end:\n"+A+"tab_start:\n"+tx+"tab_:\n"+tb+"end0:\n"
o,S=assemble(text(order(0)),m6800.enc)
t=text(order(S["tab_"])); o,S=assemble(t,m6800.enc)
print("code",S["code_end"]-0x8000,"routines",S["tab_start"]-S["code_end"],"tables",S["end0"]-S["tab_start"],{k:len(v) for k,v in m.tab.items() if len(v)>30});print("program",S["end0"]-0x8000,"of 8192")
assert S["end0"]<=0xA000
open(sys.argv[1],"wb").write(bytes(o.get(a,255)&255 for a in range(0x8000,0xA000)))
