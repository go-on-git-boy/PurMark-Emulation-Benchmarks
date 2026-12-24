# build.py OUT.st2 [CHECK] : the RCA Studio II (1802, picture chip 1861). env PACE=[..], ONLY=scene to start with
import sys,os
import c1802
from mini import Mini
from asm import assemble
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
PACE=eval(os.environ.get("PACE","[7,12,7,7]")); STEPS=[580//p for p in PACE]; N=6
ART=dict(SHIP="X...X|XX.XX|.XXX.|..X..",UFO="..XX..|XXXXXX|X.XX.X|.X..X.",BASE="...X...|..XXX..|.XXXXX.|XX.X.XX",
 CARB=".XXXX.|X....X|XXXXXX|X.XX.X|XX..XX",CARS=".XX.|XXXX|X..X",DOT="XX",DASH="X|X|X",
 MANA=".XX.|.XX.|XXXX|.XX.|X..X",MANB=".XX.|.XX.|.XX.|.XX.|.XX.",MANC="XXXX|XXXX|.XX.|.XX.|X..X",
 BLOCK="XXXXXXXX|X.X.X.X.|XXXXXXXX|.X.X.X.X",TANKH="XXXX..|XXXXXX|XXXX..",TANKV=".XX.|XXXX|XXXX",SHOT="XX|XX")
PO={}; PB=[]
for n,a in ART.items(): PO[n]=len(PB); PB+=[sum(1<<(7-i) for i,c in enumerate(l) if c=="X") for l in a.split("|")]+[0]
MAZE=["11111111","10000001","10110101","10000001","10101101","10000001","10110101","11111111"]
ARR=dict(x=N,y=N,u=N,v=N,g=N,C=22,F=4,c=4)
reg=dict(wall_a=("8",0),wall_b=("8",1),sum_v=("8",0),hexa_v=("6",1),place_n=("8",0),put_n=("8",0),i=("D",0),a=("D",1),b=("E",0),step=("E",1),sc=("F",0),j=("F",1),spr_x=("8",0),spr_y=("8",1),spr_p=("B",0),text_n=("B",0),tick=("9",0),wait_n=("8",0))
m=Mini(c1802.Cpu(set(ARR),reg)); m.array(**ARR); m.arr["pics"]=1
m.c.extern=dict(thing=[],rnd=[],sum=["v"],place=["n"],put=["n"],spr=["x","y","p"],cls=[],text=["n"],wait=["n"],divide=[],hexa=["v"])
for f,a in m.c.extern.items(): m.var(*[f"{f}_{q}" for q in a])
m.var("tick","at","t0","t1","k","ra")
m.consts(N=N,POINT=0); T=m.table
T("PICS",PB); T("MAZE",[int(r,2) for r in MAZE]); T("CURVE",[round(.028*(21-r)**2) for r in range(22)]); T("HOP",[0]*8+[1,3,4,5,5,4,3,1])
T("DX",[2,0,-2,0]); T("DY",[0,1,0,-1]); T("BEND",[round(4+4*__import__("math").sin(i*__import__("math").pi/8)) for i in range(16)]); T("PAC",PACE); T("LEFT",STEPS)
for k in range(2): T(f"N{k}",[s*600>>8*k for s in STEPS])
assert max(STEPS)*600<65536
G=dict(ORD="PICS+"); P=lambda n:f"lo(PICS)+{PO[n]}"
for n in ART: m.consts(**{"P_"+n:1000+PO[n]})
src='''
def go():
    # thing i one step on; it turns round at the edges
    a=x[i]+u[i]
    if a>=57: u[i]=-u[i]
    else: x[i]=a
    a=y[i]+v[i]
    if a>=20: v[i]=-v[i]
    else: y[i]=a
def road():
    # row j of the road: both edges
    a=C[j]-j-4; spr(a,j+10,P_DOT); a=C[j]+j+4; spr(a,j+10,P_DOT)
def car():
    a=y[i]+1
    if a>=28: a=9; v[i]=rnd()
    y[i]=a; j=a-8; a=C[j]
    if i<3:
        g[i]=P_CARS if j<8 else P_CARB
        b=j>>1
        if v[i]&1: b=-b
        a=a+b-2
    x[i]=a
def wall(a,b):
    b=MAZE[b]
    while a!=0: a=a-1; b=b<<1
    return b&128
def tank():
    if x[i]&7==0 and y[i]&3==0:
        if rnd()&3==0: v[i]=ra>>5
        while 1:
            j=v[i]&3; a=asr(DX[j])+(x[i]>>3); b=DY[j]+(y[i]>>2)
            if wall(a,b)==0: break
            v[i]=rnd()
    j=v[i]&3; x[i]=x[i]+DX[j]; y[i]=y[i]+DY[j]; g[i]=P_TANKV if j&1 else P_TANKH
def man():
    go(); b=HOP[step+(i<<1)+i&15]; g[i]=P_MANC if b else P_MANA if step&2 else P_MANB
    y[i]=(11 if i&1 else 23)-b
def bends():
    # every fourth of the 22 rows each step
    j=step&3
    while j<22:
        road(); a=0
        for k in down(BEND[(step>>3)&15]+1): a=a+CURVE[j]
        C[j]=(a>>2)+32-CURVE[j]; road(); j=j+4
def scene():
    cls(); place(17); text(sc); wait(48); cls(); ra=sc; k=(sc<<1)+sc; k=k+k
    for i in down(N): x[i]=INX[i+k]; y[i]=INY[i+k]; g[i]=ING[i+k]; u[i]=1; v[i]=1; thing()
    if sc==1:
        for j in down(22): C[j]=32; road()
    if sc==3:
        for b in down(8):
            for a in down(8):
                if wall(a,b): spr(a<<3,b<<2,P_BLOCK)
    if sc==2:
        for a in down(8): spr(a<<3,16,P_LINE); spr(a<<3,28,P_LINE)
    else:
        if sc!=3: spr(29,27,P_BASE)
    t0=0; t1=0; step=0; at=tick; due=tick
    while step!=LEFT[sc]:
        for i in down(N):
            thing()
            if sc==0: go()
            elif sc==1: car()
            elif sc==2: man()
            else: tank()
            thing(); sum(x[i]); sum(y[i])
        if sc==1: bends()
        if step&3==0: asm("seq")
        due=due+PAC[sc]
        while neg(tick-due): pass
        asm("req"); step+=1; a=tick-at; at=tick; t0=t0+a
        if t0<a: t1+=1
    divide()
def main():
    for sc in range(ONLYA,4): scene()
    cls()
    for i in down(4):
        place(i<<3); text(i); place((i<<3)+5); a=F[i]; b=0
        while a>=10: a=a-10; b=b+1
        put(b); put(POINT); put(a)
    place(32); b=0
    for i in range(4): hexa(c[i]); b=b|(c[i]^E[i])
    text(5 if b else 4)
    while 1: pass
'''
IN=[[(3*i*3+2,3*i+1,"UFO" if i&1 else "SHIP") for i in range(6)],[(32,9+3*i,"CARS" if i<3 else "DASH") for i in range(6)],[(8*i+4,11 if i&1 else 23,"MANA") for i in range(6)],[(8+8*(i%2)*5,4 if i<3 else 24,"TANKH") for i in range(6)]]
T("INX",[t[0] for q in IN for t in q]); T("INY",[t[1] for q in IN for t in q]); T("E",[EXP>>24-8*i for i in range(4)])
src=src.replace("ONLYA",os.environ.get("ONLY","0"))
PO["LINE"]=len(PB); PB+=[0xFF,0]; T("PICS",PB); T("ING",[0]*24); m.consts(P_LINE=1000+PO["LINE"])
# constants over 255 are places in the page of tables
_v=m.val
def simple(x,s=m,old=m.simple):
    v=s.val(x)
    return ("#",f"lo(PICS)+{v-1000}") if v is not None and v>=1000 else old(x)
m.simple=simple
src=src.replace("POINT","16"); m.code(src)
LET={"0":"757","1":0}
TX=["FLIGHT","RACE","CROWD","BATTLE"," RIGHT"," WRONG","RCA STUDIO II","BENCHMARK 1"]
F={" ":"...|...|...|...|...","A":".X.|X.X|XXX|X.X|X.X","B":"XX.|X.X|XX.|X.X|XX.","C":".XX|X..|X..|X..|.XX","D":"XX.|X.X|X.X|X.X|XX.","E":"XXX|X..|XX.|X..|XXX","F":"XXX|X..|XX.|X..|X..","G":".XX|X..|X.X|X.X|.XX","H":"X.X|X.X|XXX|X.X|X.X","I":"XXX|.X.|.X.|.X.|XXX","K":"X.X|X.X|XX.|X.X|X.X","L":"X..|X..|X..|X..|XXX","M":"X.X|XXX|XXX|X.X|X.X","N":"XX.|X.X|X.X|X.X|X.X","O":"XXX|X.X|X.X|X.X|XXX","R":"XX.|X.X|XX.|X.X|X.X","S":".XX|X..|.X.|..X|XX.","T":"XXX|.X.|.X.|.X.|.X.","U":"X.X|X.X|X.X|X.X|XXX","V":"X.X|X.X|X.X|X.X|.X.","W":"X.X|X.X|XXX|XXX|X.X","=":"...|XXX|...|XXX|...","%":"X.X|..X|.X.|X..|X.X",".":"...|...|...|...|.X."}
D=["XXX|X.X|X.X|X.X|XXX",".X.|XX.|.X.|.X.|XXX","XX.|..X|.X.|X..|XXX","XX.|..X|.X.|..X|XX.","X.X|X.X|XXX|..X|..X","XXX|X..|XX.|..X|XX.",".XX|X..|XXX|X.X|XXX","XXX|..X|.X.|.X.|.X.","XXX|X.X|XXX|X.X|XXX","XXX|X.X|XXX|..X|XX."]
F.update({str(i):d for i,d in enumerate(D)}); order=list("0123456789ABCDEF. ")+[c for c in F if c not in "0123456789ABCDEF. " and c in "".join(TX)]
font=[]
for c in order: b=int("".join("1" if q=="X" else "0" for q in F[c].replace("|",""))+"0",2); font+=[b>>8,b&255]
used=set(''.join(TX))
sys.stderr.write("letters not used: "+"".join(c for c in F if c not in used and c not in "0123456789ABCDEF.")+"\n")
def bs(t): return [order.index(c) for c in t]+[0xFF]
A='''
; ---- goes back to a program that called: D stays
back:	sep 3
goback:	plo 7
	inc 2
	lda 2
	phi 3
	ldn 2
	plo 3
	glo 7
	br back
caller:	sep 3
gocall:	lda 3
	phi 7
	lda 3
	plo 7
	glo 3
	stxd
	ghi 3
	stxd
	ghi 7
	phi 3
	glo 7
	plo 3
	br caller
; ---- the picture: 29 cycles to the first line, 6 between two lines, every row of points four times
	room 40
intend:	ldxa
	ret
int:	nop
	dec 2
	sav
	dec 2
	str 2
	inc 9
	sex 2
	ldi 9
	phi 0
	ldi 0
	plo 0
int1:	glo 0
	sex 2
	sex 2
	dec 0
	plo 0
	sex 2
	dec 0
	plo 0
	sex 2
	dec 0
	plo 0
	bn1 int1
	br intend
; ---- a picture of up to 8 points a row, turned over in the picture
thing:	ldi x
	str 2
	glo D
	add
	plo A
	ldn A
	plo 8
	glo A
	adi 6
	plo A
	ldn A
	phi 8
	glo A
	adi 18
	plo A
	ldn A
	plo B
spr:	ghi 8
	shl
	shl
	shl
	str 2
	glo 8
	shr
	shr
	shr
	or
	plo C
	ldi 9
	phi C
	glo 8
	ani 7
	plo 8
s1:	ldn B
	bz s9
	inc B
	phi 7
	ldi 0
	plo 7
	glo 8
	plo 6
s2:	glo 6
	bz s3
	dec 6
	ghi 7
	shr
	phi 7
	glo 7
	shrc
	plo 7
	br s2
s3:	ghi 7
	str 2
	ldn C
	xor
	str C
	inc C
	glo 7
	str 2
	ldn C
	xor
	str C
	glo C
	adi 7
	plo C
	br s1
s9:	sep 5
cls:	ldi 9
	phi C
	ldi 0
	plo C
cl1:	ldi 0
	str C
	inc C
	glo C
	bnz cl1
	sep 5
wait:	glo 9
	str 2
w1:	glo 9
	xor
	bz w1
	dec 8
	glo 8
	bnz wait
	sep 5
; ---- words: text n; RC keeps the place for the next letter
text:	glo B
	adi lo(TEXTS)
	plo B
	ldn B
	plo A
	ldi hi(WORDS)
	phi A
tx1:	lda A
	plo 6
	shl
	bdf tx9
	call letter
	br tx1
tx9:	ldi 8
	phi A
	sep 5
; the place D: 8 columns of bytes, 5 rows; RC, and R8.1 = 0 for the left half of a byte
place:	glo 8
	ani 7
	plo C
	glo 8
	shr
	shr
	shr
	str 2
	shl
	add
	shl
	shl
	shl
	shl
	str 2
	glo C
	add
	plo C
	ldi 9
	phi C
	ldi 0
	phi 8
	sep 5
; letter D at the place RC, and on by one
letter:	glo 6
	shl
	adi lo(FONT)
	plo 7
	ldi hi(FONT)
	phi 7
	lda 7
	phi 6
	ldn 7
	plo 6
	ldi 5
	plo 8
l1:	ldi 0
	plo 7
	ldi 3
	phi 7
l2:	glo 6
	shl
	plo 6
	ghi 6
	shlc
	phi 6
	glo 7
	shlc
	plo 7
	ghi 7
	smi 1
	phi 7
	bnz l2
	glo 7
	shl
	str 2
	ghi 8
	bnz l3
	ldn 2
	shl
	shl
	shl
	shl
	str 2
l3:	ldn C
	or
	str C
	glo C
	adi 8
	plo C
	dec 8
	glo 8
	bnz l1
	glo C
	smi 40
	plo C
	ghi 8
	xri 1
	phi 8
	bnz l4
	inc C
l4:	sep 5
hexa:	ghi 6
	phi F
	shr
	shr
	shr
	shr
	plo 6
	call letter
	ghi F
	ani 15
	plo 6
	br letter
; ---- the FPS of scene sc, times ten, at once onto D
divide:	glo F
	adi lo(N0)
	plo B
	ldn B
	plo 8
	glo B
	adi 4
	plo B
	ldn B
	phi 8
	ldi 0
	plo 6
	ldi t0
	plo A
	sex A
d1:	glo 8
	sm
	plo 8
	inc A
	ghi 8
	smb
	phi 8
	dec A
	bnf d2
	inc 6
	br d1
d2:	sex 2
	glo F
	adi F
	plo A
	glo 6
	str A
	sep 5
; ---- the number D of FPS as 12.3
fps:	plo 6
	ldi 0
	phi 8
	ldi 255
	phi 7
	sep 5
'''
A=A[:A.index("; ---- the number D")]
A+='''
put:	glo 8
	plo 6
	br letter
rnd:	ldi ra
	plo A
	ldn A
	shl
	shl
	str 2
	ldn A
	add
	adi 17
	str A
	shr
	shr
	shr
	sep 5
sum:	ldi c
	plo A
	glo 8
	str 2
	ldn A
	add
	str A
	str 2
	inc A
	ldn A
	adc
	str A
	str 2
	inc A
	ldn A
	adc
	str A
	str 2
	inc A
	ldn A
	adc
	str A
	sep 5
'''
w=0; Dd=""
for n,l in m.vars:
    if n in reg: continue
    Dd+=f"{n} = {w}\n"; w+=l
print("memory",w,"of about 230")
lab={"ING":[f"lo(PICS)+{PO[t[2]]}" for q in IN for t in q]}
by=lambda n,v:f"{n}:"+"".join("\tdb "+",".join(q if isinstance(q,str) else str(int(q)&255) for q in lab.get(n,v)[i:i+16])+"\n" for i in range(0,len(v),16))
wb=[]; wo=[]
for t in TX: wo.append(len(wb)); wb+=bs(t)
m.tab["TEXTS"]=[0]*8; nt=sum(map(len,m.tab.values()))
tb=f"\troom {nt}\nTAB:\n"+"".join(by(n,v) for n,v in m.tab.items() if n!="TEXTS")+"TEXTS:\tdb "+",".join(f"lo(WORDS)+{o}" for o in wo)+f"\n\troom {len(font)}\n"+by("FONT",font)
body=c1802.tidy(m.text()).split("\nbends:")
t=Dd+'''
	org 0x400
	dw begin	; the program of the console calls machine code at this address
begin:	sex 3
	dis
	db 0x33
	ldi hi(int)
	phi 1
	ldi lo(int)
	plo 1
	ldi 8
	phi 2
	phi A
	ldi 0
	plo A
b1:	ldi 0
	str A
	inc A
	glo A
	bnz b1
	ldi 8
	phi A
	ldi 255
	plo 2
	ldi hi(goback)
	phi 5
	ldi lo(goback)
	plo 5
	ldi hi(gocall)
	phi 4
	ldi lo(gocall)
	plo 4
	ldi hi(TAB)
	phi B
	sex 2
	call cls
	inp 1
	sex 3
	ret
	db 0x23
	ldi 8
	plo 8
	call place
	ldi 6
	plo B
	call text
	ldi 25
	plo 8
	call place
	ldi 7
	plo B
	call text
	ldi 240
	plo 8
	call wait
	br main
'''+body[0]+A+f"\troom {len(wb)}\n"+by("WORDS",wb)+"end1:\n"
def make(cut): # the second kilobyte lies at 0xC00
    return t.replace("call text\n\tldi 240","call text\n\tldi 240")+"\torg 0xC00\n"+tb+"\nbends:"+body[1]+"end2:\n"
x=make(0); o,S=assemble(x,c1802.enc)
print("first",S["end1"]-0x400,"second",S["end2"]-0xC00,"of 1024 each; tables",nt,len(font),len(wb))

h=bytearray(256); h[0:4]=b"RCA2"; h[4]=9; h[5]=1; h[8:10]=b"PN"; h[16:25]=b"BENCHMARK"; h[32:47]=b"BENCHMARK GAME\0"; h[64:72]=bytes([4,5,6,7,12,13,14,15])
open(sys.argv[1],"wb").write(bytes(h)+bytes(o.get(a,255) for r in(range(0x400,0x800),range(0xC00,0x1000)) for a in r))
if len(o)>2048 or S["end1"]>0x800 or S["end2"]>0x1000: raise SystemExit("too long")
