# unspcc.py game.i OUT.bin RAMTOP : a small translator from C to the machine words of the SunPlus unSP processor (16 bits, counts words, not bytes). Our own.
# Every value is one word; u8 and s8 are kept in range when they are stored. No recursion: every variable has a fixed place, functions that never run at the same time share theirs.
# long exists only in constant sums, no struct, no switch. Functions named *_irq are interrupts. asm_("name",..) are the special orders below.
import sys,struct
from pycparser import c_parser,c_ast as A
src=open(sys.argv[1]).read(); ORG=0x4000
ast=c_parser.CParser().parse(src)
# ---- types: ('i',bits,signed) ('p',type) ('a',type,n) ('f',ret,params) ('v',)
I=lambda b,s:('i',b,s); INT=I(16,1); UINT=I(16,0); VOID=('v',); TD={}
def base(names):
    n=[x for x in names if x not in('const','volatile','static')]
    if len(n)==1 and n[0] in TD: return TD[n[0]]
    if n==['void']: return VOID
    u='unsigned' in n
    if 'char' in n: return I(8,0 if u else 1)
    if 'long' in n: return I(32,0 if u else 1)
    return UINT if u else INT
def typ(t):
    if isinstance(t,A.TypeDecl): return base(t.type.names)
    if isinstance(t,A.PtrDecl): return ('p',typ(t.type))
    if isinstance(t,A.ArrayDecl): return ('a',typ(t.type),const(t.dim) if t.dim else None)
    if isinstance(t,A.FuncDecl): return ('f',typ(t.type),[] if not t.args else [decay(typ(p.type)) for p in t.args.params if not(typ(p.type)==VOID)])
    if isinstance(t,A.Typename): return typ(t.type)
    raise SyntaxError(type(t))
decay=lambda t:('p',t[1]) if t[0]=='a' else ('p',t) if t[0]=='f' else t
def size(t): return t[2]*size(t[1]) if t[0]=='a' else 1
class NC(Exception): pass
def wrap(v,t):
    if t[0]!='i': return v&0xffff
    v&=(1<<t[1])-1; return v-(1<<t[1]) if t[2] and v>>(t[1]-1) else v
def arith(a,b):
    if a[0]!='i': return a
    if b[0]!='i': return b
    n=max(16,a[1],b[1]); u=any(x[1]==n and not x[2] for x in(a,b)); return I(n,0 if u else 1)
prom=lambda t:I(max(16,t[1]),t[2] if t[1]>=16 else 1) if t[0]=='i' else t
OPS={'+':lambda a,b:a+b,'-':lambda a,b:a-b,'*':lambda a,b:a*b,'&':lambda a,b:a&b,'|':lambda a,b:a|b,'^':lambda a,b:a^b,'<<':lambda a,b:a<<b,'>>':lambda a,b:a>>b,'<':lambda a,b:int(a<b),'>':lambda a,b:int(a>b),'<=':lambda a,b:int(a<=b),'>=':lambda a,b:int(a>=b),'==':lambda a,b:int(a==b),'!=':lambda a,b:int(a!=b),'/':lambda a,b:int(a/b) if b else 0,'%':lambda a,b:a-int(a/b)*b if b else 0,'&&':lambda a,b:int(bool(a and b)),'||':lambda a,b:int(bool(a or b))}
CMP=('<','>','<=','>=','==','!=')
def cval(e): # (value,type) or NC
    if isinstance(e,A.Constant):
        if e.type=='char': s=e.value[1:-1]; return (ord(s) if len(s)==1 else {'\\0':0,'\\n':10,"\\'":39,'\\\\':92}[s]),INT
        if e.type=='string': raise NC
        s=e.value.lower(); u='u' in s; l='l' in s; v=int(s.rstrip('ul'),0) if not(s[0]=='0' and s.rstrip('ul').isdigit() and len(s.rstrip('ul'))>1) else int(s.rstrip('ul'),8)
        n=32 if l or v>0xffff else 16
        if n==16 and v>32767: u=u or s.startswith('0x'); n=16 if u else 32
        return v,I(n,0 if u else 1)
    if isinstance(e,A.UnaryOp):
        if e.op=='sizeof': return size(typ(e.expr) if isinstance(e.expr,A.Typename) else ty(e.expr)),UINT
        if e.op in('-','~','!','+'):
            v,t=cval(e.expr); t=prom(t); return wrap({'-':-v,'~':~v,'!':int(not v),'+':v}[e.op],t),INT if e.op=='!' else t
        raise NC
    if isinstance(e,A.BinaryOp):
        a,s=cval(e.left)
        if e.op=='&&' and not a: return 0,INT
        if e.op=='||' and a: return 1,INT
        b,t=cval(e.right)
        if s[0]!='i' or t[0]!='i': raise NC
        r=prom(s) if e.op in('<<','>>') else arith(s,t); a=wrap(a,r); b=b if e.op in('<<','>>') else wrap(b,r); v=OPS[e.op](a,b)
        return (v,INT) if e.op in CMP+('&&','||') else (wrap(v,r),r)
    if isinstance(e,A.TernaryOp): return cval(e.iftrue if cval(e.cond)[0] else e.iffalse)
    if isinstance(e,A.Cast): v,_=cval(e.expr); t=typ(e.to_type); return wrap(v,t),t
    raise NC
def const(e): return cval(e)[0]
def isc(e):
    try: return cval(e)
    except NC: return None
# ---- names
class V: # a variable
    def __init__(s,name,t,where): s.name=name; s.t=t; s.where=where; s.addr=None; s.taken=0; s.fn=None
G={}; F={}; ROM=[]; STR={}; INITS=[]; scope=[]; CUR=None; uses={}
def look(n):
    for s in reversed(scope):
        if n in s: return s[n]
    if n in G: return G[n]
    raise NameError(n)
def ty(e):
    c=isc(e) if not isinstance(e,A.ID) else None
    if c: return c[1]
    if isinstance(e,A.ID): return look(e.name).t
    if isinstance(e,A.Constant): return ('p',I(8,1))
    if isinstance(e,A.ArrayRef): return ty(e.name)[1]
    if isinstance(e,A.UnaryOp):
        if e.op=='*': t=ty(e.expr); return t[1] if t[0] in 'pa' else t
        if e.op=='&': return ('p',ty(e.expr))
        if e.op in('++','--','p++','p--'): return ty(e.expr)
        return INT if e.op=='!' else prom(ty(e.expr))
    if isinstance(e,A.BinaryOp):
        if e.op in CMP+('&&','||'): return INT
        a,b=decay(ty(e.left)),decay(ty(e.right))
        if a[0]=='p' and b[0]=='p': return INT
        return prom(a) if e.op in('<<','>>') else arith(a,b)
    if isinstance(e,A.Assignment): return ty(e.lvalue)
    if isinstance(e,A.TernaryOp): return arith(decay(ty(e.iftrue)),decay(ty(e.iffalse)))
    if isinstance(e,A.Cast): return typ(e.to_type)
    if isinstance(e,A.ExprList): return ty(e.exprs[-1])
    if isinstance(e,A.FuncCall):
        if e.name.name in BUILT: return BUILT[e.name.name]
        t=ty(e.name); t=t[1] if t[0]=='p' else t; return t[1]
    raise SyntaxError(type(e).__name__)
BUILT={'mulh':UINT,'dma_':VOID,'irq_on':VOID,'irq_off':VOID,'far_':UINT}
FULL=(-32768,65535)
def rng(e): # what values it can have
    c=isc(e)
    if c: return c[0],c[0]
    t=ty(e); own={(8,0):(0,255),(8,1):(-128,127),(16,0):(0,65535),(16,1):(-32768,32767)}.get(t[1:],FULL) if t[0]=='i' else (0,65535)
    if isinstance(e,A.BinaryOp):
        if e.op in CMP+('&&','||'): return 0,1
        if ty(e.left)[0]!='i' or ty(e.right)[0]!='i': return own
        a,b=rng(e.left),rng(e.right)
        if e.op=='&':
            for x in(a,b):
                if x[0]==x[1] and x[0]>=0: return 0,x[0]
            if a[0]>=0 and b[0]>=0: return 0,min(a[1],b[1])
            return own
        if e.op in('|','^') and a[0]>=0 and b[0]>=0: n=max(a[1],b[1]).bit_length(); return 0,(1<<n)-1
        if e.op in('+','-','*','>>','<<') or e.op in('/','%') and a[0]>=0 and b[0]>0:
            if e.op in('<<','>>') and b[1]>15 or b[0]<0 and e.op in('<<','>>'): return own
            if e.op=='>>' and not t[2]: a=(a[0]&65535,a[1]&65535) if a[0]>=0 else (0,65535)
            q=[OPS[e.op](x,y) for x in a for y in b]
            if e.op=='%': q=[0,b[1]-1]
            if min(q)>=own[0] and max(q)<=own[1]: return min(q),max(q)
        return own
    if isinstance(e,A.TernaryOp): a,b=rng(e.iftrue),rng(e.iffalse); return min(a[0],b[0]),max(a[1],b[1])
    if isinstance(e,A.Cast) and t[0]=='i': a=rng(e.expr); return a if a[0]>=own[0] and a[1]<=own[1] else own
    if isinstance(e,A.UnaryOp) and e.op=='-': a=rng(e.expr); return (-a[1],-a[0]) if -a[1]>=own[0] and -a[0]<=own[1] else own
    if isinstance(e,A.UnaryOp) and e.op=='!': return 0,1
    return own
# ---- machine words
code=[]; have={}; flag=[None]; nl=[0]
OPN={'+':0,'-':2,'cmp':4,'neg':6,'^':8,'=':9,'|':10,'&':11,'test':12,'st':13}
def lab(): nl[0]+=1; return f".{nl[0]}"
def put(*w): code.append(('w',)+w)
def label(l): code.append(('l',l)); have.clear(); flag[0]=None
def wrote(r,fl=True): have.pop(r,None); flag[0]=r if fl else None
def alu(op,d,o,s=None): # d = s op o; o: ('i',v) ('L',label,off) ('r',reg) ('m',addr) ('@',reg,mode) ('s',reg,kind,n)
    s=d if s is None else s; n=OPN[op]; k=o[0]
    if op=='=' and k=='m' and o[1] is not None:
        for r,a in list(have.items()):
            if a==o[1]:
                if r==d: flag[0]=None; return
                alu('=',d,('r',r)); have[d]=o[1]; return
    x=d<<9
    if k=='i':
        v=o[1]&0xffff
        if op in '+-' and v>=0xffc0 and s==d: op='-' if op=='+' else '+'; n=OPN[op]; v=65536-v
        if v<64 and (s==d or op=='='): put(n<<12|x|1<<6|v)
        else: put(n<<12|x|4<<6|1<<3|(s if op!='=' else d),v)
    elif k=='L': put(n<<12|x|4<<6|1<<3|(s if op!='=' else d),o)
    elif k=='r':
        assert s==d; put(n<<12|x|4<<6|o[1])
    elif k=='m':
        a=o[1]
        if isinstance(a,int) and a<64 and s==d: put(n<<12|x|7<<6|a)
        else: put(n<<12|x|4<<6|2<<3|(s if op!='=' else d),a if isinstance(a,int) else ('L',)+a)
    elif k=='@': assert s==d; put(n<<12|x|3<<6|o[2]<<3|o[1])
    elif k=='s': # shifted by 1 to 4
        assert s==d; m={'asr':(4,3),'lsl':(5,-1),'lsr':(5,3)}[o[2]]; put(n<<12|x|m[0]<<6|(o[3]+m[1])<<3|o[1])
    if op in('cmp','test'): flag[0]=None
    else: wrote(d); 
    if op=='=' and k=='m': have[d]=o[1]
def store(a,r):
    if isinstance(a,int) and a<64: put(0xd<<12|r<<9|7<<6|a)
    else: put(0xd<<12|r<<9|4<<6|3<<3|r,a if isinstance(a,int) else ('L',)+a)
    for q in [q for q,x in have.items() if x==a]: del have[q]
    have[r]=a
private=set()
def storei(p,r,mode=0):
    put(0xd<<12|r<<9|3<<6|mode<<3|p)
    if mode: wrote(p,False)
    for q in [q for q,x in have.items() if x not in private]: del have[q]
def push(r): put(0xd<<12|r<<9|2<<6|1<<3|0)
def pop(r): put(9<<12|(r-1)<<9|2<<6|1<<3|0); wrote(r,False)
def jump(cc,l): code.append(('j',cc,l))
def call(l): put(0xf040,('L',l,0)); have.clear(); flag[0]=None
def shift(d,kind,n):
    while n>0: k=min(4,n); alu('=',d,('s',d,kind,k)); n-=k
REGS=(1,2,3,4)
def simple(e): # an operand that needs no register
    c=isc(e)
    if c: return ('i',c[0]&0xffff)
    if isinstance(e,A.Cast):
        t=typ(e.to_type); a=rng(e.expr)
        if t[0]=='p' or t[0]=='i' and (t[1]==16 or a[0]>=(0 if not t[2] else -128) and a[1]<=(255 if not t[2] else 127)): return simple(e.expr)
        return None
    if isinstance(e,A.Constant): return ('L',string(e.value),0)
    if isinstance(e,A.ID):
        v=look(e.name)
        if v.t[0]=='a' or v.t[0]=='f': return ('L',v.addr,0) if isinstance(v.addr,str) else ('i',v.addr)
        return ('m',(v.addr,0) if isinstance(v.addr,str) else v.addr)
    if isinstance(e,A.ArrayRef):
        t=ty(e.name); i=isc(e.subscript); b=simple(e.name) if t[0]=='a' else None
        if i and b and t[1][0]!='a': return ('m',b[1]+i[0]) if b[0]=='i' else ('m',(b[1],b[2]+i[0])) if b[0]=='L' else None
    if isinstance(e,A.UnaryOp) and e.op=='&':
        x=simple(e.expr)
        if x and x[0]=='m': return ('i',x[1]) if isinstance(x[1],int) else ('L',)+x[1]
        if x: return x
    if isinstance(e,A.BinaryOp) and e.op in '+-' and decay(ty(e.left))[0]=='p' and isc(e.right):
        x=simple(e.left); n=const(e.right)*size(decay(ty(e.left))[1]); n=n if e.op=='+' else -n
        if x and x[0] in 'iL': return ('i',x[1]+n) if x[0]=='i' else ('L',x[1],x[2]+n)
    return None
def string(s):
    if s not in STR: STR[s]=f"str{len(STR)}"
    return STR[s]
class Calls(A.NodeVisitor):
    def __init__(s): s.n=[]
    def visit_FuncCall(s,e): s.n.append(e.name.name); s.generic_visit(e)
def calls(e): v=Calls(); v.visit(e); return [n for n in v.n if n not in('mulh','irq_on','irq_off','dma_','far_')]
def muls(e): # does it use the two result registers
    r=[0]
    class M(A.NodeVisitor):
        def visit_BinaryOp(s,b):
            if isc(b): return
            if b.op=='*' and not cheapmul(b): r[0]=1
            if b.op in '/%' : r[0]=1
            if b.op in('<<','>>') and not isc(b.right): r[0]=1
            s.generic_visit(b)
        def visit_FuncCall(s,b): r[0]=1
    M().visit(e); return r[0]
def cheapmul(e):
    for a,b in((e.left,e.right),(e.right,e.left)):
        c=isc(b)
        if c and c[0]>0 and bin(c[0]).count('1')<=3 and c[0]<4096: return a,c[0]
    return None
def spill(fr,need,d): # registers of need that are in use: keep them
    return [r for r in need if r not in fr and r!=d]
def binop(op,d,L,R,fr,t):
    """d = L op R for the simple orders"""
    o=simple(R)
    if o: 
        s=simple(L)
        if s and s[0]=='m' and o[0] in 'iLm' and op!='=':
            for r,a in have.items():
                if a==s[1] and r!=d and not(o[0]=='i' and o[1]<64): alu(op,d,o,r); return
        gen(L,d,fr); alu(op,d,o); return
    if op in '+&|^' and simple(L): gen(R,d,fr); alu(op,d,simple(L)); return
    # the right side may be a shifted value
    f=[r for r in fr if r!=d]; bad=calls(R) or (muls(R) and d in(3,4)) or not f
    if muls(R): f=[r for r in f if r<3] or f
    if not bad:
        if op in '+&|^' and (calls(L) or muls(L)) and not calls(R): pass
        gen(L,d,fr); q=f[0]; gen(R,q,[r for r in f if r!=q]); alu(op,d,('r',q)); return
    gen(R,d,fr); push(d); gen(L,d,fr); q=next((r for r in fr if r!=d),None)
    if q is None: raise SyntaxError("registers")
    pop(q); alu(op,d,('r',q))
def fitinto(t,e,d): # cut the value in d to the type
    if t[0]!='i' or t[1]!=8: return
    a=rng(e)
    if not t[2]:
        if a[0]<0 or a[1]>255: alu('&',d,('i',255))
    elif a[0]<-128 or a[1]>127: shift(d,'lsl',8); shift(d,'asr',8)
def address(e,d,fr): # where it stands: ('m',addr) or ('@',reg,0)
    s=simple(e)
    if s and s[0]=='m': return s
    if isinstance(e,A.UnaryOp) and e.op=='*':
        x=e.expr
        if isinstance(x,A.UnaryOp) and x.op=='p++' and isinstance(x.expr,A.ID) and size(ty(x.expr)[1])==1:
            v=simple(x.expr); gen(x.expr,d,fr); q=next(r for r in fr if r!=d); alu('+',q,('i',1),None) if 0 else None
            alu('=',q,('r',d)); alu('+',q,('i',1)); store(v[1],q); return ('@',d,0)
        gen(x,d,fr); return ('@',d,0)
    if isinstance(e,A.ArrayRef):
        t=decay(ty(e.name)); b=simple(e.name) if ty(e.name)[0]=='a' or simple(e.name) else None; k=size(t[1])
        if b is None or k!=1:
            gen(A.BinaryOp('+',e.name,e.subscript),d,fr); return ('@',d,0)
        i=simple(e.subscript)
        if b[0] in 'iL' and i and i[0]=='m':
            for r,a in have.items():
                if a==i[1]: put(OPN['+']<<12|d<<9|4<<6|1<<3|r,b if b[0]=='L' else b[1]&0xffff); wrote(d); return ('@',d,0)
        gen(e.subscript,d,fr); alu('+',d,b); return ('@',d,0)
    if isinstance(e,A.Cast): return address(e.expr,d,fr)
    raise SyntaxError("no place "+type(e).__name__)
def assign(e,d,fr,want):
    op=e.op[:-1]; t=ty(e.lvalue); R=e.rvalue
    if op: R2=A.BinaryOp(op,e.lvalue,R) if t[0]=='i' else A.BinaryOp(op,e.lvalue,R)
    else: R2=R
    s=simple(e.lvalue)
    if s and s[0]=='m': gen(R2,d,fr); fitinto(t,R2,d); store(s[1],d); return
    f=[r for r in fr if r!=d]
    if not op:
        if calls(R) or muls(R) and len(f)<3 or not f or calls(e.lvalue):
            gen(R,d,fr); fitinto(t,R,d); push(d); a=address(e.lvalue,d,fr); q=next(r for r in fr if r!=d)
            assert not calls(e.lvalue) or 1
            pop(q); storei(d,q); 
            if want: alu('=',d,('r',q))
            return
        gen(R,d,fr); fitinto(t,R,d)
        q=[r for r in f if r<3 or not muls(e.lvalue)] or f; q=q[0]; a=address(e.lvalue,q,[r for r in f if r!=q]); storei(q,d) if a[0]=='@' else store(a[1],d); return
    # change in place: the address first, kept in a register (or on the stack)
    q=f[0]; a=address(e.lvalue,q,[r for r in fr if r!=q]); 
    keep=calls(R) or muls(R) or op in '*/%'
    tmp=V('.tmp',t,'reg'); 
    if keep:
        push(q); alu('=',d,('@',q,0)); push(d); 
        # value is now on the stack: work with the right side first
        gen(R,d,fr); q2=[r for r in fr if r!=d][0]; alu('=',q2,('r',d)); pop(d); two(op,d,q2,fr,arith(prom(t),ty(R)),t,R); fitinto(t,R2,d); q3=[r for r in fr if r!=d][0]; pop(q3); storei(q3,d); return
    o=simple(R); g=[r for r in f if r!=q]
    if op in('<<','>>'): alu('=',d,('@',q,0)); shift(d,'lsl' if op=='<<' else 'asr' if prom(t)[2] else 'lsr',const(R)); fitinto(t,R2,d); storei(q,d); return
    if o: alu('=',d,('@',q,0)); alu(op,d,o)
    else: gen(R,d,g+[]) if op in '+&|^' else None; 
    if not o:
        if op in '+&|^': alu(op,d,('@',q,0))
        else: r=g[0]; gen(R,r,[x for x in g if x!=r]); alu('=',d,('@',q,0)); alu(op,d,('r',r))
    fitinto(t,R2,d); storei(q,d)
def two(op,d,q,fr,t,lt,R): # d = d op q, for the big orders too
    if op in '+-&|^': alu(op,d,('r',q)); return
    sv=[r for r in (3,4) if r not in fr and r!=d and r!=q]
    for r in sv: push(r)
    if op=='*':
        a,b=d,q; put(0xf108|a<<9|b); wrote(3,False); wrote(4,False)
        if d!=3: alu('=',d,('r',3))
    elif op in('<<','>>'):
        loop('lsl' if op=='<<' else 'asr' if prom(lt)[2] else 'lsr',d,q)
    else:
        l={('/',0):'udiv_',('%',0):'umod_',('/',1):'sdiv_',('%',1):'smod_'}[op,1 if t[2] else 0]; live=[r for r in (1,2) if r not in fr and r!=d and r!=q]
        for r in live: push(r)
        if (d,q)==(2,1): alu('=',3,('r',1)); alu('=',1,('r',2)); alu('=',2,('r',3))
        elif d==2: alu('=',1,('r',2)); alu('=',2,('r',q))
        elif q==1: alu('=',2,('r',1)); alu('=',1,('r',d))
        else:
            if q!=2: alu('=',2,('r',q))
            if d!=1: alu('=',1,('r',d))
        lib.add(l); call(l)
        if d!=1: alu('=',d,('r',1))
        for r in reversed(live): pop(r)
    for r in reversed(sv): pop(r)
lib=set()
def loop(kind,d,q):
    a,b=lab(),lab(); label(a); alu('-',q,('i',1)); jump(7,b); alu('=',d,('s',d,kind,1)); jump(14,a); label(b)
def gen(e,d,fr):
    """value of e into register d; registers in fr (without d) may be used"""
    s=simple(e)
    if s: alu('=',d,s); return
    if isinstance(e,A.ID): raise SyntaxError(e.name)
    need=2 if isinstance(e,A.Assignment) else 1
    if len([r for r in fr if r!=d])<need: # too few free registers: put one aside
        x=next(r for r in REGS if r!=d and r not in fr); push(x); gen(e,d,[*fr,x]+([] if d in fr else [d])); pop(x); return
    if isinstance(e,A.ArrayRef) or isinstance(e,A.UnaryOp) and e.op=='*':
        t=ty(e); 
        if t[0]=='a':
            if isinstance(e,A.ArrayRef): gen(A.BinaryOp('+',e.name,e.subscript),d,fr)
            else: gen(e.expr,d,fr)
            return
        a=address(e,d,fr); alu('=',d,a); return
    if isinstance(e,A.Cast): t=typ(e.to_type); gen(e.expr,d,fr); t[0]=='i' and fitinto(t,e.expr,d); return
    if isinstance(e,A.UnaryOp):
        o=e.op
        if o=='-': gen(e.expr,d,fr); alu('neg',d,('r',d)); return
        if o=='~': gen(e.expr,d,fr); alu('^',d,('i',0xffff)); return
        if o=='+': gen(e.expr,d,fr); return
        if o=='!': truth(e,d,fr); return
        if o=='&': address(e.expr,d,fr); return
        t=ty(e.expr); k=1 if t[0]=='i' else size(t[1]); one=A.Constant('int',str(k)); op='+' if '++' in o else '-'
        if o[0]!='p': assign(A.Assignment(op+'=',e.expr,A.Constant('int','1')),d,fr,1); return
        q=next(r for r in fr if r!=d); s=simple(e.expr)
        if s: alu('=',d,s); alu('=',q,('r',d)); alu(op,q,('i',k)); fitinto(t,A.BinaryOp(op,e.expr,one),q); store(s[1],q); return
        a=address(e.expr,q,[r for r in fr if r not in(q,d)]); alu('=',d,('@',q,0)); push(d); alu(op,d,('i',k)); fitinto(t,A.BinaryOp(op,e.expr,one),d); storei(q,d); pop(d); return
    if isinstance(e,A.ExprList):
        for x in e.exprs[:-1]: effect(x)
        gen(e.exprs[-1],d,fr); return
    if isinstance(e,A.Assignment): assign(e,d,fr,1); return
    if isinstance(e,A.TernaryOp):
        a,b=lab(),lab(); test(e.cond,a,0,d,fr); gen(e.iftrue,d,fr); jump(14,b); label(a); gen(e.iffalse,d,fr); label(b); return
    if isinstance(e,A.FuncCall): invoke(e,d,fr); return
    if isinstance(e,A.BinaryOp):
        o=e.op; L,R=e.left,e.right
        if o in CMP+('&&','||'): truth(e,d,fr); return
        lt,rt=decay(ty(L)),decay(ty(R))
        if lt[0]=='p' and rt[0]=='i' and size(lt[1])>1: R=A.BinaryOp('*',R,A.Constant('int',str(size(lt[1]))))
        if rt[0]=='p' and lt[0]=='i' and size(rt[1])>1: L=A.BinaryOp('*',L,A.Constant('int',str(size(rt[1]))))
        if o in '+-&|^': binop(o,d,L,R,fr,None); return
        if o in('<<','>>') and isc(R): gen(L,d,fr); shift(d,'lsl' if o=='<<' else 'asr' if prom(lt)[2] and rng(L)[0]<0 else 'lsr',const(R)); return
        if o=='*' and cheapmul(e):
            x,c=cheapmul(e); gen(x,d,fr); bits=[i for i in range(12) if c>>i&1]; q=next((r for r in fr if r!=d),None)
            if len(bits)==1: shift(d,'lsl',bits[0]); return
            if q:
                alu('=',q,('r',d)); shift(d,'lsl',bits[-1]-bits[-2]) # Horner: d = ((x<<a)+x)<<b ..
                for i in range(len(bits)-2,-1,-1): alu('+',d,('r',q)); shift(d,'lsl',bits[i]-(bits[i-1] if i else 0))
                return
        if o in '/%' and isc(R) and rng(L)[0]>=0:
            c=const(R)
            if c>0 and c&(c-1)==0: gen(L,d,fr); shift(d,'lsr',c.bit_length()-1) if o=='/' else alu('&',d,('i',c-1)); return
        f=[r for r in fr if r!=d and r<3] or [r for r in fr if r!=d]; q=f[0] if f else None
        if q is None: raise SyntaxError("registers")
        if calls(R) or muls(R): gen(R,d,fr); push(d); gen(L,d,fr); pop(q)
        else: gen(L,d,fr); gen(R,q,[r for r in fr if r not in(d,q)])
        t=arith(lt,rt)
        if rng(L)[0]>=0 and rng(R)[0]>=0 and t[1]==16: t=UINT
        two(o,d,q,fr,t,UINT if rng(L)[0]>=0 else lt,R); return
    raise SyntaxError(type(e).__name__)
def truth(e,d,fr): a,b=lab(),lab(); test(e,a,0,d,fr); alu('=',d,('i',1)); jump(14,b); label(a); alu('=',d,('i',0)); label(b)
def test(e,l,when,d=1,fr=REGS): # goes to l when e is false (when=0) or true (1)
    c=isc(e)
    if c:
        if bool(c[0])==bool(when): jump(14,l)
        return
    if isinstance(e,A.UnaryOp) and e.op=='!': test(e.expr,l,1-when,d,fr); return
    if isinstance(e,A.BinaryOp) and e.op in('&&','||'):
        if (e.op=='&&')==(when==0): test(e.left,l,when,d,fr); test(e.right,l,when,d,fr)
        else: x=lab(); test(e.left,x,1-when,d,fr); test(e.right,l,when,d,fr); label(x)
        return
    if isinstance(e,A.BinaryOp) and e.op in CMP:
        L,R,o=e.left,e.right,e.op
        if isc(L) and not isc(R): L,R=R,L; o={'<':'>','>':'<','<=':'>=','>=':'<='}.get(o,o)
        a,b=decay(ty(L)),decay(ty(R)); u=not arith(a,b)[2] if a[0]=='i' and b[0]=='i' else 1
        x,y=rng(L),rng(R)
        if x[0]>=0 and y[0]>=0 and (x[1]>32767 or y[1]>32767): u=1
        if isc(R) and const(R)==0 and o in('==','!='): zero(L,d,fr)
        elif isc(R) and const(R)==0 and not u and o in('<','>='): zero(L,d,fr); jump({('<',1):7,('<',0):6,('>=',1):6,('>=',0):7}[o,when],l); return
        else: binop('cmp',d,L,R,fr,None)
        cc={'==':5,'!=':4,'<':0 if u else 3,'>=':1 if u else 2,'>':9 if u else 11,'<=':8 if u else 10}
        if not when: o={'==':'!=','!=':'==','<':'>=','>=':'<','>':'<=','<=':'>'}[o]
        jump(cc[o],l); return
    if isinstance(e,A.BinaryOp) and e.op=='&' and (simple(e.right) or simple(e.left)):
        L,R=(e.left,e.right) if simple(e.right) else (e.right,e.left); gen(L,d,fr); alu('test',d,simple(R)); jump(4 if when else 5,l); return
    zero(e,d,fr); jump(4 if when else 5,l)
def zero(e,d,fr): # sets the marks for "is it nothing" and the sign
    gen(e,d,fr)
    if flag[0]!=d: alu('cmp',d,('i',0))
def effect(e):
    if isinstance(e,A.ExprList):
        for x in e.exprs: effect(x)
    elif isinstance(e,A.Assignment): assign(e,1,REGS,0)
    elif isinstance(e,A.UnaryOp) and e.op in('p++','p--'): assign(A.Assignment(e.op[1]+'=',e.expr,A.Constant('int','1')),1,REGS,0)
    elif isinstance(e,A.Cast): effect(e.expr)
    elif isinstance(e,A.TernaryOp): a,b=lab(),lab(); test(e.cond,a,0); effect(e.iftrue); jump(14,b); label(a); effect(e.iffalse); label(b)
    elif isinstance(e,A.BinaryOp) and e.op=='&&': a=lab(); test(e.left,a,0); effect(e.right); label(a)
    elif isinstance(e,(A.ID,A.Constant)): pass
    else: gen(e,1,REGS)
def invoke(e,d,fr):
    n=e.name.name; a=e.args.exprs if e.args else []; busy=[r for r in REGS if r not in fr and r!=d]
    if n=='irq_on': put(0xf149); return
    if n=='irq_off': put(0xf148); return
    if n=='mulh': # the high part of 16 times 8 bits
        for r in [r for r in busy if r>2]: push(r)
        q=next(r for r in fr if r!=d and r<3) if d!=1 or 2 in fr else 2
        if calls(a[1]) or muls(a[1]): gen(a[1],d,fr); push(d); gen(a[0],d,fr); pop(q)
        else: gen(a[0],d,fr); gen(a[1],q,[r for r in fr if r not in(d,q)])
        put(0xf008|d<<9|q); wrote(3,False); wrote(4,False); shift(4,'lsl',8); shift(3,'lsr',8); alu('|',3,('r',4))
        if d!=3: alu('=',d,('r',3))
        for r in reversed([r for r in busy if r>2]): pop(r)
        return
    if n=='dma_': # dma_(low part, high part of where from, to, how many)
        for k,p in((0,0x3e00),(1,0x3e01),(2,0x3e03),(3,0x3e02)): gen(a[k],d,fr); store(p,d); have.clear()
        return
    v=look(n); assert not busy or d is not None
    for r in busy: push(r)
    if v.t[0]=='f':
        P=F[n]['params']; hard=[bool(calls(x)) for x in a]
        assert len(P)==len(a),n
        if any(hard[i] for i in range(1,len(a))) or any(hard):
            last=max(i for i,h in enumerate(hard) if h); 
            for i in range(last+1):
                gen(a[i],1,REGS); fitinto(P[i].t,a[i],1)
                if i<last: push(1)
                else: store(P[i].addr,1)
            for i in range(last-1,-1,-1): pop(1); store(P[i].addr,1)
            rest=range(last+1,len(a))
        else: rest=range(len(a))
        for i in rest: gen(a[i],1,REGS); fitinto(P[i].t,a[i],1); store(P[i].addr,1)
        call(n)
    else: raise SyntaxError("call through a pointer")
    if d!=1 and v.t[1]!=VOID: alu('=',d,('r',1))
    for r in reversed(busy): pop(r)
# ---- statements
loops=[]
def stmt(s):
    if s is None or isinstance(s,A.EmptyStatement): return
    if isinstance(s,A.Compound):
        scope.append({})
        for x in s.block_items or []: stmt(x)
        scope.pop()
    elif isinstance(s,A.DeclList): [stmt(x) for x in s.decls]
    elif isinstance(s,A.Decl):
        v=CURF['vars'][id(s)]; scope[-1][s.name]=v
        if s.init is not None and v.where=='local':
            if v.t[0]=='a': raise SyntaxError("array with values must be static")
            gen(s.init,1,REGS); fitinto(v.t,s.init,1); store(v.addr,1)
    elif isinstance(s,A.If):
        a=lab(); test(s.cond,a,0); stmt(s.iftrue)
        if s.iffalse: b=lab(); jump(14,b); label(a); stmt(s.iffalse); label(b)
        else: label(a)
    elif isinstance(s,(A.While,A.DoWhile,A.For)):
        scope.append({}); top,cont,end=lab(),lab(),lab()
        if isinstance(s,A.For) and s.init is not None: stmt(s.init) if isinstance(s.init,A.DeclList) else effect(s.init)
        c=s.cond
        if not isinstance(s,A.DoWhile) and c is not None: test(c,end,0)
        label(top); loops.append((cont,end)); stmt(s.stmt); loops.pop(); label(cont)
        if isinstance(s,A.For) and s.next is not None: effect(s.next)
        if c is not None: test(c,top,1)
        else: jump(14,top)
        label(end); scope.pop()
    elif isinstance(s,A.Return):
        if s.expr is not None: gen(s.expr,1,REGS); fitinto(CURF['ret'],s.expr,1)
        jump(14,CURF['end'])
    elif isinstance(s,A.Break): jump(14,loops[-1][1])
    elif isinstance(s,A.Continue): jump(14,loops[-1][0])
    else: effect(s)
# ---- what there is
def initwords(t,i):
    if t[0]=='a':
        if isinstance(i,A.Constant): w=[ord(c) for c in eval('b'+i.value).decode('latin1')]+[0]; return w+[0]*((t[2] or len(w))-len(w))
        w=[]
        for x in i.exprs: w+=initwords(t[1],x)
        return w+[0]*((size(t) if t[2] else len(w))-len(w))
    c=isc(i)
    if c: return [wrap(c[0],t)&0xffff]
    return [('init',i)]
def declare(d,fn):
    t=typ(d.type); q=d.quals or []; tq=[]; x=d.type
    while not isinstance(x,A.TypeDecl): x=x.type
    rom='const' in x.quals if t[0]=='a' and t[1][0]!='p' else 'const' in getattr(d.type.type,'quals',[]) if t[0]=='a' else 0
    if t[0]=='a' and t[2] is None and d.init is not None: t=('a',t[1],len(initwords(t,d.init))//size(t[1]))
    st=fn is None or 'static' in (d.storage or []) or t[0]=='a'
    v=V(d.name,t,'global' if st else 'local')
    if t[0]=='a' and rom and d.init is not None: v.addr=f"{d.name}${len(ROM)}"; ROM.append((v.addr,initwords(t,d.init))); v.where='rom'
    elif st:
        RAMV.append(v)
        if d.init is not None and 'extern' not in (d.storage or []): INITS.append((v,initwords(t,d.init)))
    return v
RAMV=[]
class Decls(A.NodeVisitor):
    def __init__(s,f): s.f=f
    def visit_Decl(s,d): v=declare(d,s.f); s.f['vars'][id(d)]=v; v.where=='local' and s.f['locals'].append(v); s.generic_visit(d)
    def visit_FuncCall(s,e): s.f['calls'].add(e.name.name); s.generic_visit(e)
funcs=[]
for x in ast.ext:
    if isinstance(x,A.Typedef): TD[x.name]=typ(x.type)
    elif isinstance(x,A.Decl):
        t=typ(x.type)
        if t[0]=='f': G.setdefault(x.name,V(x.name,t,'fn')); G[x.name].addr=x.name
        elif x.name in G and x.init is None: pass
        elif 'extern' in (x.storage or []): pass
        else:
            if x.name in G: RAMV.remove(G[x.name])
            G[x.name]=declare(x,None)
    elif isinstance(x,A.FuncDef):
        n=x.decl.name; t=typ(x.decl.type); G[n]=V(n,t,'fn'); G[n].addr=n; f=F[n]=dict(vars={},locals=[],calls=set(),params=[],ret=t[1],node=x)
        if x.decl.type.args:
            for p in x.decl.type.args.params:
                if p.name: v=V(p.name,decay(typ(p.type)),'local'); f['params'].append(v); f['locals'].append(v)
        Decls(f).visit(x.body); funcs.append(n)
done={}
def top(n):
    if n not in done: done[n]=None; f=F[n]; b=max([top(c) for c in f['calls'] if c in F],default=0); f['base']=b; done[n]=b+len(f['locals'])
    assert done[n] is not None,"recursion "+n
    return done[n]
def reach(n,s):
    if n in s: return s
    s.add(n); [reach(c,s) for c in F[n]['calls'] if c in F]; return s
roots=[n for n in funcs if n.endswith('_irq')]; irqs=set()
for r in roots: irqs|=reach(r,set())
main=reach('main',set()); used=main|irqs; assert not (main&irqs),("used in both",main&irqs)
m=max(top(n) for n in main); at=0; end=m
for n in irqs: end=max(end,m+top(n))
for n in used:
    for k,v in enumerate(F[n]['locals']): v.addr=F[n]['base']+k+(m if n in irqs else 0); private.add(v.addr)
adr=end; 
for v in sorted(RAMV,key=lambda v:size(v.t)): v.addr=adr; adr+=size(v.t)
class Taken(A.NodeVisitor):
    def visit_UnaryOp(s,e):
        if e.op=='&' and isinstance(e.expr,A.ID): names.add(e.expr.name)
        s.generic_visit(e)
names=set(); Taken().visit(ast)
for n in used:
    for v in F[n]['locals']:
        if v.name in names: private.discard(v.addr)
RAMTOP=int(sys.argv[3],0); print("memory",adr,"words of",RAMTOP,"- places for passing values",end); assert adr<RAMTOP-100
# ---- the beginning: stack, empty memory, first values
label('_go'); alu('=',0,('i',RAMTOP-1)); alu('=',1,('i',0)); alu('=',2,('i',0)); label('.c'); storei(1,2,2); alu('cmp',1,('i',adr)); jump(4,'.c')
CURF=dict(vars={})
for v,w in INITS:
    for k,x in enumerate(w):
        if x==0: continue
        if isinstance(x,tuple): gen(x[1],1,REGS)
        else: alu('=',1,('i',x))
        store(v.addr+k,1); have.clear()
call('main'); label('.h'); jump(14,'.h')
for n in funcs:
    if n not in used: continue
    f=CURF=F[n]; label(n); f['end']=lab(); f0=len(code)
    if n in roots: put(0xd<<12|5<<9|2<<6|5<<3|0)
    scope[:]=[{v.name:v for v in f['params']}]; stmt(f['node'].body); label(f['end'])
    if n in roots: put(9<<12|0<<9|2<<6|5<<3|0); put(0x9a98)
    else: put(0x9a90)
def raw(l,*w): label(l); [put(x) for x in w]
# dividing without a sign: r1 / r2, the rest in r3
if lib:
    label('udiv_'); alu('=',3,('i',0)); alu('=',4,('i',16)); label('.d1')
    alu('+',1,('r',1)); put(1<<12|3<<9|4<<6|3); wrote(3) # r3 = r3*2 + what fell out of r1
    alu('cmp',3,('r',2)); jump(0,'.d2'); alu('-',3,('r',2)); alu('+',1,('i',1)); label('.d2'); alu('-',4,('i',1)); jump(4,'.d1'); put(0x9a90)
    label('umod_'); call('udiv_'); alu('=',1,('r',3)); put(0x9a90)
    for nm,s in(('sdiv_',0),('smod_',1)):
        label(nm); alu('=',3,('r',1))
        if not s: alu('^',3,('r',2))
        push(3); alu('cmp',1,('i',0)); jump(6,nm+'a'); alu('neg',1,('r',1)); label(nm+'a'); alu('cmp',2,('i',0)); jump(6,nm+'b'); alu('neg',2,('r',2)); label(nm+'b'); call('umod_' if s else 'udiv_'); pop(2); alu('cmp',2,('i',0)); jump(6,nm+'c'); alu('neg',1,('r',1)); label(nm+'c'); put(0x9a90)
for n,w in ROM:
    code.append(('l',n)); W=[]
    for x in w:
        if isinstance(x,tuple): s=simple(x[1]); W.append(s[1]&0xffff if s[0]=='i' else s)
        else: W.append(x&0xffff)
    code.append(('w',)+tuple(W))
for s,n in STR.items(): code.append(('l',n)); code.append(('w',)+tuple(ord(c) for c in eval('b'+s).decode('latin1'))+(0,))
# ---- places; a jump that is too short becomes a long one
long=set()
while 1:
    pos=ORG; L={}; P=[]
    for i,c in enumerate(code):
        P.append(pos)
        if c[0]=='l': L[c[1]]=pos
        elif c[0]=='w': pos+=len(c)-1
        else: pos+=1 if i not in long else 2 if c[1]==14 else 3
    more=[i for i,c in enumerate(code) if c[0]=='j' and i not in long and abs(L[c[2]]-P[i]-1)>63]
    if not more: break
    long.update(more)
out=[]; NOT={0:1,1:0,2:3,3:2,4:5,5:4,6:7,7:6,8:9,9:8,10:11,11:10}
for i,c in enumerate(code):
    if c[0]=='w': out+=[x if isinstance(x,int) else L[x[1]]+x[2]&0xffff for x in c[1:]]
    elif c[0]=='j':
        r=L[c[2]]-P[i]-1
        if i in long: out+=([] if c[1]==14 else [NOT[c[1]]<<12|7<<9|2])+[0xfe80,L[c[2]]]
        else: out.append(c[1]<<12|7<<9|(r if r>=0 else 1<<6|-r))
assert pos<0xfff0,hex(pos); out+=[0xffff]*(0x10000-ORG-len(out)); V_=lambda a,l:out.__setitem__(a-ORG,L[l])
V_(0xfff7,'_go'); 
for r in roots: V_(int(sys.argv[4],0) if len(sys.argv)>4 else 0xfff8,r)
open(sys.argv[2],'wb').write(bytes(0x8000)+struct.pack('<%dH'%len(out),*out)); print("program and tables",pos-ORG,"words")
open('map','w').write('\n'.join(f"{a:04x} {l}" for l,a in sorted(L.items(),key=lambda x:x[1]) if l[0]!='.')+'\n'+'\n'.join(f"{v.addr:04x} {v.name}" for v in RAMV)+'\n')
