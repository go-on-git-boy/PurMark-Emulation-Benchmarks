# e0c62.py: the Tamagotchi's 4-bit processor (E0C6200) for asm.py and mini.py. A byte is the pair B (high) A (low); one address holds one word of 12 bits.
from asm import Err
import re
R=dict(a=0,b=1,mx=2,my=3)
ONE=dict(jpba=0xFE8,ret=0xFDF,nop=0xFFB,halt=0xFF8,scf=0xF41,rcf=0xF5E,szf=0xF42,di=0xF57,rdf=0xF5B)
LR=dict(xp=0xE80,xh=0xE84,xl=0xE88,yp=0xE90,yh=0xE94,yl=0xE98,sph=0xFE0,spl=0xFF0)
RL=dict(xp=0xEA0,xh=0xEA4,xl=0xEA8,yp=0xEB0,yh=0xEB4,yl=0xEB8)
QQ=dict(add=0xA80,adc=0xA90,sub=0xAA0,sbc=0xAB0,xor=0xAE0,cp=0xF00,fan=0xF10); QQ["and"]=0xAC0; QQ["or"]=0xAD0
QI=dict(add=0xC00,adc=0xC40,sbc=0xD40,xor=0xD00,cp=0xDC0,fan=0xD80); QI["and"]=0xC80; QI["or"]=0xCC0
JJ=dict(jp=0,jc=0x200,jnc=0x300,jz=0x600,jnz=0x700,call=0x400)
def enc(op,a,pc,ev,long):
    A=[x.lower() for x in a]
    if op in ONE: return [ONE[op]]
    if op in JJ:
        t=ev(a[0]); near=t>>8==(pc+1)>>8==pc>>8
        if long: return [0xE40|t>>8&31,JJ[op]|t&255]
        if not near: raise Err("long")
        return [JJ[op]|t&255]
    if op=="jpl": t=ev(a[0]); return [0xE40|t>>8&31,t&255]
    if op=="calz": return [0x500|ev(a[0])&255]
    if op=="retd": return [0x100|ev(a[0])&255]
    if op=="lbpx": return [0x900|ev(a[0])&255]
    if op=="push": return [0xFC0|R[A[0]]]
    if op=="pop": return [0xFD0|R[A[0]]]
    if op=="inc": return [0xEE0 if A[0]=="x" else 0xEF0 if A[0]=="y" else 0xF60|ev(a[0][1:-1])]
    if op=="dec": return [0xF70|ev(a[0][1:-1])]
    if op=="rlc": return [0xAF0|R[A[0]]*5]
    if op=="rrc": return [0xE8C|R[A[0]]]
    if op=="not": return [0xD0F|R[A[0]]<<4]
    if op=="ldpx": return [0xE60|ev(a[1][1:])&15] if A[1][0]=="#" else [0xEE0|R[A[0]]<<2|R[A[1]]]
    if op=="ldpy": return [0xE70|ev(a[1][1:])&15] if A[1][0]=="#" else [0xEF0|R[A[0]]<<2|R[A[1]]]
    if op=="ld":
        if A[0]=="x": return [0xB00|ev(a[1][1:])&255]
        if A[0]=="y": return [0x800|ev(a[1][1:])&255]
        if A[0] in LR: return [LR[A[0]]|R[A[1]]]
        if A[1] in RL: return [RL[A[1]]|R[A[0]]]
        if A[1][0]=="#": return [0xE00|R[A[0]]<<4|ev(a[1][1:])&15]
        if A[1][0]=="[": return [(0xFA0 if A[0]=="a" else 0xFB0)|ev(a[1][1:-1])&15]
        if A[0][0]=="[": return [(0xF80 if A[1]=="a" else 0xF90)|ev(a[0][1:-1])&15]
        return [0xEC0|R[A[0]]<<2|R[A[1]]]
    if op in QI: return [QI[op]|R[A[0]]<<4|ev(a[1][1:])&15] if A[1][0]=="#" else [QQ[op]|R[A[0]]<<2|R[A[1]]]
    if op=="sub": return [QQ[op]|R[A[0]]<<2|R[A[1]]]
    raise Err("unknown "+op)
class Cpu:
    # hot: the seven byte variables at the addresses 0 to 13, which the processor reaches directly
    extern={}
    def __init__(s,hot): s.hot=hot; s.use={}
    def k(s,v): n=v.split("+")[0]; s.use[n]=s.use.get(n,0)+1; return n in s.hot
    def ld(s,m,q):
        if q[0]=="#": m.e(f"\tld a,#{q[1]&15}\n\tld b,#{q[1]>>4}"); return
        v=s.ad(m,q[1])
        if s.k(q[1]): m.e(f"\tld a,[{v}]\n\tld b,[{v}+1]")
        else: m.e(f"\tld y,#{v}\n\tldpy a,my\n\tld b,my")
    def ad(s,m,v): n,_,o=v.partition("+"); return n if not o else f"{n}+{2*int(o)}"
    def st(s,m,v):
        a=s.ad(m,v)
        if s.k(v): m.e(f"\tld [{a}],a\n\tld [{a}+1],b")
        else: m.e(f"\tld y,#{a}\n\tldpy my,a\n\tld my,b")
    def op(s,m,o,q):
        l,h={"+":("add","adc"),"-":("sub","sbc"),"&":("and","and"),"|":("or","or"),"^":("xor","xor")}[o]
        if q[0]=="#":
            v=q[1]
            if o=="-": v=-v&255; l,h="add","adc"
            for r,o1,n in (("a",l,v&15),("b",h,v>>4)):
                if o=="&" and n==15 or o in "|^" and n==0: continue
                m.e(f"\tld {r},#0" if o=="&" and n==0 else f"\t{o1} {r},#{n}")
            return
        s.k(q[1]); m.e(f"\tld y,#{s.ad(m,q[1])}\n\t{l} a,my\n\tinc y\n\t{h} b,my")
    def neg(s,m): m.e("\tnot a\n\tnot b\n\tadd a,#1\n\tadc b,#0")
    def shift(s,m,k):
        n=abs(k)
        if n>=4: m.e("\tld b,a\n\tld a,#0" if k>0 else "\tld a,b\n\tld b,#0"); n-=4
        for _ in range(n): m.e("\tadd a,a\n\tadc b,b" if k>0 else "\trcf\n\trrc b\n\trrc a" if abs(k)<4 else "\trcf\n\trrc a")
    def ix(s,m,n): m.e(f"\tadd a,a\n\tld yl,a\n\tld a,#{n}>>4\n\tld yh,a") # arrays: up to eight bytes, on an address that ends with 0
    def lda(s,m,n): s.ix(m,n); m.e("\tldpy a,my\n\tld b,my")
    def low(s,m,q):
        if q[0]=="#": m.e(f"\tld a,#{q[1]}"); return
        v=s.ad(m,q[1]); m.e(f"\tld a,[{v}]" if s.k(q[1]) else f"\tld y,#{v}\n\tld a,my")
    def ldi(s,m,n,q):
        if n in m.tab: s.ld(m,q); s.ldt(m,n)
        else: s.low(m,q); s.lda(m,n)
    def ldt(s,m,n): m.e(f"\tld x,#14\n\tcall {n}__get\n\tld a,[14]\n\tld b,[15]")
    def sta(s,m,n,k): s.ix(m,n); m.e(f"\tld x,#{s.ad(m,k)}\n\tldpy my,mx\n\tinc x\n\tld my,mx")
    def sti(s,m,n,q): m.e("\tpush a"); s.low(m,q); s.ix(m,n); m.e("\tpop a\n\tldpy my,a\n\tld my,b")
    def br(s,m,k,q,l):
        if k in("eq","ne"):
            if q!=("#",0):
                if q[0]=="#": m.e(f"\txor a,#{q[1]&15}\n\txor b,#{q[1]>>4}")
                else: s.op(m,"^",q)
            m.e(f"\tor a,b\n\t{'jz' if k=='eq' else 'jnz'} {l}"); return
        if q[0]=="#":
            if q[1]==0:
                if k=="ge": m.e(f"\tjp {l}")
                return
            if q[1]&15==0: m.e(f"\tcp b,#{q[1]>>4}\n\t{'jc' if k=='lt' else 'jnc'} {l}"); return
            v=256-q[1]; m.e(f"\tadd a,#{v&15}\n\tadc b,#{v>>4}\n\t{'jnc' if k=='lt' else 'jc'} {l}"); return
        s.op(m,"-",q); m.e(f"\t{'jc' if k=='lt' else 'jnc'} {l}")
    def brn(s,m,w,l): m.e(f"\tfan b,#8\n\t{'jnz' if w else 'jz'} {l}")
    def jmp(s,m,l): m.e(f"\tjp {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f";;; {n}\n{n}:")
    def call(s,m,n): m.e(f"\tcall {n}")
    def ret(s,m): m.e("\tret")
    def inc(s,m,n,up):
        m.names.add(n)
        if s.k(n): m.e(f"\tld a,[{n}]\n\tld b,[{n}+1]\n\tadd a,#{1 if up else 15}\n\tadc b,#{0 if up else 15}\n\tld [{n}],a\n\tld [{n}+1],b")
        else: m.e(f"\tld y,#{n}\n\tadd my,#{1 if up else 15}\n\tinc y\n\tadc my,#{0 if up else 15}")
def tidy(t):
    # small savings on the finished text
    L=[l for l in t.split("\n") if l.strip()]; go=True
    while go:
        go=False; out=[]; i=0
        used=set(w for l in L if not re.match(r"L\d+:$",l) for w in re.findall(r"\bL\d+\b",l))
        while i<len(L):
            l=L[i]; n=L[i+1:i+7]; g=re.match(r"(L\d+):$",l)
            if g and g[1] not in used: go=True; i+=1; continue
            a=re.match(r"\tld \[(\w+)\],a$",l)
            if a and n[:3]==[f"\tld [{a[1]}+1],b",f"\tld a,[{a[1]}]",f"\tld b,[{a[1]}+1]"]: out+=[l,n[0]]; i+=4; go=True; continue
            a=re.match(r"\tld y,#(\S+)$",l)
            if a and n[:5]==["\tldpy my,a","\tld my,b",l,"\tldpy a,my","\tld b,my"]: out+=[l]+n[:2]; i+=6; go=True; continue
            if l.startswith("\tjp ") and n and n[0]==l[4:]+":": i+=1; go=True; continue
            if l in("\tret",) and n and n[0][0]=="\t" or l.startswith("\tjp ") and n and n[0][0]=="\t": out.append(l); i+=2; go=True; continue
            c=re.match(r"\tj(z|nz|c|nc) (L\d+)$",l); d=re.match(r"\tjp (L\d+)$",n[0]) if n else None
            if c and d and len(n)>1 and n[1]==c[2]+":": out.append(f"\tj{dict(z='nz',nz='z',c='nc',nc='c')[c[1]]} {d[1]}"); i+=2; go=True; continue
            out.append(l); i+=1
        L=out
    return "\n".join(L)+"\n"
