# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: they do nothing until the emulator puts the program into the memory
import sys,os
d=sys.argv[1]+"/bml3"; os.makedirs(d,exist_ok=True); b=bytearray(24576); b[0x4000:0x4004]=bytes([0x1A,0x50,0x20,0xFE])
for a in range(0x5FF0,0x6000,2): b[a:a+2]=b"\xE0\x00"
for n,i in (("598 p16611.ic3",0),("599 p16561.ic4",0x2000),("600 p16681.ic5",0x4000)): open(d+"/"+n,"wb").write(b[i:i+0x2000])
open(d+"/l3bas.rom","wb").write(b); open(d+"/font.rom","wb").write(bytes(4096))
for n,z in (("bml3kanji",0x20000),): os.makedirs(sys.argv[1]+"/"+n,exist_ok=True); open(sys.argv[1]+"/"+n+"/kanji.rom","wb").write(bytes(z))
