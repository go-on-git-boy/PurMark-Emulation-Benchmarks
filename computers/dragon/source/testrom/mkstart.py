# mkstart.py FOLDER : small start files of our own in place of the makers' BASIC, only for testing: they start the cartridge at once
import sys,struct,os
S=0xA000
code=bytes([0x1A,0x50, 0x10,0xCE,0x03,0xFF, 0x8E,0x40,0x00, 0x30,0x1F, 0x26,0xFC, 0x7E,0xC0,0x00])  # no interrupts, stack, a short wait, JMP C000
v=struct.pack(">8H",0,0x100,0x103,0x10F,0x10C,0x106,0x109,S)
r=bytearray(b"\xff"*0x4000); r[S-0x8000:S-0x8000+len(code)]=code; r[0x3FF0:]=v
def w(m,n,d): os.makedirs(f"{sys.argv[1]}/{m}",exist_ok=True); open(f"{sys.argv[1]}/{m}/{n}","wb").write(d)
w("coco2b","bas13.rom",r[0x2000:]); w("coco2b","extbas11.rom",r[:0x2000])
w("dragon64","d64_1.rom",r); w("dragon64","d64_2.rom",r)
