# pack.py g.ihx OUT : a cartridge of 16 KB with the program in two packed parts: one from C000 on, one behind the start code at E000
import sys,subprocess
from ihx import read,flat
m=read(sys.argv[1]); a=max(m)+1; assert a<=0xA000; p=flat(m,0x4000,0xA000,0)[:a-0x4000]
subprocess.run("gcc -O2 -w -o lz lz.c",shell=True,check=True)
def lz(b): open("p","wb").write(b); subprocess.run("./lz p p.lz",shell=True,check=True,stdout=subprocess.DEVNULL); return open("p.lz","rb").read()
n=len(p)//2
while len(lz(p[:n+256]))<=8192: n+=256
x,y=lz(p[:n]),lz(p[n:])
KEY=next(k for k in range(256) if (sum([k,0x4b,0x9c,0xb5,0xb0,0xa8,0x6c,0xac,0x64,0xcc,0xa8,0x06])+78)&255==0x70)	# the sum of the mark gives the scrambling: 0
open("c.s","w").write(open("cart.s").read().replace("KEY",str(KEY)).replace("SECOND",str(0x4000+n))); subprocess.run("sdasz80 -o c.rel c.s && sdldz80 -i c.ihx c.rel",shell=True,check=True); c=read("c.ihx"); y=bytes(c[i] for i in range(0xE000,max(c)+1))+y
print("program",len(p),"of 24576, packed",len(x),"and",len(y),"of 8192 each"); assert len(y)<=8192
open(sys.argv[2],"wb").write(x.ljust(8192,b"\xff")+y.ljust(8192,b"\xff"))
