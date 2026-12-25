# gsu.py : assembler for the Super FX chip, and "gsl", a small language for it that is written like Python
#   assemble(text, address) -> bytes, labels. The line after a jump, "loop" or "iwt r15" runs before the jump, as on the chip. "jbeq label" and so on jump any distance
#   compile_(text, arrays, constants) -> text for assemble. All numbers have 16 bits with sign
import re,ast
IMP=dict(stop=[0],nop=[1],cache=[2],lsr=[3],rol=[4],loop=[0x3C],plot=[0x4C],rpix=[0x3D,0x4C],swap=[0x4D],color=[0x4E],cmode=[0x3D,0x4E],merge=[0x70],sbk=[0x90],sex=[0x95],asr=[0x96],div2=[0x3D,0x96],ror=[0x97],lob=[0x9E],fmult=[0x9F],lmult=[0x3D,0x9F],hib=[0xC0],getc=[0xDF],ramb=[0x3E,0xDF],romb=[0x3F,0xDF],getb=[0xEF],getbh=[0x3D,0xEF],getbl=[0x3E,0xEF],getbs=[0x3F,0xEF],**{"not":[0x4F]})
BR={k:5+i for i,k in enumerate("bra bge blt bne beq bpl bmi bcc bcs bvc bvs".split())}
INV=dict(bge="blt",blt="bge",bne="beq",beq="bne",bpl="bmi",bmi="bpl",bcc="bcs",bcs="bcc")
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
    far=set(); stable=0
    r=lambda s:int(re.fullmatch(r"r(\d+)",s.strip())[1])
    while stable<2:
        final=stable==1; before=len(far); o=bytearray(); slot=0; known=dict(L)
        def ev(s):
            s=s.strip().lstrip("#")
            try: return eval(re.sub(r"\$([0-9a-fA-F]+)",r"0x\1",s),{},L)
            except NameError:
                if final: raise
                return org
        for k,(n,op,a) in enumerate(lines):
            try:
                at=len(o); A=[x.strip() for x in a.split(",")]
                if op=="label": L[a]=org+len(o)
                elif op=="equ": L[A[0]]=ev(A[1])
                elif op in IMP: o+=bytes(IMP[op])
                elif op in BR:
                    d=ev(a)-(org+len(o)+2); assert not final or -128<=d<128,"too far"; o+=bytes([BR[op],d&255])
                elif op[0]=="j" and op[1:] in BR: # with its own nop
                    d=ev(a)-(org+len(o)+2); c=op[1:]
                    if a in known and not -128<=d<128: far.add(k)
                    if k in far:
                        v=ev(a); o+=(bytes([BR[INV[c]],5,1]) if c!="bra" else b"")+bytes([0xFF,v&255,v>>8,1])
                    else: o+=bytes([BR[c],d&255,1])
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
                if len(o)>at and op[0]!="j": assert not slot or len(o)-at==1,"only one byte after a jump"; slot=op in BR or op=="loop" or op in("jmp","ljmp") or op=="iwt" and A[0]=="r15"
            except Exception as e: raise SystemExit(f"gsu line {n}: {op} {a}: {e!r}")
        stable=stable+1 if len(far)==before and known==L else 0
    return bytes(o),L
class Gsl:
    """registers: 0 the value, 4 5 6 for the commands themselves, 1 2 3 7 8 9 10 what has to wait. arrays: name -> (address, kind), kind w word, b byte, s byte with sign, W B S the same in the ROM bank of the program"""
    T=[1,2,3,7,8,9,10]
    def __init__(s,arrays,const,first): s.A=arrays; s.C=dict(const); s.V={}; s.next=first; s.o=[]; s.n=0; s.F={}; s.fn=""
    def var(s,n):
        if n not in s.V: s.V[n]=s.next; s.next+=2; assert s.next<=512,"no room for "+n
        return s.V[n]
    def e(s,*t): s.o+=t
    def lab(s): s.n+=1; return f"L{s.n}"
    def const(s,x):
        try: return s.cv(x)
        except (KeyError,TypeError,ValueError): return None
    def cv(s,x):
        if isinstance(x,ast.Constant) and isinstance(x.value,int): return x.value
        if isinstance(x,ast.Name): return s.C[x.id]
        if isinstance(x,ast.UnaryOp): v=s.cv(x.operand); return {ast.USub:lambda:-v,ast.Invert:lambda:~v,ast.UAdd:lambda:v}[type(x.op)]()
        if isinstance(x,ast.BinOp): a,b=s.cv(x.left),s.cv(x.right); return {ast.Add:lambda:a+b,ast.Sub:lambda:a-b,ast.Mult:lambda:a*b,ast.LShift:lambda:a<<b,ast.RShift:lambda:a>>b,ast.BitAnd:lambda:a&b,ast.BitOr:lambda:a|b,ast.BitXor:lambda:a^b,ast.FloorDiv:lambda:a//b,ast.Mod:lambda:a%b}[type(x.op)]()
        raise TypeError
    def imm(s,r,v): v=(v+32768&65535)-32768; s.e(f"ibt r{r},#{v}" if -128<=v<128 else f"iwt r{r},#{v}")
    def simple(s,x): return s.const(x) is not None or isinstance(x,ast.Name)
    def load(s,r,x):
        v=s.const(x)
        if v is not None: s.imm(r,v)
        else: s.e(f"lms r{r},({s.var(x.id)})")
    def two(s,x,y,d):
        """x in r0, y in the register that is returned"""
        if s.simple(y): s.ev(x,d); s.load(5,y); return 5
        s.ev(y,d); t=s.T[d]; s.e(f"move r{t},r0"); s.ev(x,d+1); return t
    def addr(s,a,i,d):
        """address of a[i] in r0"""
        b,k=s.A[a]; s.ev(i,d)
        if k in "wW": s.e("add r0")
        s.e(f"iwt r5,#{b}","add r5")
    def ev(s,x,d=0):
        v=s.const(x)
        if v is not None: return s.imm(0,v)
        if isinstance(x,ast.Name): return s.e(f"lms r0,({s.var(x.id)})")
        if isinstance(x,ast.UnaryOp):
            s.ev(x.operand,d); s.e("not")
            if isinstance(x.op,ast.USub): s.e("inc r0")
            return
        if isinstance(x,ast.Subscript):
            a=x.value.id; b,k=s.A[a]; c=s.const(x.slice)
            if k=="w" and c is not None and b+2*c>=0: ad=b+2*c; return s.e(f"lms r0,({ad})" if ad<512 else f"lm r0,({ad})")
            s.ev(x.slice,d)
            if k in "wW": s.e("add r0")
            s.e(f"iwt r5,#{b}")
            if k in "WBS": s.e("to r14","add r5",*{"W":("getb","inc r14","getbh"),"B":("getb",),"S":("getbs",)}[k])
            else: s.e("add r5",*{"w":("ldw (r0)",),"b":("ldb (r0)",),"s":("ldb (r0)","sex")}[k])
            return
        if isinstance(x,ast.Call): return s.call(x,d)
        if isinstance(x,ast.BinOp):
            op=type(x.op); c=s.const(x.right)
            if c is not None:
                if op is ast.RShift:
                    s.ev(x.left,d)
                    if c>=8: s.e("hib","sex"); c-=8
                    return s.e(*["asr"]*c)
                if op is ast.LShift or op is ast.Mult and c>0 and c&c-1==0:
                    s.ev(x.left,d); c=c if op is ast.LShift else c.bit_length()-1
                    if c>=8: s.e("lob","swap"); c-=8
                    return s.e(*["add r0"]*c)
                if op in(ast.Add,ast.Sub) and -16<c<16:
                    s.ev(x.left,d); c=c if op is ast.Add else -c; return s.e(f"add #{c}" if c>=0 else f"sub #{-c}")
                if op is ast.BitAnd:
                    if c==255: s.ev(x.left,d); return s.e("lob")
                    if 0<c<16: s.ev(x.left,d); return s.e(f"and #{c}")
                if op is ast.BitOr and 0<c<16: s.ev(x.left,d); return s.e(f"or #{c}")
            if op is ast.Mult: t=s.two(x.left,x.right,d); return s.e(f"move r6,r{t}","lmult","move r0,r4")
            t=s.two(x.left,x.right,d); return s.e({ast.Add:"add",ast.Sub:"sub",ast.BitAnd:"and",ast.BitOr:"or",ast.BitXor:"xor"}[op]+f" r{t}")
        raise SystemExit(f"gsl {s.fn}: {ast.dump(x)}")
    def call(s,x,d):
        f=x.func.id; a=x.args
        if f=="fm": t=s.two(a[0],a[1],d); return s.e(f"move r6,r{t}","fmult") # high half of the product
        if f=="lsr": s.ev(a[0],d); c=s.cv(a[1]); s.e(*(["hib"]*(c>=8)+["lsr"]*(c-8*(c>=8)))); return
        if f=="sn": s.ev(a[0],d); return s.e("lob","add r0","iwt r5,#t_sine","to r14","add r5","getb","inc r14","getbh")
        if f=="lob": s.ev(a[0],d); return s.e("lob")
        if f=="hib": s.ev(a[0],d); return s.e("hib")
        if f=="swap": s.ev(a[0],d); return s.e("swap")
        assert d==0,f"{s.fn}: {f}() has to stand alone"; P=s.F[f]; assert len(P)==len(a),f
        for p,q in zip(P,a):
            if isinstance(q,ast.Name) and q.id==p: continue
            s.ev(q); s.e(f"sms ({s.var(p)}),r0")
        s.e("link #4",f"iwt r15,#{f}","nop")
    def cond(s,x,no):
        """goes on if true, else to the label no"""
        if isinstance(x,ast.BoolOp):
            if isinstance(x.op,ast.And):
                for v in x.values: s.cond(v,no)
            else:
                y=s.lab()
                for v in x.values[:-1]: n=s.lab(); s.cond(v,n); s.e("jbra "+y); s.e(n+":")
                s.cond(x.values[-1],no); s.e(y+":")
            return
        if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.Not): y=s.lab(); s.cond(x.operand,y); s.e("jbra "+no,y+":"); return
        if isinstance(x,ast.Compare):
            op=type(x.ops[0]); l,r=x.left,x.comparators[0]; c=s.const(r)
            if c is not None and op in (ast.Gt,ast.LtE): r=ast.Constant(c+1); op={ast.Gt:ast.GtE,ast.LtE:ast.Lt}[op]; c+=1
            elif op in (ast.Gt,ast.LtE): l,r=r,l; op={ast.Gt:ast.Lt,ast.LtE:ast.GtE}[op]
            if c==0: s.ev(l); s.e("sub #0")
            else: t=s.two(l,r,0); s.e(f"cmp r{t}")
            return s.e("j"+{ast.Eq:"bne",ast.NotEq:"beq",ast.Lt:"bge",ast.GtE:"blt"}[op]+" "+no)
        s.ev(x); s.e("sub #0","jbeq "+no)
    def store(s,t,value):
        if isinstance(t,ast.Name): s.ev(value); return s.e(f"sms ({s.var(t.id)}),r0")
        a=t.value.id; b,k=s.A[a]; c=s.const(t.slice)
        if k=="w" and c is not None: s.ev(value); ad=b+2*c; return s.e(f"sms ({ad}),r0" if ad<512 else f"sm ({ad}),r0")
        s.ev(value); s.e("move r1,r0"); s.addr(a,t.slice,1); s.e("from r1",("stw" if k=="w" else "stb")+" (r0)")
    def block(s,b):
        for x in b: s.st(x)
    def st(s,x):
        if isinstance(x,ast.Assign):
            for t in x.targets: s.store(t,x.value)
        elif isinstance(x,ast.AugAssign): s.store(x.target,ast.BinOp(x.target,x.op,x.value))
        elif isinstance(x,ast.If):
            n=s.lab(); s.cond(x.test,n); s.block(x.body)
            if x.orelse: e=s.lab(); s.e("jbra "+e,n+":"); s.block(x.orelse); s.e(e+":")
            else: s.e(n+":")
        elif isinstance(x,ast.While): a,n=s.lab(),s.lab(); s.L.append((a,n)); s.e("cache",a+":"); s.cond(x.test,n); s.block(x.body); s.e("jbra "+a,n+":"); s.L.pop()
        elif isinstance(x,ast.For):
            r=x.iter.args; lo,hi=(r[0],r[1]) if len(r)>1 else (ast.Constant(0),r[0]); by=r[2] if len(r)>2 else ast.Constant(1); a,c,n=s.lab(),s.lab(),s.lab(); s.store(x.target,lo); s.L.append((c,n)); s.e("cache",a+":")
            s.cond(ast.Compare(x.target,[ast.Lt()],[hi]),n); s.block(x.body); s.e(c+":"); s.store(x.target,ast.BinOp(x.target,ast.Add(),by)); s.e("jbra "+a,n+":"); s.L.pop()
        elif isinstance(x,ast.Continue): s.e("jbra "+s.L[-1][0])
        elif isinstance(x,ast.Break): s.e("jbra "+s.L[-1][1])
        elif isinstance(x,ast.Return):
            if x.value: s.ev(x.value)
            s.e("jbra end_"+s.fn)
        elif isinstance(x,ast.Expr):
            if isinstance(x.value,ast.Constant): s.e(*[p for l in x.value.value.split("\n") for p in [l.split(";")[0].strip()] if p]) # assembler
            else: s.ev(x.value)
        elif isinstance(x,ast.Pass): pass
        else: raise SystemExit("gsl: "+ast.dump(x))
    def compile(s,text,asm={}):
        """functions called main_* end with stop. asm: names and parameters of functions in assembler"""
        s.F.update(asm); t=ast.parse(text).body
        for f in t: s.F[f.name]=[a.arg for a in f.args.args]
        for f in t:
            s.fn=f.name; s.L=[]; s.e(f.name+":"); top=f.name.startswith("main_"); r=s.var("_"+f.name) if not top else 0
            if not top: s.e(f"sms ({r}),r11")
            s.block(f.body); s.e("end_"+f.name+":"); s.e(*(["stop","nop"] if top else [f"lms r11,({r})","jmp r11","nop"]))
        return "\n".join(s.o)
