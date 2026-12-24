# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing: it waits
import sys,os
b=bytes([0xF3,0x31,0,0x7F,0x21,0,0x70,0x11,1,0x70,1,0xFF,1,0x36,0x20,0xED,0xB0,0x18,0xFE])
for m in ("laser210",):
    d=sys.argv[1]+"/"+m; os.makedirs(d,exist_ok=True); open(d+"/vtechv20.u09","wb").write(b.ljust(0x2000,b"\0")); open(d+"/vtechv20.u10","wb").write(bytes(0x2000))
d=sys.argv[1]+"/laser310"; os.makedirs(d,exist_ok=True); open(d+"/vtechv20.u12","wb").write(b.ljust(0x4000,b"\0"))
