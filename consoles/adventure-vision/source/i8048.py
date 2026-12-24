# i8048.py: the 8048 for asm.py and mini.py, for the Adventure Vision: a program of two halves of 2 KB, memory of 256 bytes outside for arrays, 64 inside
from asm import Err
ONE=dict(nop=0,ret=0x83,retr=0x93,rl=0xE7,rlc=0xF7,rr=0x77,rrc=0x67,swap=0x47,da=0x57,ei=0x05,di=0x15,stop=0x65)
def r(a): return dict(r0=0,r1=1,r2=2,r3=3,r4=4,r5=5,r6=6,r7=7)[a.lower()]
J=dict(jz=0xC6,jnz=0x96,jc=0xF6,jnc=0xE6,jt0=0x36,jnt0=0x26,jt1=0x56,jnt1=0x46,jtf=0x16,**{f"jb{i}":0x12+32*i for i in range(8)}); INV=dict(jz="jnz",jnz="jz",jc="jnc",jnc="jc")
def far(t,c): return [c|((t>>3)&0xE0),t&255]
def enc(op,a,pc,ev,long):
    a=[x for x in a]; A=[x.lower() for x in a]; im=lambda x: ev(x[1:])
    if op in ONE: return [ONE[op]]
    if op=="sel": return [dict(rb0=0xC5,rb1=0xD5,mb0=0xE5,mb1=0xF5)[A[0]]]
    if op=="en": return [dict(i=0x05,tcnti=0x25)[A[0]]]
    if op=="dis": return [dict(i=0x15,tcnti=0x35)[A[0]]]
    if op=="clr": return [dict(a=0x27,c=0x97,f0=0x85)[A[0]]]
    if op=="cpl": return [dict(a=0x37,c=0xA7)[A[0]]]
    if op in("inc","dec"):
        if A[0]=="a": return [0x17 if op=="inc" else 0x07]
        if A[0][0]=="@": return [0x10|r(a[0][1:])]
        return [(0x18 if op=="inc" else 0xC8)|r(a[0])]
    if op in("add","addc","anl","orl","xrl"):
        if A[0]=="p1": return [0x99 if op=="anl" else 0x89,im(a[1])]
        c=dict(add=0x60,addc=0x70,anl=0x50,orl=0x40,xrl=0xD0)[op]
        if A[1][0]=="#": return [dict(add=3,addc=0x13,anl=0x53,orl=0x43,xrl=0xD3)[op],im(a[1])]
        if A[1][0]=="@": return [c|r(a[1][1:])]
        return [c|8|r(a[1])]
    if op=="mov":
        if A[0]=="a":
            if A[1][0]=="#": return [0x23,im(a[1])]
            if A[1][0]=="@": return [0xF0|r(a[1][1:])]
            if A[1]=="t": return [0x42]
            if A[1]=="psw": return [0xC7]
            return [0xF8|r(a[1])]
        if A[0]=="t": return [0x62]
        if A[0]=="psw": return [0xD7]
        if A[0][0]=="@": return [0xB0|r(a[0][1:]),im(a[1])] if A[1][0]=="#" else [0xA0|r(a[0][1:])]
        return [0xB8|r(a[0]),im(a[1])] if A[1][0]=="#" else [0xA8|r(a[0])]
    if op=="movx": return [0x80|r(a[1][1:])] if A[0]=="a" else [0x90|r(a[0][1:])]
    if op=="movp": return [0xA3]
    if op=="xch": return [0x20|r(a[1][1:])] if A[1][0]=="@" else [0x28|r(a[1])]
    if op=="strt": return [0x55]
    if op=="in": return [0x09]
    if op=="outl": return [0x3A if A[0]=="p2" else 0x39]
    if op=="jmp": return far(ev(a[0]),0x04)
    if op=="call":
        t=ev(a[0])
        if long or (t^pc)&0x800: 
            if not long: raise Err("long")
            u,d=(0xF5,0xE5) if t&0x800 else (0xE5,0xF5); return [u]+far(t,0x14)+[d]
        return far(t,0x14)
    if op in J or op=="djnz":
        t=ev(a[-1]); c=J[op] if op in J else 0xE8|r(a[0]); pg=lambda x:x>>8
        if not long:
            if pg(pc+1)==pg(pc+2)==pg(t): return [c,t&255]
            raise Err("long")
        n=0
        while pg(pc+n+1)!=pg(pc+n+6): n+=1
        p=pc+n
        if op in INV: return [0]*n+[J[INV[op]],(p+4)&255]+far(t,4)
        return [0]*n+[c,(p+4)&255]+far(p+6,4)+far(t,4)
    raise Err("unknown "+op)
class Cpu:
    # where: name -> ("r",n) register, ("i",) inside, ("x",) outside
    extern={}
    def __init__(s,where): s.w=where; s.use={}
    def k(s,v):
        n=v.split("+")[0]; s.use[n]=s.use.get(n,0)+1; return s.w.get(n,"x")
    def ld(s,m,q):
        if q[0]=="#": m.e("\tclr a" if q[1]==0 else f"\tmov a,#{q[1]}"); return
        w=s.k(q[1]); m.e(f"\tmov a,{w}" if w[0]=="r" else f"\tmov r0,#{q[1]}\n\tmov{'' if w=='i' else 'x'} a,@r0")
    def st(s,m,v):
        w=s.k(v); m.e(f"\tmov {w},a" if w[0]=="r" else f"\tmov r0,#{v}\n\tmov{'' if w=='i' else 'x'} @r0,a")
    def al(s,m,o,q):
        if q[0]=="#": m.e(f"\t{o} a,#{q[1]}"); return
        w=s.k(q[1])
        if w[0]=="r": m.e(f"\t{o} a,{w}")
        elif w=="i": m.e(f"\tmov r0,#{q[1]}\n\t{o} a,@r0")
        else: m.e(f"\tmov r1,a\n\tmov r0,#{q[1]}\n\tmovx a,@r0\n\t{o} a,r1")
    def op(s,m,o,q):
        if o=="-":
            if q[0]=="#": m.e("\tdec a" if q[1]==1 else f"\tadd a,#{-q[1]&255}"); return
            m.e("\tcpl a"); s.al(m,"add",q); m.e("\tcpl a"); return
        if o=="+" and q==("#",1): m.e("\tinc a"); return
        s.al(m,{"+":"add","&":"anl","|":"orl","^":"xrl"}[o],q)
    def neg(s,m): m.e("\tcpl a\n\tinc a")
    def shift(s,m,k):
        n=abs(k)
        if n>=4: m.e("\tswap a"); 
        for _ in range(n%4 if n>=4 else n): m.e("\trl a" if k>0 else "\trr a")
        m.e(f"\tanl a,#{(255<<n)&255 if k>0 else 255>>n}")
    def asr(s,m,k):
        for _ in range(k): m.e("\tmov r1,a\n\trlc a\n\tmov a,r1\n\trrc a")
    def lda(s,m,n): m.e(f"\tadd a,#{n}\n\tmov r0,a\n\tmovx a,@r0")
    def ldt(s,m,n): m.e(f"\tcall {n}__get")
    def sta(s,m,n,k):
        w=s.k(k); m.e(f"\tadd a,#{n}")
        if w[0]=="r": m.e(f"\tmov r0,a\n\tmov a,{w}\n\tmovx @r0,a")
        else: m.e("\tmov r1,a"); s.ld(m,("v",k)); m.e("\tmovx @r1,a")
    def sti(s,m,n,q):
        if q[0]=="v" and s.k(q[1])=="r4": m.e(f"\tmov r0,#{n}\n\tcall sti4"); return
        m.e("\tmov r1,a"); s.ld(m,q); m.e(f"\tadd a,#{n}\n\tmov r0,a\n\tmov a,r1\n\tmovx @r0,a")
    def ldi(s,m,n,q):
        if n in m.tab: s.ld(m,q); s.ldt(m,n)
        elif q[0]=="v" and s.k(q[1])=="r4": m.e(f"\tmov a,#{n}\n\tcall ldi4")
        else: s.ld(m,q); s.lda(m,n)
    def br(s,m,k,q,l):
        if k in("eq","ne"):
            if q!=("#",0): s.al(m,"xrl",q)
            m.e(f"\t{'jz' if k=='eq' else 'jnz'} {l}"); return
        if q[0]=="#":
            if q[1]==0:
                if k=="ge": m.e(f"\tjmp {l}")
                return
            m.e(f"\tadd a,#{256-q[1]}\n\t{'jnc' if k=='lt' else 'jc'} {l}"); return
        m.e("\tcpl a"); s.al(m,"add",q); m.e(f"\t{'jc' if k=='lt' else 'jnc'} {l}")
    def brn(s,m,w,l): m.e(("" if w else "\tcpl a\n")+f"\tjb7 {l}")
    def jmp(s,m,l): m.e(f"\tjmp {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): m.e(f";;; {n}\n{n}:")
    def call(s,m,n): m.e(f"\tcall {n}")
    def ret(s,m): m.e("\tret")
    def inc(s,m,n,up):
        w=s.k(n); o="inc" if up else "dec"
        if w[0]=="r": m.e(f"\t{o} {w}")
        elif w=="i" and up: m.e(f"\tmov r0,#{n}\n\tinc @r0")
        else: x="" if w=="i" else "x"; m.e(f"\tmov r0,#{n}\n\tmov{x} a,@r0\n\t{o} a\n\tmov{x} @r0,a")
def tidy(t):
    # small savings on the finished text
    import re
    L=[l for l in t.split("\n") if l.strip()]; go=True
    LAB=re.compile(r"(L\d+):$")
    while go:
        go=False; out=[]; i=0
        used=set(w for l in L if not LAB.match(l) for w in re.findall(r"\bL\d+\b",l)); r0=None; A=None
        while i<len(L):
            l=L[i]; n=L[i+1] if i+1<len(L) else ""; n2=L[i+2] if i+2<len(L) else ""; g=LAB.match(l); a=re.match(r"\tmov (r\d),a$",l); b=re.match(r"\tj(z|nz|c|nc) (L\d+)$",l); c=re.match(r"\tjmp (L\d+)$",n)
            if g and g[1] not in used: go=True; i+=1; continue
            if g or l[0]!="\t" or l.startswith("\tcall"): r0=None
            if g or l[0]!="\t" or l.startswith("\tcall") : A=None
            elif l=="\tclr a":
                if A==0: go=True; i+=1; continue
                A=0
            elif l=="\tmov a,@r0" and out[-1]=="\tmov @r0,a": go=True; i+=1; continue
            elif not re.match(r"\tmovx? (@r\d|r\d),|\tj|\t(inc|dec) [@r]",l): A=None
            nx=" ".join(L[i+3:i+5])
            if re.match(r"\tmov a,#",l) and re.match(r"\tmov r0,#",n) and n2=="\tmov @r0,a" and re.match(r"(\tmov r0,#\S+ )?\t(clr a|mov a,)",nx): out+=[n,"\tmov @r0,"+l[7:]]; i+=3; go=True; r0=n[8:]; continue
            z=re.match(r"\tmov r0,(#\S+)$",l)
            if z:
                if z[1]==r0: go=True; i+=1; continue
                r0=z[1]
            elif re.match(r"\t(mov|inc|dec) r0",l): r0=None
            if a and n==f"\tmov a,{a[1]}": out.append(l); go=True; i+=2; continue
            if l=="\tret" and n=="\tret" or l.startswith("\tjmp ") and n[:1]=="\t" : out.append(l); go=True; i+=2; continue
            if b and c and n2==b[2]+":": out.append(f"\tj{dict(z='nz',nz='z',c='nc',nc='c')[b[1]]} {c[1]}"); go=True; i+=2; continue
            c=re.match(r"\tjmp (L\d+)$",l)
            if c and n==c[1]+":": go=True; i+=1; continue
            q=re.match(r"\tmov a,(#\S+)$",l) if l!="\tclr a" else re.match("(.*)",l)
            v="#0" if l=="\tclr a" else q[1] if q else None
            if v and re.match(r"\tmov r[2-7],a$",n) and (n2=="\tclr a" or re.match(r"\tmov a,",n2)): out.append(n.replace(",a",","+v)); go=True; A=None; i+=2; continue
            out.append(l); i+=1
        L=out
    return "\n".join(L)+"\n"
