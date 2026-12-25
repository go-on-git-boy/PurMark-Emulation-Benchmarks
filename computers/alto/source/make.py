# make.py OUT.bin [-DTIMES ..] : compiles small.c and plat.c and puts everything together. OUT.bin = the memory of the Alto from word 0 on, high byte first
import sys,os,re
H=os.path.dirname(os.path.abspath(__file__)); F=lambda n:[p for p in (H+"/"+n,H+"/../"+n) if os.path.exists(p)][0]; K,C,E=F("commonvm"),F("common"),F("common80"); sys.path[:0]=[K,C]
import c16,genalto,io,contextlib
c=c16.dead(c16.compile([C+"/small.c",H+"/plat.c"],defs=[a[2:] for a in sys.argv[2:] if a[:2]=="-D"],inc=[H,K,C,E],wordsize=1,wrap=True)); print("own routines",c.native)
with contextlib.redirect_stdout(io.StringIO()) as t: import letters8
font=re.search(r"\{(.*)\}",t.getvalue())[1]; font=[int(x) for x in font.split(",")]; assert len(font)==58*8
TOP=0x8000; BITS,ROW,PAGE,BLANK=TOP,TOP+1536,TOP+1536+128,TOP+1536+128+2048; at=BLANK+128
def blocks(l):        # list of (address, words a line, lines): display control blocks, each shows its lines twice
    global at; first=at
    for i,(a,w,n) in enumerate(l): D.extend([at+4 if i<len(l)-1 else 0,0xC000|1<<8|w,a,n]); at+=4
    return first
D=[]; gap=lambda n:(BLANK,2,n)
SCENE=blocks([gap(1)]+[(BITS+y*16,16,1) for y in range(96) for _ in range(4)]+[gap(5),(ROW,16,8)])
PAGES=blocks([gap(50)]+[x for y in range(16) for x in ((PAGE+y*128,16,8),gap(10))][:-1])
o=[open(H+"/start.asm").read(),open(H+"/draw.asm").read(),genalto.gen(c.code)+"\n\tPOOL","v.FONT:\tDW "+",".join(map(str,font)),f"v.LISTS:\tDW {SCENE},{PAGES}","v.listat:\tDW 0x110"]
for a,v in c.data: o+=["v."+a+":"]+["\tDW\t"+",".join(str(x&65535) for _,x in v[i:i+20]) for i in range(0,len(v),20)]
o+=["VARS:"]+[f"v.{a}:\tDS\t{z}" for a,z in sorted(c.bss,key=lambda q:q[1]) if z!=1]+["VARSEND:"]+[f"v.{a}:\tDS\t1" for a,z in c.bss if z==1]
fix=dict(bits=BITS,row=ROW,page=PAGE); t=re.sub(r"\bv\.(bits|row|page)\b",lambda m:str(fix[m[1]]),"\n".join(o))
M,S,note=genalto.assemble(t,0o600); print("program",len(M),"words, ends",hex(S["END"])+",",note); assert S["END"]<TOP
M[0o400]=1<<10|1<<8|1; M[0o401]=S["START"]
for i,v in enumerate(D): M[BLANK+128+i]=v
for i in range(BLANK,BLANK+128): M[i]=0
M[0o420]=PAGES
# The file: blocks for the control program (firmware.py), to be put at 120000 octal in one go from outside, past the check bits of the memory. The Alto repairs single wrong bits when it reads,
# so every word gets a second one with which the pair does not look like one with a single wrong bit
bits=lambda *n: sum(1<<31-x for x in n); par=lambda v: bin(v).count("1")&1
C=[(bits(1,4,8,11,15,19,23,26,30)^bits(0,3,6,10,13,17,21,25,28),32),(bits(2,5,9,12,16,20,24,27,31)^bits(0,3,6,10,13,17,21,25,28),16),(bits(1,2,3,7,8,9,10,14,15)^bits(16,17,22,23,24,25,29,30,31),8),
 (bits(4,5,6,7,8,9,10)^bits(*range(18,26)),4),(bits(11,12,13,14,15,16,17)^bits(*range(18,26)),2),(bits(26,27,28,29,30,31),1)]
check=lambda v: sum(k for m,k in C if par(v&m))        # difference of the check bits from those of an empty pair
QUIET={0,1,2,4,8,16,24,25,26,27,28,30,31,32,39,40,41,42,43,44,46,47,56,57,58,59,60,62,63}        # none of these is a single wrong bit
def pair(w): return next(w.to_bytes(2,"big")+x.to_bytes(2,"big") for x in range(65536) if check(w<<16|x) in QUIET)
PAIR={}; q=lambda w: PAIR.setdefault(w,pair(w)); o=b""; a=sorted(M); i=0
while i<len(a):
    j=i
    while j<len(a) and a[j]-a[i]==j-i: j+=1
    o+=q(a[i])+q(j-i)+b"".join(q(M[x]) for x in a[i:j]); i=j
o+=q(0); assert len(o)//2<=0xFE00-0xA000,len(o)//2
open(sys.argv[1],"wb").write(o); print("file",len(o)//2,"words")
if os.environ.get("MAP"): open(os.environ["MAP"],"w").write("".join(f"{v:08X}  {'_' if k[0]=='v' else 'f.'}{k[2:]}\n" for k,v in S.items() if k[:2] in ("v.","f.")))
