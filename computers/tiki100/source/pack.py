# pack.py g.ihx OUT.COM : a program for KP/M (CP/M). The part for the upper memory (from EE00 on) lies behind the game, start.s moves it
import sys
from ihx import read,flat
m=read(sys.argv[1]); hi={a:v for a,v in m.items() if a>=0xEE00}; lo={a:v for a,v in m.items() if a<0xEE00}
e=max(lo)+1; n=max(hi)+1-0xEE00; assert e+n<0x7000; g=bytearray(flat(lo,0x100,0x7000)[:e-0x100]); g[3:7]=e.to_bytes(2,"little")+n.to_bytes(2,"little")
open(sys.argv[2],"wb").write(bytes(g)+flat(hi,0xEE00,0x10000)[:n])
