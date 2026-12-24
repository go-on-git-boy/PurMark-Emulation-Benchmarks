# i8021.py: the instructions of the 8021 for asm.py. It is a small 8048: what it lacks is refused.
from asm import Err
ONE=dict(nop=0,ret=0x83,retr=0x93,rl=0xE7,rlc=0xF7,rr=0x77,rrc=0x67,swap=0x47,da=0x57,ei=0x05,di=0x15,stop=0x65)
def r(a): return dict(r0=0,r1=1,r2=2,r3=3,r4=4,r5=5,r6=6,r7=7)[a.lower()]
J=dict(jz=0xC6,jnz=0x96,jc=0xF6,jnc=0xE6,jt0=0x36,jnt0=0x26,jt1=0x56,jnt1=0x46,jtf=0x16,**{f"jb{i}":0x12+32*i for i in range(8)}); INV=dict(jz="jnz",jnz="jz",jc="jnc",jnc="jc")
def far(t,c): return [c|((t>>3)&0xE0),t&255]
NOT="retr da ei di stop sel en dis movx in".split()
def enc(op,a,pc,ev,long):
    v=enc8(op,a,pc,ev,long)
    if op in NOT or op.startswith("jb") or op in("jt0","jnt0") or (op=="dec" and a[0].lower()!="a") or (op in("anl","orl") and a[0].lower()=="p1") or v[0] in(0xC7,0xD7): raise Err("the 8021 has no "+op+" "+",".join(a))
    return v
def enc8(op,a,pc,ev,long):
    a=[x for x in a]; A=[x.lower() for x in a]; im=lambda x: ev(x[1:])
    if op in ONE: return [ONE[op]]
    if op=="sel": return [dict(rb0=0xC5,rb1=0xD5,mb0=0xE5,mb1=0xF5)[A[0]]]
    if op=="en": return [dict(i=0x05,tcnti=0x25)[A[0]]]
    if op=="dis": return [dict(i=0x15,tcnti=0x35)[A[0]]]
    if op=="clr": return [dict(a=0x27,c=0x97,f0=0x85)[A[0]]]
    if op=="cpl": return [dict(a=0x37,c=0xA7)[A[0]]]
    if op in("inc","dec"):
        if A[0]=="a": return [0x17 if op=="inc" else 0x07]
        if A[0][0]=="@": return [0x10|r(a[0][1:])]
        return [(0x18 if op=="inc" else 0xC8)|r(a[0])]
    if op in("add","addc","anl","orl","xrl"):
        if A[0]=="p1": return [0x99 if op=="anl" else 0x89,im(a[1])]
        c=dict(add=0x60,addc=0x70,anl=0x50,orl=0x40,xrl=0xD0)[op]
        if A[1][0]=="#": return [dict(add=3,addc=0x13,anl=0x53,orl=0x43,xrl=0xD3)[op],im(a[1])]
        if A[1][0]=="@": return [c|r(a[1][1:])]
        return [c|8|r(a[1])]
    if op=="mov":
        if A[0]=="a":
            if A[1][0]=="#": return [0x23,im(a[1])]
            if A[1][0]=="@": return [0xF0|r(a[1][1:])]
            if A[1]=="t": return [0x42]
            if A[1]=="psw": return [0xC7]
            return [0xF8|r(a[1])]
        if A[0]=="t": return [0x62]
        if A[0]=="psw": return [0xD7]
        if A[0][0]=="@": return [0xB0|r(a[0][1:]),im(a[1])] if A[1][0]=="#" else [0xA0|r(a[0][1:])]
        return [0xB8|r(a[0]),im(a[1])] if A[1][0]=="#" else [0xA8|r(a[0])]
    if op=="movx": return [0x80|r(a[1][1:])] if A[0]=="a" else [0x90|r(a[0][1:])]
    if op=="movp": return [0xA3]
    if op=="jmpp": return [0xB3]
    if op=="xch": return [0x20|r(a[1][1:])] if A[1][0]=="@" else [0x28|r(a[1])]
    if op=="strt": return [0x55]
    if op=="in": return [0x09]
    if op=="outl": return [0x3A if A[0]=="p2" else 0x39]
    if op=="jmp": return far(ev(a[0]),0x04)
    if op=="call":
        t=ev(a[0])
        if long or (t^pc)&0x800: 
            if not long: raise Err("long")
            u,d=(0xF5,0xE5) if t&0x800 else (0xE5,0xF5); return [u]+far(t,0x14)+[d]
        return far(t,0x14)
    if op in J or op=="djnz":
        t=ev(a[-1]); c=J[op] if op in J else 0xE8|r(a[0]); pg=lambda x:x>>8
        if not long:
            if pg(pc+1)==pg(pc+2)==pg(t): return [c,t&255]
            raise Err("long")
        n=0
        while pg(pc+n+1)!=pg(pc+n+6): n+=1
        p=pc+n
        if op in INV: return [0]*n+[J[INV[op]],(p+4)&255]+far(t,4)
        return [0]*n+[c,(p+4)&255]+far(p+6,4)+far(t,4)
    raise Err("unknown "+op)
