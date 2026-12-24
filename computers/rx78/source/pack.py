# pack.py g.ihx OUT.bin : a cartridge of 32 KB
import sys
from ihx import read,flat
open(sys.argv[2],"wb").write(flat(read(sys.argv[1]),0x2000,0xa000))
