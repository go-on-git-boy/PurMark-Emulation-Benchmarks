# gen1.py : turns the steps of c16.py (words, wordsize 1) into code for the PDP-1, and a small assembler for it. One kind of number: 18 bits in ones' complement
import re
OP=dict(AND=0o02,IOR=0o04,XOR=0o06,XCT=0o10,JDA=0o17,LAC=0o20,LIO=0o22,DAC=0o24,DAP=0o26,DIP=0o30,DIO=0o32,DZM=0o34,ADD=0o40,SUB=0o42,IDX=0o44,ISP=0o46,SAD=0o50,SAS=0o52,MUS=0o54,DIS=0o56,JMP=0o60,JSP=0o62)
SH=dict(RAL=0o661,RIL=0o662,RCL=0o663,SAL=0o665,SIL=0o666,SCL=0o667,RAR=0o671,RIR=0o672,RCR=0o673,SAR=0o675,SIR=0o676,SCR=0o677)
ZERO=dict(SZA=0o640100,SPA=0o640200,SMA=0o640400,SPI=0o642000,SNA=0o650100,SPQ=0o650500,SMQ=0o640500,CLA=0o760200,CMA=0o761000,CLI=0o764000,HLT=0o760400,NOP=0o760000,DPY=0o720007,DPYW=0o730007,RPB=0o730002,EEM=0o724074)	# SMQ skips if not above 0, SPQ if above 0
def gen(code):
    o=[]; e=lambda op,a="": o.append(f"\t{op}\t{a}".rstrip()); F=""; d=0; far=[]; tn=[0]
    N=lambda x: "v."+x[0]+(f"+{x[1]}" if x[1] else "")
    num=lambda v: v-65536 if v>32767 else v
    def tmp(): return f"t.{F}.{d}"
    def lit(v): return f"={v}"
    def src(k,x,un=False): return {"i":lambda:lit(x if un else num(x)),"a":lambda:"="+N(x),"w":lambda:N(x)}[k]()
    def sar(n):
        while n: e("SAR",min(n,9)); n-=min(n,9)
    i=0; last=None
    while i<len(code):
        x=code[i]; p=x[0]; i+=1; nx=code[i] if i<len(code) else ("",); pv=last; last=x
        if p=="func": F=x[1]; assert d==0; o.append(f"f.{F}:"); e("DAC","r."+F)
        elif p=="label": o.append(x[1]+":")
        elif p=="ld":
            if x[1]=="w" and pv==("st","w",x[2]): continue
            if x[1]=="i":
                v=num(x[2])
                if v==0 and nx[0]=="st" and code[i+1][0] in("ld","label","jmp","call","ret","push"): e("DZM",N(nx[2])); i+=1; last=nx; continue
                if v==0: e("CLA")
                elif 0<v<4096: e("LAW",v)
                elif -4096<v<0: e("LAWI",-v)
                else: e("LAC",lit(v))
            elif x[1]=="a": e("LAW",N(x[2]))
            else: e("LAC",N(x[2]))
        elif p=="ldi": e("DAP","*+1"); e("LAC","0")
        elif p=="ldt": e("LACI",f"t.{F}.{d-1}")
        elif p=="st": e("DAC",N(x[2]))
        elif p=="sti": d-=1; e("DACI",tmp())
        elif p=="push": e("DAC",tmp()); d+=1
        elif p=="inc":
            z=x[3]
            if z==1:
                e("IDX",N(x[2]))
                if nx[:1]==("ld",) and nx[2]==x[2]: i+=1
            else: e("LAC",N(x[2])); e("ADD",lit(z)); e("DAC",N(x[2]))
        elif p=="neg": e("CMA"); e("ADD","=0")
        elif p=="jmp": e("JMP",x[1])
        elif p in("jz","jnz"): e("SZA" if p=="jnz" else "SNA"); e("JMP",x[1])
        elif p=="call": e("JSP","f."+x[1])
        elif p=="ret": e("JMPI","r."+F)
        else:
            k=x[1]; v=x[2] if len(x)>2 else None
            if p=="shl": assert k=="i"; e("SAL",v) if v<10 else (e("SAL",9),e("SAL",v-9)); continue
            if p in("shru","shrs"): assert k=="i"; sar(v); continue
            if p=="divs": assert k=="i" and v&(v-1)==0,("div",v); sar(v.bit_length()-1); e("ADD","=0"); continue
            if p=="mul":
                assert k=="i" and v>0; t=f"t.{F}.{d}"; b=bin(v)[3:]; n=0
                if "1" in b: e("DAC",t)
                for c in b+".":
                    n+=c!="."
                    if n and c!="0":
                        while n: e("SAL",min(n,9)); n-=min(n,9)
                        if c=="1": e("ADD",t)
                continue
            if k=="s": d-=1; l=tmp(); r=f"u.{F}"
            if p in("add","and","or","xor"): e({"add":"ADD","and":"AND","or":"IOR","xor":"XOR"}[p],l if k=="s" else src(k,v,p!="add"))
            elif p=="sub":
                if k=="s": e("DAC",r); e("LAC",l); e("SUB",r)
                else: e("SUB",src(k,v))
            elif p in("eq","ne"):
                assert nx[0] in("jz","jnz"); i+=1; e("SAS" if (p=="eq")==(nx[0]=="jz") else "SAD",l if k=="s" else src(k,v)); e("JMP",nx[1])
            else:
                c=p[:2]; assert nx[0] in("jz","jnz"),(p,nx); i+=1
                if k=="s": e("DAC",r); e("LAC",l); s=r
                else: s=src(k,v,p[2]=="u")
                if s!="=0": e("SUB",s)
                if nx[0]=="jz": c={"lt":"ge","ge":"lt","gt":"le","le":"gt"}[c]
                # jump if c: skip if not c
                e({"lt":"SPA","ge":"SMA","gt":"SMQ","le":"SPQ"}[c]); e("JMP",nx[1])
    return "\n".join(o)
def assemble(text,org,top):
    I=[]; pc=org; S={}; lit={}; tm={}
    for no,l in enumerate(text.split("\n"),1):
        l=re.sub(r";.*","",l)
        if not l.strip(): continue
        if l[0] not in " \t":
            m=re.match(r"([^\s:]+):\s*(.*)",l); assert m[1] not in S,m[1]; S[m[1]]=pc; l=m[2]
            if not l.strip(): continue
        p=l.split(None,1); a=p[1].strip() if len(p)>1 else ""
        if p[0]=="DS": S.setdefault("_ds",0); pc+=int(a); continue
        for w in (a.split(",") if p[0]=="DW" else [a]): I.append((pc,p[0],w,no)); pc+=1
    for _,o,a,_ in I:
        if a[:1]=="=": lit.setdefault(a[1:],None)
        elif re.fullmatch(r"[tru]\..*",a): tm.setdefault(a,None)
    val=lambda e,at=0: eval(re.sub(r"[A-Za-z_][\w.]*",lambda m:str(S[m[0]]),re.sub(r"0o[0-7]+",lambda m:str(int(m[0],8)),e.replace("*",str(at)))))
    vals={}
    for k in lit:
        v=val(k); n=v if v>=0 else 0o777777+v
        if n not in vals: vals[n]=pc; pc+=1
        lit[k]=vals[n]
    M={a:n for n,a in vals.items()}
    for k in tm: S[k]=pc; pc+=1
    S["END"]=pc
    for at,o,a,no in I:
        try:
            q=lambda: (lit[a[1:]] if a[0]=="=" else val(a,at))
            if o in ZERO: w=ZERO[o]
            elif o in SH: w=SH[o]<<9|(1<<int(a))-1
            elif o=="DW": w=val(a,at); w=w if w>=0 else 0o777777+w
            elif o=="LAW": v=q(); assert 0<=v<4096; w=0o700000|v
            elif o=="LAWI": w=0o710000|q()
            else:
                i=o not in OP; v=q(); assert 0<=v<4096,(o,a,v); w=OP[o[:-1] if i else o]<<12|(0o10000 if i else 0)|v
            assert at not in M; M[at]=w
        except (KeyError,AssertionError) as x: raise SystemExit(f"line {no}: {o} {a}: {x!r}")
    assert pc<=top,("too long by",pc-top)
    return M,S
