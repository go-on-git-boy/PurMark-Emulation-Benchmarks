# pack.py OUT.co : a machine program for the Model 100: first address, length, start, then the bytes. Checks that it does not reach the memory of the game
import re,sys,glob
s={m[1]:int(m[2],16) for m in re.finditer(r"(?m)^(\S+)\s+= \$([0-9A-F]+)",open(glob.glob("*.map")[0]).read())}
open("g.symbols","w").write("".join(f"{v&0xFFFF:08X}  {k}\n" for k,v in s.items()))
b=open("g_code_start.bin","rb").read()[:s["DATA_END_"]-0xC000]
print("program",len(b),"of",0xEA00-0xC000); assert len(b)<0x2A00
w=lambda v: v.to_bytes(2,"little")
open(sys.argv[1],"wb").write(w(0xC000)+w(len(b))+w(0xC000)+b)
