# small assembler for the SC/MP and for the game's own byte code: asm.py SOURCE OUT.rom OUT.ram [NAME=VALUE ..]
# one order a line, "name:" sets a place. big letters = byte code, its number is the low byte of (place of op_NAME)-1
import sys,re
src=open(sys.argv[1]).read().split("\n"); defs=dict(a.split("=") for a in sys.argv[4:])
M1={"nop":8,"lde":0x40,"xae":1,"ane":0x50,"ore":0x58,"xre":0x60,"ade":0x70,"cae":0x78,"sr":0x1c,"srl":0x1d,"rr":0x1e,"rrl":0x1f,"ccl":2,"scl":3,"csa":6,"cas":7}
IM={"ldi":0xc4,"ani":0xd4,"ori":0xdc,"xri":0xe4,"adi":0xf4,"cai":0xfc,"dly":0x8f}
ME={"ld":0xc0,"st":0xc8,"and":0xd0,"or":0xd8,"xor":0xe0,"add":0xf0,"cad":0xf8,"ild":0xa8,"dld":0xb8}
JM={"jmp":0x90,"jp":0x94,"jz":0x98,"jnz":0x9c}
FAR={"GO","CALL","TEXT"}; SHORT=["LDA","STA","ADD","SUB","LDI","ADI","SHR","DEC"]; NONE={"RET","SHOW","SIN"}; REL={"JMP","JZ","JNZ","JP"}
clash=0
sym={"lo":lambda x:x&255,"hi":lambda x:x>>8&255}
def ev(e,final):
    try: return eval(e,{"__builtins__":{}},sym)
    except NameError:
        if final: raise
        return 0
def run(final):
    pc=0; mem={}; regs={}; area=0
    def out(*b):
        nonlocal pc
        for x in b:
            if final and pc in mem: global clash; clash+=1
            mem[pc]=x&255; pc+=1
    for ln,l in enumerate(src,1):
        l=re.sub(r"\s*;.*","",l).strip()
        m=re.match(r"(\w+):\s*(.*)",l)
        if m:
            if m[1][:3]=="op_" and pc%2==0: out(8)
            if final and sym[m[1]]!=pc: raise SystemExit("moved "+m[1])
            sym[m[1]]=pc; l=m[2]
        if not l: continue
        try:
            for l in ([l] if '"' in l else l.split(" / ")):
                o,_,a=l.strip().partition(" "); a=a.strip()
                if o=="org": pc=ev(a,final)
                elif o=="=": pass
                elif o=="equ": n,e=a.split(None,1); sym[n]=ev(defs.get(n,e),final)
                elif o=="db": out(*[ev(x,final) for x in a.split(",")])
                elif o=="text":   # place, "letters"
                    p,s=re.match(r'(\w+),"(.*)"',a).groups(); b=[ord(c) for c in s]; b[-1]|=128; out(ev(p,final),*b)
                elif o in M1: out(M1[o])
                elif o in("xpal","xpah","xppc"): out({"xpal":0x30,"xpah":0x34,"xppc":0x3c}[o]+int(a))
                elif o in IM: out(IM[o],ev(a,final))
                elif o in ME:
                    at,d,p=re.match(r"(@?)(.*)\((\d)\)$",a).groups(); out(ME[o]+int(p)+(4 if at else 0),0x80 if d=="e" else ev(d,final))
                elif o in JM:
                    d=ev(a,final)-pc-2
                    if final and not -128<=d<128: print("line %d: too far %d: %s"%(ln,d,l))
                    out(JM[o],d)
                elif o=="far": x=ev(a,final)-1; out(0xc4,x,0x33,0xc4,x>>8,0x37,0x3f)
                elif o in SHORT and 0<=ev(a,final)<16: out(0x80|SHORT.index(o)<<4|ev(a,final))
                elif o.isupper():
                    k=ev("op_"+o,final)-1
                    if final and (k>>8 or k&1): raise SystemExit("op_%s is not in the first page"%o)
                    k>>=1
                    if o in FAR: x=ev(a,final); out(k,x,x>>8)
                    elif o in REL:
                        d=ev(a,final)-pc-2
                        if final and (d==-128 or not -128<=d<128): print("line %d: too far %d: %s"%(ln,d,l))
                        out(k,d)
                    elif o in NONE: out(k)
                    elif o=="BOX": out(k,*[ev(x,final) for x in a.split(",")])
                    else: out(k,ev(a,final) if a else 0)
                else: raise SystemExit("line %d: what is %s"%(ln,o))
        except (SyntaxError,AttributeError,KeyError) as e: raise SystemExit("line %d: %s (%r)"%(ln,l,e))
    return mem
if __name__=="__main__":
    prev=None
    for i in range(6):
        run(False); s={k:v for k,v in sym.items() if type(v) is int}
        if s==prev: break
        prev=s
    mem=run(True)
    if clash: print("TWO THINGS AT ONE PLACE",clash)
    open(sys.argv[2],"wb").write(bytes(mem.get(a,0xff) for a in range(0x200)))
    r=bytearray(mem.get(a,0) for a in range(0x200,0x1000)); open(sys.argv[3],"wb").write(r)
    for n,a,b in(("control ROM",0,0x200),("400",0x400,0x700),("tables",0x700,0x800),("F00",0xf00,0x1000)): print("%s: %d of %d bytes"%(n,sum(a<=x<b for x in mem),b-a),end="  ")
    print(); bad=[hex(x) for x in mem if not(x<0x200 or 0x200<=x<0x800 or 0x8c0<=x<0x900 or 0xf00<=x<0x1000)]; bad and print("OUTSIDE",len(bad),bad[0],bad[-1])
    import os
    if os.environ.get("MAP"):
        for k,v in sorted(((k,v) for k,v in sym.items() if type(v) is int and not k.isupper()),key=lambda x:x[1]): print("%03x %s"%(v,k),end="  ")
        print()
