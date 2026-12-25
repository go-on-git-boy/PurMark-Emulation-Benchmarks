# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: memory everywhere, as CP/M has it, then it waits until the emulator puts the program there
import sys,os
b=bytearray(4096); b[:2]=bytes([0x18,0x7E]); p=bytes([0xF3,0x21,0x9A,0xE0,0x11,0,0xFC,1,16,0,0xED,0xB0,0xC3,0,0xFC]); b[0x80:0x80+len(p)]=p; q=bytes([0x3E,0x83,0x32,0xFC,0xFB,0x18,0xFE]); b[0x9A:0x9A+len(q)]=q; b[0:3]=bytes([0xC3,0x80,0xE0])
for d in ("rm380z","rm380zhrg"):
    d=sys.argv[1]+"/"+d; os.makedirs(d,exist_ok=True)
    for n,v in (("cos40b-m.bin",b),("cos40b-m_f600-f9ff.bin",bytes(1024)),("cos40b-m_1c00-1dff.bin",bytes(512)),("c-gen-22.bin",bytes(2048))): open(d+"/"+n,"wb").write(v)
