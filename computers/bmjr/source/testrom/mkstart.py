# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: they do nothing until the emulator puts the program into the memory
import sys,os
d=sys.argv[1]+"/bmjr"; os.makedirs(d,exist_ok=True); b=bytearray(4096); b[0:3]=bytes([0x0F,0x20,0xFE])
for a in range(0xFF0,0x1000,2): b[a:a+2]=b"\xF0\x00"
open(d+"/mon.rom","wb").write(b); open(d+"/bas.rom","wb").write(bytes(0x3000)); open(d+"/prt.rom","wb").write(bytes(0x800)); open(d+"/font.rom","wb").write(bytes(0x800))
