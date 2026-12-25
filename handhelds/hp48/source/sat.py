# sat.py: an assembler for the Saturn processor (4 bits at a time) and the back end of mini.py for it.
# Lines: "label: op field,args ; remark", "@name" is a label inside the last large one. Data: bytes, adr (5 nibbles), nibs, org, ds
import re
F=dict(p=0,wp=1,xs=2,x=3,s=4,m=5,b=6,w=7); REG="abcd"
COPY={"a=b":4,"b=c":5,"c=a":6,"d=c":7,"b=a":8,"c=b":9,"a=c":10,"c=d":11,"abex":12,"bcex":13,"acex":14,"cdex":15}
ADD={"a=a+b":0,"b=b+c":1,"c=c+a":2,"d=d+c":3,"a=a+a":4,"b=b+b":5,"c=c+c":6,"d=d+d":7,"b=b+a":8,"c=c+b":9,"a=a+c":10,"c=c+d":11,"a=a-1":12,"b=b-1":13,"c=c-1":14,"d=d-1":15}
SUB={"a=a-b":0,"b=b-c":1,"c=c-a":2,"d=d-c":3,"a=a+1":4,"b=b+1":5,"c=c+1":6,"d=d+1":7,"b=b-a":8,"c=c-b":9,"a=a-c":10,"c=c-d":11,"a=b-a":12,"b=c-b":13,"c=a-c":14,"d=c-d":15}
LOG={"a=a&b":0,"b=b&c":1,"c=c&a":2,"d=d&c":3,"b=b&a":4,"c=c&b":5,"a=a&c":6,"c=c&d":7}
for k,v in list(LOG.items()): LOG[k.replace("&","!")]=v+8
SH={}
for i,r in enumerate(REG): COPY[f"{r}=0"]=i; SH[f"{r}sl"]=i; SH[f"{r}sr"]=4+i; SH[f"{r}=-{r}"]=8+i; SH[f"{r}=-{r}-1"]=12+i
CMP1={}; CMP2={}
for i,(l,r) in enumerate(("ab","bc","ca","dc")):
    for x,y in((l,r),(r,l)): CMP1[f"?{x}={y}"]=i; CMP1[f"?{x}#{y}"]=4+i
    CMP2[f"?{l}>{r}"]=i; CMP2[f"?{l}<{r}"]=4+i; CMP2[f"?{l}>={r}"]=8+i; CMP2[f"?{l}<={r}"]=12+i
    CMP2[f"?{r}<{l}"]=i; CMP2[f"?{r}>{l}"]=4+i; CMP2[f"?{r}<={l}"]=8+i; CMP2[f"?{r}>={l}"]=12+i
for i,r in enumerate(REG): CMP1[f"?{r}=0"]=8+i; CMP1[f"?{r}#0"]=12+i
FIX={"rtn":[0,1],"rtnsc":[0,2],"rtncc":[0,3],"sethex":[0,4],"rstk=c":[0,6],"c=rstk":[0,7],"rti":[0,15],"d0=a":[1,3,0],"d1=a":[1,3,1],"ad0ex":[1,3,2],"ad1ex":[1,3,3],"d0=c":[1,3,4],"d1=c":[1,3,5],"cd0ex":[1,3,6],"cd1ex":[1,3,7],"d0=cs":[1,3,12],"d1=cs":[1,3,13],
 "out=c":[8,0,1],"config":[8,0,5],"unconfig":[8,0,4],"intoff":[8,0,8,15],"pc=a":[8,1,11,2],"pc=c":[8,1,11,3],"aslc":[8,1,0],"bslc":[8,1,1],"cslc":[8,1,2],"dslc":[8,1,3],"asrc":[8,1,4],"csrc":[8,1,6]}
MEM={f"dat{d}={r}":(0 if r=="a" else 4)+d for d in(0,1) for r in"ac"}; MEM.update({f"{r}=dat{d}":2+(0 if r=="a" else 4)+d for d in(0,1) for r in"ac"})
nib=lambda v,n: [v>>4*i&15 for i in range(n)]
def fld(op,k,f): # the two families: whole numbers and copies
    if op in ADD: return [12,ADD[op]] if f=="a" else [10,F[f],ADD[op]]
    if op in SUB: return [14,SUB[op]] if f=="a" else [11,F[f],SUB[op]]
    if op in COPY: return [13,COPY[op]] if f=="a" else [10,F[f]+8,COPY[op]]
    if op in SH: return [15,SH[op]] if f=="a" else [11,F[f]+8,SH[op]]
    if op in LOG: return [0,14,15 if f=="a" else F[f],LOG[op]]
INV={"=":"#","#":"=","<":">=",">=":"<",">":"<=","<=":">"}
def test(op,a):
    m=re.match(r"\?([ac])bit=([01])$",op)
    if m: return [8,0,8,(6 if m[1]=="a" else 10)+int(m[2]),a[0]]
    m=re.match(r"\?st=([01])$",op)
    if m: return [8,6+int(m[1]),a[0]]
    if op in CMP1: return [8,10,CMP1[op]] if a[0]=="a" else [9,F[a[0]],CMP1[op]]
    return [8,11,CMP2[op]] if a[0]=="a" else [9,F[a[0]]+8,CMP2[op]]
def turn(op):
    if op[-2:] in("=0","=1") and ("bit" in op or "st" in op): return op[:-1]+("1" if op[-1]=="0" else "0")
    return re.sub(r"(>=|<=|=|#|<|>)",lambda m:INV[m[1]],op,count=1)
def assemble(text,syms):
    L=[]; S=dict(syms); scope=""
    for n,l in enumerate(text.split("\n")):
        r=l.split(";")[0].strip()
        if not r: continue
        lab=None; m=re.match(r"([@\w]+):\s*(.*)$",r)
        if m: lab=m[1]; r=m[2]
        if lab and lab[0]!="@" and lab!=lab.upper(): scope=lab
        q=lambda t: re.sub(r"@(\w+)",lambda m:f"{scope}__{m[1]}",t)
        if lab: lab=q(lab)
        p=r.split(None,1); L.append([l,lab,p[0].lower() if p else None,[q(x.strip()) for x in p[1].split(",")] if len(p)>1 else [],0])
    def one(i,pc,final):
        l,lab,op,a,long=L[i]
        def ev(e):
            if e.isdigit(): return int(e)
            try: return int(eval(e,{"__builtins__":{}},S))
            except NameError:
                if final: raise SystemExit(f"assembler: {l}")
                return pc
        def dis(t,base,n):
            d=ev(t)-base
            if not -(1<<4*n-1)<=d<1<<4*n-1 or d==0:
                if final: raise SystemExit(f"too far: {l}")
                L[i][4]=1; d=0
            return nib(d,n)
        try:
            if op=="ds": return [0]*ev(a[0])
            if op=="nibs": return [ev(x)&15 for x in a]
            if op in FIX: return FIX[op]
            if op in MEM:
                f=a[0]
                if f in "ab" and f: return [1,4,MEM[op]+(8 if f=="b" else 0)]
                if f in F: return [1,5,MEM[op],F[f]]
                return [1,5,8+MEM[op],int(f)-1]
            if op[0]=="?":
                rt=a[-1]=="rtn"; t=a[0] if a[0] in F or a[0]=="a" else ev(a[0])
                if rt: return test(op,[t])+[0,0]
                if not long:
                    k=test(op,[t]); return k+dis(a[-1],pc+len(k),2)
                k=test(turn(op),[t]); return k+nib(8,2)+[8,12]+dis(a[-1],pc+len(k)+4,4)
            if op in("goc","gonc"):
                c=4 if op=="goc" else 5
                if not long: return [c]+dis(a[0],pc+1,2)
                return [9-c]+nib(8,2)+[8,12]+dis(a[0],pc+5,4)
            if op=="jmp": return [6]+dis(a[0],pc+1,3) if not long else [8,12]+dis(a[0],pc+2,4)
            if op=="call": return [7]+dis(a[0],pc+4,3) if not long else [8,14]+dis(a[0],pc+6,4)
            m=re.match(r"d([01])=\((\d)\)$",op)
            if m: n=int(m[2]); return [1,{2:9,4:10,5:11}[n]+4*int(m[1])]+nib(ev(a[0]),n)
            m=re.match(r"d([01])=d\1([+-])$",op)
            if m: # any amount up to 256
                v=ev(a[0]); o=[]; c={"0+":6,"1+":7,"0-":8,"1-":12}[m[1]+m[2]]
                while v>0: o+=[1,c,min(v,16)-1]; v-=16
                return o
            m=re.match(r"([ac])=\((\d)\)$",op)
            if m: n=int(m[2]); return ([3,n-1] if m[1]=="c" else [8,0,8,2,n-1])+nib(ev(a[0]),n)
            m=re.match(r"([abcd])srb$",op)
            if m: return [8,1,9,15 if a[0]=="a" else F[a[0]],REG.index(m[1])]
            m=re.match(r"([abcd])=\1([+-])con$",op)
            if m: return [8,1,8,15 if a[0]=="a" else F[a[0]],REG.index(m[1])+(8 if m[2]=="-" else 0),ev(a[1])-1]
            m=re.match(r"r(\d)=([ac])$",op)
            if m: return [8,1,10,15 if a[0]=="a" else F[a[0]],0,int(m[1])+(8 if m[2]=="c" else 0)] if a[0]!="w" else [1,0,int(m[1])+(8 if m[2]=="c" else 0)]
            m=re.match(r"([ac])=r(\d)$",op)
            if m: return [8,1,10,15 if a[0]=="a" else F[a[0]],1,int(m[2])+(8 if m[1]=="c" else 0)] if a[0]!="w" else [1,1,int(m[2])+(8 if m[1]=="c" else 0)]
            m=re.match(r"st=([01])$",op)
            if m: return [8,4+int(m[1]),ev(a[0])]
            if op=="p=": return [2,ev(a[0])]
            r=fld(op,None,a[0])
            if r: return r
        except (KeyError,ValueError,IndexError) as x: raise SystemExit(f"assembler: {l} {x!r}")
        raise SystemExit(f"assembler: unknown {l}")
    for run in range(60):
        pc=0; same=True; was=sum(x[4] for x in L)
        for i,x in enumerate(L):
            if x[2]=="org": pc=int(eval(x[3][0],{},S)); continue
            if x[1]:
                if S.get(x[1])!=pc: S[x[1]]=pc; same=False
            if x[2]: pc+=len(one(i,pc,False))
        if same and was==sum(x[4] for x in L): break
    out={}; pc=0
    for i,x in enumerate(L):
        if x[2]=="org": pc=int(eval(x[3][0],{},S)); continue
        if x[2]:
            for v in one(i,pc,True): assert pc not in out; out[pc]=v; pc+=1
    return out,S,pc
class Saturn:
    """a value: field B of A, the rest of field A stays 0. D0 points at variables, D1 at arrays"""
    def __init__(s,extern): s.extern=extern; s.at=None
    def func(s,m,n): s.at=None; m.e(f"{n}:")
    def ret(s,m): m.e("\trtn")
    def label(s,m,l): s.at=None; m.e(f"{l}:")
    def jmp(s,m,l): m.e(f"\tjmp {l}")
    def call(s,m,n): m.e(f"\tcall {n}"); s.at=None
    def to(s,m,v): m.e(f"\tVAR {v} {s.at or '-'}"); s.at=v
    def c_(s,m,q):
        if q[0]=="#": m.e(f"\tc=(2) {q[1]&255}")
        else: s.to(m,q[1]); m.e("\tc=dat0 b")
    def ld(s,m,q):
        if q==("#",0): m.e("\ta=0 b")
        elif q[0]=="#": m.e(f"\ta=(2) {q[1]&255}")
        else: s.to(m,q[1]); m.e("\ta=dat0 b")
    def st(s,m,n): s.to(m,n); m.e("\tdat0=a b")
    def op(s,m,o,q):
        if q[0]=="#":
            v=q[1]&255
            if o in "|^+-" and v==0: return
            if o=="&" and v==0: m.e("\ta=0 b"); return
            if o=="^" and v==255: m.e("\ta=-a-1 b"); return
            if o in "+-":
                if v>=240: v=256-v; o="-" if o=="+" else "+"
                if v==1: m.e(f"\ta=a{o}1 b"); return
                if v<=16: m.e(f"\ta=a{o}con b,{v}"); return
        s.c_(m,q)
        if o=="^":
            for l in("b=a b","a=a!c b","b=b&c b","a=a-b b"): m.e("\t"+l)
        else: m.e(f"\ta=a{'!' if o=='|' else o}c b")
    def neg(s,m): m.e("\ta=-a b")
    def shift(s,m,k):
        if k>=4: m.e("\tasl b"); k-=4
        if k<=-4: m.e("\tasr b"); k+=4
        for _ in range(abs(k)): m.e("\ta=a+a b" if k>0 else "\tasrb b")
    def addr(s,m,n):
        for l in("a=a+a a",f"c=(5) {n}","a=a+c a","d1=a","a=0 a"): m.e("\t"+l)
    def ldt(s,m,n): s.addr(m,n); m.e("\ta=dat1 b")
    lda=ldt
    def sta(s,m,n,k): s.addr(m,n); s.ld(m,("v",k)); m.e("\tdat1=a b")
    def sti(s,m,n,q): m.e("\tb=a b"); s.ld(m,q); s.addr(m,n); m.e("\ta=b b"); m.e("\tdat1=a b")
    def inc(s,m,n,up): s.to(m,n); m.e("\ta=dat0 b"); m.e(f"\ta=a{'+' if up else '-'}1 b"); m.e("\tdat0=a b")
    def loopdown(s,m,n,l): s.inc(m,n,False); m.e(f"\tgonc {l}")
    def brn(s,m,want,l): m.e(f"\t?abit={int(want)} 7,{l}")
    def br(s,m,k,q,l):
        o=dict(eq="=",ne="#",lt="<",ge=">=")[k]
        if q==("#",0):
            if k in("eq","ne"): m.e(f"\t?a{o}0 b,{l}")
            elif k=="ge": m.e(f"\tjmp {l}")
            return
        s.c_(m,q); m.e(f"\t?a{o}c b,{l}")
    def add2(s,m,h,l,dh,dl): # both halves lie side by side, the low one first
        s.pairs.update({(l,h),(dl,dh)}); s.to(m,dl); m.e("\tc=dat0 4"); s.to(m,l); m.e("\ta=dat0 4"); m.e("\ta=a+c a"); m.e("\tdat0=a 4"); m.e("\ta=0 a")
    pairs=set()
    def do_mulh(s,m,x): # out of a table of all products
        a,b=x.args
        if m.simple(a) and not m.simple(b): a,b=b,a
        q=m.simple(b)
        if not q: m.ex(b); t=m.temp(); s.st(m,t); m.ex(a); q=("v",t); m.free()
        else: m.ex(a)
        m.e("\tasl a"); m.e("\tasl a"); s.ld(m,q); s.addr(m,"MUL"); m.e("\ta=dat1 b")
def resolve(lines,place):
    o=[]
    for l in lines:
        p=l.split()
        if p and p[0]=="VAR":
            n=place(p[1])
            if p[2]!="-":
                v=place(p[2])
                if v==n: continue
                if v>>8==n>>8: o.append(f"\td0=(2) {n&255}"); continue
            o.append(f"\td0=(5) {n}")
        else: o.append(l)
    return "\n".join(o)
