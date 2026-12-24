# pack.py g.ihx l.ihx OUT.rom : cartridge of 64 KB: piece 0 the beginning, 1 to 4 what goes to 4000 to BFFF, 5 and 6 what goes to C800 to EFFF
import sys
from ihx import read
m=read(sys.argv[1]); top=max(a for a in m if a<0xC000); print("program ends",hex(top)); assert top<0xA400
s=open("spr.bin","rb").read(); l=read(sys.argv[2]); b=bytes(l.get(i,0) for i in range(0x4000,0x6000))+bytes(m.get(i,0) for i in range(0x4000,0xA400))+s[0xA400:0xC000]+s[0xC800:0xF000]
open(sys.argv[3],"wb").write(b.ljust(0x10000,b"\0"))
