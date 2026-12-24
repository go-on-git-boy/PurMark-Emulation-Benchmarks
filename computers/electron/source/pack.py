# pack.py g.bin OUT : the two halves of the cartridge, 16 KB each
import sys
a=open(sys.argv[1],"rb").read(); b=open("ram.bin","rb").read(); print("program",len(a.rstrip(b"\0")),"of 16384, for the memory",len(b)); assert len(a)==16384 and len(b)<=16128
open(sys.argv[2],"wb").write(a+(bytes(16)+b).ljust(16384,b"\xff"))
