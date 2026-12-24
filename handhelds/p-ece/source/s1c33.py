# s1c33.py: the processor of the P/ECE (Epson S1C33000) for asm.py and mini.py
# Operands: r0-r15, #n, [rb], [rb]+, [rb+n]; add/sub/and/or/xor/cmp also as "add rd,rs,#n"; psr sp alr ahr with ld.w
from asm import Err
import re
LD={"ld.b":0x2000,"ld.ub":0x2400,"ld.h":0x2800,"ld.uh":0x2C00,"ld.w":0x3000}; ST={"ld.b":0x3400,"ld.h":0x3800,"ld.w":0x3C00}
RR={"ld.b":0xA100,"ld.ub":0xA500,"ld.h":0xA900,"ld.uh":0xAD00,"ld.w":0x2E00}; SPEC=dict(psr=0,sp=1,alr=2,ahr=3)
ALU=dict(add=(0x2200,0x6000),sub=(0x2600,0x6400),cmp=(0x2A00,0x6800)); ALU.update({"and":(0x3200,0x7000),"or":(0x3600,0x7400),"xor":(0x3A00,0x7800),"not":(0x3E00,0x7C00)})
SH=dict(srl=0x8800,sll=0x8C00,sra=0x9000,rr=0x9800,rl=0x9C00); MUL={"mlt.h":0xA200,"mltu.h":0xA600,"mlt.w":0xAA00,"mltu.w":0xAE00,"adc":0xB800,"sbc":0xBC00}
JR={k:0x0800+0x200*i for i,k in enumerate("jrgt jrge jrlt jrle jrugt jruge jrult jrule jreq jrne call jp".split())}
BARE=dict(nop=0,halt=0x80,ret=0x640,reti=0x4C0)
def enc(op,a,pc,ev,long):
    out=[]; w=lambda v:out.extend((v&255,v>>8&255)); ext=lambda v:w(0xC000|v&8191)
    def reg(x):
        m=re.match(r"^r(\d+)$",x); return int(m.group(1)) if m else None
    def imm(base,x,d,signed): # a number behind #: as short as it goes; a name always gets one step more, so that places settle
        v=ev(x[1:]); lit=re.match(r"^#-?(\d+|0x[0-9A-Fa-f]+|\$[0-9A-Fa-f]+)$",x)
        if v>=1<<31: v-=1<<32
        if lit and (-32<=v<32 if signed else 0<=v<64): pass
        elif (-(1<<18)<=v<1<<18 if signed else 0<=v<1<<19) and not long: ext(v>>6)
        elif not lit and not long: raise Err("long")
        else: ext(v>>19); ext(v>>6)
        w(base|(v&63)<<4|d); return out
    if op in BARE: w(BARE[op]); return out
    if op in("pushn","popn"): w((0x200 if op=="pushn" else 0x240)|reg(a[0])); return out
    b=op[:-2] if op.endswith(".d") else op
    if b in JR:
        r=reg(a[0]); d=256 if b!=op else 0
        if r is not None: w({"call":0x600,"jp":0x680}[b]|r); return out
        v=ev(a[0])
        if not long:
            q=(v-pc)>>1
            if -128<=q<128: w(JR[b]|d|q&255); return out
            raise Err("long")
        q=(v-pc-2)>>1
        if not -(1<<20)<=q<1<<20: q=(v-pc-4)>>1; ext((q>>21)<<3)
        ext(q>>8); w(JR[b]|d|q&255); return out
    if op in LD:
        x,y=a
        if x in SPEC: w(0xA000|reg(y)<<4|SPEC[x]); return out
        if y in SPEC: w(0xA400|SPEC[y]<<4|reg(x)); return out
        t,o,r=(LD,y,reg(x)) if y[0]=="[" else (ST,x,reg(y) if y[0]!="#" else None) if x[0]=="[" else (None,None,None)
        if t is None: return imm(0x6C00,y,reg(x),True) if y[0]=="#" else (w(RR[op]|reg(y)<<4|reg(x)),out)[1]
        m=re.match(r"^\[\s*r(\d+)\s*(?:\+(.*))?\](\+?)$",o); assert m and r is not None,(op,a); rb=int(m.group(1))
        if m.group(2):
            v=ev(m.group(2))
            if long: ext(v>>13); ext(v)
            elif 0<=v<8192: ext(v)
            else: raise Err("long")
        w(t[op]+(256 if m.group(3) else 0)|rb<<4|r); return out
    if op in ALU:
        d=reg(a[0]); rr,im=ALU[op]
        if len(a)==3: v=ev(a[2][1:]); assert 0<=v<8192,(op,a); ext(v); w(rr|reg(a[1])<<4|d); return out
        if a[1][0]=="#": return imm(im,a[1],d,op not in("add","sub"))
        w(rr|reg(a[1])<<4|d); return out
    if op in SH:
        d=reg(a[0])
        if a[1][0]!="#": w(SH[op]+256|reg(a[1])<<4|d); return out
        n=ev(a[1][1:])
        while n>0: w(SH[op]|min(n,8)<<4|d); n-=8
        return out
    if op in MUL: w(MUL[op]|reg(a[1])<<4|reg(a[0])); return out
    raise Err("unknown "+op+" "+str(a))
class Cpu:
    """r0 is the accumulator and always holds a byte, r15 stays 0: variables lie below 8192, so that one step more reaches them; r14 is the place of the tables"""
    extern={}; N={"+":"add","-":"sub","&":"and","|":"or","^":"xor"}
    def q(s,m,q,r="r1"):
        if q[0]=="#": return f"#{q[1]}"
        m.e(f"\tld.ub {r},[r15+{q[1]}]"); return r
    def ld(s,m,q): m.e(f"\tld.w r0,#{q[1]}" if q[0]=="#" else f"\tld.ub r0,[r15+{q[1]}]")
    def st(s,m,v): m.e(f"\tld.b [r15+{v}],r0")
    def op(s,m,o,q):
        x=s.q(m,q); m.e(f"\t{s.N[o]} r0,{x}")
        if o in "+-": m.e("\tld.ub r0,r0")
    def neg(s,m): m.e("\tld.w r1,r0\n\tld.w r0,#0\n\tsub r0,r1\n\tld.ub r0,r0")
    def shift(s,m,k): m.e(f"\tsll r0,#{k}\n\tld.ub r0,r0" if k>0 else f"\tsrl r0,#{-k}")
    def asr(s,m,k): m.e(f"\tld.b r0,r0\n\tsra r0,#{k}\n\tld.ub r0,r0")
    def lda(s,m,n): m.e(f"\tld.ub r0,[r0+{n}]")
    def ldt(s,m,n): m.e(f"\tadd r0,r14\n\tld.ub r0,[r0+{n}-TABS]")
    def sta(s,m,n,k): m.e(f"\tld.ub r1,[r15+{k}]\n\tld.b [r0+{n}],r1")
    def ldi(s,m,n,q):
        if q[0]=="#": m.e(f"\tld.ub r0,[r14+{n}-TABS+{q[1]}]"); return
        m.e(f"\tld.ub r1,[r15+{q[1]}]"); m.e(f"\tadd r1,r14\n\tld.ub r0,[r1+{n}-TABS]" if n in m.tab else f"\tld.ub r0,[r1+{n}]")
    def sti(s,m,n,q): m.e(f"\tld.ub r1,[r15+{q[1]}]\n\tld.b [r1+{n}],r0")
    def br(s,m,k,q,l): x=s.q(m,q); m.e(f"\tcmp r0,{x}\n\t{dict(eq='jreq',ne='jrne',lt='jrult',ge='jruge')[k]} {l}")
    def brn(s,m,w,l): m.e(f"\tcmp r0,#128\n\t{'jruge' if w else 'jrult'} {l}")
    def jmp(s,m,l): m.e(f"\tjp {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f"{n}:")
    def call(s,m,n): m.e(f"\tcall {n}")
    def ret(s,m): m.e("\tret")
    def inc(s,m,n,up): m.e(f"\tld.ub r0,[r15+{n}]\n\t{'add' if up else 'sub'} r0,#1\n\tld.ub r0,r0\n\tld.b [r15+{n}],r0")
    def loopdown(s,m,i,l): s.inc(m,i,False); m.e(f"\tcmp r0,#255\n\tjrne {l}")
    def add2(s,m,ah,al,bh,bl):
        m.e(f"\tld.ub r0,[r15+{al}]\n\tld.ub r1,[r15+{bl}]\n\tadd r0,r1\n\tld.b [r15+{al}],r0\n\tsrl r0,#8\n\tld.ub r1,[r15+{ah}]\n\tadd r0,r1\n\tld.ub r1,[r15+{bh}]\n\tadd r0,r1\n\tld.b [r15+{ah}],r0")
    def do_mulh(s,m,x): # the upper byte of a product
        a,b=x.args; q=m.simple(b)
        if q: m.ex(a); k=s.q(m,q); m.e(f"\tld.w r1,{k}" if k!="r1" else "")
        elif m.simple(a): m.ex(b); k=s.q(m,m.simple(a)); m.e(f"\tld.w r1,{k}" if k!="r1" else "")
        else: m.ex(a); t=m.temp(); m.c.st(m,t); m.ex(b); m.e(f"\tld.ub r1,[r15+{t}]"); m.free()
        m.e("\tmltu.h r0,r1\n\tld.w r0,alr\n\tsrl r0,#8")
