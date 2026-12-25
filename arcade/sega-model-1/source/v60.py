# v60.py OUT.bin OUT.map CODEBASE RAMBASE a.s b.s .. : there is no C compiler for the NEC V60, so the C code is compiled for RISC-V (32 registers, too) and this program
# turns the text of that into V60 code: it picks the instructions, folds memory operands into them, assembles and links. Own work.
import sys,re,struct
OPS={ # name: opcode, subcode, bytes of the source, bytes of the target, 'w' only writes its target, 'm' changes it
'MOV.B':(0x09,None,1,1,'w'),'MOV.H':(0x1b,None,2,2,'w'),'MOV.W':(0x2d,None,4,4,'w'),'MOV.D':(0x3f,None,8,8,'w'),
'MOVSBW':(0x0c,None,1,4,'w'),'MOVZBW':(0x0d,None,1,4,'w'),'MOVSHW':(0x1c,None,2,4,'w'),'MOVZHW':(0x1d,None,2,4,'w'),
'MOVEA.B':(0x40,None,1,4,'w'),'MOVEA.H':(0x42,None,2,4,'w'),'MOVEA.W':(0x44,None,4,4,'w'),
'NOT.W':(0x3c,None,4,4,'w'),'NEG.W':(0x3d,None,4,4,'w'),
'ADD.W':(0x84,None,4,4,'m'),'SUB.W':(0xac,None,4,4,'m'),'MUL.W':(0x85,None,4,4,'m'),'DIV.W':(0xa5,None,4,4,'m'),'DIVU.W':(0xb5,None,4,4,'m'),'REM.W':(0x54,None,4,4,'m'),'REMU.W':(0x55,None,4,4,'m'),
'MULX':(0x86,None,4,8,'m'),'MULUX':(0x96,None,4,8,'m'),
'AND.W':(0xa4,None,4,4,'m'),'OR.W':(0x8c,None,4,4,'m'),'XOR.W':(0xb4,None,4,4,'m'),'SHL.W':(0xad,None,1,4,'m'),'SHA.W':(0xbd,None,1,4,'m'),'ROT.W':(0x8d,None,1,4,'m'),
'CVT.WS':(0x5f,0,4,4,'w'),'CVT.SW':(0x5f,1,4,4,'w'),'NEGF':(0x5c,9,4,4,'w'),'ABSF':(0x5c,10,4,4,'w'),'ADDF':(0x5c,0x18,4,4,'m'),'SUBF':(0x5c,0x19,4,4,'m'),'MULF':(0x5c,0x1a,4,4,'m'),'DIVF':(0x5c,0x1b,4,4,'m'),
'CMP.W':(0xbc,None,4,4,'c'),'CMPF':(0x5c,0,4,4,'c')}
COMM={'ADD.W','MUL.W','AND.W','OR.W','XOR.W','ADDF','MULF'}
CC={'V':0,'NV':1,'LTU':2,'GEU':3,'EQ':4,'NE':5,'LEU':6,'GTU':7,'N':8,'P':9,'LT':12,'GE':13,'LE':14,'GT':15}
SETS={'ADD.W','SUB.W','AND.W','OR.W','XOR.W','SHL.W','SHA.W','DIV.W','DIVU.W','REM.W','REMU.W','NOT.W'}
NAMES={'zero':0,'ra':1,'sp':2,'gp':3,'tp':4,'t0':5,'t1':6,'t2':7,'s0':8,'fp':8,'s1':9,**{'a%d'%i:10+i for i in range(8)},**{'s%d'%i:16+i for i in range(2,12)},**{'t%d'%i:25+i for i in range(3,7)}}
MAP=list(range(32)); MAP[2]=31; MAP[31]=2; MAP[1]=3; SP=31; T0,T1=0,1 # those two are for this program alone
SAVED={8,9,*range(18,28)}; ARGS=set(range(10,18)); CLOB={0,1,2,3,4,5,6,7,*range(10,18),28,29,30}
R=lambda n:('r',n)
class I:
    __slots__=('op','s','d','cc','lab','cmp','line')
    def __init__(s,op,a=None,b=None,cc=None,lab=None,cmp=None): s.op,s.s,s.d,s.cc,s.lab,s.cmp=op,a,b,cc,lab,cmp
    def __repr__(s): return ' '.join(str(x) for x in (s.op,s.s,s.d,s.cc,s.lab,s.cmp) if x is not None)
def oregs(o): return {x for x in o[1:3] if x is not None} if o[0]=='m' else {o[1]} if o[0] in 'rp' else set()
livein={}
def uses(i):
    o=i.op
    if o in OPS:
        u=oregs(i.s)|(oregs(i.d) if i.d[0]!='r' or OPS[o][4]!='w' else set()); return u
    if o in('bcc','setcc'): return oregs(i.s)|oregs(i.d)
    if o in('call','tail'): return livein.get(i.lab,ARGS)|{SP}|(SAVED if o=='tail' else set())
    if o=='jsr': return ARGS|{SP}|oregs(i.s)
    if o=='jmp': return ARGS|{SP}|SAVED|oregs(i.s)
    if o=='rsr': return {10,SP}|SAVED
    if o=='dbr': return {i.d[1]}
    if o=='movc': return oregs(i.s)|oregs(i.d)|{i.lab}
    if o=='pushm': return set(i.s)|{SP}
    if o=='popm': return {SP}
    return set()
def defs(i):
    o=i.op
    if o in OPS:
        d=set()
        if i.d[0]=='r' and OPS[o][4]!='c': d={i.d[1]}|({i.d[1]+1} if OPS[o][3]==8 else set())
        for x in(i.s,i.d):
            if x[0]=='p': d=d|{x[1]}
        return d
    if o=='setcc': return {i.lab}
    if o in('call','jsr'): return CLOB
    if o=='dbr': return {i.d[1]}
    if o=='movc': return {27,28}
    if o=='pushm': return {SP}
    if o=='popm': return set(i.s)|{SP}
    return set()
def memread(i): return i.op in('call','jsr','movc','tail','jmp','popm') or any(x is not None and x[0] in 'mp' and not i.op.startswith('MOVEA') for x in(i.s if isinstance(i.s,tuple) else None,i.d))
def memwrite(i): return i.op in('call','jsr','movc','tail','jmp','pushm','raw','bytes') or (i.op in OPS and OPS[i.op][4]!='c' and i.d[0] in 'mp')
ENDS={'bcc','br','rsr','tail','jmp','dbr'}
# ---- reading the text of the compiler
class Fn:
    def __init__(s,n): s.name=n; s.code=[]; s.frame=0
class Sect: pass
fns=[]; data={'ro':[],'rw':[],'bss':[]}; labels={}
def num(t):
    try: return int(t,0)
    except ValueError: return None
own=set() # names that only one file knows
def nm(s,pre): return pre+s if s.startswith('.L') or (pre,s) in own else s
def symoff(t,pre):
    m=re.match(r'^([.\w$]+)([+-]\d+)?$',t); s=m.group(1); return nm(s,pre),int(m.group(2) or 0)
def unesc(s):
    o=bytearray(); i=0
    while i<len(s):
        c=s[i]
        if c!='\\': o.append(ord(c)); i+=1; continue
        c=s[i+1]
        if c in '01234567':
            m=re.match(r'[0-7]{1,3}',s[i+1:]); o.append(int(m.group(0),8)&255); i+=1+len(m.group(0))
        else: o.append({'n':10,'t':9,'\\':92,'"':34,'b':8,'f':12,'r':13}[c]); i+=2
    return bytes(o)
def parse(path,k):
    pre='%d'%k; sect='text'; fn=None; app=False; txt=open(path).read(); g=set(re.findall(r'\.globl\s+([\w$.]+)',txt)); own.update((pre,n) for n in re.findall(r'^([\w$][.\w$]*):',txt,re.M)+re.findall(r'\.local\s+([\w$.]+)',txt) if n not in g)
    for line in open(path):
        l=line.strip()
        if l=='#APP': app=True; continue
        if l=='#NO_APP': app=False; continue
        l=l.split('#')[0].strip() if '"' not in l else l
        if not l or l[0]=='#': continue
        m=re.match(r'^([.\w$]+):$',l)
        if m:
            n=nm(m.group(1),pre)
            if sect=='text':
                if '.L' in n:
                    if fn: fn.code.append(('L',n))
                else: fn=Fn(n); fns.append(fn)
            else: data[sect].append(('L',n))
            continue
        p=l.split(None,1); o=p[0]; a=p[1] if len(p)>1 else ''
        if o[0]=='.':
            if o in('.text',): sect='text'
            elif o in('.data',): sect='rw'
            elif o=='.bss': sect='bss'
            elif o=='.section': s=a.split(',')[0]; sect='text' if s.startswith('.text') else 'ro' if 'rodata' in s else 'bss' if 'bss' in s else 'rw' if 'data' in s else 'no'; data.setdefault('no',[])
            elif o=='.comm': n,z,q=a.split(','); data['bss']+=[('A',int(q)),('L',nm(n,pre)),('Z',int(z))]
            elif sect=='text': 
                if o in('.word','.half','.byte'): raise SystemExit('data in the code')
            elif o in('.word','.half','.byte'):
                z={'.word':4,'.half':2,'.byte':1}[o]
                for t in a.split(','):
                    v=num(t.strip()); data[sect].append(('D',z,v&(1<<8*z)-1) if v is not None else ('S',*symoff(t.strip(),pre)))
            elif o in('.string','.ascii'): b=unesc(a[a.index('"')+1:a.rindex('"')]); data[sect].append(('B',b+(b'\0' if o=='.string' else b'')))
            elif o=='.zero': data[sect].append(('Z',num(a.split(',')[0])))
            elif o=='.align': data[sect].append(('A',1<<num(a)))
            elif o in('.set','.lcomm'): raise SystemExit(l)
            continue
        fn.code.append((o,[x.strip() for x in a.split(',')],app,pre))
# ---- choosing the instructions
def lower(fn):
    out=[]; E=lambda *a,**k:out.append(I(*a,**k))
    def r(t): return MAP[NAMES[t]]
    def v(t):
        n=r(t); return ('i',0,None) if NAMES[t]==0 else R(n)
    sizes=[-num(c[1][2]) for c in fn.code if c[0]=='addi' and c[1][0]=='sp' and c[1][1]=='sp' and num(c[1][2])<0]; F=sizes[0] if sizes else 0; fn.frame=F
    def mem(t,pre):
        m=re.match(r'^(-?\w+)?\((\w+)\)$',t)
        if m:
            b=r(m.group(2)); d=num(m.group(1) or '0')
            if b==SP and d>=F: d+=4 # what the caller laid there lies behind the way back
            if NAMES[m.group(2)]==0: return ('m',None,None,d,None)
            return ('m',b,None,d,None)
        s,o=symoff(t,pre); return ('m',None,None,o,s)
    def two(op,d,a,b): # d = a op b
        if d==0: return
        if a==R(d): E(op,b,a)
        elif b==R(d):
            if op in COMM: E(op,a,b)
            elif op=='SUB.W': E(op,a,b); E('NEG.W',b,b)
            elif op=='SUBF': E(op,a,b); E('NEGF',b,b)
            else: E('MOV.W',a,R(T0)); E(op,b,R(T0)); E('MOV.W',R(T0),b)
        else:
            if op=='ADD.W' and a[0]=='r' and b[0]=='r': E('MOVEA.B',('m',b[1],a[1],0,None),R(d)); return
            if op in COMM and a[0]=='i' and b[0]!='i': a,b=b,a
            E('MOV.W',a,R(d)); E(op,b,R(d))
    A2={'add':'ADD.W','sub':'SUB.W','and':'AND.W','or':'OR.W','xor':'XOR.W','mul':'MUL.W','div':'DIV.W','divu':'DIVU.W','rem':'REM.W','remu':'REMU.W','fadd.s':'ADDF','fsub.s':'SUBF','fmul.s':'MULF','fdiv.s':'DIVF'}
    BR={'beq':('EQ',0),'bne':('NE',0),'blt':('LT',0),'bge':('GE',0),'bgt':('GT',0),'ble':('LE',0),'bltu':('LTU',0),'bgeu':('GEU',0),'bgtu':('GTU',0),'bleu':('LEU',0)}
    way=None # where the way back is kept; the V60 does that by itself
    for c in fn.code:
        if c[0]=='L' or c[0] in BR: break
        if c[0]=='sw' and c[1][0]=='ra' and c[1][1].endswith('(sp)'): way=c[1][1]; break
    for c in fn.code:
        if c[0]=='L': out.append(I('label',lab=c[1])); continue
        o,a,app,pre=c; L=lambda t:nm(t,pre)
        if app:
            if o=='movch': E('movc',('m',r(a[0]),None,0,None),('m',r(a[1]),None,0,None),lab=r(a[2])); continue
            if o=='outb': E('raw',v(a[0]),('m',None,None,num(a[1]),None),cc='MOV.B'); continue
            if o=='outh': E('raw',v(a[0]),('m',None,None,num(a[1]),None),cc='MOV.H'); continue
            if o=='outw': E('raw',v(a[0]),('m',None,None,num(a[1]),None),cc='MOV.W'); continue
            if o=='ints': out.append(I('bytes',b'\x13\x80\xf4\0\0\4\0\xf4\0\0\4\0')); continue # interrupts are let in
            raise SystemExit('own code? '+o)
        if o=='nop': continue
        if o in('li','lla','la','lui'):
            if o=='li': E('MOV.W',('i',num(a[1])&0xffffffff,None),R(r(a[0])))
            elif o=='lui': E('MOV.W',('i',num(a[1])<<12&0xffffffff,None),R(r(a[0])))
            else: s,f=symoff(a[1],pre); E('MOV.W',('i',f,s),R(r(a[0])))
        elif o in('mv','fmv.s'): E('MOV.W',v(a[1]),R(r(a[0])))
        elif o in('lw','lh','lhu','lb','lbu'):
            if a[0]=='ra' and a[1]==way: continue
            E({'lw':'MOV.W','lh':'MOVSHW','lhu':'MOVZHW','lb':'MOVSBW','lbu':'MOVZBW'}[o],mem(a[1],pre),R(r(a[0])))
        elif o in('sw','sh','sb'):
            if a[0]=='ra' and a[1]==way: continue
            E({'sw':'MOV.W','sh':'MOV.H','sb':'MOV.B'}[o],v(a[0]),mem(a[1],pre))
        elif o=='addi':
            d,s,n=r(a[0]),v(a[1]),num(a[2])
            if s[0]=='i': E('MOV.W',('i',n&0xffffffff,None),R(d))
            elif s==R(d): E('ADD.W',('i',n&0xffffffff,None),s)
            else: E('MOVEA.B',('m',s[1],None,n,None),R(d))
        elif o in A2: two(A2[o],r(a[0]),v(a[1]),v(a[2]))
        elif o in('andi','ori','xori'):
            n=num(a[2])
            if o=='andi' and n==255 and a[0]==a[1]: E('MOVZBW',v(a[1]),R(r(a[0])))
            elif o=='andi' and n==255: E('MOVZBW',v(a[1]),R(r(a[0])))
            else: two({'andi':'AND.W','ori':'OR.W','xori':'XOR.W'}[o],r(a[0]),v(a[1]),('i',n&0xffffffff,None))
        elif o in('rol','ror'):
            E('MOV.W',v(a[2]),R(T1)); E('AND.W',('i',31,None),R(T1))
            if o=='ror': E('NEG.W',R(T1),R(T1))
            E('MOV.W',v(a[1]),R(T0)); E('ROT.W',R(T1),R(T0)); E('MOV.W',R(T0),R(r(a[0])))
        elif o in('andn','orn'):
            E('NOT.W',v(a[2]),R(T0)); d=r(a[0])
            if v(a[1])!=R(d): E('MOV.W',v(a[1]),R(d))
            E('AND.W' if o=='andn' else 'OR.W',R(T0),R(d))
        elif o in('slli','srli','srai','rori'):
            n=num(a[2])
            if o=='slli' and n in(1,2) and a[0]!=a[1]: E({1:'MOVEA.H',2:'MOVEA.W'}[n],('m',None,r(a[1]),0,None),R(r(a[0])))
            else: two({'slli':'SHL.W','srli':'SHL.W','srai':'SHA.W','rori':'ROT.W'}[o],r(a[0]),v(a[1]),('i',(n if o=='slli' else -n)&255,None))
        elif o in('sll','srl','sra'):
            w='SHA.W' if o=='sra' else 'SHL.W'; E('MOV.W',v(a[2]),R(T1)); E('AND.W',('i',31,None),R(T1))
            if o!='sll': E('NEG.W',R(T1),R(T1))
            d=r(a[0]); 
            if a[0]==a[2] and a[0]!=a[1]: E('MOV.W',v(a[1]),R(T0)); E(w,R(T1),R(T0)); E('MOV.W',R(T0),R(d))
            else: two(w,d,v(a[1]),R(T1))
        elif o in('sh1add','sh2add'):
            i,b=v(a[1]),v(a[2])
            E({'sh1add':'MOVEA.H','sh2add':'MOVEA.W'}[o],('m',b[1] if b[0]=='r' else None,i[1],0,None),R(r(a[0])))
        elif o=='sh3add': E('MOV.W',v(a[1]),R(T0)); E('SHL.W',('i',1,None),R(T0)); E('MOVEA.W',('m',r(a[2]),T0,0,None),R(r(a[0])))
        elif o in('neg','not'): E('NEG.W' if o=='neg' else 'NOT.W',v(a[1]),R(r(a[0])))
        elif o in('sext.h','sext.b','zext.h','zext.b'): E({'sext.h':'MOVSHW','sext.b':'MOVSBW','zext.h':'MOVZHW','zext.b':'MOVZBW'}[o],v(a[1]),R(r(a[0])))
        elif o in('fneg.s','fabs.s'): E('NEGF' if o=='fneg.s' else 'ABSF',v(a[1]),R(r(a[0])))
        elif o=='fcvt.w.s': 
            if a[2:]!=['rtz']: raise SystemExit('rounding '+str(a))
            E('CVT.SW',v(a[1]),R(r(a[0])))
        elif o=='fcvt.s.w': E('CVT.WS',v(a[1]),R(r(a[0])))
        elif o in('min','max','minu','maxu'):
            d,x,y=r(a[0]),v(a[1]),v(a[2])
            if y==R(d): x,y=y,x
            if x!=R(d): E('MOV.W',x,R(d))
            n='%s.Lm%d'%(fn.name,len(out)); E('bcc',y,R(d),cc={'min':'LE','max':'GE','minu':'LEU','maxu':'GEU'}[o],lab=n,cmp='CMP.W'); E('MOV.W',y,R(d)); out.append(I('label',lab=n))
        elif o in('slt','sltu','slti','sltiu','sgt','sgtu','seqz','snez','sltz','sgtz'):
            d=r(a[0]); x=v(a[1]); y=v(a[2]) if o in('slt','sltu','sgt','sgtu') else ('i',num(a[2])&0xffffffff,None) if len(a)>2 else ('i',0,None)
            cc={'slt':'LT','slti':'LT','sltu':'LTU','sltiu':'LTU','sgt':'GT','sgtu':'GTU','seqz':'EQ','snez':'NE','sltz':'LT','sgtz':'GT'}[o]; E('setcc',y,x,cc=cc,lab=d,cmp='CMP.W')
        elif o in('flt.s','fle.s','fgt.s','fge.s','feq.s'): E('setcc',v(a[2]),v(a[1]),cc={'flt.s':'LT','fle.s':'LE','fgt.s':'GT','fge.s':'GE','feq.s':'EQ'}[o],lab=r(a[0]),cmp='CMPF')
        elif o in BR: E('bcc',v(a[1]),v(a[0]),cc=BR[o][0],lab=L(a[2]),cmp='CMP.W')
        elif o in('beqz','bnez','bltz','bgez','blez','bgtz'): E('bcc',('i',0,None),v(a[0]),cc={'beqz':'EQ','bnez':'NE','bltz':'LT','bgez':'GE','blez':'LE','bgtz':'GT'}[o],lab=L(a[1]),cmp='CMP.W')
        elif o=='j': E('br',lab=L(a[0]))
        elif o=='call': E('call',lab=L(a[0]))
        elif o=='tail': E('tail',lab=L(a[0]))
        elif o=='ret': E('rsr')
        elif o=='jalr' and len(a)==1: E('jsr',R(r(a[0])))
        elif o=='jr': E('rsr') if a[0]=='ra' else E('jmp',R(r(a[0])))
        elif o in('mulh','mulhu'):
            E('MOV.W',v(a[1]),R(T0)); E('MULX' if o=='mulh' else 'MULUX',v(a[2]),R(T0)); E('MOV.W',R(T1),R(r(a[0])))
        else: raise SystemExit('unknown: %s %s in %s'%(o,a,fn.name))
    out=[i for i in out if not(i.op in OPS and i.d==R(0) and OPS[i.op][4]=='w' and False)]
    # saving registers: all at once
    ent=0
    while ent<len(out) and out[ent].op not in ENDS|{'label'}: ent+=1
    sv={}
    for i in out[:ent+1]:
        if i.op=='MOV.W' and i.s[0]=='r' and i.s[1] in SAVED and i.d[0]=='m' and i.d[1]==SP and i.s[1] not in sv: sv[i.s[1]]=i.d[3]
    if F:
        keep=[]; seen=set(); K=4*len(sv); low=min(sv.values()) if sv else F
        if any(o<F-K-4 for o in sv.values()): raise SystemExit('saved registers of '+fn.name)
        for n,i in enumerate(out):
            if n<=ent and i.op=='MOV.W' and i.s[0]=='r' and i.d[0]=='m' and i.d[1]==SP and sv.get(i.s[1])==i.d[3] and i.s[1] not in seen: seen.add(i.s[1]); continue
            if i.op=='ADD.W' and i.d==R(SP): continue
            if i.op=='MOV.W' and i.d[0]=='r' and i.s[0]=='m' and i.s[1]==SP and i.d[1] in sv and sv[i.d[1]]==i.s[3]: continue
            if i.op in('rsr','tail','jmp'):
                if F-K: keep.append(I('ADD.W',('i',F-K,None),R(SP)))
                if sv: keep.append(I('popm',tuple(sorted(sv))))
            keep.append(i)
        h=[]
        if sv: h.append(I('pushm',tuple(sorted(sv))))
        if F-K: h.append(I('ADD.W',('i',(K-F)&0xffffffff,None),R(SP)))
        out=h+keep
    return out
# ---- blocks and which registers are still needed
def blocks(code):
    B=[]; cur=[]; names={}
    for i in code:
        if i.op=='label':
            if cur: B.append(cur); cur=[]
            names[i.lab]=len(B); cur.append(i)
            # several labels in a row
            continue
        if cur and cur[-1].op in ENDS: B.append(cur); cur=[]
        cur.append(i)
    if cur: B.append(cur)
    names={}
    for n,b in enumerate(B):
        for i in b:
            if i.op=='label': names[i.lab]=n
    S=[]
    for n,b in enumerate(B):
        l=b[-1]; s=[]
        if l.op in('bcc','dbr'): s=[names[l.lab],n+1]
        elif l.op=='br': s=[names[l.lab]]
        elif l.op in('rsr','tail','jmp'): s=[]
        else: s=[n+1]
        S.append([x for x in s if x<len(B)])
    return B,S
def liveness(B,S):
    U=[];D=[]
    for b in B:
        u=set();d=set()
        for i in b: u|=uses(i)-d; d|=defs(i)
        U.append(u);D.append(d)
    LI=[set() for _ in B]; LO=[set() for _ in B]; ch=True
    while ch:
        ch=False
        for n in range(len(B)-1,-1,-1):
            o=set().union(*[LI[s] for s in S[n]]) if S[n] else set(); i=U[n]|(o-D[n])
            if o!=LO[n] or i!=LI[n]: LO[n],LI[n],ch=o,i,True
    return LI,LO
def subst(o,t,X): # an address made of t becomes one made of what t is
    if o[0]!='m': return None
    _,b,x,d,s=o
    if X[0]=='i':
        if b==t and x!=t and not(X[2] and s): return ('m',None,x,(d+X[1])&0xffffffff if not X[2] else d+X[1],X[2] or s)
        return None
    if X[0]=='r': return ('m',X[1] if b==t else b,X[1] if x==t else x,d,s)
def optimise(B,LO):
    hit=0
    for n,b in enumerate(B):
        # needed after each place
        live=set(LO[n]); after=[None]*len(b)
        for k in range(len(b)-1,-1,-1): after[k]=set(live); live=(live-defs(b[k]))|uses(b[k])
        k=0
        while k<len(b):
            i=b[k]
            # not needed at all
            if (i.op in OPS and i.d[0]=='r' and OPS[i.op][4]!='c' and 'p' not in(i.s[0],) and not(defs(i)&after[k])) or (i.op=='setcc' and i.lab not in after[k]) or (i.op=='MOV.W' and i.s==i.d): b[k]=I('nothing'); hit+=1; k+=1; continue
            if i.op in('MOV.W','MOVEA.B','MOVEA.H','MOVEA.W') and i.d[0]=='r' and i.d[1]!=SP and not(i.d[1] in oregs(i.s)):
                t=i.d[1]; X=i.s; ea=i.op!='MOV.W'; XR=oregs(X); wrote=False; j=k+1
                while j<len(b):
                    q=b[j]
                    if t in uses(q):
                        new=None; pos=OPS[q.op] if q.op in OPS else None; cm=q.op in('bcc','setcc')
                        if not ea and X[0] in 'ir':
                            for f in('s','d'):
                                o=getattr(q,f)
                                if not isinstance(o,tuple) or q.op in('pushm','popm','call'): continue
                                if o==R(t):
                                    if q.op in('jsr','jmp') : continue
                                    if (f=='s' and (pos or cm or q.op=='raw')) or (f=='d' and cm):
                                        if pos and pos[2]==8: continue
                                        if cm and X[0]=='i' and (q.d if f=='s' else q.s)[0]=='i': continue
                                        x=X if X[0]=='r' or X[2] or not pos or pos[2]==4 else ('i',X[1]&(1<<8*pos[2])-1,None)
                                        setattr(q,f,x); new=1
                                elif o[0]=='m' and t in o[1:3]:
                                    x=subst(o,t,X)
                                    if x: setattr(q,f,x); new=1
                        elif ea:
                            for f in('s','d'):
                                o=getattr(q,f)
                                if isinstance(o,tuple) and o and o[0]=='m' and o[1]==t and o[2]!=t and not(o[4] and X[4]):
                                    if X[2] is None: setattr(q,f,('m',X[1],o[2],o[3]+X[3],o[4] or X[4])); new=1
                                    elif o[2] is None and pos and {'MOVEA.B':1,'MOVEA.H':2,'MOVEA.W':4}[i.op]==(pos[2] if f=='s' else pos[3]) : setattr(q,f,('m',X[1],X[2],o[3]+X[3],o[4] or X[4])); new=1
                        elif X[0]=='m' and not wrote and t not in after[j]|defs(q) and ((pos and pos[2]==4 and q.s==R(t) and t not in oregs(q.d) and not q.op.startswith('MOVEA')) or (cm and (q.s==R(t))!=(q.d==R(t)))):
                            if q.s==R(t): q.s=X
                            else: q.d=X
                            new=1
                        if new:
                            hit+=1; live=set(LO[n])
                            for z in range(len(b)-1,-1,-1): after[z]=set(live); live=(live-defs(b[z]))|uses(b[z])
                    if t in defs(q) or XR&defs(q) or q.op in ENDS: break
                    if memwrite(q): wrote=True
                    if X[0]=='m' and not ea and (wrote or t in uses(q)): break
                    j+=1
            # t is made out of itself and used once: put it right there
            if i.op in('MOV.W','MOVEA.B','MOVEA.H','MOVEA.W') and i.d[0]=='r' and i.d[1]!=SP and (i.d[1] in oregs(i.s) or i.s[0]=='p') and i.s[0] in 'mp':
                t=i.d[1]; X=i.s; ea=i.op!='MOV.W'; XR=oregs(X); j=k+1; ok=False
                while j<len(b):
                    q=b[j]
                    if t in uses(q): ok=t not in after[j] or t in defs(q); break
                    if XR&(defs(q)|(uses(q) if X[0]=='p' else set())) or q.op in ENDS or q.op=='label' or (not ea and memwrite(q)): break
                    j+=1
                if ok:
                    new=None; pos=OPS[q.op] if q.op in OPS else None; cm=q.op in('bcc','setcc')
                    if ea:
                        f=[f for f in('s','d') if isinstance(getattr(q,f),tuple) and pos and t in oregs(getattr(q,f))]
                        if len(f)==1:
                            f=f[0]; o=getattr(q,f)
                            if o[0]=='m' and o[1]==t and o[2] is None and not(o[4] and X[4]) and not(f=='s' and q.d==R(t) and pos[4]!='w') and {'MOVEA.B':1,'MOVEA.H':2,'MOVEA.W':4}[i.op]==pos[2 if f=='s' else 3]: setattr(q,f,('m',X[1],X[2],o[3]+X[3],o[4] or X[4])); new=1
                    elif (pos and pos[2]==4 and q.s==R(t) and t not in oregs(q.d) and not q.op.startswith('MOVEA') and not(X[0]=='p' and X[1] in oregs(q.d))) or (pos and pos[4]=='w' and pos[2]==4 and q.s==R(t) and q.d==R(t)) or (cm and (q.s==R(t))!=(q.d==R(t)) and t not in (oregs(q.s) if q.s!=R(t) else oregs(q.d)) and X[0]!='p'):
                        if q.s==R(t): q.s=X
                        else: q.d=X
                        new=1
                    if new:
                        b[k]=I('nothing'); hit+=1; live=set(LO[n])
                        for z in range(len(b)-1,-1,-1): after[z]=set(live); live=(live-defs(b[z]))|uses(b[z])
                        k+=1; continue
            # t = .. ; then t goes to memory and is done with
            if i.op=='MOV.W' and i.s[0]=='r' and i.d[0]=='m' and i.s[1] not in after[k] and i.s[1] not in oregs(i.d):
                t=i.s[1]; M=i.d; j=k-1; ok=True; bad=set()
                while j>=0:
                    q=b[j]
                    if t in defs(q): break
                    if t in uses(q) or memwrite(q) or memread(q) or defs(q)&oregs(M) or q.op in('call','jsr','raw','label'): ok=False; break
                    bad|=defs(q); j-=1
                if ok and j>=0 and q.op in OPS and q.d==R(t) and not(oregs(q.s)&bad) and q.s[0]!='p' and OPS[q.op][3]==4 and not(oregs(q.s)&{t}):
                    if OPS[q.op][4]=='w' and q.op!='MOV.W': b[k]=I(q.op,q.s,M); b[j]=I('nothing'); hit+=1
                    elif OPS[q.op][4]=='m' and q.s[0]!='m':
                        h=j-1; bad2=set(bad); ok=True
                        while h>=0:
                            p=b[h]
                            if t in defs(p): break
                            if t in uses(p) or memwrite(p) or defs(p)&oregs(M) or p.op in('call','jsr','raw','label'): ok=False; break
                            bad2|=defs(p); h-=1
                        if ok and h>=0 and p.op=='MOV.W' and p.d==R(t) and not(oregs(q.s)&bad2):
                            if p.s==M: b[k]=I(q.op,q.s,M); b[j]=I('nothing'); b[h]=I('nothing'); hit+=1
                            elif p.s[0] in 'ri' and not(oregs(p.s)&bad2) and not any(memread(z) for z in b[h:k]): b[j]=I('nothing'); b[h]=I('MOV.W',p.s,M); b[k]=I(q.op,q.s,M); hit+=1
            # comparing and going on
            if i.op=='bcc' and i.cmp=='CMP.W' and i.s==('i',0,None) and i.d[0]=='r':
                t=i.d[1]; j=k-1; bad=set()
                while j>=0:
                    q=b[j]
                    if t in defs(q): break
                    bad|=defs(q); 
                    if memwrite(q) or q.op=='label': j=-1; break
                    j-=1
                if j>=0 and q.op=='setcc' and i.cc in('NE','EQ') and t not in after[k] and not((oregs(q.s)|oregs(q.d))&bad):
                    INV={'LT':'GE','GE':'LT','LE':'GT','GT':'LE','EQ':'NE','NE':'EQ','LTU':'GEU','GEU':'LTU','LEU':'GTU','GTU':'LEU'}
                    b[k]=I('bcc',q.s,q.d,cc=q.cc if i.cc=='NE' else INV[q.cc],lab=i.lab,cmp=q.cmp); hit+=1
                    if not any(t in uses(z) for z in b[j+1:k]): b[j]=I('nothing')
                elif j>=0 and q.op=='ADD.W' and q.s==('i',0xffffffff,None) and i.cc=='NE' and not any(t in uses(z) for z in b[j+1:k]): b[j]=I('nothing'); b[k]=I('dbr',None,R(t),lab=i.lab); hit+=1
                elif j>=0 and q.op in SETS and i.cc in('EQ','NE','LT','GE') and all(z.op=='nothing' for z in b[j+1:k]): b[k]=I('bcc',i.s,i.d,cc={'LT':'N','GE':'P'}.get(i.cc,i.cc),lab=i.lab,cmp='none'); hit+=1
            # moving a pointer on
            if i.op=='ADD.W' and i.s[0]=='i' and i.s[2] is None and i.d[0]=='r' and i.d[1]!=SP and i.s[1] in(1,2,4):
                p=i.d[1]; z=i.s[1]
                def way(rng,off):
                    for j in rng:
                        q=b[j]
                        if q.op=='nothing': continue
                        if p in uses(q)|defs(q):
                            if q.op not in OPS or q.op.startswith('MOVEA'): return None
                            c=[f for f in('s','d') if p in oregs(getattr(q,f))]
                            if len(c)==1 and getattr(q,c[0])==('m',p,None,off,None) and OPS[q.op][2 if c[0]=='s' else 3]==z: return j,c[0]
                            return None
                        if q.op in ENDS or q.op=='label' or q.op=='call': return None
                w=way(range(k-1,-1,-1),0) or way(range(k+1,len(b)),-z)
                if w: setattr(b[w[0]],w[1],('p',p)); b[k]=I('nothing'); hit+=1
            k+=1
        c=[i for i in b if i.op!='nothing']
        # two words at once
        k=0
        while k+1<len(c):
            p,q=c[k],c[k+1]
            if p.op==q.op=='MOV.W' and all(o[0]=='m' for o in(p.s,p.d,q.s,q.d)):
                up=lambda o:(*o[:3],o[3]+4,o[4])
                if q.s==up(p.s) and q.d==up(p.d) and p.s[2] is None and p.d[2] is None: c[k]=I('MOV.D',p.s,p.d); del c[k+1]; hit+=1
            k+=1
        b[:]=c or [I('nothing')]
    return hit
# ---- writing the bytes
def s8(v): return -128<=v<128
def sx(v): v&=0xffffffff; return v-(1<<32) if v>>31 else v
def enc(o,z,sym):
    t=o[0]
    if t=='r': return 1,bytes([0x60|o[1]])
    if t=='p': return 1,bytes([0x80|o[1]])
    if t=='i':
        v=(o[1]+(sym(o[2]) if o[2] else 0))&(1<<8*z)-1
        if v<16: return 0,bytes([0xe0|v])
        return 0,bytes([0xf4])+v.to_bytes(z,'little')
    _,b,x,d,s=o; v=(d+(sym(s) if s else 0))&0xffffffff; e=sx(v); full=s is not None
    if x is None:
        if b is None: return 0,b'\xf3'+v.to_bytes(4,'little')
        if e==0 and not full: return 0,bytes([0x60|b])
        if s8(e) and not full: return 0,bytes([b])+(e&255).to_bytes(1,'little')
        if -32768<=e<32768 and not full: return 0,bytes([0x20|b])+(e&65535).to_bytes(2,'little')
        return 0,bytes([0x40|b])+v.to_bytes(4,'little')
    if b is None: return 1,bytes([0xc0|x,0xf3])+v.to_bytes(4,'little')
    if e==0 and not full: return 1,bytes([0xc0|x,0x60|b])
    if s8(e) and not full: return 1,bytes([0xc0|x,b,e&255])
    if -32768<=e<32768 and not full: return 1,bytes([0xc0|x,0x20|b])+(e&65535).to_bytes(2,'little')
    return 1,bytes([0xc0|x,0x40|b])+v.to_bytes(4,'little')
def op12(name,s,d,sym):
    c,sub,zs,zd,_=OPS[name]; m2,e2=enc(d,zd,sym)
    if name in('CMP.W','CMPF') and d[0]=='i': pass
    if sub is None and d[0]=='r': m1,e1=enc(s,zs,sym); return bytes([c,0x20|m1<<6|d[1]])+e1
    if sub is None and s[0]=='r': return bytes([c,m2<<6|s[1]])+e2
    m1,e1=enc(s,zs,sym); return bytes([c,0x80|m1<<6|m2<<5|(sub or 0)])+e1+e2
def emit(i,sym):
    o=i.op
    if o in OPS: return op12(o,i.s,i.d,sym)
    if o=='bytes': return i.s
    if o=='raw': return op12(i.cc,i.s,i.d,sym)
    if o=='cmp': return op12(i.cmp,i.s,i.d,sym)
    if o=='setf': return bytes([0x47,0x20|i.lab,0xe0|CC[i.cc]])
    if o=='rsr': return b'\xca'
    if o=='jsr': return bytes([0xe8,0x60|i.s[1]])
    if o=='jmp': return bytes([0xd6,0x60|i.s[1]])
    if o=='pushm': return b'\xec\xf4'+sum(1<<r for r in i.s).to_bytes(4,'little')
    if o=='popm': return b'\xe4\xf4'+sum(1<<r for r in i.s).to_bytes(4,'little')
    if o=='movc': m1,e1=enc(i.s,1,sym); m2,e2=enc(i.d,1,sym); L=bytes([0x80|i.lab]); return bytes([0x5a,m1<<6|m2<<5|8])+e1+L+e2+L
    raise SystemExit('emit '+o)
def expand(code):
    out=[]
    for i in code:
        if i.op=='nothing': continue
        if i.op=='bcc':
            if i.cmp!='none': out.append(I('cmp',i.s,i.d,cmp=i.cmp))
            out.append(I('b',cc=i.cc,lab=i.lab))
        elif i.op=='setcc':
            t=i.lab if i.lab not in oregs(i.s)|oregs(i.d) else T0; out+=[I('MOV.W',('i',0,None),R(t)),I('cmp',i.s,i.d,cmp=i.cmp),I('setf',cc=i.cc,lab=t)]
            if t!=i.lab: out.append(I('MOV.W',R(t),R(i.lab)))
        else: out.append(i)
    return out
def main():
    outbin,outmap,cb,rb=sys.argv[1],sys.argv[2],int(sys.argv[3],0),int(sys.argv[4],0)
    for k,f in enumerate(sys.argv[5:]): parse(f,k)
    al=[f.name for f in fns]+[d[1] for q in data.values() for d in q if d[0]=='L']
    for n in al:
        if al.count(n)>1: raise SystemExit('twice: '+n)
    low={f.name:lower(f) for f in fns}
    for f in fns: livein[f.name]=set(ARGS)
    for _ in range(6): # who needs which arguments
        ch=False
        for f in fns:
            B,S=blocks(low[f.name]); LI,LO=liveness(B,S); a=LI[0]&ARGS
            if a!=livein[f.name]: livein[f.name]=a; ch=True
        if not ch: break
    code=[]; total=0
    for f in fns:
        c=low[f.name]
        for _ in range(30):
            B,S=blocks(c); LI,LO=liveness(B,S); h=optimise(B,LO); c=[i for b in B for i in b if i.op!='nothing']
            if not h: break
        code.append(I('label',lab=f.name)); code+=expand(c)
    # unneeded jumps to the next line
    code=[i for n,i in enumerate(code) if not(i.op=='br' and n+1<len(code) and code[n+1].op=='label' and code[n+1].lab==i.lab)]
    sym={}; get=lambda s:sym[s] if s in sym else sys.exit('missing: '+s)
    def place(items,at,fill):
        out=bytearray(); a=at
        for d in items:
            if d[0]=='A': n=-a%d[1]; b=bytes(n)
            elif d[0]=='L': sym[d[1]]=a; continue
            elif d[0]=='D': b=d[2].to_bytes(d[1],'little')
            elif d[0]=='S': b=((sym[d[1]]+d[2])&0xffffffff).to_bytes(4,'little') if fill else bytes(4)
            elif d[0]=='B': b=d[1]
            else: b=bytes(d[1])
            out+=b; a+=len(b)
        return out
    place(data['rw'],rb,0); e=len(place(data['rw'],rb,0)); e=(e+15)&~15; bs=rb+e; z=len(place(data['bss'],bs,0))
    long_={}
    # names from start.v (the hand-written part) come in at the front: a table of three words tells it where things lie
    base=cb
    for f in fns: sym.setdefault(f.name,0)
    sizes=[0]*len(code)
    for n,i in enumerate(code):
        if i.op in('b','br'): sizes[n]=2
        elif i.op=='call': sizes[n]=3
        elif i.op=='tail': sizes[n]=3
        elif i.op=='dbr': sizes[n]=4
    first=True
    for n,i in enumerate(code):
        if i.op=='label': sym[i.lab]=0
    place(data['ro'],0,0); place(data['rw'],rb,0); place(data['bss'],bs,0)
    for n,i in enumerate(code):
        if i.op not in('label','b','br','call','tail','dbr'): sizes[n]=len(emit(i,lambda s:0x200000 if get(s)>=0 else 0))
    while True:
        a=base
        for n,i in enumerate(code):
            if i.op=='label': sym[i.lab]=a
            a+=sizes[n]
        ch=False; a=base
        for n,i in enumerate(code):
            if i.op in('b','br') and sizes[n]==2 and not s8(get(i.lab)-a): sizes[n]=3; ch=True
            a+=sizes[n]
        if not ch: break
    end=(a+15)&~15; ro=place(data['ro'],end,1); rw0=(end+len(ro)+15)&~15; ro=place(data['ro'],end,1); rw=place(data['rw'],rb,1); place(data['bss'],bs,1); ro=place(data['ro'],end,1)
    out=bytearray(); a=base
    for n,i in enumerate(code):
        if i.op=='label': continue
        if i.op in('b','br'):
            c=CC[i.cc] if i.op=='b' else 10; e=get(i.lab)-a
            if not -32768<=e<32768: raise SystemExit('jump too far')
            b=bytes([0x60|c,e&255]) if sizes[n]==2 else bytes([0x70|c])+(e&65535).to_bytes(2,'little')
        elif i.op in('call','tail'):
            e=get(i.lab)-a
            if not -32768<=e<32768: raise SystemExit('call too far: '+i.lab)
            b=bytes([0x48 if i.op=='call' else 0x7a])+(e&65535).to_bytes(2,'little')
        elif i.op=='dbr': e=get(i.lab)-a; b=bytes([0xc6,0xa0|i.d[1]])+(e&65535).to_bytes(2,'little')
        else: b=emit(i,get)
        if len(b)!=sizes[n]: raise SystemExit('size of %r: %d %d'%(i,len(b),sizes[n]))
        out+=b; a+=len(b)
    out+=bytes(end-base-len(out)); out+=ro; out+=bytes(rw0-base-len(out)); out+=rw; out+=bytes(-len(out)%16)
    # where the start finds the tables: values first in RAM, how many bytes, then what must be empty
    head=struct.pack('<5I',rw0,rb,len(rw),bs,(z+3)&~3)
    open(outbin,'wb').write(bytes(out)); open(outmap,'w').write('\n'.join('%08x %s'%(v,k) for k,v in sorted(sym.items(),key=lambda x:x[1]) if '.L' not in k)+'\n'); open(outmap+'.head','wb').write(head)
    if '-l' in outmap or True: open(outmap+'.txt','w').write('\n'.join(('%s:'%i.lab if i.op=='label' else '\t%r'%i) for i in code))
    print('%d instructions, %d bytes of code, %d of tables, %d + %d of memory'%(sum(i.op!='label' for i in code),end-base,len(ro),len(rw),z))
if __name__=='__main__': main()
