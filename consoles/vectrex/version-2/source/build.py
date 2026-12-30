# build.py OUT.vec [EXPECT] : the whole game. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, m6809.py) are here
import sys,math
import m6809
from mini import Mini
from asm import assemble,image
from common import *
from logic import LOGIC
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
m6809.DP[0]=0xD0                       # the BIOS wants it there
m=Mini(m6809.Cpu())
N=20; FN=18; CN=20; NC=10; NR=5; NCOL=40
SL=350                                 # pictures of a scene: 10.5 s with 33.3 a second (45000 cycles each)
STEPS=[333,333,333,166]; TK=[1,1,1,2]
m.consts(N=N,FN=FN,CN=CN,NC=NC,NR=NR,NCOL=NCOL,XL=8,XH=232,XR=127,YH=100,YR=63,HX=16,HY=10,LANE0=0,FL=4,CWID=240,SLOW=0,MEET=12,STEP=14,RA=32)
m.array(x=N,y=N,vx=N,vy=N,h=N,ph=NR+1,pl=NR+1,qh=NR+1,ql=NR+1,way=NR+1,rh=NCOL+1,rk=NCOL+1,mid=12,buf=24,fl=NR+1,nh=NCOL+1,nk=NCOL+1,late=4)
m.table("SIN",[63*math.sin(a*math.pi/16) for a in range(40)]); m.table("maze",MAZE); m.table("LANE",[-26,0,26,-26])
m.table("ZLINE",[0]+[min(255,round(3800/(k+3)-28)) for k in range(110)])      # how far the land is that many lines below the horizon
RY=[0,5,11,19,29,41,55,72,90]; m.table("RY",RY); m.table("RY2",[0]+[2*(RY[i-1]-RY[i]) for i in range(1,9)])                                # the road: lines below the horizon
W=[round(3+v*.95) for v in RY]; m.table("RW",W)
def yz(z): return max(0,min(100,round(3800/(z+28)-3-10)))
m.table("CY",[yz(z) for z in range(256)]); m.table("CS",[max(3,round((yz(z)+4)*.34)) for z in range(256)]); m.table("CW",[round((3+yz(z)*.95)/64*128) for z in range(256)])
m.table("KY",[max(k for k in range(9) if RY[k]<=yz(z)) for z in range(256)])
PH=[min(100,max(4,round(100*7/(d+3)))) for d in range(64)]; m.table("PH",PH); m.table("PHQ",[min(100,max(4,round(100*7/(d/4+3)))) for d in range(256)])
f=[round(1500000/16/hz(n)) for n in TUNE]; m.table("TL",[v&255 for v in f]); m.table("TH",[v>>8 for v in f]); f=[round(1500000/16/hz(n)*2) for n in BASS]; m.table("BL",[v&255 for v in f]); m.table("BH",[v>>8 for v in f])
m.names.update(["yaw"]); m.vars.insert(0,("yaw",1)); m.table("GRID",[-120,-70,-30,0,30,70,120]); m.table("GRID0",[-30,-17,-7,0,7,17,30])
# ---- shapes: mode (0 go, 2 draw, 1 end), up, right, 127 at most
def shape(*strokes):
    o=[];cx=cy=0
    for st in strokes:
        for k,(px,py) in enumerate(st):
            dx,dy=px-cx,py-cy; n=max(1,math.ceil(max(abs(dx),abs(dy))/127))
            for i in range(n): o+=[2 if k else 0,round(dy*(i+1)/n)-round(dy*i/n),round(dx*(i+1)/n)-round(dx*i/n)]
            cx,cy=px,py
    return o
# a shape as program text, a line in about 45 cycles more than its length in time. t: the time of its lines, None: only known in the game
def lines(v,t):
    o=""
    for k in range(0,len(v),3):
        m,y,x=v[k:k+3]
        o+=f"\tldd #{(y&255)<<8|x&255}\n\tsta $D001\n\tclr $D000\n\tlda #{255 if m else 0}\n\tnop\n\tinc $D000\n\tstb $D001\n\tsta $D00A\n\tclr $D005\n"
        if t is None: o+="\tldb #$40\n@W:\tbitb $D00D\n\tbeq @W\n".replace("@W","@w%d"%k)
        else:
            w=t-5
            o+="\tleax ,x\n"*(w//4)+"\tnop\n"*((w%4+1)//2)
        o+="\tclr $D00A\n"
    return o+"\trts\n"
FIX=dict(ufo=16,hit=16,ship=20)
SH={}
SH["ufo"]=shape([(-90,0),(-40,25),(40,25),(90,0),(40,-25),(-40,-25),(-90,0),(90,0)],[(35,25),(20,60),(-20,60),(-35,25)])
SH["hit"]=shape([(-90,0),(90,0)],[(0,80),(0,-80)],[(-60,60),(60,-60)],[(-60,-60),(60,60)])
SH["ship"]=shape([(0,100),(-20,20),(-100,-30),(-20,-20),(0,-50),(20,-20),(100,-30),(20,20),(0,100)])
SH["car"]=shape([(-100,0),(-100,60),(-60,70),(-40,120),(40,120),(60,70),(100,60),(100,0),(-100,0)],[(-60,70),(60,70)],[(-80,40),(-50,40)],[(80,40),(50,40)])
SH["tree"]=shape([(0,0),(0,90),(-70,110),(-50,200),(0,240),(50,200),(70,110),(0,90)])
for k,(a,b,c,d) in enumerate(((-45,40,40,-35),(-10,25,20,0),(5,5,-5,10),(-25,-5,5,30))):
    for r in (1,-1):
        SH[f"man{k*2+(r<0)}"]=shape([(a*r,0),(0,70),(b*r,0)],[(0,70),(0,130),(c*r,80)],[(0,130),(d*r,85)],[(0,130),(-20,150),(0,175),(20,150),(0,130)])
SH["rob"]=shape([(-60,-100),(-60,-20),(-100,0),(-100,60),(100,60),(100,0),(60,-20),(60,-100),(20,-100),(20,-40),(-20,-40),(-20,-100),(-60,-100)],[(-40,60),(-40,110),(40,110),(40,60)])
NAMES=list(SH); m.consts(**{"S_"+n.upper():i for i,n in enumerate(NAMES)})
TX=["FLIGHT","RACE","CROWD","BATTLE","FOUR SCENES OF 10 SECONDS","IT PLAYS BY ITSELF","TAKE THE TIME WITH A WATCH","FROM FLIGHT TO THE RESULTS","SPEED = 4200 / SECONDS","VECTREX BENCHMARK 2","SAME RUN CHECK","AS IT SHOULD BE","NOT AS IT SHOULD BE","FLIGHT  33 FPS","RACE    33 FPS","CROWD   33 FPS","BATTLE  16.6 FPS"]
m.consts(T_FPS=13)
m.consts(T_FOUR=4,T_NAME=9,T_CHECK=10,T_RIGHT=11,T_WRONG=12,E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255)
m.c.extern=dict(shape=["y","x","s","n"],line=["y","x","u","r"],text=["y","x","n"],show=["y","x"],psg=["r","v"],wait=[],rays=["n","k"],take=[],poly=["s"],reset=[],bright=["b"],rel=["u","r"],skip=["u","r"],scale=["t"],mul=["u","v"],move=["y","x"])
for k,v in m.c.extern.items(): m.var(*[f"{k}_{a}" for a in v])
m.code(LOGIC)
m.code('''
def frame():
    # the end of a picture, the start of the next one, and the sound
    wait(); tick+=1
    if tick==0: tock+=1
    if play!=0:
        if tick&7==0:
            i=(tick>>3)&31; psg(0,TL[i]); psg(1,TH[i]); psg(8,11); 
            if i&1==0: i=i>>2; psg(2,BL[i]); psg(3,BH[i]); psg(9,12)
        elif tick&7==5: psg(8,8); psg(9,9)
def hud():
    bright(80); text(118,136,scn); move(122,216); rel(0,100); move(114,216); rel(0,bar)
def ground():
    for i in down(7): line(236,GRID0[i],148,GRID[i]-GRID0[i])
    a=(-pos)&15
    for i in range(6):
        b=CY[(i<<5)+(a<<1)]; line(236-b,136,0,120); rel(0,120)
def fly_draw():
    bright(60); ground(); bright(95)
    for i in down(FN):
        if h[i]!=0: shape(y[i],x[i]-128,16,S_HIT)
        else: shape(y[i],x[i]-128,16,S_UFO)
    a=asr(SIN[(step>>3)&31]); 
    for i in down(3): shape(196+((i&1)<<3),a-50+(i<<5)+(i<<4),20,S_SHIP)
def race_draw():
    bright(60); line(20,136,0,120); rel(0,120)
    d=asr(bend-128,2); a=0; e=0
    for i in down(9): mid[i]=a; a=a+e; e=e+asr(d,1)-asr(d,3)
    bright(90)
    for j in range(3):
        for i in range(9):
            if j==0: a=mid[i]-RW[i]
            elif j==1: a=mid[i]
            else: a=mid[i]+RW[i]
            if i==0: move(20,a); scale(63)
            elif j!=1 or (i+(pos>>4))&1: rel(RY2[i],(a-b)<<1)
            else: skip(RY2[i],(a-b)<<1)
            b=a
    for i in down(NC):
        c=CY[y[i]]; k=KY[y[i]]
        a=mul(x[i]-128,CW[y[i]]); shape(20-c,mid[k]+a,CS[y[i]],S_CAR)
    for i in range(9):
        d=(i<<5)-(i<<2)-pos; c=CY[d]; k=KY[d]
        a=CW[d]
        if i&1: a=-a
        if CS[d]<28: shape(20-c,mid[k]+a,CS[d],S_TREE)
def crowd_draw():
    bright(70)
    for i in down(4): line(FY[i]-3,136,0,120); rel(0,120)
    bright(95)
    for i in down(CN):
        a=FY[i&3]
        if h[i]!=0: a=a+HOP[h[i]]
        b=((vy[i]>>2)&3)<<1
        if neg(vx[i]): b+=1
        shape(a,x[i]-120,26,S_MAN0+b)
def battle_draw():
    bright(80); poly(0); poly(1); bright(95)
    for g in range(1,NR+1):
        if fl[g-1]!=0: shape(0,rx2[g-1],fl[g-1],S_ROB)
def view():
    # the new view: the walls, and the robots that can be seen
    take()
    for g in range(1,NR+1):
        fl[g-1]=0; a=seen(g)
        if a<54 and dp<62:
            if right: b=128+a+a
            else: b=128-a-a
            k=0; d=b-11
            while d>=48: d=d-48; k+=8
            while d>=6: d=d-6; k+=1
            if dp<=rk[k]&127 and k<NCOL: rx2[g-1]=b-128; a=PH[dp]; fl[g-1]=(a>>1)+(a>>2)
def scene(k):
    scn=4; bar=0; tick=0; tock=0; step=0; pic=0; stq=0
    if k==0: fly_start()
    elif k==1: race_start()
    elif k==2: crowd_start()
    else: battle_start(); rays(0,20); rays(20,20); view()
    frame(); scn=k; late[k]=0; tick=0
    while 1:
        frame(); hud(); stq+=1
        if stq>=3 and bar<100: stq=0; bar+=1
        if tick>=17 or tock!=0:
            # after half a second it moves
            if done==0:
                if k==3: pic+=1; logic3()
                else: logic()
        if k==0: fly_draw()
        elif k==1: race_draw()
        elif k==2: crowd_draw()
        else: battle_draw()
        if tock==1 and tick==93: break
    done=0
def adv():
    step+=1
    if step==0: steph+=1
    i=step&7
    if scn==1 and i>=NC: i=0
    if scn==3: i=step&3; sum(ql[i]); sum(pl[i]); sum(rh[step&15])
    else: sum(x[i]); sum(y[i]); sum(vx[i])
    if step==END[scn] and steph==ENDH[scn]: done=1; steph=0
def logic():
    if scn==0: fly_step()
    elif scn==1: race_step()
    else: crowd_step()
    adv()
def logic3():
    if pic==1: battle_step(); adv(); rays(0,RA)
    else: pic=0; rays(RA,NCOL-RA); view()
def digit(a,p):
    if a<10: buf[p]=a+48
    else: buf[p]=a+55
def title():
    scn=4; slow(0); tick=0; tock=0; play=1
    while tick!=200:
        frame(); bright(90); text(100,150,T_NAME)
        for i in range(5): text(50-(i<<4)-(i<<2),136,T_FOUR+i)
    slow(1)
def slow(a):
    # a new picture every 45000 cycles (1) or every 30000 (0)
    if a: asm("""ldd #$C8AF
std $C83D""")
    else: asm("""ldd #$3075
std $C83D""")
def result():
    slow(0); play=0; scn=4; psg(8,0); psg(9,0)
    digit(c0>>4,0); digit(c0&15,1); digit(c1>>4,2); digit(c1&15,3); digit(c2>>4,4); digit(c2&15,5); digit(c3>>4,6); digit(c3&15,7); buf[8]=128
    while 1:
        frame(); bright(90); text(110,150,T_NAME);
        for i in range(4):
            if late[i]==0: text(62-(i<<4),150,T_FPS+i)
            else: text(62-(i<<4),150,i)
        text(-60,136,T_CHECK); asm("""ldx #buf
stx strp"""); show(-60,40)
        if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(-78,136,T_RIGHT)
        else: text(-78,136,T_WRONG)
def main():
    c0=0; c1=0; c2=0; c3=0; psg(7,60); psg(6,0); done=0; steph=0; title()
    for q2 in range(4): scene(q2)
    result()
''')
m.array(rx2=NR+1)
m.table("FY",[70,22,-26,-74+0]); m.table("HOP",[0,2,4,6,8,10,11,12,12,12,11,10,8,6,4,2]); m.table("END",[s&255 for s in STEPS]); m.table("ENDH",[s>>8 for s in STEPS]);
dirs=[32*(math.cos(a*math.pi/16)-math.sin(a*math.pi/16)*(k-(NCOL-1)/2)/((NCOL-1)/2)*.85) for a in range(32) for k in range(NCOL)]
dirs=[v for d in dirs for v in (1 if d>=0 else 255,min(255,round(1024/max(1,abs(d)))))]      # the sign, and the way along the ray from one field to the next, a field is 32
ASM='''
	org 0
	db 'g',' ','G','C','E',' ','1','9','8','3',$80
	dw silence
	db $F8,$50,$20,-$56
	db %s,$80,0
	lds #$CBEA
	lda #$D0
	tfr a,dp
	ldx #$C880
@1:	clr ,x+
	cmpx #varend
	blo @1
	ldd #$C8AF
	std $C83D		; a new picture every 45000 cycles
	jmp main
silence: dw noadsr,noadsr
	db 0,$80
noadsr:	ds 0
	db 0,0,0,0,0,0,0,0
wait:	lda $D00D		; has the time for a picture run out already?
	bita #$20
	beq @1
	lda scn
	cmpa #4
	bhs @1
	ldx #late
	inc a,x
@1:	.TIME	jsr $F192
	lda #$7F
	sta $D004
	rts
bright:	lda bright_b
	jmp $F2AB
psg:	lda psg_r
	ldb psg_v
	jmp $F256
move:	jsr $F354
	lda #$7F
	sta $D004
	lda move_y
	sta $D001
	lda #$CE
	sta $D00C
	clr $D000
	ldb move_x
	inc $D000
	stb $D001
	clr $D005
	ldb #$40
@1:	bitb $D00D
	beq @1
	rts
line:	jsr $F354
	lda #$7F
	sta $D004
	lda line_y
	sta $D001
	lda #$CE
	sta $D00C
	clr $D000
	ldb line_x
	inc $D000
	stb $D001
	clr $D005
	lda line_u
	sta rel_u
	lda line_r
	sta rel_r
	ldb #$40
@1:	bitb $D00D
	beq @1
rel:	lda rel_u
	sta $D001
	clr $D000
	ldb rel_r
	lda #$FF
	inc $D000
	stb $D001
	sta $D00A
	clr $D005
	ldb #$40
@2:	bitb $D00D
	beq @2
	clr $D00A
	rts
skip:	lda skip_u
	sta $D001
	clr $D000
	ldb skip_r
	nop
	inc $D000
	stb $D001
	clr $D005
	ldb #$40
@3:	bitb $D00D
	beq @3
	rts
scale:	lda scale_t
	sta $D004
	rts
shape:	jsr $F354
	lda #$7F
	sta $D004
	lda shape_y
	sta $D001
	lda #$CE
	sta $D00C
	clr $D000
	ldb shape_x
	inc $D000
	stb $D001
	clr $D005
	ldb shape_n
	ldx #shapes
	abx
	abx
	ldx ,x
	lda shape_s
	ldb #$40
@1:	bitb $D00D
	beq @1
	sta $D004
	jmp ,x
text:	ldb text_n
	ldx #texts
	abx
	abx
	ldu ,x
	lda text_y
	ldb text_x
	bra say
show:	ldu strp
	lda show_y
	ldb show_x
say:	pshs a,b
	jsr $F354
	ldd #$F838
	std $C82A
	lda #$7F
	sta $D004
	puls a,b
	jmp $F37A
; u times v by 128, both with a sign
mul:	lda mul_u
	bpl @1
	nega
@1:	ldb mul_v
	bpl @2
	negb
@2:	mul
	aslb
	rola
	ldb mul_u
	eorb mul_v
	bpl @3
	nega
@3:	rts
; rays_k rays from column rays_n on. A ray goes from field to field: sx, sy are its lengths to the next upright and the next level border
rays:	lda yaw
	ldb #NCOL
	mul
	addb rays_n
	adca #0
	aslb
	rola
	addd #dirs
	std yp
	lda yaw
	suba #8
	anda #31
	ldb #NCOL
	mul
	addb rays_n
	adca #0
	aslb
	rola
	addd #dirs
	tfr d,u
	ldy yp
	lda #$C8
	tfr a,dp
	setdp $C8
	lda qh
	asla
	asla
	asla
	asla
	ora ph
	ldx #mazem
	leax a,x
	stx cellp
	lda ql
	sta fy
	coma
	sta fyr
	lda pl
	sta fx
	coma
	sta fxr
	ldb rays_n
	stb col
	addb rays_k
	stb cole
@1:	ldx cellp
	ldd ,y++
	stb ddx
	tsta
	bmi @2
	lda fxr
	mul
	sta sx
	ldd ,u++
	stb ddy
	tsta
	bmi @3
	lda fyr
	mul
	tfr a,b
	raywalk pp,1,16
@3:	lda fy
	mul
	tfr a,b
	raywalk pm,1,-16
@2:	lda fx
	mul
	sta sx
	ldd ,u++
	stb ddy
	tsta
	bmi @5
	lda fyr
	mul
	tfr a,b
	raywalk mp,-1,16
@5:	lda fy
	mul
	tfr a,b
	raywalk mm,-1,-16
@hy:	lda #128
	sta cell
	bra @h
@hx:	clr cell
	ldb sx
@h:	stb dep
	ldx #PHQ
	abx
	lda ,x
	ldb col
	ldx #nh
	abx
	sta ,x
	lda dep
	lsra
	lsra
	ora cell
	sta nk-nh,x
	incb
	stb col
	cmpb cole
	lbne @1
	lda #$D0
	tfr a,dp
	setdp $D0
	rts
take:	ldx #nh
	ldy #rh
	ldb #NCOL
@1:	lda nk-nh,x
	sta rk-rh,y
	lda ,x+
	sta ,y+
	decb
	bne @1
	rts
; the edge of the walls above (0) or below (1), with the upright lines at the corners
poly:	ldb #-115
	stb move_x
	lda rh
	tst poly_s
	beq @1
	nega
@1:	sta move_y
	jsr move
	ldx #rh
	lda #NCOL-1
	sta col
@2:	lda 1,x
	suba ,x
	tst poly_s
	beq @3
	nega
@3:	tfr a,b
	tstb
	bpl @4
	negb
@4:	cmpb #31		; the shorter the line, the less time it gets
	bhi @5
	asla
	asla
	ldb #31
	stb $D004
	ldb #24
	bra @7
@5:	cmpb #63
	bhi @6
	asla
	ldb #63
	stb $D004
	ldb #12
	bra @7
@6:	ldb #127
	stb $D004
	ldb #6
@7:	sta $D001
	clr $D000
	lda #$FF
	nop
	inc $D000
	stb $D001
	sta $D00A
	clr $D005
	ldb #$40
	lda rk-rh,x
	leax 1,x
	eora rk-rh,x
@8:	bitb $D00D
	beq @8
	clr $D00A
	tsta		; another side: an edge
	bpl @9
	lda poly_s
	bne @9
	ldb #127
	stb $D004
	lda ,x
	nega
	sta rel_u
	clr rel_r
	jsr rel
	jsr rel
	lda ,x
	sta skip_u
	clr skip_r
	jsr skip
	jsr skip		; back up: both halves were drawn downwards
@9:	dec col
	bne @2
	rts
'''%",".join(f"'{c}'" for c in "VECTREX BENCHMARK")
def raywalk(m):
    n,a,b=m.group(1).split(",")
    return f"""@{n}l:	cmpb sx
	blo @{n}y
	leax {a},x
	lda ,x
	bne @{n}h
	lda sx
	adda ddx
	bcc @{n}n
	lda #255
@{n}n:	sta sx
	bra @{n}l
@{n}y:	leax {b},x
	lda ,x
	lbne @hy
	addb ddy
	bcc @{n}l
	ldb #255
	bra @{n}l
@{n}h:	lbra @hx
"""
import re
ASM=re.sub(r"\traywalk (.*)\n",raywalk,ASM)
for v,l in (("strp",2),("yp",2),("cellp",2),("sx",1),("ddx",1),("ddy",1),("fx",1),("fxr",1),("fy",1),("fyr",1),("dep",1),("cell",1),("col",1),("cole",1)): m.names.add(v); m.vars.insert(0,(v,l))
def db(v): return "".join("\tdb "+",".join(str(int(x)&255) for x in v[i:i+24])+"\n" for i in range(0,len(v),24))
t=f"NCOL = {NCOL}\n"+ASM+m.text()+"".join(f"{n}:\n{db(v)}" for n,v in m.tab.items())+"dirs:\n"+db(dirs)+db(MAZE[128:])+"mazem:\n"+db(MAZE[:128])
t+="shapes:\tdw "+",".join("sh_"+n for n in NAMES)+"\n"+"".join(f"sh_{n}:\n"+lines(v,26 if n[:3]=="man" else FIX.get(n)) for n,v in SH.items())
t+="texts:\tdw "+",".join(f"tx{i}" for i in range(len(TX)))+"\n"+"".join(f"tx{i}:\n{db([ord(c) for c in s]+[128])}" for i,s in enumerate(TX))+"romend:\n"
t+="\torg $C880\n"+"".join(f"{n}:\tds {l}\n" for n,l in m.vars)+"varend:\n"
TIMING='TIME' in sys.argv
t=t.replace('\t.TIME','''\tlda scn
	ldx #used
	ldb $D009
	cmpb a,x
	bhs @5
	stb a,x
@5:''' if TIMING else '')
if TIMING: t=t.replace('\tjmp main','\tldd #$FFFF\n\tstd used\n\tstd used+2\n\tstd used+4\n\tjmp main').replace('varend:','used:\tds 6\nvarend:')
o,S=assemble(t,m6809.enc); print("cartridge",S["romend"],"memory",S["varend"]-0xC880,"of 874"); assert S["varend"]<0xCBB0
open(sys.argv[1],"wb").write(image(o,0,16384 if S["romend"]<=16384 else 32768))
if len(sys.argv)>3: open(sys.argv[3],"w").write(t)
