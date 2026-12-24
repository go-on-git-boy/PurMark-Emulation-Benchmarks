# pack.py g.bin OUT.prg : the program as the computer loads it
import sys
b=open(sys.argv[1],"rb").read(); print("size",len(b),"end",hex(0x11ff+len(b))); open(sys.argv[2],"wb").write(b)
