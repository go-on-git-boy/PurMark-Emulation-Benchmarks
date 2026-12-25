#!/usr/bin/env python3
# firmware.py OUT.zip : a control program of our own for the processor of the Xerox Alto II, written from the description of the hardware. It runs the instructions of the Alto,
# shows the list of display control blocks (half resolution only, address of the first block in memory word 420 octal) and counts the clock (word 430 octal and register 37).
# At the start it waits for a program from outside at 120000 octal, puts it to its place and starts it at 400 octal. Not included: disk, network, cursor, DIV, CYCLE, BITBLT, full resolution.
import sys,zipfile
AC0,AC1,AC2,AC3=3,2,1,0; TMP,SAD,PC,IPC,CNT,TM2=4,5,6,7,8,9
CBA,AECL,SLC,HTAB,DWA,CLK=0o22,0o23,0o24,0o26,0o30,0o37
# ALU: bus, T, bus|T, bus&T, bus^T, bus+1, bus-1, bus+T, bus-T, bus-T-1, bus+T+1, bus+skip, bus&T (T from ALU), bus&~T
BUS,TT,OR,AND,XOR,INC,DEC,ADD,SUB,SUB1,ADD1,SKP,ANDT,ANT=range(14)
R,LD,NONE,_,_,MD,_,DISP=range(8)
F1=dict(nop=0,mar=1,task=2,block=3,lsh=4,rsh=5,lcy=6,const=7)
F2=dict(nop=0,bus0=1,shneg=2,sh0=3,bus=4,cy=5,md=6,const=7, odd=8,magic=9,dns=10,acd=11,ir=12,idisp=13,acs=14, ddr=8,mode=9)
# constants: number -> place; places with source 4 to 7 also mask the bus, so only 0 to 3 are used
CONST={}; MASK17=0o17
def const(v):
    if v not in CONST: n=len(CONST); CONST[v]=(n//4)*8+n%4
    return CONST[v]
code=[]
def u(name="",reg=0,bs=NONE,alu=BUS,f1="nop",f2="nop",T=0,L=0,to=None,c=None):
    if c is not None:
        p=const(c); reg=p>>3; bs=p&7
        if f1=="nop": f1="const"
        else: assert f2=="nop"; f2="const"
    code.append(dict(name=name,w=reg<<27|alu<<23|bs<<20|F1[f1]<<16|F2[f2]<<12|T<<11|L<<10,to=to))
# ---- start
u("t0",to="first"); u("first",c=0o177026,f1="mar"); u()        # "first" is at the last place: whatever is still in the condition of the last run cannot change it
p=const(0o177775); u(reg=p>>3,bs=p&7,f1="const",f2="md")        # no correction of memory errors
# the program comes from outside into the upper half of the memory: blocks of (place, number of words, words), every word in a pair with a second one that keeps the check bits quiet
SRC=8
u("w0",c=0o400,L=1); u(reg=PC,bs=LD); u(c=0o120000,L=1); u(reg=SRC,bs=LD)
u("w1",SRC,R,f1="mar"); u(bs=MD,f2="bus0",f1="task"); u(to="w."); u("w.0",to="b1"); u("w.1",to="w1")
u("b1",SRC,R,f1="mar"); u(c=2,T=1); u("",SRC,R,ADD,L=1); u("",SRC,LD); u("",bs=MD,L=1); u("",AC1,LD,f2="sh0"); u("",SRC,R,f1="mar",to="B.")
u("B.1",to="S0"); u("B.0",c=2,T=1); u("",SRC,R,ADD,L=1); u("",SRC,LD); u("",bs=MD,L=1); u("",AC3,LD)
u("b2",SRC,R,f1="mar"); u(c=2,T=1); u("",SRC,R,ADD,L=1); u("",SRC,LD); u("",bs=MD,L=1); u("",TMP,LD)
u("",AC1,R,f1="mar"); u("",AC1,R,INC,L=1); u("",TMP,R,f2="md"); u("",AC1,LD); u("",AC3,R,DEC,L=1); u("",AC3,LD,f2="sh0",f1="task"); u("",to="U."); u("U.0",to="b2"); u("U.1",to="b1")
# ---- one instruction
u("S0",PC,R,SKP,f1="mar",L=1,T=1); u("",IPC,LD,ADD1,L=1); u("",PC,LD); u("",bs=MD,f2="ir"); u("",0,DISP,AND,T=1,to="D.")
for i in(0,1):
    n="I1" if i else "M1"
    u(f"D.{i*4}",alu=TT,f1="mar",L=1,to=n)
    for k,r in((1,IPC),(2,AC2),(3,AC3)): u(f"D.{i*4+k}",r,R,ADD,f1="mar",L=1,to=n)
u("I1",bs=MD,f1="task",L=1); u("",SAD,LD); u("",SAD,R,f1="mar",L=1)
u("M1",SAD,LD,f2="idisp"); u("",0,R,f2="acd",L=1,to="G.")
u("G.0",SAD,R,f1="task",L=1); u("",PC,LD,to="S0")
u("G.1",PC,R,L=1); u("",AC3,LD,to="G.0")
u("G.2",bs=MD,alu=INC,L=1); u("z1",TMP,LD,f2="sh0"); u("",SAD,R,f1="mar",to="Z.")
u("G.3",bs=MD,alu=DEC,L=1,to="z1")
u("Z.0",f1="task"); u("",TMP,R,f2="md",to="S0")
u("Z.1",PC,R,INC,L=1); u("",TMP,R,f2="md",f1="task"); u("",PC,LD,to="S0")
u("G.4",bs=MD,f1="task",L=1); u("",0,LD,f2="acd",to="S0")
u("G.5",TMP,LD,f1="task"); u("",TMP,R,f2="md",to="S0")
u("G.6",0o17,DISP,f2="bus"); u("",to="X."); u("G.7",to="S0")
# ---- arithmetic
def arith(n,**k): u(f"D.{8+n}",0,R,f2="acs",T=1,alu=AND); k.setdefault("f1","task"); u("",L=1,to="N.",**k)
arith(0,alu=ANT,c=0o177777); arith(1,alu=SUB,c=0); arith(2,alu=TT); arith(3,alu=ADD1,c=0)
for n,a in((4,SUB1),(5,SUB),(6,ADD),(7,AND)): arith(n,alu=a,bs=R,f2="acd")
for n,f in enumerate(("lcy","rsh","lsh","nop")): u(f"N.{n}",0,LD,f1=f,f2="dns",to="S0")
# ---- special instructions: 0 MUL, 3 RCLK, 5 BLT, 6 BLKS
u("X.0",c=16,L=1); u("",CNT,LD)
u("m1",AC2,R,T=1); u("",AC1,R,f2="odd"); u("",AC0,R,L=1,to="P."); u("P.0",to="q1"); u("P.1",AC0,R,ADD,L=1)
u("q1",TMP,LD,f2="cy"); u("",TMP,R,T=1,to="Q.")
for i in(0,1):
    u(f"Q.{i}",AC1,R,L=1); u("",AC1,LD,f1="rsh",f2="magic"); u("",c=i,T=1); u("",TMP,R,L=1); u("",AC0,LD,f1="rsh",f2="magic",to="q5")
u("q5",CNT,R,DEC,L=1); u("",CNT,LD,f2="sh0",f1="task"); u("",to="Y."); u("Y.0",to="m1"); u("Y.1",to="S0")
u("X.3",c=0o430,f1="mar"); u("",CLK,R,L=1); u("",AC1,LD); u("",bs=MD,L=1,f1="task"); u("",AC0,LD,to="S0")
u("X.6",AC1,R,T=1); u("",AC3,R,ADD1,f1="mar"); u("",AC3,R,INC,L=1); u("",AC3,LD,f2="sh0"); u("",AC0,R,f2="md",f1="task",to="K."); u("K.0",to="X.6"); u("K.1",to="S0")
u("X.5",AC0,R,INC,f1="mar",L=1); u("",AC0,LD); u("",bs=MD,L=1); u("",TMP,LD); u("",AC1,R,T=1); u("",AC3,R,ADD1,f1="mar"); u("",AC3,R,INC,L=1); u("",AC3,LD,f2="sh0"); u("",TMP,R,f2="md",f1="task",to="J."); u("J.0",to="X.5"); u("J.1",to="S0")
for n in(1,2,4)+tuple(range(7,16)): u(f"X.{n}",to="S0")
# ---- clock (woken twice in each line)
u("t8",c=32,T=1); u("",CLK,R,ADD,L=1); u("",CLK,LD,f2="cy"); u("",to="C."); u("C.0",f1="task"); u("",to="t8")
u("C.1",c=0o430,f1="mar"); u("",bs=MD,alu=INC,L=1); u("",TM2,LD); u("",c=0o430,f1="mar"); u(); u("",TM2,R,f2="md",f1="task"); u("",to="t8")
# ---- picture: start of a field, start of a line, words of a line, cursor (not used)
u("t12",c=0o421,L=1); u("",CBA,LD,L=1); u("",SLC,LD,f1="task"); u("",to="t12")
u("t11",SLC,R,DEC,f2="bus0",L=1); u("",SLC,LD,to="H.")
u("H.0",CBA,R,f1="mar"); u("",bs=MD,f2="mode",T=1,L=1); u("",c=0o37400,alu=AND,L=1,to="W.")
u("W.0",HTAB,LD,f1="lcy",to="w2"); u("W.1",HTAB,LD,f1="lcy"); u("w2",c=0o377,alu=AND,L=1); u("",AECL,LD,f1="task"); u("",to="t11")
u("H.1",CBA,R,DEC,f1="mar"); u("",bs=MD,f2="bus0",T=1,L=1); u("",c=0,alu=ADD1,L=1,to="E.")
u("E.0",CBA,LD); u("",c=2,alu=ADD,f1="mar"); u("",bs=MD,L=1); u("",bs=MD,alu=DEC,T=1); u("",DWA,LD,TT,L=1); u("",SLC,LD,to="H.0")
u("E.1",f1="block"); u("",f1="task"); u("",to="t11")
u("t9",HTAB,R,DEC,f2="bus0",L=1); u("",to="T."); u("T.0",HTAB,LD,f2="ddr",f1="task"); u("",to="t9")
for n in("T.1","V.0"):
    u(n,DWA,R,f1="mar",T=1,to="v2")
u("v2",c=2,alu=ADD,T=1,L=1); u("",DWA,LD); u("",AECL,R,SUB,L=1); u("",bs=MD,f2="ddr"); u("",bs=MD,f2="ddr"); u("",AECL,LD,f2="sh0",f1="task"); u("",to="V.")
u("V.1",f1="block"); u("",f1="task"); u("",to="t9")
for t in(1,2,3,4,5,6,7,10,13,14,15): u(f"t{t}",f1="block"); u("",f1="task"); u("",to=f"t{t}")
# ---- places: groups that are chosen by a condition start at a multiple of their size
at={}; used=set(); groups={}
for i,x in enumerate(code):
    n=x["name"]
    if n[:1]=="t" and n[1:].isdigit(): at[i]=int(n[1:])
    elif n=="first": at[i]=1023
    elif "." in n: groups.setdefault(n.split(".")[0]+".",{})[int(n.split(".")[1])]=i
used=set(at.values())|set(range(16)); base={}
for g,m in sorted(groups.items(),key=lambda q:-len(q[1])):
    z=1
    while z<len(m): z*=2
    b=next(b for b in range(16,1024,z) if not any(b+k in used for k in range(z))); base[g]=b
    for k,i in m.items(): at[i]=b+k
    used|=set(range(b,b+z))
free=(a for a in range(16,1024) if a not in used)
for i in range(len(code)):
    if i not in at: at[i]=next(free)
name={x["name"]:at[i] for i,x in enumerate(code) if x["name"]}; name.update(base)
rom=[0x00200000]*2048        # does nothing, goes on at 0
for i,x in enumerate(code):
    n=name[x["to"]] if x["to"] else at[i+1]; rom[at[i]]=x["w"]|n
rev=lambda v,n: int(f"{v:0{n}b}"[::-1],2)
F={}
def words(names,page):
    for s,n in enumerate(names): F[n]=bytes((rom[page*1024+(a^1023)]>>(28-4*s)&15)^(15,15,15,7,7,11,15,15)[s] for a in range(1024))
words(["55x.3","64x.3","65x.3","63x.3","53x.3","60x.3","61x.3","62x.3"],0); words(["xm51.u54","xm51.u74","xm51.u75","xm51.u73","xm51.u52","xm51.u70","xm51.u71","xm51.u72"],1)
C=[0xFFFF]*256
for v,p in CONST.items(): assert p&4==0; C[p]=v
C[0o17*8+7]=0o17
cm=[3,2,1,4,5,6,7,0]; mp=lambda s: sum(1<<cm[i] for i in range(8) if s>>i&1)
for s,n in enumerate(("madr.a6","madr.a5","madr.a4","madr.a3")): F[n]=bytes(rev(C[mp(a)]>>4*s&15,4)^15 for a in range(256))
kind=[0]*256
for a in range(128): kind[128+a]=(a>>3&3) if a>>5==0 else 4 if a>>5==1 else 5 if a>>5==2 else 6
f=[0]*256
for a in range(256): f[rev(a,8)^255]=kind[a]^15
F["2kctl.u3"]=bytes(f); F["2kctl.u38"]=bytes([(t^15)<<4|(t^15) for t in range(16)]*2); F["2kctl.u76"]=bytes(256)
#     S3-0,M,carry (1 = none),T from ALU
A=[(15,1,1,1),(10,1,1,0),(14,1,1,1),(11,1,1,0),(6,1,1,0),(0,0,0,1),(15,0,1,1),(9,0,1,0),(6,0,0,0),(6,0,1,0),(9,0,0,1),(0,0,1,1),(11,1,1,1),(7,1,1,0),(15,1,1,1),(15,1,1,1)]
alu=[]
for skip in(0,1):
    for i,(s,m,ci,t) in enumerate(A):
        if i==SKP and skip: ci=0
        alu.append((s<<4|m<<3|ci<<2|t<<1)^0o372)
F["alu.a10"]=bytes(alu)
occ=lambda a:((a&15)-(a>>4))&15; f=[0]*256
for a in range(256): f[rev(a,8)]=(8 if occ(a) else 0)|(2 if occ(a)<12 else 0)
F["displ.a38"]=bytes(f)
line=[]
for s in range(32):        # one line = 32 steps: next step, retrace at the end of the line and the start of the next one
    n=(s&15)+1&15; v=n<<2
    if s in(0,1,2,3,30,31): v|=1
    if s in(0,1,31): v|=2
    if s==30: v|=64
    if s&15==15: v|=128
    line.append(v)
F["displ.a63"]=bytes(line)
F["displ.a66"]=bytes((0 if 8<=a<24 else 1)|(0 if 160<=a<176 else 2)|(0 if a<66 else 4)|(0 if 150<=a<216 else 8) for a in range(256))
for n in("xm654.41","xm674.41","xm675.41","xm673.41","xm652.41","xm670.41","xm671.41","xm672.41"): F[n]=bytes([255])*1024
for n in("3kcram.a37","madr.a32","madr.a64","madr.a65","madr.a90","madr.a91","enet.a41","enet.a42","enet.a49"): F[n]=bytes(256)
if __name__=="__main__":
    with zipfile.ZipFile(sys.argv[1],"w",zipfile.ZIP_DEFLATED) as z:
        for n,b in sorted(F.items()): z.writestr(zipfile.ZipInfo(n,(2026,12,25,0,0,0)),b)
    print(len(code),"steps,",len(CONST),"constants")
