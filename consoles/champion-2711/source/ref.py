# ref.py : second way to the check number. It runs the game's own text from build.py as Python, every value cut to 8 bits, without the compiler
import re,ast
s=open("build.py").read(); src=s.split("m.code('''")[1].split("''')")[0]
STEPS=eval(re.search(r"STEPS=(\[.*?\])",s)[1]); FPS=[0]*4; N=9; W=13; WHITE=0xC0
class T(ast.NodeTransformer):
    def visit_BinOp(s,n): s.generic_visit(n); return ast.BinOp(n,ast.BitAnd(),ast.Constant(255))
    def visit_UnaryOp(s,n): s.generic_visit(n); return ast.BinOp(n,ast.BitAnd(),ast.Constant(255))
    def visit_Constant(s,n): return ast.Constant(n.value&255) if type(n.value) is int else n
    def visit_AugAssign(s,n): return s.visit(ast.Assign([n.target],ast.BinOp(ast.Name(n.target.id,ast.Load()),n.op,n.value)))
    def visit_FunctionDef(s,f):
        a={x.arg for x in f.args.args}; g={x.id for x in ast.walk(f) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store)}-a
        s.generic_visit(f)
        if f.name in("text","wait"): f.body=[ast.Pass()]
        elif g: f.body.insert(0,ast.Global(sorted(g)))
        return f
    def visit_While(s,n): s.generic_visit(n); return ast.Return() if isinstance(n.test,ast.Constant) else n
class B(list):                                  # letters and cards lie one behind the other
    def __init__(s,m,o): s.m=m; s.o=o
    def __getitem__(s,i): return s.m[s.o+i]
    def __setitem__(s,i,v): s.m[s.o+i]=v&255
M=[0]*256; le=B(M,0); ri=B(M,72); A=[B([0]*32,0) for _ in range(6)]; ck,x,y,vx,vy,h=A
g=dict(le=le,ri=ri,ck=ck,x=x,y=y,vx=vx,vy=vy,h=h,N=N,W=W,WHITE=WHITE,STEPS=STEPS,FPS=FPS,ROW=[W*i for i in range(6)],PLACE=[0]*99,WHICH=[0]*99,TUNE=[0]*99,EX=[0]*4,
  down=lambda n:range(n-1,-1,-1),**{v:0 for v in "a b c i j k p q t ra rb rc rx step snd".split()})
t=ast.fix_missing_locations(T().visit(ast.parse(src))); exec(compile(t,"game","exec"),g); g["main"](); print("%02X%02X%02X%02X"%tuple(ck[i] for i in range(4)))
