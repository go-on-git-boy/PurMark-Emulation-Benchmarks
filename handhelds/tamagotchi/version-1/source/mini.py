# mini.py: a small compiler for the logic of the games. The source has the look of Python: bytes without a sign, arrays, tables, functions.
# x=..., x+=..., a[i]=..., if/elif/else, while, for i in range(a,b), for i in down(n), break, continue, return, calls, neg(x): is bit 7 set, asm("...")
import ast
OPS={ast.Add:"+",ast.Sub:"-",ast.BitAnd:"&",ast.BitOr:"|",ast.BitXor:"^"}
ALL={**OPS,ast.Mult:'*',ast.FloorDiv:'//',ast.Div:'//',ast.Mod:'%',ast.LShift:'<<',ast.RShift:'>>'}
class Mini:
    def __init__(s,cpu): s.c=cpu; s.out=[]; s.vars=[]; s.arr={}; s.tab={}; s.funcs={}; s.n=0; s.const={}; s.live=0; s.maxt=0; s.loops=[]; s.names=set()
    # ---- what there is
    def var(s,*names):
        for n in names:
            if n not in s.names: s.names.add(n); s.vars.append((n,1))
    def array(s,**k):
        for n,l in k.items(): s.names.add(n); s.arr[n]=l; s.vars.append((n,l))
    def alias(s,**k): # the same memory under another name
        for n,(o,l) in k.items(): s.names.add(n); s.ali=getattr(s,'ali',[])+[f"{n} = {o}"]; s.arr.update({n:l} if l else {})
    def table(s,n,v): s.tab[n]=[int(x)&255 for x in v]
    def consts(s,**k): s.const.update(k)
    def e(s,t): s.out.append(t)
    def lab(s): s.n+=1; return f"L{s.n}"
    def code(s,src):
        m=ast.parse(src)
        for f in m.body:
            if isinstance(f,ast.FunctionDef): s.funcs[f.name]=[a.arg for a in f.args.args]; s.var(*[f"{f.name}_{a.arg}" for a in f.args.args])
            elif isinstance(f,ast.Assign) and isinstance(f.value,ast.Constant): s.const[f.targets[0].id]=f.value.value
        for f in m.body:
            if isinstance(f,ast.FunctionDef):
                s.f=f.name; s.args={a.arg:f"{f.name}_{a.arg}" for a in f.args.args}; s.c.func(s,f.name); [s.c.st(s,f"{f.name}_{a.arg}") for a in f.args.args[-1:]]; s.block(f.body)
                if not isinstance(f.body[-1],ast.Return): s.c.ret(s)
    # ---- values that need no work
    def simple(s,x):
        v=s.val(x)
        if v is not None: return ("#",v&255)
        if isinstance(x,ast.Name): n=s.args.get(x.id,x.id); assert n not in s.arr and n not in s.tab,(s.f,n); s.var(n); return ("v",n)
        if isinstance(x,ast.Subscript) and x.value.id in s.arr:
            v=s.val(x.slice)
            if v is not None: return ("v",f"{x.value.id}+{v}")
    def val(s,x):
        if isinstance(x,ast.Constant): return int(x.value)
        if isinstance(x,ast.Name): return s.const.get(x.id) if x.id not in s.args else None
        if isinstance(x,ast.UnaryOp):
            v=s.val(x.operand); return None if v is None else {ast.USub:lambda:-v,ast.Invert:lambda:~v,ast.Not:lambda:int(not v)}[type(x.op)]()
        if isinstance(x,ast.BinOp):
            a,b=s.val(x.left),s.val(x.right)
            if a is None or b is None: return None
            return int(eval(f"a {ALL[type(x.op)]} b"))
    def temp(s): s.live+=1; s.maxt=max(s.maxt,s.live); n=f"tmp{s.live}"; s.var(n); return n
    def free(s): s.live-=1
    # ---- a value into the accumulator
    def ex(s,x):
        q=s.simple(x)
        if q: s.c.ld(s,q); return
        if isinstance(x,ast.BinOp):
            if type(x.op) in (ast.LShift,ast.RShift):
                s.ex(x.left); k=s.val(x.right); assert k is not None
                for _ in range(1): s.c.shift(s,k if isinstance(x.op,ast.LShift) else -k)
                return
            op=OPS[type(x.op)]; r=s.simple(x.right); l=s.simple(x.left)
            if r: s.ex(x.left); s.c.op(s,op,r); return
            if l and op!="-": s.ex(x.right); s.c.op(s,op,l); return
            s.ex(x.right); t=s.temp(); s.c.st(s,t); s.ex(x.left); s.c.op(s,op,("v",t)); s.free(); return
        if isinstance(x,ast.UnaryOp):
            if isinstance(x.op,ast.Invert): s.ex(x.operand); s.c.op(s,"^",("#",255)); return
            if isinstance(x.op,ast.USub): s.ex(x.operand); s.c.neg(s); return
        if isinstance(x,ast.Subscript):
            n=x.value.id
            q=s.simple(x.slice)
            if q and hasattr(s.c,"ldi"): s.c.ldi(s,n,q); return
            if n in s.tab: s.ex(x.slice); s.c.ldt(s,n)
            else: s.ex(x.slice); s.c.lda(s,n)
            return
        if isinstance(x,ast.Call): s.call(x); return
        if isinstance(x,ast.IfExp):
            a,b=s.lab(),s.lab(); s.cond(x.test,a,False); s.ex(x.body); s.c.jmp(s,b); s.c.label(s,a); s.ex(x.orelse); s.c.label(s,b); return
        if isinstance(x,(ast.Compare,ast.BoolOp)): s.ex(ast.IfExp(x,ast.Constant(1),ast.Constant(0))); return
        raise Exception(f"{s.f}: cannot do {ast.unparse(x)}")
    def call(s,x):
        n=x.func.id
        if n=="asm": 
            for l in x.args[0].value.split("\n"): s.e(l if l.strip().endswith(":") else "\t"+l.strip())
            return
        if n=="asr": s.ex(x.args[0]); s.c.asr(s,s.val(x.args[1]) if len(x.args)>1 else 1); return
        if n=="add2": s.c.add2(s,*[s.args.get(a.id,a.id) if isinstance(a,ast.Name) else s.simple(a)[1] for a in x.args]); return
        if hasattr(s.c,"do_"+n): getattr(s.c,"do_"+n)(s,x); return
        assert n in s.funcs or n in s.names or n in s.c.extern,(s.f,"no function",n)
        p=s.funcs.get(n) or s.c.extern.get(n,[]); assert len(p)==len(x.args),(s.f,ast.unparse(x))
        # all but the last are worked out first; the last one may be left in the accumulator
        for a,q in zip(x.args[:-1],p): s.ex(a); s.c.st(s,f"{n}_{q}")
        if p: s.ex(x.args[-1])
        if s.live: raise Exception(f"{s.f}: call inside a longer sum: {ast.unparse(x)}")
        s.c.call(s,n)
    # ---- jump to l if the condition is (want)
    def cond(s,x,l,want):
        if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.Not): return s.cond(x.operand,l,not want)
        if isinstance(x,ast.BoolOp):
            isand=isinstance(x.op,ast.And)
            if isand!=want: # and, leave when one is false; or, leave when one is true
                for v in x.values: s.cond(v,l,want)
            else:
                k=s.lab()
                for v in x.values[:-1]: s.cond(v,k,not want)
                s.cond(x.values[-1],l,want); s.c.label(s,k)
            return
        if isinstance(x,ast.Call) and x.func.id=="neg": s.ex(x.args[0]); s.c.brn(s,want,l); return
        if isinstance(x,ast.Compare):
            a,o,b=x.left,type(x.ops[0]),x.comparators[0]
            if o in (ast.Gt,ast.LtE):
                v=s.val(b)
                if v is not None: b=ast.Constant(v+1); o=ast.GtE if o is ast.Gt else ast.Lt
                else: a,b=b,a; o=ast.Lt if o is ast.Gt else ast.GtE
            k={ast.Eq:"eq",ast.NotEq:"ne",ast.Lt:"lt",ast.GtE:"ge"}[o]
            if not want: k={"eq":"ne","ne":"eq","lt":"ge","ge":"lt"}[k]
            q=s.simple(b)
            if q: s.ex(a); s.c.br(s,k,q,l)
            else: s.ex(b); t=s.temp(); s.c.st(s,t); s.ex(a); s.c.br(s,k,("v",t),l); s.free()
            return
        v=s.val(x)
        if v is not None:
            if bool(v)==want: s.c.jmp(s,l)
            return
        s.ex(x); s.c.br(s,"ne" if want else "eq",("#",0),l)
    def store(s,t):
        if isinstance(t,ast.Name): n=s.args.get(t.id,t.id); assert n not in s.const,(s.f,n); s.var(n); s.c.st(s,n); return
        v=s.val(t.slice)
        if v is not None: s.c.st(s,f"{t.value.id}+{v}"); return
        q=s.simple(t.slice)
        if q and hasattr(s.c,"sti"): s.c.sti(s,t.value.id,q); return
        k=s.temp(); s.c.st(s,k); s.ex(t.slice); s.c.sta(s,t.value.id,k); s.free()
    def block(s,b):
        for x in b: s.stmt(x)
    def stmt(s,x):
        if isinstance(x,ast.Assign): s.ex(x.value); s.store(x.targets[0]); return
        if isinstance(x,ast.AugAssign):
            if isinstance(x.target,ast.Name) and isinstance(x.op,(ast.Add,ast.Sub)) and s.val(x.value)==1: n=s.args.get(x.target.id,x.target.id); s.var(n); s.c.inc(s,n,isinstance(x.op,ast.Add)); return
            s.stmt(ast.Assign([x.target],ast.BinOp(x.target,x.op,x.value))); return
        if isinstance(x,ast.Expr):
            if isinstance(x.value,ast.Call): s.call(x.value)
            return
        if isinstance(x,ast.If):
            a=s.lab(); s.cond(x.test,a,False); s.block(x.body)
            if x.orelse: b=s.lab(); s.c.jmp(s,b); s.c.label(s,a); s.block(x.orelse); s.c.label(s,b)
            else: s.c.label(s,a)
            return
        if isinstance(x,ast.While):
            a,b=s.lab(),s.lab(); s.c.label(s,a); s.loops.append((a,b)); s.cond(x.test,b,False); s.block(x.body); s.c.jmp(s,a); s.c.label(s,b); s.loops.pop(); return
        if isinstance(x,ast.For):
            a,b,c=s.lab(),s.lab(),s.lab(); i=ast.Name(x.target.id); r=x.iter.args; s.loops.append((c,b))
            if x.iter.func.id=="down": # n-1 to 0
                s.stmt(ast.Assign([i],r[0])); s.c.label(s,a); s.stmt(ast.AugAssign(i,ast.Sub(),ast.Constant(1))); s.block(x.body); s.c.label(s,c); s.c.ld(s,("v",i.id)); s.c.br(s,"ne",("#",0),a)
            else:
                lo,hi=(ast.Constant(0),r[0]) if len(r)==1 else r[:2]
                s.stmt(ast.Assign([i],lo)); s.c.label(s,a); s.block(x.body); s.c.label(s,c); st=r[2] if len(r)>2 else ast.Constant(1); s.stmt(ast.AugAssign(i,ast.Add(),st)); s.cond(ast.Compare(i,[ast.Lt() if len(r)>2 else ast.NotEq()],[hi]),a,True)
            s.c.label(s,b); s.loops.pop(); return
        if isinstance(x,ast.Break): s.c.jmp(s,s.loops[-1][1]); return
        if isinstance(x,ast.Continue): s.c.jmp(s,s.loops[-1][0]); return
        if isinstance(x,ast.Return):
            if x.value is not None: s.ex(x.value)
            s.c.ret(s); return
        if isinstance(x,ast.Pass): return
        raise Exception(f"{s.f}: cannot do {ast.unparse(x)}")
    def text(s): return "\n".join(s.out)+"\n"
