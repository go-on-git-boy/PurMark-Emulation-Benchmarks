# gen2650.py : turns the steps of c16.py into code for the Signetics 2650. The accumulator is R1 (high) and R2 (low), a second number is R0 (high) and R3 (low). Words lie in the memory with the high byte first.
# The processor reaches only the 8 KB in which the instruction lies; in the other pages every variable is reached over a pointer at the end of the page
class Gen:
    def __init__(s,c,first): s.c=c; s.o=[]; s.pool={}; s.page=first; s.n=0; s.direct=True; s.tmp=set(); s.k=0; s.fun=None
    Z={"I":2,"Z":1}
    def e(s,op,a=""): 
        s.o.append(f"\t{op}\t{a}".rstrip()); n=op.split(",")[0]
        s.n+=1 if n in("RRL","RRR","RETC") or n[-1]=="Z" else 2 if n in("CPSL","PPSL","CPSU","PPSU") or n[-1] in "IR" else 3
    def m(s,o,d=0):        # an address as operand
        n=o if isinstance(o,str) else (o[0] if o[0] in s.tmp else "v."+o[0])+(f"+{o[1]+d}" if o[1]+d else "")
        if isinstance(o,str) and d: n+=f"+{d}"
        if s.direct: return n
        if n not in s.pool: s.pool[n]=f"q{s.page}.{len(s.pool)}"
        return "*"+s.pool[n]
    def new(s): s.k+=1; return f"_g{s.k}"
    def lab(s,n): s.o.append(n+":")
    def ld(s,k,o,h="R1",l="R2"):
        e=s.e
        if k=="i": 
            e(f"LODI,{h}",o>>8); e(f"LODI,{l}",o&255)
        elif k=="a": n="v."+o[0]+(f"+{o[1]}" if o[1] else ""); e(f"LODI,{h}",f"({n})/256"); e(f"LODI,{l}",f"({n})%256")
        elif k=="w": e(f"LODA,{h}",s.m(o)); e(f"LODA,{l}",s.m(o,1))
        elif k=="b": e(f"LODI,{h}",0); e(f"LODA,{l}",s.m(o))
        elif k=="c": g=s.new(); e(f"LODI,{h}",0); e(f"LODA,{l}",s.m(o)); e("BCFR,LT",g); e(f"LODI,{h}",255); s.lab(g)
    def P(s): return f"p{s.page}"
    def ptr(s): s.e("STRA,R1",s.P()); s.e("STRA,R2",s.P()+"+1")
    def ldi(s,k):        # value at the address in P
        if k=="w": s.e("LODI,R3",1); s.e("LODA,R0",f"*{s.P()},R3"); s.e("STRZ","R2"); s.e("LODA,R1","*"+s.P())
        else:
            s.e("LODI,R1",0); s.e("LODA,R2","*"+s.P())
            if k=="c": g=s.new(); s.e("BCFR,LT",g); s.e("LODI,R1",255); s.lab(g)
    def run(s,code):
        e=s.e; depth=0; i=0
        while i<len(code):
            x=code[i]; p=x[0]; nx=code[i+1] if i+1<len(code) else ("",); i+=1
            if p=="func": s.fun=x[1]; s.lab("f."+x[1]); depth=0
            elif p=="label": s.lab(x[1])
            elif p=="ld": s.ld(*x[1:])
            elif p=="ldi": s.ptr(); s.ldi(x[1])
            elif p=="st":
                if x[1]=="w": e("STRA,R1",s.m(x[2])); e("STRA,R2",s.m(x[2],1))
                else: e("STRA,R2",s.m(x[2]))
            elif p=="push": t=f"t.{s.fun}.{depth}"; s.tmp.add(t); depth+=1; e("STRA,R1",s.m((t,0))); e("STRA,R2",s.m((t,1)))
            elif p=="ldt":
                t=f"t.{s.fun}.{depth-1}"; e("LODA,R1",s.m((t,0))); e("LODA,R2",s.m((t,1))); s.ptr(); s.ldi(x[1])
            elif p=="sti":
                depth-=1; t=f"t.{s.fun}.{depth}"; e("LODA,R0",s.m((t,0))); e("LODA,R3",s.m((t,1))); e("STRA,R0",s.P()); e("STRA,R3",s.P()+"+1")
                if x[1]=="w": e("STRA,R1","*"+s.P()); e("LODZ","R2"); e("LODI,R3",1); e("STRA,R0",f"*{s.P()},R3")
                else: e("STRA,R2","*"+s.P())
            elif p=="inc":
                k,o,z=x[1:]; r="R3"
                if k!="w": e("CPSL","C") if z>0 else e("PPSL","C"); e("LODA,R3",s.m(o)); e("ADDI,R3" if z>0 else "SUBI,R3",abs(z)); e("STRA,R3",s.m(o))
                else:
                    a,b=("ADDI","CPSL") if z>0 else ("SUBI","PPSL"); e(b,"C"); e("LODA,R3",s.m(o,1)); e(a+",R3",abs(z)); e("STRA,R3",s.m(o,1)); e("LODA,R3",s.m(o)); e(a+",R3",0); e("STRA,R3",s.m(o))
            elif p=="neg": e("BSTA,UN","h.neg")
            elif p=="sext": g=s.new(); e("LODI,R1",0); e("IORI,R2",0); e("BCFR,LT",g); e("LODI,R1",255); s.lab(g)
            elif p=="jmp": e("BCTA,UN",x[1])
            elif p in("jz","jnz"): e("LODZ","R1"); e("IORZ","R2"); e("BCTA,EQ" if p=="jz" else "BCFA,EQ",x[1])
            elif p=="call": e("BSTA,UN","f."+x[1])
            elif p=="ret": e("RETC,UN")
            else:
                k,o=(x+(None,))[1:3]
                if k=="s":
                    depth-=1; t=f"t.{s.fun}.{depth}"; k,o="w",(t,0)
                    if p not in("add","mul","and","or","xor","eq","ne"):        # the left side lies in the memory, the right one is in the accumulator
                        u=f"t.{s.fun}.x"; s.tmp.add(u); e("STRA,R1",s.m((u,0))); e("STRA,R2",s.m((u,1))); s.ld("w",o); o=(u,0)
                q=self_=None
                if p in("add","sub"):
                    a,b=("ADD","CPSL") if p=="add" else ("SUB","PPSL")
                    if k=="c": s.ld(k,o,"R0","R3"); e("BSTA,UN","h."+p); continue
                    if k=="a": n="v."+o[0]+(f"+{o[1]}" if o[1] else ""); h,l=f"({n})/256",f"({n})%256"
                    elif k=="i": h,l=o>>8,o&255
                    e(b,"C")
                    if k in"ai": e(a+"I,R2",l); e(a+"I,R1",h)
                    elif k=="b": e(a+"A,R2",s.m(o)); e(a+"I,R1",0)
                    else: e(a+"A,R2",s.m(o,1)); e(a+"A,R1",s.m(o))
                elif p in("and","or","xor"):
                    a={"and":"AND","or":"IOR","xor":"EOR"}[p]
                    if k=="i":
                        h,l=o>>8,o&255; idle=255 if p=="and" else 0
                        if p=="and" and h==0: e("LODI,R1",0)
                        elif h!=idle: e(a+"I,R1",h)
                        if l!=idle: e(a+"I,R2",l)
                    elif k=="w": e(a+"A,R1",s.m(o)); e(a+"A,R2",s.m(o,1))
                    elif k=="b": (e("LODI,R1",0) if p=="and" else None); e(a+"A,R2",s.m(o))
                    else: raise Exception(x)
                elif p in("shl","shru","shrs") and k=="i" and o<=9:
                    if o>=8:
                        if p=="shl": e("LODZ","R2"); e("STRZ","R1"); e("LODI,R2",0)
                        else:
                            e("LODZ","R1"); e("STRZ","R2")
                            if p=="shru": e("LODI,R1",0)
                            else: g=s.new(); e("LODI,R1",0); e("IORI,R2",0); e("BCFR,LT",g); e("LODI,R1",255); s.lab(g)
                        o-=8
                    for _ in range(o):
                        if p=="shl": e("CPSL","C"); e("RRL,R2"); e("RRL,R1")
                        elif p=="shru": e("CPSL","C"); e("RRR,R1"); e("RRR,R2")
                        else: e("LODZ","R1"); e("RRL,R0"); e("RRR,R1"); e("RRR,R2")
                elif p in("shl","shru","shrs","mul","divu","divs","modu","mods"): s.ld(k,o,"R0","R3"); e("BSTA,UN","h."+p)
                else:        # comparison: how the second number compares with the accumulator
                    s.ld(k,o,"R0","R3"); e("BSTA,UN","h.cmps" if p[-1]=="s" else "h.cmpu"); t={"eq":("T","EQ"),"ne":("F","EQ"),"lt":("T","GT"),"le":("F","LT"),"gt":("T","LT"),"ge":("F","GT")}[p[:2]]
                    if nx[0] in("jz","jnz"): i+=1; w=t[0] if nx[0]=="jnz" else {"T":"F","F":"T"}[t[0]]; e(f"BC{w}A,{t[1]}",nx[1])
                    else: g=s.new(); e("LODI,R1",0); s.o.append(f"\tLODI,R2\t1"); s.n+=2; raise Exception("value of a comparison")
    def endpage(s):
        o=[f"p{s.page}:\tDW\t0"]+[f"{v}:\tDW\t{k}" for k,v in s.pool.items()]; s.pool={}; return o
