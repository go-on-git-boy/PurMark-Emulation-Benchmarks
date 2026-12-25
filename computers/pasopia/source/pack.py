# pack.py g.ihx OUT.bin : the program for the memory from 8000 (hexadecimal) on, it starts there and moves itself to 0000
import sys
from ihx import read,flat
m=read(sys.argv[1]); assert max(m)<0x7000; g=flat(m,0,0x7000)[:max(m)+1]
p=b"\xf3\x3e\x02\xd3\x3c\x21\x13\x80\x11\x00\x00\x01"+len(g).to_bytes(2,"little")+b"\xed\xb0\xc3\x00\x00"+g		# di, memory in place of BASIC, moves the game to 0000 and starts it
assert len(p)-len(g)==0x13; open(sys.argv[2],"wb").write(p)
