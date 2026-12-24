# lc86k.py: the processor of the Dreamcast's VMU (Sanyo LC86K) for asm.py and mini.py
from asm import Err
SFR=dict(ACC=0x100,PSW=0x101,B=0x102,C=0x103,TRL=0x104,TRH=0x105,SP=0x106,PCON=0x107,IE=0x108,IP=0x109,EXT=0x10D,OCR=0x10E,T0CNT=0x110,T0PRR=0x111,T0LR=0x113,T0HR=0x115,T1CNT=0x118,T1LC=0x11A,T1LR=0x11B,T1HC=0x11C,T1HR=0x11D,MCR=0x120,STAD=0x122,XBNK=0x125,P1=0x144,P1DDR=0x145,P1FCR=0x146,VSEL=0x163,VRMAD1=0x164,VRMAD2=0x165,VTRBF=0x166,BTCR=0x17F)
ALU=dict(add=0x80,addc=0x90,sub=0xA0,subc=0xB0,**{"or":0xD0,"and":0xE0},xor=0xF0,ld=0x00)
ONE=dict(nop=0,mul=0x30,div=0x40,rol=0xE0,rolc=0xF0,ror=0xC0,rorc=0xD0,ldc=0xC1,ret=0xA0,reti=0xB0)
BITS=dict(bp=0x68,bpc=0x48,bn=0x88); SETS=dict(clr1=0xC8,set1=0xE8,not1=0xA8)
def enc(op,a,pc,ev,long):
    def mem(x,base): # a place in memory or, with @, the place that one of the registers R0 to R3 shows
        if x[0]=="@": return [base+4+int(x[2])],None
        v=ev(x); return [base+2+(v>>8&1)],v&255
    def near(l,n): # n: bytes of this instruction
        d=ev(l)-(pc+n)
        if -128<=d<128: return d&255
        raise Err("too far")
    def far(l): v=ev(l); return [0x21,v>>8&255,v&255]
    if op in ONE and not a: return [ONE[op]]
    if op=="ld" and a[0][0]=="#": return [0x23,0,ev(a[0][1:])&255] # there is no short form
    if op in ALU:
        if a[0][0]=="#": return [ALU[op]+1,ev(a[0][1:])&255]
        c,v=mem(a[0],ALU[op]); return c+([] if v is None else [v])
    if op in("st","inc","dec","xch"):
        c,v=mem(a[0],dict(st=0x10,inc=0x60,dec=0x70,xch=0xC0)[op]); return c+([] if v is None else [v])
    if op=="mov": c,v=mem(a[1],0x20); return c+([] if v is None else [v])+[ev(a[0][1:])&255]
    if op in("push","pop"): v=ev(a[0]); return [(0x60 if op=="push" else 0x70)+(v>>8&1),v&255]
    if op in SETS: v=ev(a[0]); return [SETS[op]|(v>>8&1)<<4|ev(a[1]),v&255]
    if op=="call": v=ev(a[0]); return [0x20,v>>8&255,v&255]
    if op=="dbnz": v=ev(a[0]); return [0x52+(v>>8&1),v&255,near(a[1],3)]
    # jumps get longer by themselves where the way is far
    if op=="jmp":
        if not long:
            d=ev(a[0])-(pc+2)
            if -128<=d<128: return [1,d&255]
            raise Err("long")
        return far(a[0])
    if op in("bz","bnz"):
        c=dict(bz=0x80,bnz=0x90)[op]
        if not long:
            try: return [c,near(a[0],2)]
            except Err: raise Err("long")
        return [c^0x10,3]+far(a[0])
    if op in("bp","bn"):
        v=ev(a[0]); c=BITS[op]|(v>>8&1)<<4|ev(a[1])
        if not long:
            try: return [c,v&255,near(a[2],3)]
            except Err: raise Err("long")
        return [c^0xE0,v&255,3]+far(a[2])
    if op in("be","bne"):
        c=dict(be=0x30,bne=0x40)[op]
        def head(c):
            if a[0][0]=="#": return [c+1,ev(a[0][1:])&255]
            v=ev(a[0]); return [c+2+(v>>8&1),v&255]
        if not long:
            try: return head(c)+[near(a[1],3)]
            except Err: raise Err("long")
        return head(c^0x70)+[3]+far(a[1])
    raise Err("unknown "+op+" "+str(a))
class Cpu:
    extern={}
    N={"+":"add","-":"sub","&":"and","|":"or","^":"xor"}
    def q(s,q): return f"#{q[1]}" if q[0]=="#" else q[1]
    def ld(s,m,q): m.e(f"\tld {s.q(q)}")
    def st(s,m,v): m.e(f"\tst {v}")
    def op(s,m,o,q): m.e(f"\t{s.N[o]} {s.q(q)}")
    def neg(s,m): m.e("\txor #255\n\tadd #1")
    def shift(s,m,k):
        n=abs(k)
        if k>0 and n<4: m.e("\trol\n"*n+f"\tand #{255<<n&255}")
        elif k>0: m.e("\tror\n"*(8-n)+f"\tand #{255<<n&255}")
        elif n<=4: m.e("\tror\n"*n+f"\tand #{255>>n}")
        else: m.e("\trol\n"*(8-n)+f"\tand #{255>>n}")
    def asr(s,m,k): raise Exception("asr")
    def lda(s,m,n): m.e(f"\tadd #{n}\n\tst 0\n\tld @r0")
    def ldt(s,m,n): m.e(f"\tmov #lo({n}),TRL\n\tmov #hi({n}),TRH\n\tldc")
    def sta(s,m,n,k): m.e(f"\tadd #{n}\n\tst 0\n\tld {k}\n\tst @r0")
    def br(s,m,k,q,l):
        if q==("#",0) and k in("eq","ne"): m.e(f"\t{dict(eq='bz',ne='bnz')[k]} {l}"); return
        if k in("eq","ne"): m.e(f"\t{dict(eq='be',ne='bne')[k]} {s.q(q)},{l}"); return
        n=m.lab(); m.e(f"\tbe {s.q(q)},{n}\n{n}:\n\t{dict(lt='bp',ge='bn')[k]} PSW,7,{l}")
    def brn(s,m,w,l): m.e(f"\t{'bp' if w else 'bn'} ACC,7,{l}")
    def jmp(s,m,l): m.e(f"\tjmp {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f"{n}:")
    def call(s,m,n): m.e(f"\tcall {n}")
    def ret(s,m): m.e("\tret")
    def inc(s,m,n,up): m.e(f"\t{'inc' if up else 'dec'} {n}")
    def loopdown(s,m,i,l): m.e(f"\tdec {i}\n\tld {i}\n\tbne #255,{l}")
    def add2(s,m,ah,al,bh,bl): m.e(f"\tld {al}\n\tadd {bl}\n\tst {al}\n\tld {ah}\n\taddc {bh}\n\tst {ah}")
    # the picture lies in the work memory, whose place counts itself up
    def do_at(s,m,x): m.ex(x.args[1]); t=m.temp(); m.c.st(m,t); m.ex(x.args[0]); m.e(f"\tst C\n\txor ACC\n\tmov #ROW,B\n\tmul\n\tld C\n\tadd {t}\n\tst VRMAD1"); m.free()
    def do_put(s,m,x): m.ex(x.args[0]); m.e("\tst VTRBF")
    def do_skip(s,m,x): v=m.val(x.args[0]); m.e(f"\tld VRMAD1\n\tadd #{v&255}\n\tst VRMAD1")
    def do_src(s,m,x): m.ex(x.args[2]); m.e(f"\tadd #lo({x.args[0].id})\n\tst sl"); m.ex(x.args[1]); m.e(f"\taddc #hi({x.args[0].id})\n\tst TRH\n\tld sl\n\tst TRL\n\tmov #0,si")
    def do_get(s,m,x): m.e("\tld si\n\tinc si\n\tldc")
    def do_mulh(s,m,x):
        m.ex(x.args[0]); t=m.temp(); m.c.st(m,t); m.ex(x.args[1]); m.e(f"\tst C\n\tld {t}\n\tst B\n\txor ACC\n\tmul"); m.free()
