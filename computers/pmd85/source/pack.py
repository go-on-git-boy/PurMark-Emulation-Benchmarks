# pack.py OUT.ptp : a tape for the PMD 85 with one file, number 0, for the memory from 0100. Checks that it does not reach the memory of the game
import re,sys,glob
s={m[1]:int(m[2],16) for m in re.finditer(r"(?m)^(\S+)\s+= \$([0-9A-F]+)",open(glob.glob("*.map")[0]).read())}
open("g.symbols","w").write("".join(f"{v&0xFFFF:08X}  {k}\n" for k,v in s.items()))
b=open("g_code_start.bin","rb").read()[:s["DATA_END_"]-0x100]
print("program",len(b),"of",0x6000-0x100); assert len(b)<0x5F00
w=lambda v: v.to_bytes(2,"little")
h=b"\0?"+w(0x100)+w(len(b)-1)+b"BENCHMRK"; h=b"\xff"*16+b"\0"*16+b"\x55"*16+h+bytes([sum(h)&255]); assert len(h)==63
d=b+bytes([sum(b)&255]); open(sys.argv[1],"wb").write(w(63)+h+w(len(d))+d)
