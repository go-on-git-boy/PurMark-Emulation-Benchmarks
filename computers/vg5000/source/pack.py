# pack.py g.ihx OUT.bin : the program as it lies in the memory from 4C00 (hexadecimal) on, it starts there
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
e=max(m); print("program ends at %04X of 7A00"%e); assert min(m)==0x4C00 and e<0x7A00
open(sys.argv[2],"wb").write(bytes(m.get(i,0) for i in range(0x4C00,e+1)))
