import sys
from ihx import *
m=read(sys.argv[1]); open(sys.argv[2],"wb").write(flat(m,0x100,max(m)+1))
