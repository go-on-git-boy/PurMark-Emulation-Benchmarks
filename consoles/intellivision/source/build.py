# build.py OUT.int [EXPECT] : the whole game. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, cp1610.py) are here
import sys,math
import cp1610
from mini import Mini
from asm import assemble
from common import *
from logic import LOGIC
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
m=Mini(cp1610.Cpu())
N=8; FN=5; CN=8; NC=5; NR=3; NCOL=20
STEPS=[200,120,200,63]; TK=[3,5,3,10]
m.consts(N=N,FN=FN,CN=CN,NC=NC,NR=NR,NCOL=NCOL,XL=8,XH=152,XR=127,YH=48,YR=31,HX=10,HY=8,FL=4,CWID=168,SLOW=0,MEET=8,STEP=48,E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255)
m.array(x=N,y=N,vx=N,vy=N,h=N,mid=12,late=4,low=4,sq=80,arg=6)
m.alias(ph=("x",4),pl=("x+4",4),qh=("y",4),ql=("y+4",4),way=("vx",4),gb=("sq",40),rh=("sq",20),rk=("sq+20",20),wk=("sq+40",20))
m.table("SIN",[63*math.sin(a*math.pi/16) for a in range(40)]); m.table("maze",MAZE); m.table("LANE",[-26,0,26,-26])
m.table("LANDZ",[round(1500/(k+5)) for k in range(40)])
ZR=[min(255,round(900/(k+3)-55)) for k in range(12)]; m.table("ZR",ZR); W=[round(1+k*1.3) for k in range(12)]; m.table("RW",W)
def yz(z): return max(0,min(47,round((900/(z+55)-3)*4)))
m.table("CY",[yz(z) for z in range(256)]); m.table("CW",[min(127,round((4+yz(z)*1.3)*128/64)) for z in range(256)])
PH=[min(40,max(1,round(40*7/(d+3)))) for d in range(64)]; m.table("PH",PH)
def psgn(f): return round(3579545/32/f)
f=[psgn(hz(n)) for n in TUNE]; m.table("TL",[v&255 for v in f]); m.table("TH",[v>>8 for v in f]); f=[psgn(hz(n)/2) for n in BASS]; m.table("BL",[v&255 for v in f]); m.table("BH",[v>>8 for v in f])
m.table("STEPS",STEPS); m.table("TK",TK); m.table("SEC",[20,12,20,6]); m.table("BARN",[s//10 for s in STEPS])
# ---- 8 by 8 pictures
def b8(rows): return [sum(1<<(7-i) for i,c in enumerate(r[:8].ljust(8,".")) if c in "#X") for r in (rows+["........"]*8)[:8]]
P={}
P["ufo"]=b8(["...XX...","..XXXX..",".XXXXXX.","XXXXXXXX","X.XX.XX.","XXXXXXXX",".XXXXXX.","...XX..."])
P["ship"]=b8(["...XX...","...XX...","..XXXX..","..XXXX..",".XXXXXX.","XXXXXXXX","XX.XX.XX","X..XX..X"])
P["car"]=b8(["..XXXX..",".X....X.",".X....X.","XXXXXXXX","X.XXXX.X","XXXXXXXX","XX....XX","XX....XX"])
P["car2"]=b8(["........","........","........","..XXXX..","..X..X..",".XXXXXX.",".XXXXXX.",".X....X."])
P["tree"]=b8(["..XXXX..",".XXXXXX.","XXXXXXXX","XXXXXXXX",".XXXXXX.","...XX...","...XX...","...XX..."])
P["tree2"]=b8(["........","........","........","...XX...","..XXXX..","..XXXX..","...XX...","...XX..."])
for k in range(4): P[f"man{k}"]=b8(MAN[k])
r=scale(ROBOT,8,16); P["rob"]=b8(r[:8]); P["rob2"]=b8(r[8:])
P["none"]=[0]*8; P["full"]=[255]*8; P["barE"]=[0,0,255,0,0,255,0,0]; P["barF"]=[0,0,255,255,255,255,0,0]; P["floor"]=[255,255,0xEE,0xBB,0xFF,0x55,0xAA,0]; P["cloud"]=b8(["........","..XX....",".XXXX.X.","XXXXXXXX","XXXXXXXX",".XXXXXX.","........","........"])
BR=[0x7F,0x7F,0x7F,0,0xF7,0xF7,0xF7,0]; P["brick"]=BR
for k in range(1,8): P[f"up{k}"]=[0]*(8-k)+BR[8-k:]; P[f"dn{k}"]=BR[:k]+[0]*(8-k)
CH="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.=/%:"
for c in CH: P["c"+c]=[v<<2 for v in glyph(c)]+[0]
PN=list(P)
NAME=["FLIGHT","RACE","CROWD","BATTLE"]
def hud(k): return ["c"+c for c in NAME[k].ljust(6," ").replace(" ","")]+["none"]*(6-len(NAME[k]))+["barE","barF"]
# sets of pictures for the 64 places of the picture memory. The last 8: name and bar
SETS=[["none"]*5+["ufo","ship","cloud"], ["none","car","car2","tree","tree2","full"], ["none","none","man0","man1","man2","man3","floor","full"], ["none"]+[f"up{k}" for k in range(1,8)]+["brick"]+[f"dn{k}" for k in range(1,8)]+["rob","rob2"]]
SETS=[s+["none"]*(56-len(s))+hud(k) for k,s in enumerate(SETS)]+[["none"]+["c"+c for c in CH]]
SETS[4]+=["none"]*(64-len(SETS[4]))
def words(v): return "".join("\tdw "+",".join(str(int(x)&0xFFFF) for x in v[i:i+16])+"\n" for i in range(0,len(v),16))
TXT=["INTELLIVISION","BENCHMARK 1","FOUR SCENES OF","10 SECONDS EACH.","NOTHING TO PRESS.","TAKE THE TIME FROM","FLIGHT TO RESULTS.","SCENE    FPS   LOW","FLIGHT","RACE","CROWD","BATTLE","FULL    20 12 20 6","SPEED IN % = 4200/","SECONDS","SAME RUN","AS IT SHOULD BE","NOT AS IT SHOULD BE"]
def code(c): return 0 if c==" " else CH.index(c)+1
m.c.extern=dict(cell=["p","g","f","b"],row=["p","n","g","f","b"],mob=["n","x","y","g","c","s"],gset=["s"],psg=["r","v"],mul=["u","v"],land=[],flush=[],text=["p","t"],now=[],rays=["n"],paint=[],road=["k","l","r","m"],squares=["k"],sky=["k"],div=[])
for k,v in m.c.extern.items(): m.alias(**{f"{k}_{a}":(f"arg+{i}",0) for i,a in enumerate(v)})
m.var("tick","tock","gq","show","mode")
m.code(LOGIC)
m.code('''
def music():
    if play!=0 and tick!=was:
        was=tick
        if tick&7==0:
            i=(tick>>3)&31; psg(0,TL[i]); psg(4,TH[i]); psg(11,11)
            if i&1==0: i=i>>2; psg(1,BL[i]); psg(5,BH[i]); psg(12,12)
        elif tick&7==5: psg(11,8); psg(12,9)
def hide():
    for i in down(8): mob(i,0,0,0,0,0)
def begin(k):
    # a dark screen while the pictures are put in
    show=0; was2=tick
    while tick==was2: music()
    hide(); flush(); gset(k); mode=k==1
def hud(k):
    if k==1: a=0
    else: a=0
    for i in range(6): cell(i,56+i,7,0)
    row(6,14,55,7,0); row(8,10,62,7,0)
    if k==1: cell(19,0,7,8)
def fly_in():
    row(20,100,55,7,13) 
    for i in range(5): row(120+(i<<4)+(i<<2),20,i,5,4)
    row(220,20,4,5,4); cell(44,7,7,13); cell(45,7,7,13); cell(52,7,7,13); cell(90,7,7,13); cell(76,7,7,13); cell(77,7,7,13)
def fly_out():
    land(); gq=5
    for i in down(FN):
        if h[i]!=0: c=2
        else: c=6
        if x[i]<160: mob(i,x[i]+8,y[i]+18,5,c,2)
    a=asr(SIN[(step>>2)&31])
    for i in down(3): mob(5+i,a+60+(i<<4)+(i<<3),80+((i&1)<<3),6,SHC[i],6)
    flush()
def race_in():
    sky(0)
def race_out():
    d=bend-128; d=asr(d,2); a=0; e=0
    for i in down(12): mid[i]=a; a=a+asr(e,2); e=e+asr(d,1)
    for k in range(6):
        for j in range(2):
            i=(k<<1)+j; a=20+asr(mid[i],2); b=RW[i]; z=ZR[i]+pos
            if z&16: grass=5
            else: grass=4
            if z&8: edge=6
            else: edge=2
            if z&16: dash=6
            else: dash=0
            road(j,a-b,b+b,a)
        squares(k)
    for i in down(NC):
        d=y[i]; c=CY[d]; k=c>>2; a=mul(x[i]-128,CW[d]); a=84+mid[k]+a
        if c>24: mob(i,a-4,60+48-8-0+c-40-4+8,1,CC[i],2)
        elif c>9: mob(i,a,60+c,1,CC[i],0)
        else: mob(i,a,60+c,2,CC[i],0)
    for i in down(3):
        d=(i<<6)+(i<<4)-pos; c=CY[d]; k=c>>2; a=CW[d]; a=a-(a>>2)
        if i&1: a=-a
        a=84+mid[k]+a; b=60+c
        if a<4 or a>166: mob(5+i,0,0,0,0,0)
        elif c>16: mob(5+i,a-4,b-8,3,4,2)
        elif c>6: mob(5+i,a,b,3,4,0)
        else: mob(5+i,a,b,4,4,0)
    flush()
def crowd_in():
    row(20,220,0,7,1)
    for i in range(5):
        a=FLR[i]; row(a,20,6,5,11)
        if i!=4:
            for j in range(5): cell(a-20+(j<<2)+(i&1),(i+j)&1,MCOL[(i+j)&3],1)
def crowd_out():
    a=((step>>2)&3)<<3; b=a^16
    for i in down(8): gb[i]=MANP[a+i]; gb[i+8]=MANP[b+i]
    gq=2
    for i in down(CN):
        a=vy[i]>>2; b=0
        if neg(vx[i]): b=1
        d=FLY[i&3]-HOPT[h[i]]; mob(i,x[i],d,2+(a&3),MCOL[(i>>1)&3]+0,b)
    flush()
def battle_in(): row(20,220,0,0,0)
def battle_out():
    rays(0); music(); rays(10); music(); paint(); music()
    for g in range(1,NR+1):
        a=seen(g); b=(g<<1)-2; ok=0
        if a<54 and dp<50:
            a=a+(a>>2)
            if right: c=80+a
            else: c=80-a
            if c<156 and c>=4:
                if dp<=rk[c>>3]&127: ok=1
        if ok:
            if dp<10: mob(b,c,45,16,7,4); mob(b+1,0,0,0,0,0)
            elif dp<20: mob(b,c+4,48,16,7,3); mob(b+1,0,0,0,0,0)
            else: mob(b,c+4,52,16,7,5); mob(b+1,0,0,0,0,0)
        else: mob(b,0,0,0,0,0); mob(b+1,0,0,0,0,0)
    flush()
def scene(k):
    begin(k); scn=k
    if k==0: fly_start(); hud(0); fly_in(); fly_out()
    elif k==1: race_start(); hud(1); race_in(); race_out()
    elif k==2: crowd_start(); hud(2); crowd_in(); crowd_out()
    else: battle_start(); hud(3); battle_in(); battle_out()
    show=1; barp=8; barn=0
    while tick!=30 or tock!=0:
        # half a second at rest; the clock was set to 0 before
        music()
    last=tick; step=0; from1=tick; secs=0; worst=0; used=0
    while step!=STEPS[k]:
        if k==0: fly_step(); fly_out()
        elif k==1: race_step(); race_out()
        elif k==2: crowd_step(); crowd_out()
        else: battle_step(); battle_out(); i=step&3; sum(ql[i]); sum(pl[i]); sum(rh[step&15])
        if k!=3:
            i=step&7
            if k==1 and i>=NC: i=0
            sum(x[i]); sum(y[i]); sum(vx[i])
        a=tick-last
        if a>used: used=a
        while tick-last<TK[k]: music()
        last=tick; step+=1; barn+=1; secs+=1
        if secs==SEC[k]:
            a=tick-from1; from1=tick; secs=0
            if a>worst: worst=a
        if barn==BARN[k] and barp<18: barn=0; cell(barp,63,7,0); barp+=1
    low[k]=worst; late[k]=used
    while tock<2 or tock==2 and tick<118: music()
    tick=0; tock=0
def page():
    begin(4); mode=0; row(0,240,0,7,0)
def digit(p,a): cell(p,a+27,7,0)
def hexd(p,a):
    b=a>>4
    if b<10: digit(p,b)
    else: cell(p,b-9,7,0)
    b=a&15
    if b<10: digit(p+1,b)
    else: cell(p+1,b-9,7,0)
def number(p,a):
    b=0
    while a>=10: a=a-10; b+=1
    if b!=0: digit(p,b)
    digit(p+1,a)
def title():
    page(); play=1; text(21,0); text(41,1); text(81,2); text(101,3); text(121,4); text(161,5); text(181,6); show=1; tick=0; tock=0
    while tick!=240: music()
    tick=0
def result():
    play=0; psg(11,0); psg(12,0); page(); show=1; text(1,0); text(21,1); text(41,7)
    for i2 in range(4):
        p2=61+(i2<<4)+(i2<<2); text(p2,8+i2); a=low[i2]; b=0; d=SEC[i2]
        # pictures of the slowest second: steps times 60 by the time they took
        q=0; e=0; f=0; k=60
        for k in down(60):
            e=e+d
            while e>=a: e=e-a; q+=1
        number(p2+9,FPSN[i2]); number(p2+15,q)
    text(141,12); text(161,13); text(181,14); text(201,15); hexd(210,c0); hexd(212,c1); hexd(214,c2); hexd(216,c3)
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(220,16)
    else: text(220,17)
    while 1: pass
def main():
    c0=0; c1=0; c2=0; c3=0; psg(8,56); title()
    for q2 in range(4): scene(q2)
    result()
''')
m.table("SHC",[2,7,3]); m.table("CC",[2,6,7,1,3]); m.table("MCOL",[6,7,2,3]); m.table("FLR",[60,100,140,180,220]); m.table("FLY",[8+48,8+48-16+0,0,0]); m.tab["FLY"]=[8*2+8+8,8*4+16,8*6+16,8*8+16]
m.tab["FLY"]=[24,40,56,72]; m.tab["FLR"]=[60,100,140,180,220]
m.table("HOPT",[0,2,4,5,6,7,8,8,8,8,7,6,5,4,2,1]); m.table("MANP",sum((P[f"man{k}"] for k in range(4)),[])); m.table("FPSN",[20,12,20,6])
dirs=[round(64*(math.cos(a*math.pi/16)-math.sin(a*math.pi/16)*(k-9.5)/9.5*.75)) for a in range(32) for k in range(NCOL)]
ASM='''
	org $5000
	dw lo(zero),hi(zero),lo(zero),hi(zero),lo(main0),hi(main0),lo(zero),hi(zero),lo(ones),hi(ones),lo(name0),hi(name0)
	dw $3C0
zero:	dw 0,0
ones:	dw 1,1,1,1,1
name0:	dw 126,66,69,78,67,72,77,65,82,75,0
main0:	dis			; the console's own program starts what stands behind the name
	mvii #$323,sp
	mvii #$102,r4		; empty memory
	clrr r0
	mvii #$EE,r1
@1:	mvo@ r0,r4
	decr r1
	bneq @1
	mvii #$200,r4
	mvii #$118,r1
@2:	mvo@ r0,r4
	decr r1
	bneq @2
	mvii #isr,r0
	mvo r0,$100
	swap r0
	mvo r0,$101
	eis
	jsr r5,main
	hlt
; the end of every picture
isr:	mvi show,r0
	tstr r0
	beq @1
	mvo r0,$20
@1:	mvi mode,r0
	tstr r0
	beq @2
	mvi $21,r1		; squares of colour
	b @3
@2:	mvo r0,$21		; two colours for each sign
@3:	clrr r0
	mvo r0,$28
	mvo r0,$2C
	mvii #9,r0
	mvo r0,$29
	mvo r0,$2A
	mvo r0,$2B
	mvi tick,r0
	incr r0
	mvo r0,tick
	andi #$FF,r0
	bneq @4
	mvi tock,r0
	incr r0
	mvo r0,tock
@4:	mvii #$2F0,r4		; the figures
	clrr r1
	mvi mfl,r0
	tstr r0
	beq @6
	mvii #24,r2
	mvii #mshow,r4
@5:	mvi@ r4,r0
	mvo@ r0,r1
	incr r1
	decr r2
	bneq @5
@6:	mvi gq,r2		; new pictures: gq of 8 bytes
	tstr r2
	beq @8
	sll r2,2
	sll r2
	mvii #gb,r4
	mvii #$3800,r1
@7:	mvi@ r4,r0
	mvo@ r0,r1
	incr r1
	decr r2
	bneq @7
	mvo r2,gq
@8:	jr r5
; the figures are put down in mnew and shown together
mob:	pshr r5
	mvi mob_n,r1
	addi #mnew,r1
	mvi mob_x,r0
	tstr r0
	beq @1
	addi #$200,r0
	mvi mob_s,r2
	addi #sizx,r2
	add@ r2,r0
@1:	mvo@ r0,r1
	addi #8,r1
	mvi mob_y,r0
	mvi mob_s,r2
	addi #sizy,r2
	add@ r2,r0
	mvo@ r0,r1
	addi #8,r1
	mvi mob_g,r0
	sll r0,2
	sll r0
	add mob_c,r0
	addi #$800,r0
	mvo@ r0,r1
	pulr pc
sizx:	dw 0,0,$400,0,$400,0,$400
sizy:	dw $100,$500,$100,$180,$280,$80,$200
flush:	pshr r5
	clrr r0
	mvo r0,mfl
	mvii #mnew,r4
	mvii #mshow,r1
	mvii #24,r2
@1:	mvi@ r4,r0
	mvo@ r0,r1
	incr r1
	decr r2
	bneq @1
	mvii #1,r0
	mvo r0,mfl
	pulr pc
; the pictures of a scene
gset:	pshr r5
	mvi gset_s,r1
	sll r1,2
	sll r1,2
	sll r1,2
	addi #sets,r1
	movr r1,r4
	mvii #$3800,r2
	mvii #64,r3
@1:	mvi@ r4,r1
	mvii #8,r5
@2:	mvi@ r1,r0
	mvo@ r0,r2
	incr r1
	incr r2
	decr r5
	bneq @2
	decr r3
	bneq @1
	pulr pc
psg:	pshr r5
	mvi psg_r,r1
	addi #$1F0,r1
	mvi psg_v,r0
	mvo@ r0,r1
	pulr pc
; a sign of the screen: picture g, colours f and b
sign:	sll r0,2
	sll r0
	addi #$800,r0
	addr r1,r0
	addi #bgs,r2
	add@ r2,r0
	jr r5
bgs:	dw 0,$200,$400,$600,$2000,$2200,$2400,$2600,$1000,$1200,$1400,$1600,$3000,$3200,$3400,$3600
cell:	pshr r5
	mvi cell_g,r0
	mvi cell_f,r1
	mvi cell_b,r2
	jsr r5,sign
	mvi cell_p,r1
	addi #$200,r1
	mvo@ r0,r1
	pulr pc
row:	pshr r5
	mvi row_g,r0
	mvi row_f,r1
	mvi row_b,r2
	jsr r5,sign
	mvi row_p,r4
	addi #$200,r4
	mvi row_n,r1
@1:	mvo@ r0,r4
	decr r1
	bneq @1
	pulr pc
text:	pshr r5
	mvi text_t,r1
	addi #texts,r1
	mvi@ r1,r4
	mvi text_p,r2
	addi #$200,r2
@1:	mvi@ r4,r0
	cmpi #99,r0
	beq @2
	sll r0,2
	sll r0
	addi #$807,r0
	mvo@ r0,r2
	incr r2
	b @1
@2:	pulr pc
; u times v by 128, both with a sign
mul:	pshr r5
	clrr r0
	mvi mul_u,r1
	mvi mul_v,r2
	movr r1,r3
	xorr r2,r3
	cmpi #128,r1
	bnc @1
	xori #255,r1
	incr r1
@1:	cmpi #128,r2
	bnc @2
	xori #255,r2
	incr r2
@2:	mvii #7,r4
@3:	sarc r1
	bnc @4
	addr r2,r0
@4:	slr r0
	decr r4
	bneq @3
	andi #128,r3
	beq @5
	negr r0
	andi #255,r0
@5:	pulr pc
; stripes of the land: 40 lines
land:	pshr r5
	mvii #LANDZ,r4
	mvii #gb,r1
	mvii #40,r2
	mvi pos,r3
@1:	mvi@ r4,r0
	addr r3,r0
	andi #16,r0
	beq @2
	mvii #255,r0
@2:	mvo@ r0,r1
	incr r1
	decr r2
	bneq @1
	pulr pc
; one row of the road into sq+40*k: grass, edge, road, edge, grass, and the middle. l: left end, r: how wide, m: middle. All in squares of 4 points
road:	pshr r5
	mvii #sq,r4
	mvi road_k,r0
	tstr r0
	beq @1
	addi #40,r4
@1:	pshr r4
	mvi grass,r0
	mvii #40,r2
	jsr r5,run
	pulr r4
	pshr r4
	mvi road_l,r1
	xori #128,r1
	subi #128,r1
	mvi road_r,r2
	clrr r0
	jsr r5,part
	pulr r4
	pshr r4
	mvi road_l,r1
	xori #128,r1
	subi #128,r1
	mvi edge,r0
	mvii #1,r2
	pshr r1
	jsr r5,part
	pulr r1
	pulr r4
	pshr r4
	add road_r,r1
	mvii #1,r2
	mvi edge,r0
	jsr r5,part
	pulr r4
	mvi dash,r0
	tstr r0
	beq @2
	mvi road_m,r1
	xori #128,r1
	subi #128,r1
	mvii #1,r2
	jsr r5,part
@2:	pulr pc
part:	pshr r5			; r2 squares from r1 on, those inside of 0 to 39
	tstr r1
	bpl @1
	addr r1,r2
	clrr r1
@1:	tstr r2
	ble @3
	movr r1,r3
	addr r2,r3
	subi #40,r3
	ble @2
	subr r3,r2
	ble @3
@2:	addr r1,r4
	jsr r5,run
@3:	pulr pc
run:	mvii #runend,r3	; into the row of commands so that r2 of them are left
	subr r2,r3
	jr r3
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
	mvo@ r0,r4
runend:	jr r5
; two rows of squares into the row 6+k of the screen
squares: pshr r5
	mvi squares_k,r0
	movr r0,r3
	sll r3,2
	addr r0,r3
	sll r3,2
	addi #$200+120,r3
	mvii #sq,r4
	mvii #20,r2
@1:	mvi@ r4,r0
	mvi@ r4,r1
	pshr r2
	sll r1,2
	sll r1
	addr r1,r0
	movr r4,r1
	addi #39,r1
	mvi@ r1,r2
	decr r1
	mvi@ r1,r1
	swap r1
	slr r1,2
	addr r1,r0
	addi #high,r2
	add@ r2,r0
	mvo@ r0,r3
	incr r3
	pulr r2
	decr r2
	bneq @1
	pulr pc
sky:	mvii #$200+20,r4
	mvii #$1249,r0
	mvii #80,r1
@1:	mvo@ r0,r4
	decr r1
	bneq @1
	mvii #hills,r1
	mvii #20,r2
@2:	mvi@ r1,r0
	mvo@ r0,r4
	incr r1
	decr r2
	bneq @2
	jr r5
hills:	dw 4681,12361,12577,12580,12556,12553,12361,4681,4681,12553,12577,12556,4873,4681,12361,12553,12577,12580,12556,4873
high:	dw $1000,$1200,$1400,$1600,$3000,$3200,$3400,$3600
; ten rays from column n on, steps of a quarter of a field
rays:	pshr r5
	mvi rays_n,r0
	mvo r0,col
@1:	mvi yaw,r0
	jsr r5,dir
	mvo r0,wdx
	mvi yaw,r0
	subi #8,r0
	andi #31,r0
	jsr r5,dir
	mvo r0,wdy
	mvi ph,r1
	swap r1
	add pl,r1
	mvi qh,r2
	swap r2
	add ql,r2
	clrr r3
@2:	incr r3
	add wdx,r1
	movr r1,r0
	swap r0
	andi #15,r0
	movr r0,r4
	movr r2,r0
	andi #$F00,r0
	slr r0,2
	slr r0,2
	addr r0,r4
	addi #maze,r4
	mvi@ r4,r0
	tstr r0
	bneq @3
	add wdy,r2
	movr r1,r0
	swap r0
	andi #15,r0
	movr r0,r4
	movr r2,r0
	andi #$F00,r0
	slr r0,2
	slr r0,2
	addr r0,r4
	addi #maze,r4
	mvi@ r4,r0
	tstr r0
	bneq @4
	cmpi #31,r3
	bneq @2
	incr r0
@4:	addi #64,r0		; the other sort of side
@3:	mvi col,r1
	addi #rk,r1
	sll r3			; 8ths of a field
	cmpi #64,r0
	bnc @5
	addi #128,r3
@5:	mvo@ r3,r1
	andi #127,r3
	addi #PH,r3
	mvi@ r3,r2
	addi #rh-rk,r1
	mvo@ r2,r1
	andi #63,r0		; the colour: sort and side
	decr r0
	beq @6
	mvii #2,r0
@6:	addi #wk-rh,r1
	mvi col,r2
	mvi@ r1,r3
	mvo@ r0,r1
	mvi col,r0
	incr r0
	mvo r0,col
	sub rays_n,r0
	cmpi #10,r0
	bneq @1
	pulr pc
dir:	pshr r5
	movr r0,r1		; 20 times the yaw
	sll r1,2
	addr r0,r1
	sll r1,2
	add col,r1
	addi #dirs,r1
	mvi@ r1,r0
	pulr pc
; the walls: a column of the screen from the middle (between the rows 5 and 6) up and down
paint:	pshr r5
	clrr r0
	mvo r0,col
@1:	mvi col,r1
	addi #wk,r1
	mvi@ r1,r2
	addi #rk-wk,r1
	mvi@ r1,r0
	andi #128,r0
	beq @2
	incr r2
@2:	addi #wcol,r2
	mvi@ r2,r0
	mvo r0,wfg		; colour in front
	addi #rh-rk,r1
	mvi@ r1,r2		; half the height
	mvi col,r3
	addi #$200+100,r3	; up from row 5
	mvi col,r4
	addi #$200+120,r4	; down from row 6
	mvii #5,r1
@3:	movr r2,r0
	cmpi #8,r0
	bnc @4
	mvii #8,r0
@4:	subr r0,r2
	pshr r1
	movr r0,r1
	sll r0,2
	sll r0
	addi #$800,r0
	add wfg,r0
	mvo@ r0,r3
	subi #20,r3
	addi #$1600,r0		; brown below
	cmpi #8,r1
	beq @5
	tstr r1
	beq @5
	addi #64,r0		; hangs down
@5:	mvo@ r0,r4
	addi #19,r4
	pulr r1
	decr r1
	bneq @3
	mvii #$1E00,r0
	mvo@ r0,r4
	mvi col,r0
	incr r0
	mvo r0,col
	cmpi #20,r0
	bneq @1
	pulr pc
wcol:	dw 2,3,5,4
'''
for v,l in (("col",1),("mfl",1)): m.names.add(v); m.vars.append((v,l))
used={n for n in m.tab}
t="\n".join(m.ali)+"\nmshow = $2F0\nwdx = $308\nwdy = $309\nwfg = $30A\nmnew = $30B\n"+ASM+m.text()+"".join(f"{n}:\n{words(v)}" for n,v in m.tab.items())+"romend:\n\torg $D000\ndirs:\n"+words(dirs)
t+="".join(f"g_{i}:\n{words(P[n])}" for i,n in enumerate(PN))+"sets:\n"+"".join("\tdw "+",".join(f"g_{PN.index(n)}" for n in s)+"\n" for s in SETS)
t+="texts:\tdw "+",".join(f"t_{i}" for i in range(len(TXT)))+"\n"+"".join(f"t_{i}:\n{words([code(c) for c in s]+[99])}" for i,s in enumerate(TXT))+"romend2:\n"
t+="\torg $102\n"+"".join(f"{n}:\tds {l}\n" for n,l in m.vars)+"varend:\n"
print("8 bit places wanted",sum(l for n,l in m.vars),sorted(m.vars,key=lambda v:-v[1])[:16])
if len(sys.argv)>3: open(sys.argv[3],"w").write(t)
o,S=assemble(t,cp1610.enc,16); print("cartridge",S["romend"]-0x5000,"of 8192 and",S["romend2"]-0xD000,"of 4096, memory to",hex(S["varend"]))
open(sys.argv[1],"wb").write(b"".join(o.get(0x5000+i,0).to_bytes(2,"big") for i in list(range(8192))+list(range(0x8000,0x9000))))
