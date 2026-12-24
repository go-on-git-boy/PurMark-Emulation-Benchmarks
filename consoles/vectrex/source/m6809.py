# m6809.py: the 6809 for asm.py and mini.py
from asm import Err
import re
INH=dict(nop=0x12,sync=0x13,daa=0x19,sex=0x1D,rts=0x39,abx=0x3A,rti=0x3B,mul=0x3D,nega=0x40,coma=0x43,lsra=0x44,rora=0x46,asra=0x47,asla=0x48,lsla=0x48,rola=0x49,deca=0x4A,inca=0x4C,tsta=0x4D,clra=0x4F,negb=0x50,comb=0x53,lsrb=0x54,rorb=0x56,asrb=0x57,aslb=0x58,lslb=0x58,rolb=0x59,decb=0x5A,incb=0x5C,tstb=0x5D,clrb=0x5F)
MEM=dict(neg=0,com=3,lsr=4,ror=6,asr=7,asl=8,lsl=8,rol=9,dec=0xA,inc=0xC,tst=0xD,jmp=0xE,clr=0xF)
ACC={}
for i,n in enumerate(("sub","cmp","sbc",None,"and","bit","ld","st","eor","adc","or","add")):
    if n: ACC[n+"a"]=0x80+i; ACC[n+"b"]=0xC0+i
W=dict(subd=(0,0x83),addd=(0,0xC3),cmpx=(0,0x8C),ldx=(0,0x8E),stx=(0,0x8F),ldd=(0,0xCC),std=(0,0xCD),ldu=(0,0xCE),stu=(0,0xCF),jsr=(0,0x8D),cmpd=(0x10,0x83),cmpy=(0x10,0x8C),ldy=(0x10,0x8E),sty=(0x10,0x8F),lds=(0x10,0xCE),sts=(0x10,0xCF),cmpu=(0x11,0x83),cmps=(0x11,0x8C))
BR=dict(bra=0x20,brn=0x21,bhi=0x22,bls=0x23,bcc=0x24,bhs=0x24,bcs=0x25,blo=0x25,bne=0x26,beq=0x27,bvc=0x28,bvs=0x29,bpl=0x2A,bmi=0x2B,bge=0x2C,blt=0x2D,bgt=0x2E,ble=0x2F)
RG=dict(d=0,x=1,y=2,u=3,s=4,pc=5,a=8,b=9,cc=10,dp=11); PS=dict(cc=1,a=2,b=4,d=6,dp=8,x=16,y=32,u=64,s=64,pc=128); IX=dict(x=0,y=0x20,u=0x40,s=0x60)
LEA=dict(leax=0x30,leay=0x31,leas=0x32,leau=0x33)
DP=[0xC8]
def idx(a,ev):
    o,r=a; r=r.lower(); o=o.strip()
    m=re.match(r"^(-{0,2})([xyus])(\+{0,2})$",r); assert m,(a,)
    b=IX[m.group(2)]
    if m.group(3): return [0x80|b|(0 if len(m.group(3))==1 else 1)]
    if m.group(1): return [0x80|b|(2 if len(m.group(1))==1 else 3)]
    if o=="": return [0x84|b]
    if o.lower() in "abd": return [0x80|b|dict(a=6,b=5,d=11)[o.lower()]]
    v=ev(o); v=v-65536 if v>32767 else v
    if -16<=v<16 and v!=0: return [b|(v&31)]
    if v==0: return [0x84|b]
    if -128<=v<128: return [0x88|b,v]
    return [0x89|b,v>>8,v]
def enc(op,a,pc,ev,long):
    if op=='setdp': DP[0]=ev(a[0]); return []
    if op in INH and not a: return [INH[op]]
    if op in BR or (op[0]=="l" and op[1:] in BR):
        if op not in BR: op=op[1:]; long=True
        c=BR[op]; d=ev(a[0])-(pc+2)
        if not long:
            if -128<=d<128: return [c,d]
            raise Err("long")
        if c==0x20: d=ev(a[0])-(pc+3); return [0x16,d>>8,d]
        d=ev(a[0])-(pc+4); return [0x10,c,d>>8,d]
    if op in("bsr","lbsr"): 
        d=ev(a[0])-(pc+2)
        if op=="bsr" and not long:
            if -128<=d<128: return [0x8D,d]
            raise Err("long")
        d=ev(a[0])-(pc+3); return [0x17,d>>8,d]
    if op in("tfr","exg"): return [0x1F if op=="tfr" else 0x1E,RG[a[0].lower()]<<4|RG[a[1].lower()]]
    if op in("pshs","puls","pshu","pulu"): return [dict(pshs=0x34,puls=0x35,pshu=0x36,pulu=0x37)[op],sum({PS[x.lower()] for x in a})]
    if op in("andcc","orcc"): return [0x1C if op=="andcc" else 0x1A,ev(a[0][1:])]
    if op in LEA: return [LEA[op]]+idx(a,ev)
    if op in MEM:
        c=MEM[op]
        if len(a)==2: return [0x60|c]+idx(a,ev)
        v=ev(a[0].lstrip("<>"))
        if v>>8==DP[0] and op!="jmp": return [c,v]
        return [0x70|c,v>>8,v]
    if op in ACC or op in W:
        pre,c=W[op] if op in W else (0,ACC[op]); p=[pre] if pre else []
        if len(a)==1 and a[0][0]=="#":
            v=ev(a[0][1:]); return p+[c]+([v>>8,v] if op in W else [v])
        if len(a)==2: return p+[c|0x20]+idx(a,ev)
        v=ev(a[0].lstrip("<>"))
        if v>>8==DP[0] and op!="jsr": return p+[c|0x10,v]
        return p+[c|0x30,v>>8,v]
    raise Err("unknown "+op)
class Cpu:
    extern={}
    N={"+":"adda","-":"suba","&":"anda","|":"ora","^":"eora"}
    def q(s,q): return f"#{q[1]}" if q[0]=="#" else q[1]
    def ld(s,m,q): m.e("\tclra" if q==("#",0) else f"\tlda {s.q(q)}")
    def st(s,m,v): m.e(f"\tsta {v}")
    def op(s,m,o,q): m.e(f"\t{s.N[o]} {s.q(q)}")
    def neg(s,m): m.e("\tnega")
    def shift(s,m,k):
        for _ in range(abs(k)): m.e("\tasla" if k>0 else "\tlsra")
    def asr(s,m,k):
        for _ in range(k): m.e("\tasra")
    def lda(s,m,n): m.e(f"\tldx #{n}\n\ttfr a,b\n\tabx\n\tlda ,x")
    ldt=lda
    def sta(s,m,n,k): m.e(f"\tldx #{n}\n\ttfr a,b\n\tabx\n\tlda {k}\n\tsta ,x")
    def br(s,m,k,q,l):
        m.e("\ttsta" if q==("#",0) and k in("eq","ne") else f"\tcmpa {s.q(q)}"); m.e(f"\t{dict(eq='beq',ne='bne',lt='blo',ge='bhs')[k]} {l}")
    def brn(s,m,w,l): m.e(f"\ttsta\n\t{'bmi' if w else 'bpl'} {l}")
    def jmp(s,m,l): m.e(f"\tbra {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f"{n}:")
    def call(s,m,n): m.e(f"\tbsr {n}")
    def ret(s,m): m.e("\trts")
    def inc(s,m,n,up): m.e(f"\t{'inc' if up else 'dec'} {n}")
    def loopdown(s,m,i,l): m.e(f"\tdec {i}\n\tlda {i}\n\tcmpa #255\n\tbne {l}")
    def add2(s,m,ah,al,bh,bl): m.e(f"\tlda {al}\n\tadda {bl}\n\tsta {al}\n\tlda {ah}\n\tadca {bh}\n\tsta {ah}")
    def ldi(s,m,n,q): m.e(f"\tldx #{n}\n\tldb {s.q(q)}\n\tabx\n\tlda ,x")
    def sti(s,m,n,q): m.e(f"\tldx #{n}\n\tldb {s.q(q)}\n\tabx\n\tsta ,x")
