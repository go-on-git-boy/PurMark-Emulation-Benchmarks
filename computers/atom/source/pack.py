# pack.py g.bin OUT : an .atm file: name, address, start, length, program
import sys,struct
a=open(sys.argv[1],"rb").read(); a=a.rstrip(b"\0")+b"\0"; print("program",len(a),"bytes, to",hex(0xC00+len(a))); pass
open(sys.argv[2],"wb").write(b"BENCH".ljust(16,b"\0")+struct.pack("<3H",0xC00,0xC00,len(a))+a)
