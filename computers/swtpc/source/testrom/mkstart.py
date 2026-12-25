# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing: it does nothing until the emulator puts the program into the memory. An interrupt goes where A000 points, as in the maker's
import sys,os
d=sys.argv[1]+"/swtpc"; os.makedirs(d,exist_ok=True); b=bytearray(b"\x01"*1024); b[0:3]=bytes([0x0F,0x20,0xFE]); b[8:13]=bytes([0xFE,0xA0,0x00,0x6E,0x00])
for a in range(0x3F0,0x400,2): b[a:a+2]=b"\xE0\x00"
b[0x3F8:0x3FA]=b"\xE0\x08"; open(d+"/swtbug.bin","wb").write(b)
