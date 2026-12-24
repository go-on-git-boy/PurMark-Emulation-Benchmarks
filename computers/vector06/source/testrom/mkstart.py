# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing: copies the cartridge to the memory from 0100, zeros below it, then waits for the key F12
import sys,os
d=sys.argv[1]+"/vector06"; os.makedirs(d,exist_ok=True)
p=[0xF3,0x3E,0x82,0xD3,4,		# port 4: the second 8255, B is read
0x21,0,0,0x36,0,0x2C,0xC2,8,0,		# 0000-00FF = 0
0x24,					# hl = 0100
0x11,0,0,				# de = 0000
0x7A,0xF6,0x80,0xD3,5,0x7B,0xD3,7,0xDB,6,0x77,0x23,0x13,0x7A,0xFE,0x5F,0xC2,18,0,	# 24 KB
0xC3,37,0]
open(d+"/unboot32k.rt","wb").write(bytes(p).ljust(32768,b"\xff"))
for n,l in (("unboot2k",2048),("coman",2048),("bootbyte",2048),("bootos",512),("boot512",512)): open(d+"/"+n+".rt","wb").write(bytes(p).ljust(l,b"\xff"))
