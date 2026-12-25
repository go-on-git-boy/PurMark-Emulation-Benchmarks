# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing. It copies itself to the memory, switches the memory on and waits with the two jumps at 0000 and 0005 that MAME takes for a sign of CP/M, so that it loads a program at 0100
import sys,os
d=sys.argv[1]+"/smc777"; os.makedirs(d,exist_ok=True)
b=bytearray(b"\xff"*0x4000)
b[0:3]=b"\xC3\x20\x00"; b[5:8]=b"\xC3\x00\xF0"
b[0x20:0x20+22]=bytes([0xF3,0x31,0,0xF0,0x21,0,0,0x11,0,0,0x01,0x60,0,0xED,0xB0,0x3E,0x10,0xD3,0x1C,0x00,0x18,0xFE])
for n in ("smcrom.dat","smcrom.v2"): open(d+"/"+n,"wb").write(b)
open(d+"/kanjirom.dat","wb").write(bytes(0x23400))
