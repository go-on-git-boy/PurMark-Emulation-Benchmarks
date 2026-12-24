# pack.py g.ihx OUT : a .vz file with a machine program
import sys
from ihx import read,flat
m=read(sys.argv[1]); a=max(m)+1; b=flat(m,0x8000,0xE000,0)[:a-0x8000]
open(sys.argv[2],"wb").write(b"VZF0"+b"BENCH".ljust(17,b"\0")+b"\xf1"+(0x8000).to_bytes(2,"little")+b)
