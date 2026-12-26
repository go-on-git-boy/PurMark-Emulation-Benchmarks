# build.py OUT.bin [EXPECT] : the whole game, four parts of 3 KB. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, i8048.py) are here
import sys,math,ast
import i8048
from mini import Mini
from asm import assemble
from common import *
from logic import LOGIC
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)

TK=[2,3,2,2]; SEC=[60//t for t in TK]; STEPS=[600//t for t in TK]      # 60ths of a second for a picture, pictures a second
# ---- letters are in the picture chip
TEXT="PRAK"+"UMR "+"OYSY"+"DSE2"+"BENCHMARKSV3"+"FPS "+"RGT "+"IH  "+"WOG "+"RN  "
CODE={c:i for i,c in enumerate("0123456789:$ ?LP+WERTUIOQSDFGHJKAZXCVBM.-*%=YN/#")}
def b8(rows): return [sum(1<<i for i,c in enumerate(q[:8].ljust(8,".")) if c in "#X") for q in (rows+["........"]*8)[:8]]
UF=b8(["...XX...","..XXXX..",".XXXXXX.","XXXXXXXX","X.XX.XX.","XXXXXXXX",".XXXXXX.","...XX..."]); CA=b8(["..XXXX..",".X....X.",".X....X.","XXXXXXXX","X.XXXX.X","XXXXXXXX","XX....XX","XX....XX"])
SH=b8(["...XX...","...XX...","..XXXX..","..XXXX..",".XXXXXX.","XXXXXXXX","XX.XX.XX","X..XX..X"]); RO=b8(["..XXXX..","..X.X...","..XXXX..","XXXXXXXX","X.XXXX.X","..XXXX..","..X..X..",".XX..XX."])
MN=[b8(MAN[k]) for k in (0,2)]
HEAD=b8(["X......X","XX....XX","XXXXXXXX","X.XXXX.X","XXXXXXXX","XXX..XXX","XX.XX.XX",".XXXXXX."])
CQ=["................","..XX........XX..","..XXX......XXX..","..XXXX....XXXX..","..XXXXXXXXXXXX..",".XXXXXXXXXXXXXX.","XXXXXXXXXXXXXXXX","XXX..XXXXXX..XXX","XXX.XXXXXXXX.XXX","XXXXXXXXXXXXXXXX","XXXXXXX..XXXXXXX","XXXXXXXXXXXXXXXX",".XXXXX....XXXXX.","..XXXXXXXXXXXX..","....XXXXXXXX....","................"]
CATQ=b8([r[:8] for r in CQ[:8]])+b8([r[8:] for r in CQ[:8]])+b8([r[:8] for r in CQ[8:]])+b8([r[8:] for r in CQ[8:]])
MIC=b8(["..XXXX..",".X.XX.X.",".XX..XX.","..XXXX..","X..XX..X","XXXXXXXX","...XX...","..XXXX.."])
EYE=b8([".XXXXXX.","XXX..XXX","XX.XX.XX","XXX..XXX",".XXXXXX.","..X..X..","..X..X..",".XX..XX."])
BAND=b8(["..XXXX..","..X..X..",".XXXXXX.","XX.XX..X","...XXXXX","..XXXX..","..X..X..",".XX..XX."])
fn={f.name:ast.unparse(f) for f in ast.parse(LOGIC.replace("1+(g<<1)+g","1+g+(g>>1)")).body}
MUL="""
def mul(u,v):
    a=0; sg=u^v
    if neg(u): u=-u
    if neg(v): v=-v
    for k in down(7):
        if u&1: a=a+v
        a=a>>1; u=u>>1
    if neg(sg): return -a
    return a
"""
COMMON='''
MUSICdef dark():
    # the picture chip takes changes only between two pictures
    last2=tick
    while tick==last2: pass
    vput(0xA0,0)
def ready():
    while fl!=0: music()
def begin():
    ready(); 
    for i in down(4): vd[i<<2]=0xF8
    for i in down(12): ch(i,0,0xF8,12,0)
    fl=2; ready(); gc=0; vput(0xA0,0)
    for i in down(29): vput(0xC0+i,0)
    for i in down(10): vput(0xE0+i,0)
    for i in down(16):
        a=0x40+(i<<2); vput(a,0xF8); vput(a+1,0xF8); vput(a+2,0xE4); vput(a+3,1)
def four(n,p,q,c,o):
    # group n: four times the same picture of the chip, 16 points apart
    qx[n]=p; d=(n<<4)|0x40; a=(c<<3)-(q>>1); b=(o<<1)|((c>>5)&1)
    if (c<<3)<(q>>1): b=b^1
    for i in down(4): vput(d,q); vput(d+1,p+(i<<4)); vput(d+2,a); vput(d+3,b); d=d+4
def shape(n,g):
    # sprite n gets picture g
    n=(n<<3)|0x80; g=g<<3
    for d in down(8): vput(n+d,PIC[g+d])
def name(n):
    for j in range(n): ch(12-n+j,12+(j<<3),6,NAME[j],7)
'''
RUN='''
def scene():
    begin(); step=0; SCN_start(); SCN_in(); SCN_out(); ready(); gc=GCTL; vput(0xA0,GCTL)
    while tick!=30 or tock!=0: music()
    last=tick; from1=tick; secs=0; worst=0; used=0; barp=0; barn=0; n10=0
    while n10!=10:
        SCN_step(); SCN_out(); SCN_sum()
        a=tick-last
        if a>used: used=a
        while tick-last<TK: music()
        last=tick; step+=1; barn+=1; secs+=1
        if secs==SEC:
            a=tick-from1; from1=tick; secs=0
            if a>worst: worst=a
            n10+=1
        if barn==BARN and barp<9: barn=0; dark(); vput(0xC0+barp,GROW|1); vput(0xA0,GCTL); barp+=1
    vmax[SK]=used; vlow[SK]=worst
    while tock<2 or tock==2 and tick<118: music()
    tick=0; tock=0
'''
FLY='''
def fly_in():
    for i in down(4): shape(i,0)
    vput(0xA3,0x2C)
    for i in down(12): ch(i,16+(i<<3)+(i<<2),196,SPK,7)
    vput(0xE1,0x3F); vput(0xE7,0x3F)
    for j in range(4): four(j,24+(j<<4),40+(j<<5)+(j<<3),DOT,7)
def fly_out():
    ready()
    a=asr(SIN[(step>>2)&31])
    for i in down(FN):
        d=i<<2; vd[d]=(i<<6)-step; vd[d+1]=68+a+(i<<1); vd[d+2]=SCOL[i]|4
    a=step; drift(0,a); drift(1,64-a); drift(2,a+32); drift(3,96-a)
    fl=2
def fly_sum(): i=step&3; sum(x[i]); sum(y[i]); sum(vx[i])
'''
DRIFT='''
def drift(n,a):
    # a group goes to and fro
    a=a&127
    if a>=64: a=127-a
    qx[n]=a+QB
'''
QUAD='''
def quad(n,p,q,t,o):
    # four letters of the chip, 16 points apart, from place t of the text table
    qx[n]=p; n=(n<<4)|0x40; b=q>>1
    for i in down(4):
        c=TEXT[t+i]
        if t>=64: c=HEX[dg[t-64+i]]
        d=(c<<3)-b; a=(c>>5)&1
        if d>=256-b: a=a^1
        k=n+(i<<2); vput(k,q); vput(k+1,p+(i<<4)); vput(k+2,d); vput(k+3,(o<<1)|a)
'''
TITLE='''
def title():
    begin(); vput(0xA3,0); play=2
    quad(0,56,30,0,3); quad(1,64,30,4,3); quad(2,56,160,8,7); quad(3,64,160,12,7)
    for j in range(10): ch(j,48+(j<<3),50,TEXT[16+j],7)
    ch(10,12,216,TEXT[26],7); ch(11,20,216,TEXT[27],7)
    for i in down(4):
        shape(i,i+1); d=i<<2; vd[d]=78+((i&2)<<4); vd[d+1]=68+((i&1)<<4); vd[d+2]=0x1C
    fl=2; ready(); gc=0x28; vput(0xA0,0x28); tick=0; tock=0
    while tick!=240: music()
    tick=0; tock=0; play=1
'''
RACE='''
def race_in():
    for i in down(4): shape(i,1)
    vput(0xA3,0x27)
    for j in range(2): four(j,50+(j<<3),46+(j<<3),GATE,7)
    four(2,24,28,DOT,7); four(3,32,228,DOT,7)
def at(d):
    # depth d: q the line, w half the road, m its middle
    d=d>>2; q=RY[d]; w=RW[d]; m=mul(bend-128,RB[d]); m=80+asr(m)
def race_out():
    ready()
    for i in down(NC):
        at(y[i]); a=x[i]-128; a=mul(a,w)<<1; a=m-4+a; d=i<<2
        if q>140: vd[d]=q-16; vd[d+1]=a-4; vd[d+2]=CCOL[i]|4
        else: vd[d]=q-6; vd[d+1]=a; vd[d+2]=CCOL[i]
    for i in down(4):
        d=(i<<6)-pos; at(d); q=q&254; c=0x27
        if q>130: c=0x37
        ch(i<<1,m-w-4,q-12,c,7); ch((i<<1)+1,m+w-4,q-12,c,7)
    a=step; drift(2,a); drift(3,64-a)
    fl=2
def race_sum(): i=step&3; sum(x[i]); sum(y[i]); sum(vx[i])
'''
CROWD='''
def crowd_in():
    vput(0xA3,0x26)
    for i in down(4):
        j=i; four(j,18+((j&1)<<3),150+(j<<3)+(j<<2),0x34,6); i=j
    shape(0,0); shape(1,1)
    vd[0]=70; vd[1]=72; vd[2]=0x3C
    vd[4]=0xF8; vd[8]=0xF8; vd[12]=0xF8
    for i in down(9): vput(0xC0+i,GROW)
def crowd_out():
    ready()
    vd[0]=70+(HOPT[h[0]]>>2)
    if barp>5: vd[4]=104; vd[5]=200-(barp<<3); vd[6]=0x3C
    for i in down(CN):
        b=136-(HOPT[h[i]]>>1); ch(i,20+(i<<4)+(i<<1),b,0x34,6)
    a=step; drift(0,a>>3); a=-a; drift(2,a>>3)
    fl=2
def crowd_sum(): i=step&7; sum(x[i]); sum(y[i]); sum(vx[i])
'''
BATTLE='''
def battle_in():
    vput(0xA3,0x04)
    for i in down(4): shape(i,0)
    four(0,56,62,OEYE,7)
    for j in range(3): i=j+1; four(i,24+(j<<4),36+(j<<5)+(j<<4)+(j<<2),DOT,7)
    for i in down(9): vput(0xC0+i,GROW)
    vput(0xE4,0x1F)
def battle_out():
    ready()
    for i in down(4):
        d=i<<2; vd[d]=168+((step>>2)&1)+((i&1)<<1); vd[d+1]=28+(i<<5)+(i<<3); vd[d+2]=BCOL[i]|4
    for i in down(7):
        a=(step+(i<<3))&31
        if a>=16: a=31-a
        ch(i,16+(i<<4)+(i<<2),112+a,0x34,KCOL[i&3])
    for i in down(6):
        # six looks along the way ahead, as they are counted
        a=yaw+i-3; a=a&31; c=SIN[a+8]; d=SIN[a]; a=(ph[0]<<4)|(pl[0]>>4); b=(qh[0]<<4)|(ql[0]>>4); look()
        rl[i]=w
    a=step; drift(1,a); drift(2,64-a); drift(3,a+32)
    fl=2
def battle_sum(): i=step&3; sum(ql[i]); sum(pl[i]); sum(rl[i])
'''
RESULT='''
def result():
    play=0; vput(0xAA,0); begin(); vput(0xA3,0)
    # the slowest second of each scene in pictures a second
    quad(0,56,30,28,3)
    for i in down(4):
        a=vlow[i]; e=0; w=0; b=0
        for k in down(60):
            e=e+SECT[i]
            while e>=a: e=e-a; w+=1
        while w>=10: w=w-10; b+=1
        if b==0: b=12
        d=24+(i<<5); ch(i<<1,d,60,b,7); ch((i<<1)+1,d+8,60,w,7)
    dg[0]=c0>>4; dg[4]=c0&15; dg[1]=c1>>4; dg[5]=c1&15; dg[2]=c2>>4; dg[6]=c2&15; dg[3]=c3>>4; dg[7]=c3&15
    quad(1,48,110,64,7); quad(2,56,110,68,7)
    kk=40
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: kk=32
    quad(3,56,150,kk,3)
    for i in down(4): j=kk+i; ch(8+i,64+(i<<4),150,TEXT[j+4],3)
    fl=2; ready(); gc=0x28; vput(0xA0,0x28)
    while 1: pass
'''
def page(names): return "\n".join(fn[n] for n in names)
class P: pass
def music(k):
    head="""def music():
    if play!=0 and tick!=was:
        was=tick
        if tick&3==0:
            v=5
            if tock==0:
                if tick<40: v=tick>>3
            if tock==2:
                if tick>=78: v=(118-tick)>>3
"""
    if k==0: mid="""            k=(tick>>3)&15
            if play==2:
                if tick>=200: v=(240-tick)>>3
            else: k=k+16
            k=NOTE[k]
"""
    else: mid="""            k=NOTE[(tick>>3)&15]
"""
    tone=""
    fart="""            if tock==0:
                if tick>=18 and tick<64: k=9; v=0
                if tick>=138 and tick<188: k=9; v=0
                if tick>=228: k=9; v=0
            if tock==1:
                if tick>=122 and tick<147: k=9; v=0
            if tock==2:
                if tick>=22 and tick<38: k=9; v=0
""" if k==2 else ""
    return head+mid+tone+fart+"""            vput(0xA7,P0[k]); vput(0xA8,P1[k]); vput(0xA9,P2[k]); vput(0xAA,CT[k]|v)
"""
def part(k):
    m=Mini(None); regs=dict(a="r2",b="r3",i="r4",d="r5",vput_r="r6",vput_v="r7",ch_n="r6",ch_q="r7")
    fixed=["c0","c1","c2","c3","step","play","was","phase","tock","from1","secs","used","barp","barn","last","worst"]
    m.array(vd=64,qx=4,vmax=4,vlow=4); m.consts(E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255) 
    if k in(0,1,2): m.array(x=[4,4,8][k],y=[4,4,8][k],vx=[4,4,8][k],vy=[4,4,8][k],h=[4,4,8][k])
    if k==2: m.alias(dg=("vy",8),quad_n=("four_n",0),quad_p=("four_p",0),quad_q=("four_q",0),quad_t=("four_c",0),quad_o=("four_o",0),drift_n=("four_n",0),drift_a=("four_p",0))
    if k==3: m.array(ph=4,pl=4,qh=4,ql=4,way=4,h=4,rl=6)
    m.alias(tick=("31",0),fl=("29",0),gc=("30",0)); m.names.add("ch_p")
    m.consts(DOT=CODE['.'],SPK=49,GATE=47,OEYE=49,FN=4,CN=8,NC=4,NR=3,XL=8,XH=150,XR=127,YH=170,YR=127,HX=8,HY=14,FL=4,CWID=144,SLOW=0,MEET=8,STEP=48,TK=TK[k%4],SEC=SEC[k%4],SK=k%4,BARN=STEPS[k%4]//9,NLEN=[6,4,5,6][k%4],QB=[20,20,20,20][k%4],GROW=[0,0,0x40,0x40][k%4],GCTL=[0x28,0x28,0x28,0x28][k%4])
    m.table("NOTE",{0: [8, 8, 6, 7, 7, 7, 7, 6, 6, 6, 6, 7, 7, 7, 7, 7, 6, 7, 6, 6, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6], 1: [6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6], 2: [5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 6, 6, 5, 5, 5, 5], 3: [6, 6, 6, 7, 5, 5, 5, 6, 5, 5, 5, 5, 5, 5, 6, 6]}[k%4]); m.table("P0",[0, 240, 252, 204, 146, 240, 227, 204, 146, 240]); m.table("P1",[0, 240, 15, 204, 73, 240, 142, 204, 73, 240]); m.table("P2",[0, 240, 192, 204, 36, 240, 56, 204, 36, 240]); m.table("CT",[0, 192, 224, 192, 192, 224, 224, 224, 224, 209]); m.table("NAME",[CODE[c] for c in ["FLIGHT","RACE","CROWD","BATTLE"][k%4]])
    m.table("PIC",[HEAD+CATQ,CA,MIC+EYE,BAND][k%4]); m.table("LANE",[-26,0,26,-26])
    m.c=i8048.Cpu({}); m.c.extern=dict(ch=["n","p","q","c","o"],vput=["r","v"],**({"wall":["a","b"],"look":[]} if k==3 else {}))
    if k==3: m.names|={"wall","look"}; m.var("wall_a","wall_b","w","c")
    src=page(["seed","rnd","sum"])+COMMON.replace("MUSIC",music(k))+RUN.replace("SCN",["fly","race","crowd","battle"][k%4])
    for a,b in (("shape(i,0)","shape(i,0)"),): pass
    if k==0: src+=page(["fly_start","fly_step"])+FLY+DRIFT+QUAD.replace("        if t>=64: c=HEX[dg[t-64+i]]\n","")+TITLE
    if k==1: src+=page(["race_start","race_step"])+RACE+MUL+DRIFT
    if k==2: src+=page(["crowd_start","crowd_step"])+CROWD+DRIFT+QUAD+RESULT
    if k==3: src+=page(["go","battle_start","battle_step"])+BATTLE+DRIFT
    T=""; 
    if k==0: m.table("TEXT",[CODE[c] for c in TEXT[:28]]); m.table("SIN",[63*math.sin(a*math.pi/16) for a in range(32)]); m.table("GP",[0x30,0x50,0x90,0xA0]); m.table("SCOL",[0x18,0x08,0x18,0x28]); m.table("FCOL",[1,7,3]); m.table("SQY",[60,84,108,132]); m.table("SQC",[0x3D,0x3F,0x3D,0x3F]); m.table("SQO",[6,7,2,7])
    if k==1:
        z=[max(4,i*4) for i in range(64)]; yy=[min(216,round(84+132*(1-v/256)**2)) for v in z]
        m.table("RY",yy); m.table("RW",[min(70,round((v-84)*.5+4)) for v in yy]); m.table("RB",[min(120,(i*i)//22) for i in range(64)]); m.table("CCOL",[8,24,56,40])
    if k==2: m.table("TEXT",[CODE[c] for c in TEXT]); m.table("HEX",[CODE[c] for c in "0123456789ABCDEF"]); m.table("SECT",SEC); m.table("CCOL",[8,24,56,40]); m.table("PCOL",[7,3,1,5]); m.table("HOPT",[0,4,8,10,12,14,16,16,16,16,14,12,10,8,4,2]); m.table("FLY",[56,104,152,200])
    if k==3: m.table("MKF",[2,2,4,4]); m.table("MKY",[2*24+22,2*24+22,4*24+22,4*24+22]); m.table("SIN",[int(63*math.sin(a*math.pi/16))>>3 for a in range(40)]); m.table("BCOL",[56,8,24,40]); m.table("KCOL",[7,6,4,3])
    src=src.replace("shape(i,1)","shape(i,0)").replace("shape(i,2+a)","shape(i,a)").replace("shape(0,4)","shape(0,0)").replace("shape(i,4)","shape(i,0)")
    src+="\ndef main():\n"+("    title()\n" if k==0 else "    if phase==2: result()\n" if k==2 else "")+"    scene()\n"+("    phase=2\n" if k==3 else "")+"    asm('mov a,#$%02X\\njmp swb')\n"%(0xAC|3-[1,2,3,2][k])
    if k==0: src=src.replace("    title()\n    scene()","    c0=0; c1=0; c2=0; c3=0; tick=0; tock=0; title(); phase=1\n    scene()")
    for v in fixed: m.var(v)
    m.code(src)
    # the most used names go inside
    use=m.c.use; ins=fixed+["ch_p","ch_c","ch_o"]; names=[n for n,l in m.vars if l==1 and n not in regs and n not in ins]
    ins+=sorted([n for n in names],key=lambda n:-use.get(n,0))[:32-len(ins)]
    w=dict(regs); w.update({n:"i" for n in ins}); w.update(tick="i",fl="i",gc="i")
    m2=Mini(i8048.Cpu(w)); m2.c.extern=m.c.extern; m2.arr=m.arr; m2.tab=m.tab; m2.const=m.const; m2.names=set(m.names); m2.vars=list(m.vars); m2.ali=m.ali; m2.code(src)
    asm='''
;;; vput
vput:	mov a,r6
	mov r0,a
	orl p1,#$10
	anl p1,#$F7
	mov a,r7
	movx @r0,a
	orl p1,#8
	anl p1,#$EF
	ret
;;; ch
ch:	mov a,r6
	rl a
	rl a
	add a,#16
	mov r1,a
	mov a,r7
	movx @r1,a
	inc r1
	mov r0,#ch_p
	mov a,@r0
	movx @r1,a
	inc r1
	mov a,r7
	rr a
	anl a,#$7F
	cpl a
	inc a
	mov r7,a
	mov r0,#ch_c
	mov a,@r0
	rl a
	rl a
	rl a
	anl a,#$F8
	add a,r7
	movx @r1,a
	inc r1
	mov r7,#0
	jc @1
	inc r7
@1:	mov a,@r0
	swap a
	rr a
	anl a,#1
	xrl a,r7
	mov r7,a
	mov r0,#ch_o
	mov a,@r0
	rl a
	orl a,r7
	movx @r1,a
	ret
'''
    if k==3: asm+=''';;; wall
	room 86
wall:	mov r0,#wall_b		; one bit for each field
	mov%s a,@r0
	anl a,#15
	rl a
	mov r1,a
	mov r0,#wall_a
	mov%s a,@r0
	anl a,#8
	jz @1
	inc r1
@1:	mov%s a,@r0
	anl a,#7
	add a,#lo(bits)
	movp a,@a
	mov r0,a
	mov a,r1
	call maze__get
	anl a,r0
	ret
look:	mov r0,#c		; from a, b in steps of c, d to a wall, 20 at most: w
	mov%s a,@r0
	mov r6,a
	mov r7,#0
@3:	mov a,r2
	add a,r6
	mov r2,a
	mov a,r3
	add a,r5
	mov r3,a
	inc r7
	swap a
	anl a,#15
	rl a
	mov r1,a
	mov a,r2
	cpl a
	jb7 @4
	inc r1
@4:	cpl a
	swap a
	anl a,#7
	add a,#lo(bits)
	movp a,@a
	mov r0,a
	mov a,r1
	call maze__get
	anl a,r0
	jnz @5
	mov a,r7
	xrl a,#20
	jnz @3
@5:	mov r0,#w
	mov a,r7
	mov%s @r0,a
	ret
bits:	db 1,2,4,8,16,32,64,128
	room 1
'''%tuple("" if w.get(n)=="i" else "x" for n in("wall_b","wall_a","wall_a","c","w")); m2.tab["maze"]=[sum(1<<i for i in range(8) if MAZE[y*16+x*8+i]) for y in range(16) for x in range(2)]
    txt=asm+m2.text()
    for n,v in m2.tab.items():
        if n+"__get" in txt: txt+=f";;; T{n}\n\troom {len(v)+4}\n{n}__get:	add a,#lo({n})\n	movp a,@a\n	ret\n{n}:	db "+",".join(map(str,v))+"\n"
    bl=[";;; "+b for b in txt.split(";;; ")[1:]]; bl.sort(key=lambda b:0 if b.startswith(";;; main\n") else 1)
    head='''
	org $400
	jmp boot
	jmp irq
	retr
	nop
	nop
	nop
	jmp main
swb:	outl p1,a		; the other part comes in at the same place
	jmp entry
boot:	dis i
	clr a
	mov r0,#phase
	mov @r0,a
	mov r0,#c0
	mov @r0,a
	dis tcnti
	mov a,#$AF
	jmp swb
entry:	sel rb1
	mov r5,#0
	mov r6,#0
	sel rb0
	sel mb0
	en i
	jmp main
; at the end of every picture: the clock, and half of the 64 bytes for figures and signs
irq:	sel rb1
	mov r3,a
	in a,p1
	mov r4,a
	orl p1,#$10
	anl p1,#$F7
	mov r0,#$A1
	movx a,@r0
	mov a,r4
	orl a,#8
	anl a,#$EF
	outl p1,a
	inc r7
	mov a,r7
	jnz @1
	mov r0,#tock
	inc @r0
@1:	mov a,r5
	jz @3
	dec r5
	mov r0,#$A0
	mov r2,a
	anl p1,#$F7
	clr a
	movx @r0,a
	orl p1,#8
	mov a,r2
	mov r0,#0
	jb0 @2
	mov r0,#32
@2:	mov r2,#32
@4:	movx a,@r0
	anl p1,#$F7
	movx @r0,a
	orl p1,#8
	inc r0
	djnz r2,@4
	mov r1,#qx		; and where the groups of four are
	mov r0,#$41
	mov r2,#4
@5:	movx a,@r1
	orl p1,#$10		; the memory must not take this value as well
	anl p1,#$F7
	movx @r0,a
	orl p1,#8
	anl p1,#$EF
	inc r1
	mov a,r0
	add a,#16
	mov r0,a
	djnz r2,@5
	mov r0,#$A0
	mov a,r6
	anl p1,#$F7
	movx @r0,a
	orl p1,#8
@3:	mov a,r4
	outl p1,a
	mov a,r3
	retr
'''
    defs="\n".join(m2.ali)+"\n"; ad=32
    for n in ins: defs+=f"{n} = {ad}\n"; ad+=1
    ex=0
    for n,l in m2.vars:
        if n not in w: defs+=f"{n} = {ex}\n"; ex+=l
    def lay(low,high):
        t=defs+head+"".join(low)+"\tdb 0\nlowend:\n\torg $800\n"+"".join(high)+"\tdb 0\nhighend:\n"
        try: o,S=assemble(t,i8048.enc)
        except SystemExit as e:
            if "twice" in str(e): return
            raise
        return (t,o,S) if S["lowend"]<=0x800 else None
    for cut in range(len(bl),0,-1): # fill the first half, then with whatever small piece still fits
        q=lay(bl[:cut],bl[cut:])
        if q: break
    low,high=bl[:cut],bl[cut:]
    for x in list(high):
        g=[y for y in high if y is not x]; v=lay(low+[x],g) if len(x)<1500 else None
        if v: low.append(x); high=g; q=v
    t,o,S=q
    open(f"/tmp/o2-{k}.asm","w").write(t); print("part",k,"low",S["lowend"]-0x400,"high",S["highend"]-0x800,"of 1024 and 2048; outside memory",ex,"names inside",len(ins))
    if S["highend"]>0x1000 : print("TOO LONG")
    return bytes(o.get(a,255)&255 for a in range(0x400,0x1000))
if __name__=="__main__":
    q=[part(k) for k in range(4)]; open(sys.argv[1],"wb").write(q[3]+q[2]+q[1]+q[0])
