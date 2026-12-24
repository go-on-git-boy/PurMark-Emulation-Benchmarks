# pack.py g.ihx OUT : a tape for the command SYSTEM: 66, 55, a name of six letters, blocks of 256 bytes, the address of the start
import sys
from ihx import read,flat
m=read(sys.argv[1]); a=max(m)+1; b=flat(m,0x5800,0xAA40,0)[:a-0x5800]; o=b"\x66\x55BENCH "
for i in range(0,len(b),256): c=b[i:i+256]; h=(0x5800+i).to_bytes(2,"little"); o+=b"\x3c"+bytes([len(c)&255])+h+c+bytes([sum(h+c)&255])
open(sys.argv[2],"wb").write(o+b"\x78\x00\x58")
