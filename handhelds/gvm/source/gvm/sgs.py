# sgs.py W,H,HZ,PACE,NAME OUT.sgs [CHECK] [ONLY] : the light game as a program for GVM, the older game system on Korean phones. The logic (../logic.py) and the drawing (paint.py) become commands of its
# machine, which works with a stack of 16-bit numbers; then the pictures, the tunes and the head of the file. Everything stands at a fixed place, there is no recursion
import sys,ast,os,struct
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/..']; OUT=sys.argv[2]; sys.argv[2]='-'
src_=open(HERE+'/../gen.py').read(); src_=src_[:src_.index('open(sys.argv[2],"w")')].replace('m.code(logic(','TREE=ast.parse(logic('); exec(src_)
from paint import PAINT
from smaf import song
from pics import P,FONT,cell
SKIP={'text_','fill_','name_','land_','hexa_','floor__','maze__','road__','page_','ray_','marks_'}
# ---- pictures: type 8, a byte is a point
def shade(a,b,t,n): return sum(((a>>s&255)+((b>>s&255)-(a>>s&255))*t//max(1,n))<<s for s in(0,8,16))
# the phone's own 182 colours; number 4 is clear
MASTER=[int(v,16) for v in open(HERE+'/colours.txt').read().split()]
def near(c): return min((i for i in range(len(MASTER)) if i!=4),key=lambda i: sum(((MASTER[i]>>s&255)-(c>>s&255))**2 for s in(0,8,16)))
def vdi(rows): return bytes([8,len(rows[0]),len(rows),0,0])+b''.join(bytes(4 if c is None else near(c) for c in r) for r in rows)
BODY=dict(tree=(0x48b040,0x287830),car=(0xf05848,0xa82020),ufo=(0xd0e0f0,0x7890b0),ship=(0xf8f8ff,0x7088c0),cloud=(0xffffff,0xd8ecfa),shot=(0xfff080,0xf09020),dot=(0xfff080,0xf09020),boom=(0xfff080,0xf05010),me=(0xffd848,0xe08818),man0=(0x70a8ff,0x3058c0),man1=(0xffa070,0xc04838),fan=(0xc080e0,0x7038a0),rob=(0x90d8c8,0x307868))
def paint(c,name):
    base=next(v for k,v in BODY.items() if name.startswith(k)); full=[y for y,r in enumerate(c) if any(v!=' ' for v in r)]; top,n=full[0],full[-1]-full[0]; edge=0xa0c8e0 if name=='cloud' else 0xffffff if name in('shot','dot') else 0xc03010 if name.startswith('boom') else 0x182030
    return [[None if v==' ' else edge if v=='#' else 0x906038 if name.startswith('tree') and y>top+n*7//10 and name!='treed' else shade(*base,y-top,n) for v in r] for y,r in enumerate(c)]
media=[]
for i,n in enumerate(PN):
    c=cell(n[1:] if i>=NS else n,16); c=twice(c) if i>=NS else c; media.append(vdi(paint(c,n[1:] if i>=NS else n)))
LETTER=len(media)
for l in LETTERS: media.append(vdi([[0xffffff if FONT[l][y]>>(2-x)&1 else None for x in range(3)] for y in range(5)]))
h_=hills(256,HILL); up=[next((k for k in range(HILL) if h_[k][x]),HILL) for x in range(256)]
HILLS_=len(media)
for a in(0,128): media.append(vdi([[None if y<up[x] else 0x305078 if y==up[x] else shade(0x7098b8,0x509060,y-up[x],HILL-1) for x in range(a,a+128)] for y in range(HILL)]))
SLAB=len(media)
for a in(0xc0a080,0xc0c080): media.append(vdi([[0xae9060 if x<1 or y<1 else 0xffe0c0 if y<2 else a for x in range(32)] for y in range(32)]))
TUNES=len(media); media+=[bytes([5,0x81])+song(i) for i in range(4)]
# ---- names
const={k:int(v)&255 for k,v in C.items()}
K=lambda c: near(c)
paintc=dict(DARK=K(0),LETTER=LETTER,HILLS=HILLS_,SLAB=SLAB,TUNES=TUNES,NSMALL=NS,BARE=K(0x405070),BARF=K(0xffd040),GRASSA=K(0x00a000),GRASSB=K(0x00c000),WAYA=K(0x606060),WAYB=K(0x808080),WHITE=K(0xf0f0f0),RED=K(0xd03828),**{k:const[k] for k in('W','H','HZ','HILL','GROUND','NR','NB','DEEP','MID')})
MID=C['MID']; run=lambda n,*v: [K(v[i*len(v)//n]) for i in range(n)]; tab['TEXTN']=TX; tab['SKYC']=run(8,0x0080ff,0x0080ff,0x00a0ff,0x00a0ff,0x00c0ff,0x80c0ff,0x80e0ff,0x80ffff)
tab['FIELDA']=run(G,0x00a000,0x00a000,0x008000); tab['FIELDB']=run(G,0x80c080,0x80c000,0x80c000); tab['CEIL']=run(5,0x000080,0x000080,0,0,0); tab['GRND']=run(5,0,0x602020,0x606020,0x606020,0x906020)
tab['WALL0']=run(MID+1,0x602020,0x804000,0xae6020,0xc08000,0xffa000); tab['WALL1']=run(MID+1,0x602020,0x602020,0x804000,0x906020,0xae6020)
arr=dict(m.arr,cells=256,was=NB,clock=4); syms=[(f'system {i}',[0]) for i in range(16)]; at={}
def sym(n):
    if n not in at: v=tab.get(n) or [0]*arr.get(n,1); at[n]=len(syms); v=[int(x)&255 if n in raw_ else int(x) for x in v]; syms.append((n,v[:255])); syms.extend([(n+' rest',v[255:])] if len(v)>255 else []) # a name holds 255 numbers at most, the rest stands right behind it
    return at[n]
raw_=set(tab)-{'TEXTN','SKYC','FIELDA','FIELDB','CEIL','GRND','WALL0','WALL1'}
# ---- commands; a place in the program is a word that is filled in at the end
code=[]; labs={}; count=[0]
# how many operands follow each command, in the numbering of the later GNEX; GVM leaves some out and numbers the rest without gaps
def size(op): return {1:3,2:2,3:2,4:1,5:1,7:2,8:3,9:2,10:2,11:1,0x7a:2,0x81:2,0x82:2,0x83:2,0x85:2,0x8e:1}.get(op,3 if 0x7b<=op<=0x80 else 0)
def wire(op): return op if op<6 or op==255 else op-1 if op<0x15 else op-0x3c if op<0x64 else op-0x40 if op<0x84 else op-0x41
left=[0]
def w(*v):
    for x in v:
        if left[0]: left[0]-=1
        elif not isinstance(x,tuple): left[0]=size(x); x=wire(x)
        code.append(x)
def lab(): count[0]+=1; return ('L',count[0])
def here(l): labs[l]=len(code)
def num(v):
    v=(v+32768&65535)-32768
    if -128<=v<128: w(5,v&255)
    else: w(7,v>>8&255,v&255)
def go(op,l): w(op,('hi',l),('lo',l))
BIN={ast.Add:0x13,ast.Sub:0x14,ast.Mult:0x50,ast.FloorDiv:0x51,ast.Mod:0x52,ast.BitAnd:0x53,ast.BitOr:0x54,ast.BitXor:0x56,ast.RShift:0x57,ast.LShift:0x58}; CMP={ast.Gt:0x59,ast.Lt:0x5a,ast.GtE:0x5b,ast.LtE:0x5c,ast.Eq:0x5d,ast.NotEq:0x5e}
fun={}; args={}; wide=False
def isbool(x): return isinstance(x,(ast.Compare,ast.BoolOp)) or isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.Not) or isinstance(x,ast.Call) and x.func.id=='neg'
def cn(n): return None if n in args else (paintc if wide else const).get(n)
def val(x):
    if isinstance(x,ast.Constant): return int(x.value) if wide else int(x.value)&255
    if isinstance(x,ast.Name): return cn(x.id)
    if wide and isinstance(x,ast.BinOp):
        a,b=val(x.left),val(x.right)
        if a is not None and b is not None: return {ast.Add:a+b,ast.Sub:a-b,ast.Mult:a*b}.get(type(x.op))
def small(x): # surely a byte as it is
    if isinstance(x,ast.BinOp):
        if isinstance(x.op,ast.RShift): return True
        if isinstance(x.op,ast.BitAnd): return small(x.left) or small(x.right)
        return isinstance(x.op,(ast.BitOr,ast.BitXor)) and small(x.left) and small(x.right)
    return not (isinstance(x,ast.UnaryOp) and isinstance(x.op,(ast.USub,ast.Invert)))
def raw(x): # may be larger than a byte
    if isinstance(x,ast.BinOp) and not isinstance(x.op,ast.RShift): raw(x.left); (e if isinstance(x.op,ast.LShift) else raw)(x.right); w(BIN[type(x.op)]); return
    if isinstance(x,ast.UnaryOp) and isinstance(x.op,(ast.USub,ast.Invert)):
        raw(x.operand); w(0x11)
        if isinstance(x.op,ast.Invert): w(0x0f)
        return
    e(x)
def name(x): return args.get(x.id,x.id)
def simple(x): return isinstance(x,ast.Name) and cn(x.id) is None
def e(x): # a value on the stack: a byte in the logic, 32 bits in the drawing
    v=val(x)
    if v is not None: num(v); return
    if isbool(x):
        a,b=lab(),lab(); cond(x,a,False); num(1); go(0x81,b); here(a); num(0); here(b); return
    if isinstance(x,ast.Name): w(4,sym(name(x))); return
    if isinstance(x,ast.BinOp) and (wide or isinstance(x.op,ast.RShift)): e(x.left); e(x.right); w(BIN[type(x.op)]); return
    if isinstance(x,(ast.BinOp,ast.UnaryOp)):
        raw(x)
        if not small(x): num(255); w(0x53)
        return
    if isinstance(x,ast.Subscript):
        n=sym(x.value.id); k=val(x.slice)
        if k is not None and k<128: w(3,n,k)
        elif simple(x.slice): w(2,n,sym(name(x.slice)))
        else: w(0x8e,n); e(x.slice); w(0x13,0x8f)
        return
    if isinstance(x,ast.IfExp):
        a,b=lab(),lab(); cond(x.test,a,False); e(x.body); go(0x81,b); here(a); e(x.orelse); here(b); return
    if isinstance(x,ast.Call): call(x,True); return
    raise Exception(ast.unparse(x))
def call(x,want):
    n,a=x.func.id,x.args
    if n=='at': w(0x8e,sym(a[0].id)); return
    if n=='mulh': e(a[0]); e(a[1]); w(0x50); num(8); w(0x57); num(255); w(0x53); return
    if n in('lib','ask'):
        for v in a[1:]: e(v)
        w(('N',a[0].value)); return
    if n=='image':
        for v in a: e(v)
        w(('N',30)); return
    p,gives=fun[n]; assert len(p)==len(a),n
    for v in a: e(v)
    for q in reversed(p): w(0x0b,sym(q))
    go(0x85,('F',n))
    if want: assert gives,n
    elif gives: w(0x0b,sym('nothing'))
def cond(x,l,want): # to l if x is as wanted
    if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.Not): cond(x.operand,l,not want); return
    if isinstance(x,ast.BoolOp):
        if isinstance(x.op,ast.And)!=want:
            for v in x.values: cond(v,l,want)
        else:
            k=lab()
            for v in x.values[:-1]: cond(v,k,not want)
            cond(x.values[-1],l,want); here(k)
        return
    if isinstance(x,ast.Call) and x.func.id=='neg': raw(x.args[0]); num(128); w(0x53)
    elif isinstance(x,ast.Compare):
        op=CMP[type(x.ops[0])]; e(x.left); k=val(x.comparators[0])
        if k is not None and -128<=k<128:
            if not want: op={0x59:0x5c,0x5c:0x59,0x5a:0x5b,0x5b:0x5a,0x5d:0x5e,0x5e:0x5d}[op]
            w(op+0x22,k&255,('hi',l),('lo',l)); return
        e(x.comparators[0]); w(op)
    elif val(x) is not None:
        if bool(val(x))==want: go(0x81,l)
        return
    else: e(x)
    go(0x82 if want else 0x83,l)
loops=[]
def st(x):
    if isinstance(x,ast.Assign):
        t=x.targets[0]
        if isinstance(t,ast.Name): e(x.value); w(0x0b,sym(name(t)))
        else:
            n=sym(t.value.id); k=val(t.slice)
            if k is not None and k<128: e(x.value); w(0x0a,n,k)
            elif simple(t.slice): e(x.value); w(0x09,n,sym(name(t.slice)))
            else: w(0x8e,n); e(t.slice); w(0x13); e(x.value); w(0x90)
    elif isinstance(x,ast.AugAssign): st(ast.Assign([x.target],ast.BinOp(x.target,x.op,x.value)))
    elif isinstance(x,ast.Expr):
        if not isinstance(x.value,ast.Call): return
        if x.value.func.id=='add2':
            h,l,a,b=x.value.args; e(h); num(8); w(0x58); e(l); w(0x54); e(a); num(8); w(0x58); e(b); w(0x54,0x13,0x10); num(8); w(0x57); num(255); w(0x53,0x0b,sym(name(h))); num(255); w(0x53,0x0b,sym(name(l)))
        else: call(x.value,False)
    elif isinstance(x,ast.If):
        a=lab(); cond(x.test,a,False); block(x.body)
        if x.orelse: b=lab(); go(0x81,b); here(a); block(x.orelse); here(b)
        else: here(a)
    elif isinstance(x,ast.While):
        a,b=lab(),lab(); here(a); loops.append((a,b)); cond(x.test,b,False); block(x.body); go(0x81,a); here(b); loops.pop()
    elif isinstance(x,ast.For):
        v=sym(name(x.target)); r=x.iter.args; a,b,c=lab(),lab(),lab(); loops.append((c,b))
        if x.iter.func.id=='down': e(r[0]); w(0x0f,0x0b,v); here(a); block(x.body); here(c); w(0x7a,v,255,4,v); w(0x7d,0,('hi',a),('lo',a)); num(255); w(0x0b,v); here(b)
        else:
            lo,hi=(ast.Constant(0),r[0]) if len(r)==1 else r[:2]; e(lo); w(0x0b,v); here(a); w(4,v); k=val(hi)
            if k is not None and k<128: w(0x7d,k,('hi',b),('lo',b))
            else: e(hi); w(0x5a); go(0x83,b)
            block(x.body); here(c); s=val(r[2]) if len(r)>2 else 1; w(0x7a,v,s)
            if not wide: w(4,v); num(255); w(0x53,0x0b,v)
            go(0x81,a); here(b)
        loops.pop()
    elif isinstance(x,ast.Break): go(0x81,loops[-1][1])
    elif isinstance(x,ast.Continue): go(0x81,loops[-1][0])
    elif isinstance(x,ast.Return): e(x.value) if x.value else num(0); w(0x86)
    elif not isinstance(x,ast.Pass): raise Exception(ast.unparse(x))
def block(b):
    for x in b: st(x)
own=[(f,False) for f in TREE.body if f.name not in SKIP]; more=[(f,True) for f in ast.parse(PAINT).body]
for f,_ in own+more: fun[f.name]=([f"{f.name}.{a.arg}" for a in f.args.args],any(isinstance(n,ast.Return) for n in ast.walk(f)))
SHARED=set(n.id for f in TREE.body for n in ast.walk(f) if isinstance(n,ast.Name))|{'tick','seenb'}
go(0x85,('F','main_')); w(0xff)
for f,wide in own+more:
    args={a.arg:f"{f.name}.{a.arg}" for a in f.args.args}
    if wide: args.update({n.id:f"{f.name}.{n.id}" for n in ast.walk(f) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store) and n.id not in SHARED and n.id not in arr})
    here(('F',f.name)); block(f.body)
    if fun[f.name][1]: num(0)
    w(0x86)
BASE=100
def word(v):
    if isinstance(v,tuple):
        if v[0]=='N': return bytes([0x51+v[1]])
        p=BASE+labs[v[1]]; v=p>>8 if v[0]=='hi' else p&255
    return bytes([v])
text=b''.join(word(v) for v in code); table=pool=b''
assert len(syms)<256,len(syms)
for n,v in syms: some=any(v); table+=struct.pack('<4B',1,len(v),some,0); pool+=struct.pack(f'<{len(v)}h',*[(x+32768&65535)-32768 for x in v]) if some else b''
mt=mp=b''
for b in media: mt+=struct.pack('<BBH',0,b[0]&127,len(b)); mp+=b
o=[BASE+len(text)]; o.append(o[-1]+len(table)); o.append(o[-1]+len(pool)); o.append(o[-1]+len(mt)); end=o[-1]+len(mp); assert end<65536,(end,len(text),len(pool),len(mp))
head=bytes([2,1<<2,8,1|4|16|32|64,1,0])+bytes(4)+q[4].encode().ljust(16,b'\0')[:16]+bytes(2)+struct.pack('<8H',BASE,*[0]*7)+struct.pack('<4H',*o)+bytes(48); assert len(head)==BASE
open(OUT,'wb').write(head+text+table+pool+mt+mp); print(f"{len(code)} bytes of code, {len(syms)} names, {len(media)} pictures and tunes, {end} bytes")
