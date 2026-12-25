# pack.py OUT.s19 : Motorola S records, as the monitor program of the computer loads them (order L): 16 bytes a line for the memory from 0100, and the first address to run
import re,sys
s={m[2]:int(m[1],16) for m in re.finditer(r"(?m)^([0-9A-Fa-f]+)\s+\S*\s*(\S+)$",open("g.map").read())}
open("g.symbols","w").write("".join(f"{v&0xFFFF:08X}  {k}\n" for k,v in s.items()))
BASE=0x0100; b=open("g.bin","rb").read()[BASE:]; b=b[:s["__bss"]-BASE]
print("program",len(b),"memory to %04X"%(s["__bss"]+s["__bss_size"])); assert s["__bss"]+s["__bss_size"]<0x7E00
def rec(k,a,d): r=bytes([len(d)+3])+a.to_bytes(2,"big")+d; return f"S{k}{r.hex().upper()}{~sum(r)&255:02X}\n"
open(sys.argv[1],"w",newline="").write("".join(rec(1,BASE+i,b[i:i+16]) for i in range(0,len(b),16))+rec(9,BASE,b""))
