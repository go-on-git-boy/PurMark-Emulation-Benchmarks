# f8.py: the Fairchild F8 for asm.py and mini.py, for the Channel F: 64 bytes of memory, all inside the processor
from asm import Err
ONE={"lr a,ku":0,"lr a,kl":1,"lr a,qu":2,"lr a,ql":3,"lr ku,a":4,"lr kl,a":5,"lr qu,a":6,"lr ql,a":7,"lr k,p":8,"lr p,k":9,"lr a,is":10,"lr is,a":11,"pk":12,"lr p0,q":13,"lr q,dc":14,"lr dc,q":15,"lr dc,h":16,"lr h,dc":17,"sr 1":18,"sl 1":19,"sr 4":20,"sl 4":21,"lm":22,"st":23,"com":24,"lnk":25,"di":26,"ei":27,"pop":28,"lr w,j":29,"lr j,w":30,"inc":31,"nop":0x2B,"xdc":0x2C,"clr":0x70,"adc":0x8E}
IM=dict(li=0x20,ni=0x21,oi=0x22,xi=0x23,ai=0x24,ci=0x25); W=dict(pi=0x28,jmp=0x29,dci=0x2A); RR={"dec":0x30,"as":0xC0,"xs":0xE0,"ns":0xF0}
BR=dict(bp=0x81,bc=0x82,bz=0x84,br=0x90,bm=0x91,bnc=0x92,bnz=0x94); INV=dict(bp="bm",bm="bp",bc="bnc",bnc="bc",bz="bnz",bnz="bz")
def enc(op,a,pc,ev,long):
    t=(op+" "+",".join(a)).strip().lower()
    if t in ONE: return [ONE[t]]
    reg=lambda s: dict(s=12,i=13,d=14).get(s.lower()) or ev(s) if s.lower() in "sid" else ev(s.lower().lstrip("r"))
    if op in IM: return [IM[op],ev(a[0])]
    if op in W: v=ev(a[0]); return [W[op],v>>8,v&255]
    if op in RR: return [RR[op]|reg(a[0])]
    if op=="lr": return [0x40|reg(a[1])] if a[0].lower()=="a" else [0x50|reg(a[0])]
    if op=="lis": return [0x70|ev(a[0])]
    if op=="lisu": return [0x60|ev(a[0])&7]
    if op=="lisl": return [0x68|ev(a[0])&7]
    if op=="outs": return [0xB0|ev(a[0])]
    if op=="ins": return [0xA0|ev(a[0])]
    if op in BR:
        v=ev(a[0]); d=v-(pc+1)
        if not long:
            if -128<=d<128: return [BR[op],d]
            raise Err("long")
        if op=="br": return [0x29,v>>8,v&255]
        return [BR[INV[op]],4,0x29,v>>8,v&255]
    raise Err("unknown "+t)
class Cpu:
    # where: name -> number of a register that can be named directly
    extern={}
    def __init__(s,where,level): s.w=where; s.use={}; s.level=level; s.calls={}; s.users={}; s.f=''
    def k(s,m,v,o): # does o with the place of v
        n=v.split("+")[0]; s.use[n]=s.use.get(n,0)+1; s.users.setdefault(n,set()).add(s.f)
        if n in s.w: m.e("\t"+o.replace("@",str(s.w[n]))); return
        m.e(f"\tlisu ({v})>>3\n\tlisl ({v})&7\n\t{o.replace('@','s')}")
    def ld(s,m,q):
        if q[0]=="#": m.e(f"\tlis {q[1]}" if q[1]<16 else f"\tli {q[1]}"); return
        s.k(m,q[1],"lr a,@")
    def st(s,m,v): s.k(m,v,"lr @,a")
    def op(s,m,o,q):
        if q[0]=="#": m.e(f"\t{ {'+':'ai','-':'ai','&':'ni','|':'oi','^':'xi'}[o]} {-q[1]&255 if o=='-' else q[1]}"); return
        if o=="|": m.e("\tcom"); s.st(m,"tmp0"); s.ld(m,q); m.e("\tcom"); s.k(m,"tmp0","ns @"); m.e("\tcom"); return
        if o=="-": m.e("\tcom")
        s.k(m,q[1],{"+":"as @","-":"as @","&":"ns @","^":"xs @"}[o])
        if o=="-": m.e("\tcom")
    def neg(s,m): m.e("\tcom\n\tinc")
    def shift(s,m,k):
        n=abs(k); o="sl" if k>0 else "sr"
        if n>=4: m.e(f"\t{o} 4"); n-=4
        for _ in range(n): m.e(f"\t{o} 1")
    def asr(s,m,k):
        for _ in range(k): m.e("\tai $80\n\tsr 1\n\tai $C0")
    def lda(s,m,n): m.e(f"\tai {n}\n\tlr is,a\n\tlr a,s")
    def ldt(s,m,n): m.e(f"\tdci {n}\n\tadc\n\tlm")
    def sta(s,m,n,k):
        assert k in s.w; m.e(f"\tai {n}\n\tlr is,a\n\tlr a,{s.w[k]}\n\tlr s,a")
    def br(s,m,k,q,l):
        if k in("eq","ne"):
            if q[0]=="#": m.e(f"\tci {q[1]}")
            else: s.k(m,q[1],"xs @")
            m.e(f"\t{'bz' if k=='eq' else 'bnz'} {l}"); return
        if q[0]=="#":
            if q[1]==0:
                if k=="ge": m.e(f"\tbr {l}")
                return
            m.e(f"\tci {q[1]-1}\n\t{'bc' if k=='lt' else 'bnc'} {l}"); return
        m.e("\tcom"); s.k(m,q[1],"as @"); m.e(f"\t{'bc' if k=='lt' else 'bnc'} {l}")
    def brn(s,m,w,l): m.e(f"\tai 0\n\t{'bm' if w else 'bp'} {l}")
    def jmp(s,m,l): m.e(f"\tbr {l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n):
        s.f=n; s.calls.setdefault(n,set()); m.e(f"{n}:"); L=s.level.get(n,0)
        if L==1: m.e("\tlr k,p")
        if L==2: m.e("\tlr k,p\n\tlr a,ku\n\tlr qu,a\n\tlr a,kl\n\tlr ql,a")
    def call(s,m,n): s.calls[s.f].add(n); m.e(f"\tpi {n}")
    def ret(s,m): L=s.level.get(s.f,0); m.e(["\tpop","\tpk","\tlr p0,q","\tbr here"][min(L,3)])
    def inc(s,m,n,up):
        if up: s.k(m,n,"lr a,@"); m.e("\tinc"); m.e(f"\tlr {s.w.get(n,'s')},a")
        else: s.k(m,n,"dec @")
    def loopdown(s,m,i,l): s.k(m,i,"dec @"); m.e(f"\tbc {l}")
def levels(calls):
    L={}
    def f(n):
        if n not in calls: return 0
        if n not in L: L[n]=-9; L[n]=max([f(c)+1 for c in calls[n]],default=0)
        return L[n]
    for n in calls: f(n)
    return L
