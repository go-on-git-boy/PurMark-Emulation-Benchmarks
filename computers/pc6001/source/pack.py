# pack.py g.ihx OUT : a cartridge of 16 KB with the packed program
import sys,subprocess
from ihx import read,flat
m=read(sys.argv[1]); a=max(m)+1; open("p","wb").write(flat(m,0x9A00,0xEC00,0)[:a-0x9A00])
subprocess.run("gcc -O2 -w -o lz lz.c && ./lz p p.lz && sdasz80 -o cart.rel cart.s && sdldz80 -i cart.ihx cart.rel",shell=True,check=True)
c=read("cart.ihx"); b=bytes(c[i] for i in range(0x4000,max(c)+1))+open("p.lz","rb").read(); print("cartridge",len(b),"of 16384"); assert len(b)<=16384
open(sys.argv[2],"wb").write(b.ljust(16384,b"\xff"))
