# rom.py CODE ASSETS OUT : bank 0 with the header, then the other banks
import sys
c=bytearray(open(sys.argv[1],"rb").read()); assert len(c)<=0x7FB0; print("program",len(c)); c=c.ljust(32768,b"\0")
c[0x7FB0:0x7FB6]=b"01EBGM"; c[0x7FBD]=6 # work RAM of the Super FX chip: 64 KB
c[0x7FC0:0x7FD5]=b"PURMARK BENCHMARK".ljust(21); c[0x7FD5:0x7FE0]=bytes([0x20,0x14,11,0,1,0x33,0,0xFF,0xFF,0,0])
v=lambda *a: b"".join(x.to_bytes(2,"little") for x in a)
c[0x7FE0:]=v(0,0,0x10C,0x10C,0,0x108,0,0x10C, 0,0,0x10C,0,0,0x108,0x8000,0x10C)
r=c+open(sys.argv[2],"rb").read(); assert len(r)==2097152; s=sum(r)&65535; r[0x7FDC:0x7FE0]=v(s^65535,s); open(sys.argv[3],"wb").write(r)
