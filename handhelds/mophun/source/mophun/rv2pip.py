# rv2pip.py ELF OUT.mpn : turns the commands of a RISC-V program (rv32i with multiply) into commands of PIP2, the processor that the mophun phones pretend to be.
# Only those commands are written that the emulator MoRePhun knows. Data and variables stay at the place where the linker put them; the commands lie before them.
# A call of sys_NAME becomes a call of the system's NAME, its result comes from register r0. Two registers that the compiler leaves alone (gp, tp) serve as helpers.
import struct,sys,subprocess,re
ELF,OUT=sys.argv[1:3]; P='riscv64-unknown-elf-'
run=lambda *a: subprocess.run([P+a[0],*a[1:]],check=True,capture_output=True,text=True).stdout
sym={}
for l in run('nm',ELF).splitlines():
    a,t,n=l.split(); sym[n]=int(a,16)
sec={}
for l in run('objdump','-h',ELF).splitlines():
    q=l.split()
    if len(q)>6 and q[0].isdigit(): sec[q[1]]=(int(q[2],16),int(q[3],16),int(q[5],16))
raw=open(ELF,'rb').read(); size,DATA,off=sec['.data']; data=raw[off:off+size]; bss=sec['.bss'][0] if '.bss' in sec else 0; base,size_t=sec['.text'][1],sec['.text'][0]
HEAD=40; CODE=DATA-HEAD; name={v:k for k,v in sym.items()}
OP={k:int(v,0) for k,v in dict(ADD=2,AND=3,MUL=4,OR=7,NEG=14,EXSH=16,MOV=17,MOVH=27,SLLi=28,SRAi=29,SRLi=30,ADDQ=31,BEQI=0x2c,BNEI=0x2d,BGEI=0x2e,BGTI=0x30,BLEI=0x32,LDQ=0x40,JPr=0x41,SLEEP=0x47,SYSCPY=0x48,SYSSET=0x49,ADDi=0x4a,ANDi=0x4b,STBd=0x52,STHd=0x53,STWd=0x54,LDWd=0x57,LDI=0x5a,JPl=0x5b,CALLl=0x5c,BEQ=0x5d,BGE=0x5f,BGTU=0x62,BLE=0x63,BLEU=0x64,BLTU=0x66).items() for v in[str(v)]}
order=[0,2,1,None,None]+list(range(5,32)); free=[r for r in range(3,32) if r not in(12,13,14,15,30)]; R={0:0,1:2,2:1,10:12,11:13,12:14,13:15,3:30}
for r in range(4,32):
    if r not in R: R[r]=free.pop(0)
R={k:v*4 for k,v in R.items()}; T1,T2=R[3],R[4]; r0=0x78; assert T1==r0
NAMES='zero ra sp gp tp t0 t1 t2 s0 s1 a0 a1 a2 a3 a4 a5 a6 a7 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 t3 t4 t5 t6'.split(); reg=lambda n: R[NAMES.index(n)]
ps=[]; pool={}
def item(k):
    if k not in pool: pool[k]=len(ps)+1; ps.append(k)
    return pool[k]
out=[]; place={}; todo=[]
def g(op,d=0,s=0,e=0): out.append(struct.pack('<BBBB',OP[op],d,s,e&255))
def word(v): out.append(struct.pack('<I',(v&0x7fffffff)|0x80000000)); assert -2**30<=v<2**30,hex(v)
def here(): return len(out)
def li(d,v):
    v=(v+2**31)%2**32-2**31
    if -32768<=v<32768: out.append(struct.pack('<BBh',OP['LDQ'],d,v))
    elif -2**30<=v<2**30: g('LDI',d); word(v)
    else: g('LDI',d); word(v>>8); g('SLLi',d,d,8); (v&255) and (g('ADDi',d,d),word(v&255))
def addi(d,s,v):
    if v==0: d!=s and g('MOV',d,s)
    elif s==0: li(d,v)
    elif -128<=v<128: g('ADDQ',d,s,v)
    else: g('ADDi',d,s); word(v)
def far(op,a,b,to): todo.append((here(),to)); g(op,a,b); out.append(None)
def jump(to): todo.append((here(),to)); g('JPl'); out.append(None)
def sub(d,a,b): g('NEG',T1,b); g('ADD',d,a,T1)
def mem(op,d,s,o): g(op,d,s); word(o)
SAVE=sym['pip_room']
lines=[l for l in run('objdump','-d','-M','no-aliases,numeric' if 0 else 'no-aliases',ELF).splitlines()]; func=''; starts={v for k,v in sym.items() if base<=v<base+size_t}
i=0; used={}
for l in lines:
    m=re.match(r'\s*([0-9a-f]+):\s+[0-9a-f]+\s+(\S+)\s*([^#<]*)',l)
    if not m: continue
    a=int(m[1],16); o=m[2]; q=[v for v in re.split(r'[,()\s]+',m[3].strip()) if v]; place[a]=here(); used[o]=used.get(o,0)+1
    n=lambda k:int(q[k],0)
    if a in name and name[a].startswith('sys_'): continue
    if o in('lui',): li(reg(q[0]),n(1)<<12)
    elif o=='addi': addi(reg(q[0]),reg(q[1]),n(2))
    elif o=='add': g('ADD',reg(q[0]),reg(q[1]),reg(q[2]))
    elif o=='sub': sub(reg(q[0]),reg(q[1]),reg(q[2]))
    elif o=='and': g('AND',reg(q[0]),reg(q[1]),reg(q[2]))
    elif o=='or': g('OR',reg(q[0]),reg(q[1]),reg(q[2]))
    elif o=='mul': g('MUL',reg(q[0]),reg(q[1]),reg(q[2]))
    elif o=='andi':
        g('ANDi',reg(q[0]),reg(q[1])); word(n(2))
    elif o in('ori','xori','xor'):
        if o=='xori' and n(2)==-1: g('NEG',reg(q[0]),reg(q[1])); g('ADDQ',reg(q[0]),reg(q[0]),-1); continue
        b=reg(q[2]) if o=='xor' else T2
        if o!='xor': li(T2,n(2))
        if o=='ori': g('OR',reg(q[0]),reg(q[1]),b)
        else: g('AND',T1,reg(q[1]),b); g('NEG',T1,T1); g('OR',T2,reg(q[1]),b); g('ADD',reg(q[0]),T2,T1)
    elif o in('slli','srli','srai'): g({'slli':'SLLi','srli':'SRLi','srai':'SRAi'}[o],reg(q[0]),reg(q[1]),n(2))
    elif o in('sll','srl','sra'): # one place at a time
        g('ANDi',T2,reg(q[2])); word(31); g('MOV',T1,reg(q[1])); g('BLEI',T2,0,4); g({'sll':'SLLi','srl':'SRLi','sra':'SRAi'}[o],T1,T1,1); g('ADDQ',T2,T2,-1); g('BGTI',T2,0,-2); g('MOV',reg(q[0]),T1)
    elif o in('slt','sltu','slti','sltiu'):
        b=reg(q[2]) if o in('slt','sltu') else T2
        if b==T2: li(T2,n(2))
        g('LDQ',T1); g('BLTU' if 'u' in o else 'BGE',reg(q[1]),b); word(12 if 'u' not in o else 8+4)
        if 'u' in o: # not below: 0 stays, so jump over the jump
            out[-2:]=[]; g('BLEU',b,reg(q[1])); word(12); out.append(struct.pack('<BBh',OP['LDQ'],T1,1))
        else: out.append(struct.pack('<BBh',OP['LDQ'],T1,1))
        g('MOV',reg(q[0]),T1)
    elif o in('lw','lbu','lhu','lb','lh'):
        d=reg(q[0]); mem('LDWd',d,reg(q[2]),n(1))
        if o=='lbu': g('ANDi',d,d); word(255)
        elif o=='lhu': g('MOVH',d,d)
        elif o=='lh': g('EXSH',d,d)
        elif o=='lb': g('SLLi',d,d,24); g('SRAi',d,d,24)
    elif o in('sw','sb','sh'): mem({'sw':'STWd','sb':'STBd','sh':'STHd'}[o],reg(q[0]),reg(q[2]),n(1))
    elif o in('beq','bge','bltu','bne','blt','bgeu'):
        x,y,to=reg(q[0]),reg(q[1]),int(q[2],16)
        if o=='beq': far('BEQ',x,y,to)
        elif o=='bge': far('BGE',x,y,to)
        elif o=='bltu': far('BLTU',x,y,to)
        elif o=='bgeu': far('BLEU',y,x,to)
        elif o=='bne':
            if y==0 or x==0: g('BEQI',x or y,0,3); jump(to)
            else: g('BEQ',x,y); word(16); jump(to)
        else: g('BGE',x,y); word(16); jump(to) # blt
    elif o=='jal':
        to=int(q[1],16)
        f=name.get(to,'')
        if q[0]=='zero' and not f.startswith('sys_'): jump(to); continue
        assert q[0] in('ra','zero')
        if f in('sys_SYSSET','sys_SYSCPY'): g(f[4:],R[10],R[11],R[12])
        elif f=='sys_SLEEP': g('SLEEP')
        elif f.startswith('sys_'): g('CALLl'); out.append(struct.pack('<I',item(('s',f[4:])))); g('MOV',R[10],r0)
        else: g('CALLl'); out.append(struct.pack('<I',item(('c',to))))
        if q[0]=='zero': g('JPr',R[1])
    elif o=='jalr': assert q[:1]==['zero'] and 'ra' in q,l; g('JPr',R[1])
    elif o in('fence','ebreak'): pass
    else: raise SystemExit('no way for '+l)
for at,to in todo: v=(place[to]-at)*4; out[at+1]=struct.pack('<I',(v&0x7fffffff)|0x80000000)

code=b''.join(out); assert len(code)<=CODE,(len(code),CODE); print(len(out),'words of code,',len(data),'bytes of data,',bss,'of variables;',' '.join(f'{k}:{v}' for k,v in sorted(used.items(),key=lambda k:-k[1])[:40]) if len(sys.argv)>3 else '')
code+=bytes(CODE-len(code)); strings=b''; items=b''
for k,v in ps:
    if k=='s': items+=struct.pack('<II',len(strings)<<8,0); strings+=v.encode()+b'\0'
    else: items+=struct.pack('<II',1<<4,place[v]*4)
strings+=bytes(-len(strings)%4); data+=bytes(-len(data)%4); bss+=-bss%4
open(OUT,'wb').write(struct.pack('<4sHHHBBIIIIIII',b'VMGP',0,0,4096,0,0,len(code),len(data),bss,0,0,len(ps),len(strings))+code+data+items+strings)
