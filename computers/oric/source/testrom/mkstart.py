# mkstart.py FOLDER : a small start file of our own in place of the maker's BASIC, only for testing. It waits; the test puts the program into the memory and starts it, as CLOAD"" does
import sys,os
b=bytearray(0x4000); b[0:12]=bytes([0x78,0xD8,0xA2,0xFF,0x9A,0x4C,5,0xC0,0,0,0,0]); b[0x3FFA:]=bytes([0,0xC0,0,0xC0,0x44,2])
os.makedirs(sys.argv[1]+"/orica",exist_ok=True); open(sys.argv[1]+"/orica/basic11b.rom","wb").write(b)
