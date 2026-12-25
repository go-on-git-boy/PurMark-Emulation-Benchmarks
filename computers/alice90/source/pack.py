# pack.py OUT.c10 : a tape for the Alice 32 and 90 with one machine program: a leader, the block with the name and the addresses, the blocks of the program, the last block. Checks that it does not reach the memory of the game
import re,sys
s={m[2]:int(m[1],16) for m in re.finditer(r"(?m)^([0-9A-Fa-f]+)\s+\S*\s*(\S+)$",open("g.map").read())}
open("g.symbols","w").write("".join(f"{v&0xFFFF:08X}  {k}\n" for k,v in s.items()))
BASE=0x4700; b=open("g.bin","rb").read()[BASE:]; b=b[:s["__bss"]-BASE]
print("program",len(b),"memory to %04X"%(s["__bss"]+s["__bss_size"])); assert s["__bss"]+s["__bss_size"]<0x8E00
w=lambda v: v.to_bytes(2,"big")
def block(t,d): return bytes([0x55,0x3C,t,len(d)])+d+bytes([(t+len(d)+sum(d))&255,0x55])
o=b"\x55"*128+block(0,b"BENCH   "+bytes([2,0,0])+w(BASE)+w(BASE))+b"\x55"*128
for i in range(0,len(b),255): o+=block(1,b[i:i+255])
open(sys.argv[1],"wb").write(o+block(255,b""))
