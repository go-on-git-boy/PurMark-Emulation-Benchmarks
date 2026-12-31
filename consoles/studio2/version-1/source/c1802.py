# c1802.py: the 1802 for asm.py and mini.py. X is always 2 and points to a free byte, RA points into the memory, RB into the page of tables, R7.0 is a scratch place, R4 calls, R5 goes back
from asm import Err
IMP=dict(idl=0,irx=0x60,ret=0x70,dis=0x71,ldxa=0x72,stxd=0x73,adc=0x74,sdb=0x75,shrc=0x76,smb=0x77,sav=0x78,mark=0x79,req=0x7A,seq=0x7B,nop=0xC4,ldx=0xF0,add=0xF4,sd=0xF5,shr=0xF6,sm=0xF7,shl=0xFE,shlc=0x7E,xor=0xF3,**{"or":0xF1,"and":0xF2})
REG=dict(ldn=0,inc=1,dec=2,lda=4,str=5,glo=8,ghi=9,plo=0xA,phi=0xB,sep=0xD,sex=0xE)
IMM=dict(adci=0x7C,sdbi=0x7D,smbi=0x7F,ldi=0xF8,ori=0xF9,ani=0xFA,xri=0xFB,adi=0xFC,sdi=0xFD,smi=0xFF)
BR=dict(br=0x30,bz=0x32,bdf=0x33,b1=0x34,bnz=0x3A,bnf=0x3B,bn1=0x3C)
def enc(op,a,pc,ev,long):
    if op in IMP: return [IMP[op]]
    if op in REG: return [REG[op]<<4|int(a[0],16)]
    if op in IMM: return [IMM[op],ev(a[0])]
    if op=="inp": return [0x68|ev(a[0])]
    if op=="call": t=ev(a[0]); return [0xD4,t>>8,t]
    if op in BR:
        t=ev(a[0])
        if not long:
            if (pc+1)>>8==t>>8: return [BR[op],t]
            raise Err("long")
        return [BR[op]|0xF0 if 0 else BR[op]-0x30+0xC0,t>>8,t]
    raise Err("unknown "+op)
class Cpu:
    extern={}
    def __init__(s,ram,reg): s.ram=ram; s.reg=reg # reg: name -> (register, half)
    def ld(s,m,q):
        if q[0]=="#": m.e(f"\tldi {q[1]}")
        elif q[1] in s.reg: r,h=s.reg[q[1]]; m.e(f"\t{'ghi' if h else 'glo'} {r}")
        else: m.e(f"\tldi {q[1]}\n\tplo A\n\tldn A")
    def st(s,m,v):
        if v[:3]=="tmp": m.e("\tstxd"); return # half-done sums wait on the stack
        if v in s.reg: r,h=s.reg[v]; m.e(f"\t{'phi' if h else 'plo'} {r}")
        else: m.e(f"\tplo 7\n\tldi {v}\n\tplo A\n\tglo 7\n\tstr A")
    def op(s,m,o,q):
        if q[0]=="#": m.e(f"\t{ {'+':'adi','-':'smi','&':'ani','|':'ori','^':'xri'}[o]} {q[1]}"); return
        if q[1][:3]=="tmp": m.e("\tirx\n\t"+{'+':'add','-':'sm','&':'and','|':'or','^':'xor'}[o]); return
        m.e("\tstr 2"); s.ld(m,q); m.e("\t"+{'+':'add','-':'sd','&':'and','|':'or','^':'xor'}[o])
    def neg(s,m): m.e("\tsdi 0")
    def shift(s,m,k):
        for _ in range(abs(k)): m.e("\tshl" if k>0 else "\tshr")
    def asr(s,m,k):
        for _ in range(k): m.e("\tplo 7\n\tshl\n\tglo 7\n\tshrc")
    def lda(s,m,n): m.e(f"\tadi {n}\n\tplo A\n\tldn A")
    def ldt(s,m,n): m.e(f"\tadi lo({n})\n\tplo B\n\tldn B")
    def ldi(s,m,n,q): s.ld(m,q); (s.lda if n in s.ram else s.ldt)(m,n)
    def sta(s,m,n,k): m.e(f"\tplo 7"); m.e("\tglo 7"); s.lda(m,n); s.ld(m,("v",k)); raise Exception("store with a computed place")
    def sti(s,m,n,q): m.e("\tplo 7"); s.ld(m,q); m.e(f"\tadi {n}\n\tplo A\n\tglo 7\n\tstr A")
    def br(s,m,k,q,l):
        if k in("eq","ne"):
            if q!=("#",0): s.op(m,"^",q)
            m.e(f"\t{dict(eq='bz',ne='bnz')[k]} {l}")
        else: s.op(m,"-",q); m.e(f"\t{dict(lt='bnf',ge='bdf')[k]} {l}")
    def brn(s,m,w,l): m.e(f"\tshl\n\t{'bdf' if w else 'bnf'} {l}")
    def jmp(s,m,l): m.e(f"\tbr {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f"{n}:")
    def call(s,m,n): m.e(f"\tcall {n}")
    def ret(s,m): m.e("\tsep 5")
    def inc(s,m,n,up): s.ld(m,("v",n)); m.e(f"\t{'adi' if up else 'smi'} 1"); s.st(m,n)
    def loopdown(s,m,i,l): s.ld(m,("v",i)); m.e("\tsmi 1"); s.st(m,i); m.e(f"\tbdf {l}")
    def add2(s,m,ah,al,bh,bl): raise Exception("add2")
def tidy(t):
    o=[]
    for l in t.split("\n"):
        if l[:5] in("\tglo ","\tghi ") and o and o[-1]=="\tp"+("lo " if l[2]=="l" else "hi ")+l[5:]: continue
        o.append(l)
    t="\n".join(o); import re
    # a value that can be fetched at once: first the place, then the value
    return re.sub(r"\t(ldi \S+|glo \w|ghi \w|ldn B)\n\tplo 7\n((?:\tldi \S+|\tg(?:lo|hi) \w\n\tadi \S+)\n\tplo A\n)\tglo 7\n",r"\2\t\1\n",t)
