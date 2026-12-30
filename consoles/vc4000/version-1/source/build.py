# build.py OUT.bin [EXPECT] : the whole game for the Interton VC 4000. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, s2650.py) are here
import sys,math
import s2650
from mini import Mini
from asm import assemble
from common import *
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
STEPS=[88,88,88,38]   # each scene has twice as many
PACE=[3,3,3,7]        # pictures of the television for one step
FPS=["%2d"%round(53/p) for p in PACE]
def b8(rows): return [sum(1<<(7-i) for i,c in enumerate(q[:8].ljust(8,".")) if c=="X") for q in (rows+["........"]*10)[:10]]
UF=b8(["...XX...","..XXXX..",".X.XX.X.",".XXXXXX.","XXXXXXXX","X.XX.XX.","XXXXXXXX",".XXXXXX.","..X..X..",".X....X."])
JET=b8(["XX......","XXX.....",".XXX....",".XXXXX..","XXXXXXXX","XXXXXXXX",".XXXXX..",".XXX....","XXX.....","XX......"])
CAR=b8(["..XXXX..",".X....X.",".X....X.","XXXXXXXX","X.XXXX.X","X.XXXX.X","XXXXXXXX","XX....XX","XX....XX"])
TREE=b8(["..XXXX..",".XXXXXX.","XXXXXX.X","XXXXXXXX","XX.XXXXX","XXXXXXXX",".XXXXXX.","...XX...","...XX...","..XXXX.."])
ROB=b8([".XXXXXX.",".X.XX.X.",".XXXXXX.","..XXXX..","XXXXXXXX","X.XXXX.X","X.XXXX.X","..XXXX..","..X..X..",".XX..XX."])
MN=[b8([MAN[k][0],MAN[k][0]]+MAN[k]) for k in (0,2)]
PICS=[UF,JET,CAR,TREE,MN[0],ROB,MN[1]]
F3={' ':"00000",'0':"75557",'1':"26227",'2':"71747",'3':"71317",'4':"55711",'5':"74717",'6':"74757",'7':"71122",'8':"75757",'9':"75717",'=':"07070",'%':"51245",
'A':"25755",'B':"65656",'C':"34443",'D':"65556",'E':"74647",'F':"74644",'G':"34553",'H':"55755",'I':"72227",'J':"11152",'K':"55655",'L':"44447",'M':"57755",'N':"65555",'O':"25552",'P':"65644",'Q':"25563",'R':"65655",'S':"34216",'T':"72222",'U':"55557",'V':"55552",'W':"55775",'X':"55255",'Y':"55222",'Z':"71247"}
LT="0123456789ABCDEF"+"".join(sorted(set(F3)-set("0123456789ABCDEF")))
TX=["FLIGHT%s"%FPS[0],"RACE  %s"%FPS[1],"CROWD %s"%FPS[2],"BATTLE%s"%FPS[3],"RIGHT   ","WRONG   ","VC 4000 ","BENCH  1","42 SEC  ","=100 %  "]
SRC='''
def seed(a):
    ra=a; rb=a+7; rc=1; rx=0
def rnd():
    rx+=1; ra=ra^rc^rx; rb=rb+ra; rc=(rc+(rb>>1))^ra
    return rc
def line(p,t):
    # line t of the texts to place p (0, 20, 40 ..) of the page
    ln=t<<3
    for lk in down(4): lq=TEXT[ln+6]; lr=TEXT[ln+7]; pair(p+15); ln-=2; p-=5
def pair(e):
    # the letters lq and lr side by side to e, e+1 ..; then on to the pair on the left
    lt=lq<<2; lq+=lt; lt=lr<<2; lr+=lt
    for lj in down(5): PAGE[e+lj]=(FONT[lq+lj]<<5)|(FONT[lr+lj]<<1)
def clear():
    asm("ppsu $20"); PIT=0; BACK=0x78
    for i in down(40): GRID[i]=0
def pages(k):
    # shows the page k pictures long
    while k!=0: page(); k-=1
def start():
    # the scene's name for a moment, then an empty scene with its shapes
    clear()
    for i in down(140): PAGE[i]=0
    line(60,sc); pages(25)
    shape(SHA[sc],SHB[sc])
    for i in down(12): Y2T[i]=253; SZ[i]=0; BG[i]=8
    for i in down(48): XX[i]=200
    for i in down(5): GCON[i]=0x3F; YY[i]=250
    seed(sc+1); step=0; pos=0; due=tick; asm("cpsu $20")
def shape(p,q):
    for d in down(10): a=PICS[p+d]; PVI[d]=a; PV2[d]=a; a=PICS[q+d]; PV1[d]=a; PV4[d]=a
def after(n):
    # waits until the step has taken n pictures of the television
    step+=1; due+=n
    if neg(due-tick): due=tick
    while tick!=due: pass
    bcd=bcd+0x67
    asm("dar r0"); asm("stra r0,bcd"); SCO=bcd
def fly_in():
    for i in down(28): a=rnd(); x[i]=(a&15)+FX[i&3]; vx[i]=rnd()&1
    for i in down(8): CA[i]=FCA[i]; CB[i]=FCA[7-i]; SZ[i]=0; BG[i]=0xB8|3; Y2T[i]=12
    Y2T[6]=253; Y2T[7]=253; BG[6]=0x28|3; BG[7]=0x28|3
def walk(n):
    # things in rows of four go to and fro and push each other
    for i in down(n):
        a=x[i]; d=i&3
        if vx[i]!=0:
            a+=1
            if d==3:
                if a>=168: vx[i]=0
            elif x[i+1]-a<9: vx[i]=0; vx[i+1]=1; a-=1
        else:
            a-=1
            if d==0:
                if a<14: vx[i]=1
        x[i]=a; XX[i]=a
    j=step&15; sum(x[j]); sum(x[j+12])
def fly():
    walk(28); i=24
    for d in range(4):
        # the land goes past, nearer rows faster
        a=LP[d]+LSP[d]; LP[d]=a; b=(a>>3)&31;
        a=LAND[b]; c=LAND[b+8]
        GRID[i]=a; GRID[i+1]=c; 
        if d==3: a=255; c=255
        GRID[i+2]=a; GRID[i+3]=c; i+=4
def fly_out():
    a=asr(SIN[(step>>1)&31],3)+18
    for i in down(4): YY[i]=a
def race_in():
    for i in down(4): SID[i]=RS[i]
    want=128; bend=128
    for i in down(4): CA[i]=0x1D; CB[i]=0x35; BG[i]=0x28
def edge(e):
    # e: how near. m: middle of the road, w: half of it
    w=RW[e>>3]; m=mul(bend-128,RB[e>>3]); m=94+m
def race():
    pos+=2
    if step&31==0: want=64+(rnd()&127)
    if bend<want: bend+=2
    elif bend!=want: bend-=2
    a=(step&31)
    if a==9: i=rnd()&3; e=rnd(); SID[i]=(e&63)-32
    for d in down(10):
        edge(d*24) if 0 else edge(DEP[d]); i=d<<1; a=m-w; b=m+w
        a=(a-30)>>3; b=(b-30)>>3
        if a>=16: a=0
        if b>=16: b=16
        GRID[i+20]=L8[a+8]|~L8[b+8]; GRID[i+21]=L8[a]|~L8[b]
def race_out():
    # three rows of two cars and two trees, bigger and bigger
    b=pos&63; b=b+(b>>2)
    cy=0
    for j in range(3):
        a=DE3[j]+b; edge(a); c=RYT[a>>3]; d=RSZ[a>>3]; e=HALF[d&3]
        if j==0:
            for i in down(4): YY[i]=c
        else: Y2T[j-1]=c-cy
        cy=c+LEN[d&3]; SZ[j]=d; i=j<<2; q=SID[j&3]; q=mul(q<<1,w); XX[i]=m+q-e; q=SID[(j+1)&3]; q=mul(q<<1,w); XX[i+2]=m-q-e
        w=w+(w>>2)+e; a=m-w-e; b2=m+w-e
        if a>=184 or m<w+e: a=200
        if b2>=184: b2=200
        XX[i+1]=a; XX[i+3]=b2
    Y2T[2]=253; sum(bend); sum(XX[step&7])
def crowd_in():
    for i in down(36): a=rnd(); x[i]=(a&15)+FX[i&3]; vx[i]=rnd()&1
    for i in down(12): CA[i]=CCA[i]; CB[i]=CCA[8-i]; BG[i]=0x79
    for i in down(20): GRID[(i<<1)&0xFC|(i&1)]=0xFF
def crowd_out():
    walk(36)
    # row after row jumps
    b=0
    for i in range(9):
        a=(step+(i<<3))&31
        if a<8: a=HOP[a]
        else: a=0
        if i==0:
            for d in down(4): YY[d]=26-a
        else: Y2T[i-1]=9+b-a
        b=a
    Y2T[8]=253
    b=40
    if step&2: b=60
    if step&1==0: shape(b,b)
def wall(a,b): return maze[(b<<4)|a]
def go(d):
    # the walker one step in direction d; 1: there is a wall
    a=ph[0]; b=qh[0]; j=0
    if d&1: j=8
    c=x[j+4]; k=0
    if d&2:
        if c<168: k=255
    elif c>=88: k=1
    if d&1: b=b+k
    else: a=a+k
    if wall(a,b): return 1
    if d&2:
        if c<STEP: x[j]=x[j]-1
        x[j+4]=c-STEP
    else:
        c=c+STEP; x[j+4]=c
        if c<STEP: x[j]=x[j]+1
    return 0
def battle_in():
    yaw=0; turn=0
    for g in down(NR+1): ph[g]=1+g+(g>>1); qh[g]=1; pl[g]=128; ql[g]=128
    for i in down(12): BG[i]=0x68|1; CA[i]=0x38; CB[i]=0x05
def battle():
    if turn!=0: turn-=1; yaw=(yaw+1)&31
    else:
        if go(yaw>>3): turn=8
    for g in range(1,NR+1):
        if (step+(g<<3))&31==0:
            a=ph[0]; b=qh[0]; pl[g]=pl[0]; ql[g]=ql[0]; d=yaw>>3
            for k in down(3):
                c=1
                if d&2: c=255
                if d&1: b=b+c
                else: a=a+c
                if wall(a,b): break
                ph[g]=a; qh[g]=b
def seen(g):
    a=ph[g]-ph[0]
    if a+6>=13: return 255
    ex=(a<<4)+(pl[g]>>4)-(pl[0]>>4)
    a=qh[g]-qh[0]
    if a+6>=13: return 255
    ey=(a<<4)+(ql[g]>>4)-(ql[0]>>4)
    c=SIN[yaw+8]; s=SIN[yaw]
    dp=mul(ex,c); a=mul(ey,s); dp=dp+a
    if neg(dp) or dp<3: return 255
    sd=mul(ey,c); a=mul(ex,s); sd=sd-a; right=1
    if neg(sd): sd=-sd; right=0
    if sd>=dp: return 255
    q=0
    for k in down(6):
        sd=sd<<1; q=q<<1
        if sd>=dp: sd=sd-dp; q+=1
    return q
def battle_out():
    prx=(ph[0]<<4)|(pl[0]>>4); pry=(qh[0]<<4)|(ql[0]>>4); rdi=(yaw&7)<<4
    for i in down(40): G2[i]=0
    for k in down(16):
        a=dirx[rdi+k]; b=dirx[143-rdi-k]
        if yaw&8: c=a; a=0-b; b=c
        if yaw&16: a=0-a; b=0-b
        rdx=a; rdy=b; a=ray(); rk[k]=a; b=BIT[k&7]; c=k>>3; d=c+18; c=c+20
        # the wall from the middle up and down
        for i in down(PH[a]): G2[c]=G2[c]|b; c+=2; G2[d]=G2[d]|b; d-=2
    for i in down(40): GRID[i]=G2[i]
    cs=0
    for g in range(1,NR+1):
        a=seen(g); b=200; cs=cs<<2
        if a<54 and dp<60:
            a=a+(a>>2); d=94-a
            if right: d=94+a
            if d>=30 and d<158:
                if dp<=(rk[(d-30)>>3]<<1)+4:
                    if dp<14: cs=cs|2; b=d-16
                    elif dp<30: cs=cs|1; b=d-8
                    else: b=d-4
        XX[g-1]=b; YY[g-1]=RYB[cs&3]
    # the first robot is the first sprite: its size belongs to the lowest bits
    a=(cs>>4)|(cs&12)|((cs&3)<<4)
    for i in down(12): SZ[i]=a
    j=step&3; sum(ql[j]); sum(pl[j]); sum(rk[step&15])
def main():
    clear(); d=0
    for a in down(32):
        # the maze: a bit for each field
        b=MZB[31-a];
        for k in down(8): maze[d]=b>>7; d+=1; b=b<<1
    for a in down(4): line(MUL20[a+1],a+6); CK[a]=0; LP[a]=0
    pages(200)
    for sc in range(4):
        start(); n=STP[sc]
        if sc==0: fly_in()
        elif sc==1: race_in()
        elif sc==2: crowd_in()
        else: battle_in()
        while n!=0:
            if sc==0: fly(); fly_out()
            elif sc==1: race(); race_out()
            elif sc==2: crowd_out()
            else: battle(); battle_out()
            after(PAC[sc]); n-=1
    clear()
    for a in down(5): line(MUL20[a],a)
    e=4
    for i in down(4):
        a=CK[i]; lq=a>>4; lr=a&15; pair((i<<2)+i+80)
        if a!=EX[i]: e=5
    line(100,e)
    while 1: page()
'''
SRC=SRC.replace("        edge(d*24) if 0 else edge(DEP[d]);","        edge(DEP[d]);").replace("    b=80+(((step>>1)&1)*10) if 0 else 80\n    if step&2: b=120\n","    b=80\n    if step&2: b=160\n").replace("a=pos>>(3-3); ","")
where=dict(i="r2",d="r1")
def make():
    m=Mini(s2650.Cpu(where)); m.c.extern=dict(page=[],ray=[],sum=["a"],mul=["u","v"])
    m.array(x=36,vx=36,maze=256,LP=4,SID=4,CK=4,PAGE=140,XX=48,YY=4,Y2T=12,CA=12,CB=12,SZ=12,BG=12,G2=40,rk=16)
    m.alias(ph=("x",4),pl=("x+4",4),qh=("x+8",4),ql=("x+12",4),way=("x+16",4))
    m.alias(PVI=("$1F00",80),GRID=("$1F80",40),GCON=("$1FA8",5),PIT=("$1FC7",0),BACK=("$1FC6",0),SCO=("$1FC9",0),PITCH0=("$1FC8",0))
    m.alias(PV1=("$1F10",16),PV2=("$1F20",16),PV4=("$1F40",16))
    for v in "sv0 svp rr tick bcd rdx rdy prx pry note mul_u mul_v".split(): m.var(v)
    m.consts(NR=3,STEP=48)
    T=m.table; T("EX",[EXP>>(24-8*i)&255 for i in range(4)]); f=lambda k:(k/63)**1.8
    T("TEXT",[LT.index(c) for t in TX for c in t]); T("FONT",[int(q,16) for c in LT for q in F3[c]]); T("PICS",sum(PICS,[])); T("SHA",[0,20,40,50]); T("SHB",[10,30,40,50])
    T("STP",[2*v for v in STEPS]); T("PAC",PACE); T("MZB",[sum(128>>i for i in range(8) if MAZE[k+i]) for k in range(0,256,8)])
    T("FX",[18,58,98,138]); T("FCA",[0x35,0x1A,0x2C,0x0B,0x31,0x15,0x2A,0]); pass
    LD="....XX...XXXX....X....XXX.....XX"; T("LAND",[sum(128>>i for i in range(8) if LD[(k+i)%32]=="X") for k in range(40)]); T("LSP",[2,4,6,9])
    T("SIN",[63*math.sin(a*math.pi/16) for a in range(40)]); T("HOP",[1,2,3,3,3,3,2,1])
    T("RS",[-40,25,44,-18]); T("DE3",[0,79,158]); T("RYT",[min(250,round(106+155*f(2*k))) for k in range(32)]); sz=[0 if k<12 else 1 if k<23 else 2 for k in range(32)]; T("RSZ",[s*0x55 for s in sz]); T("HALF",[4,8,16]); T("LEN",[12,22,42])
    T("RW",[round(4+58*f(2*k)) for k in range(32)]); T("RB",[round(90*(1-k/31)**2) for k in range(32)])
    yy=[120+10*k for k in range(10)]; T("DEP",[min(252,4*min(range(64),key=lambda k:abs(106+155*f(k)-y))) for y in yy]); pass
    T("L8",[0]*8+[(0xFF00>>k)&255 for k in range(8)]+[255]*9)
    T("CCA",[0x0C,0x15,0x22,0x01,0x11,0x24,0x0A,0x30,0x02]); pass
    T("BIT",[128>>k for k in range(8)]); T("PH",[min(10,max(1,round(10*5/(d+1)))) for d in range(33)]); T("RYB",[118,118,112,112]); T("MUL20",[20*k for k in range(7)])
    DX=[];DY=[]
    for a in range(9):
        for k in range(16):
            s=(k-7.5)/7.5*.8; c_,s_=math.cos(a*math.pi/16),math.sin(a*math.pi/16); DX.append(round(4*(c_-s_*s))); DY.append(round(4*(s_+c_*s)))
    T("dirx",DX); T("NOTES",[0 if n is None else round(7874/n-1) for q in (330,392,494,392,440,392,330,294) for n in (q,q,q/2,None)])
    pg=[(b+o,v) for b,q in((0,64),(16,80),(32,96),(64,112)) for o,v in((10,q),(11,q),(12,42),(13,17))]+[(0xC0,0x55)]+[(o,0) for o in(0xC1,0xC2,0xC8,0xC9)]; T("PGO",[p for p,_ in pg]); T("PGV",[v for _,v in pg])
    m.code(SRC); return m
m=make()
ASM='''
;;; sum
; the check number: c0 turned by a bit, with the new value; c1 gets it, c2 and c3 the same way
sum:	stra r0,sum_a
	strz r3
	loda r0,CK+0
	rrl r0
	eorz r3
	stra r0,CK+0
	adda r0,CK+1
	stra r0,CK+1
	strz r3
	loda r0,CK+2
	rrl r0
	eorz r3
	stra r0,CK+2
	adda r0,CK+3
	stra r0,CK+3
	retc un
;;; mul
; mul_u times what is in r0, both with a sign, by 128
mul:	stra r0,mul_v
	stra r1,mul_1
	stra r2,mul_2
	loda r1,mul_u
	strz r3
	eorz r1
	stra r0,mul_s
	lodz r1
	bcfx lt,@1
	eori r1,$FF
	addi r1,1
@1:	lodz r3
	bcfx lt,@2
	eori r3,$FF
	addi r3,1
@2:	eorz r0
	lodi r2,7
@3:	tmi r1,1
	bcfx eq,@4
	addz r3
@4:	rrr r0
	andi r0,$7F
	rrr r1
	bdrx r2,@3
	loda r1,mul_1
	loda r2,mul_2
	loda r3,mul_s
	bcfx lt,@5
	eori r0,$FF
	addi r0,1
@5:	andi r0,$FF
	retc un
;;; ray
; from prx,pry (16ths of a field) in steps of rdx,rdy to a wall; r0: how many steps
ray:	stra r1,mul_1
	stra r2,mul_2
	loda r1,prx
	loda r2,pry
	lodi r0,0
	stra r0,mul_s
@1:	loda r0,mul_s
	addi r0,1
	stra r0,mul_s
	comi r0,32
	bctx eq,@2
	adda r1,rdx
	adda r2,rdy
	lodz r1
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	andi r0,15
	strz r3
	lodz r2
	andi r0,$F0
	iorz r3
	strz r3
	loda r0,maze,r3
	bctx eq,@1
@2:	loda r1,mul_1
	loda r2,mul_2
	loda r0,mul_s
	retc un
;;; page
; shows the page once: seven lines of eight letters. The four figures of the chip are filled again for every line
page:	tpsu $80
	bctx eq,page
@1:	tpsu $80
	bcfx eq,@1
	lodi r3,21
@4:	subi r3,1
	loda r0,PGO,r3
	strz r2
	loda r0,PGV,r3
	stra r0,$1F00,r2
	comi r3,0
	bcfx eq,@4
	lodi r3,0
@2:
COPY	loda r0,$1FCA
@3:	loda r0,$1FCA
	andi r0,8
	bctx eq,@3
	addi r3,20
	comi r3,120
	bcfx eq,@2
	retc un
;;; irq
; a row of four figures is done, or the picture is: places and colours of the next row
irq:	stra r0,sv0
	spsl
	stra r0,svp
	ppsl $10
	loda r0,$1FCB
	andi r0,$40
	bcfx eq,@9
	loda r0,$1FCA
	andi r0,15
	bctx eq,@8		; the chip asks for ten lines: this row is done already
	loda r3,rr
	addi r3,1
	comi r3,12
	bctx eq,@8
	stra r3,rr
@1:	loda r0,Y2T,r3
	stra r0,$1F0D
	stra r0,$1F1D
	stra r0,$1F2D
	stra r0,$1F4D
	loda r0,CA,r3
	stra r0,$1FC1
	loda r0,CB,r3
	stra r0,$1FC2
	loda r0,SZ,r3
	stra r0,$1FC0
	loda r0,BG,r3
	stra r0,$1FC6
	rrl r3
	rrl r3
	loda r0,XX,r3
	stra r0,$1F0B
	loda r0,XX+1,r3
	stra r0,$1F1B
	loda r0,XX+2,r3
	stra r0,$1F2B
	loda r0,XX+3,r3
	stra r0,$1F4B
@8:	loda r0,svp
	andi r0,$C0
	bctx eq,@6
	bctx gt,@5
	loda r0,sv0
	cpsl $D0
	ppsl $80
	rete un
@5:	loda r0,sv0
	cpsl $D0
	ppsl $40
	rete un
@6:	loda r0,sv0
	cpsl $D0
	rete un
@9:	lodi r3,0
	stra r3,rr
	loda r0,XX
	stra r0,$1F0A
	loda r0,XX+1
	stra r0,$1F1A
	loda r0,XX+2
	stra r0,$1F2A
	loda r0,XX+3
	stra r0,$1F4A
	loda r0,YY
	stra r0,$1F0C
	loda r0,YY+1
	stra r0,$1F1C
	loda r0,YY+2
	stra r0,$1F2C
	loda r0,YY+3
	stra r0,$1F4C
	loda r0,tick
	addi r0,1
	stra r0,tick
	loda r0,note
	addi r0,1
	stra r0,note
	tmi r0,7
	bcfx eq,@1
	rrr r0
	rrr r0
	rrr r0
	andi r0,31
	strz r1
	loda r0,NOTES,r1
	stra r0,$1FC7
	bctx un,@1
'''
cp=""
for k,b in enumerate((0,0x10,0x20,0x40)):
    for r in range(5): cp+=f"\tloda r0,PAGE+{k*5+r},r3\n\tstra r0,{0x1F00+b+2*r}\n\tstra r0,{0x1F01+b+2*r}\n"
ASM=ASM.replace("COPY",cp)
for v in("mul_1","mul_2","mul_s","sum_a"): m.var(v)
def bytes_(n,v): return f"{n}:"+"".join("	db "+",".join(str(int(q)&255) for q in v[i:i+16])+"\n" for i in range(0,len(v),16))
D="";a=0x1800
for n,l in m.vars:
    if n not in where: D+=f"{n} = {a}\n"; a+=l
assert a<=0x1C00
t=D+"\n".join(m.ali)+'''
	org 0
	bcta un,begin
	bcta un,irq
begin:	ppsu $20
	cpsl $FF
	ppsl 2
	bcta un,main
'''+s2650.tidy(m.text())+ASM+"".join(bytes_(n,m.tab[n]) for n in m.tab)+"end0:\n"
open("/tmp/vc.asm","w").write(t); o,S=assemble(t,s2650.enc)
print("program",S["end0"],"of 5632, memory",a-0x1800,"of 1024"); assert S["end0"]<=0x1600 or "x" in sys.argv
open(sys.argv[1],"wb").write(bytes(o.get(a,255)&255 for a in range(0x1600)))
