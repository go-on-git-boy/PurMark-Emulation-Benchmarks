# jrisc.py IN.s OUT.h NAME : small assembler for the Jaguar's GPU and DSP. One pass for the labels, one for the code.
# name = expression   constant or register name (r0..r31);   name:   label;   .org expression;   .long expression, ...
# movei takes any expression. (r14+8) is a byte offset. Conditions: t ne eq cc cs pl mi nz-style names below.
import re,sys
OPS="add addc addq addqt sub subc subq subqt neg and or xor not btst bset bclr mult imult imultn resmac imacn div abs sh shlq shrq sha sharq ror rorq cmp cmpq".split()
N={o:i for i,o in enumerate(OPS)}
N.update(sat8=32,sat16=33,sat32s=42,sat16s=33,moveq=35,moveta=36,movefa=37,movei=38,loadb=39,loadw=40,loadp=42,storeb=45,storew=46,storep=48,jump=52,jr=53,mmult=54,mtoi=55,normi=56,nop=57,sat24=62)
CC=dict(t=0,ne=1,eq=2,cc=4,hi=5,cs=8,pl=0x14,mi=0x18)
src,out,name=sys.argv[1:]; sym={f'r{i}':('r',i) for i in range(32)}; const={}
def ev(e):
    e=e.strip().lstrip('#').replace('$','0x'); return int(eval(e,{'__builtins__':{}},const))
def reg(t):
    t=t.strip(); s=sym.get(t)
    if not s: raise SystemExit(f'{line}: not a register: {t}')
    return s[1]
def isreg(t): return t.strip() in sym
code=[]; lines=[]
for n,l in enumerate(open(src),1):
    l=l.split(';')[0].strip()
    if l:
        for part in l.split('|'): lines.append((n,part.strip()))
for passno in (0,1):
    org=pc=None; code=[]; first=None
    def w(v):
        global pc
        code.append(v&0xffff); pc+=2
    for line,l in lines:
        m=re.match(r'(\w+)\s*=\s*(.+)$',l)
        if m:
            if isreg(m[2]): sym[m[1]]=sym[m[2].strip()]
            elif passno==0 or m[1] not in const: const[m[1]]=ev(m[2])
            continue
        m=re.match(r'(\w+):\s*(.*)$',l)
        if m:
            const[m[1]]=pc; l=m[2]
            if not l: continue
        p=l.split(None,1); o=p[0]; a=[x.strip() for x in p[1].split(',')] if len(p)>1 else []
        if o=='.org':
            v=ev(a[0])
            if pc is None: pc=first=v
            if v<pc: raise SystemExit(f'{line}: org goes back, {pc:x}')
            while pc<v: w(57<<10)
            continue
        if o=='.long':
            if pc&2: w(57<<10)
            for x in a: v=ev(x); w(v>>16); w(v)
            continue
        if o=='.align':
            while pc&3: w(57<<10)
            continue
        I=lambda k,x,y: w(k<<10|(x&31)<<5|(y&31))
        if o=='movei':
            try: v=ev(a[0])
            except NameError:
                if passno: raise
                v=0
            I(38,0,reg(a[1])); w(v); w(v>>16)
        elif o=='move':
            if a[0]=='pc': I(51,0,reg(a[1]))
            else: I(34,reg(a[0]),reg(a[1]))
        elif o in('load','store'):
            ad,dt=(a[0],a[1]) if o=='load' else (a[1],a[0]); st=o=='store'; ad=ad.strip('() ')
            m=re.match(r'(\w+)\s*\+\s*(.+)$',ad)
            if not m: I(47 if st else 41,reg(ad),reg(dt))
            else:
                b=reg(m[1]); assert b in(14,15),line; k=b-14
                if isreg(m[2]): I((60 if st else 58)+k,reg(m[2]),reg(dt))
                else:
                    v=ev(m[2]); assert v%4==0 and 0<=v<=128,(line,v)
                    if v==0: I(47 if st else 41,b,reg(dt))
                    else: I((49 if st else 43)+k,v//4,reg(dt))
        elif o in('loadb','loadw','loadp'): I(N[o],reg(a[0].strip('()')),reg(a[1]))
        elif o in('storeb','storew','storep'): I(N[o],reg(a[1].strip('()')),reg(a[0]))
        elif o=='jump':
            c='t' if len(a)==1 else a[0]; I(52,reg(a[-1].strip('()')),CC[c])
        elif o=='far':   # far condition,label,register
            v=const.get(a[1],0) if not passno else ev(a[1]); I(38,0,reg(a[2])); w(v); w(v>>16); I(52,reg(a[2]),CC[a[0]]); w(57<<10)
        elif o=='jr':
            c='t' if len(a)==1 else a[0]; d=(const.get(a[-1],pc)-pc-2)//2
            if passno and not -16<=d<=15: raise SystemExit(f'{line}: jr too far ({d})')
            I(53,d,CC[c])
        elif o in('neg','not','abs','resmac','sat8','sat16','sat24','sat32s','sat16s'): I(N[o],0,reg(a[0]))
        elif o=='pack': I(63,0,reg(a[0]))
        elif o=='unpack': I(63,1,reg(a[0]))
        elif o=='nop': w(57<<10)
        elif o=='shlq': I(24,32-ev(a[0]),reg(a[1]))
        elif o in N:
            I(N[o],ev(a[0]) if a[0][0]=='#' else reg(a[0]),reg(a[1]))
        else: raise SystemExit(f'{line}: {l}?')
    if len(code)&1: w(57<<10)
L=[code[i]<<16|code[i+1] for i in range(0,len(code),2)]
print(f'{name}: {len(L)*4} bytes at {first:x}',file=sys.stderr)
open(out,'w').write(f'/* made by jrisc.py from {src.split("/")[-1]} */\n#define {name}_at 0x{first:x}\n'+''.join(f'#define {name}_{k} 0x{v:x}\n' for k,v in const.items() if k.startswith('X_'))+f'static const unsigned long {name}[{len(L)}]={{'+','.join(hex(v)+'u' for v in L)+'};\n')
