# pack.py IHX FILE : 4 KB cartridge out of the linker's file
import sys
b=bytearray(b'\xff'*4096); top=0
for l in open(sys.argv[1]):
    r=bytes.fromhex(l.strip()[1:]); n,a,t=r[0],r[1]*256+r[2],r[3]
    if t==0 and n and a<0x8000:
        if a+n>4096: sys.exit('too large: ends at %X'%(a+n))
        b[a:a+n]=r[4:4+n]; top=max(top,a+n)
open(sys.argv[2],'wb').write(b); print('used',top,'of 4096 bytes')
