# pack.py g.ihx OUT.rom : a cartridge of 32 KB
import sys
from ihx import read,flat
m=read(sys.argv[1]); assert max(m)<0x6000; open(sys.argv[2],"wb").write(flat(m,0,0x8000))
