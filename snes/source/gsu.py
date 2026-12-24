# gsu.py : assembler for the Super FX chip. assemble(text, address) -> bytes, labels. The line after a jump, "loop" or "iwt r15" runs before the jump, as on the chip
import re
IMP=dict(stop=[0],nop=[1],cache=[2],lsr=[3],rol=[4],loop=[0x3C],plot=[0x4C],rpix=[0x3D,0x4C],swap=[0x4D],color=[0x4E],cmode=[0x3D,0x4E],merge=[0x70],sbk=[0x90],sex=[0x95],asr=[0x96],div2=[0x3D,0x96],ror=[0x97],lob=[0x9E],fmult=[0x9F],lmult=[0x3D,0x9F],hib=[0xC0],getc=[0xDF],ramb=[0x3E,0xDF],romb=[0x3F,0xDF],getb=[0xEF],getbh=[0x3D,0xEF],getbl=[0x3E,0xEF],getbs=[0x3F,0xEF],**{"not":[0x4F]})
BR={k:5+i for i,k in enumerate("bra bge blt bne beq bpl bmi bcc bcs bvc bvs".split())}
ALU=dict(add=(0x50,None,0x3E),adc=(0x50,0x3D,0x3F),sub=(0x60,None,0x3E),sbc=(0x60,0x3D,None),cmp=(0x60,0x3F,None),bic=(0x70,0x3D,0x3F),mult=(0x80,None,0x3E),umult=(0x80,0x3D,0x3F),xor=(0xC0,0x3D,0x3F),**{"and":(0x70,None,0x3E),"or":(0xC0,None,0x3E)})
ONE=dict(to=(None,0x10),**{"with":(None,0x20),"from":(None,0xB0)},inc=(None,0xD0),dec=(None,0xE0),jmp=(None,0x90),ljmp=(0x3D,0x90),stw=(None,0x30),stb=(0x3D,0x30),ldw=(None,0x40),ldb=(0x3D,0x40))
def assemble(text,org,syms={}):
    L=dict(syms); lines=[]
    for n,l in enumerate(text.split("\n"),1):
        l=l.split(";")[0]
        for p in l.split("|"):
            p=p.strip()
            while (m:=re.match(r"(\w+):\s*",p)): lines.append((n,"label",m[1])); p=p[m.end():]
            if p: a=p.split(None,1); lines.append((n,a[0],a[1] if len(a)>1 else ""))
    for final in (0,1):
        o=bytearray(); slot=0
        def ev(s):
            s=s.strip().lstrip("#")
            try: return eval(re.sub(r"\$([0-9a-fA-F]+)",r"0x\1",s),{},L)
            except NameError:
                if final: raise
                return org
        r=lambda s:int(re.fullmatch(r"r(\d+)",s.strip())[1])
        for n,op,a in lines:
            try:
                at=len(o); A=[x.strip() for x in a.split(",")]
                if op=="label": L[a]=org+len(o)
                elif op=="equ": L[A[0]]=ev(A[1])
                elif op in IMP: o+=bytes(IMP[op])
                elif op in BR:
                    d=ev(a)-(org+len(o)+2); assert not final or -128<=d<128,"too far"; o+=bytes([BR[op],d&255])
                elif op in ALU:
                    b,x,y=ALU[op]; p,v=(y,ev(a)) if a[0]=="#" else (x,r(a)); assert (a[0]!="#" or y) and 0<=v<16; o+=bytes(([p] if p else [])+[b|v])
                elif op in ONE: p,b=ONE[op]; o+=bytes(([p] if p else [])+[b|r(a.strip("()"))])
                elif op=="link": o.append(0x90|ev(a))
                elif op=="move": o+=bytes([0x20|r(A[1]),0x10|r(A[0])])
                elif op=="iwt": v=ev(A[1])&65535; o+=bytes([0xF0|r(A[0]),v&255,v>>8])
                elif op=="ibt": v=ev(A[1]); assert -128<=v<128; o+=bytes([0xA0|r(A[0]),v&255])
                elif op=="lms": v=ev(A[1].strip("()")); assert not v&1 and v<512; o+=bytes([0x3D,0xA0|r(A[0]),v>>1])
                elif op=="sms": v=ev(A[0].strip("()")); assert not v&1 and v<512; o+=bytes([0x3E,0xA0|r(A[1]),v>>1])
                elif op=="lm": v=ev(A[1].strip("()")); o+=bytes([0x3D,0xF0|r(A[0]),v&255,v>>8])
                elif op=="sm": v=ev(A[0].strip("()")); o+=bytes([0x3E,0xF0|r(A[1]),v&255,v>>8])
                else: raise ValueError("unknown")
                if len(o)>at: assert not slot or len(o)-at==1,"only one byte after a jump"; slot=op in BR or op=="loop" or op in("jmp","ljmp") or op=="iwt" and A[0]=="r15"
            except Exception as e: raise SystemExit(f"gsu line {n}: {op} {a}: {e!r}")
    return bytes(o),L
