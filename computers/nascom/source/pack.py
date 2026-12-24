# pack.py g.ihx OUT.nas : the program as lines of text, the way the computer's own monitor writes and reads it. Start: E 1000
import sys
from ihx import read
m=read(sys.argv[1]); a=0x1000; e=max(k for k in m if k<0x5f00); assert min(m)>=a; t={k:v for k,v in m.items() if k>=0x5f00}; assert min(t)>=0x5f00 and max(t)<0x5f40; print("program ends at %04X of 5F00"%e)
f=open(sys.argv[2],"w",newline="")
for lo,hi in ((a,e),(0x5f00,0x5F3F)):
    for i in range(lo,hi+1,8): b=[m.get(i+j,0) for j in range(8)]; f.write("%04X "%i+" ".join("%02X"%v for v in b)+" %02X\r\n"%((i>>8)+(i&255)+sum(b)&255))
f.write(".\r\n")
