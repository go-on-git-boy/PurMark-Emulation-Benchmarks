# pack.py g.ihx OUT.bac : one byte, then the memory from C000 on, the way the emulator puts a BASIC program into the memory. Start: Z=CALL(49152)
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
e=max(m); print("program ends at %04X of F600"%e); assert min(m)==0xC000 and e<0xF600
open(sys.argv[2],"wb").write(b"\0"+bytes(m.get(i,0) for i in range(0xC000,e+1)))
