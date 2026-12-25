# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: choose plug-in ROM F0 and go to its beginning, whose address stands at 600A
import sys,os
A=24
r=bytearray(8192); r[0]=16; p=bytes([0x98, 0x40|A,0xA8,0xF0,0xB2,0x18,0xFF, 0x40|A,0xB1,0x0A,0x60,0x8B, 0x44,A,0xA1]); r[16:16+len(p)]=p
d=sys.argv[1]+"/hp85"; os.makedirs(d,exist_ok=True)
for n,v in (("romsys1.bin",r),("romsys2.bin",bytes(8192)),("romsys3.bin",bytes(8192)),("rom000.bin",bytes(8192)),("chrgen.bin",bytes(1024)),("prt_chrgen.bin",bytes(1024))): open(d+"/"+n,"wb").write(v)
