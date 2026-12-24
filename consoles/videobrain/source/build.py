# build.py OUT.bin [CHECK] : the VideoBrain (F8, picture chip UV201 with 16 things of any size). env PACE=[..] ONLY=n
import sys,os,math
import f8
from mini import Mini
from asm import assemble
from common import *
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
PACE=eval(os.environ.get("PACE","[3,4,3,5]")); STEPS=[588//p//4*4 for p in PACE]; pi=math.pi
b8=lambda art:[sum(1<<(7-i) for i,c in enumerate(r[k*8:k*8+8]) if c not in ". ") for r in art for k in range(len(art[0])//8)]
UF=[r for r in UFO if "#" in r]; EX=["..#.......#..#..","...#..#..#..#...","....#.####.#....",".#..########....","..##########.##.","....#########...",".##.########....","...#.######.##..","..#...####.#....",".....#..#...#..."]
SHIP=["...##...","...##...","..####..",".######.","########","########","#.####.#","#..##..#"]
JET=["#......#","##....##","########",".######.","..####..","...##..."]
CARB=[r for r in CAR if "#" in r or "k" in r]; CARS=["..####..",".#....#.","########","##.##.##","########",".#....#."]
dbl=lambda a:[r for r in a for _ in(0,1)]
RB=["..####..",".######.",".#.##.#.",".######.","..####..","########","########","#.####.#","#.####.#","..#..#..",".##..##.",".##..##."]
RC=["..##..","..##..",".####.",".####.",".#..#."]
ART={"UFOP":UF,"JET":dbl(JET),"BOOM":EX,"SHIP":dbl(SHIP),"HILL":["...##...","..####..",".######.",".######."]+["########"]*18,"CARB":CARB,"CARS":CARS,"MAN0":dbl(MAN[0]),"MAN1":dbl(MAN[1]),"MAN2":dbl(MAN[2]),"MAN3":dbl(MAN[3]),"SHOT":["...##..."]*6,
 "ROBA":scale(ROBOT,16,32),"ROBB":scale(ROBOT,16,26),"ROBC":RB,"CAR0":scale(CAR[2:14],16,20)}
r=__import__("random").Random(4); hh=[int(5+3*math.sin(x/11)+2*math.sin(x/4.3+1)) for x in range(192)]
PN=list(ART); PB=[]; PO=[]; PW=[]; PH=[]
for n in PN:
    a=[q.ljust((len(q)+7)//8*8,".") for q in ART[n]]; PO.append(len(PB)); PW.append(len(a[0])//8); PH.append(len(a)); PB+=b8(a)
# registers of the picture chip, by thing
UV=dict(RLO=0x800,RHI=0x810,RDX=0x820,RDY=0x830,RX=0x840,RY=0x850,RXY=0x870)
RAM=dict(vx=12,vy=8,h=14,mid=5,wh=12,wk=12,zb=12,total=4)
W=17
EXTG={"spr":0}
where=dict(a=4,b=5,i=6,j=7,tmp1=8,k=10,tmp0=9,c=11)
SRC='''
def rnd():
    ra=(ra<<2)+ra+17
    return ra>>3
def look(p,q):
    # thing i becomes picture p in colour q
    RLO[i]=PLO[p]; RHI[i]=PHI[p]|CHI[q]; RDX[i]=PDX[p]|CDX[q]; RDY[i]=PDY[p]; vb()
def solid(w,q,n):
    # thing i becomes a block of w bytes by n lines, out of the pattern
    RLO[i]=0; RHI[i]=12|CHI[q]; RDX[i]=w|128|CDX[q]; RDY[i]=n; vb()
def hide():
    for i in down(16): RDY[i]=0; RXY[i]=i; RX[i]=0
def walk():
    a=RX[i]+vx[i]
    if a>=176: vx[i]=-vx[i]
    else: RX[i]=a
    vb()
def words(p):
    # text p on its line
    i=TLINE[p]; j=TOFF[p]; b=0
    while 1:
        k=TXT[j]
        if k==255: break
        letter(b,i,k); j+=1; b+=1
def begin():
    page(); words(sc); wait(48); hide(); cmd(0x44)
    # rows for the blocks: on the race track every second eight are thinner
    for i in down(0):
        a=255
        if i&8 and sc==1: a=0xCC
        PATT[i]=a
    ra=sc; j=0; sky=SKY[sc]; ground=GND[sc]
    if sc<2: i=14; look(P_HILL,3); RDX[i]=152; RY[i]=138
    RY[15]=22; due=tick; last=tick; tl=0; step=0
def tail():
    # the end of every step: the check number, the bar, the note, the time
    sum(RX[step&15]); sum(RY[step&15]); vb(); i=15; solid(step>>3,3,5)
    due=due+PAC[sc]
    if neg(due-tick): due=tick
    tone(TUNE[step>>1&15])
    while tick-last>=4: last+=4; tl+=1
    step+=1
    if step!=LEFT[sc]: return 0
    total[sc]=tl
    return 1
def page():
    # all seven lines are one thing, 14 letters wide, every row two lines high
    hide(); sky=4; ground=4; clr_(); i=0; solid(14,7,63); RDX[i]=14; RX[i]=40; RY[i]=60; cmd(0x64)
def wait(n):
    while n!=0:
        due=tick+1; tone(0); n-=1
def main():
    page(); words(4); words(5); wait(240)
    sc=0; begin()
    for i in down(NF): RX[i]=8+(i<<4); RY[i]=30+(rnd()<<1); vx[i]=VX[i]; vy[i]=VX[i+1]; h[i]=0
    for i in range(9,12): solid(23,STRC[i-9],10); RY[i]=130+LINEY[i]
    i=12; look(P_SHIP,7); RY[i]=196
    i=13; look(P_SHOT,6)
    while 1:
        for i in down(NF):
            walk(); a=RY[i]+vy[i]
            if a-26>=100: vy[i]=-vy[i]
            else: RY[i]=a
            a=h[i]
            if a!=0: h[i]=a-1; look(P_BOOM,3)
            else: look(i&1,JCOL[i&1])
            vb()
        # the thing j and one after the other of the rest
        j+=1
        if j>=NF: j=0
        a=RX[j]; b=RY[j]
        for i in down(NF):
            vb()
            if i!=j and h[i]==0 and RX[i]-a+14<28 and RY[i]-b+12<24:
                h[i]=8; h[j]=8; vx[i]=-vx[i]; vy[j]=-vy[j]
        pos-=1; RX[9]=pos&7; RX[10]=(pos<<1)&7; a=(pos<<1)+pos; RX[11]=a&7
        a=90+SIN[step&31]; RX[12]=a; RX[13]=a; a=RY[13]-10
        if a<100: a=190
        RY[13]=a
        if tail(): break
    sc=1; begin()
    for i in down(3): vx[i]=LANE[i]; vy[i]=1+(i&1); RY[i+10]=154+(i<<5)
    i=13; look(P_CAR0,6); RY[i]=222; RX[i]=88
    bend=128; want=140; pos=0
    while 1:
        if step&31==0: want=rnd()<<3
        if bend<want: bend+=2
        else: bend-=2
        pos-=3; i=0
        for c in range(5):
            k=mulh(bend,BC[c]); k+=BM[c]; vb(); mid[c]=k; a=k-BW[c]; b=a>>3; a=a&7
            for j in range(2):
                solid(b,2,BH[c]); RX[i]=a; RY[i]=BY[c]; RLO[i]=pos&15; i+=1; a=k+BW[c]; b=192-a>>3
            vb()
        for j in down(3):
            i=j+10; a=RY[i]+vy[j]
            if step&1: a+=1
            if a>=226: a=154; vx[j]=LANE[rnd()&3]
            RY[i]=a; c=BAND[(a-150)>>3]; b=mulh(vx[j],BL[c]); a=mid[c]-(BL[c]>>1); RX[i]=a+b-6; look(P_CARS if c<2 else P_CARB,CARC[j])
            vb()
        if tail(): break
    sc=2; begin()
    for i in down(12): RX[i]=(i<<4)-i; h[i]=0; vx[i]=1 if rnd()&1 else 255
    for i in range(12,15): solid(24,STRC[i-12],5); RY[i]=FLO[i-12]+16
    while 1:
        for i in down(12):
            walk(); b=h[i]
            if b!=0: b-=1; h[i]=b
            elif rnd()==7: b=15; h[i]=15
            RY[i]=FLO[i]-(SIN[b]>>1)
            if b!=0: a=0
            else: a=(RX[i]>>2)&3
            look(a+P_MAN0,MANC[i&7])
        if tail(): break
    sc=3; begin()
    # rooms of three by three fields with a door in every wall, a pillar in every fourth room
    for i in down(0):
        a=i&3; b=(i>>4)&3; c=0
        if a==0:
            if b!=2: c=1
        elif b==0:
            if a!=2: c=1
        elif i&51==34 and ((i>>2)+(i>>6))&3==0: c=1
        maze[i]=c
    cell0=17; pl=128; ql=128; yaw=0; turn=0; rd=90
    for i in down(12): RX[i]=i<<4
    while 1:
        d=yaw>>3
        if turn!=0: turn-=1; yaw=(yaw+1)&31
        elif pl==128 and ql==128 and (maze[cell0+WAY[d]] or rnd()<4): turn=8
        else:
            a=WAYS[d]
            if d&1: b=ql+a; ql=b
            else: b=pl+a; pl=b
            if d<2: b+=224
            if b==224: cell0+=WAY[d]
            rd-=3
            if rd<10: rd=96
        yy=yaw<<3
        for i in down(12):
            a=yy+FAN[i]; b=a&127
            if b>=64: b=128-b
            b=b>>1; dx=DLX[b]; dz=DLX[32-b]; j=cell0; ix=1; m=0-pl
            if a+64&128: ix=255; m=pl
            sx=mulh(dx,m); iz=16; m=0-ql
            if a&128: iz=240; m=ql
            sz=mulh(dz,m)
            while 1:
                if sx<sz:
                    j=j+ix; d=sx; k=1; sx=sx+dx
                    if sx<dx: sx=255
                else:
                    j=j+iz; d=sz; k=6; sz=sz+dz
                    if sz<dz: sz=255
                if maze[j]: break
            zb[i]=d; d=mulh(d,FLAT[i]); wh[i]=TALL[d>>3]
            if d>=40: k+=2
            wk[i]=k; vb()
        for i in down(12): a=wh[i]; RY[i]=130-a; solid(2,WCOL[wk[i]],a+a)
        i=12; RDY[i]=0
        if zb[6]>=rd:
            look(ROBK[rd>>3],7); RY[i]=122; RX[i]=88+SIN[(step<<1)&31]
        if tail(): break
    page(); words(4)
    for sc in down(4):
        words(sc); a=N0[sc]; b=N1[sc]; c=total[sc]; j=0
        while 1:
            if a<c:
                if b==0: break
                b-=1
            a-=c; j+=1
        a=j
        for i in range(3):
            b=0; c=TENS[i]
            while a>=c: a-=c; b+=1
            letter(9+i+(i>>1),sc+1,b)
        letter(11,sc+1,16)
    words(6); j=6; d=0
    for i in range(4): a=ck[i]; d=d|(a^E[i]); m=a&15; letter(j,5,a>>4); j+=1; letter(j,5,m); j+=1
    if d==0: words(7)
    else: words(8)
    while 1: vb()
'''

TX=["FLIGHT","RACE","CROWD","BATTLE","VIDEOBRAIN","BENCHMARK 1","CHECK","RIGHT","WRONG"]
order=list("0123456789ABCDEF. "); order+=sorted(set("".join(TX))-set(order))
TXT=[]; TOFF=[]
for t in TX: TOFF.append(len(TXT)); TXT+=[order.index(c) for c in t]+[255]
FONT=sum((glyph(c) for c in order),[]); FONT=[v<<2 for v in FONT]
NF=8; FLOO=[60,124,188]
RAMB=0xF80; mem=set(RAM)|set(UV)|{"PATT","maze","HILLA","HILLB"}
def make(level):
    m=Mini(f8.Cpu(where,level,mem)); m.c.extern=dict(sum=["v"],cmd=["w"],vb=[],mulh=["u","v"],letter=["x","n","v"],tone=["n"],clr_=[]); m.names|=set(where)
    m.c.calls["tone"]={"vb"}; m.arr.update({n:16 for n in UV}); m.arr.update(PATT=256,maze=256,HILLA=256,HILLB=128); m.names|=mem
    m.arr.update(RAM,ck=4);  m.names.add("ck"); m.var("tick","state","sky","ground","dac")
    m.consts(NF=NF,STEP_=32,ONLYA=int(os.environ.get("ONLY","0")),**{"P_"+n:i for i,n in enumerate(PN)}); T=m.table
    m.tab["PLO"]=[f"lo(PICS+{o})" for o in PO]; m.tab["PHI"]=[f"hi(PICS+{o})" for o in PO]; T("PDX",PW); T("PDY",PH)
    col=[0,1,2,3,4,5,6,7]; T("CHI",[(c&1)<<7|(c&2)<<5|(c&4)<<3 for c in range(11)]); T("CDX",[(c>>3)<<5 for c in range(8)])
    T("TOFF",TOFF); T("TXT",TXT); T("SIN",[60*math.sin(i*pi/16) for i in range(32)]); T("VX",[1,-1,2,-2,1,-2,2,-1,1]); T("JCOL",[5,1]); T("TLINE",[1,2,3,4,0,1,5,6,6]); T("E",[EXP>>24-8*i for i in range(4)]); T("WAY",[1,16,255,240]); T("WAYS",[32,32,224,224]); T("TENS",[100,10,1])
    T("STRC",[2,3,2]); T("LINEY",[0]*9+[36,60,90]); T("SKY",[22,20,0,0]); T("GND",[2,0,0,0])
    yb=[153,165,180,198,218]; hb=[12,15,18,20,24]; T("BY",yb); T("BH",hb); f=lambda b:(yb[b]+hb[b]/2-148)/94; T("BW",[round(6+76*f(b)) for b in range(5)]); bc=[round(100*(1-f(b))**2) for b in range(5)]; T("BC",bc); T("BM",[96-c//2 for c in bc]); T("BL",[round(1.3*(6+76*f(b))) for b in range(5)]); T("LANE",[20,128,220,80])
    T("BAND",[next((b for b in range(4,-1,-1) if 150+8*i+4>=yb[b]),0) for i in range(12)]); T("CARC",[1,5,3]); T("FLO",FLOO*4); T("MANC",[1,2,3,6,7,5,3,6])
    fan=[math.atan((c-5.5)/5.5*.62) for c in range(12)]; T("FAN",[round(a*128/pi) for a in fan]); T("FLAT",[min(255,round(256*math.cos(a))) for a in fan]); T("DLX",[min(255,round(16/max(1e-6,math.cos(a*pi/128)))) for a in range(0,66,2)]); T("TALL",[min(98,max(3,round(820/(8*d+4)))) for d in range(32)]); T("ROBK",[PN.index("BOOM")]*2+[PN.index("ROBA")]+[PN.index("ROBB")]*3+[PN.index("ROBC")]*7); T("WCOL",[0,2,2,1,0,0,6,6,4])
    T("PAC",PACE); T("LEFT",[s&255 for s in STEPS]); T("N0",[s*150 for s in STEPS]); T("N1",[s*150>>8 for s in STEPS])
    pr=[330,392,494,392,440,392,330,294,330,494,587,494,440,494,392,330]; T("TUNE",sum([[round((5e5/q-100)/9),min(255,round((5e5/q/.75-100)/9))] for q in pr][:8],[]))
    m.code(SRC); return m
m=make({}); L=f8.levels(m.c.calls); L["main"]=4; m=make(L); L2=f8.levels(m.c.calls); print({n:v for n,v in L2.items() if v>2})
ASM="""
vb:	dci $08FB
	lm
	lr r0,a
	dci state
	lm
	ci 0
	lr a,r0
	bnz vb2
	; the sky was on: is the ground reached
	ci 139
	bc vb9
	dci state
	lis 1
	st
	dci ground
vbb:	lm
	dci $08F5
	st
vb9:	pop
vb2:	ci 139
	bnc vb9
	ci 8
	bc vb9
	dci tick
	lm
	inc
	dci tick
	st
	dci state
	clr
	st
	dci sky
	br vbb
tone:	lr k,p
ton1:	pi vb
	dci tick
	lm
	dci due
	xm
	bz ton9
	lr a,r1
	ci 0
	bz ton1
	lr r2,a
ton2:	dec 2
	bnz ton2
	dci dac
	lm
	xi 3
	dci dac
	st
	outs 0
	li $10
	outs 1
	clr
	outs 1
	br ton1
ton9:	pk
; the upper half of r0 times r1
mulh:	lis 8
	lr r3,a
	clr
	lr r2,a
mu1:	lr a,r1
	sr 1
	lr r1,a
	; was the lowest bit set
	lr a,r2
	br mu2
mu2:	pop
; letter r2 to column r0 of line r1
letter:	lr a,r2
	dci FONT
	adc
	adc
	adc
	adc
	adc
	adc
	adc
	xdc
	lr a,r1
	sl 1
	sl 1
	sl 1
	as 1
	dci $0C00
	adc
	adc
	adc
	adc
	adc
	adc
	adc
	adc
	adc
	adc
	adc
	adc
	adc
	adc
	lr a,r0
	adc
	lis 7
	lr r3,a
let1:	xdc
	lm
	xdc
	st
	lis 13
	adc
	dec 3
	bnz let1
	pop
; the check number: four bytes, each takes in the one before it, turned by a bit
sum:	lisu ck>>3
	lisl ck&7
	lis 4
	lr r1,a
sum1:	lr a,r0
	as 0
	bnc sum2
	inc
sum2:	as s
	lr i,a
	lr r0,a
	dec 1
	bnz sum1
	pop
cmd:	dci $08F7
	lr a,r0
	st
	pop
clr_:	dci $0C00
	lis 7
	lr r1,a
clr0:	li 128
	lr r0,a
clr1:	clr
	st
	dec 0
	bnz clr1
	dec 1
	bnz clr0
	pop
"""
# upper byte of a product: the second number is asked bit by bit from the lowest, the sum is halved with its carry
ASM=ASM[:ASM.index("mulh:")]+"mulh:	lis 8\n	lr r3,a\n	clr\n	lr r2,a\nmu1:	lr a,r1\n	ni 1\n	bz mu2\n	lr a,r2\n	as 0\n	lr r2,a\n	bnc mu3\n	sr 1\n	oi $80\n	br mu4\nmu2:	lr a,r2\nmu3:	sr 1\nmu4:	lr r2,a\n	lr a,r1\n	sr 1\n	lr r1,a\n	dec 3\n	bnz mu1\n	lr a,r2\n	pop\n"+ASM[ASM.index("; letter r2"):]
W1=dict(cmd_w=0,mulh_u=0,mulh_v=1,letter_x=0,letter_n=1,letter_v=2,tone_n=1,look_p=1,look_q=2,solid_w=0,solid_q=1,solid_n=2,mul_u=0,mul_v=1,sum_v=0,way_d=0); where.update(W1)
m=make(L)
text=m.text()
D="".join(f"{n} = {a}\n" for n,a in UV.items())+"ck = 56\nPATT = 0xC00\nmaze = 0xD00\nHILLA = 0xE00\nHILLB = 0xF20\n"; w=RAMB
for n,l in RAM.items(): D+=f"{n} = {w}\n"; w+=l
one=[n for n,l in m.vars if n not in where and n not in RAM]; inmem={"tick","state","sky","ground","due","dac"}
rank=sorted([n for n in one if n not in inmem],key=lambda n:(-m.c.use.get(n,0),n)); reg=rank[:43]; inmem|=set(rank[43:])
for n in sorted(inmem): D+=f"{n} = {w}\n"; w+=1
m.c.__class__.inmem=inmem; f8.INMEM=inmem; m=make(L); f8.REGS.update(f8.places(m.text(),reg)); text=f8.tidy(m.text()); D+="".join(f"{n} = {a}\n" for n,a in f8.REGS.items())
print("memory to",hex(w),"single values",len(one),"in memory",len(inmem)); assert w<=0x1000
def db(v): return ",".join(q if isinstance(q,str) else str(int(q)&255) for q in v)
tb="".join(f"{n}:	db {db(v)}\n" for n,v in m.tab.items())+"FONT:	db "+db(FONT)+"\nPICS:	db "+db(PB)+"\n"
t=D+"""
	org $1000
	jmp start
start:	di
	dci $0F80
	li 128
	lr r1,a
sta1:	clr
	st
	dec 1
	bnz sta1
	dci $08F7
	li $44
	st
	dci $08F2
	clr
	st
	jmp main
"""+text+ASM+"tables:\n"+tb+"end0:\n"
o,S=assemble(t,f8.enc); print("code",S["tables"]-0x1000,"tables",S["end0"]-S["tables"],"of 4096")
open(sys.argv[1],"wb").write(bytes(o.get(a,255)&255 for a in range(0x1000,0x2000)))
if S["end0"]>0x2000: raise SystemExit("too long")
