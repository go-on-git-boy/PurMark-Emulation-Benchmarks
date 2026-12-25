# nexe.py W,H,HZ,PACE,NAME OUT.exn [CHECK] [ONLY] : the light game as a program for ExEn phones. The logic (../logic.py) and the drawing (paint.py) become one class in the commands of the
# ExEn machine, which are close to those of Java; then the tables, pictures and tunes and the head of the file. Names of the phone's own library are only called, nothing of it is inside
import sys,ast,os,struct,zlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/..']; OUT=sys.argv[2]; sys.argv[2]='-'
from paint import PAINT,evented
src_=open(HERE+'/../gen.py').read(); src_=src_[:src_.index('open(sys.argv[2],"w")')].replace('m.code(logic(','src=evented(src,TITLE,RES); TREE=ast.parse(logic('); exec(src_)
from tune import song
from pics import P,FONT,cell
SKIP={'text_','fill_','name_','land_','hexa_','floor__','maze__','road__','page_','ray_','marks_'}
# ---- pictures: a byte is a point, 3 bits red, 3 green, 2 blue; one colour is clear
KEY=0xE3
def rgb(i): return (i>>5)*255//7,(i>>2&7)*255//7,(i&3)*85
def near(c): return min((i for i in range(256) if i!=KEY),key=lambda i: sum(w*(a-(c>>s&255))**2 for w,a,s in zip((3,5,2),rgb(i),(16,8,0))))
def shade(a,b,t,n): return sum(((a>>s&255)+((b>>s&255)-(a>>s&255))*t//max(1,n))<<s for s in(0,8,16))
B4=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5]
def mesh(c,x,y): # between two colours: points of both
    t=(B4[(y&3)*4+(x&3)]+.5)/16; r,g,b=c>>16,c>>8&255,c&255; f=lambda v,n: min(n,int(v*n/255+t)); return f(r,7)<<5|f(g,7)<<2|f(b,3)
def pic(rows): return struct.pack('<2H',len(rows[0]),len(rows))+b''.join(bytes(KEY if c is None else c for c in r) for r in rows)
flat=lambda rows: pic([[None if c is None else near(c) for c in r] for r in rows])
BODY=dict(tree=(0x48b040,0x287830),car=(0xf05848,0xa82020),ufo=(0xd0e0f0,0x7890b0),ship=(0xf8f8ff,0x7088c0),cloud=(0xffffff,0xd8ecfa),shot=(0xfff080,0xf09020),dot=(0xfff080,0xf09020),boom=(0xfff080,0xf05010),me=(0xffd848,0xe08818),man0=(0x70a8ff,0x3058c0),man1=(0xffa070,0xc04838),fan=(0xc080e0,0x7038a0),rob=(0x90d8c8,0x307868))
def paint(c,name):
    base=next(v for k,v in BODY.items() if name.startswith(k)); full=[y for y,r in enumerate(c) if any(v!=' ' for v in r)]; top,n=full[0],full[-1]-full[0]; edge=0xa0c8e0 if name=='cloud' else 0xffffff if name in('shot','dot') else 0xc03010 if name.startswith('boom') else 0x182030
    return [[None if v==' ' else edge if v=='#' else 0x906038 if name.startswith('tree') and y>top+n*7//10 and name!='treed' else shade(*base,y-top,n) for v in r] for y,r in enumerate(c)]
media=[]
for i,n in enumerate(PN):
    c=cell(n[1:] if i>=NS else n,16); c=twice(c) if i>=NS else c; media.append(flat(paint(c,n[1:] if i>=NS else n)))
LETTER=len(media)
for l in LETTERS: media.append(flat([[0xffffff if FONT[l][y]>>(2-x)&1 else None for x in range(3)] for y in range(5)]))
h_=hills(256,HILL); up=[next((k for k in range(HILL) if h_[k][x]),HILL) for x in range(256)]
HILLS_=len(media); media.append(pic([[None if y<up[x] else near(0x305078) if y==up[x] else mesh(shade(0x7098b8,0x509060,y-up[x],HILL-1),x,y) for x in range(256)] for y in range(HILL)]))
SKY=len(media); media.append(pic([[mesh(shade(0x3878d8,0xc8e8ff,y,HZ-1),x,y) for x in range(W-4)] for y in range(HZ)]))
SLAB=len(media)
for a in(0xc8b890,0xd8c8a0): media.append(flat([[0xa89878 if x<1 or y<1 else 0xe8dcb8 if y<2 else a for x in range(32)] for y in range(32)]))
NPIC=len(media); tunes=[song(i) for i in range(4)]; TLEN=len(tunes[0])
# ---- names
const={k:int(v)&255 for k,v in C.items()}
K=near; MID=C['MID']
paintc=dict(DARK=K(0x182030),LETTER=LETTER,HILLS=HILLS_,SKY=SKY,SLAB=SLAB,TUNES=1+NPIC,NSMALL=NS,BARE=K(0x405070),BARF=K(0xffd040),GRASSA=K(0x58a048),GRASSB=K(0x70b850),WAYA=0x49,WAYB=0x49,WHITE=K(0xf0f0f0),RED=K(0xd03828),**{k:const[k] for k in('W','H','HZ','HILL','GROUND','NR','NB','DEEP','MID')})
run=lambda n,*v: [K(shade(v[i*(len(v)-1)//n],v[i*(len(v)-1)//n+1],i*(len(v)-1)%n,n)) for i in range(n)]
tab['TEXTN']=TX; tab['FIELDA']=run(G,0x90b080,0x60a040,0x488838); tab['FIELDB']=run(G,0xb0b888,0xa8b050,0xb0a840); # the maze in colours chosen by hand, for only a few of the 256 are brown or grey
C3=lambda *v: [(int(c)//100)<<5|(int(c)//10%10)<<2|int(c)%10 for c in v]; spread=lambda n,v: [v[i*len(v)//n] for i in range(n)]
tab['CEIL']=C3(111,111,0,0,0); tab['GRND']=C3(110,110,221,221,331); tab['WALL0']=spread(MID+1,C3(210,310,420,531,531,641,641)); tab['WALL1']=spread(MID+1,C3(100,210,310,310,421,421)); tab['TALL']=[min(MID,round(1370/(n+.04))) for n in range(256)]; tab['ROBOT']=[tab['ROBOT'][0]]*2+tab['ROBOT'][1:3]; tab['BARN']=[s//6 for s in STEPS]
arr=dict(m.arr,cells=256,was=NB)
# ---- the class
CLASS='bench.Game'
def crc16(s):
    c=0xffff
    for b in s.encode():
        c^=b
        for _ in range(8): c=c>>1^0x8408 if c&1 else c>>1
    return c
mh=lambda n,d: crc16(d)<<16|crc16(n)
FW=dict(Graphics=1,Image=2,Resource=6,Gamelet=14); SELF=54; RINT,RSHORTS,ROBJ,RIMGS=0x59,0x115,0x99,0x199
LIB={} # the phone's own functions: class, name, kind of its arguments, words of arguments
def lib(k,c,n,d,w): LIB[k]=(FW[c],mh(n,d),w)
lib('gamelet','Gamelet','<init>','()V',0); lib('buffer','Gamelet','getBufferImage','()Lexen/Image;',0); lib('graphics','Image','getGraphics','()Lexen/Graphics;',0); lib('timer','Gamelet','startTimer','(I)V',1); lib('update','Gamelet','update','()V',0)
lib('ms','Gamelet','getTimerTickCount','()I',0); lib('melody','Gamelet','playMelody','([B)V',1); lib('hush','Gamelet','stopMelody','()V',0); lib('res','Resource','getResource','(I)Lexen/Resource;',1); lib('bytes','Resource','readBytes','(I)[B',1); lib('shorts','Resource','readShorts','(I)[S',1)
lib('short','Resource','readShort','()S',0); lib('byte','Resource','readByte','()B',0); lib('new','Image','createImage','(II)Lexen/Image;',2); lib('key','Image','setTransparentColor','(I)V',1); lib('point','Graphics','setPixel','(III)V',3)
lib('color','Graphics','setColorIndex','(I)V',1); lib('fill','Graphics','fillRect','(IIII)V',4); lib('draw','Graphics','drawImage','(Lexen/Image;III)V',4)
fields={} # name: (place, kind)
def fld(n,t=RINT):
    if n not in fields: fields[n]=(len(fields),t)
    return ('F',n)
def sym(n): return fld(n,RSHORTS) if n in tab or n in arr else fld(n)
code=bytearray(); fix=[]; labs={}; count=[0]; methods=[]
def w(*v):
    for x in v:
        if isinstance(x,tuple):
            if len(code)&1: code.append(0)
            if x[0]=='s': code.extend(struct.pack('<h',x[1]))
            else: fix.append((len(code),x)); code.extend(b'\0\0')
        else: code.append(x&255)
def lab(): count[0]+=1; return ('L',count[0])
def here(l): labs[l]=len(code)
def num(v):
    if -1<=v<=5: w(3+v)
    elif -128<=v<128: w(0x10,v)
    elif -32768<=v<32768: w(0x11,('s',v))
    else: w(0x12,('K',v))
def get(n): w(0xd5,args[n]) if n in args else w(0xf3,sym(n))
def put(n): w(0xd6,args[n]) if n in args else w(0xf4,sym(n))
def virt(k): w(0xee,('M',k))
def stat(k): w(0xf2,('M',k))
BIN={ast.Add:0x60,ast.Sub:0x64,ast.Mult:0x68,ast.FloorDiv:0x6c,ast.Mod:0x70,ast.BitAnd:0x7e,ast.BitOr:0x80,ast.BitXor:0x82,ast.RShift:0x7a,ast.LShift:0x78}; CMP={ast.Eq:0,ast.NotEq:1,ast.Lt:2,ast.GtE:3,ast.Gt:4,ast.LtE:5}
fun={}; args={}; wide=False; OWN={'rect','image','show','ms','play','hush'}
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
        raw(x.operand); w(0x74)
        if isinstance(x.op,ast.Invert): w(2,0x60)
        return
    e(x)
def e(x): # a value on the stack: a byte in the logic, 32 bits in the drawing
    v=val(x)
    if v is not None: num(v); return
    if isbool(x):
        a,b=lab(),lab(); cond(x,a,False); num(1); w(0xa7,b); here(a); num(0); here(b); return
    if isinstance(x,ast.Name): get(x.id); return
    if isinstance(x,ast.BinOp) and (wide or isinstance(x.op,ast.RShift)): e(x.left); e(x.right); w(BIN[type(x.op)]); return
    if isinstance(x,(ast.BinOp,ast.UnaryOp)):
        raw(x)
        if not small(x): num(255); w(0x7e)
        return
    if isinstance(x,ast.Subscript): w(0xf3,sym(x.value.id)); e(x.slice); w(0x35); return
    if isinstance(x,ast.IfExp):
        a,b=lab(),lab(); cond(x.test,a,False); e(x.body); w(0xa7,b); here(a); e(x.orelse); here(b); return
    if isinstance(x,ast.Call): call(x,True); return
    raise Exception(ast.unparse(x))
PEN,GAME,PICS=('pen',ROBJ),('game',ROBJ),('pictures',RIMGS)
def call(x,want):
    n,a=x.func.id,x.args
    if n=='mulh': e(a[0]); e(a[1]); w(0x68); num(8); w(0x7a); num(255); w(0x7e); return
    if n in OWN:
        if n=='rect':
            w(0xf3,fld(*PEN),0x59); e(a[0]); virt('color')
            for v in a[1:]: e(v)
            virt('fill')
        elif n=='image': w(0xf3,fld(*PEN),0xf3,fld(*PICS)); e(a[2]); w(0x32); e(a[0]); e(a[1]); num(0); virt('draw')
        elif n=='show': w(0xf3,fld(*GAME)); virt('update')
        elif n=='ms': stat('ms')
        elif n=='hush': w(0xf3,fld(*GAME)); virt('hush')
        elif n=='play': w(0xf3,fld(*GAME)); e(a[0]); stat('res'); num(TLEN); virt('bytes'); virt('melody')
        return
    p,gives=fun[n]; assert len(p)==len(a),n
    for v in a: e(v)
    w(0xf1,('O',n))
    if want: assert gives,n
    elif gives: w(0x57)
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
    if isinstance(x,ast.Call) and x.func.id=='neg': raw(x.args[0]); num(128); w(0x7e)
    elif isinstance(x,ast.Compare):
        op=CMP[type(x.ops[0])]; op=op if want else op^1; e(x.left)
        if val(x.comparators[0])==0: w(0x99+op,l)
        else: e(x.comparators[0]); w(0x9f+op,l)
        return
    elif val(x) is not None:
        if bool(val(x))==want: w(0xa7,l)
        return
    else: e(x)
    w(0x9a if want else 0x99,l)
loops=[]
def st(x):
    if isinstance(x,ast.Assign):
        t=x.targets[0]
        if isinstance(t,ast.Name): e(x.value); put(t.id)
        else: w(0xf3,sym(t.value.id)); e(t.slice); e(x.value); w(0x56)
    elif isinstance(x,ast.AugAssign): st(ast.Assign([x.target],ast.BinOp(x.target,x.op,x.value)))
    elif isinstance(x,ast.Expr):
        if not isinstance(x.value,ast.Call): return
        if x.value.func.id=='add2':
            h,l,a,b=x.value.args
            for p,q in((h,l),(a,b)): e(p); num(8); w(0x78); e(q); w(0x80)
            w(0x60,0x59); num(8); w(0x7a); num(255); w(0x7e); put(h.id); num(255); w(0x7e); put(l.id)
        else: call(x.value,False)
    elif isinstance(x,ast.If):
        a=lab(); cond(x.test,a,False); block(x.body)
        if x.orelse: b=lab(); w(0xa7,b); here(a); block(x.orelse); here(b)
        else: here(a)
    elif isinstance(x,ast.While):
        a,b=lab(),lab(); here(a); loops.append((a,b)); cond(x.test,b,False); block(x.body); w(0xa7,a); here(b); loops.pop()
    elif isinstance(x,ast.For):
        v=x.target; r=x.iter.args; a,b,c=lab(),lab(),lab(); loops.append((c,b))
        def step(k):
            if v.id in args: w(0x84,args[v.id],k)
            else: get(v.id); num(k); w(0x60); num(255); w(0x7e); put(v.id)
        if x.iter.func.id=='down': e(r[0]); num(1); w(0x64); put(v.id); here(a); block(x.body); here(c); get(v.id); z=lab(); w(0x99,z); step(-1); w(0xa7,a); here(z); num(255); put(v.id); here(b)
        else:
            lo,hi=(ast.Constant(0),r[0]) if len(r)==1 else r[:2]; e(lo); put(v.id); here(a); get(v.id); e(hi); w(0xa2,b); block(x.body); here(c); step(val(r[2]) if len(r)>2 else 1); w(0xa7,a); here(b)
        loops.pop()
    elif isinstance(x,ast.Break): w(0xa7,loops[-1][1])
    elif isinstance(x,ast.Continue): w(0xa7,loops[-1][0])
    elif isinstance(x,ast.Return): e(x.value) if x.value else num(0); w(0xe9 if fun[now][1] else 0xb1)
    elif not isinstance(x,ast.Pass): raise Exception(ast.unparse(x))
def block(b):
    for x in b: st(x)
def method(key,h,flags,nargs,nloc): # what stands in code becomes a method
    global code,fix,labs
    methods.append((key,h,flags,nargs,nloc,bytes(code),fix,labs)); code=bytearray(); fix=[]; labs={}
own=[(f,False) for f in TREE.body if f.name not in SKIP]; more=[(f,True) for f in ast.parse(PAINT).body]
for f,_ in own+more: fun[f.name]=([a.arg for a in f.args.args],any(isinstance(n,ast.Return) for n in ast.walk(f)))
SHARED=set(n.id for f in TREE.body for n in ast.walk(f) if isinstance(n,ast.Name))|{'tick','seenb'}
for f,wide in own+more:
    names=[a.arg for a in f.args.args]
    if wide: names+=sorted({n.id for n in ast.walk(f) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store) and n.id not in SHARED and n.id not in arr}-set(names))
    args={n:i for i,n in enumerate(names)}; now=f.name; block(f.body); gives=fun[f.name][1]
    if gives: num(0)
    w(0xe9 if gives else 0xb1); method(f.name,mh(f.name,'('+'I'*len(f.args.args)+')'+'VI'[gives]),9,len(f.args.args),len(names))
# the phone calls these three
args={}; w(0x2a,0xf0,('M','gamelet'),0xb1); method('<init>',mh('<init>','()V'),1,0,1)
w(0xf1,('O','tock_'),0xb1); method('onTimerTick',mh('onTimerTick','()V'),1,0,1)
w(0x2a,0xf4,fld(*GAME),0x2a); virt('buffer'); virt('graphics'); w(0xf4,fld(*PEN))
names=[n for n in dict.fromkeys(list(tab)+list(arr)) if n in fields]; T0=b''
num(0); stat('res'); w(0x3a,1) # the tables, one behind the other
for n in names:
    if n in tab: w(0x19,1); num(len(tab[n])); virt('shorts'); T0+=struct.pack(f'<{len(tab[n])}h',*tab[n])
    else: num(arr[n]); w(0xbc,('s',0x15))
    w(0xf4,fld(n))
num(NPIC); w(0xbc,('s',0x99),('C',2),0xf4,fld(*PICS)); i,wd,ht,x,y=2,3,4,5,6; L=[lab() for _ in range(6)] # places 7, 8, 1: picture, its pen, its data
num(0); w(0xd6,i); here(L[0]); w(0xd5,i); num(NPIC); w(0xa2,L[1]); w(0xd5,i); num(1); w(0x60); stat('res'); w(0x3a,1,0x19,1); virt('short'); w(0xd6,wd,0x19,1); virt('short'); w(0xd6,ht,0xd5,wd,0xd5,ht); stat('new'); w(0x3a,7,0x19,7); virt('graphics'); w(0x3a,8)
num(0); w(0xd6,y); here(L[2]); w(0xd5,y,0xd5,ht,0xa2,L[3]); num(0); w(0xd6,x); here(L[4]); w(0xd5,x,0xd5,wd,0xa2,L[5],0x19,8,0xd5,x,0xd5,y,0x19,1); virt('byte'); virt('point'); w(0x84,x,1,0xa7,L[4]); here(L[5]); w(0x84,y,1,0xa7,L[2])
here(L[3]); w(0x19,7); num(KEY); virt('key'); w(0xf3,fld(*PICS),0xd5,i,0x19,7,0x53,0x84,i,1,0xa7,L[0]); here(L[1])
w(0xf1,('O','main_'),0x2a); num(10); virt('timer'); w(0xb1); method('onInit',mh('onInit','()V'),1,0,9)
# ---- the class block: head, tables, then the methods, each with its numbers behind it
used=sorted({LIB[k[1]] for md in methods for _,k in md[6] if k[0]=='M'}); crefs=[SELF,14,1,2,6]
b=bytearray(0x30); at={}
def table(n,size):
    while len(b)&3: b.append(0)
    p=len(b); b.extend(struct.pack('<2H',n,0)); q=len(b); b.extend(bytes(n*size)); return p,q
CR,q=table(len(crefs),4)
for i,c in enumerate(crefs): struct.pack_into('<I',b,q+4*i,c); at['C',c]=q+4*i
FT,q=table(len(fields),12)
for i,(n,(p,t)) in enumerate(fields.items()): struct.pack_into('<I3H',b,q+12*i,mh(n,'I' if t==RINT else '[S' if t==RSHORTS else 'Lexen/Object;'),9,t,p); at['F',n]=q+12*i
MT,mq=table(len(methods),12)
for i,md in enumerate(methods): at['O',md[0]]=mq+12*i
MR,q=table(len(used),8)
for i,(c,h,n) in enumerate(used): struct.pack_into('<I2H',b,q+8*i,h,n,at['C',c]); at['M',(c,h,n)]=q+8*i
assert len({md[1] for md in methods})==len(methods) and len({mh(n,'') for n in fields})==len(fields)
for i,(key,h,fl,na,nl,cd,fx,lb) in enumerate(methods):
    while len(b)&3: b.append(0)
    o=len(b); struct.pack_into('<I3H',b,mq+12*i,h,fl,na,o); b+=struct.pack('<3H',24,nl,0); s=len(b); b+=cd; pool={}
    while len(b)&3: b.append(0)
    for p,k in fx:
        if k[0]=='K':
            if k[1] not in pool: pool[k[1]]=len(b); b+=struct.pack('<i',k[1])
            v=pool[k[1]]
        else: v=s+lb[k] if k[0]=='L' else at['M',LIB[k[1]]] if k[0]=='M' else at[k]
        struct.pack_into('<H',b,s+p,v)
while len(b)&3: b.append(0)
assert len(b)<65536,len(b)
struct.pack_into('<4s2H3I',b,0,b'4CVP',len(b),0x100,0x27dd,zlib.crc32(CLASS.encode()),0)
struct.pack_into('<13H',b,0x14,0xb1,0,len(fields),0,0,FT,MT,CR,0,MR,at['C',14],0,at['O','<init>'])
# ---- the file
res=[(0x0e,T0)]+[(0x0e,p) for p in media]+[(4,t) for t in tunes]; res=[(t,d+bytes(-len(d)&3)) for t,d in res]; n=len(res)
head=b'NEXE'+struct.pack('<I6H',0x80,512,8192,1024,12288,2048,24576)+CLASS.encode().ljust(32,b'\0')+struct.pack('<I',n); types=bytes(t for t,_ in res); types+=bytes(-n&3); pos=len(head)+4*(n+1)+len(types); offs=[]
for _,d in res: offs.append(pos); pos+=len(d)
offs.append(pos); data=head+struct.pack(f'<{n+1}I',*offs)+types+b''.join(d for _,d in res)+bytes(b)
open(OUT,'wb').write(data); print(f"{len(b)} bytes of program, {len(methods)} functions, {len(fields)} names, {NPIC} pictures, 4 tunes, {len(data)} bytes")
