# pack.py g.ihx OUT.rom : a cartridge of 32 KB
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
assert max(m)<0xC000; print("size",max(m)-0x4000)
open(sys.argv[2],"wb").write(bytes(m.get(i,255) for i in range(0x4000,0xC000)))
