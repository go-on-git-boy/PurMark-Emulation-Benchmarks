# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing. The start file fills the memory with nothing and waits there. The 256 bytes that choose the memory were written anew: start program 0000 to 3FFF, screen memory 0000 to 7FFF, or 4000 to BFFF while the start program is seen
import sys,os
d=sys.argv[1]+"/kontiki"; os.makedirs(d,exist_ok=True)
b=bytes([0xF3,0x21,0,0xFF,0x36,0x3E,0x23,0x36,0x44,0x23,0x36,0xD3,0x23,0x36,0x1C,0x23,0x36,0x18,0x23,0x36,0xFE,0xC3,0,0xFF])	# at FF00: ld a,44, out (1C),a, wait
open(d+"/tikirom-1.30.u10","wb").write(b.ljust(0x2000,b"\xff"))
p=bytearray(256)
for a in range(256):
    k=a&7; off=a>>3&1; see=a>>4&1
    v=(4 if k<4 else 8) if off and see else 8 if off else (1 if k==0 else 2) if k<2 else 4 if see and k<6 else 8
    p[a]=v^255
open(d+"/53ls140.u4","wb").write(p)
