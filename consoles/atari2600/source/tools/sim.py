# sim.py ROM FROM TO : a 6507 that counts cycles; checks that every double line gets its sample and every picture has 262 lines
import sys
from py65.devices.mpu6502 import MPU
rom=open(sys.argv[1],'rb').read(); A,B=int(sys.argv[2]),int(sys.argv[3])
LBL={}
import re,glob
for n in sys.argv[4:]:
    for m in re.findall(r"al ([0-9A-F]+) \.([\w:]+)",open(n+".lbl").read()): LBL.setdefault(int(m[0],16),m[1])
def near(pc):
    k=[a for a in LBL if a<=pc and a>=0xF000]; a=max(k) if k else 0; return "%04X %s+%d"%(pc,LBL.get(a,'?'),pc-a)
class Mem:
    def __init__(s): s.ram=[0]*128; s.bank=0; s.cyc=0; s.ev=[]; s.stall=False; s.idx=0
    def __getitem__(s,a):
        a&=0x1FFF
        if a&0x1000:
            o=a&0xFFF; return rom[(255 if o&0x800 else s.bank)*2048+(o&0x7FF)]
        if a&0x80: return s.ram[a&127]
        return 0
    def __setitem__(s,a,v):
        a&=0x1FFF
        if a==0x3F: s.bank=v
        elif a&0x80 and not a&0x1000: s.ram[a&127]=v
        elif a<0x40:
            if a==2: s.stall=True
            s.ev.append((a,v))
m=Mem(); c=MPU(memory=m,pc=0xF800); fr=0; last=0; t=0; line0=0; bad=0; vs=None; full=0; frames=[]; mx=0; snd=open('sound.bin','rb').read(); pl=[]
while fr<=B and bad<25:
    pc=c.pc; p=c.processorCycles; c.step(); d=c.processorCycles-p; t+=d
    ev=m.ev
    if ev:
        for a,v in ev:
            if a==0 and v&2:
                if vs is not None and t//76-vs!=262 and fr>=A: print("picture",fr,"has",t//76-vs,"lines"); bad+=1
                vs=t//76; fr+=1
            if a==0x19:
                pl.append(v&15)
                L=t//76
                if fr>=A and L-last!=2: print("picture",fr,"line",L-(vs or 0),"sample after",L-last,"lines, at cycle",t%76,near(pc),[near((m.ram[(c.sp+1+i)&127]|m.ram[(c.sp+2+i)&127]<<8)) for i in (0,2)]); bad+=1
                last=L
        ev.clear()
    if m.stall:
        if fr>=A and t%76>73 or t%76==0 and fr>=A: pass
        t+=(-t)%76; m.stall=False
print("ok" if not bad else "bad",fr)
p=bytes(pl); k=max(range(12),key=lambda k:sum(a==b for a,b in zip(p[k:k+40000],snd))); n=min(len(p)-k,len(snd)); w=[i for i in range(n) if p[k+i]!=snd[i]]
print('samples',n,'wrong',len(w),[(i//131,i%131) for i in w[:5]],'check number %02X%02X%02X%02X'%(m.ram[3],m.ram[2],m.ram[1],m.ram[0]))
