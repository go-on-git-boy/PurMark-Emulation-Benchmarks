# cp1610.py: the CP1610 of the Intellivision for asm.py and mini.py. One word of the cartridge is one place
from asm import Err
KW=dict(unit=16)
R={f"r{i}":i for i in range(8)}; R.update(sp=6,pc=7)
IMP=dict(hlt=0,sdbd=1,eis=2,dis=3,tci=5,clrc=6,setc=7,nop=0x34)
ONE=dict(incr=8,decr=0x10,comr=0x18,negr=0x20,adcr=0x28,gswd=0x30,rswd=0x38)
SHF=dict(swap=0x40,sll=0x48,rlc=0x50,sllc=0x58,slr=0x60,sar=0x68,rrc=0x70,sarc=0x78)
RR=dict(movr=0x80,addr=0xC0,subr=0x100,cmpr=0x140,andr=0x180,xorr=0x1C0)
MM=dict(mvo=0x240,mvi=0x280,add=0x2C0,sub=0x300,cmp=0x340,**{"and":0x380},xor=0x3C0)
IMM={"mvii":0x2B8,"addi":0x2F8,"subi":0x338,"cmpi":0x378,"andi":0x3B8,"xori":0x3F8}
BR=dict(b=0,bc=1,bov=2,bpl=3,beq=4,bze=4,blt=5,ble=6,bnc=9,bnov=10,bmi=11,bneq=12,bnze=12,bge=13,bgt=14)
def enc(op,a,pc,ev,long):
    r=lambda x:R[x.lower()]
    if op in IMP: return [IMP[op]]
    if op in ONE: return [ONE[op]|r(a[0])]
    if op in SHF and r(a[0])>3: raise Err('only r0 to r3: '+op)
    if op in SHF: return [SHF[op]|r(a[0])|(4 if len(a)>1 and ev(a[1])==2 else 0)]
    if op in RR: return [RR[op]|r(a[0])<<3|r(a[1])]
    if op=="tstr": return [0x80|r(a[0])*9]
    if op=="clrr": return [0x1C0|r(a[0])*9]
    if op=="jr": return [0x87|r(a[0])<<3]
    if op=="pshr": return [0x270|r(a[0])]
    if op=="pulr": return [0x2B0|r(a[0])]
    if op in IMM: v=ev(a[0].lstrip("#")); return [IMM[op]|r(a[1]),v&0xFFFF]
    if op=="mvo": return [0x240|r(a[0]),ev(a[1])]
    if op in MM: return [MM[op]|r(a[1]),ev(a[0])]
    if op=="mvo@": return [0x240|r(a[1])<<3|r(a[0])]
    if op[:-1] in MM and op[-1]=="@": return [MM[op[:-1]]|r(a[0])<<3|r(a[1])]
    if op in("j","jsr"):
        rr,t=(3,a[0]) if op=="j" else (r(a[0])-4,a[1]); v=ev(t); return [4,rr<<8|(v>>10)<<2,v&0x3FF]
    if op in BR:
        d=ev(a[0])-(pc+2); return [0x200|BR[op]|(0x20 if d<0 else 0),d if d>=0 else -d-1]
    raise Err("unknown "+op)
class Cpu:
    extern={}; dirty=False
    def q(s,q): return f"#{q[1]}" if q[0]=="#" else q[1]
    def clean(s,m):
        if s.dirty: m.e("\tandi #$FF,r0"); s.dirty=False
    def ld(s,m,q): m.e("\tclrr r0" if q==("#",0) else f"\tmvii #{q[1]},r0" if q[0]=="#" else f"\tmvi {q[1]},r0"); s.dirty=False
    def st(s,m,v): m.e(f"\tmvo r0,{v}"); s.dirty=False
    def op(s,m,o,q):
        c=q[0]=="#"
        if o=="|":
            if c: m.e(f"\tandi #{255-q[1]},r0\n\taddi #{q[1]},r0"); s.dirty=False
            else: m.e(f"\tmvi {q[1]},r1\n\tcomr r1\n\tandr r1,r0\n\tadd {q[1]},r0")
            return
        n={"+":"add","-":"sub","&":"and","^":"xor"}[o]; m.e(f"\t{n}{'i' if c else ''} {s.q(q)},r0")
        if o in "+-": s.dirty=True
        if o=="&": s.dirty=False
    def neg(s,m): m.e("\tnegr r0"); s.dirty=True
    def shift(s,m,k):
        if k<0: s.clean(m)
        n=abs(k)
        if n==0: return
        while n: j=min(n,2); m.e(f"\t{'sll' if k>0 else 'slr'} r0"+(",2" if j==2 else "")); n-=j
        s.dirty=s.dirty or k>0
    def asr(s,m,k):
        s.clean(m); m.e("\txori #$80,r0\n\tsubi #$80,r0")
        while k: j=min(k,2); m.e("\tsar r0"+(",2" if j==2 else "")); k-=j
        s.dirty=True
    def lda(s,m,n): s.clean(m); m.e(f"\taddi #{n},r0\n\tmovr r0,r1\n\tmvi@ r1,r0")
    ldt=lda
    def ldi(s,m,n,q): m.e(f"\tmvii #{n}+{q[1]},r1\n\tmvi@ r1,r0" if q[0]=="#" else f"\tmvi {q[1]},r1\n\taddi #{n},r1\n\tmvi@ r1,r0"); s.dirty=False
    def sti(s,m,n,q): m.e(f"\tmvo r0,{n}+{q[1]}" if q[0]=="#" else f"\tmvi {q[1]},r1\n\taddi #{n},r1\n\tmvo@ r0,r1"); s.dirty=False
    def sta(s,m,n,k): s.clean(m); m.e(f"\taddi #{n},r0\n\tmovr r0,r1\n\tmvi {k},r0\n\tmvo@ r0,r1"); s.dirty=False
    def br(s,m,k,q,l):
        s.clean(m); m.e("\ttstr r0" if q==("#",0) and k in("eq","ne") else f"\tcmp{'i' if q[0]=='#' else ''} {s.q(q)},r0"); m.e(f"\t{dict(eq='beq',ne='bneq',lt='bnc',ge='bc')[k]} {l}")
    def brn(s,m,w,l): m.e(f"\tandi #$80,r0\n\t{'bneq' if w else 'beq'} {l}"); s.dirty=False
    def jmp(s,m,l): s.clean(m); m.e(f"\tb {l}")
    def label(s,m,l): s.clean(m); m.e(f"{l}:")
    def func(s,m,n): s.dirty=False; m.e(f"{n}:\tpshr r5")
    def call(s,m,n): s.dirty=False; m.e(f"\tjsr r5,{n}")
    def ret(s,m): s.clean(m); m.e("\tpulr pc")
    def inc(s,m,n,up): m.e(f"\tmvi {n},r0\n\t{'incr' if up else 'decr'} r0\n\tmvo r0,{n}"); s.dirty=False
    def loopdown(s,m,i,l): m.e(f"\tmvi {i},r0\n\tdecr r0\n\tmvo r0,{i}\n\tbpl {l}"); s.dirty=False
