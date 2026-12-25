# pack.py OUT.bin : the program as it lies in the memory from 9000 (hexadecimal) on, it starts there
import re,sys,glob
s={m[1]:int(m[2],16) for m in re.finditer(r"(?m)^(\S+)\s+= \$([0-9A-F]+)",open(glob.glob("*.map")[0]).read())}
open("g.symbols","w").write("".join(f"{v&0xFFFF:08X}  {k}\n" for k,v in s.items()))
b=open("g_code_start.bin","rb").read()[:s["DATA_END_"]-0x9000]
print("program",len(b),"of",0x2C00); assert len(b)<0x2C00
open(sys.argv[1],"wb").write(b)
