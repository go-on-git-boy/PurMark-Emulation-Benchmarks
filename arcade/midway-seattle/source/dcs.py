# dcs.py OUT : the program of the sound processor (ADSP-2104/2115) on Midway's boards, own work, with a small assembler for the few commands it uses.
# It takes the whole tune and the noise from the main processor once (through the queue between them), keeps them in its own memory and then mixes: the tune runs round, two noises on top
import sys
G=[dict(zip("AX0 AX1 MX0 MX1 AY0 AY1 MY0 MY1 SI SE AR MR0 MR1 MR2 SR0 SR1".split(),range(16))),
   dict(zip("I0 I1 I2 I3 M0 M1 M2 M3 L0 L1 L2 L3".split(),range(12))),dict(zip("I4 I5 I6 I7 M4 M5 M6 M7 L4 L5 L6 L7".split(),range(12))),
   dict(ASTAT=0,MSTAT=1,IMASK=3,ICNTL=4,CNTR=5,TX1=11)]
AX=dict(AX0=0,AX1=1,AR=2,MR0=3,MR1=4,SR0=6,SR1=7); AY=dict(AY0=0,AY1=1,AF=2,none=3); OP=dict(pass_y=16,inc=17,add=19,neg=21,sub=23,dec=24,rsub=25,and_=28,or_=29)
COND=dict(EQ=0,NE=1,GT=2,LE=3,LT=4,GE=5,always=15)
code=[]; labels={}; fix=[]
def where(r):
    for g,d in enumerate(G):
        if r in d: return g,d[r]
def L(n): labels[n]=len(code)
def imm(r,v):
    g,n=where(r); v&=0xFFFF; code.append(0x400000|v<<4|n if g==0 else 0x300000|g<<18|(v&0x3FFF)<<4|n)
def ld(r,a): g,n=where(r); code.append(0x800000|g<<18|a<<4|n)       # r = DM(a)
def st(a,r): g,n=where(r); code.append(0x900000|g<<18|a<<4|n)       # DM(a) = r
def mv(d,s): a,b=where(d); c,e=where(s); code.append(0x0D0000|a<<10|c<<8|b<<4|e)
def alu(op,x,y,cond="always"): code.append(0x220000|0|OP[op]<<13|AY[y]<<11|AX[x]<<8|COND[cond]) if 0 else code.append(0x200000|OP[op]<<13|AY[y]<<11|AX[x]<<8|COND[cond])  # AR = x op y
def mul(x,y): code.append(0x200000|4<<13|dict(MY0=0,MY1=1)[y]<<11|dict(MX0=0,MX1=1)[x]<<8|15)    # MR = x * y, with sign, as fractions
def rd(r,i,m): d2=i>3; code.append(0x600000|d2<<20|where(r)[1]<<4|(i&3)<<2|(m&3))    # r = DM(I,M)
def wr(i,m,r): d2=i>3; code.append(0x680000|d2<<20|where(r)[1]<<4|(i&3)<<2|(m&3))
def jmp(l,cond="always"): fix.append((len(code),l)); code.append(0x180000|COND[cond])
def call(l): fix.append((len(code),l)); code.append(0x1C0000|15)
def ret(): code.append(0x0A000F)
def nop(): code.append(0)
def test(x,mask,y="AY0"): imm(y,mask); alu("and_",x,y)
TUNE_PAGES,LAST=184,0x3700      # 188,160 numbers in pages of 1,024
BUF,NOISE,SILENT=0x1000,0x1800,0x2F80
HALF,PLAY,PAGE,NEXT,TIMES,AT=range(0x3900,0x3906)
jmp("start")
for _ in range(31): code.append(0x0A001F)                            # places for interrupts, none is used
L("start")
imm("IMASK",0); imm("ICNTL",0); imm("MSTAT",8)                      # sums stop at the ends instead of running over
for i in range(8): imm(f"L{i}",0)
for m,v in ((0,0),(1,1),(4,0),(5,1)): imm(f"M{m}",v)
for a,v in ((0x480,0x0800),(0x481,0x0003),(0x482,0),(PLAY,0),(NEXT,0),(PAGE,0),(0x3FFE,0x1249),(0x3FFF,0x0400)): imm("AX0",v); st(a,"AX0")
# the tune
imm("AX1",0); L("page"); st(0x482,"AX1"); imm("I0",0x3400); imm("SR0",1024); L("word"); call("take"); wr(0,1,"SI"); alu("dec" if 0 else "sub","SR0","AY1") if 0 else None
mv("AY1","SR0"); alu("dec","AX0","AY1"); mv("SR0","AR"); jmp("word","NE")
mv("AY1","AX1"); alu("inc","AX0","AY1"); mv("AX1","AR"); imm("AY1",TUNE_PAGES); alu("sub","AX1","AY1"); jmp("page","NE")
# the noise
imm("I0",NOISE); imm("SR0",0x1800); L("word2"); call("take"); wr(0,1,"SI"); mv("AY1","SR0"); alu("dec","AX0","AY1"); mv("SR0","AR"); jmp("word2","NE")
# the queue to the ear: 512 numbers that run round
imm("I0",BUF); imm("SR0",512); imm("AX0",0); L("clear"); wr(0,1,"AX0"); mv("AY1","SR0"); alu("dec","AX0","AY1"); mv("SR0","AR"); jmp("clear","NE")
imm("AX0",0); st(0x482,"AX0"); st(HALF,"AX0"); imm("I3",0x3400); imm("I4",SILENT); imm("I5",SILENT); imm("MY0",0); imm("MY1",0)
imm("I1",BUF+1); imm("L1",512)                                    # the first number has already gone out when the queue starts
for a,v in ((0x3FF1,10),(0x3FF0,15),(0x3FF2,0x7E0F),(0x3FEF,0x0282),(0x3FFF,0x0C00)): imm("AX0",v); st(a,"AX0")     # 16 MHz / 22 / 32 = 22,727 pairs a second
imm("AX0",0); mv("TX1","AX0")
L("main")
ld("AX0",0x403); test("AX0",0x80); jmp("nocommand","EQ")
ld("AX1",0x400); st(0x400,"AX1")                                  # 101 play, 102 be quiet, 2xxx a noise of loudness xxx * 8
test("AX1",0x2000); jmp("noise","NE")
imm("AY0",0x102); alu("sub","AX1","AY0"); jmp("quiet","EQ"); imm("AX0",1); st(PLAY,"AX0"); jmp("nocommand")
L("quiet"); imm("AX0",0); st(PLAY,"AX0"); jmp("nocommand")
L("noise"); test("AX1",0xFFF); mv("AY1","AR"); mv("AX0","AR"); alu("add","AX0","AY1"); mv("AY1","AR"); mv("AX0","AR"); alu("add","AX0","AY1"); mv("AY1","AR"); mv("AX0","AR"); alu("add","AX0","AY1"); mv("SR1","AR")
ld("AX0",NEXT); imm("AY0",1); alu("sub","AX0","AY0"); jmp("second","EQ")
imm("I4",NOISE); mv("MY0","SR1"); st(NEXT,"AY0"); jmp("nocommand")
L("second"); imm("I5",NOISE); mv("MY1","SR1"); imm("AX0",0); st(NEXT,"AX0")
L("nocommand")
mv("AX0","I1"); test("AX0",0x100); mv("AX1","AR"); ld("AY1",HALF); alu("sub","AX1","AY1"); jmp("main","EQ")
st(HALF,"AX1"); imm("AY1",0x100); alu("sub","AX1","AY1"); imm("I2",BUF+0x100); jmp("go","NE"); imm("I2",BUF); L("go")
# a noise that has ended waits in the silence behind it
for i in "I4","I5": mv("AX0",i); imm("AY1",SILENT); alu("sub","AX0","AY1"); jmp("on"+i,"LT"); imm(i,SILENT); L("on"+i)
imm("SR0",64)
L("pair")
ld("AX0",PLAY); alu("add","AX0","none"); jmp("play","NE")
imm("AX0",0)
for _ in range(4): wr(2,1,"AX0")
jmp("next")
L("play")
rd("MX0",4,1); mul("MX0","MY0"); mv("AX0","MR1"); rd("MX1",5,1); mul("MX1","MY1"); mv("AY0","MR1"); alu("add","AX0","AY0"); mv("AY0","AR")
for _ in range(4): rd("AX0",3,1); alu("add","AX0","AY0"); wr(2,1,"AR")
mv("AX0","I3"); ld("AX1",PAGE); imm("AY1",TUNE_PAGES-1); alu("sub","AX1","AY1"); jmp("full","NE"); imm("AY1",LAST); alu("sub","AX0","AY1"); jmp("next","LT"); imm("AR",0); jmp("turn")
L("full"); imm("AY1",0x3800); alu("sub","AX0","AY1"); jmp("next","LT"); mv("AY1","AX1"); alu("inc","AX0","AY1")
L("turn"); st(PAGE,"AR"); st(0x482,"AR"); imm("I3",0x3400)
L("next"); mv("AY1","SR0"); alu("dec","AX0","AY1"); mv("SR0","AR"); jmp("pair","NE"); jmp("main")
L("take"); ld("AX0",0x403); imm("AY0",8); alu("and_","AX0","AY0"); jmp("take","NE"); ld("SI",0x404); ret()
for a,l in fix: code[a]|=labels[l]<<4
assert len(code)<=512
while len(code)%8: code.append(0)
b=bytearray()
for i,c in enumerate(code): b+=bytes((c>>16,c>>8&255,c&255,len(code)//8-1 if i==0 else 0))
if __name__=="__main__": open(sys.argv[1],"wb").write(b); print("sound program",len(code),"words")
