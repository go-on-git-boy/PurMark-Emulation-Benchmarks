# pack.py g.ihx OUT.dck : a cartridge of 24 KB for the dock, 8000 to DFFF
import sys
from ihx import read
m=read(sys.argv[1]); e=max(m)+1; print("program ends at %04X of E000"%e); assert e<=0xE000 and min(m)==0x8000
open(sys.argv[2],"wb").write(bytes([0,0,0,0,0,2,2,2,0])+bytes(m.get(i,0) for i in range(0x8000,0xE000)))
