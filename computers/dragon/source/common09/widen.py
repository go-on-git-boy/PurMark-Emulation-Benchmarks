# widen.py IN.i OUT.c : CMOC calculates bytes with bytes as bytes and compares mixed signs without a sign, C does not.
# This writes the program again with a cast wherever that would change a result. Needs pycparser
import sys
from pycparser import c_parser,c_ast as A,c_generator
src="\n".join(l for l in open(sys.argv[1]).read().splitlines() if not l.startswith("#"))
T=c_parser.CParser().parse(src);  B={"u8":"u8","s8":"s8","u16":"u16","s16":"s16","pos":"u8","high":"u8","void":"void","u32":"u16","s32":"s16","char":"s8","unsigned char":"u8","signed char":"s8","int":"s16","unsigned int":"u16","unsigned":"u16"}
S=[{}]
def ty(n):
    if isinstance(n,(A.Decl,A.Typename)): return ty(n.type)
    if isinstance(n,A.TypeDecl): return B[" ".join(n.type.names)] if isinstance(n.type,A.IdentifierType) else "s16"
    if isinstance(n,A.PtrDecl) or isinstance(n,A.ArrayDecl): return ("p",ty(n.type))
    if isinstance(n,A.FuncDecl): return ("f",ty(n.type),[ty(p) for p in (n.args.params if n.args else []) if not isinstance(p,A.EllipsisParam) and ty(p)!="void"])
    raise Exception(n)
by=lambda t:t in("u8","s8")
wrap=lambda e:A.Cast(A.Typename(None,[],None,A.TypeDecl(None,[],None,A.IdentifierType(["int"]))),e)
def W(e,t): return (wrap(e),"s16") if by(t) else (e,t)
def look(n):
    for s in reversed(S):
        if n in s: return s[n]
    raise Exception("name "+n)
ENUM={}
def isc(e): return isinstance(e,A.Constant) and e.type!="string" or (isinstance(e,A.ID) and e.name in ENUM) or (isinstance(e,A.UnaryOp) and e.op=="-" and isinstance(e.expr,A.Constant)) or (isinstance(e,A.BinaryOp) and isc(e.left) and isc(e.right))
def val(e): return ENUM[e.name] if isinstance(e,A.ID) else ord(eval(e.value)) if isinstance(e,A.Constant) and e.type=="char" else int(e.value.rstrip("uUlL"),0) if isinstance(e,A.Constant) else -val(e.expr) if isinstance(e,A.UnaryOp) else eval(f"{val(e.left)} {e.op.replace('/','//')} {val(e.right)}")
def X(e,narrow=False):
    "gives the expression and its type as CMOC sees it"
    if e is None: return None,"void"
    if isc(e): v=int(val(e)); return A.Constant("int",str(v)),("k",v)
    if isinstance(e,A.Constant): return e,("p","s8")
    if isinstance(e,A.ID): return e,look(e.name)
    if isinstance(e,A.ArrayRef): b,t=X(e.name); i,u=X(e.subscript); i,u=W(i,u); return A.ArrayRef(b,i),t[1]
    if isinstance(e,A.Cast):
        t=ty(e.to_type); x,u=X(e.expr,by(t)); 
        if t in("s16","u16") and by(u): x=wrap(x)
        return A.Cast(e.to_type,x),t
    if isinstance(e,A.FuncCall):
        f=look(e.name.name); a=[]
        for x,t in zip(e.args.exprs if e.args else [],f[2]):
            y,u=X(x,by(t))
            if not by(t) and by(u): y=wrap(y)
            a.append(y)
        return A.FuncCall(e.name,A.ExprList(a) if a else None),f[1]
    if isinstance(e,A.UnaryOp):
        if e.op in("-","~"): x,t=X(e.expr,narrow); 
        else: x,t=X(e.expr)
        if e.op in("-","~") and not narrow: x,t=W(x,t)
        if e.op=="!": return A.UnaryOp("!",x),"b"
        if e.op=="*": return A.UnaryOp("*",x),t[1]
        if e.op=="&": return A.UnaryOp("&",x),("p",t)
        return A.UnaryOp(e.op,x),t
    if isinstance(e,A.TernaryOp):
        c,_=X(e.cond); a,t=X(e.iftrue,narrow); b,u=X(e.iffalse,narrow)
        if t!=u and not narrow and isinstance(t,(str,tuple)) and t[0]!="p": a,t=W(a,t); b,u=W(b,u)
        if t[0]=="k": t="s16" if u[0]=="k" else u
        return A.TernaryOp(c,a,b),t
    if isinstance(e,A.Assignment):
        l,t=X(e.lvalue); r,u=X(e.rvalue,by(t))
        if not by(t) and by(u): r=wrap(r)
        return A.Assignment(e.op,l,r),t
    if isinstance(e,A.ExprList): q=[X(x) for x in e.exprs]; return A.ExprList([a for a,_ in q]),q[-1][1]
    if isinstance(e,A.BinaryOp):
        o=e.op
        if o in("&&","||"): return A.BinaryOp(o,X(e.left)[0],X(e.right)[0]),"b"
        cmp=o in("<",">","<=",">=","==","!="); nn=narrow and o in("+","-","*","<<","&","|","^")
        a,t=X(e.left,nn); b,u=X(e.right,nn and o!="<<")
        if t=="b": t="u8"
        if u=="b": u="u8"
        if t[0]=="p" or u[0]=="p":
            b,u=W(b,u) if by(u) else (b,u); return A.BinaryOp(o,a,b),(t if t[0]=="p" else u) if not cmp else "b"
        fit=lambda t,u: t=="u8" and (u=="u8" or (u[0]=="k" and 0<=u[1]<256))
        if cmp:
            if not (fit(t,u) or fit(u,t)): a,t=W(a,t); b,u=W(b,u)
            return A.BinaryOp(o,a,b),"b"
        if o==">>" and by(t): return A.BinaryOp(o,a,b),t
        if o in("&","|","^") and (fit(t,u) or fit(u,t)): return A.BinaryOp(o,a,b),"u8"
        if o=="&" and ((t=="u8" ) or (u=="u8")) and False: pass
        if nn: return A.BinaryOp(o,a,b),t if t[0]!="k" else u
        a,t=W(a,t); 
        if o not in("<<",">>"): b,u=W(b,u)
        r="u16" if "u16" in(t,u if o not in("<<",">>") else t) else "s16"
        return A.BinaryOp(o,a,b),r
    raise Exception(e)
def E(e): return X(e)[0]
def D(d):
    t=ty(d); S[-1][d.name]=t
    if d.init is not None and not isinstance(d.init,A.InitList) and not (isinstance(d.init,A.Constant) and d.init.type=="string"):
        r,u=X(d.init,by(t)); d.init=wrap(r) if not by(t) and by(u) else r
    return d
def ST(s):
    "a list of statements"
    if s is None: return []
    if isinstance(s,A.Compound): S.append({}); r=[y for x in (s.block_items or []) for y in ST(x)]; S.pop(); return [A.Compound(r)]
    if isinstance(s,A.Decl): return [D(s)]
    if isinstance(s,A.If): return [A.If(E(s.cond),one(s.iftrue),one(s.iffalse) if s.iffalse else None)]
    if isinstance(s,A.While): return [A.While(E(s.cond),one(s.stmt))]
    if isinstance(s,A.DoWhile): b=one(s.stmt); return [A.DoWhile(E(s.cond),b)]
    if isinstance(s,A.For): return [A.For(E(s.init) if s.init else None,E(s.cond) if s.cond else None,E(s.next) if s.next else None,one(s.stmt))]
    if isinstance(s,A.Return):
        t=S[1]["return"]; r,u=X(s.expr,by(t)) if s.expr else (None,"")
        if r is not None: r=A.Cast(A.Typename(None,[],None,A.TypeDecl(None,[],None,A.IdentifierType([t]))),r) if t in("u8","s8","u16","s16") else r
        return [A.Return(r)]
    if isinstance(s,A.ExprList): return [y for x in s.exprs for y in ST(x)]
    if isinstance(s,(A.Continue,A.Break,A.EmptyStatement)): return [s]
    return [E(s)]
def one(s):
    if isinstance(s,A.Compound): return ST(s)[0]
    q=ST(s); return A.Compound(q)
for n in T.ext:
    if isinstance(n,A.Decl) and isinstance(n.type,A.Enum):
        v=0
        for x in n.type.values.enumerators: v=int(val(x.value)) if x.value else v; ENUM[x.name]=v; v+=1
        continue
    if isinstance(n,A.Decl): D(n)
    elif isinstance(n,A.FuncDef):
        S[0][n.decl.name]=ty(n.decl); S.append({"return":ty(n.decl)[1]}); a=n.decl.type.args
        for p in (a.params if a else []):
            if ty(p)!="void": S[-1][p.name]=ty(p)
        n.body=ST(n.body)[0]; S.pop()
open(sys.argv[2],"w").write(c_generator.CGenerator().visit(T))
