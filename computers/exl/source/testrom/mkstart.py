# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: the main processor looks for the mark at the end of the cartridge and starts it there, the second processor waits for ever
import sys,os
a=bytearray(b'\xff'*2048); a[:8]=bytes([0x06,0x52,0x58,0x0D,0x8C,0x7F,0xFD,0x00]); a[-2:]=b'\xF8\x00'
b=bytearray(b'\xff'*4096); b[:2]=b'\xE0\xFE'; b[-2:]=b'\xF0\x00'
d=sys.argv[1]+"/exl100"; os.makedirs(d,exist_ok=True)
for n,v in (("exl100in.bin",a),("exl100_7041.bin",b)): open(d+"/"+n,"wb").write(v)
