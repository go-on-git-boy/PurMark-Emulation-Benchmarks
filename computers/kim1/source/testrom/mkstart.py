# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: they wait until the emulator puts the program into the memory
import sys,os
m=bytearray(b"\xea"*1024); m[0:5]=bytes([0x78,0xD8,0x4C,0x02,0x1C]); m[0x3FA:]=bytes([0,0x1C]*3)
d=sys.argv[1]+"/kim1"; os.makedirs(d,exist_ok=True); open(d+"/6530-002.u2","wb").write(m); open(d+"/6530-003.u3","wb").write(bytes([0xEA]*1024))
