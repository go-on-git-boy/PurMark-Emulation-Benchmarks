# pack.py OUT.mot : Motorola S records: 32 bytes a line for the memory from 2100, and the first address to run. Checks that it does not reach the memory of the game
import re,sys
s={m[2]:int(m[1],16) for m in re.finditer(r"(?m)^([0-9A-Fa-f]+)\s+\S*\s*(\S+)$",open("g.map").read())}
open("g.symbols","w").write("".join(f"{v&0xFFFF:08X}  {k}\n" for k,v in s.items()))
BASE=0x2100; b=open("g.bin","rb").read()[BASE:]; b=b[:s["__bss"]-BASE]
print("program",len(b),"memory to %04X"%(s["__bss"]+s["__bss_size"])); assert s["__bss"]+s["__bss_size"]<0xAE00
def rec(k,a,d): r=bytes([len(d)+3])+a.to_bytes(2,"big")+d; return f"S{k}{r.hex().upper()}{~sum(r)&255:02X}\n"
open(sys.argv[1],"w",newline="").write(rec(0,0,b"BENCH")+"".join(rec(1,BASE+i,b[i:i+32]) for i in range(0,len(b),32))+rec(9,BASE,b""))
