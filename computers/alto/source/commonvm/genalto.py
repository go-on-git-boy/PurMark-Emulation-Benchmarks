# genalto.py : turns the steps of c16.py (words, wordsize 1, wrap) into code for the Xerox Alto, and an assembler with linker for it. The accumulator is AC0
import re
def gen(code):
    o=[]; F=""; d=0
    def e(op,a=""): o.append(f"\t{op}\t{a}".rstrip())
    N=lambda x: "v."+x[0]+(f"+{x[1]}" if x[1] else "")
    tmp=lambda: f"t.{F}.{d}"
    def lda(ac,k,x):
        if k=="i":
            x&=0xFFFF
            if x==0: e("SUB",f"{ac},{ac}")
            elif x==65535: e("ADC",f"{ac},{ac}")
            else: e("LDA",f"{ac},={x}")
        elif k=="a": e("LDA",f"{ac},={N(x)}")
        else: e("LDA",f"{ac},{N(x)}")
    def left(n):
        if n>=8: e("LDA","1,=255"); e("AND","1,0"); e("MOVS","0,0"); n-=8
        for _ in range(n): e("ADD","0,0")
    def right(n,sign):
        if n>=8:
            e("MOVS","0,0"); e("LDA","1,=255"); e("AND","1,0"); n-=8
            if sign: ext()
        for _ in range(n):
            if sign: e("MOVL","0,1"); e("MOVR","0,0")
            else: e("MOVZR","0,0")
    def ext(): e("LDA","1,=0xFF00"); e("MOVS","0,2"); e("MOVL#","2,2,SZC"); e("ADD","1,0")
    i=0; last=None
    while i<len(code):
        x=code[i]; p=x[0]; i+=1; nx=code[i] if i<len(code) else ("",); pv=last; last=x
        if p=="ld" and x[1]=="i" and nx[:2]==("and","i"): x=("ld","i",x[2]&nx[2]); i+=1; last=x; nx=code[i] if i<len(code) else ("",)
        if p=="func": F=x[1]; assert d==0; o.append(f"f.{F}:"); e("STA","3,r."+F)
        elif p=="label": o.append(x[1]+":")
        elif p=="ld":
            if x[1]=="w" and pv==("st","w",x[2]): continue
            lda(0,x[1],x[2])
        elif p=="ldi": e("MOV","0,2"); e("LDA","0,0,2")
        elif p=="ldt": e("LDA",f"0,@t.{F}.{d-1}")
        elif p=="st": e("STA","0,"+N(x[2]))
        elif p=="sti": d-=1; e("STA","0,@"+tmp())
        elif p=="push": e("STA","0,"+tmp()); d+=1
        elif p=="inc":
            if x[3]==1: e("ISZ",N(x[2])); e("JMP","*+1")
            elif x[3]==-1: e("DSZ",N(x[2])); e("JMP","*+1")
            else: e("LDA","1,"+N(x[2])); e("LDA",f"2,={x[3]&0xFFFF}"); e("ADD","2,1"); e("STA","1,"+N(x[2]))
        elif p=="inc8":        # AC0 stays as it is
            assert x[1]=="u8"; e("LDA","1,"+N(x[2]))
            if x[3]==1: e("INC","1,1")
            else: e("ADC","2,2"); e("ADD","2,1")
            e("LDA","2,=255"); e("AND","2,1"); e("STA","1,"+N(x[2]))
        elif p=="neg": e("NEG","0,0")
        elif p=="sext": e("LDA","1,=255"); e("AND","1,0"); ext()
        elif p=="jmp": e("JMP",x[1])
        elif p in("jz","jnz"): e("MOV#","0,0,"+("SZR" if p=="jnz" else "SNR")); e("JMP",x[1])
        elif p=="call": e("JSR","f."+x[1])
        elif p=="ret": e("JMP","@r."+F)
        else:
            k=x[1]; v=x[2] if len(x)>2 else None
            if k=="i":
                v&=0xFFFF
                if p=="shl": left(v); continue
                if p in("shru","shrs"): right(v,p=="shrs"); continue
                if p in("mul","divu") and v and v&(v-1)==0:
                    n=v.bit_length()-1; left(n) if p=="mul" else right(n,False); continue
                if p=="modu" and v&(v-1)==0: p="and"; v-=1
                if p in("add","sub") and v in(1,65535,2,65534):
                    z=v if p=="add" else -v&0xFFFF
                    if z in(1,2):
                        for _ in range(z): e("INC","0,0")
                    else:
                        e("ADC","1,1")
                        for _ in range(65536-z): e("ADD","1,0")
                    continue
                if p=="or" and v==0 or p=="xor" and v==0: continue
                if p=="xor" and v==65535: e("COM","0,0"); continue
            # AC0 left, AC1 right
            cmpop=p[:2] in("lt","le","gt","ge") or p in("eq","ne")
            if k=="s":
                d-=1
                if p in("add","mul","and","or","xor","eq","ne"): e("LDA","1,"+tmp())
                else: e("MOV","0,1"); e("LDA","0,"+tmp())
            elif cmpop and k=="i" and p not in("eq","ne"): pass
            elif cmpop and k=="i" and v==0: pass
            else: lda(1,k,v)
            if p=="add": e("ADD","1,0")
            elif p=="sub": e("SUB","1,0")
            elif p=="and": e("AND","1,0")
            elif p=="or": e("COM","1,1"); e("AND","1,0"); e("ADC","1,0")
            elif p=="xor": e("MOV","1,2"); e("ANDZL","0,2"); e("ADD","1,0"); e("SUB","2,0")
            elif p=="mul": e("MOV","0,2"); e("SUB","0,0"); e("MUL"); e("MOV","1,0")
            elif p in("divu","divs","modu","mods","shl","shru","shrs"): e("JSR","h."+p)
            else:
                assert nx[0] in("jz","jnz"),(p,nx); i+=1; yes=nx[0]=="jnz"        # jump if the condition is yes
                if p in("eq","ne"):
                    if k=="i" and v==0: t="MOV#\t0,0"
                    else: t="SUB#\t1,0"
                    o.append(f"\t{t},{'SNR' if (p=='eq')==yes else 'SZR'}"); e("JMP",nx[1]); continue
                c=p[:2]; sg=p[2]=="s"
                if not yes: c={"lt":"ge","ge":"lt","gt":"le","le":"gt"}[c]
                if k=="i":
                    if sg and v==0 and c in("lt","ge"): e("MOVL#","0,0,"+("SZC" if c=="lt" else "SNC")); e("JMP",nx[1]); continue
                    if sg: v^=0x8000
                    lda(1,"i",v)
                elif sg: e("LDA","2,=0x8000"); e("ADD","2,1")
                if sg:
                    if k=="i": e("LDA","2,=0x8000")
                    e("ADD","2,0")
                # SUBZ: carry if AC0>=AC1, ADCZ: carry if AC0>AC1
                op,s={"lt":("SUBZ#","SNC"),"ge":("SUBZ#","SZC"),"gt":("ADCZ#","SZC"),"le":("ADCZ#","SNC")}[c]
                o.append(f"\t{op}\t1,0,{s}"); e("JMP",nx[1])
    return "\n".join(o)
FN=dict(COM=0,NEG=1,MOV=2,INC=3,ADC=4,SUB=5,ADD=6,AND=7); SKIP=dict(SKP=1,SZC=2,SNC=3,SZR=4,SNR=5,SEZ=6,SBN=7)
SPEC=dict(MUL=0o061020,RCLK=0o061003,BLT=0o061005,BLKS=0o061006); MEM=dict(JMP=0,JSR=0o4000,ISZ=0o10000,DSZ=0o14000,LDA=0o20000,STA=0o40000)
def assemble(text,org,zero=(0o40,0o400)):
    """text: labels at the start of a line; memory operands LAB, @LAB, =number, number,AC. Gives memory, names, notes"""
    I=[]; lab={}; Z=[]        # I: [kind,...]
    def ev(e,S,at=0): return eval(re.sub(r"(?<![\w.])[A-Za-z_][\w.]*",lambda m:str(S[m[0]]) if m[0] in S else m[0],e.replace("*",str(at))))
    depth=[]
    for no,l in enumerate(text.split("\n"),1):
        l=re.sub(r";.*","",l)
        if not l.strip(): continue
        if l[0] not in " \t":
            m=re.match(r"([^\s:]+):\s*(.*)",l); assert m[1] not in lab,m[1]; lab[m[1]]=len(I); l=m[2]
            if not l.strip(): continue
        p=l.split(None,1); a=p[1].strip() if len(p)>1 else ""; op=p[0]
        if op=="DW":
            for w in a.split(","): I.append(["dw",w,no])
        elif op=="DS": I.append(["ds",int(a,0),no])
        elif op=="POOL": I.append(["pool",0,no])
        elif op in SPEC: I.append(["w",SPEC[op],no])
        elif op in MEM:
            ac=0
            if op in("LDA","STA"): ac,a=a.split(",",1); ac=int(ac)
            ind=a[0]=="@"; a=a[1:] if ind else a; m=re.fullmatch(r"(-?\d+),([23])",a)
            if m: I.append(["w",MEM[op]|ac<<11|(0o2000 if ind else 0)|int(m[2])<<8|int(m[1])&255,no])
            else: I.append(["m",op,ac,ind,a,no])
        else:
            m=re.fullmatch(r"([A-Z]{3})([ZOC]?)([LRS]?)(#?)",op); f=a.split(",")
            w=0x8000|int(f[0])<<13|int(f[1])<<11|FN[m[1]]<<8|" LRS".index(m[3] or " ")<<6|" ZOC".index(m[2] or " ")<<4|(8 if m[4] else 0)|(SKIP[f[2]] if len(f)>2 else 0); I.append(["w",w,no])
    # ---- loop depth, for the choice of the first page
    n=len(I); w=[1.0]*n
    for i,x in enumerate(I):
        if x[0]=="m" and x[1]=="JMP" and lab.get(x[4],n)<=i:
            for j in range(lab[x[4]],i+1): w[j]=min(w[j]*4,4096)
    use={}
    isz=lambda a: re.match(r"[tr]\.",a) or a[0]=="=" or a in scal
    scal={l for l,i in lab.items() if i<n and I[i][0]=="ds" and I[i][1]==1}
    for i,x in enumerate(I):
        if x[0]=="m" and isz(x[4]): use[x[4]]=use.get(x[4],0)+w[i]+(1e9 if x[3] and x[4] in scal else 0)        # an address in such a place needs the first page, or AC2 would be lost
    best=sorted(use,key=lambda k:-use[k])[:zero[1]-zero[0]]; zp={k:zero[0]+j for j,k in enumerate(best)}
    extra=[k for k in use if k not in zp and k[0]!="="and k not in scal]        # temporary places outside the first page
    skips=lambda i: i>=0 and (I[i][0]=="w" and I[i][1]&0x8000 and I[i][1]&7 or I[i][0]=="m" and I[i][1] in("ISZ","DSZ"))        # may leave out the next instruction
    far=set(); ends=lambda i: I[i][0]=="m" and I[i][1]=="JMP" and not skips(i-1)
    while 1:
        # places: literals go behind the code that needs them
        pc=org; at=[0]*n; pend={}; first=None; pools=[]; ref={}
        def flush():
            nonlocal pc,pend,first
            for k,us in pend.items():
                for u in us: ref[u]=pc
                pools.append((pc,k)); pc+=1
            pend={}; first=None
        def want(i,k):
            nonlocal first
            pend.setdefault(k,[]).append(i)
            if first is None: first=pc
        S={}
        starts={}
        for l,i in lab.items(): starts.setdefault(i,[]).append(l)
        for i,x in enumerate(I):
            if first is not None and x[0]!="pool" and pc-first+len(pend)>112 and not skips(i-1):
                j=pc; pc+=1; q=len(pend); flush(); pools.append((j,("jmp",pc)))
            at[i]=pc
            if x[0]=="ds":
                nm=starts.get(i,[""])[0]
                if nm in zp: at[i]=zp[nm]; continue
                pc+=x[1]
            elif x[0]=="pool": flush()
            elif x[0]=="m":
                a=x[4]; op=x[1]; ind=x[3]
                if a[0]=="=":
                    if a not in zp: want(i,a[1:])
                    pc+=1
                elif isz(a) and not a[0]=="=":
                    if a in zp: pc+=1
                    elif ind: want(i,a); pc+=2        # LDA 2,=place; op 0,@0,2
                    else: want(i,a); pc+=1        # op @=place
                elif a[0]=="*": pc+=1
                elif re.match(r"v\.",a): want(i,a); assert not ind; pc+=1
                else:
                    if i in far: want(i,a)
                    pc+=1
                if ends(i) and first is not None and pc-first>50: flush()
            else: pc+=1
        flush()
        for k in extra: S[k]=pc; pc+=1
        for l,i in lab.items(): S[l]=at[i] if i<n else pc
        for k,a in zp.items():
            if k[0]!="=": S[k]=a
        new={i for i,x in enumerate(I) if x[0]=="m" and i not in far and x[4][0] not in "=*" and not isz(x[4]) and not x[4].startswith("v.") and not -128<=S[x[4]]-at[i]<=127}
        if not new: break
        far|=new
    S["END"]=pc; M={}
    def put(a,v): assert a not in M and 0<=a<0o176000,oct(a); M[a]=v&0xFFFF
    for a,k in pools:
        if isinstance(k,tuple): put(a,1<<8|k[1]-a&255)
        else: put(a,ev(k,S))
    for k,a in zp.items():
        if k[0]=="=": put(a,ev(k[1:],S))
    def rel(i,t): q=t-at[i]; assert -128<=q<=127,(I[i],q); return 1<<8|q&255
    for i,x in enumerate(I):
        if x[0]=="w": put(at[i],x[1])
        elif x[0]=="dw": put(at[i],ev(x[1],S,at[i]))
        elif x[0]=="m":
            _,op,ac,ind,a,no=x; b=MEM[op]|ac<<11; I2=0o2000
            if a[0]=="=" : put(at[i],b|(zp[a] if a in zp else rel(i,ref[i])))
            elif a[0]=="*": put(at[i],b|(I2 if ind else 0)|rel(i,ev(a,S,at[i])))
            elif a in zp: put(at[i],b|(I2 if ind else 0)|zp[a])
            elif i in ref:
                if ind: put(at[i],MEM["LDA"]|2<<11|rel(i,ref[i])); put(at[i]+1,b|I2|2<<8)
                else: put(at[i],b|I2|rel(i,ref[i]))
            else: put(at[i],b|(I2 if ind else 0)|rel(i,S[a]))
    for l in scal:
        if l in zp: put(zp[l],0)
    return M,S,f"first page {len(zp)} of {len(use)} places and numbers, {len(far)} far jumps, {len(pools)} numbers between the code"
