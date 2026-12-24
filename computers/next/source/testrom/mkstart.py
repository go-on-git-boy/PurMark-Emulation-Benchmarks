# mkstart.py FOLDER : our own test start file for MAME's Spectrum Next (tbblue): leaves the setting-up mode and waits for the program
import sys,os
d=sys.argv[1]+"/tbblue"; os.makedirs(d,exist_ok=True)
R=lambda r,v: bytes((0xED,0x91,r,v))
p=R(3,0xB3)+b"\x18\xFE"	# runs at 6000, because this memory goes away
c=b"\xF3\x31\x00\x70\x21\x20\x00\x11\x00\x60\x01\x10\x00\xED\xB0\xC3\x00\x60".ljust(0x20,b"\0")+p
b=c.ljust(0x2000,b"\0")
for n in ("boot-30100.bin","boot-30200-ab.bin","boot-30204.bin","boot-30204-ab.bin"): open(d+"/"+n,"wb").write(b)
