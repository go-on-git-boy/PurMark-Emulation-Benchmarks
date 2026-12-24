# pack.py g.raw OUT.bin : where to load it, how long it is, the program
import sys
b=open(sys.argv[1],"rb").read(); b+=b"\0"*(len(b)&1); print("size",len(b),"end",hex(0x200+len(b))); open(sys.argv[2],"wb").write((0x200).to_bytes(2,"little")+len(b).to_bytes(2,"little")+b)
