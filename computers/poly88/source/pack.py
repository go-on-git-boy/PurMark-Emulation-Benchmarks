# pack.py OUT.img : the program in records for the memory, as the monitor program of the Poly-88 keeps them on tape: name, number, length, address, kind, up to 256 bytes. Kind 3 starts it. 300 (hexadecimal) empty bytes come first
import re,sys,glob
s={m[1]:int(m[2],16) for m in re.finditer(r"(?m)^(\S+)\s+= \$([0-9A-F]+)",open(glob.glob("*.map")[0]).read())}
open("g.symbols","w").write("".join(f"{v&0xFFFF:08X}  {k}\n" for k,v in s.items()))
b=open("g_code_start.bin","rb").read()[:s["DATA_END_"]-0x2000]
print("program",len(b),"of",0x5000-0x2000); assert len(b)<0x3000
w=lambda v: v.to_bytes(2,"little"); o=bytes(0x300); n=0
for i in range(0,len(b),256): d=b[i:i+256]; o+=b"BENCH   "+w(n)+bytes([len(d)&255])+w(0x2000+i)+b"\0"+d; n+=1
open(sys.argv[1],"wb").write(o+b"BENCH   "+w(n)+b"\1"+w(0x2000)+b"\3\0")
