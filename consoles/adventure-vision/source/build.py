# build.py OUT.bin [CHECK] : the Adventure Vision (8048, a row of 40 lights and a turning mirror: 150 by 40 points, 14 pictures a second)
import sys,os,math
import i8048
from mini import Mini
from asm import assemble
from common import *
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
ST=[int(v) for v in os.environ.get("STEPS","135,135,135,135").split(",")]; pi=math.pi
def cols(art): return [sum(1<<(7-y) for y,r in enumerate(art[:8]) if x<len(r) and r[x] not in ". ") for x in range(len(art[0]))]
A=dict(UFO="...XXXX...|..XXXXXX..|.XX.XX.XX.|XXXXXXXXXX|..X.XX.X..",JET="X......X|XX....XX|XXXXXXXX|.XX..XX.|..XXXX..|...XX...",BOOM="X..X...X|.X.X..X.|..XXXX..|XXX.XXXX|..XXXX..|.X.X..X.|X..X...X",SHIP="....X....|....X....|...XXX...|...X.X...|..XX.XX..|.XXXXXXX.|XXX...XXX|X.......X",
 CARB="..XXXXXXXX..|.XX......XX.|.X........X.|XXXXXXXXXXXX|X.XX.XX.XX.X|XXXXXXXXXXXX|.XX......XX.|.XX......XX.",CARM="..XXXX..|.X....X.|XXXXXXXX|X.XXXX.X|XXXXXXXX|.X....X.",CARS=".XX.|XXXX|X..X",TREE="..XX..|.XXXX.|XXXXXX|.XXXX.|..XX..|..XX..|..XX..",
 MAN0="..XX..|..XX..|.XXXX.|X.XX.X|..XX..|.X..X.|X....X",MAN1="..XX..|..XX..|..XX..|.XXXX.|..XX..|..XX..|..XX..",MAN2="X.XX.X|X.XX.X|.XXXX.|..XX..|..XX..|.X..X.|.X..X.",SHOT="X|X|X",LAMP=".XX.|XXXX|.XX.",
 ROBA="..XXXXXXXX..|..X..XX..X..|..XXXXXXXX..|XXXXXXXXXXXX|XX.XXXXXX.XX|XX.XXXXXX.XX|...XX..XX...|..XXX..XXX..",ROBB=".XXXXX.|.X.X.X.|XXXXXXX|X.XXX.X|..X.X..|.XX.XX.",ROBC=".XX.|XXXX|XXXX|X..X")
PN=list(A); PB=[]; PO=[]
for n in PN: c=cols(A[n].split("|")); PO.append(len(PB)); PB+=[len(c)]+c
TX=["FLIGHT","RACE","CROWD","BATTLE","ADVENTURE VISION","BENCHMARK, VERSION 1","FPS","CHECK","RIGHT","WRONG"]
order="0123456789ABCDEF. "; order+="".join(sorted(set("".join(TX))-set(order)))
def gl(c): g=glyph(c); return [sum(1<<(7-y) for y in range(7) if g[y]>>(4-x)&1) for x in range(5)]
FONT=sum((gl(c) for c in order),[]); TXT=[]; TOFF=[]
for t in TX: TOFF.append(len(TXT)); TXT+=[order.index(c) for c in t]+[255]
regs=dict(a="r2",b="r3",i="r4",d="r5",j="r6",k="r7")
FN,CN,NR=12,16,30
SRC='''
def walk():
    # thing i goes on and turns round at the edges
    a=x[i]+vx[i]
    if a>=138: vx[i]=-vx[i]
    else: x[i]=a
def words(p,l):
    # text p from place l on
    j=TOFF[p]; k=l
    while 1:
        a=TXT[j]
        if a==255: break
        letter(k,a); j+=1; k+=1
def begin():
    cls(); words(sc,73); note(0)
    for l in down(12): show()
    cls(); ra=sc; j=0; step=0; ov=0; clock(); tl=0
def tail():
    # the end of every step: check number, bar, note, picture, time
    sum(x[step&7]); sum(y[step&7]); a=step>>3
    if step&3==0: note(TUNE[a])
    for i in down(a+1): dot(i<<1,1)
    show(); a=clock(); ov+=a
    while ov>=4: ov-=4; tl+=1
    if sc!=3: cls()
    step+=1
    if step!=LEFT[sc]: return 0
    total[sc]=tl
    return 1
def fly():
    for i in down(FN): x[i]=(i<<3)+4; y[i]=2+(rnd()&15); vx[i]=VX[i]; vy[i]=VX[i+1]; h[i]=0
    pos=0; d_=30
    while 1:
        for i in down(FN):
            walk(); a=y[i]+vy[i]
            if a>=26: vy[i]=-vy[i]
            else: y[i]=a
            a=h[i]
            if a!=0: h[i]=a-1; b=P_BOOM
            else: b=i&1
            spr(x[i],y[i],b)
        j+=1
        if j>=FN: j=0
        l=x[j]; m=y[j]
        for i in down(FN):
            if i!=j and h[i]==0 and x[i]-l+8<16 and y[i]-m+6<12: h[i]=5; h[j]=5; vx[i]=-vx[i]; vy[j]=-vy[j]
        pos+=1
        # two rows of hills at two speeds, and stars
        row(3,pos,0); row(4,pos<<1,0)
        for i in down(16): dot((i<<3)+i-(pos>>2)&127,STARB[i&7])
        a=SIN[step&31]+70; spr(a,30,P_SHIP); d_-=5
        if d_>=40: d_=24
        spr(a+4,d_,P_SHOT); spr(a-24,31,P_SHIP); spr(a+24,31,P_SHIP)
        if tail(): break
def race():
    for i in down(5): y[i]=(i<<3)+(i<<1)+4; vx[i]=LANE[i]; vy[i]=1+(i&1)
    bend=64; want=90; pos=0
    while 1:
        if step&31==0: want=(rnd()<<2)&127
        if bend<want: bend+=1
        else: bend-=1
        pos+=3; row(1,bend,0)
        # 26 rows of the road: edges, middle line
        for i in down(26):
            b=BC[i]; a=mulh(bend<<1,b); a=a-(b>>1)+75; mid[i]=a; b=BW[i]; k=i+13; dot(a-b,k); dot(a+b,k); dot(a+b+1,k); dot(a-b-1,k)
            if pos+ROWZ[i]&16: dot(a,k)
        for i in down(8):
            # trees come nearer on both sides
            a=(i<<5)-pos; a=ZROW[a>>3]
            if a>=3:
                b=BW[a]+5; l=mid[a]
                if i&1: l=l+b
                else: l=l-b-6
                if a>=9: spr(l,a+6,P_TREE)
                else: spr(l+1,a+10,P_LAMP)
        for j in range(5):
            a=y[j]+vy[j]
            if step&1: a-=1
            if a>=54: a=0; vx[j]=LANE[rnd()&7]
            y[j]=a; i=a>>1; l=mulh(vx[j],BW[i]<<1); a=mid[i]-BW[i]; l=l+a; x[j]=l
            k=P_CARS
            if i>=6: k=P_CARM
            if i>=14: k=P_CARB
            spr(l,i+8,k)
        spr(68,31,P_CARB)
        if tail(): break
def crowd():
    for i in down(CN): x[i]=i<<3; h[i]=0; vx[i]=1 if rnd()&1 else 255
    while 1:
        row(1,0,1); row(3,0,64); row(4,0,1)
        for i in down(CN):
            walk(); b=h[i]
            if b!=0: b-=1; h[i]=b; k=P_MAN2
            else:
                k=P_MAN0
                if x[i]&2: k=P_MAN1
                if rnd()==7: h[i]=15
            a=FLO[i]-(SIN[b]>>3); y[i]=a; spr(x[i],a,k)
        j+=1
        if j>=CN: j=0
        l=x[j]
        for i in down(CN):
            if i!=j and FLO[i]==FLO[j] and x[i]-l+4<8 and h[i]==0: h[i]=15; vx[i]=-vx[i]
        for i in down(8): a=(i<<4)+(i<<1)+4; spr(a,16,P_LAMP)
        if tail(): break
def battle():
    cell0=17; pl=128; ql=128; yaw=0; turn=0; rd=90
    while 1:
        d=yaw>>3
        if turn!=0: turn-=1; yaw=(yaw+1)&31
        elif pl==128 and ql==128 and turns(d): turn=8
        else:
            a=WAYS[d]
            if d&1: b=ql+a; ql=b
            else: b=pl+a; pl=b
            if d<2: b+=224
            if b==224: cell0+=WAY[d]
            rd-=3
            if rd<10: rd=96
        sum(pl); sum(ql)
        for i in down(NR):
            a=(yaw<<3)+FAN[i]; b=a&127
            if b>=64: b=128-b
            b=b>>1; dx=DLX[b]; dz=DLX[32-b]; j=cell0; ix=1; m=0-pl
            if a+64&128: ix=255; m=pl
            sx=mulh(dx,m); iz=16; m=0-ql
            if a&128: iz=240; m=ql
            sz=mulh(dz,m)
            ray()
            if i==NR//2: zb=d
            d=mulh(d,FLAT[i]); a=TALL[d>>3]
            if d>=48: k+=1
            wall(i,a,k)
        if zb>=rd:
            k=P_ROBC
            if rd<56: k=P_ROBB
            if rd<28: k=P_ROBA
            a=SIN[(step<<1)&31]+66; spr(a,17,k)
        if tail(): break
def turns(d):
    a=cell0+WAY[d]
    if maze(a): return 1
    return rnd()<4
def main():
    c0=0; c1=0; c2=0; c3=0
    cls(); words(4,36); words(5,66); note(0)
    for l in down(56): show()
    sc=0; begin(); fly(); sc=1; begin(); race(); sc=2; begin(); crowd(); sc=3; begin(); battle()
    cls(); note(0); words(4,0); words(6,21)
    for sc in down(4):
        words(sc,LP[sc]); a=N0[sc]; b=N1[sc]; m=total[sc]; j=0; k=0
        while 1:
            if a<m:
                if b==0: break
                b-=1
            a=a-m; asm('mov a,r6\\nadd a,#1\\nda a\\nmov r6,a\\nclr a\\naddc a,r7\\nmov r7,a')
        l=LP[sc]+7; k=k&15; letter(l,k); hexa(j,l+1); letter(l+3,j&15); letter(l+2,16)
    words(7,128); hexa(c0,135); hexa(c1,137); hexa(c2,139); hexa(c3,141)
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: words(8,145)
    else: words(9,145)
    while 1: show()
def hexa(v_,l): letter(l,v_>>4); letter(l+1,v_&15)
'''
def pre(m):
    m.array(x=CN,y=CN,vx=CN,vy=FN,h=CN,mid=26,total=4)
    m.c.extern=dict(spr=["x","y","p"],row=["r","p","v"],dot=["x","y"],letter=["l","c"],cls=[],show=[],note=["n"],clock=[],mulh=["u","v"],maze=["a"],ray=[],sum=["v"],rnd=[],wall=["i","h","p"])
    m.consts(FN=FN,CN=CN,NR=NR,E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255,**{"P_"+n:i for i,n in enumerate(PN)}); T=m.table
    T("TOFF",TOFF); T("TXT",TXT); T("VX",[1,-1,2,-2,1,-2,2,-1,1,-2,-1,2,1]); T("SIN",[40*math.sin(i*pi/16) for i in range(32)]); hh=[round(4+3*math.sin(i*pi/16)+1.4*math.sin(i*pi*3/16)) for i in range(32)]; T("HILL",[(1<<max(1,min(8,v)))-1 for v in hh])
    T("STARB",[3,14,9,20,6,12,17,4]); T("TUNE",[8,10,12,10,11,8,6,8,10,12,14,12,10,11,8,6,8,10,0]); T("LEFT",ST)
    f=lambda i:(i+.6)/26; T("BW",[round(3+60*f(i)) for i in range(28)]); bc=[round(90*(1-f(i))**2) for i in range(28)]; T("BC",bc); T("ROWZ",[round(14/(f(i)+.12))*2 for i in range(28)]); T("LANE",[40,128,200,80,160,30,210,120])
    T("ZROW",[min(25,int(26*max(0,2.1/(z/6+1.6)-.2))) for z in range(32)]); T("FLO",[8,22,32]*4 if 0 else ([8,17,32]*6)[:CN]);
    T("WAY",[1,16,255,240]); T("WAYS",[32,32,224,224]); fan=[math.atan((c-14.5)/15*.75) for c in range(NR)]; T("FAN",[round(a*128/pi) for a in fan]); T("FLAT",[min(255,round(256*math.cos(a))) for a in fan]); T("DLX",[min(255,round(16/max(1e-6,math.cos(a*pi/128)))) for a in range(0,66,2)])
    T("TALL",[min(20,max(4,round(170/(8*d+4)))) for d in range(32)]);
    T("LP",[32,45,64,77]); T("N0",[round(s*223.8) for s in ST]); T("N1",[round(s*223.8)>>8 for s in ST])
    T("PO",PO); T("PICS",PB); T("FONT",FONT); T("PAT",[0xAA,0x55,0x88,0x22,0xFF,0x11,0x92,0x00]); T("MASK",[255>>k for k in range(8)])
ASM='''
;;; mulh
mulh:	sel rb1
	mov r2,a
	mov r0,#mulh_u
	mov a,@r0
	mov r3,a
	clr a
	mov r1,#8
@1:	xch a,r2
	rrc a
	xch a,r2
	jnc @2
	add a,r3
@2:	rrc a
	djnz r1,@1
	sel rb0
	ret
;;; ray : goes from field to field up to a wall: r6 the field, r5 how far, r7 which side
ray:	mov r0,#sx
	mov r1,#sz
	mov a,@r0
	cpl a
	add a,@r1
	jc @2
	mov r7,#2
	mov a,@r1
	mov r5,a
	mov r0,#dz
	add a,@r0
	jnc @4
	mov a,#255
@4:	mov @r1,a
	mov r0,#iz
	jmp @3
@2:	mov r7,#0
	mov a,@r0
	mov r5,a
	mov r1,#dx
	add a,@r1
	jnc @5
	mov a,#255
@5:	mov @r0,a
	mov r0,#ix
@3:	mov a,r6
	add a,@r0
	mov r6,a
	call maze
	jz ray
	ret
;;; maze : is field a a wall; the maze repeats every 8 fields
maze:	mov r0,#maze_a
	mov a,@r0
	anl a,#7
	call BIT__get
	mov r1,a
	mov a,@r0
	swap a
	anl a,#7
	call MAZE__get
	cpl a
	orl a,r1
	cpl a
	ret
;;; rnd
rnd:	mov r0,#ra
	mov a,@r0
	rl a
	rl a
	anl a,#$FC
	add a,@r0
	add a,#17
	mov @r0,a
	swap a
	rl a
	anl a,#31
	ret
;;; sum
sum:	mov r0,#sum_v
	mov a,@r0
	mov r0,#c0
	call sum1
	inc r0
sum1:	add a,@r0
	mov @r0,a
	mov r1,a
	inc r0
	mov a,@r0
	rl a
	xrl a,r1
	mov @r0,a
	ret
;;; at : column A: r0 the place in its bank, the bank switched on. Registers of the second set
at:	add a,#106
	jc off
	add a,#150
	mov r1,#$FD
at1:	add a,#206
	jnc at2
	inc r1
	jmp at1
at2:	add a,#50
	mov r0,a
	rl a
	rl a
	add a,r0
	mov r0,a
	mov a,r1
	outl p1,a
	mov r1,#bank
	mov @r1,a
	ret
off:	mov a,psw	; outside of the picture: back to the caller of the caller
	dec a
	mov psw,a
fin:	mov a,#$FC
	outl p1,a
	sel rb0
	ret
;; spr : picture p, 8 rows of points, at x y
spr:	sel rb1
	mov r0,#spr_p
	mov a,@r0
	call PO__get
	mov r6,a
	call PICS__get
	mov r5,a
	mov r0,#spr_y
	mov a,@r0
	anl a,#7
	mov r3,a
	call MASK__get
	mov r4,a
	mov a,@r0
	rr a
	rr a
	rr a
	anl a,#31
	mov r2,a
	mov r0,#spr_x
	mov a,@r0
	call at
	mov a,r0
	add a,r2
	mov r0,a
@1:	inc r6
	mov a,r6
	call PICS__get
	inc r3
	jmp @3
@2:	rr a
@3:	djnz r3,@2
	mov r2,a
	anl a,r4
	cpl a
	mov r3,a
	movx a,@r0
	anl a,r3
	movx @r0,a
	mov a,r4
	cpl a
	anl a,r2
	jz @4
	cpl a
	mov r3,a
	inc r0
	movx a,@r0
	anl a,r3
	movx @r0,a
	dec r0
@4:	mov r1,#spr_y
	mov a,@r1
	anl a,#7
	mov r3,a
	mov a,r0
	add a,#5
	mov r0,a
	add a,#6
	jnc @5
	mov r0,a
	mov r1,#bank
	inc @r1
	mov a,@r1
	jz fin
	outl p1,a
@5:	djnz r5,@1
	jmp fin
;; row : bytes r of all columns: v, or if that is 0 the hills from phase p on
row:	sel rb1
	mov r1,#row_p
	mov a,@r1
	mov r4,a
	inc r1
	mov a,@r1
	mov r5,a
	mov r3,#$FD
@1:	mov a,r3
	outl p1,a
	mov r1,#row_r
	mov a,@r1
	mov r0,a
@2:	mov a,r5
	jnz @3
	inc r4
	mov a,r4
	anl a,#31
	call HILL__get
@3:	cpl a
	mov r2,a
	movx a,@r0
	anl a,r2
	movx @r0,a
	mov a,r0
	add a,#5
	mov r0,a
	add a,#6
	jnc @2
	inc r3
	mov a,r3
	jnz @1
	jmp fin
;; dot
dot:	sel rb1
	mov r0,#dot_x
	mov a,@r0
	call at
	mov r1,#dot_y
	mov a,@r1
	rr a
	rr a
	rr a
	anl a,#31
	add a,r0
	mov r0,a
	mov a,@r1
	anl a,#7
	call BIT__get
	mov r3,a
	movx a,@r0
	anl a,r3
	movx @r0,a
	jmp fin
;; wall : ray i, h: half the height, p: pattern; five columns, all their 40 rows
wall:	sel rb1
	rl a
	mov r1,a
	call PAT__get
	mov r2,a
	mov a,r1
	inc a
	call PAT__get
	mov r3,a
	mov r1,#wall_i
	mov a,@r1
	rl a
	rl a
	add a,@r1
	call at
	mov r1,#wall_h
	mov a,@r1
	mov r6,a
	call UP__get
	call wallb
	mov a,r6
	add a,#8
	call UP__get
	call wallb
	mov a,#255
	call wallb
	mov a,r6
	add a,#8
	call DOWN__get
	call wallb
	mov a,r6
	call DOWN__get
	call wallb
	jmp fin
wallb:	mov r5,a
	mov r1,#2
@1:	mov a,r5
	anl a,r2
	cpl a
	movx @r0,a
	mov a,r0
	add a,#5
	mov r0,a
	mov a,r5
	anl a,r3
	cpl a
	movx @r0,a
	mov a,r0
	add a,#5
	mov r0,a
	djnz r1,@1
	mov a,r5
	anl a,r2
	cpl a
	movx @r0,a
	mov a,r0
	add a,#237
	mov r0,a
	ret
;; letter : c at place l: 32 times the line and the column, 24 letters a line
letter:	sel rb1
	mov r1,#letter_l
	mov a,@r1
	rr a
	rr a
	rr a
	anl a,#3
	add a,#$FD
	outl p1,a
	mov a,@r1
	swap a
	rr a
	anl a,#7
	mov r0,a
	mov a,@r1
	anl a,#7
	mov r2,a
	inc r2
	mov a,r0
	jmp @4
@1:	add a,#30
@4:	djnz r2,@1
	mov r0,a
	mov r1,#letter_c
	mov a,@r1
	mov r3,a
	rl a
	rl a
	add a,r3
	mov r3,a
	mov r4,#5
@2:	mov a,r3
	call FONT__get
	cpl a
	movx @r0,a
	inc r3
	mov a,r0
	add a,#5
	mov r0,a
	djnz r4,@2
	jmp fin
;;; cls
cls:	mov r1,#$FD
@1:	mov a,r1
	outl p1,a
	mov r0,#0
	mov a,#$FF
@2:	movx @r0,a
	djnz r0,@2
	inc r1
	mov a,r1
	jnz @1
	mov a,#$FC
	outl p1,a
	ret
;;; clock : how often the timer went round since the last time
clock:	sel rb1
	mov a,r7
	mov r7,#0
	sel rb0
	ret
;;; note : tells the sound processor to start again with note n
note:	mov a,#$C0
	outl p2,a
	mov r0,#zero
	clr a
	movx @r0,a
	movx a,@r0
	mov r1,#40
@1:	djnz r1,@1
	inc a
	orl a,#1
	movx @r0,a
	movx a,@r0
	mov r0,#note_n
	mov a,@r0
	swap a
	anl a,#$F0
	outl p2,a
	mov r0,#2
@2:	mov r1,#0
@3:	djnz r1,@3
	djnz r0,@2
	clr a
	outl p2,a
	ret
;;; show : waits for the mirror and lights the 150 columns, 44 cycles each
show:	jt1 show
	mov r1,#$FD
@1:	mov a,r1
	outl p1,a
	mov r0,#0
	sel rb1
	mov r0,#0
	mov r2,#50
@2:	mov a,#$B0
	outl p2,a
	movx a,@r0
	inc r0
	mov a,#$80
	outl p2,a
	movx a,@r0
	inc r0
	mov a,#$60
	outl p2,a
	movx a,@r0
	inc r0
	mov a,#$40
	outl p2,a
	movx a,@r0
	inc r0
	mov a,#$20
	outl p2,a
	movx a,@r0
	inc r0
	nop
	nop
	nop
	nop
	nop
	nop
	nop
	djnz r2,@2
	sel rb0
	inc r1
	mov a,r1
	jnz @1
	mov a,#$30
	outl p2,a
	mov r1,#12
@3:	djnz r1,@3
	mov a,#$FF	; the latches are cleared, the next picture begins with them
	outl p1,a
	mov r0,a
	mov r1,#$A0
@5:	mov a,r1
	outl p2,a
	movx a,@r0
	mov a,r1
	add a,#$E0
	mov r1,a
	jnz @5
	outl p2,a
	mov a,#$FC
	outl p1,a
@4:	jnt1 @4
	ret
'''
def extra(m):
    cl=lambda v:max(0,min(8,v)); m.table("UP",[(1<<cl(h-12))-1 for h in range(29)]); m.table("DOWN",[255&~(255>>cl(h-12)) for h in range(29)])
    m.table("BIT",[255^(128>>k) for k in range(8)]); m.table("MAZE",[int(v.replace("X","1").replace(".","0"),2) for v in "XXXXXXXX,X.....X.,X.XXX.X.,X.X...X.,X.X.XXX.,X.......,XXX.X.XX,....X...".split(",")])
fix=["mulh_u","mulh_v","maze_a","spr_x","spr_y","spr_p","bank","col_x","col_r","col_v","dot_x","dot_y","wall_i","wall_h","wall_p","letter_l","letter_c","note_n"]
SH=dict(spr_x="ar0",spr_y="ar1",spr_p="ar2",dot_x="ar0",dot_y="ar1",wall_i="ar0",wall_h="ar1",wall_p="ar2",letter_l="ar0",letter_c="ar1",row_r="ar0",row_p="ar1",row_v="ar2",note_n="ar0",maze_a="ar0",sum_v="ar0",mulh_u="ar0",mulh_v="ar1")
ins=["ar0","ar1","ar2","bank","c0","c1","c2","c3","ra","sx","sz","dx","dz","ix","iz"]
def compile(w):
    m=Mini(i8048.Cpu(w)); pre(m); extra(m); m.names|=set(regs)|{"bank","zero","ra","c0","c1","c2","c3"}; m.code(SRC); return m
m=compile(dict(regs)); one=[n for n,l in m.vars if l==1 and n not in regs and n not in SH and n not in ins]
ins+=sorted(one,key=lambda n:(-m.c.use.get(n,0),n))[:32-len(ins)]
w=dict(regs); w.update({n:"i" for n in ins}); w.update({n:"i" for n in SH}); m=compile(w)
for n,p in m.c.extern.items():
    if p: assert f'\n{n}:' in ASM,n; ASM=ASM.replace(f'\n{n}:',f'\n{n}:\tmov r0,#{n}_{p[-1]}\n\tmov @r0,a\n')
D="".join(f"{n} = {32+i}\n" for i,n in enumerate(ins))+"".join(f"{a} = {32+ins.index(b)}\n" for a,b in SH.items()); ex=0
for n,l in m.vars:
    if n in w: continue
    D+=f"{n} = {ex}\n"; ex+=l
D+=f"zero = {ex}\n"; print("outside memory",ex,"of 256; inside",len(ins))
bl=[b for b in (";;; "+i8048.tidy(m.text()).split(";;; ",1)[1]+ASM).split(";;; ") if b.strip()]; bl=[b.split("\n",1)[1] for b in bl]
# every table lies in one page with the little routine that reads it
def tabs(n): v=m.tab[n]; return f"\troom {len(v)+5}\n{n}__get:\tadd a,#lo({n})\n\tmovp a,@a\n\tret\n{n}:\tdb {','.join(str(q) for q in v)}\n"
head="\torg 0\n\tjmp begin0\n\torg 7\n\tsel rb1\n\tinc r7\n\tretr\nbegin0:\tmov a,#$FC\n\toutl p1,a\n\tclr a\n\tmov r0,#63\nclr2:\tmov @r0,a\n\tdjnz r0,clr2\n\tmov t,a\n\tstrt t\n\ten tcnti\n"
LS="ldi4X:\tadd a,r4\n\tmov r0,a\n\tmovx a,@r0\n\tret\nsti4X:\tmov r1,a\n\tmov a,r4\n\tadd a,r0\n\tmov r0,a\n\tmov a,r1\n\tmovx @r0,a\n\tret\n"
allb=bl+[tabs(n) for n in m.tab]
import place; low,high=place.place(allb,i8048.enc,D)
hx=lambda t:t.replace("ldi4","ldi4h").replace("sti4","sti4h")
def text(low,high): return D+head+"".join(["\tcall main\n"]+[LS.replace("X","")]+low)+"\tdb 0\nlowend:\n\torg $800\n"+LS.replace("X","h")+hx("".join(high))+"\tdb 0\nhighend:\n"
best=None
for low,high in place.orders(low,high):
    try: o,S=assemble(text(low,high),i8048.enc)
    except SystemExit as e:
        if "twice" in str(e): print("low half too long"); continue
        raise
    k=max(S["lowend"],S["highend"]-0x800)
    if best is None or k<best[0]: best=(k,o,S,low,high)
    if k<=0x800: break
k,o,S,low,high=best
print("lower half",S["lowend"],"of 2048, upper",S["highend"]-0x800,"of 2048")
open("/tmp/av.asm","w").write(text(low,high)); open("/tmp/av.sym","w").write("\n".join(f"{v:x} {k}" for k,v in sorted(S.items(),key=lambda t:t[1]) if v>=64 and "__" not in k))
open(sys.argv[1],"wb").write(bytes(o.get(a,255)&255 for a in range(0x1000)))
if S["highend"]>0x1000: raise SystemExit("too long")
