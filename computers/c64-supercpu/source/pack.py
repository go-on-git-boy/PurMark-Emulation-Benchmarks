# pack.py g.bin OUT.prg : the program as it is, with its address (0801) in front
import sys
b=open(sys.argv[1],"rb").read(); assert b[:2]==b"\x01\x08"; print("program ends",hex(0x7FF+len(b))); open(sys.argv[2],"wb").write(b)
