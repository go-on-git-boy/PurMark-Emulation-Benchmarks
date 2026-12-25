# make.py OUT.lda [-DTIMES ..] : compiles small.c and plat.c, puts everything together and writes a paper tape for the absolute loader
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); F=lambda n:[p for p in (H+"/"+n,H+"/../"+n) if os.path.exists(p)][0]; K,C,E=F("commonvm"),F("common"),F("common80"); sys.path.insert(0,K)
import c16,gen11,asm11
c=c16.dead(c16.compile([C+"/small.c",H+"/plat.c"],defs=[a[2:] for a in sys.argv[2:] if a[:2]=="-D"],inc=[H,K,C,E])); print("own routines",c.native)
o=[open(H+"/start.asm").read(),gen11.gen(c.code)]
for a,v in c.data: o+=["\tEVEN","v."+a+":"]+[("\tDB\t" if v[0][0]=="b" else "\tDW\t")+",".join(str(x&(255 if v[0][0]=="b" else 65535)) for _,x in v[i:i+20]) for i in range(0,len(v),20)]
o+=["\tEVEN","VARS:"]
for a,z in c.bss: o+=["\tEVEN",f"v.{a}:\tDS\t{z}"]
o+=["\tEVEN","VARSEND:","QUEUE:\tDS\t1024","END:"]
M,S=asm11.assemble("\n".join(o)); a=sorted(M); b=bytearray(); print("program",len(a),"of",0xE000,"ends",hex(S["END"])); assert S["END"]<0xE000
def block(at,d): h=bytes([1,0,(len(d)+6)&255,len(d)+6>>8,at&255,at>>8])+d; return h+bytes([-sum(h)&255])
i=0
while i<len(a):
    j=i
    while j<len(a) and a[j]==a[i]+j-i and j-i<256: j+=1
    b+=block(a[i],bytes(M[x] for x in a[i:j]))+bytes(8); i=j
b+=block(S["START"],b""); open(sys.argv[1],"wb").write(bytes(16)+b)
if os.environ.get("MAP"): open(os.environ["MAP"],"w").write("".join(f"{v:08X}  {"_" if k[0]=="v" else "f."}{k[2:]}\n" for k,v in S.items() if k[:2] in ("v.","f.")))
