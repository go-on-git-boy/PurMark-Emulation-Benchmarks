# cgen.py: turns the logic (the small language of mini.py) into C, for consoles that have a C compiler. Everything is a byte without a sign
import ast
from mini import OPS
class C:
    def __init__(s): s.const={}; s.tab={}; s.arr={}; s.glob=[]; s.fun={}; s.out=[]; s.n=0
    def e(s,x):
        if isinstance(x,ast.Constant): return str(int(x.value)&255)
        if isinstance(x,ast.Name): return x.id
        if isinstance(x,ast.UnaryOp):
            v=s.e(x.operand)
            return f"(!{v})" if isinstance(x.op,ast.Not) else f"(u8)({'-' if isinstance(x.op,ast.USub) else '~'}{v})"
        if isinstance(x,ast.BinOp):
            if isinstance(x.op,ast.FloorDiv): return f"(u8)({s.e(x.left)}/{s.e(x.right)})" if not isinstance(x.left,ast.Constant) else f"(u8)({x.left.value}/{s.e(x.right)})"
            o={**OPS,ast.LShift:"<<",ast.RShift:">>"}[type(x.op)]; t=f"({s.e(x.left)}{o}{s.e(x.right)})"
            return t if o in("&","|","^",">>") else "(u8)"+t
        if isinstance(x,ast.Subscript): return f"{x.value.id}[{s.e(x.slice)}]"
        if isinstance(x,ast.IfExp): return f"({s.e(x.test)}?{s.e(x.body)}:{s.e(x.orelse)})"
        if isinstance(x,ast.BoolOp): return "("+("&&" if isinstance(x.op,ast.And) else "||").join(s.e(v) for v in x.values)+")"
        if isinstance(x,ast.Compare):
            o={ast.Eq:"==",ast.NotEq:"!=",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">="}[type(x.ops[0])]; return f"({s.e(x.left)}{o}{s.e(x.comparators[0])})"
        if isinstance(x,ast.Call):
            n=x.func.id
            if n=="asm": return x.args[0].value
            return f"{n}({','.join(s.e(a) for a in x.args)})"
        raise Exception(ast.unparse(x))
    def seen(s,t):
        if isinstance(t,ast.Name) and t.id not in s.args and t.id not in s.glob and t.id not in s.const: s.glob.append(t.id)
    def block(s,b,k): return "".join(s.st(x,k) for x in b)
    def st(s,x,k):
        i="    "*k
        if isinstance(x,ast.Assign): s.seen(x.targets[0]); return f"{i}{s.e(x.targets[0])}={s.e(x.value)};\n"
        if isinstance(x,ast.AugAssign): s.seen(x.target); return s.st(ast.Assign([x.target],ast.BinOp(x.target,x.op,x.value)),k)
        if isinstance(x,ast.Expr): return f"{i}{s.e(x.value)};\n" if isinstance(x.value,ast.Call) else ""
        if isinstance(x,ast.If): return f"{i}if({s.e(x.test)}){{\n{s.block(x.body,k+1)}{i}}}\n"+(f"{i}else{{\n{s.block(x.orelse,k+1)}{i}}}\n" if x.orelse else "")
        if isinstance(x,ast.While): return f"{i}while({s.e(x.test)}){{\n{s.block(x.body,k+1)}{i}}}\n"
        if isinstance(x,ast.For):
            s.seen(x.target); v=x.target.id; r=[s.e(a) for a in x.iter.args]
            if x.iter.func.id=="down": h=f"{v}=(u8)({r[0]}-1);;{v}--"; tail=f"if(!{v}){{{v}=255;break;}}"
            else:
                a,b=("0",r[0]) if len(r)==1 else r[:2]; h=f"{v}={a};{v}<{b};{v}=(u8)({v}+{r[2] if len(r)>2 else 1})"; tail=""
            s.n+=1; g=f"next{s.n}"; body=s.block(x.body,k+1)
            if tail and "continue;" in body: raise Exception("continue in down")
            return f"{i}for({h}){{\n{body}{i}    {tail}\n{i}}}\n" if tail else f"{i}for({h}){{\n{body}{i}}}\n"
        if isinstance(x,ast.Break): return i+"break;\n"
        if isinstance(x,ast.Continue): return i+"continue;\n"
        if isinstance(x,ast.Return): return f"{i}return {s.e(x.value) if x.value else 0};\n"
        if isinstance(x,ast.Pass): return ""
        raise Exception(ast.unparse(x))
    def code(s,text):
        m=ast.parse(text); s.fun={f.name:[a.arg for a in f.args.args] for f in m.body}; o=[]
        for f in m.body: s.args=set(s.fun[f.name]); b=s.block(f.body,1); o.append(f"u8 {f.name}({', '.join('u8 '+a for a in s.fun[f.name]) or 'void'}){{\n{b}{'' if isinstance(f.body[-1],ast.Return) else '    return 0;'+chr(10)}}}\n")
        s.out=o
    def text(s):
        t="".join(f"#define {k} {int(v)&255}\n" for k,v in s.const.items())
        t+="".join(f"const u8 {k}[{len(v)}]={{{','.join(str(int(x)&255) for x in v)}}};\n" for k,v in s.tab.items())
        t+="u8 "+",".join([f"{k}[{n}]" for k,n in s.arr.items()]+[g for g in s.glob])+";\n"
        t+="".join(f"u8 {k}({', '.join('u8' for _ in a) or 'void'});\n" for k,a in s.fun.items())
        return t+"\n".join(s.out)
