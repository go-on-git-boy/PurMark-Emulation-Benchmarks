# pack.py g.ihx OUT : a tape file .cmt with a machine program for the command L of the monitor: 3A, the address, blocks of 255 bytes
import sys
from ihx import read,flat
m=read(sys.argv[1]); a=max(m)+1; b=flat(m,0x8000,0xD400,0)[:a-0x8000]; s=lambda v: bytes([-sum(v)&255]); h=b"\x80\x00"; o=b"\x3a"+h+s(h)
for i in range(0,len(b),255): c=b[i:i+255]; c=bytes([len(c)])+c; o+=b"\x3a"+c+s(c)
open(sys.argv[2],"wb").write(o+b"\x3a\x00\x00")
