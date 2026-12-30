# s2650.py: the Signetics 2650 for asm.py and mini.py, for the Arcadia 2001. Written as "loda r0,address", "loda r0,address,r2" (with a place counted from a register), "*address" goes by way of a pointer
from asm import Err
B=dict(lod=0x00,eor=0x20,**{"and":0x40},ior=0x60,add=0x80,sub=0xA0,str=0xC0,com=0xE0)
CC=dict(eq=0,gt=1,lt=2,un=3)
PS=dict(cpsu=0x74,cpsl=0x75,ppsu=0x76,ppsl=0x77,tpsu=0xB4,tpsl=0xB5); IN=dict(lpsu=0x92,lpsl=0x93,spsu=0x12,spsl=0x13,nop=0xC0,halt=0x40)
BA=dict(bct=0x18,bst=0x38,bcf=0x98,bsf=0xB8); RB=dict(brn=0x58,bir=0xD8,bdr=0xF8,bsn=0x78)
def enc(op,a,pc,ev,long):
    R=lambda s:int(s.strip().lower()[1:])
    if op in IN: return [IN[op]]
    if op in PS: return [PS[op],ev(a[0])]
    if op in("rrl","rrr"): return [(0xD0 if op=="rrl" else 0x50)|R(a[0])]
    if op in("retc","rete"): return [(0x14 if op=="retc" else 0x34)|CC[a[0]]]
    if op=="dar": return [0x94|R(a[0])]
    if op=="tmi": return [0xF4|R(a[0]),ev(a[1])]
    b,m=op[:-1],op[-1]
    if b in B:
        c=B[b]
        if m=="z": return [c|R(a[0])]
        if m=="i": return [c|4|R(a[0]),ev(a[1])]
        if m=="a":
            ind=a[1].startswith("*"); v=ev(a[1].lstrip("*"))
            if (v>>13)!=(pc>>13): raise Err("other page")
            if len(a)>2: return [c|0xC|R(a[2]),(0x80 if ind else 0)|0x60|(v>>8&31),v&255]
            return [c|0xC|R(a[0]),(0x80 if ind else 0)|(v>>8&31),v&255]
    for T,f in((BA,lambda s:CC[s]),(RB,R)):
        if b in T:
            c=T[b]|f(a[0]); v=ev(a[1])
            if m=="a" : return [c|4,v>>8&0x7F,v&255]
            if m=="x": # short if it reaches
                d=v-(pc+2)
                if not long and -64<=d<64 and (v>>13)==(pc>>13): return [c,d&127]
                if not long: raise Err("long")
                return [c|4,v>>8&0x7F,v&255]
    raise Err("unknown "+op)
class Cpu:
    # where: name -> register r1 or r2 (r0 works, r3 counts places). far: functions in the second page, which reach the memory by way of pointers
    extern={}
    def __init__(s,where,far=()): s.w=where; s.far=set(far); s.users={}; s.calls={}; s.f=""; s.ptr=set()
    def p(s,v):
        n=v.split("+")[0]; s.users.setdefault(n,set()).add(s.f)
        if s.f in s.far: s.ptr.add(v); return "*P_"+v.replace("+","_")
        return v
    def ld(s,m,q,r="r0"):
        if q[0]=="#": m.e(f"\teorz r0" if q[1]==0 and r=="r0" else f"\tlodi {r},{q[1]}")
        elif q[1] in s.w:
            if r=="r0": m.e(f"\tlodz {s.w[q[1]]}")
            else: m.e(f"\tlodz {s.w[q[1]]}\n\tstrz {r}")
        else: m.e(f"\tloda {r},{s.p(q[1])}")
    def st(s,m,v): m.e(f"\tstrz {s.w[v]}" if v in s.w else f"\tstra r0,{s.p(v)}")
    def al(s,m,o,q):
        if q[0]=="#": m.e(f"\t{o}i r0,{q[1]}")
        elif q[1] in s.w: m.e(f"\t{o}z {s.w[q[1]]}")
        else: m.e(f"\t{o}a r0,{s.p(q[1])}")
    def op(s,m,o,q): s.al(m,{"+":"add","-":"sub","&":"and","|":"ior","^":"eor"}[o],q)
    def neg(s,m): m.e("\teori r0,$FF\n\taddi r0,1")
    def shift(s,m,k):
        n=abs(k)
        for _ in range(n): m.e("\trrl r0" if k>0 else "\trrr r0")
        m.e(f"\tandi r0,{(255<<n)&255 if k>0 else 255>>n}")
    def asr(s,m,k):
        for _ in range(k): m.e("\taddi r0,$80\n\trrr r0\n\tandi r0,$7F\n\tsubi r0,$40")
    def lda(s,m,n): m.e(f"\tstrz r3\n\tloda r0,{s.p(n)},r3")
    ldt=lda
    def ix(s,m,q):
        if q[1] in s.w and q[0]!="#": return s.w[q[1]]
        s.ld(m,q,"r3"); return "r3"
    def ldi(s,m,n,q): r=s.ix(m,q); m.e(f"\tloda r0,{s.p(n)},{r}")
    def sti(s,m,n,q): r=s.ix(m,q); m.e(f"\tstra r0,{s.p(n)},{r}")
    def sta(s,m,n,k): m.e("\tstrz r3"); s.ld(m,("v",k)); m.e(f"\tstra r0,{s.p(n)},r3")
    def br(s,m,k,q,l): s.al(m,"com",q); m.e("\t"+dict(eq="bctx eq",ne="bcfx eq",lt="bctx lt",ge="bcfx lt")[k]+","+l)
    def brn(s,m,w,l): m.e(f"\tandi r0,$FF\n\t{'bctx' if w else 'bcfx'} lt,{l}")
    def jmp(s,m,l): m.e(f"\tbctx un,{l}")
    def label(s,m,l): m.e(f"{l}:")
    def func(s,m,n): s.f=n; s.calls.setdefault(n,set()); m.e(f";;; {n}\n{n}:")
    def call(s,m,n): s.calls[s.f].add(n); m.e(f"\tbstx un,{n}")
    def ret(s,m): m.e("\tretc un")
    def inc(s,m,n,up):
        if n in s.w: m.e(f"\t{'addi' if up else 'subi'} {s.w[n]},1")
        else: s.ld(m,("v",n)); m.e(f"\t{'addi' if up else 'subi'} r0,1"); s.st(m,n)
    def loopdown(s,m,i,l):
        if i in s.w: m.e(f"\tsubi {s.w[i]},1\n\tcomi {s.w[i]},$FF\n\tbcfx eq,{l}")
        else: s.ld(m,("v",i)); m.e("\tsubi r0,1"); s.st(m,i); m.e(f"\tcomi r0,$FF\n\tbcfx eq,{l}")

def tidy(text):
    # takes out what is not needed: loading what was just stored, comparing with 0 or masking what already set the signs
    L=text.split("\n"); o=[]
    sets=lambda l:l.startswith("\t") and (l.split()[0][:3] in("lod","add","sub","and","ior","eor","rrl","rrr") and (l.split()[0] in("rrl","rrr") and l.split()[1]=="r0" or l.split()[0][-1]=="z" or l.split()[1].startswith("r0")))
    for l in L:
        p=o[-1] if o else ""
        if l.startswith("\tloda r0,") and p=="\tstra"+l[5:]: continue
        q=p
        if p.startswith("\tstra r0,") and len(o)>1: q=o[-2]
        if l=="\tandi r0,$FF" and sets(q): continue
        if l.startswith(("\tbctx eq,","\tbcfx eq,")) and p=="\tcomi r0,0":
            q=o[-2]; q=o[-3] if q.startswith("\tstra r0,") else q
            if sets(q): o.pop()
        o.append(l)
    return "\n".join(o)
