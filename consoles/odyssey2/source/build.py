# build.py OUT.bin [EXPECT] : the whole game, four parts of 3 KB. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, i8048.py) are here
import sys,math,ast
import i8048
from mini import Mini
from asm import assemble
from common import *
from logic import LOGIC
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
STEPS=[200,200,200,200]; TK=[3,3,3,3]; SEC=[20,20,20,20]
# ---- letters are in the picture chip
CODE={c:i for i,c in enumerate("0123456789:$ ?LP+WERTUIOQSDFGHJKAZXCVBM.-*%=YN/#")}
def b8(rows): return [sum(1<<i for i,c in enumerate(q[:8].ljust(8,".")) if c in "#X") for q in (rows+["........"]*8)[:8]]
UF=b8(["...XX...","..XXXX..",".XXXXXX.","XXXXXXXX","X.XX.XX.","XXXXXXXX",".XXXXXX.","...XX..."]); CA=b8(["..XXXX..",".X....X.",".X....X.","XXXXXXXX","X.XXXX.X","XXXXXXXX","XX....XX","XX....XX"])
SH=b8(["...XX...","...XX...","..XXXX..","..XXXX..",".XXXXXX.","XXXXXXXX","XX.XX.XX","X..XX..X"]); RO=b8(["..XXXX..","..X.X...","..XXXX..","XXXXXXXX","X.XXXX.X","..XXXX..","..X..X..",".XX..XX."])
MN=[b8(MAN[k]) for k in (0,2)]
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
def music():
    if play!=0 and tick!=was:
        was=tick
        if tick&15==0:
            k=NOTE[(tick>>4)&15]
            for d in down(3): vput(0xA7+d,k)
            if k==0xF0: vput(0xAA,0xC6)
            else: vput(0xAA,0xE5)
        elif tick&15==12: vput(0xAA,0)
def dark():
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
    for i in down(16):
        a=0x40+(i<<2); vput(a,0xF8); vput(a+1,0xF8); vput(a+2,0xE4); vput(a+3,1)
def shape(n,g):
    # sprite n gets picture g
    n=(n<<3)|0x80; g=g<<3
    for d in down(8): vput(n+d,PIC[g+d])
def name(n):
    for j in range(n): ch(12-n+j,12+(j<<3),6,NAME[j],7)
'''
RUN='''
def scene():
    begin(); step=0; name(NLEN); SCN_start(); SCN_in(); SCN_out(); ready(); gc=GCTL; vput(0xA0,GCTL)
    while tick!=30 or tock!=0: music()
    last=tick; from1=tick; secs=0; worst=0; used=0; barp=0; barn=0
    while step!=STEPS:
        SCN_step(); SCN_out(); SCN_sum()
        a=tick-last
        if a>used: used=a
        while tick-last<TK: music()
        last=tick; step+=1; barn+=1; secs+=1
        if secs==SEC:
            a=tick-from1; from1=tick; secs=0
            if a>worst: worst=a
        if barn==BARN and barp<9: barn=0; dark(); vput(0xC0+barp,GROW|1); vput(0xA0,GCTL); barp+=1
    vmax[SK]=used; vlow[SK]=worst
    while tock<2 or tock==2 and tick<118: music()
    tick=0; tock=0
'''
FLY='''
def fly_in():
    for i in down(4): shape(i,0); vd[(i<<2)+2]=SCOL[i]
    vput(0xA3,0x0A)
    for i in down(3):
        # clouds
        ch(3+i,20+(i<<5)+(i<<4),40+(i<<3),0x3F,7)
def fly_out():
    ready()
    for i in down(FN):
        a=i<<2; vd[a]=y[i]+16; vd[a+1]=x[i]
        if h[i]!=0: vd[a+2]=0x3C
        else: vd[a+2]=SCOL[i]
    a=asr(SIN[(step>>2)&31])
    for i in down(3): ch(i,66+a+(i<<4),180+((i&1)<<3),0x3D+0,FCOL[i])
    fl=2; b=GP[(pos>>2)&3]
    if b!=land:
        land=b; dark()
        for i in down(9):
            if i<barp: vput(0xC0+i,b|1)
            else: vput(0xC0+i,b)
        vput(0xA0,GCTL)
def fly_sum(): i=step&3; sum(x[i]); sum(y[i]); sum(vx[i])
'''
TITLE='''
def quad(n,p,q,t,o):
    # four letters of the chip, 16 points apart, from place t of the text table
    n=(n<<4)|0x40; b=q>>1
    for i in down(4):
        c=TEXT[t+i]
        if t>=64: c=HEX[dg[t-64+i]]
        d=(c<<3)-b; a=(c>>5)&1
        if d>=256-b: a=a^1
        k=n+(i<<2); vput(k,q); vput(k+1,p+(i<<4)); vput(k+2,d); vput(k+3,(o<<1)|a)
def title():
    begin(); vput(0xA3,0); play=1
    quad(0,40,60,0,7); quad(1,48,60,4,7); quad(2,40,130,8,6); quad(3,48,130,12,6)
    for j in range(11): ch(j,32+(j<<3),90,TEXT[16+j],3)
    fl=2; ready(); gc=0x28; vput(0xA0,0x28); tick=0; tock=0
    while tick!=240: music()
    tick=0; tock=0
'''
RACE='''
def race_in():
    for i in down(4): shape(i,1)
    vput(0xA3,0x10)
    for i in down(9): vput(0xC0+i,GROW)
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
        ch(i<<1,m-w-4,q-12,c,1); ch((i<<1)+1,m+w-4,q-12,c,1)
    fl=2
def race_sum(): i=step&3; sum(x[i]); sum(y[i]); sum(vx[i])
'''
CROWD='''
def crowd_in():
    vput(0xA3,0x02)
    for i in down(9): vput(0xC0+i,GROW)
    for i in down(4):
        # sixteen watchers
        d=0x40+(i<<4); b=(i&2)<<5; b=b+((i&1)<<3)+20
        for k in down(4): a=d+(k<<2); vput(a,216); vput(a+1,b+(k<<4)); vput(a+2,0x64); vput(a+3,9)
def crowd_out():
    ready()
    for i in down(CN):
        b=FLY[i&3]-HOPT[h[i]]; a=8+x[i]
        if i<4: d=i<<2; vd[d]=b-2; vd[d+1]=a; vd[d+2]=CCOL[i]
        else:
            c=0x34+((vy[i]>>2)&1)
            ch(i-4,a,b,c,PCOL[i&3])
    fl=2; a=(step>>2)&1
    for i in down(4): shape(i,2+a)
def crowd_sum(): i=step&7; sum(x[i]); sum(y[i]); sum(vx[i])
'''
BATTLE='''
def battle_in():
    vput(0xA3,0x04); px=99; shape(0,4)
    for i in range(1,4): shape(i,4)
def field():
    # the part of the maze round the walker
    a=0; b=0
    if ph[0]>=8: a=7
    if qh[0]>=8: b=8
    if a!=px or b!=py:
        px=a; py=b
        dark()
        for g in down(9):
            q=0
            for i in down(8):
                q=q<<1
                if wall(px+g,py+i): q=q|1
            vput(0xE0+g,q)
        vput(0xA0,GCTL)
def battle_out():
    field(); ready()
    for i in down(4):
        a=ph[i]-px; b=qh[i]-py; d=i<<2
        if a<9 and b<8: a=(a<<4)+(pl[i]>>4)+6; b=(b<<4)+(b<<3)+(ql[i]>>4)+(ql[i]>>5)+18; vd[d]=b; vd[d+1]=a; vd[d+2]=BCOL[i]
        else: vd[d]=0xF8
    for i in down(6):
        # six looks along the way ahead, marked where they end
        a=yaw+i-3; c=asr(SIN[(a&31)+8],3); d=asr(SIN[a&31],3); a=(ph[0]<<4)|(pl[0]>>4); b=(qh[0]<<4)|(ql[0]>>4); w=0
        while w!=20:
            a=a+c; b=b+d; w+=1
            if wall(a>>4,b>>4): break
        rl[i]=w; q=(b>>4)-py
        if (a>>4)-px<9 and q<8: ch(i,a-(px<<4)+4,(q<<4)+(q<<3)+(b&15)+16,0x27,7)
        else: ch(i,0,0xF8,12,0)
    fl=2
def battle_sum(): i=step&3; sum(ql[i]); sum(pl[i]); sum(rl[i])
'''
RESULT='''
def result():
    play=0; vput(0xAA,0); begin(); vput(0xA3,0)
    # the slowest second of each scene in pictures a second
    quad(0,56,30,27,3)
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
    kk=39
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: kk=31
    quad(3,56,150,kk,3)
    for i in down(4): j=kk+i; ch(8+i,64+(i<<4),150,TEXT[j+4],3)
    fl=2; ready(); gc=0x28; vput(0xA0,0x28)
    while 1: pass
'''
def page(names): return "\n".join(fn[n] for n in names)
class P: pass
def part(k):
    m=Mini(None); regs=dict(a="r2",b="r3",i="r4",d="r5",vput_r="r6",vput_v="r7",ch_n="r6",ch_q="r7")
    fixed=["c0","c1","c2","c3","step","play","was","phase","tock","from1","secs","used","barp","barn","last","worst"]
    m.array(vd=64,vmax=4,vlow=4); m.consts(E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255) 
    if k in(0,1,2): m.array(x=[4,4,8][k],y=[4,4,8][k],vx=[4,4,8][k],vy=[4,4,8][k],h=[4,4,8][k])
    if k==0: m.array(dg=8)
    if k==3: m.array(ph=4,pl=4,qh=4,ql=4,way=4,h=4,rl=6)
    m.alias(tick=("31",0),fl=("29",0),gc=("30",0)); m.names.add("ch_p")
    m.consts(FN=4,CN=8,NC=4,NR=3,XL=8,XH=150,XR=127,YH=170,YR=127,HX=8,HY=14,FL=4,CWID=144,SLOW=0,MEET=8,STEP=48,STEPS=STEPS[k%4],TK=TK[k%4],SEC=SEC[k%4],SK=k%4,BARN=STEPS[k%4]//9,NLEN=[6,4,5,6][k%4],GROW=[0,0x08,0x54,0][k%4],GCTL=[0x28,0x28,0x28,0xA8][k%4])
    m.table("NOTE",[0x92,0x49]*0+[0xCC,0xCC,0xAA,0xCC,0xCC,0xF0,0xAA,0xF0,0xCC,0xCC,0xAA,0xCC,0xF0,0xAA,0xCC,0xF0]); m.table("NAME",[CODE[c] for c in ["FLIGHT","RACE","CROWD","BATTLE"][k%4]])
    m.table("PIC",[UF,CA,MN[0]+MN[1],RO][k%4]); m.table("LANE",[-26,0,26,-26])
    m.c=i8048.Cpu({}); m.c.extern=dict(ch=["n","p","q","c","o"],vput=["r","v"],**({"wall":["a","b"]} if k==3 else {}))
    if k==3: m.names|={"wall"}; m.var("wall_a","wall_b")
    src=page(["seed","rnd","sum"])+COMMON+RUN.replace("SCN",["fly","race","crowd","battle"][k%4])
    for a,b in (("shape(i,0)","shape(i,0)"),): pass
    if k==0: src+=page(["fly_start","fly_step"])+FLY+TITLE+RESULT
    if k==1: src+=page(["race_start","race_step"])+RACE+MUL
    if k==2: src+=page(["crowd_start","crowd_step"])+CROWD
    if k==3: src+=page(["go","battle_start","battle_step"])+BATTLE
    T=""; 
    if k==0: m.table("TEXT",[CODE[c] for c in "OYSY"+"DSE2"+"4 E "+"2SC "+"BENCHMARK 1"+"FPS "+"RGT "+"IH  "+"WOG "+"RN  "]); m.table("SIN",[63*math.sin(a*math.pi/16) for a in range(32)]); m.table("HEX",[CODE[c] for c in "0123456789ABCDEF"]); m.table("SECT",SEC); m.table("GP",[0x30,0x50,0x90,0xA0]); m.table("SCOL",[0x18,0x08,0x18,0x28]); m.table("FCOL",[1,7,3])
    if k==1:
        z=[max(4,i*4) for i in range(64)]; yy=[min(216,round(84+132*(1-v/256)**2)) for v in z]
        m.table("RY",yy); m.table("RW",[min(70,round((v-84)*.5+4)) for v in yy]); m.table("RB",[min(120,(i*i)//22) for i in range(64)]); m.table("CCOL",[8,24,56,40])
    if k==2: m.table("CCOL",[8,24,56,40]); m.table("PCOL",[7,3,1,5]); m.table("HOPT",[0,4,8,10,12,14,16,16,16,16,14,12,10,8,4,2]); m.table("FLY",[56,104,152,200])
    if k==3: m.table("SIN",[63*math.sin(a*math.pi/16) for a in range(40)]); m.table("BCOL",[56,8,24,40])
    src=src.replace("shape(i,1)","shape(i,0)").replace("shape(i,2+a)","shape(i,a)").replace("shape(0,4)","shape(0,0)").replace("shape(i,4)","shape(i,0)")
    src+="\ndef main():\n"+("    if phase!=0: result()\n    title()\n" if k==0 else "")+"    scene()\n    asm('mov a,#$%02X\\njmp swb')\n"%(0xAC|(3-(k+1)%4) if k<3 else 0xAF)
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
bits:	db 1,2,4,8,16,32,64,128
	room 1
'''%tuple("" if w.get(n)=="i" else "x" for n in("wall_b","wall_a","wall_a")); m2.tab["maze"]=[sum(1<<i for i in range(8) if MAZE[y*16+x*8+i]) for y in range(16) for x in range(2)]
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
