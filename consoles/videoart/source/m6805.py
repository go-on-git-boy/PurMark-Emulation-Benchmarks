# m6805.py: the instructions of the Motorola 6805 for asm.py
from asm import Err
INH=dict(rti=0x80,rts=0x81,swi=0x83,tax=0x97,clc=0x98,sec=0x99,cli=0x9A,sei=0x9B,rsp=0x9C,nop=0x9D,txa=0x9F)
BR=dict(bra=0,brn=1,bhi=2,bls=3,bcc=4,bhs=4,bcs=5,blo=5,bne=6,beq=7,bhcc=8,bhcs=9,bpl=10,bmi=11,bmc=12,bms=13,bil=14,bih=15)
RMW=dict(neg=0,com=3,lsr=4,ror=6,asr=7,lsl=8,rol=9,dec=10,inc=12,tst=13,clr=15)
OPS=dict(sub=0,cmp=1,sbc=2,cpx=3,bit=5,lda=6,sta=7,eor=8,adc=9,ora=10,add=11,jmp=12,jsr=13,ldx=14,stx=15); OPS["and"]=4
def enc(op,a,pc,ev,long):
    if op in INH: return [INH[op]]
    if op in BR or op=="bsr":
        t=ev(a[0]); d=t-pc-2; c=0xAD if op=="bsr" else 0x20+BR[op]
        if long: return [0xCD if op=="bsr" else 0xCC,t>>8,t&255] if op in("bsr","bra") else [c^1,3,0xCC,t>>8,t&255]
        if not -128<=d<=127: raise Err("long")
        return [c,d&255]
    if op in("bset","bclr"): return [0x10+2*ev(a[0])+(op=="bclr"),ev(a[1])]
    if op in("brset","brclr"):
        d=ev(a[2])-pc-3
        if not -128<=d<=127: raise Err("too far")
        return [2*ev(a[0])+(op=="brclr"),ev(a[1]),d&255]
    if op[:-1] in RMW and op[-1] in "ax" and not a: return [(0x40 if op[-1]=="a" else 0x50)+RMW[op[:-1]]]
    if op in RMW:
        if len(a)==2: v=ev(a[0]) if a[0] else 0; return [0x70+RMW[op]] if v==0 else [0x60+RMW[op],v]
        return [0x30+RMW[op],ev(a[0])]
    if op in OPS:
        c=OPS[op]
        if a[0][:1]=="#": return [0xA0+c,ev(a[0][1:])&255]
        v=ev(a[0]) if a[0] else 0
        if len(a)==2:
            if v==0: return [0xF0+c]
            return [0xE0+c,v] if v<256 and not long else [0xD0+c,v>>8,v&255]
        return [0xB0+c,v] if v<256 else [0xC0+c,v>>8,v&255]
    raise Err("not known "+op)
