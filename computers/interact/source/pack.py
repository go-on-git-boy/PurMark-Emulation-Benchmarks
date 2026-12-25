# pack.py OUT.bin : the program as it lies in the memory from 4A00 (hexadecimal) on, it starts there. Checks that it does not reach the memory of the game
import re,sys,glob
s={m[1]:int(m[2],16) for m in re.finditer(r"(?m)^(\S+)\s+= \$([0-9A-F]+)",open(glob.glob("*.map")[0]).read())}
open("g.symbols","w").write("".join(f"{v&0xFFFF:08X}  {k}\n" for k,v in s.items()))
b=open("g_code_start.bin","rb").read()[:s["DATA_END_"]-0x4A00]
print("program",len(b),"of",0x7400-0x4A00); assert len(b)<0x2A00
open(sys.argv[1],"wb").write(b)
