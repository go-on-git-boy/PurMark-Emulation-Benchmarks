# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing: it does nothing until the emulator puts the program into the memory
import sys,os
d=sys.argv[1]+"/mc10"; os.makedirs(d,exist_ok=True); b=bytearray(8192); b[0:3]=bytes([0x0F,0x20,0xFE])	# SEI, wait
for a in range(0x1FF0,0x2000,2): b[a:a+2]=b"\xE0\x00"
open(d+"/mc10.rom","wb").write(b); d=sys.argv[1]+"/alice"; os.makedirs(d,exist_ok=True); open(d+"/alice.rom","wb").write(b)
