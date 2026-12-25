# pack.py g.ihx OUT.tap : tape as a row of signs 0 and 1 (short and long waves). A file name with .bin at its end gives the program alone, as it lies in the memory from 8000
import sys
from ihx import read,flat
m=read(sys.argv[1]); assert max(m)<0x7000; g=flat(m,0,0x7000)[:max(m)+1]; o=sys.argv[2]
p=b"\xf3\x21\x10\x80\x11\x00\x00\x01"+len(g).to_bytes(2,"little")+b"\xed\xb0\xc3\x00\x00\x00"+g		# di, moves the game to 0000 and starts it
assert len(p)-len(g)==16
if o.endswith(".bin"): open(o,"wb").write(p); sys.exit()
w=lambda v: v.to_bytes(2,"little")
h=(b"\x01"+b"BENCHMARK\r".ljust(17,b"\0")+w(len(p))+w(0x8000)+w(0x8000)).ljust(128,b"\0")		# kind 1 machine program, name, length, address, start
bits=lambda b: "".join("1"+format(v,"08b") for v in b)
def block(b,lead,mark): return "0"*lead+"1"*mark+"0"*mark+"1"+bits(b)+bits((sum(bin(v).count("1") for v in b)&0xffff).to_bytes(2,"big"))+"1"
open(o,"w").write(block(h,11000,40)+block(p,5500,20)+"0"*200)
