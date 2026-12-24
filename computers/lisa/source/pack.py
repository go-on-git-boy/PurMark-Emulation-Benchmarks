# pack.py BIN OUT : a disk image in the Disk Copy 4.2 form, one side, 400 KB
import sys,struct
d=bytearray(open(sys.argv[1],"rb").read()); n=(len(d)+511)//512-1; assert n<800; d[2:4]=struct.pack(">H",n)
print("program",len(d),"bytes,",n+1,"sectors of 800"); d=bytes(d).ljust(409600,b"\0")
tags=(b"game\xaa\xaa"+bytes(6)).ljust(9600,b"\0")	# AAAA marks a sector to start from
def total(b):
    c=0
    for (w,) in struct.iter_unpack(">H",b): c=(c+w)&0xffffffff; c=c>>1|(c&1)<<31
    return c
name=b"-not a Macintosh disk-"
open(sys.argv[2],"wb").write((bytes([len(name)])+name).ljust(64,b"\0")+struct.pack(">IIIIBBH",len(d),len(tags),total(d),total(tags[12:]),0,2,0x100)+d+tags)
