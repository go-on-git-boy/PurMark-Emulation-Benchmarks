# pack.py g.ihx OUT : a tape file .mzf with a machine program
import sys
from ihx import read,flat
m=read(sys.argv[1]); a=max(m)+1; b=flat(m,0x1200,0x6000,0)[:a-0x1200]
open(sys.argv[2],"wb").write(b"\x01"+b"BENCHMARK".ljust(17,b"\r")+len(b).to_bytes(2,"little")+b"\x00\x12\x00\x12"+bytes(104)+b)
