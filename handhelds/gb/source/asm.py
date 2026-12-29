# asm.py : a small assembler for the Game Boy's processor that also counts how long every instruction takes (in machine cycles)
import re
R8=['b','c','d','e','h','l','[hl]','a']; R16={'bc':0,'de':1,'hl':2,'sp':3}; PP={'bc':0,'de':1,'hl':2,'af':3}; CC={'nz':0,'z':1,'nc':2,'c':3}
ALU={'add':0,'adc':1,'sub':2,'sbc':3,'and':4,'xor':5,'or':6,'cp':7}; ROT={'rlc':0,'rrc':1,'rl':2,'rr':3,'sla':4,'sra':5,'swap':6,'srl':7}
ONE={'nop':(0,1),'halt':(0x76,1),'di':(0xF3,1),'ei':(0xFB,1),'ret':(0xC9,4),'reti':(0xD9,4),'rlca':(7,1),'rrca':(15,1),'rla':(0x17,1),'rra':(0x1F,1),'cpl':(0x2F,1),'scf':(0x37,1),'ccf':(0x3F,1),'daa':(0x27,1)}
IND={'[bc]':0x02,'[de]':0x12,'[hl+]':0x22,'[hl-]':0x32}
class Asm:
    def __init__(s,org=0): s.code=[]; s.pc=org; s.org=org; s.lab={}; s.fix=[]; s.t=0; s.n=0; s.order=[]
    def label(s,n): assert n not in s.lab,n; s.lab[n]=s.pc
    def new(s): s.n+=1; return f'_{s.n}'
    def b(s,*v):
        for x in v: s.code.append(x&255); s.pc+=1
    def val(s,x,size,rel=False):
        x=x.strip(); m=re.fullmatch(r'\$([0-9a-fA-F]+)',x)
        v=int(m[1],16) if m else int(x) if re.fullmatch(r'-?\d+',x) else None
        if v is None: s.fix.append((s.pc,x,size,rel)); v=0
        if size==1: s.b(v)
        else: s.b(v,v>>8)
    def bytes(s,d): s.b(*d)
    def __call__(s,text):
        for l in text.split(';'):
            l=l.strip()
            if l: s.one(l)
    def one(s,l):
        if l.endswith(':'): return s.label(l[:-1])
        op,_,a=l.partition(' '); a=[x.strip() for x in a.split(',')] if a else []
        if op in ONE: c,t=ONE[op] if not a else (0xC0|CC[a[0]]<<3,5); s.b(c); s.t+=t; return
        if op=='ldc': s.b(0xE2); s.t+=2; return
        if op=='JRNC1': s.b(0x30,1); s.t+=3; return
        if op=='JRNZ1': s.b(0x20,2); s.t+=3; return # over the next two bytes: jump taken 3 cycles, else 2 and the 2 of what it passes: one more
        if op=='stop': s.b(0x10,0); s.t+=2; return
        if op=='ldh':
            if a[1]=='a': s.b(0xE0); s.val(a[0][1:-1],1)
            else: s.b(0xF0); s.val(a[1][1:-1],1)
            s.t+=3; return
        if op=='ld':
            d,r=a
            if d in R8 and r in R8: s.b(0x40|R8.index(d)<<3|R8.index(r)); s.t+=1+('[hl]' in a); return
            if d in IND and r=='a': s.b(IND[d]); s.t+=2; return
            if d=='a' and r in IND: s.b(IND[r]|8); s.t+=2; return
            if d=='sp' and r=='hl': s.b(0xF9); s.t+=2; return
            if d in R16: s.b(1|R16[d]<<4); s.val(r,2); s.t+=3; return
            if d in R8 and r[0]!='[': s.b(6|R8.index(d)<<3); s.val(r,1); s.t+=2+(d=='[hl]'); return
            if r=='a': s.b(0xEA); s.val(d[1:-1],2); s.t+=4; return
            if r=='sp': s.b(8); s.val(d[1:-1],2); s.t+=5; return
            if d=='a': s.b(0xFA); s.val(r[1:-1],2); s.t+=4; return
        if op in('pop','push'): s.b((0xC1 if op=='pop' else 0xC5)|PP[a[0]]<<4); s.t+=3+(op=='push'); return
        if op in('inc','dec'):
            if a[0] in R16: s.b((3 if op=='inc' else 11)|R16[a[0]]<<4); s.t+=2
            else: s.b((4 if op=='inc' else 5)|R8.index(a[0])<<3); s.t+=1+2*(a[0]=='[hl]')
            return
        if op=='add' and a[0]=='hl': s.b(9|R16[a[1]]<<4); s.t+=2; return
        if op in ALU:
            r=a[-1]
            if r in R8: s.b(0x80|ALU[op]<<3|R8.index(r)); s.t+=1+(r=='[hl]')
            else: s.b(0xC6|ALU[op]<<3); s.val(r,1); s.t+=2
            return
        if op in ROT: s.b(0xCB,ROT[op]<<3|R8.index(a[0])); s.t+=2+2*(a[0]=='[hl]'); return
        if op in('bit','res','set'): s.b(0xCB,(1+('bit','res','set').index(op))<<6|int(a[0])<<3|R8.index(a[1])); s.t+=2+(a[1]=='[hl]')*(1 if op=='bit' else 2); return
        if op=='jr':
            if len(a)==2: s.b(0x20|CC[a[0]]<<3); s.t+=2
            else: s.b(0x18); s.t+=3
            s.val(a[-1],1,True); return
        if op in('jp','call'):
            if a==['hl']: s.b(0xE9); s.t+=1; return
            if len(a)==2: s.b((0xC2 if op=='jp' else 0xC4)|CC[a[0]]<<3); s.t+=3
            else: s.b(0xC3 if op=='jp' else 0xCD); s.t+=4 if op=='jp' else 6
            s.val(a[-1],2); return
        if op=='rst': s.b(0xC7|int(a[0])); s.t+=4; return
        raise SystemExit('what is this: '+l)
    def pad(s,to):
        n=to-s.t; assert n>=0,(f'{-n} cycles too long at {s.pc:04X}')
        while n>=5 and 0: pass
        while n>=3: s.b(0x18,0); n-=3; s.t+=3   # jr to the next one: three cycles in two bytes
        while n: s.b(0); n-=1; s.t+=1
    def link(s):
        for pc,x,size,rel in s.fix:
            m=re.fullmatch(r'(<|>)?([\w.]+)([+-]\d+)?',x); v=s.lab[m[2]]+int(m[3] or 0)
            if m[1]: v=v&255 if m[1]=='<' else v>>8
            if rel: v=v-pc-1; assert -128<=v<128,('too far',x)
            i=pc-s.org; s.code[i]=v&255
            if size==2: s.code[i+1]=v>>8&255
        return bytes(s.code)
