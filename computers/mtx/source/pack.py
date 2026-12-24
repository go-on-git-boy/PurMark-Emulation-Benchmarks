import sys
from ihx import *
m=read(sys.argv[1]); d=flat(m,0x4000,max(m)+1); open(sys.argv[2],"wb").write(bytes([0,0x40,len(d)&255,len(d)>>8])+d) # first address, length, program
