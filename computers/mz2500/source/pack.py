# pack.py g.ihx OUT.d88 : a floppy disk of 640 KB (2DD, 80 tracks, 2 sides, 16 sectors of 256) that starts by itself. A file name with .bin at its end gives the program alone, as it lies in the memory from 0000
import sys
from ihx import read,flat
m=read(sys.argv[1]); assert max(m)<0x7000; p=flat(m,0,0x7000)[:max(m)+1]; o=sys.argv[2]
if o.endswith(".bin"): open(o,"wb").write(p); sys.exit()
w=lambda v: v.to_bytes(2,"little")
h=(b"\x01IPLPRO"+b"BENCHMARK\r").ljust(20,b"\r")+w(len(p))+w(0)+w(0); h=h.ljust(30,b"\0")+w(16)		# kind, name, length, address, first sector
d=bytearray(80*2*16*256); d[0:32]=h; d[16*256:16*256+len(p)]=p; d=bytes(255-v for v in d)		# this computer keeps all bits the other way round on its disks
T=[]; b=bytearray()
for t in range(160):
    T.append(0x2B0+len(b))
    for s in range(16): b+=bytes([t>>1,t&1,s+1,1])+w(16)+bytes(8)+w(256)+d[(t*16+s)*256:(t*16+s+1)*256]
open(o,"wb").write(b"MZ-2500 BENCHMARK".ljust(27,b"\0")+b"\x10"+(0x2B0+len(b)).to_bytes(4,"little")+b"".join(a.to_bytes(4,"little") for a in T).ljust(656,b"\0")+b)
