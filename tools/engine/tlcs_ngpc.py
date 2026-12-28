"""tlcs_ngpc.py OUT IN.asm.. (from the old NGPC benchmark's tlcs.py, more of it added) : an assembler for the Neo Geo Pocket's processor, the TLCS-900/H.
It reads what sdcc writes for a Z80 (sdcc -mz80 -S) and says the same in the other processor's words: its registers A B C D E H L IX IY SP
exist there too, and most instructions have a twin. What is different:
  - programs lie at 0x200000, a Z80 knows addresses of 16 bits: a call puts the lower half on the stack, a return adds the upper one (IZ is used up for it)
  - constants are read with 16 bits, so they are copied into the memory at the start: every line of .db, .dw and .ascii goes there
Lines of start.s may also use some of the processor's own words (see OWN)."""
import sys,re
R8={k:i for i,k in enumerate("wabcdehl")}; R16={k:i for i,k in enumerate(("wa","bc","de","hl","ix","iy","iz","sp"))}; R32={"x"+k:i for k,i in R16.items()}
CC=dict(nz=14,z=6,nc=15,c=7,po=12,pe=4,p=13,m=5); ALU=dict(add=0,adc=1,sub=2,sbc=3,xor=5,**{"and":4,"or":6}); ALU["cp"]=7
SH=dict(rlc=0,rrc=1,rl=2,rr=3,sla=4,sra=5,sll=6,srl=7)
class Prog:
    def __init__(s): s.sym={}; s.items={"code":[],"const":[],"data":[]}; s.fn=""
    # ---- reading
    def read(s,f):
        area="code"; pend=[]; s.fn=f; L=[]
        for no,l in enumerate(open(f),1):
            l=re.sub(r';.*','',l).rstrip() if ".ascii" not in l else l.rstrip()
            m=re.match(r'\s*([\w$]+)::?\s*',l) if not re.match(r'\s*\.',l) else None
            if m and re.match(r'\s*[\w$]+\s*:',l): L.append((no,"label",m[1])); l=l[m.end():]
            l=l.strip()
            if l: L.append((no,"op",l))
        for no,k,v in L:
            if k=="label":
                if not v.endswith("$"): s.fn=v
                pend.append(s.name(v)); continue
            w=v.split(None,1); op=w[0].lower(); a=w[1] if len(w)>1 else ""
            if op==".area": area="data" if a.startswith(("_DATA","_BSS","_INITIALIZED")) else "code"; s.init=a.startswith("_INITIALIZER"); continue
            if op in (".module",".optsdcc",".globl"): continue
            to=area
            if op==".byte": op=".db"
            if op in (".db",".dw",".ascii") and area=="code": to="const"; assert not s.init,"a variable with a first value"
            for p in pend: s.items[to].append(("label",p,None,(f,no)))
            pend=[]; s.items[to].append((op,a,s.fn,(f,no)))
        for p in pend: s.items[area].append(("label",p,None,(f,0)))
    def name(s,v): return s.fn+"/"+v if v.endswith("$") else v
    # ---- numbers
    def val(s,e,fn,here=None):
        e=e.replace("#"," ").strip(); e=re.sub(r"<\s*\(","LO(",e); e=re.sub(r">\s*\(","HI(",e); e=re.sub(r"^<","LO ",e)
        def sub(m):
            w=m[0]
            if w in ("LO","HI"): return w
            if w.endswith("$"): return str(s.sym.get(fn+"/"+w,s.guess))
            if w[0].isdigit(): return w if w.startswith("0x") else str(int(w))
            if w not in s.sym and s.final: raise KeyError(w)
            return str(s.sym.get(w,s.guess))
        return eval(re.sub(r"0x[0-9a-fA-F]+|\w+\$?",sub,e),{"LO":lambda v:v&255,"HI":lambda v:v>>8&255})
    # ---- operands
    def split(s,a):
        o=[]; d=0; c=""
        for ch in a:
            if ch==","and d==0: o.append(c.strip()); c=""; continue
            d+=(ch=="(")-(ch==")"); c+=ch
        if c.strip(): o.append(c.strip())
        return o
    def mem(s,o,fn):
        """an address: (first byte without its size, the bytes after it)"""
        m=re.match(r'^(.*?)\(\s*(ix|iy)\s*\)$',o)
        if m: d=s.val(m[1] or "0",fn); return (8+R16[m[2]],bytes((d&255,)))
        m=re.match(r'^\(\s*(x?(?:bc|de|hl|sp|ix|iy|wa))\s*\)$',o)
        if m: return (R16[m[1].lstrip("x")],b"")
        if o[0]=="(": v=s.val(o,fn); return (0x41,bytes((v&255,v>>8&255)))
    def src(s,m,size): return bytes(((0x80 if m[0]<16 else 0xC0-0x40)+size*16+m[0],))+m[1]
    def dst(s,m): return bytes(((0xB0 if m[0]<16 else 0xF0-0x40)+m[0],))+m[1]
    def one(s,op,a,fn,pc):
        w=lambda v:bytes((v&255,v>>8&255)); o=s.split(a); b=lambda *v:bytes(v); v=lambda e:s.val(e,fn)
        if op==".db": return bytes(v(x)&255 for x in o)
        if op==".dw": return b"".join(w(v(x)) for x in o)
        if op==".ascii":
            t=a.strip(); t=t[1:t.index(t[0],1)]; return t.encode()
        if op==".ds": return bytes(v(o[0]))
        lo=[x.lower() for x in o]
        if op in OWN: return OWN[op](s,lo,v,w)
        if op=="ld":
            d,q=lo; Q=o[1]; D=o[0]
            if d in R32: n=v(Q); return b(0x40+R32[d])+w(n)+w(n>>16)
            if d in R8:
                if q in R8: return b(0xC8+R8[q],0x88+R8[d])
                m=None if q[0]=="#" else s.mem(q if q.endswith(("x)","y)")) else Q,fn)
                return s.src(m,0)+b(0x20+R8[d]) if m else b(0x20+R8[d],v(Q)&255)
            if d in R16:
                if q in R16: return b(0xD8+R16[q],0x88+R16[d])
                m=None if q[0]=="#" else s.mem(Q if Q[0]=="(" and "ix" not in q else q,fn)
                return s.src(m,1)+b(0x20+R16[d]) if m else b(0x30+R16[d])+w(v(Q))
            m=s.mem(D if D[0]=="(" else d,fn)
            if q in R8: return s.dst(m)+b(0x40+R8[q])
            if q in R16: return s.dst(m)+b(0x50+R16[q])
            return s.dst(m)+b(0,v(Q)&255)
        if op in ALU:
            k=ALU[op]
            if len(o)==1: o=["a"]+o; lo=["a"]+lo
            d,q=lo
            if d in R16: return b(0xD8+R16[q],0x80+k*16+R16[d])
            if q in R8: return b(0xC8+R8[q],0x81+k*16)
            m=None if q[0]=="#" else s.mem(o[1],fn)
            return s.src(m,0)+b(0x81+k*16) if m else b(0xC9,0xC8+k,v(o[1])&255)
        if op in ("inc","dec"):
            k=0x61 if op=="inc" else 0x69; d=lo[0]
            if d in R8: return b(0xC8+R8[d],k)
            if d in R16: return b(0xD8+R16[d],k)
            return s.src(s.mem(o[0],fn),0)+b(k)
        if op in ("rlca","rrca","rla","rra"): return b(0xC9,0xE8+SH[op[:-1] if op in("rlca","rrca") else op[:2]],1)
        if op in SH:
            d=lo[0]; n=v(o[1]) if len(o)>1 else 1
            if d in R8: return b(0xC8+R8[d],0xE8+SH[op],n)
            if d in R16: return b(0xD8+R16[d],0xE8+SH[op],n)
            return s.src(s.mem(o[0],fn),0)+b(0x78+SH[op])
        if op in ("bit","set","res"):
            n=v(o[0]); d=lo[1]
            if d in R8: return b(0xC8+R8[d],dict(bit=0x33,set=0x31,res=0x30)[op],n)
            return s.dst(s.mem(o[1],fn))+b(dict(bit=0xC8,set=0xB8,res=0xB0)[op]+n)
        if op=="cpl": return b(0xC9,6)
        if op=="neg": return b(0xC9,7)
        if op=="ccf": return b(0x12)
        if op=="scf": return b(0x11)
        if op=="nop": return b(0)
        if op=="push": return b(0x14,0x18) if lo[0]=="af" else b(0x28+R16[lo[0]])
        if op=="pop": return b(0x19,0x15) if lo[0]=="af" else b(0x48+R16[lo[0]])
        if op=="ex":
            if lo[0]=="(sp)": return b(0x97,0x30+R16[lo[1]])
            return b(0xD8+R16[lo[1]],0xB8+R16[lo[0]])
        if op=="di": return b(6,7)
        if op=="ei": return b(6,0)
        if op=="call":
            t=v(o[-1]); assert len(o)==1; return b(0x0B)+w(pc+7)+b(0x1B)+w(t)+b(BASE>>16)
        if op=="ret":
            r=b(0x4E,0xB6,0xD8); return b(0x60+(CC[lo[0]]^8),3)+r if o else r
        if op=="jp" and lo[0]=="(hl)": return b(0xDB,0x8E,0xB6,0xD8)
        if op=="jp" and lo[0]=="(iy)": return b(0xDD,0x8E,0xB6,0xD8)
        raise SyntaxError(op+" "+a)
    # ---- jumps are short where they reach
    def jump(s,i,op,a,fn,pc):
        o=s.split(a); c=8 if len(o)==1 else CC[o[0].lower()]; t=s.val(o[-1],fn)
        if op=="djnz":
            c=14; d=t-(pc+3)
            if i not in s.long and -128<=d<128: return bytes((0xCA,0x1C,d&255))
            if s.sym: s.long.add(i)
            d=t-(pc+5); return bytes((0xCA,0x69,0x70+c,d&255,d>>8&255))
        d=t-(pc+2)
        if i not in s.long and -128<=d<128: return bytes((0x60+c,d&255))
        if s.grow: s.long.add(i)
        d=t-(pc+3); return bytes((0x70+c,d&255,d>>8&255))
    def tidy(s):
        """pairs of byte instructions that are one here"""
        L=s.items["code"]; o=[]; i=0
        # which labels are used at all: the others don't stand in the way
        used=set()
        for op,a,fn,_ in L+s.items["const"]:
            if op!="label":
                for w in re.findall(r"\w+\$?",a): used.add(fn+"/"+w if w.endswith("$") else w)
        L=[x for x in L if x[0]!="label" or not x[1].split("/")[-1].endswith("$") or x[1] in used]
        nrm=lambda a:re.sub(r"\s","",a.lower()); PAIR={"l":("h","hl"),"e":("d","de"),"c":("b","bc")}; n=0
        while i<len(L):
            if L[i][0]=="call" and L[i][1].strip() in IN: o+=[(*z,L[i][2],L[i][3]) for z in IN[L[i][1].strip()]]; i+=1; n+=1; continue
            x=L[i]; y=L[i+1] if i+1<len(L) else ("",)*4
            if x[0]=="label" or y[0]=="label": o.append(x); i+=1; continue
            a,b_=nrm(x[1]),nrm(y[1]); new=None
            if x[0] in("srl","sra") and y[0]=="rr" and b_ in PAIR and PAIR[b_][0]==a:
                k=1
                while i+2*k+1<len(L) and L[i+2*k][0]==x[0] and nrm(L[i+2*k][1])==a and L[i+2*k+1][0]=="rr" and nrm(L[i+2*k+1][1])==b_: k+=1
                o.append((x[0],f"{PAIR[b_][1]},#{k}",x[2],x[3])); i+=2*k; n+=1; continue
            if x[0]=="ld"==y[0]:
                p=s.split(a); q=s.split(b_); ix=r"^(-?\d+)\((ix|iy)\)$"
                if len(p)==2==len(q):
                    m,k=re.match(ix,p[1]),re.match(ix,q[1])
                    if m and k and m[2]==k[2]:
                        for lo_,(hi,rr) in PAIR.items():
                            if p[0]==lo_ and q[0]==hi and int(k[1])==int(m[1])+1: new=("ld",f"{rr},{p[1]}")
                            if p[0]==hi and q[0]==lo_ and int(m[1])==int(k[1])+1: new=("ld",f"{rr},{q[1]}")
                    m,k=re.match(ix,p[0]),re.match(ix,q[0])
                    if m and k and m[2]==k[2]:
                        for lo_,(hi,rr) in PAIR.items():
                            if p[1]==lo_ and q[1]==hi and int(k[1])==int(m[1])+1: new=("ld",f"{p[0]},{rr}")
                            if p[1]==hi and q[1]==lo_ and int(m[1])==int(k[1])+1: new=("ld",f"{q[0]},{rr}")
                    if p[1][0]!="#" and p[1][0]!="(" and not re.match(ix,p[1]) and not re.match(ix,p[0]):
                        for lo_,(hi,rr) in PAIR.items():
                            for lo2,(hi2,rr2) in PAIR.items():
                                if rr!=rr2 and {(p[0],p[1]),(q[0],q[1])}=={(lo_,lo2),(hi,hi2)}: new=("ld",f"{rr},{rr2}")
            if x[0]=="push" and a=="af" and y[0]=="inc" and b_=="sp": new=("pusha","")
            if new: o.append((*new,x[2],x[3])); i+=2; n+=1; continue
            o.append(x); i+=1
        s.items["code"]=o; return n
    def lay(s,area,at):
        out=bytearray()
        for i,(op,a,fn,wh) in enumerate(s.items[area]):
            if op=="label": s.new[a]=at+len(out); continue
            try: out+=s.jump(i,op,a,fn,at+len(out)) if op in("jr","djnz") or op=="jp" and not a.strip().startswith("(") else s.one(op,a,fn,at+len(out))
            except Exception as e: raise SystemExit(f"{wh}: {op} {a}: {e!r}")
        return out
    def build(s,code_at,ram_at):
        s.guess=code_at; s.sym={}; s.long=set(); s.grow=False; s.final=False
        for turn in range(40):
            s.new={}; c=s.lay("code",code_at); k=s.lay("const",ram_at); d=s.lay("data",ram_at+len(k)+(-len(k)&1))
            s.new.update(CONST_FROM=code_at+len(c),CONST_LEN=len(k),DATA_AT=ram_at+len(k)+(-len(k)&1),DATA_LEN=len(d),CONST_AT=ram_at)
            same=s.new==s.sym; s.sym=s.new
            if same and s.final: return c,k,d
            s.final=same or s.final; s.grow=True
        raise SystemExit("the jumps don't settle")
BASE=0x200000
IN={"_mul8":[("mul8","wa,l"),("ld","de,wa")],"__mulint":[("ld","wa,hl"),("mul","xwa,de"),("ld","de,wa")]} # what a Z80 has to call, this one has in itself
def _ldc(s,o,v,w): # ldc cr,register : the counters of the machine that copies by itself
    r=o[1]; return bytes(((0xE8+R32[r] if r in R32 else 0xD8+R16[r] if r in R16 else 0xC8+R8[r]),0x2E,v(o[0])))
OWN=dict(pusha=lambda s,o,v,w:b"\x14", ldir=lambda s,o,v,w:b"\x83\x11", ldirw=lambda s,o,v,w:b"\x93\x11", reti=lambda s,o,v,w:b"\x07", ldc=_ldc,
    mul=lambda s,o,v,w:bytes((0xD8+R16[o[1]],0x40+R32[o[0]])), div=lambda s,o,v,w:bytes((0xD8+R16[o[1]],0x50+R32[o[0]])), # the lower half times or by a word
    mul8=lambda s,o,v,w:bytes((0xC8+R8[o[1]],0x40+{"wa":1,"bc":3,"de":5,"hl":7}[o[0]])), # wa,l : A times L into WA
    divs=lambda s,o,v,w:bytes((0xD8+R16[o[1]],0x58+R32[o[0]])), exts=lambda s,o,v,w:bytes((0xE8+R32[o[0]],0x13)),
    extz=lambda s,o,v,w:bytes((0xE8+R32[o[0]],0x12)), upper=lambda s,o,v,w:bytes((0xD7,0xE2+4*R16[o[1]],0x88+R16[o[0]])), # de,wa : the upper half of XWA into DE
    toupper=lambda s,o,v,w:bytes((0xD7,0xE2+4*R16[o[0]],0x98+R16[o[1]])), # hl,wa : WA into the upper half of XHL
    pushl=lambda s,o,v,w:bytes((0x38+R32[o[0]],)), popl=lambda s,o,v,w:bytes((0x58+R32[o[0]],)), ldb=lambda s,o,v,w:bytes((8,v(o[0]),v(o[1])&255)), # a number into one of the chip's own places
    ldl=lambda s,o,v,w:bytes((0xE1,))+w(v(o[1]))+bytes((0x20+R32[o[0]],)))
if __name__=="__main__":
    P=Prog(); P.init=False
    for f in sys.argv[2:]: P.read(f)
    print("joined",P.tidy()); c,k,d=P.build(0x200040,0x4000); end=0x4000+len(k)+1+len(d); print("program",len(c),"constants",len(k),"variables",len(d),"memory used to",hex(end)); assert end<0x6A80 and 0x40+len(c)+len(k)<0xFF00
    open(sys.argv[1],"wb").write(c+k); open(sys.argv[1]+".sym","w").write("".join(f"{v:06X} {n}\n" for n,v in sorted(P.sym.items(),key=lambda x:x[1]) if "/" not in n))
