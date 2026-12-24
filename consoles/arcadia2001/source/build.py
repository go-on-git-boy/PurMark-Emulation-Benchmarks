# build.py OUT.bin [EXPECT] : the whole game. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, s2650.py) are here
import sys,math,ast
import s2650
from mini import Mini
from asm import assemble
from common import *
from logic import LOGIC
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
STEPS=[169,97,164,67]
LOGIC=LOGIC.replace("1+(g<<1)+g","1+g+(g>>1)").replace("maze[((b&15)<<4)|(a&15)]","maze[((b&15)<<4)|(a&15)]")
fn={f.name:ast.unparse(f) for f in ast.parse(LOGIC).body}; page=lambda names:"\n".join(fn[n] for n in names)+"\n"
for n in("battle_start","battle_step"): fn[n]=fn[n].replace("h[g] = 0","pass").replace("if h[g] != 0:\n            h[g] = h[g] - 1\n        elif go","if go")
def b8(rows): return [sum(1<<(7-i) for i,c in enumerate(q[:8].ljust(8,".")) if c in "#X") for q in (rows+["........"]*8)[:8]]
UF=b8(["...XX...","..XXXX..",".XXXXXX.","XXXXXXXX","X.XX.XX.","XXXXXXXX",".XXXXXX.","...XX..."]); CA=b8(["..XXXX..",".X....X.",".X....X.","XXXXXXXX","X.XXXX.X","XXXXXXXX","XX....XX","XX....XX"]); TR=b8(["..XXXX..",".XXXXXX.","XXXXXXXX","XXXXXXXX",".XXXXXX.","...XX...","...XX...","...XX..."])
RO=b8(["..XXXX..","..X.X...","..XXXX..","XXXXXXXX","X.XXXX.X","..XXXX..","..X..X..",".XX..XX."]); MN=[b8(MAN[k]) for k in range(4)]; CL=b8(["........","..XX....",".XXXX.X.","XXXXXXXX","XXXXXXXX",".XXXXXX."]); FU=[255]*8
BR=[0x7F,0x7F,0x7F,0,0xF7,0xF7,0xF7,0]; UP=[0]*4+BR[4:]; DN=BR[:4]+[0]*4; LI=[255,255,0,0,0,0,0,0]
SH=b8(['...XX...','...XX...','..XXXX..','..XXXX..','.XXXXXX.','XXXXXXXX','XX.XX.XX','X..XX..X'])
SETS=[UF+UF+UF+UF+FU+CL+LI+SH, CA+CA+CA+CA+FU+TR+LI+FU, MN[0]*4+MN[0]+MN[2]+LI+FU, RO*4+BR+UP+DN+FU]
code=lambda c: {" ":0,".":0x34,",":0x35,"+":0x36}.get(c) if c in " .,+" else (0x10+int(c) if c.isdigit() else 0x1A+ord(c)-65)
TX=[" ARCADIA 2001   "," BENCHMARK 1    "," FOUR SCENES    "," 42 SECONDS FROM"," FLIGHT TO      "," RESULTS        "," FULL SPEED IS  "," 42 SECONDS     "," SAME RUN       "," RIGHT          "," WRONG          ","FLIGHT          ","RACE            ","CROWD           ","BATTLE          "]
where=dict(i="r2",d="r1")
FAR=["race_start","race_step","race_out","at","race_in","battle_start","battle_step","battle_in","battle_out","seen"]
SRC=page(["seed","rnd","sum","fly_start","fly_step","crowd_start","crowd_step","race_start","race_step","wall","go","battle_start","battle_step","seen"])+'''
def mul(u,v):
    a=0; sg=u^v
    if neg(u): u=-u
    if neg(v): v=-v
    for k2 in down(7):
        if u&1: a=a+v
        a=a>>1; u=u>>1
    if neg(sg): return -a
    return a
def clear(c):
    for i in down(208): S0[i]=c; S1[i]=c
def text(p,t):
    # line t of the texts to place p of the upper half
    d=t<<4
    for i in range(16): S0[p]=TEXT[d]; p+=1; d+=1
def begin(k,c):
    VOL=0
    # an empty picture; k: its set of shapes, c: colours
    vb(); COL=c; clear(0)
    for i in down(8): SPR[i]=0
    a=k<<6; k=a
    for i in down(64): PIC[i]=PICS[k+i]
    scn=k>>6; text(0,scn+11)
    for i in down(9): S0[i+7]=0xBE
    step=0; barp=7; barn=0
    for a in down(120):
        for i in down(120): pass
def put(n,p,q):
    # figure n to the point p,q of the screen
    n=n<<1; SPR[n+1]=p+45; SPR[n]=242-q
def tune():
    a=NOTE[step&31]
    if a!=0: PITCH=a; VOL=0x0B
    else: VOL=0
def ground():
    # 13 rows in two colours, GR[row]: where
    i=0
    for d in range(13):
        if (LAND[d]+pos)&16: a=0x7C
        else: a=0x3C
        for k2 in down(16): S1[i]=a; i+=1
def ground2(a):
    # three ships over the horizon
    for i in down(48): S0[160+i]=0
    S0[a+157]=0x7F; S0[a+178]=0xBF; S0[a+163]=0xFF
def fly_out():
    ground(); a=asr(SIN[(step>>2)&31],4)+7; ground2(a)
    vb(); vb()
    for i in down(4): put(i,x[i],y[i]+16)
    a=0xE8; b=0xE8
    if h[0]!=0: a=0xFD
    COLA=a; COLB=b
def fly_in():
    for i in down(5): S0[CLO[i]]=0x3D
def race_in():
    for i in down(8): S0[HIL[i]]=0x7D
def at(e):
    # depth e: q the line in the lower half, w half the road, m its middle, in points
    e=e>>2; q=RY[e]; w=RW[e]; m=mul(bend-128,RB[e]); m=64+asr(m)
def race_out():
    # the road, row after row, in rl and rr the columns of its edges
    b=0; r2=0
    while r2!=13:
        d=RD[r2]; at(d); k=(m-w)>>3; e=(m+w)>>3
        if m<w: k=0
        c=0x7C; g=0xBC; j=0x3C
        if (d+pos)&16: g=0xFC; j=0xFC
        i=b
        while i!=b+16: S1[i]=c; i+=1
        i=b+k; d=e-k
        while d!=0: S1[i]=0xFC; i+=1; d-=1
        S1[b+k]=g; S1[b+e]=g; i=(m>>3)+b; S1[i]=j
        r2+=1; b+=16
    vb(); cs=0
    for j in down(NC):
        at(y[j]); a=mul(x[j]-128,w); a=m-4+a+a; put(j,a,q+92)
        if q<50: cs=cs|SMALL[j]
    COLB=CA0|(cs&0xC0); COLA=CA1|((cs<<4)&0xC0)
def crowd_in():
    for i in down(16):
        S0[i+64]=0xFE; S0[i+128]=0xFE; S0[i+192]=0xFE
        for d in down(5): a=(d<<5)+i; S1[a+16]=0x3C|((i+d&1))
def crowd_out():
    # the watchers move, a wave of colour goes through them
    d=((step>>2)&1)<<3
    for i in down(8): PIC[32+i]=PICS[160+(d^0)+i]; PIC[40+i]=PICS[160+(d^8)+i]
    for i in down(5):
        a=(i<<5)+16; b=(step+i)&15; S1[a+b]=0xBC; b=(b-3)&15; S1[a+b]=0x3C
    vb(); vb(); vb()
    for i in down(CN): put(i,x[i],FLY[i]-HOPT[h[i]])
def battle_in(): pass
def battle_out():
    rays(); paint(); vb(); cs=0
    for g in range(1,NR+1):
        a=seen(g); j=g-1; b=0
        if a<54 and dp<60:
            a=a+(a>>2)
            if right: c=60+a
            else: c=60-a
            if c<124 and dp<=rk[c>>3]&127: b=1
        if b:
            if dp>24: cs=cs|SMALL[j]; put(j,c,104)
            else: put(j,c,100)
        else: a=j<<1; a+=1; SPR[a]=0
    COLB=0x05|(cs&0xC0); COLA=0x18|((cs<<4)&0xC0)
def go_on(k):
    step+=1; barn+=1
    if barn==BARN[k]:
        barn=0
        if barp<16: S0[barp]=BC[scn]; barp+=1
def title():
    begin(0,0x8F); clear(0); text(48,0); text(80,1); text(128,3); text(160,4); text(192,5)
    for k2 in down(4):
        for a in down(220):
            for i in down(230): pass
def hexd(a): S0[j]=HEX[a>>4]; j+=1; S0[j]=HEX[a&15]; j+=1
def result():
    begin(0,0x8F); clear(0); text(16,5); text(48,6); text(80,7); text(128,8); j=161; hexd(c0); hexd(c1); hexd(c2); hexd(c3)
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(192,9)
    else: text(192,10)
    while 1: pass
def main():
    title(); c0=0; c1=0; c2=0; c3=0
    begin(0,0x8A); fly_start(); fly_in()
    while step!=STEPS0: tune(); fly_step(); fly_out(); i=step&3; sum(x[i]); sum(y[i]); sum(vx[i]); go_on(0)
    begin(1,0x8A); race_start(); race_in()
    while step!=STEPS1: tune(); race_step(); race_out(); i=step&3; sum(x[i]); sum(y[i]); sum(vx[i]); go_on(1)
    begin(2,0x87); crowd_start(); crowd_in(); COLA=0x14; COLB=0x02
    while step!=STEPS2: tune(); crowd_step(); crowd_out(); i=step&3; sum(x[i]); sum(y[i]); sum(vx[i]); go_on(2)
    begin(3,0x8F); battle_start(); battle_in()
    while step!=STEPS3: tune(); battle_step(); battle_out(); i=step&3; sum(ql[i]); sum(pl[i]); sum(rk[step&15]); go_on(3)
    result()
'''
def make():
    m=Mini(s2650.Cpu(where,FAR)); m.c.extern=dict(vb=[],rays=[],paint=[]); m.array(x=4,y=4,vx=4,vy=4,h=4)
    m.alias(ph=("x",4),pl=("y",4),qh=("vx",4),ql=("vy",4),way=("h",4)); m.array(rk=16)
    m.alias(S0=("$1800",208),S1=("$1A00",208),SPR=("$18F0",8),PIC=("$1980",64),PITCH=("$18FD",0),VOL=("$18FE",0),COL=("$19F9",0),COLA=("$19FA",0),COLB=("$19FB",0))
    m.consts(FN=4,CN=4,NC=4,NR=3,XL=1,XH=119,XR=63,YH=100,YR=63,HX=8,HY=16,FL=2,CWID=120,SLOW=0,MEET=8,STEP=48,E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255,CA0=0x28|7,CA1=0x08|4,**{f"STEPS{i}":v for i,v in enumerate(STEPS)})
    T=m.table
    T("BC",[0xBC,0xBC,0xBF,0xBF]); T("PICS",sum(SETS,[])); T("TEXT",[code(c) for t in TX for c in t]); T("HEX",[code(c) for c in "0123456789ABCDEF"]); T("SIN",[63*math.sin(a*math.pi/16) for a in range(40)]); T("LAND",[round(700/(k+3)) for k in range(13)]); T("CLO",[35,41,60,86,107]); T("HIL",[194,195,196,200,201,205,206,207])
    T("RY",[round(100*(1-i/64)**1.7) for i in range(64)]); T("RW",[round(4+48*(1-i/64)**1.7) for i in range(64)]); T("RB",[min(120,(i*i)//24) for i in range(64)]); T("SMALL",[0x80,0x40,0x08,0x04]); T("LANE",[-26,0,26,-26])
    T("RD",[min(255,round(256*(1-((r*8+5)/104)**(1/1.7)))) for r in range(13)])
    T("HOPT",[0,2,4,5,6,7,7,8,8,7,7,6,5,4,2,1]); T("FLY",[16,48,16,48]); T("maze",MAZE); T("BARN",[v//9 for v in STEPS])
    T("NOTE",[0 if n is None else round(7860/n-1) for q in (330,392,494,392,440,392,330,294) for n in (q,q,q/2,None)])
    m.code(SRC); return m
m=make()
RAYS='''
; sixteen looks from the walker, a quarter of a field for each step: rk: how far (8ths of a field, 128: the other sort of side), wk: height
;;; rays
rays:	ppsl $10
	lodi r1,15
@1:	lodi r2,0
	loda r0,*P_yaw
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	strz r3
	andi r0,$F0
	iorz r1
	stra r0,*P_rdi		; place in the table of ways
	lodz r3
	andi r0,1
	stra r0,*P_rhi
	loda r0,*P_ph
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	stra r0,*P_rx
	loda r0,*P_pl
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	andi r0,15
	iora r0,*P_rx
	stra r0,*P_rx
	loda r0,*P_qh
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	stra r0,*P_ry
	loda r0,*P_ql
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	andi r0,15
	iora r0,*P_ry
	stra r0,*P_ry
	loda r3,*P_rdi
	loda r0,*P_rhi
	bcfx eq,@2
	loda r0,dirx,r3
	stra r0,*P_rdx
	loda r0,diry,r3
	bctx un,@3
@2:	loda r0,dirx+256,r3
	stra r0,*P_rdx
	loda r0,diry+256,r3
@3:	stra r0,*P_rdy
@4:	addi r2,1
	loda r0,*P_rx
	adda r0,*P_rdx
	stra r0,*P_rx
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	andi r0,15
	strz r3
	loda r0,*P_ry
	andi r0,$F0
	iorz r3
	strz r3
	loda r0,maze1,r3
	bcfx eq,@5
	loda r0,*P_ry
	adda r0,*P_rdy
	stra r0,*P_ry
	andi r0,$F0
	strz r0
	stra r0,*P_rdi
	loda r0,*P_rx
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	andi r0,15
	iora r0,*P_rdi
	strz r3
	loda r0,maze1,r3
	bcfx eq,@6
	comi r2,31
	bcfx eq,@4
	lodi r0,1
@6:	iori r0,$80
@5:	stra r0,*P_rx		; the sort of wall
	lodz r2
	rrl r0
	strz r2
	loda r0,*P_rx
	andi r0,$80
	iorz r2
	stra r0,*P_rk,r1
	subi r1,1
	comi r1,$FF
	bcfx eq,@1
	cpsl $10
	retc un
; the walls, column after column, two rows at a time: up from the middle and down from it
;;; paint
paint:	ppsl $10
	lodi r1,15
@1:	loda r0,*P_rk,r1
	lodi r3,$BC		; red, or yellow on the other sort of side
	andi r0,$80
	bctx eq,@2
	lodi r3,$3C
@2:	stra r3,*P_rx
	loda r0,*P_rk,r1
	andi r0,$7F
	strz r3
	loda r0,PH,r3		; half the height in half signs
	strz r2
	lodz r1
	addi r0,$C0
	stra r0,*P_ry		; up: row 12
	stra r1,*P_rdi		; down: row 13
	lodi r0,12
	stra r0,*P_rdx
@3:	comi r2,2
	bctx lt,@4
	subi r2,2
	loda r0,*P_rx
	loda r3,*P_ry
	stra r0,*P_S0,r3
	loda r3,*P_rdi
	stra r0,*P_S1,r3
	bctx un,@6
@4:	comi r2,1
	bcfx eq,@5
	subi r2,1
	loda r0,*P_rx
	addi r0,1
	loda r3,*P_ry
	stra r0,*P_S0,r3
	loda r0,*P_rx
	addi r0,2
	loda r3,*P_rdi
	stra r0,*P_S1,r3
	bctx un,@6
@5:	lodi r0,0
	loda r3,*P_ry
	stra r0,*P_S0,r3
	lodi r0,$7F
	loda r3,*P_rdi
	stra r0,*P_S1,r3
@6:	loda r0,*P_ry
	subi r0,16
	stra r0,*P_ry
	loda r0,*P_rdi
	addi r0,16
	stra r0,*P_rdi
	loda r0,*P_rdx
	subi r0,1
	stra r0,*P_rdx
	bcfx eq,@3
	subi r1,1
	comi r1,$FF
	bcfx eq,@1
	cpsl $10
	retc un
'''.replace("	strz r0\n","")
VB='''
; waits for the end of the picture
;;; vb
vb:	tpsu $80
	bctx eq,vb
@1:	tpsu $80
	bcfx eq,@1
	retc un
'''
DX=[];DY=[]
for a in range(32):
    for k in range(16):
        s=(k-7.5)/7.5*.75; c_,s_=math.cos(a*math.pi/16),math.sin(a*math.pi/16); DX.append(round(4*(c_-s_*s))&255); DY.append(round(4*(s_+c_*s))&255)
PH=[min(24,max(1,round(24*6/(d+1)))) for d in range(64)]
def bytes_(n,v): return f"{n}:"+"".join("	db "+",".join(str(int(q)&255) for q in v[i:i+16])+"\n" for i in range(0,len(v),16))
rv=["rx_","ry_"]; RV=["rdi","rhi","rx2","ry2","rdx","rdy"]
RAYS=RAYS.replace("P_rx","P_rx2").replace("P_ry","P_ry2")
for v in RV: m.var(v)
# ---- places: names of one function share theirs with those of functions that never run at the same time
KEEP={"nj","pos","want","bend","ra","rb","rc","rx","turn","yaw","step","barp","barn"}
def reach(f,s):
    for g in m.c.calls.get(f,()):
        if g not in s: s.add(g); reach(g,s)
    return s
Rc={f:reach(f,set()) for f in m.c.calls}; arg={f"{f}_{a}":f for f,p in m.funcs.items() for a in p}
free=list(range(0x18D0,0x18F0)); free2=list(range(0x1AD0,0x1B00)); D=""
for n,l in m.vars:
    if l>1:
        L=free2 if len(free2)>=l else free
        D+=f"{n} = {L[0]}\n"; del L[:l]
free=free+free2; slots=[]
for n,l in m.vars:
    if l>1 or n in where: continue
    u={"rays"} if n in RV else {arg[n]} if n in arg else m.c.users.get(n,set())
    if n in KEEP or len(u)!=1 or next(iter(u))=="main": D+=f"{n} = {free.pop(0) if free else print('no place for',n) or 0}\n"; continue
    f=next(iter(u))
    for s in slots:
        if all(f!=g and g not in Rc.get(f,()) and f not in Rc.get(g,()) for g in s[0]): s[0].append(f); s[1].append(n); break
    else: slots.append([[f],[n]])
for s in slots: a=free.pop(0) if free else print("no place for",s[1]) or 0; D+="".join(f"{n} = {a}\n" for n in s[1])
bl=[";;; "+b for b in m.text().split(";;; ")[1:]]; name=lambda b:b.split("\n")[0][4:]
farT=sorted({v for v in m.tab if any(f in FAR for f in m.c.users.get(v,()))})
P=set(m.c.ptr)|{"yaw","ph","pl","qh","ql","rk","S0","S1"}|set(RV); P={v for v in P if v.split("+")[0] not in m.tab}
near=[n for n in m.tab if any(f not in FAR for f in m.c.users.get(n,()))]
t="\n".join(m.ali)+"\n"+D+'''	org 0
	bcta un,start
	retc un
start:	ppsu $20
	cpsl $FF
	ppsl 2
	lodi r0,$0
	stra r0,$18FE
	lodi r0,$40
	stra r0,$19F8
	lodi r0,$F0
	stra r0,$18FC
	bcta un,main
'''+VB+"".join(b for b in bl if name(b) not in FAR)+"".join(bytes_(n,m.tab[n]) for n in near)+"end0:\n	org $2000\n"
far="".join(b for b in bl if name(b) in FAR)+RAYS
for n in farT: far=far.replace("*P_"+n+",","T1_"+n+",").replace("*P_"+n+"\n","T1_"+n+"\n")
t+=far+"".join(bytes_("T1_"+n,m.tab[n]) for n in farT)+bytes_("maze1",MAZE)+bytes_("dirx",DX)+bytes_("diry",DY)+bytes_("PH",PH)+"".join(f"P_{v.replace('+','_')}:	db hi({v}),lo({v})\n" for v in sorted(P))+"end1:\n"
open("/tmp/arc.asm","w").write(t); o,S=assemble(t,s2650.enc)
print("first page",S["end0"],"second",S["end1"]-0x2000,"of 4096 each; places left",len(free))
open(sys.argv[1],"wb").write(bytes(o.get(a,0)&255 for a in list(range(4096))+list(range(0x2000,0x3000))))
