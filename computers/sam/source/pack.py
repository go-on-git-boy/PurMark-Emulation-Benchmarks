# pack.py g.ihx OUT.mgt : a disk that starts itself: our own first sector on track 4, then the program
import sys,subprocess
from ihx import read,flat
b=flat(read(sys.argv[1]),0,0x6000,0)
subprocess.run("sdasz80 -o boot.rel boot.s && sdldz80 -i boot.ihx boot.rel",shell=True,check=True)
s=flat(read("boot.ihx"),0x8000,0x8200,0); d=bytearray(819200); at=[]
for n in range(1+len(b)//512): t,q=divmod(n,10); at.append((4+t)*10240+q*512)
for a,x in zip(at,[s]+[b[i:i+512] for i in range(0,len(b),512)]): d[a:a+512]=x
open(sys.argv[2],"wb").write(d)
