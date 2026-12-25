# pack.py g.ihx OUT.COM : a program for CP/M, from 0100 on
import sys
from ihx import read,flat
m=read(sys.argv[1]); assert max(m)<0x7000; open(sys.argv[2],"wb").write(flat(m,0x100,0x7000)[:max(m)+1-0x100])
