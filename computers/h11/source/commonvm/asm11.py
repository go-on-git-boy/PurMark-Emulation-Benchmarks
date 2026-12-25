# asm11.py : a small assembler of our own for the PDP-11. assemble(text) -> (memory as a dictionary of words, names). Numbers are decimal or 0x.., jumps written J.. (JEQ, JMPS) are made short where that is possible
import re
TWO=dict(MOV=1,CMP=2,BIT=3,BIC=4,BIS=5,MOVB=9,CMPB=10,BITB=11,BICB=12,BISB=13,ADD=6,SUB=14)
ONE=dict(CLR=0o5000,COM=0o5100,INC=0o5200,DEC=0o5300,NEG=0o5400,ADC=0o5500,SBC=0o5600,TST=0o5700,ROR=0o6000,ROL=0o6100,ASR=0o6200,ASL=0o6300,SXT=0o6700,SWAB=0o300,JMP=0o100,CLRB=0o105000,COMB=0o105100,INCB=0o105200,DECB=0o105300,NEGB=0o105400,TSTB=0o105700,RORB=0o106000,ROLB=0o106100,ASRB=0o106200,ASLB=0o106300,MTPS=0o106400)
BR=dict(BR=0o400,BNE=0o1000,BEQ=0o1400,BGE=0o2000,BLT=0o2400,BGT=0o3000,BLE=0o3400,BPL=0o100000,BMI=0o100400,BHI=0o101000,BLOS=0o101400,BCC=0o103000,BHIS=0o103000,BCS=0o103400,BLO=0o103400)
NO=dict(JNE="BEQ",JEQ="BNE",JGE="BLT",JLT="BGE",JGT="BLE",JLE="BGT",JHI="BLOS",JLOS="BHI",JHIS="BLO",JLO="BHIS",JMPS=None)
ZERO=dict(HALT=0,WAIT=1,RTI=2,RTT=6,NOP=0o240,CLC=0o241,SEC=0o261)
R={f"R{i}":i for i in range(8)}; R.update(SP=6,PC=7)
def mode(a):
    a=a.strip()
    if a in R: return R[a],None
    m=re.fullmatch(r"\((\w+)\)\+",a)
    if m: return 0o20|R[m[1]],None
    m=re.fullmatch(r"-\((\w+)\)",a)
    if m: return 0o40|R[m[1]],None
    m=re.fullmatch(r"\((\w+)\)",a)
    if m: return 0o10|R[m[1]],None
    if a[:2]=="@#": return 0o37,a[2:]
    if a[0]=="#": return 0o27,a[1:]
    m=re.fullmatch(r"(.+)\((\w+)\)",a); assert m,a
    return 0o60|R[m[2]],m[1]
def assemble(text):
    I=[]
    for no,l in enumerate(text.split("\n"),1):
        l=re.sub(r";.*","",l)
        if not l.strip(): continue
        if l[0] not in " \t":
            m=re.match(r"(\S+?):?(?:\s+(.*))?$",l); I.append(("L",m[1],no)); l=m[2] or ""
            if not l.strip(): continue
            if l.startswith("EQU "): I[-1]=("E",m[1],l[4:],no); continue
        p=l.split(None,1); I.append((p[0],p[1].strip() if len(p)>1 else "",no))
    short=set(i for i,x in enumerate(I) if x[0] in NO); sym={}
    def val(e):
        def f(m):
            if m[0] in sym: v=sym[m[0]]; return str(val(v[1]) if isinstance(v,tuple) else v)
            return "0" if first else str(sym[m[0]])
        return eval(re.sub(r"[A-Za-z_.][\w.]*",f,re.sub(r"0x[0-9A-Fa-f]+",lambda m:str(int(m[0],16)),e)).replace("/","//"))
    def size(i,o,a):
        if o in ZERO or o in BR or o in("RTS","SOB"): return 2
        if o in NO: return 2 if i in short else 6 if o!="JMPS" else 4
        if o in TWO: return 2+2*sum(mode(x)[1] is not None for x in a.split(","))
        if o in ONE: return 2+2*(mode(a)[1] is not None)
        if o in("JSR","XOR"): return 2+2*(mode(a.split(",")[1])[1] is not None)
        if o=="DB": return len(a.split(","))
        if o=="DW": return 2*len(a.split(","))
        if o=="DS": return val(a)
        raise SystemExit(("unknown",o,a))
    while 1:
        pc=0; at={}; first=not sym
        for i,x in enumerate(I):
            if x[0]=="L": sym[x[1]]=pc
            elif x[0]=="E": sym[x[1]]=("E",x[2])
            elif x[0]=="ORG": pc=val(x[1])
            elif x[0]=="EVEN": pc+=pc&1
            else: at[i]=pc; pc+=size(i,x[0],x[1])
        if first: first=False; continue
        bad=[i for i in short if not -254<=val(I[i][1])-at[i]-2<=254]
        if not bad and all(sym[x[1]]==sym[x[1]] for x in I if x[0]=="L"):
            if at==globals().get("_last"): break
            globals()["_last"]=dict(at); continue
        short-=set(bad)
    M={}; 
    def by(a,v): assert a not in M,("twice",hex(a)); M[a]=v&255
    def wd(a,v): assert a%2==0,"odd"; by(a,v); by(a+1,v>>8)
    for i,x in enumerate(I):
        if i not in at: continue
        o,a,no=x; pc=at[i]
        try:
            w=None
            if o in ZERO: w=[ZERO[o]]
            elif o in BR: d=(val(a)-pc-2)//2; assert -128<=d<128,"far"; w=[BR[o]|d&255]
            elif o in NO:
                d=(val(a)-pc-2)//2
                if i in short: w=[BR["B"+o[1:] if o!="JMPS" else "BR"]|d&255]
                else: w=([BR[NO[o]]|2] if NO[o] else [])+[0o137,val(a)]
            elif o in TWO: s,d=a.split(","); (s,u),(d,v)=mode(s),mode(d); w=[TWO[o]<<12|s<<6|d]+[val(z) for z in (u,v) if z is not None]
            elif o in ONE: d,v=mode(a); w=[ONE[o]|d]+([val(v)] if v is not None else [])
            elif o in("JSR","XOR"): r,d=a.split(","); d,v=mode(d); w=[(0o4000 if o=="JSR" else 0o74000)|R[r]<<6|d]+([val(v)] if v is not None else [])
            elif o=="RTS": w=[0o200|R[a]]
            elif o=="SOB": r,l=a.split(","); d=(pc+2-val(l))//2; assert 0<=d<64; w=[0o77000|R[r]<<6|d]
            elif o=="DB":
                for k,v in enumerate(a.split(",")): by(pc+k,val(v))
            elif o=="DW": w=[val(v) for v in a.split(",")]
            if w is not None:
                assert o=="DW" or len(w)*2==size(i,o,a)
                for k,v in enumerate(w): wd(pc+2*k,v)
        except (AssertionError,KeyError) as e: raise SystemExit(f"line {no}: {o} {a}: {e!r}")
    return M,{k:val(k) for k in sym}
