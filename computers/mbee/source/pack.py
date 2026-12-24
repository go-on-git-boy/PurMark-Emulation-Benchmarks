# pack.py g.ihx OUT.bee : the program from 0900 on, where it also starts
import sys
from ihx import read
m=read(sys.argv[1]); a,e=0x0900,max(m); assert min(m)>=a and e<0x6000; print("program ends at %04X of 6000"%e)
open(sys.argv[2],"wb").write(bytes(m.get(i,0) for i in range(a,e+1)))
