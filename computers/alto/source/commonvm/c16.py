#!/usr/bin/env python3
# c16.py : a small compiler of our own for computers that have none. Reads C with the help of pycparser (after gcc -E) and gives simple steps for a machine with one accumulator, 16 bits.
# No recursion: every variable has a fixed place. A step is (operation, kind, operand): kind s = stack (left side on the stack, right side in the accumulator), i = number, w = word, b = byte, c = byte with sign
import sys,subprocess
from pycparser import c_parser,c_ast as A
INT={"u8":1,"s8":1,"u16":2,"s16":2}
class Bad(Exception): pass
class Compiler:
    def __init__(s,src,wordsize=2,wrap=False):        # wordsize 1: a computer that counts its memory in words
        s.W=wordsize; s.wrap=wrap; s.td={}; s.data=[]; s.bss=[]; s.sym={}; s.fn={}; s.code=[]; s.lab=0; s.str={}; s.cur=None; s.loops=[]; s.scope=[]; s.made=set()
        t=c_parser.CParser().parse(src); fs=[]
        for d in t.ext:
            if isinstance(d,A.Typedef): s.td[d.name]=d.name
            elif isinstance(d,A.FuncDef): s.func(d.decl); fs.append(d)
            elif isinstance(d.type,A.FuncDecl): s.func(d)
            else: s.decl(d,d.name)
        for f in fs: s.body(f)
        s.native=sorted(n for n,v in s.fn.items() if not v["def"] and v["used"])
    # ---- types
    def ty(s,n):
        if isinstance(n,A.TypeDecl): return s.ty(n.type)
        if isinstance(n,A.IdentifierType):
            k=" ".join(n.names); return {"char":"s8","unsigned char":"u8","signed char":"s8","int":"s16","unsigned int":"u16","unsigned short":"u16","short":"s16","void":"void","unsigned":"u16","long unsigned int":"u16"}.get(k,k)
        if isinstance(n,A.PtrDecl): return ("p",s.ty(n.type))
        if isinstance(n,A.ArrayDecl): return ("a",s.const(n.dim) if n.dim else None,s.ty(n.type))
        if isinstance(n,A.Typename): return s.ty(n.type)
        raise Bad(n)
    def size(s,t):
        if t[0]=="a": return t[1]*s.size(t[2])
        if t[0]=="p": return s.W
        return 1 if s.W==1 else INT[t]
    def func(s,d):
        f=s.fn.setdefault(d.name,{"def":False,"used":False,"par":[]}); f["ret"]=s.ty(d.type.type); p=d.type.args.params if d.type.args else []
        f["par"]=[(f"{d.name}.{i}",s.ty(q.type)) for i,q in enumerate(p) if not(isinstance(q,A.Typename) and s.ty(q)=="void")]; f["names"]=[getattr(q,"name",None) for q in p]
        for n,t in f["par"]:
            if n not in s.sym: s.sym[n]=t; s.bss.append((n,s.size(t)))
    # ---- data
    def decl(s,d,name):
        t=s.ty(d.type)
        if t[0]=="a" and t[1] is None: t=("a",len(d.init.exprs) if isinstance(d.init,A.InitList) else len(s.chars(d.init.value)),t[2])
        s.sym[name]=t
        if "extern" in d.storage or name in s.made: return t
        s.made.add(name)
        if d.init is None: s.bss.append((name,s.size(t)))
        elif t[0]=="a" or name.count(".")==0 or "static" in d.storage: s.data.append((name,s.init(t,d.init)))
        else: s.bss.append((name,s.size(t)))
        return t
    def chars(s,v): return [ord(c) for c in v[1:-1].encode().decode("unicode_escape")]+[0]
    def init(s,t,i):        # list of (kind, value)
        if t[0]=="a":
            if isinstance(i,A.Constant): v=s.chars(i.value); v+=[0]*(t[1]-len(v)); return [("b",x) for x in v[:t[1]]]
            o=[]
            for e in i.exprs: o+=s.init(t[2],e)
            z=("b" if s.size(t[2] if t[2][0]!="a" else "u8")==1 else "w",0); n=1
            u=t[2]
            while u[0]=="a": n*=u[1]; u=u[2]
            return o+[("b" if INT.get(u)==1 else "w",0)]*((t[1]-len(i.exprs))*n)
        v=s.const(i); return [("b" if INT.get(t)==1 else "w",v)]
    # ---- constants
    def const(s,e):
        if isinstance(e,A.Constant):
            if e.type=="string": return None
            return ord(e.value[1:-1].encode().decode("unicode_escape")) if e.type=="char" else int(e.value.rstrip("uUlL"),0)
        if isinstance(e,A.UnaryOp):
            if e.op=="sizeof": return s.size(s.ty(e.expr) if isinstance(e.expr,A.Typename) else s.typeof(e.expr))
            v=s.const(e.expr) if e.op in "-~!+" else None
            return None if v is None else {"-":-v,"~":~v,"!":int(not v),"+":v}[e.op]
        if isinstance(e,A.Cast):
            v=s.const(e.expr); t=s.ty(e.to_type)
            if v is None or t not in INT: return None
            n=8*INT[t]; v&=(1<<n)-1; return v-(1<<n) if t[0]=="s" and v>>(n-1) else v
        if isinstance(e,A.BinaryOp):
            a,b=s.const(e.left),s.const(e.right)
            if a is None or b is None: return None
            q=lambda: abs(a)//abs(b)*(1 if (a<0)==(b<0) else -1)
            return {"+":lambda:a+b,"-":lambda:a-b,"*":lambda:a*b,"/":q,"%":lambda:a-q()*b,"<<":lambda:a<<b,">>":lambda:a>>b,"&":lambda:a&b,"|":lambda:a|b,"^":lambda:a^b,"<":lambda:int(a<b),">":lambda:int(a>b),"<=":lambda:int(a<=b),">=":lambda:int(a>=b),"==":lambda:int(a==b),"!=":lambda:int(a!=b),"&&":lambda:int(bool(a and b)),"||":lambda:int(bool(a or b))}[e.op]()
        if isinstance(e,A.TernaryOp):
            c=s.const(e.cond); return None if c is None else s.const(e.iftrue if c else e.iffalse)
        return None
    # ---- names
    def look(s,n):
        for c in reversed(s.scope):
            if n in c: return c[n]
        assert n in s.sym or n in s.fn,n; return n
    def typeof(s,e): 
        c=s.code; s.code=[]; k=s.lab
        try: 
            lv=s.lval(e) if isinstance(e,(A.ID,A.ArrayRef)) or isinstance(e,A.UnaryOp) and e.op=="*" else None
            return lv[-1] if lv else s.ex(e)
        finally: s.code=c; s.lab=k
    def em(s,*a): s.code.append(a)
    def new(s): s.lab+=1; return f"L{s.lab}"
    # ---- places: ("v",name,offset,type) or ("m",type) with the address in the accumulator
    def lval(s,e):
        if isinstance(e,A.ID): n=s.look(e.name); return ("v",n,0,s.sym[n])
        if isinstance(e,A.UnaryOp) and e.op=="*": t=s.ex(e.expr); assert t[0]=="p",t; return ("m",t[1])
        if isinstance(e,A.ArrayRef):
            c=s.const(e.subscript); bt=None
            if isinstance(e.name,(A.ID,A.ArrayRef)):
                b=s.lval(e.name) 
                if b[0]=="v" and b[3][0]=="a":
                    t=b[3][2]; z=s.size(t)
                    if c is not None: return ("v",b[1],b[2]+c*z,t)
                    s.ex(e.subscript); s.scale(z); s.em("add","a",(b[1],b[2])); return ("m",t)
                if b[0]=="v": t=b[3][1]; s.ex(e.subscript); s.scale(s.size(t)); s.em("add","w",(b[1],b[2])); return ("m",t)
                t=b[1][2]; s.em("push"); s.ex(e.subscript); s.scale(s.size(t)); s.em("add","s"); return ("m",t)
            t=s.ex(e.name); s.em("push"); s.ex(e.subscript); s.scale(s.size(t[1])); s.em("add","s"); return ("m",t[1])
        raise Bad(e)
    def scale(s,z):
        if z in(2,4,8,16): s.em("shl","i",z.bit_length()-1)
        elif z>1: s.em("mul","i",z)
    def k(s,t): return "w" if s.W==1 else {"u8":"b","s8":"c"}.get(t,"w")
    def load(s,l):
        t=l[-1]
        if t[0]=="a": 
            if l[0]=="v": s.em("ld","a",(l[1],l[2]))
            return ("p",t[2])
        if l[0]=="v": s.em("ld",s.k(t),(l[1],l[2]))
        else: s.em("ldi",s.k(t))
        return t
    def store(s,l):
        t=l[-1]
        if l[0]=="v": s.em("st",s.k(t) if s.k(t)!="c" else "b",(l[1],l[2]))
        else: s.em("sti",s.k(t) if s.k(t)!="c" else "b")
    def narrow(s,t,f):        # the value in the accumulator as type t, it was type f
        if t=="u8" and f!="u8": s.em("and","i",255)
        if t=="s8" and f!="s8": s.em("sext")
    # ---- expressions: value into the accumulator, gives its type
    def operand(s,e):        # (kind, operand, type) if it is simple
        c=s.const(e)
        if c is not None: return ("i",c&0xFFFF,"u16" if c>32767 else "s16")
        if isinstance(e,(A.ID,A.ArrayRef)) or isinstance(e,A.Cast) and False:
            n=len(s.code); q=s.lab; l=s.lval(e); w=len(s.code)==n; del s.code[n:]; s.lab=q
            if l[0]=="v" and w: return ("a",(l[1],l[2]),("p",l[3][2])) if l[3][0]=="a" else (s.k(l[3]),(l[1],l[2]),l[3])
        return None
    def ex(s,e,want=True):
        c=s.const(e)
        if c is not None: s.em("ld","i",c&0xFFFF); return "u16" if c>32767 else "s16"
        if isinstance(e,A.Constant):
            v=e.value
            if v not in s.str: s.str[v]=f"str.{len(s.str)}"; s.data.append((s.str[v],[("b",x) for x in s.chars(v)])); s.sym[s.str[v]]=("a",len(s.chars(v)),"s8")
            s.em("ld","a",(s.str[v],0)); return ("p","s8")
        if isinstance(e,(A.ID,A.ArrayRef)): return s.load(s.lval(e))
        if isinstance(e,A.Cast): t=s.ty(e.to_type); f=s.ex(e.expr); s.narrow(t,f); return t
        if isinstance(e,A.ExprList):
            for x in e.exprs[:-1]: s.ex(x,False)
            return s.ex(e.exprs[-1],want)
        if isinstance(e,A.TernaryOp):
            a,b,z=s.new(),s.new(),s.new(); s.cond(e.cond,a,b,a); s.em("label",a); t=s.ex(e.iftrue); s.em("jmp",z); s.em("label",b); u=s.ex(e.iffalse); s.em("label",z); return t if t[0]=="p" else "u16" if "u16" in (t,u) else "s16"
        if isinstance(e,A.Assignment): return s.assign(e,want)
        if isinstance(e,A.FuncCall): return s.call(e)
        if isinstance(e,A.UnaryOp):
            o=e.op
            if o=="*": return s.load(s.lval(e))
            if o=="&": l=s.lval(e.expr); l[0]=="v" and s.em("ld","a",(l[1],l[2])); return ("p",l[-1])
            if o in("++","--","p++","p--"):
                n=len(s.code); l=s.lval(e.expr)
                if l[0]!="v": del s.code[n:]; assert o[0]!="p" or not want; return s.assign(A.Assignment("+=" if "+" in o else "-=",e.expr,A.Constant("int","1")),want)
                t=l[-1]; z=s.size(t[1]) if t[0]=="p" else 1; z=-z if "-" in o else z
                w8=getattr(s,"wrap",False) and t in("u8","s8")        # a computer that counts in words has to cut bytes itself
                if w8 and (o[0]!="p" or not want): return s.assign(A.Assignment("+=" if z>0 else "-=",e.expr,A.Constant("int","1")),want)
                if w8: s.load(l); s.em("inc8",t,(l[1],l[2]),z); return t
                if o[0]=="p":
                    if want: s.load(l)
                    s.em("inc",s.k(t),(l[1],l[2]),z)
                else:
                    s.em("inc",s.k(t),(l[1],l[2]),z)
                    if want: s.load(l)
                return t
            if o=="!": return s.truth(e)
            t=s.ex(e.expr)
            if o=="-": s.em("neg"); return "u16" if t=="u16" else "s16"
            if o=="~": s.em("xor","i",0xFFFF); return "u16" if t=="u16" else "s16"
            if o=="+": return t
        if isinstance(e,A.BinaryOp):
            if e.op in("&&","||"): return s.truth(e)
            return s.bin(e.op,e.left,e.right)
        raise Bad(e)
    def truth(s,e): a,b,z=s.new(),s.new(),s.new(); s.cond(e,a,b,a); s.em("label",a); s.em("ld","i",1); s.em("jmp",z); s.em("label",b); s.em("ld","i",0); s.em("label",z); return "s16"
    OPS={"+":"add","-":"sub","*":"mul","&":"and","|":"or","^":"xor","<<":"shl","==":"eq","!=":"ne"}
    def bin(s,o,l,r):
        if o in "+*&|^" and s.operand(l) and not s.operand(r): l,r=r,l
        if o in("<",">","<=",">=") and s.operand(l) and not s.operand(r): l,r=r,l; o={"<":">",">":"<","<=":">=",">=":"<="}[o]
        t=s.ex(l); q=s.operand(r); return s.binr(o,t,r,q)
    def binr(s,o,t,r,q):        # left side is in the accumulator, type t
        if q: kd,op,u=q; 
        else: s.em("push"); u=s.ex(r); kd,op="s",None
        if t[0]=="p" or u[0]=="p":
            if o in "+-" and u[0]!="p":
                z=s.size(t[1])
                if z>1:
                    if kd=="i": op*=z
                    elif kd=="s": s.scale(z)
                    else: s.em("push"); s.em("ld",kd,op); s.scale(z); kd,op="s",None
                s.em("add" if o=="+" else "sub",kd,op); return t
            un=True
        else: un="u16" in (t,u)
        res="u16" if un else "s16"
        if o in s.OPS: s.em(s.OPS[o],kd,op); return "s16" if o in("==","!=") else (t if t=="u16" else "s16") if o=="<<" else res
        if o==">>": s.em("shru" if t=="u16" else "shrs",kd,op); return "u16" if t=="u16" else "s16"
        if o in "/%": s.em(("div" if o=="/" else "mod")+("u" if un else "s"),kd,op); return res
        s.em({"<":"lt","<=":"le",">":"gt",">=":"ge"}[o]+("u" if un else "s"),kd,op); return "s16"
    def assign(s,e,want):
        if e.op=="=":
            n=len(s.code); l=s.lval(e.lvalue)
            if l[0]=="v" and len(s.code)==n: t=s.ex(e.rvalue); s.W==1 and s.narrow(l[3],t); s.store(l); want and s.W==2 and s.narrow(l[3],t); return l[3]
            s.em("push"); t=s.ex(e.rvalue); s.W==1 and s.narrow(l[1],t); s.store(l); want and s.W==2 and s.narrow(l[1],t); return l[1]
        o=e.op[:-1]; n=len(s.code); l=s.lval(e.lvalue)
        if l[0]=="v" and len(s.code)==n:
            q=s.operand(e.rvalue)
            if not q and o in "+&|^" and l[3][0]!="p": t=s.ex(e.rvalue); u=s.binr(o,t,e.lvalue,s.operand(e.lvalue))
            else: s.load(l); u=s.binr(o,l[3],e.rvalue,q)
            s.W==1 and s.narrow(l[3],u); s.store(l); want and s.W==2 and s.narrow(l[3],u); return l[3]
        s.em("push"); s.em("ldt",s.k(l[1])); u=s.binr(o,l[1],e.rvalue,s.operand(e.rvalue)); s.W==1 and s.narrow(l[1],u); s.store(l); want and s.W==2 and s.narrow(l[1],u); return l[1]
    def call(s,e):
        f=s.fn[e.name.name]; f["used"]=True; a=e.args.exprs if e.args else []; assert len(a)==len(f["par"]),e.name.name
        for x,(n,t) in zip(a,f["par"]): u=s.ex(x); s.W==1 and s.narrow(t,u); s.em("st","w" if s.k(t)=="w" else "b",(n,0))
        s.em("call",e.name.name); return f["ret"]
    # jumps to yes or no, nxt = the one that comes directly after
    def cond(s,e,yes,no,nxt):
        c=s.const(e)
        if c is not None:
            w=yes if c else no
            if w!=nxt: s.em("jmp",w)
            return
        if isinstance(e,A.UnaryOp) and e.op=="!": return s.cond(e.expr,no,yes,nxt)
        if isinstance(e,A.BinaryOp) and e.op in("&&","||"):
            m=s.new()
            if e.op=="&&": s.cond(e.left,m,no,m)
            else: s.cond(e.left,yes,m,m)
            s.em("label",m); return s.cond(e.right,yes,no,nxt)
        s.ex(e)
        if nxt==yes: s.em("jz",no)
        elif nxt==no: s.em("jnz",yes)
        else: s.em("jz",no); s.em("jmp",yes)
    # ---- statements
    def body(s,f):
        n=f.decl.name; s.cur=n; s.fn[n]["def"]=True; s.scope=[{q:p for q,(p,_) in zip(s.fn[n]["names"],s.fn[n]["par"])}]; s.em("func",n); s.st(f.body); s.em("ret")
    def st(s,x):
        if x is None or isinstance(x,A.EmptyStatement): return
        if isinstance(x,A.Compound):
            s.scope.append({})
            for y in x.block_items or []: s.st(y)
            s.scope.pop(); return
        if isinstance(x,A.DeclList): 
            for y in x.decls: s.st(y)
            return
        if isinstance(x,A.Decl):
            k=f"{s.cur}..{x.name}"; i=0
            while k+str(i) in s.sym: i+=1
            k+=str(i); t=s.decl(x,k); s.scope[-1][x.name]=k
            if x.init is not None and "static" not in x.storage and t[0]!="a": s.ex(A.Assignment("=",A.ID(x.name),x.init),False)
            return
        if isinstance(x,A.If):
            a,b,z=s.new(),s.new(),s.new(); s.cond(x.cond,a,b,a); s.em("label",a); s.st(x.iftrue)
            if x.iffalse: s.em("jmp",z)
            s.em("label",b); s.st(x.iffalse); s.em("label",z); return
        if isinstance(x,A.While): t,b,z=s.new(),s.new(),s.new(); s.em("label",t); s.cond(x.cond,b,z,b); s.em("label",b); s.loops.append((z,t)); s.st(x.stmt); s.loops.pop(); s.em("jmp",t); s.em("label",z); return
        if isinstance(x,A.DoWhile): t,c,z=s.new(),s.new(),s.new(); s.em("label",t); s.loops.append((z,c)); s.st(x.stmt); s.loops.pop(); s.em("label",c); s.cond(x.cond,t,z,z); s.em("label",z); return
        if isinstance(x,A.For):
            s.scope.append({}); s.st(x.init); t,b,c,z,q=[s.new() for _ in range(5)]; s.em("jmp",q) if x.cond is not None else None; s.em("label",b); s.loops.append((z,c)); s.st(x.stmt); s.loops.pop(); s.em("label",c)
            if x.next is not None: s.ex(x.next,False)
            s.em("label",q)
            if x.cond is not None: s.cond(x.cond,b,z,z)
            else: s.em("jmp",b)
            s.em("label",z); s.scope.pop(); return
        if isinstance(x,A.Return):
            if x.expr is not None: t=s.ex(x.expr); s.narrow(s.fn[s.cur]["ret"],t)
            s.em("ret"); return
        if isinstance(x,A.Break): s.em("jmp",s.loops[-1][0]); return
        if isinstance(x,A.Continue): s.em("jmp",s.loops[-1][1]); return
        s.ex(x,False)
def compile(files,defs=(),wordsize=2,inc=(),wrap=False):
    inc=list(inc)+[__import__("os").path.dirname(__import__("os").path.abspath(__file__))+"/inc"]
    src="".join(subprocess.run(["gcc","-E","-P","-xc","-nostdinc",*["-I"+i for i in inc],*["-D"+d for d in defs],f],stdout=-1,text=True,check=True).stdout+"\n" for f in files)
    return Compiler(src,wordsize,wrap)
def dead(c,more=()):        # functions that nobody calls go away
    f={}; k=None
    for x in c.code:
        if x[0]=="func": k=x[1]; f[k]=[]
        f[k].append(x)
    seen=set(); w=["main_",*more]
    while w:
        n=w.pop()
        if n in seen or n not in f: continue
        seen.add(n); w+=[x[1] for x in f[n] if x[0]=="call"]
    c.code=[x for n in f if n in seen for x in f[n]]; c.native=sorted({x[1] for x in c.code if x[0]=="call" and x[1] not in f}); return c
if __name__=="__main__":
    c=dead(compile(sys.argv[1:])); 
    for x in c.code: print(*x)
    print("native",c.native,"data",sum(len(d) for _,d in c.data),"bss",sum(n for _,n in c.bss))
