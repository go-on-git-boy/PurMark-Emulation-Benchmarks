# build.py CARTRIDGE STARTFILE : the whole game. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, cp1610.py) are here
import sys,io,zipfile
import cp1610
from mini import Mini
from asm import assemble
from font import FONT
from peep import peep,regs,last
EXP=int(open("check.txt").read(),16)
class Cpu(cp1610.Cpu):          # the console's memory has 8 bits, so a way back goes on the stack in two halves
    def func(s,m,n): s.dirty=False; m.e(f"{n}:\tmovr r5,r1\n\tpshr r1\n\tswap r1\n\tpshr r1")
    def st(s,m,v): m.e(f"\tmvo r0,{v}"+("\t; more than 8 bits" if s.dirty else "")); s.dirty=False
    def ret(s,m): s.clean(m); m.e("\tj back")
m=Mini(Cpu())
STEPS=[226,112,133,255]; FPS=[22,11,13,25] # steps in a second, by the clock of the emulator
N=9; W=13
m.consts(N=N,W=W,WHITE=0xC0)
for n,l in (("le",72),("ri",78)): m.names.add(n); m.arr[n]=l
m.names.add("snd"); m.names.add("snd0")
m.array(ck=4,x=N,y=N,vx=N,vy=N,h=W)
m.table("STEPS",STEPS); m.table("FPS",FPS); m.table("ROW",[W*i for i in range(6)])
TX=["CHAMPION 2711","BENCHMARK 1","FOUR SCENES","46 SECONDS","PRESS NOTHING","VERSION 1","CHECK","RIGHT","DIFFERENT","TAKE THE TIME","46 S IS FULL","GAME","FPS","FLIGHT","RACE","CROWD","BATTLE","TO GO"]
def code(c): return 0 if c==" " else ord(c)&63
t=[]; T=[]
for s in TX:
    k=[code(c) for c in s]+[255]; k+=[0]*(len(k)&1); T.append(len(t)); t+=[a*256+b for a,b in zip(k[::2],k[1::2])]
m.table("TX",T)
# pages: place and text
PG=[(72,0),(85,1),(98,2),(111,3),(124,4),(0,13),(12,14),(24,15),(36,16), (0,11),(6,12),(12,13),(24,14),(36,15),(48,16),(72,5),(85,6),(124,9),(137,10)]
m.table("PLACE",[p for p,_ in PG]); m.table("WHICH",[w for _,w in PG])
# one voice: the chip divides 1962 Hz by the number
TUNE=[8,6,5,4,5,6,8,6, 6,5,4,3,4,5,6,0, 4,4,8,4,4,5,6,8, 3,4,5,6,5,8,12,0]
m.table("TUNE",TUNE); m.table("EX",[EXP>>24,EXP>>16,EXP>>8,EXP])
m.code('''
def rnd():
    rx+=1; ra=ra^rc^rx; rb=rb+ra; rc=(rc+(rb>>1))^ra
    return rc
def sum(a):
    ck[0]=((ck[0]<<1)+(ck[0]>>7))^a; ck[1]=ck[1]+ck[0]; ck[2]=((ck[2]<<1)+(ck[2]>>7))^ck[1]; ck[3]=ck[3]+ck[2]
def text(p,t):
    # places from 0 on are the left side, from 72 on the right side. Two letters in a word
    asm("""mvi text_t,r1
    addi #TX,r1
    mvi@ r1,r1
    addi #LET,r1
    mvi text_p,r2
    @1: mvi@ r1,r0
    swap r0
    jsr r5,put
    mvi@ r1,r0
    incr r1
    jsr r5,put
    b @1
    @2: """)
def page(a,b):
    for q in range(a,b): text(PLACE[q],WHICH[q])
def empty():
    for i in range(150): le[i]=0
def digit(p,a):
    if a<10: a=a+57
    le[p]=a-9
def number(p,a):
    b=0
    while a>=10: a=a-10; b+=1
    digit(p+1,a); le[p]=0
    if b!=0: digit(p,b)
def hexd(p,a):
    digit(p,a>>4); digit(p+1,a&15)
def flight():
    for i in range(W-1): h[i]=h[i+1]
    if step&1==0: h[W-1]=0-((rnd()&1)<<6)
    for i in down(W): ri[65+i]=WHITE; ri[52+i]=h[i]
    for i in range(N):
        a=ROW[y[i]]; a=a+x[i]; ri[a]=0
        if x[i]+vx[i]>=W: vx[i]=-vx[i]
        x[i]=x[i]+vx[i]
        if (step+i)&3==0:
            if y[i]+vy[i]>=4: vy[i]=-vy[i]
            y[i]=y[i]+vy[i]
        a=ROW[y[i]]; a=a+x[i]; ri[a]=65+i+((i&3)<<4)
    i=step&7; sum(x[i]); sum(y[i]); sum(h[W-1])
def race():
    # the road comes down by one line, its left border is in h
    for i in down(5): h[i+1]=h[i]
    a=rnd()&3
    if a==0 and h[0]!=0: h[0]=h[0]-1
    elif a==1 and h[0]<6: h[0]=h[0]+1
    for i in range(6):
        j=ROW[i]; a=h[i]; b=a+7
        for k in range(W):
            c=0
            if k<a or k>=b:
                c=WHITE
                if (k+k+k+i-step)&7==0: c=28
            ri[j]=c; j+=1
        if (i-step)&1: ri[ROW[i]+a+3]=33-32+72
    for i in range(3):
        if (step+i)&1:
            y[i]=y[i]+1
            if y[i]==6: y[i]=0; x[i]=1+(rnd()&3); vx[i]=1+(rnd()&7)
        a=ROW[y[i]]; b=h[y[i]]; ri[a+b+x[i]]=80+vx[i]
    ri[65+3+h[5]]=65
    sum(h[0]); sum(h[5]); sum(x[step&1]); sum(y[2])
def deal():
    a=rnd()
    return 65+(a&7)+((a&24)<<1)
def crowd():
    # everybody turns to the next colour, some go, some come
    for i in range(78):
        a=ri[i]
        if a==WHITE: ri[i]=64+(i&7)+1
        elif a!=0: ri[i]=64+((a+16)&48)+(a&15)
    for k in range(6):
        a=rnd()&127
        if a<78:
            sum(ri[a])
            if ri[a]==0: ri[a]=WHITE
            elif k==0: ri[a]=0
            else: j=a; ri[j]=deal()
def shot(i):
    # it starts at one of the two armies
    y[i]=rnd()&3; y[i]=y[i]+(i&1)+(i&1)
    if i&1: x[i]=10; vx[i]=255
    else: x[i]=2; vx[i]=1
    vy[i]=28+(rnd()&3)
def battle():
    for i in range(N):
        a=ROW[y[i]]; b=x[i]
        if b>=2 and b<11: ri[a+b]=0
        b=b+vx[i]; x[i]=b
        if b>=2 and b<11: ri[a+b]=vy[i]
        else:
            # it hits a card, which loses one point
            j=a+b; c=ri[j]
            if c==WHITE:
                c=73+((b&8)<<1)
            elif c&15<2: c=WHITE
            else: c=c-1
            ri[j]=c
            if (b==1 or b==11) and rnd()&1: pass
            else: shot(i)
        sum(b)
def start(k):
    empty(); text(0,13+k); text(24,17); ra=k+1; rb=k+8; rc=1; rx=0
    for i in down(W):
        h[i]=0
        if k==1: h[i]=3
    for i in down(N):
        x[i]=rnd()&7; y[i]=rnd()&3; vx[i]=((i&1)<<1)-1; vy[i]=((i&2))-1
    if k==1:
        for i in down(3): y[i]=i+i; x[i]=1+i+i; vx[i]=i+3
    if k==2:
        for i in down(78): ri[i]=deal()
    if k==3:
        for i in down(6):
            a=ROW[i]; ri[a]=66+(rnd()&7); ri[a+1]=70; ri[a+11]=86; ri[a+12]=82+(rnd()&7)
        for i in down(N): shot(i)
def wait(n):
    # about a quarter of a second for each n
    asm("""@1: mvii #4100,r1
    @2: decr r1
    bneq @2
    mvi wait_n,r0
    decr r0
    mvo r0,wait_n
    bneq @1""")
def main():
    empty(); page(0,9)
    for i in down(13): ri[65+i]=65+(i&7)+((i&3)<<4)
    for q in down(16): snd=TUNE[q+q]; wait(1)
    for q in range(4):
        start(q); step=0
        while step!=STEPS[q]:
            number(38,(STEPS[q]-step)>>2)
            # a second voice is not there: every fourth step a low beat
            if step&3==3: snd=31
            else: snd=TUNE[(q<<3)+((step>>1)&7)]
            if q==0: flight()
            elif q==1: race()
            elif q==2: crowd()
            else: battle()
            step+=1
    snd=0; empty(); page(9,19); q=19
    for step in range(4): number(q,FPS[step]); q=q+12
    j=7
    for i in down(4):
        hexd(98+i+i,ck[i])
        if ck[i]!=EX[i]: j=8
    text(111,j)
    while 1: pass
''')
ASM='''
	org $1000
	dis
	mvii #238,sp
	clrr r0
	mvii #151,r4
	mvii #105,r1
@1:	mvo@ r0,r4
	decr r1
	bneq @1
	j main
put:	andi #255,r0		; one letter, 255 = the end
	cmpi #255,r0
	beq back
	mvo@ r0,r2
	incr r2
	jr r5
back:	pulr r1			; the way back in two halves
	swap r1
	add@ sp,r1
	jr r1
le = 0
ri = 72
snd = 150
'''
v=151; ram=""
for n,l in m.vars:
    if n in("le","ri"): continue
    ram+=f"{n} = {v}\n"; v+=l
src=ASM+ram+last(regs(peep(m.text()),dict(i="r3",a="r4",tmp1="r2")))+"LET:\n"+"".join(f"\tdw {x}\n" for x in t)
for n,t in m.tab.items(): src+=f"{n}:\n"+"".join("\tdw "+",".join(map(str,t[i:i+16]))+"\n" for i in range(0,len(t),16))
if v>238: sys.exit(f"memory: {v} of 238")
out,S=assemble(src,cp1610.enc,**cp1610.KW); top=max(out)
if top>=0x1800 or "SIZE" in __import__("os").environ:
    f=sorted((S[n],n) for n in list(m.funcs)+list(m.tab)+["back"]); print([(n,b-a) for (a,n),(b,_) in zip(f,f[1:]+[(top+1,"")])],"%x"%top)
    if top>=0x1800: sys.exit("too large")
b=b"".join(bytes([out.get(a,0)>>8&255,out.get(a,0)&255]) for a in range(0x1000,0x1800)); open(sys.argv[1],"wb").write(b)
# start file: jumps to the cartridge, and our own letters
o2,_=assemble("\torg $800\n\tj $1000\n",cp1610.enc,**cp1610.KW)
e=b"".join(bytes([o2.get(a,0)>>8&255,o2.get(a,0)&255]) for a in range(0x800,0x1000))
z=zipfile.ZipFile(sys.argv[2],"w")
for n,d in (("9501-01009.u2",e),("ay-3-8800-1.bin",FONT)): z.writestr(zipfile.ZipInfo(n,(1980,1,1,0,0,0)),d)
z.close(); print("cartridge",top-0x1000+1,"of 2048 words, memory",v-151,"of 87, scene",S["q"],"step",S["step"])
