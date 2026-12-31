# m6800.py: the 6800 for asm.py. Places below 256 get the short form
from asm import Err
INH=dict(nop=1,tap=6,tpa=7,inx=8,dex=9,clc=0xC,sec=0xD,cli=0xE,sei=0xF,sba=0x10,cba=0x11,tab=0x16,tba=0x17,daa=0x19,aba=0x1B,tsx=0x30,ins=0x31,pula=0x32,pulb=0x33,des=0x34,txs=0x35,psha=0x36,pshb=0x37,rts=0x39,rti=0x3B,wai=0x3E)
for i,n in {0:"neg",3:"com",4:"lsr",6:"ror",7:"asr",8:"asl",9:"rol",10:"dec",12:"inc",13:"tst",15:"clr"}.items(): INH[n+"a"]=0x40+i; INH[n+"b"]=0x50+i
MEM=dict(neg=0,com=3,lsr=4,ror=6,asr=7,asl=8,rol=9,dec=0xA,inc=0xC,tst=0xD,jmp=0xE,clr=0xF)
ACC={}
for i,n in enumerate(("sub","cmp","sbc",None,"and","bit","lda","sta","eor","adc","ora","add")):
    if n: ACC[n+"a"]=0x80+i; ACC[n+"b"]=0xC0+i
W=dict(cpx=0x8C,lds=0x8E,sts=0x8F,ldx=0xCE,stx=0xCF)
BR=dict(bra=0x20,bhi=0x22,bls=0x23,bcc=0x24,bcs=0x25,bne=0x26,beq=0x27,bpl=0x2A,bmi=0x2B)
def enc(op,a,pc,ev,long):
    if op in INH and not a: return [INH[op]]
    if op in BR or op=="bsr":
        d=ev(a[0])-(pc+2)
        if not long:
            if -128<=d<128: return [BR.get(op,0x8D),d]
            raise Err("long")
        t=ev(a[0]); j=[t>>8&255,t&255]
        return [0xBD]+j if op=="bsr" else [0x7E]+j if op=="bra" else [BR[op]^1,3,0x7E]+j
    if op=="jsr": t=ev(a[0]); return [0xBD,t>>8,t]
    x=len(a)==2 and a[1].lower()=="x"
    if op in MEM:
        t=ev(a[0]); return [0x60|MEM[op],t] if x else [0x70|MEM[op],t>>8,t]
    if op in ACC or op in W:
        c=ACC.get(op,W.get(op))
        if a[0][0]=="#": t=ev(a[0][1:]); return [c,t>>8,t] if op in W else [c,t]
        t=ev(a[0])
        if x: return [c|0x20,t]
        return [c|0x10,t] if 0<=t<256 else [c|0x30,t>>8,t]
    raise Err("unknown "+op)
