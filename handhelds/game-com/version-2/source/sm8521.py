# sm8521.py: the processor of the Game.com (Sharp SM8521) for asm.py and mini.py
# Operands: r0-r15, rr0-rr14 (even), #n, [place] (below 256 it is a register), [place+rr2], [rr2], [rr2+]
from asm import Err
import re
ALU=dict(cmp=0,add=1,sub=2,adc=3,sbc=4,ops_and=5,ops_or=6,xor=7,mov=8); ALU["and"]=5; ALU["or"]=6
ONE=dict(clr=0,neg=1,com=2,rr=3,rl=4,rrc=5,rlc=6,srl=7,inc=8,dec=9,sra=0xA,sll=0xB,da=0xC,swap=0xD,push=0xE,pop=0xF,incw=0x18,decw=0x19)
CC=dict(lt=1,le=2,ule=3,mi=5,z=6,c=7,ge=9,gt=0xA,ugt=0xB,pl=0xD,nz=0xE,nc=0xF); W2=[0,8,2,10,4,12,6,14]
BARE=dict(ret=0xF8,halt=0xF1,clrc=0xFA,setc=0xFC,ei=0xFD,di=0xFE,nop=0xFF)
def enc(op,a,pc,ev,long):
    def reg(x): # the number of a register, or None
        m=re.match(r"^r(r?)(\d+)$",x)
        if m: return int(m.group(2))
        if x[0]=="[" and not re.search(r"\brr\d",x):
            v=ev(x[1:-1])
            if 0<=v<256: return v
    def mem(x,r): # second byte and what follows it, for a place in memory; r: which of r0-r7 (or word) goes with it
        m=re.match(r"^\[(?:(.*)\+)?\s*rr(\d+)(\+?)\]$",x)
        if not m: v=ev(x[1:-1]); return [0x80|r<<3,v>>8&255,v&255]
        k=W2.index(int(m.group(2)))
        if m.group(1): v=ev(m.group(1)); assert k; return [0x80|r<<3|k,v>>8&255,v&255]
        return [(0x40 if m.group(3) else 0)|r<<3|k]
    def near(l,n):
        d=ev(l)-(pc+n)
        if not -128<=d<128: raise Err("too far")
        return d&255
    if op in BARE: return [BARE[op]]
    if op in ONE: return [ONE[op],reg(a[0])]
    if op=="jmp": v=ev(a[0]); return [0x98,v>>8&255,v&255]
    if op=="call": v=ev(a[0]); return [0x49,v>>8&255,v&255]
    if op=="br" or op[0]=="j" and op[1:] in CC:
        c=8 if op=="br" else CC[op[1:]]
        if not long:
            d=ev(a[0])-(pc+2)
            if -128<=d<128: return [0xD0|c,d&255]
            raise Err("long")
        v=ev(a[0]); return [0x90|c,v>>8&255,v&255]
    if op in("bbs","bbc"): return [(0x88 if op=="bbs" else 0x80)|ev(a[1][1:]),reg(a[0]),near(a[2],3)]
    if op in("bset","bclr"): return [(0xA8 if op=="bset" else 0xA0)|ev(a[1][1:]),reg(a[0])]
    if op=="dbnz": return [0x70|reg(a[0]),near(a[1],2)]
    if op=="mult": return [0x4D,ev(a[1][1:])&255,reg(a[0])] if a[1][0]=="#" else [0x4C,reg(a[1]),reg(a[0])]
    if op=="movw":
        d=reg(a[0]); s=reg(a[1]) if a[1][0]!="#" else None
        if a[1][0]=="#":
            v=ev(a[1][1:]); return [0x78|W2.index(d),v>>8&255,v&255] if d in W2 else [0x4B,d,v>>8&255,v&255]
        if d is not None and s is not None: return [0x4A,s,d]
        if d is not None: return [0x3A]+mem(a[1],W2.index(d))
        return [0x3B]+mem(a[0],W2.index(s))
    if op in("cmpw","addw","subw","adcw","sbcw"):
        k=["cmpw","addw","subw","adcw","sbcw"].index(op)
        if a[1][0]=="#": v=ev(a[1][1:]); return [0x68|k,reg(a[0]),v>>8&255,v&255]
        return [0x60|k,reg(a[1]),reg(a[0])]
    if op in ALU:
        k=ALU[op]; d=reg(a[0])
        if a[1][0]=="#":
            v=ev(a[1][1:])&255
            if k==8 and d<8: return [0xC0|d,v]
            return [0x50|k,v,d]
        s=reg(a[1])
        if d is not None and s is not None:
            if k==8 and d<8: return [0xB0|d,s]
            if k==8 and s<8: return [0xB8|s,d]
            if k<8 and d<8 and s<8: return [0x10|k,d<<3|s]
            return [0x40|k,s,d]
        if d is None: assert k==8 and s<8,a; return [0x39]+mem(a[0],s)
        assert d<8,a; return [0x30|k]+mem(a[1],d)
    raise Err("unknown "+op+" "+str(a))
class Cpu:
    """r0 is the accumulator, r2 stays 0 so that rr2 can count places, r4 to r7 are for work in between"""
    extern={}; N={"+":"add","-":"sub","&":"and","|":"or","^":"xor"}
    def __init__(s,zp): s.zp=zp # the variables that have a place among the registers
    def q(s,q): return f"#{q[1]}" if q[0]=="#" else f"[{q[1]}]"
    def ld(s,m,q): m.e(f"\tmov r0,{s.q(q)}")
    def st(s,m,v): m.e(f"\tmov [{v}],r0")
    def op(s,m,o,q): m.e(f"\t{s.N[o]} r0,{s.q(q)}")
    def neg(s,m): m.e("\tneg r0")
    def shift(s,m,k):
        if abs(k)>=4: m.e("\tswap r0\n\tand r0,#"+("$F0" if k>0 else "$0F")); k-=4 if k>0 else -4
        for _ in range(abs(k)): m.e("\tsll r0" if k>0 else "\tsrl r0")
    def asr(s,m,k):
        for _ in range(k): m.e("\tsra r0")
    def lda(s,m,n): m.e(f"\tmov r3,r0\n\tmov r0,[{n}+rr2]")
    ldt=lda
    def sta(s,m,n,k): m.e(f"\tmov r3,r0\n\tmov r0,[{k}]\n\tmov [{n}+rr2],r0")
    def ldi(s,m,n,q): m.e(f"\tmov r3,{s.q(q)}\n\tmov r0,[{n}+rr2]")
    def sti(s,m,n,q): m.e(f"\tmov r3,{s.q(q)}\n\tmov [{n}+rr2],r0")
    def br(s,m,k,q,l): m.e(f"\tcmp r0,{s.q(q)}\n\t{dict(eq='jz',ne='jnz',lt='jc',ge='jnc')[k]} {l}")
    def brn(s,m,w,l): m.e(f"\tcmp r0,#128\n\t{'jnc' if w else 'jc'} {l}")
    def jmp(s,m,l): m.e(f"\tbr {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f"{n}:")
    def call(s,m,n): m.e(f"\tcall {n}")
    def ret(s,m): m.e("\tret")
    def inc(s,m,n,up):
        o="inc" if up else "dec"; m.e(f"\t{o} [{n}]" if n in s.zp else f"\tmov r0,[{n}]\n\t{o} r0\n\tmov [{n}],r0")
    def loopdown(s,m,i,l): s.inc(m,i,False); m.e(f"\tcmp [{i}],#255\n\tjnz {l}" if i in s.zp else f"\tcmp r0,#255\n\tjnz {l}")
    def add2(s,m,ah,al,bh,bl): # among the registers without the accumulator
        if ah in s.zp and al in s.zp and bh in s.zp and bl in s.zp: m.e(f"\tadd [{al}],[{bl}]\n\tadc [{ah}],[{bh}]")
        else: m.e(f"\tmov r0,[{al}]\n\tadd r0,[{bl}]\n\tmov [{al}],r0\n\tmov r0,[{ah}]\n\tadc r0,[{bh}]\n\tmov [{ah}],r0")
    def two(s,m,a,b): # a in r5, b in r0
        q=m.simple(a); m.ex(b) if q else None
        if q: m.e(f"\tmov r5,{s.q(q)}"); return
        t=m.temp(); m.ex(b); m.c.st(m,t); m.ex(a); m.e("\tmov r5,r0"); m.c.ld(m,("v",t)); m.free()
    def do_mulh(s,m,x): s.two(m,x.args[0],x.args[1]); m.e("\tmult rr4,r0\n\tmov r0,r4")
