# lh.py: an assembler for the LH5801, the processor of the Sharp PC-1500, and the back end of mini.py for it.
# (x) (y) (u): the memory where a pair of registers points; [n]: an address; io before a command: the second memory with the ports
import re
R3={"x":0x00,"y":0x10,"u":0x20}; MO=dict(sbc=1,adc=3,lda=5,cpa=7,**{"and":9,"or":0xB,"eor":0xD,"sta":0xE,"bit":0xF})
PL=dict(ret=0x9A,rti=0x8A,rec=0xF9,sec=0xFB,shl=0xD9,shr=0xD5,rol=0xDB,ror=0xD1,inca=0xDD,deca=0xDF,aex=0xF1,tin=0xF5,cin=0xF7,nop=0x38)
FD=dict(rie=0xBE,sie=0x81,pusha=0xC8,popa=0x8A,pushx=0x88,pushy=0x98,pushu=0xA8,popx=0x0A,popy=0x1A,popu=0x2A,dpon=0xC1,xy=0x18,xu=0x28,yx=0x5A,ux=0x6A,adrx=0xCA,adry=0xDA,adru=0xEA)
BR=dict(jnc=0x81,jc=0x83,jnz=0x89,jz=0x8B); OP=dict(jnc="jc",jc="jnc",jnz="jz",jz="jnz")
def assemble(text,syms,org):
    L=[]; S=dict(syms); scope=""
    for l in text.split("\n"):
        r=l.split(";")[0].strip()
        if not r: continue
        lab=None; m=re.match(r"([@\w]+):\s*(.*)$",r)
        if m: lab=m[1]; r=m[2]
        if lab and lab[0]!="@" and lab!=lab.upper(): scope=lab
        q=lambda t: re.sub(r"@(\w+)",lambda m:f"{scope}__{m[1]}",t)
        if lab: lab=q(lab)
        p=r.split(None,1); L.append([l,lab,p[0] if p else None,q(p[1].strip()) if len(p)>1 else "",0])
    def one(i,pc,fin):
        l,lab,op,a,long=L[i]
        def ev(e):
            try: return int(eval(e,{"__builtins__":{}},S))
            except NameError:
                if fin: raise SystemExit(f"assembler: {l}")
                return pc
        pre=[]
        if op=="io": pre=[0xFD]; op,a=(a.split(None,1)+[""])[:2]
        if op in PL: return [PL[op]]
        if op in FD: return [0xFD,FD[op]]
        if op=="ds": return [0]*ev(a)
        if op in("jmp","call"):
            v=ev(a); return [0xBA if op=="jmp" else 0xBE,v>>8,v&255]
        if op in BR or op=="bra":
            if not long:
                d=ev(a)-pc-2
                if abs(d)<256:
                    c=0x8E if op=="bra" else BR[op]; return [c+(16 if d<0 else 0),abs(d)]
                if fin: raise SystemExit(f"too far: {l}")
                L[i][4]=1; return [0,0]
            v=ev(a); return [0xBA,v>>8,v&255] if op=="bra" else [BR[OP[op]],3,0xBA,v>>8,v&255]
        if op=="lop": d=pc+2-ev(a); assert 0<=d<256 or not fin,l; return [0x88,d&255]
        if op=="sp": v=ev(a); return [0xAA,v>>8,v&255]
        m=re.match(r"(inc|dec)([xyu])$",op)
        if m: return [R3[m[2]]+(0x44 if m[1]=="inc" else 0x46)]
        m=re.match(r"(inc|dec)([xyu])([lh])$",op)
        if m: return ([0xFD] if m[3]=="h" else [])+[R3[m[2]]+(0x40 if m[1]=="inc" else 0x42)]
        m=re.match(r"(lin|sin|lde|sde)$",op)
        if m: return [R3[a]+dict(sin=0x41,sde=0x43,lin=0x45,lde=0x47)[op]]
        m=re.match(r"ld([xyu])$",op) # both halves
        if m: v=ev(a); return [R3[m[1]]+0x48,v>>8,R3[m[1]]+0x4A,v&255]
        m=re.match(r"ld([xyu])([lh])$",op)
        if m:
            if a=="a": return [R3[m[1]]+(8 if m[2]=="h" else 10)]
            return [R3[m[1]]+(0x48 if m[2]=="h" else 0x4A),ev(a[1:])&255]
        m=re.match(r"cp([xyu])([lh])$",op)
        if m: return [R3[m[1]]+(0x4C if m[2]=="h" else 0x4E),ev(a[1:])&255]
        if op in MO:
            k=MO[op]; m=re.match(r"([xyu])([lh])$",a)
            if m: return [R3[m[1]]+(0x80 if m[2]=="h" else 0)+dict(sbc=0,adc=2,lda=4,cpa=6)[op]]
            if a[0]=="(" : return pre+[R3[a[1]]+k]
            if a[0]=="#": return [0xB0+k,ev(a[1:])&255]
            v=ev(a[1:-1]); return pre+[0xA0+k,v>>8,v&255]
        if op in("andm","orm","bitm","addm"): # the memory with a number
            m,n=[x.strip() for x in a.split(",")]; k=dict(andm=9,orm=0xB,bitm=0xD,addm=0xF)[op]; n=ev(n[1:])&255
            if m[0]=="(": return pre+[R3[m[1]]+0x40+k,n]
            v=ev(m[1:-1]); return pre+[0xE0+k,v>>8,v&255,n]
        raise SystemExit(f"assembler: unknown {l}")
    for run in range(40):
        pc=org; same=True; was=sum(x[4] for x in L)
        for i,x in enumerate(L):
            if x[1]:
                if S.get(x[1])!=pc: S[x[1]]=pc; same=False
            if x[2]: pc+=len(one(i,pc,False))
        if same and was==sum(x[4] for x in L): break
    out=[]
    for i,x in enumerate(L):
        if x[2]: out+=one(i,org+len(out),True)
    return bytes(out),S
class Sharp:
    """a value: register A; arrays through X, U keeps a value for a moment"""
    def __init__(s,extern): s.extern=extern
    def func(s,m,n): m.e(f"{n}:")
    def ret(s,m): m.e("\tret")
    def label(s,m,l): m.e(f"{l}:")
    def jmp(s,m,l): m.e(f"\tbra {l}")
    def call(s,m,n): m.e(f"\tcall {n}")
    def q(s,q): return f"#{q[1]&255}" if q[0]=="#" else f"[{q[1]}]"
    def ld(s,m,q): m.e(f"\tlda {s.q(q)}")
    def st(s,m,n): m.e(f"\tsta [{n}]")
    def op(s,m,o,q):
        if q[0]=="#":
            if q[1]&255==0 and o in "+-|^": return
            if q[1]&255==1 and o in "+-": m.e("\tinca" if o=="+" else "\tdeca"); return
        if o in "+-": m.e("\trec" if o=="+" else "\tsec")
        m.e(f"\t{dict(zip('+-&|^',('adc','sbc','and','or','eor')))[o]} {s.q(q)}")
    def neg(s,m): m.e("\teor #255"); m.e("\tinca")
    def shift(s,m,k):
        if k>=4: m.e("\taex"); m.e("\tand #0xF0"); k-=4
        if k<=-4: m.e("\taex"); m.e("\tand #15"); k+=4
        for _ in range(abs(k)): m.e("\tshl" if k>0 else "\tshr")
    def addr(s,m,n): m.e(f"\trec\n\tadc #{n}&255\n\tldxl a\n\tldxh #{n}>>8") # no array crosses a page
    def ldt(s,m,n): s.addr(m,n); m.e("\tlda (x)")
    lda=ldt
    def sta(s,m,n,k): s.addr(m,n); m.e(f"\tlda [{k}]"); m.e("\tsta (x)")
    def sti(s,m,n,q): m.e("\tldul a"); s.ld(m,q); s.addr(m,n); m.e("\tlda ul"); m.e("\tsta (x)")
    def inc(s,m,n,up): m.e(f"\taddm [{n}],#{1 if up else 255}")
    def loopdown(s,m,n,l): s.inc(m,n,False); m.e(f"\tjc {l}")
    def brn(s,m,want,l): m.e("\tcpa #128"); m.e(f"\t{'jc' if want else 'jnc'} {l}")
    def br(s,m,k,q,l):
        if q!=("#",0) or k in("lt","ge"): m.e(f"\tcpa {s.q(q)}")
        else: m.e("\tcpa #0")
        m.e(f"\t{dict(eq='jz',ne='jnz',lt='jnc',ge='jc')[k]} {l}")
    def add2(s,m,h,l,dh,dl): m.e(f"\tlda [{l}]\n\trec\n\tadc [{dl}]\n\tsta [{l}]\n\tlda [{h}]\n\tadc [{dh}]\n\tsta [{h}]")
