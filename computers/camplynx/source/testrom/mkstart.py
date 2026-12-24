# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: sets the picture chip to 32 signs of 4 lines, 62 rows, and waits
import sys,os
b=bytes([0xf3,0x31,0,0x90,0x21,0x20,0,0x06,16,0x78,0x3d,0xd3,0x86,0x7e,0xd3,0x87,0x23,0x10,0xf6,0x18,0xfe]).ljust(32,b"\0")
r=[0,0,0,0,0,0x20,3,0,69,62,2,77,0x24,36,32,47]	# registers 15 to 0: 48 signs a line, 78 rows and 2 lines
b+=bytes(r)
d=sys.argv[1]+"/lynx96k"; os.makedirs(d,exist_ok=True)
for n,l in (("lynx9646.ic46",8192),("lynx9645.ic45",8192),("lynx9644.ic44",4096),("skorprom.ic44",8192),("danish96k3.ic44",8192),("dosrom.rom",8192)): open(d+"/"+n,"wb").write(b.ljust(l,b"\0"))
