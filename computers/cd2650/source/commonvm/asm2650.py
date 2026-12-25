# asm2650.py : a small assembler of our own for the Signetics 2650. assemble(text) -> (memory as a dictionary, names)
import re
B={}
for i,n in enumerate(("LOD","EOR","AND","IOR","ADD","SUB")):
    for j,m in enumerate("ZIRA"): B[n+m]=(i*0x20 if i<4 else 0x80+(i-4)*0x20)+j*4
B.update(STRZ=0xC0,STRR=0xC8,STRA=0xCC,COMZ=0xE0,COMI=0xE4,COMR=0xE8,COMA=0xEC)
BR=dict(BCTR=0x18,BCTA=0x1C,BCFR=0x98,BCFA=0x9C,BRNR=0x58,BRNA=0x5C,BIRR=0xD8,BIRA=0xDC,BDRR=0xF8,BDRA=0xFC,BSTR=0x38,BSTA=0x3C,BSFR=0xB8,BSFA=0xBC,BSNR=0x78,BSNA=0x7C)
ONE=dict(RRL=0xD0,RRR=0x50,RETC=0x14,WRTD=0xF0,WRTC=0xB0,REDD=0x70,REDC=0x30); IMM=dict(CPSU=0x74,CPSL=0x75,PPSU=0x76,PPSL=0x77,TPSU=0xB4,TPSL=0xB5)
C=dict(EQ=0,Z=0,GT=1,P=1,LT=2,N=2,UN=3,R0=0,R1=1,R2=2,R3=3); F=dict(CC=0xC0,RSB=16,WC=8,COM=2,C=1,FL=0x40,II=0x20)
def assemble(text):
    L=[]; pc=0; sym={}; pend=[]
    for no,l in enumerate(text.split("\n"),1):
        l=re.sub(r";.*","",l) if '"' not in l else l
        if not l.strip(): continue
        m=re.match(r"(\S+?):?(?:\s+(.*))?$",l) if l[0] not in " \t" else None
        if m: 
            if m[2] and m[2].startswith("EQU "): sym[m[1]]=("E",m[2][4:]); continue
            assert m[1] not in sym,("name twice",m[1]); sym[m[1]]=pc; l=m[2] or ""
            if not l.strip(): continue
        p=l.split(None,1); o=p[0]; a=p[1].strip() if len(p)>1 else ""
        n=o.split(",")[0]
        if n=="ORG": pc=eval(a,{},{k:v for k,v in sym.items() if isinstance(v,int)}); continue
        z=1 if n in ONE or n[-1]=="Z" and n in B else 2 if n in IMM or n in B and n[-1] in "IR" or n in BR and n[-1]=="R" else 3 if n in B or n in BR else None
        if n=="DB": z=len(a.split(","))
        if n=="DW": z=2*len(a.split(","))
        if n=="DS": z=eval(a,{},{k:v for k,v in sym.items() if isinstance(v,int)}); pc+=z; continue
        if z is None: raise SystemExit(f"line {no}: {l}")
        L.append((no,pc,o,a,z,l)); pc+=z
    def val(e):
        e=re.sub(r"[A-Za-z_.][\w.]*",lambda m:str(look(m[0])),re.sub(r"0x[0-9A-Fa-f]+",lambda m:str(int(m[0],16)),e)); return eval(e.replace("/","//"))
    def look(n):
        v=sym[n]; return val(v[1]) if isinstance(v,tuple) else v
    M={}
    for no,pc,o,a,z,l in L:
        try:
            n,_,r=o.partition(",")
            if n=="DB": b=[val(x)&255 for x in a.split(",")]
            elif n=="DW": b=[y for x in a.split(",") for y in (val(x)>>8&255,val(x)&255)]
            elif n in IMM: b=[IMM[n],sum(F[x] for x in a.split("+"))]
            elif n in ONE: b=[ONE[n]|C[r]]
            elif n in BR:
                v=val(a.lstrip("*")); 
                if n[-1]=="A": v|=0x8000 if a[0]=="*" else 0; b=[BR[n]|C[r],v>>8,v&255]
                else: d=v-pc-2; assert -64<=d<64,("too far",d); b=[BR[n]|C[r],d&127]
            else:
                k=n[-1]; 
                if k=="Z": b=[B[n]|C[a]]; assert b[0] not in(0,0x40,0xC0)
                elif k=="I": b=[B[n]|C[r],val(a)&255]
                elif k=="R": v=val(a.lstrip("*")); d=v-pc-2; assert -64<=d<64,("too far",d); b=[B[n]|C[r],d&127|(128 if a[0]=="*" else 0)]
                else:
                    q=a.split(","); x=0; rr=C[r]
                    if len(q)>1: assert rr==0; rr=C[q[1]]; x=0x60 if len(q)==2 else {"+":0x20,"-":0x40}[q[2]]
                    v=val(q[0].lstrip("*")); assert v>>13==pc>>13,("other page",hex(v),hex(pc)); b=[B[n]|rr,(v>>8&31)|x|(128 if a[0]=="*" else 0),v&255]
            assert len(b)==z
            for i,x in enumerate(b): assert pc+i not in M,"twice"; M[pc+i]=x
        except Exception as e: open("/tmp/asm.txt","w").write(text+"\n"+"\n".join(f"{k} {v}" for k,v in sym.items())); raise SystemExit(f"line {no}: {l.strip()}: {e!r}")
    return M,{k:look(k) for k in sym}
