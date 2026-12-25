# jgen.py W,H,HZ,PACE,NAME OUTDIR [CHECK] [ONLY] : the logic of the small game as Java (Data.java and Logic.java), for phones whose Java is slow: whole numbers only, few commands
import sys,ast,os
src_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'gen.py')).read(); OUT=sys.argv[2]; sys.argv[2]='-'
src_=src_[:src_.index('open(sys.argv[2],"w")')].replace('import cgen','import cgen').replace('m.code(logic(','TREE=ast.parse(logic(').replace("|{'both','sky'}))","|{'both','sky'}))")
exec(src_)
SKIP={'text_','fill_','name_','land_','hexa_','floor__','maze__','road__','page_'}; DROP={'LAND','LH','LL','HILLS','PICS','BIG','FONT','FLOOR','MESH','DARK','FIELD','PALE','WALLA','WALLB','FLOORA','BIT','LEFT','TEXT'}
const={k:int(v)&255 for k,v in C.items()}; BIN={ast.Add:'+',ast.Sub:'-',ast.Mult:'*',ast.LShift:'<<',ast.BitAnd:'&',ast.BitOr:'|',ast.BitXor:'^',ast.RShift:'>>'}
CMP={ast.Eq:'==',ast.NotEq:'!=',ast.Lt:'<',ast.LtE:'<=',ast.Gt:'>',ast.GtE:'>='}; glob=[]; args=set(); num=[0]
def isbool(x): return isinstance(x,(ast.Compare,ast.BoolOp)) or isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.Not) or isinstance(x,ast.Call) and x.func.id=='neg'
def raw(x): # may be larger than a byte
    if isinstance(x,ast.BinOp) and not isinstance(x.op,ast.RShift): return f"({raw(x.left)}{BIN[type(x.op)]}{e(x.right) if isinstance(x.op,ast.LShift) else raw(x.right)})"
    if isinstance(x,ast.UnaryOp) and isinstance(x.op,(ast.USub,ast.Invert)): return f"({'-' if isinstance(x.op,ast.USub) else '~'}{raw(x.operand)})"
    return e(x)
def small(x): # surely a byte as it is
    if isinstance(x,ast.BinOp):
        if isinstance(x.op,ast.RShift): return True
        if isinstance(x.op,ast.BitAnd): return small(x.left) or small(x.right)
        return isinstance(x.op,(ast.BitOr,ast.BitXor)) and small(x.left) and small(x.right)
    return not (isinstance(x,ast.UnaryOp) and isinstance(x.op,(ast.USub,ast.Invert)))
def e(x): # a byte
    if isbool(x): return f"({cond(x)}?1:0)"
    if isinstance(x,ast.Constant): return str(int(x.value)&255)
    if isinstance(x,ast.Name): return str(const[x.id]) if x.id in const else x.id
    if isinstance(x,ast.BinOp) and isinstance(x.op,ast.RShift): return f"({e(x.left)}>>{e(x.right)})"
    if isinstance(x,(ast.BinOp,ast.UnaryOp)): return raw(x) if small(x) else f"({raw(x)}&255)"
    if isinstance(x,ast.Subscript): return f"{x.value.id}[{e(x.slice)}]"
    if isinstance(x,ast.IfExp): return f"({cond(x.test)}?{e(x.body)}:{e(x.orelse)})"
    if isinstance(x,ast.Call):
        if x.func.id=='mulh': return f"({e(x.args[0])}*{e(x.args[1])}>>8)"
        return f"{x.func.id}({','.join(e(a) for a in x.args)})"
    raise Exception(ast.unparse(x))
def cond(x):
    if isinstance(x,ast.BoolOp): return "("+("&&" if isinstance(x.op,ast.And) else "||").join(cond(v) for v in x.values)+")"
    if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.Not): return f"(!{cond(x.operand)})"
    if isinstance(x,ast.Call) and x.func.id=='neg': return f"(({raw(x.args[0])}&128)!=0)"
    if isinstance(x,ast.Compare): return f"({e(x.left)}{CMP[type(x.ops[0])]}{e(x.comparators[0])})"
    if isinstance(x,ast.Constant): return 'true' if x.value else 'false'
    return f"({e(x)}!=0)"
def seen(t):
    if isinstance(t,ast.Name) and t.id not in args and t.id not in glob and t.id not in const: glob.append(t.id)
def st(x):
    if isinstance(x,ast.Assign): seen(x.targets[0]); return f"{e(x.targets[0])}={e(x.value)}; "
    if isinstance(x,ast.AugAssign): return st(ast.Assign([x.target],ast.BinOp(x.target,x.op,x.value)))
    if isinstance(x,ast.Expr):
        if not isinstance(x.value,ast.Call): return ""
        if x.value.func.id=='add2': h,l,a,b=[e(v) for v in x.value.args]; return f"zz=({h}<<8|{l})+({a}<<8|{b}); {h}=zz>>8&255; {l}=zz&255; "
        return e(x.value)+"; "
    if isinstance(x,ast.If): return f"if ({cond(x.test)}) {{ {block(x.body)}}} "+(f"else {{ {block(x.orelse)}}} " if x.orelse else "")
    if isinstance(x,ast.While): return f"while ({cond(x.test)}) {{ {block(x.body)}}} "
    if isinstance(x,ast.For):
        seen(x.target); v=x.target.id; r=[e(a) for a in x.iter.args]
        if x.iter.func.id=='down': return f"{v}={r[0]}-1; for (;;) {{ {block(x.body)}if ({v}==0) {{ {v}=255; break; }} {v}--; }} "
        a,b=('0',r[0]) if len(r)==1 else r[:2]; return f"for ({v}={a};{v}<{b};{v}={v}+{r[2] if len(r)>2 else 1}&255) {{ {block(x.body)}}} "
    if isinstance(x,(ast.Break,ast.Continue)): return ast.unparse(x)+"; "
    if isinstance(x,ast.Return): return f"return {e(x.value)}; "
    if isinstance(x,ast.Pass): return ""
    raise Exception(ast.unparse(x))
def block(b): return "".join(st(x) for x in b)
fun=""
for f in TREE.body:
    if f.name in SKIP: continue
    args=set(a.arg for a in f.args.args); r=any(isinstance(n,ast.Return) for n in ast.walk(f)); b=block(f.body)
    if r and not isinstance(f.body[-1],ast.Return): b+="return 0; "
    fun+=f"\tstatic {'int' if r and f.name!='side_' or f.name=='side_' else 'void'} {f.name}({','.join('int '+a for a in f.args.args and [a.arg for a in f.args.args])}) {{ {b}}}\n"
quote=lambda v: '"'+"".join('\\%03o'%(int(q)&255) for q in v)+'"'
used=set(n.id for n in ast.walk(TREE) if isinstance(n,ast.Name)); letters="".join(LETTERS[v] for v in TX)
d="/* made by jgen.py: the tables and the names of the logic */\nclass Data {\n\tstatic int[] table(String s) { int[] a=new int[s.length()]; for (int i=0;i<a.length;i++) a[i]=s.charAt(i); return a; }\n"
d+="".join(f"\tstatic final int[] {k}=table({quote(v)});\n" for k,v in tab.items() if k not in DROP)
d+="".join(f"\tstatic final int[] {k}=new int[{n}];\n" for k,n in m.arr.items())+"\tstatic int zz,o_,"+",".join(glob)+f";\n\tstatic final String TEXT=\"{letters}\";\n"
d+="\tstatic final int "+",".join(f"{k}={const[k]}" for k in('W','H','HZ','HILL','GROUND','NR','NB','DEEP','MID','BW'))+";\n}\n"
open(OUT+'/Data.java','w').write(d); open(OUT+'/Logic.java','w').write("/* made by jgen.py: what happens in the game */\nfinal class Logic extends Paint {\n"+fun+"}\n"); open(OUT+'/names','w').write(" ".join(PN)+f"\n{NS}\n")
