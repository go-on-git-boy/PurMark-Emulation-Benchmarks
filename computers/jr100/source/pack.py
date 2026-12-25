# pack.py OUT.prg : a program for the emulators of the JR-100: the word PROG, version 1, name, first address, length, "not BASIC", the bytes. Checks that it does not reach the memory of the game
import re,sys
s={m[2]:int(m[1],16) for m in re.finditer(r"(?m)^([0-9A-Fa-f]+)\s+\S*\s*(\S+)$",open("g.map").read())}
open("g.symbols","w").write("".join(f"{v&0xFFFF:08X}  {k}\n" for k,v in s.items()))
BASE=0x1000; b=open("g.bin","rb").read()[BASE:]; b=b[:s["__bss"]-BASE]
print("program",len(b),"memory to %04X"%(s["__bss"]+s["__bss_size"])); assert s["__bss"]+s["__bss_size"]<0x3F00
l=lambda v: v.to_bytes(4,"little")
open(sys.argv[1],"wb").write(b"PROG"+l(1)+l(5)+b"BENCH"+l(BASE)+l(len(b))+l(1)+b)
