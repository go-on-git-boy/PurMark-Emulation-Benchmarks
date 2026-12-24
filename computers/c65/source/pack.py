# pack.py g.bin OUT.prg : the program with its address (2001) in front
import sys
b=open(sys.argv[1],"rb").read(); assert b[:2]==b"\x01\x20" and len(b)-0x2001<=0x4C00; print("program ends",hex(0x8000+len(b)-0x2001)); open(sys.argv[2],"wb").write(b)
