# tiny.py : turns game.py into simple steps for an accumulator machine, and runs the same game on the PC
import ast,os,random
import game
U8=255
class C:
    def __init__(s,machine,steps,expect,part=None):
        s.steps=steps; s.ir=[]; s.n=0; s.loops=[]
        T=dict(game.T); T['T1']=game.S((machine+" BENCH").ljust(16)); let=[0]*4; s.names={}
        for k in ('NAME','T1','T2','T3','T4','T5','T6'): s.names[k+'_AT']=len(let); let+=T.pop(k)
        g=max(steps); sh=0
        while (g-1)>>sh>31: sh+=1
        s.names['GAUGE']=sh; T.pop('WCOL'); T['STEPS']=steps; T['EXPECT']=list(expect.to_bytes(4,'big')); T['LET']=let; s.T=T
        s.RAM={'XS':12,'MID':32,'FPS':4,'CK':4}        # LET begins with four places that change
        g=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'game.py')).read()
        if machine not in('VIP','EXL 100'): g=g.replace("        ph = 6\n","        ph = 6\n        py = py - 1\n")     # those two are out already with a car that leaves two points in the top lines
        s.tree=ast.parse(g); s.F={f.name:f for f in s.tree.body if isinstance(f,ast.FunctionDef) and f.name not in 'SB'}
        s.V={}
        for f in s.F: s.fn(f)
    def e(s,*a): s.ir.append(a)
    def L(s): s.n+=1; return f'L{s.n}'
    def const(s,x):
        if isinstance(x,ast.Constant): return x.value&255
        if isinstance(x,ast.Name) and x.id in s.names: return s.names[x.id]
        if isinstance(x,ast.BinOp):
            a,b=s.const(x.left),s.const(x.right)
            if a is not None and b is not None: return s.do(type(x.op).__name__,a,b)
    @staticmethod
    def do(o,a,b): return {'Add':a+b,'Sub':a-b,'BitAnd':a&b,'BitOr':a|b,'BitXor':a^b,'LShift':a<<(b&15),'RShift':a>>(b&15)}[o]&255
    def var(s,v,d=0): s.V[v]=s.V.get(v,0)+4**len(s.loops); return v
    def ev(s,x):
        c=s.const(x)
        if c is not None: s.e('ldc',c); return
        if isinstance(x,ast.Name): s.e('ldv',s.var(x.id)); return
        if isinstance(x,ast.Subscript): s.ev(x.slice); s.e('tix',x.value.id); return
        o=type(x.op).__name__; r=s.const(x.right)
        if o in('LShift','RShift') and r is None: s.ev(x.left); s.e('shv',o,s.var(x.right.id)); return
        if r is not None: s.ev(x.left); s.e('opc',o,r); return
        if isinstance(x.right,ast.Name): s.ev(x.left); s.e('opv',o,s.var(x.right.id)); return
        s.ev(x.left); s.e('push'); s.ev(x.right); s.e('pops',o)
    def cond(s,x,f):    # to f when it is not so
        a,o,b=x.left,type(x.ops[0]).__name__,x.comparators[0]; s.ev(a); c=s.const(b)
        s.e('jump',{'Eq':'ne','NotEq':'eq','Lt':'ge','GtE':'lt'}[o],*(('c',c) if c is not None else ('v',s.var(b.id)) if isinstance(b,ast.Name) else s.tab(b)),f)
    def tab(s,b): s.e('push'); s.ev(b); return ('s',0)
    def st(s,b):
        for x in b:
            if isinstance(x,ast.Pass): pass
            elif isinstance(x,ast.Assign):
                t=x.targets[0]
                if isinstance(t,ast.Name): s.ev(x.value); s.e('stv',s.var(t.id))
                else: s.ev(t.slice); s.e('push'); s.ev(x.value); s.e('sta',t.value.id)
            elif isinstance(x,ast.AugAssign): s.ev(x.target.slice); s.e('push'); s.ev(x.value); s.e('ora',x.target.value.id)
            elif isinstance(x,ast.Expr):
                if isinstance(x.value,ast.Constant): continue
                s.e('call',x.value.func.id)
            elif isinstance(x,ast.If):
                f=s.L(); s.cond(x.test,f); s.st(x.body)
                if x.orelse: g=s.L(); s.e('jmp',g); s.e('label',f); s.st(x.orelse); s.e('label',g)
                else: s.e('label',f)
            elif isinstance(x,ast.While):
                a,f=s.L(),s.L(); s.e('label',a); s.loops.append(1)
                if not isinstance(x.test,ast.Constant): s.cond(x.test,f)
                s.st(x.body); s.loops.pop(); s.e('jmp',a); s.e('label',f)
            elif isinstance(x,ast.For):
                r=[s.const(a) for a in x.iter.args]; r=[0]+r if len(r)==1 else r; v=x.target.id; a=s.L(); s.e('ldc',r[0]); s.e('stv',s.var(v)); s.e('label',a); s.loops.append(1); s.st(x.body)
                s.e('ldv',s.var(v)); s.e('opc','Add',1); s.e('stv',s.var(v)); s.e('jump','ne','c',r[1]&255,a); s.loops.pop()
            else: raise Exception(ast.dump(x))
    def fn(s,f): s.e('func',f); s.st(s.F[f].body); s.e('ret')
class Ref:              # the same steps on the PC
    def __init__(s,c,pics=None):
        s.c=c; s.v={k:random.randrange(256) for k in list(c.V)+['px','py','pb','ps','ph','pat','v','k']}; s.M={k:list(v) for k,v in c.T.items()}
        for k,n in c.RAM.items(): s.M[k]=[random.randrange(256) for _ in range(n)]
        s.M['buf']=[0]*256; s.M['CK']=[0]*4; s.shown=[]; s.at={}; s.code=c.ir
        for i,x in enumerate(c.ir):
            if x[0] in('label','func'): s.at[x[1]]=i
    def prim(s,p):
        v,b=s.v,s.M['buf']
        if p=='clear': b[:]=[0]*256
        elif p=='show': s.shown.append(bytes(b))
        elif p=='dot': b[(v['py']*8+(v['px']>>3))&255]|=128>>(v['px']&7)
        elif p=='hfill':
            o=v['py']*8; x,e=v['px'],v['pb']
            for i in range(x>>3,(e>>3)+1):
                m=v['pat']
                if i==x>>3: m&=255>>(x&7)
                if i==e>>3: m&=0xFF80>>(e&7)&255
                b[(o+i)&255]|=m
        elif p=='sprite':
            for i in range(v['ph']):
                w=s.M['SPR'][v['ps']+i]<<8>>(v['px']&7); y=(v['py']+i)*8; x=v['px']>>3; b[(y+x)&255]|=w>>8; b[(y+(x+1&7))&255]|=w&255
        elif p=='check':        # two sums like Fletcher's over the picture, and two sums over those
            c=s.M['CK']
            for x in b: c[3]=(c[3]+x)&255; c[2]=(c[2]+c[3])&255
            c[1]=(c[1]+c[2])&255; c[0]=(c[0]+c[1])&255
        elif p=='rate': v['v']=0
        elif p not in('mark','pace','second'): return False
        return True
    def run(s):
        A=0; st=[]; pc=s.at['main']+1; ret=[]; V=s.v; M=s.M; do=C.do; code=s.code
        while 1:
            x=code[pc]; o=x[0]; pc+=1
            if o=='ldc': A=x[1]
            elif o=='ldv': A=V[x[1]]
            elif o=='stv': V[x[1]]=A
            elif o=='opc': A=do(x[1],A,x[2])
            elif o in('opv','shv'): A=do(x[1],A,V[x[2]])
            elif o=='push': st.append(A)
            elif o=='pops': A=do(x[1],st.pop(),A)
            elif o=='tix': A=M[x[1]][A]
            elif o=='sta': M[x[1]][st.pop()]=A
            elif o=='ora': M[x[1]][st.pop()]|=A
            elif o=='jump':
                b=x[3] if x[2]=='c' else V.get(x[3])
                if x[2]=='s': b=A; A=st.pop()
                if {'ne':A!=b,'eq':A==b,'ge':A>=b,'lt':A<b}[x[1]]: pc=s.at[x[4]]
            elif o=='jmp':
                if s.at[x[1]]==pc-2 or code[s.at[x[1]]:pc-1]==[('label',x[1])]: return
                pc=s.at[x[1]]
            elif o=='call':
                if not s.prim(x[1]): ret.append(pc); pc=s.at[x[1]]+1
            elif o=='ret': pc=ret.pop()
def number(machine,steps):
    r=Ref(C(machine,steps,0)); r.run(); return int.from_bytes(bytes(r.M['CK']),'big'),r.shown
if __name__=='__main__':
    import sys,time
    from PIL import Image
    t=time.time(); n,p=number("VIP",[60,60,60,60]); m,_=number("VIP",[60]*4); c=C("VIP",[60]*4,n); r=Ref(c); r.run(); print("%08X %08X"%(n,m),len(p),"pictures",round(time.time()-t,1),"s, steps in the program",len(c.ir))
    q=[0]+[1+60*k+d for k in range(4) for d in (3,17,33,50)]+[len(p)-1]; q=q[:16]+[q[-1]] ; W=4; s=Image.new('L',(W*260+4,((len(q)+W)//W)*132+4),90); r.shown[-1]
    for i,a in enumerate(q):
        s.paste(Image.frombytes('1',(64,32),(r.shown[-1] if a==len(p)-1 else p[a])).convert('L').resize((256,128),0),(4+i%W*260,4+i//W*132))
    s.save('/tmp/tiny.png')
