# cas.py: an assembler for the processor of the Casio CFX-9850 (HCD62121) and the back end of mini.py for it.
# "add.b x,y": the result goes into x. y: a register, #number or (P), a pair of registers that points into the memory. Sizes: b 1, w 2, q 4, t 16 bytes
import re
TWO=dict(msk=0x04,test=0x0C,xor=0x10,cmp=0x14,mov=0x18,add=0x3C,sub=0x34,**{"or":0x24,"and":0x2C}); SZ=dict(b=0,w=1,q=2,t=3); LEN=[1,2,4,16]
JMP=dict(jmp=0x88,call=0x8A,jc=0xA2,jz=0xA3,jnc=0xA6,jnz=0xA7); FIX=dict(ret=0x9F,rest=0xFD,block=0x8D)
ONE={"lar=":0xDE,"sp=":0xD6,"=lar":0xE8,"=sp":0xEB,"ds=r":0xDC,"port=":0xF2,"=time":0xE5}; IMM={"ds=":0xDD,"ss=":0xD5,"dsize=":0xD3,"clock":0xB3}
def assemble(text,syms):
    L=[]; S=dict(syms); scope=""
    for l in text.split("\n"):
        r=l.split(";")[0].strip()
        if not r: continue
        lab=None; m=re.match(r"([@\w]+):\s*(.*)$",r)
        if m: lab=m[1]; r=m[2]
        if lab and lab[0]!="@" and lab!=lab.upper(): scope=lab
        q=lambda t: re.sub(r"@(\w+)",lambda m:f"{scope}__{m[1]}",t)
        if lab: lab=q(lab)
        p=r.split(None,1); L.append((l,lab,p[0] if p else None,[q(x.strip()) for x in p[1].split(",")] if len(p)>1 else []))
    for run in range(2):
        out=[]
        def ev(e):
            try: return int(eval(e,{"__builtins__":{}},S))
            except NameError:
                if run: raise SystemExit(f"assembler: {l}")
                return 0
        for l,lab,op,a in L:
            if lab: S[lab]=len(out)
            if op is None: continue
            f,_,z=op.partition(".")
            try:
                if op in FIX: out.append(FIX[op]); continue
                if op in JMP: v=ev(a[0]); out+=[JMP[op],v>>8,v&255]; continue
                if op in ONE: out+=[ONE[op],ev(a[0])]; continue
                if op in IMM: out+=[IMM[op],ev(a[0])&255]; continue
                s=SZ[z]
                if f=="shl": out+=[0x28+s,ev(a[0])]; continue
                if f=="shr": out+=[0x20+s,ev(a[0]) if s==0 else 0x80|ev(a[0])+LEN[s]-1]; continue
                if f=="shl4": out+=[0x08+s,ev(a[0])]; continue
                if f=="shr4": out+=[0x08+s,0x80|ev(a[0])+LEN[s]-1]; continue
                if f=="put": out+=[0xC4+s,0,0x80|ev(a[0])]; continue      # to where LAR points, and on
                if f=="get": out+=[0xC4+s,0,ev(a[0])]; continue
                o=TWO[f]+s; x,y=a
                if x[0]=="(":
                    p=ev(x[1:-1]); assert not run or 0x40<=p<0x80
                    if y[0]=="#": out+=[o+0x40,0x80|p&63,ev(y[1:])&255]
                    else: out+=[o+0x40,p&63,0x80|ev(y)]
                elif y[0]=="(": p=ev(y[1:-1]); assert not run or 0x40<=p<0x80; out+=[o+0x40,p&63,ev(x)]
                elif y[0]=="#":
                    v=ev(y[1:])
                    if f=="mov" and s==1: out+=[0xC1,ev(x),v&255,v>>8&255]
                    else: assert -128<=v<256,l; out+=[o,0x80|ev(x),v&255]
                else: assert not run or max(ev(x),ev(y))<128,l; out+=[o,ev(y),ev(x)]
            except (KeyError,ValueError,IndexError) as x: raise SystemExit(f"assembler: {l} {x!r}")
    return bytes(out),S
class Casio:
    """a value: register A. Most variables are registers, arrays lie in the memory; $name becomes one or the other"""
    def __init__(s,extern,where): s.extern=extern; s.where=where; s.pairs=set()
    def func(s,m,n): m.e(f"{n}:")
    def ret(s,m): m.e("\tret")
    def label(s,m,l): m.e(f"{l}:")
    def jmp(s,m,l): m.e(f"\tjmp {l}")
    def call(s,m,n): m.e(f"\tcall {n}")
    def q(s,q): return f"#{q[1]&255}" if q[0]=="#" else "$"+q[1]
    def ld(s,m,q): m.e(f"\tmov.b A,{s.q(q)}")
    def st(s,m,n): m.e(f"\tmov.b ${n},A")
    def op(s,m,o,q):
        if q[0]=="#" and q[1]&255==0 and o in "+-|^": return
        m.e(f"\t{dict(zip('+-&|^',('add','sub','and','or','xor')))[o]}.b A,{s.q(q)}")
    def neg(s,m): m.e("\txor.b A,#255"); m.e("\tadd.b A,#1")
    def shift(s,m,k):
        if abs(k)>=4: m.e(f"\t{'shl4' if k>0 else 'shr4'}.b A"); k-=4 if k>0 else -4
        for _ in range(abs(k)): m.e("\tshl.b A" if k>0 else "\tshr.b A")
    def addr(s,m,n,x): m.e(f"\tARR {n} {x}")
    def ldt(s,m,n): s.addr(m,n,"A"); m.e("\tmov.b A,(Q)")
    lda=ldt
    def ldi(s,m,n,q): s.addr(m,n,s.q(q)); m.e("\tmov.b A,(Q)")
    def sti(s,m,n,q): s.addr(m,n,s.q(q)); m.e("\tmov.b (Q),A")
    def sta(s,m,n,k): s.addr(m,n,"A"); m.e(f"\tmov.b A,${k}"); m.e("\tmov.b (Q),A")
    def inc(s,m,n,up): m.e(f"\t{'add' if up else 'sub'}.b ${n},#1")
    def loopdown(s,m,n,l): s.inc(m,n,False); m.e(f"\tjnc {l}")
    def brn(s,m,want,l): m.e("\tcmp.b A,#128"); m.e(f"\t{'jnc' if want else 'jc'} {l}")
    def br(s,m,k,q,l): m.e(f"\tcmp.b A,{s.q(q)}"); m.e(f"\t{dict(eq='jz',ne='jnz',lt='jc',ge='jnc')[k]} {l}")
    def add2(s,m,h,l,dh,dl): s.pairs.update({(l,h),(dl,dh)}); m.e(f"\tadd.w ${l},${dl}")
    def do_mulh(s,m,x): # out of a table of all products, a segment of its own
        a,b=x.args
        if m.simple(a) and not m.simple(b): a,b=b,a
        q=m.simple(b)
        if not q: m.ex(b); t=m.temp(); s.st(m,t); m.ex(a); q=("v",t); m.free()
        else: m.ex(a)
        m.e("\tmov.b Q+1,A"); m.e(f"\tmov.b Q,{s.q(q)}"); m.e("\tds= 0x21"); m.e("\tmov.b A,(Q)"); m.e("\tds= 0x40")
def resolve(lines,reg,mem):
    o=[]
    def add(n): b,_,k=n.partition("+"); return mem[b]+int(k or 0)
    for l in lines:
        p=l.split()
        if p and p[0]=="ARR":
            a=mem[p[1]]; x=p[2]
            o+=one(f"\tmov.b Q,{x}",reg,add)
            if a&255: o.append(f"\tadd.b Q,#{a&255}")
            o.append(f"\tmov.b Q+1,#{a>>8}"); continue
        o+=one(l,reg,add)
    return "\n".join(o)
def one(l,reg,add):
    v=re.findall(r"\$([\w+]+)",l); o=[]
    for n in v:
        if n in reg: l=l.replace("$"+n,str(reg[n]),1)
        else: assert sum(x not in reg for x in v)==1,l; o.append(f"\tmov.w P,#{add(n)}"); l=l.replace("$"+n,"(P)",1)
    return o+[l]
