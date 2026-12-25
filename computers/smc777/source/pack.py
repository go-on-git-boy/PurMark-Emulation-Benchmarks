# pack.py g.ihx OUT.COM : a program for CP/M, as it lies in the memory from 0100
import sys
from ihx import read,flat
m=read(sys.argv[1]); assert max(m)<0x6400; open(sys.argv[2],"wb").write(flat(m,0x100,0x6400)[:max(m)+1-0x100])
