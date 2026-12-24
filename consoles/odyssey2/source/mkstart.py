# mkstart.py DIR : own start program in place of the console's, only for tests (o2rom.bin): hands start, picture and clock on to the cartridge
import sys
b=bytearray(1024); b[0:2]=bytes([0x84,0]); b[3:5]=bytes([0x84,2]); b[7:9]=bytes([0x84,4])
open(sys.argv[1]+"/o2rom.bin","wb").write(b)
