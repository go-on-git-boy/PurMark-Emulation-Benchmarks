# pack.py g.ihx OUT.bin : the program as it lies in the memory from 4000 (hexadecimal) on, it starts there
import sys
from ihx import read,flat
m=read(sys.argv[1]); assert max(m)<0xA400; open(sys.argv[2],"wb").write(flat(m,0x4000,0xA400)[:max(m)+1-0x4000])
