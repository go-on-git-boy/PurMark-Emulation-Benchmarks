# pack.py g.ihx OUT.COM : a program for CP/M. It is loaded at 0100 (hexadecimal) and first copies the game to 4000, because the lower memory gets hidden behind the ROM and the picture
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
e=max(m); print("program ends at %04X of 7800"%e); assert min(m)==0x4000 and e<0x7800
n=e+1-0x4000; W=lambda v:v.to_bytes(2,"little")
open(sys.argv[2],"wb").write(b"\xF3\x21"+W(0x10F+n)+b"\x11"+W(e)+b"\x01"+W(n)+b"\xED\xB8\xC3\x00\x40"+b"\0"+bytes(m.get(i,0) for i in range(0x4000,e+1)))
