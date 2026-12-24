# m6800.py: the 6800 for asm.py and mini.py. Variables lie in the first 256 bytes, PT and PZ+1 are places for addresses
from asm import Err
INH=dict(nop=1,tap=6,tpa=7,inx=8,dex=9,clc=0xC,sec=0xD,cli=0xE,sei=0xF,sba=0x10,cba=0x11,tab=0x16,tba=0x17,daa=0x19,aba=0x1B,tsx=0x30,ins=0x31,pula=0x32,pulb=0x33,des=0x34,txs=0x35,psha=0x36,pshb=0x37,rts=0x39,rti=0x3B,wai=0x3E)
for i,n in {0:"neg",3:"com",4:"lsr",6:"ror",7:"asr",8:"asl",9:"rol",10:"dec",12:"inc",13:"tst",15:"clr"}.items(): INH[n+"a"]=0x40+i; INH[n+"b"]=0x50+i
MEM=dict(neg=0,com=3,lsr=4,ror=6,asr=7,asl=8,rol=9,dec=0xA,inc=0xC,tst=0xD,jmp=0xE,clr=0xF)
ACC={}
for i,n in enumerate(("sub","cmp","sbc",None,"and","bit","lda","sta","eor","adc","ora","add")):
    if n: ACC[n+"a"]=0x80+i; ACC[n+"b"]=0xC0+i
W=dict(cpx=0x8C,lds=0x8E,sts=0x8F,ldx=0xCE,stx=0xCF)
BR=dict(bra=0x20,bhi=0x22,bls=0x23,bcc=0x24,bcs=0x25,bne=0x26,beq=0x27,bpl=0x2A,bmi=0x2B)
def enc(op,a,pc,ev,long):
    if op in INH and not a: return [INH[op]]
    if op in BR or op=="bsr":
        d=ev(a[0])-(pc+2)
        if not long:
            if -128<=d<128: return [BR.get(op,0x8D),d]
            raise Err("long")
        t=ev(a[0]); j=[t>>8&255,t&255]
        return [0xBD]+j if op=="bsr" else [0x7E]+j if op=="bra" else [BR[op]^1,3,0x7E]+j
    if op=="jsr": t=ev(a[0]); return [0xBD,t>>8,t]
    x=len(a)==2 and a[1].lower()=="x"
    if op in MEM:
        t=ev(a[0]); return [0x60|MEM[op],t] if x else [0x70|MEM[op],t>>8,t]
    if op in ACC or op in W:
        c=ACC.get(op,W.get(op))
        if a[0][0]=="#": t=ev(a[0][1:]); return [c,t>>8,t] if op in W else [c,t]
        t=ev(a[0])
        if x: return [c|0x20,t]
        return [c|0x10,t] if 0<=t<256 else [c|0x30,t>>8,t]
    raise Err("unknown "+op)
class Cpu:
    extern={}; N={"+":"adda","-":"suba","&":"anda","|":"oraa","^":"eora"}
    def __init__(s,ram): s.ram=ram # arrays in memory
    def q(s,q): return f"#{q[1]}" if q[0]=="#" else q[1]
    def ld(s,m,q): m.e("\tclra" if q==("#",0) else f"\tldaa {s.q(q)}")
    def st(s,m,v): m.e(f"\tstaa {v}")
    def op(s,m,o,q): m.e(f"\t{s.N[o]} {s.q(q)}")
    def neg(s,m): m.e("\tnega")
    def shift(s,m,k):
        for _ in range(abs(k)): m.e("\tasla" if k>0 else "\tlsra")
    def asr(s,m,k):
        for _ in range(k): m.e("\tasra")
    def x(s,m,n): # X to the place A of the array or table
        if n in s.ram: m.e("\tstaa PZ+1\n\tldx PZ"); return n
        m.e(f"\tadda #lo({n})\n\tstaa PT+1\n\tldaa #hi({n})\n\tstaa PT\n\tldx PT"); return "0"
    def lda(s,m,n): o=s.x(m,n); m.e(f"\tldaa {o},x")
    HOT=("maze","DLX","TALL","FAN","FLAT","SIN")
    def ldt(s,m,n): # a table: short by way of a routine for each table, except where it has to be fast
        if n in s.HOT: s.lda(m,n)
        else: s.used.add(n); m.e(f"\tbsr t_{n}")
    used=set()
    def tables(s): return "".join(f"t_{n}:\tadda #lo({n})\n\tldab #hi({n})\n\tbra t_all\n" for n in sorted(s.used))+"t_all:\tstaa PT+1\n\tstab PT\n\tldx PT\n\tldaa 0,x\n\trts\n"
    def sta(s,m,n,k): o=s.x(m,n); m.e(f"\tldaa {k}\n\tstaa {o},x")
    IDX=("i","j","g","k","sc") # these have a byte 0 in front of them, so that X can take them at once
    def ldi(s,m,n,q):
        if n in s.ram and q[0]=="v" and q[1] in s.IDX: m.e(f"\tldx {q[1]}-1\n\tldaa {n},x")
        else: s.ld(m,q); (s.lda if n in s.ram else s.ldt)(m,n)
    def sti(s,m,n,q):
        if q[0]=="v" and q[1] in s.IDX: m.e(f"\tldx {q[1]}-1\n\tstaa {n},x"); return
        m.e(f"\tldab {s.q(q)}\n\tstab PZ+1\n\tldx PZ\n\tstaa {n},x")
    def br(s,m,k,q,l): m.e("\ttsta" if q==("#",0) and k in("eq","ne") else f"\tcmpa {s.q(q)}"); m.e(f"\t{dict(eq='beq',ne='bne',lt='bcs',ge='bcc')[k]} {l}")
    def brn(s,m,w,l): m.e(f"\ttsta\n\t{'bmi' if w else 'bpl'} {l}")
    def jmp(s,m,l): m.e(f"\tbra {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f"{n}:")
    def call(s,m,n): m.e(f"\tbsr {n}")
    def ret(s,m): m.e("\trts")
    def inc(s,m,n,up): m.e(f"\t{'inc' if up else 'dec'} {n}")
    def loopdown(s,m,i,l): m.e(f"\tldaa {i}\n\tsuba #1\n\tstaa {i}\n\tbcc {l}")
    def add2(s,m,ah,al,bh,bl): m.e(f"\tldaa {al}\n\tadda {bl}\n\tstaa {al}\n\tldaa {ah}\n\tadca {bh}\n\tstaa {ah}")
def tidy(t):
    o=[]
    for l in t.split("\n"):
        if l.startswith("\tldaa ") and o and o[-1]=="\tstaa"+l[5:] and ",x" not in l: continue
        if l=="\ttsta" and o and o[-1].startswith(("\tanda","\tstaa","\tldaa","\tsuba","\tadda","\toraa","\teora")): continue
        o.append(l)
    return "\n".join(o)
