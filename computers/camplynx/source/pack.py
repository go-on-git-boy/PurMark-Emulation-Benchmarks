# pack.py g.ihx OUT.tap : a tape file for MLOAD "BENCH": name, M, length, where to, program, sum twice, start
import sys
from ihx import read,flat
m=read(sys.argv[1]); a=max(m)+1; b=flat(m,0x6800,0xC000,0)[:a-0x6800]; w=lambda v: v.to_bytes(2,"little"); s=sum(b)&255
open(sys.argv[2],"wb").write(b'"BENCH"M'+w(len(b))+w(0x6800)+b+bytes([s,s])+w(0x6800)+b"\x68")
