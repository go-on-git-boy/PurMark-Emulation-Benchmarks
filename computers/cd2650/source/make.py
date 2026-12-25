# make.py OUT.pgm [-DTIMES ..] : compiles small.c and plat.c and puts everything together
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); K=[p for p in (H+"/commonvm",H+"/../commonvm") if os.path.exists(p)][0]; C=[p for p in (H+"/common",H+"/../common") if os.path.exists(p)][0]; sys.path.insert(0,K)
import c16,gen2650,asm2650
D=[a[2:] for a in sys.argv[2:] if a[:2]=="-D"]
c=c16.dead(c16.compile([C+"/small.c",H+"/plat.c"],defs=D,inc=[H,K,C]+[p for p in (H+"/common80",H+"/../common80") if os.path.exists(p)])); print("own routines",c.native)
fs=[]
for x in c.code:
    if x[0]=="func": fs.append([])
    fs[-1].append(x)
import draw2650
own=["HIGH_\tEQU 42\nSCREEN_\tEQU 0x1000"]+[open(f).read() for f in (H+"/start.asm",K+"/help2650.asm",K+"/draw2650.asm")]+[draw2650.tables(42)]
def build(split):
    o=["\tORG\t0x2000"]+own; g=gen2650.Gen(c,2); g.direct=False; tail=[]
    # page 2 (2000) = the variables and what fits, page 1 and 3 the rest
    out={}; n=0
    for p in (2,3,4):
        g.page=p; g.direct=p==2; g.o=[]; g.n=0
        if n<len(fs):
            while n<len(fs):
                k=(len(g.o),g.n,dict(g.pool),g.k); g.run(fs[n])
                if g.n+2*len(g.pool)+2>split[p]: g.o=g.o[:k[0]]; g.n=k[1]; g.pool=k[2]; break
                n+=1
        out[p]=g.o+g.endpage()
    assert n==len(fs),("no room",n,len(fs))
    o+=out[2]
    for a,v in c.data: 
        o.append("v."+a+":"); o+=["\tDB\t"+",".join(str(x&255) for _,x in v[i:i+20]) if v[0][0]=="b" else "\tDW\t"+",".join(str(x&65535) for _,x in v[i:i+20]) for i in range(0,len(v),20)]
    b=[(a,z) for a,z in c.bss]; big=[x for x in b if x[1]>200]; 
    o+=["END2:","VARS:"]+[f"{t}:\tDS\t2" for t in sorted(g.tmp)]+[f"v.{a}:\tDS\t{z}" for a,z in b if z<=200]+["VARSEND:","\tORG\t0x3D00","BIG:","v.buf:\tDS\t384","v.old_:\tDS\t384"]
    o+=["\tORG\t0x4000"]+out[3]+["END3:","\tORG\t0x6000"]+out[4]+["END4:"]
    return "\n".join(o)
A=0; good=None
while 1:        # as much as possible into the first page
    try: M,S=asm2650.assemble(build({2:A,3:7900,4:7900}))
    except SystemExit:
        if good: break
        raise
    if S["VARSEND"]>S["BIG"]: break
    good=(M,S); A+=200
M,S=good; f=bytearray(0x8000); end=max(M)+1
for a,v in M.items(): f[a]=v
f[0]=0x40; f[1]=0x20; f[2]=0
open(sys.argv[1],"wb").write(f[:end]); print("program",len([a for a in M]),"of",28*1024,"ends",{k:hex(v) for k,v in S.items() if k[:3] in("END","BIG") or k[:4]=="VARS"})
if os.environ.get("MAP"): open(os.environ["MAP"],"w").write("".join(f"{v:08X}  _{k[2:]}\n" for k,v in S.items() if k[:2]=="v."))
