# pack.py g.ihx OUT.dsk : a disk that starts by itself
import sys,subprocess
from ihx import read
m=read(sys.argv[1]); e=max(m)+1; print("program ends at %04X of 6000"%e); assert e<=0x6000
T=9*512; n=-(-e//T); g=bytes(m.get(i,0) for i in range(n*T))
open("b2.s","w").write(open("boot.s").read().replace("TRACKS",str(n))); subprocess.run("sdasz80 -o b2.rel b2.s && sdldz80 -i b2.ihx b2.rel",shell=True,check=True)
b=read("b2.ihx"); b=bytearray(b.get(0xF000+i,0) for i in range(512)); b[15]=(255-sum(b))&255; assert max(read("b2.ihx"))<0xF200
o=bytearray(b"MV - CPCEMU Disk-File\r\nDisk-Info\r\n".ljust(0x30,b"\0")+bytes([40,1])+(0x100+T).to_bytes(2,"little")).ljust(256,b"\0")
d=(bytes(b)+b"\xe5"*(T-512)+g).ljust(40*T,b"\xe5")
for t in range(40):
    h=b"Track-Info\r\n".ljust(16,b"\0")+bytes([t,0,0,0,2,9,0x2A,0xE5])+b"".join(bytes([t,0,s+1,2,0,0,0,0]) for s in range(9)); o+=h.ljust(256,b"\0")+d[t*T:t*T+T]
open(sys.argv[2],"wb").write(o)
