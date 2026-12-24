import sys
from ihx import *
open(sys.argv[2],"wb").write(flat(read(sys.argv[1]),0,32768))
