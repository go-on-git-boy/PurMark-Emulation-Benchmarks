# c1802.py: the instructions of the console's processor (1802) for asm.py
from asm import Err
IMP=dict(idl=0,irx=0x60,ret=0x70,dis=0x71,ldxa=0x72,stxd=0x73,adc=0x74,sdb=0x75,shrc=0x76,smb=0x77,sav=0x78,mark=0x79,req=0x7A,seq=0x7B,nop=0xC4,ldx=0xF0,add=0xF4,sd=0xF5,shr=0xF6,sm=0xF7,shl=0xFE,shlc=0x7E,xor=0xF3,**{"or":0xF1,"and":0xF2})
REG=dict(ldn=0,inc=1,dec=2,lda=4,str=5,glo=8,ghi=9,plo=0xA,phi=0xB,sep=0xD,sex=0xE)
IMM=dict(adci=0x7C,sdbi=0x7D,smbi=0x7F,ldi=0xF8,ori=0xF9,ani=0xFA,xri=0xFB,adi=0xFC,sdi=0xFD,smi=0xFF)
BR=dict(br=0x30,bz=0x32,bdf=0x33,b1=0x34,bnz=0x3A,bnf=0x3B,bn1=0x3C)
def enc(op,a,pc,ev,long):
    if op in IMP: return [IMP[op]]
    if op in REG: return [REG[op]<<4|int(a[0],16)]
    if op in IMM: return [IMM[op],ev(a[0])]
    if op=="inp": return [0x68|ev(a[0])]
    if op=="call": t=ev(a[0]); return [0xD4,t>>8,t]
    if op in BR:
        t=ev(a[0])
        if not long:
            if (pc+1)>>8==t>>8: return [BR[op],t]
            raise Err("long")
        return [BR[op]|0xF0 if 0 else BR[op]-0x30+0xC0,t>>8,t]
    raise Err("unknown "+op)
