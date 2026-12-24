# pack.py g.ihx OUT.bin : a program file with a head: name, first step, first and last address
import sys
from ihx import read
m=read(sys.argv[1]); a,e=0x0100,max(m); assert min(m)>=a and e<0x6000; print("program ends at %04X of 6000"%e)
w=lambda v:v.to_bytes(2,"little")
open(sys.argv[2],"wb").write(b"\xe0\xe0\xe0\xe0\xe0\xe0\xe0BENCHMARK\x1a"+w(a)+w(a)+w(e)+bytes(m.get(i,0) for i in range(a,e+1)))
