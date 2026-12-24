# pack.py g.ihx OUT.cmd : a program file of the disk systems
import sys
from ihx import read
m=read(sys.argv[1]); a=sorted(m); r=[]
for x in a:
    if r and r[-1][1]==x: r[-1][1]=x+1
    else: r.append([x,x+1])
o=b"\x05\x06BENCH "; assert max(x for x in a if x<0xBF00)<0xBF00
for p,q in r:
    print("%04X-%04X"%(p,q))
    while p<q: n=min(256,q-p); o+=bytes([1,(n+2)&255])+p.to_bytes(2,"little")+bytes(m[x] for x in range(p,p+n)); p+=n
open(sys.argv[2],"wb").write(o+b"\x02\x02\x00\x52")
