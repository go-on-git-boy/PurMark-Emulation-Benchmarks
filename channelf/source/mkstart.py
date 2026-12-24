# mkstart.py DIR : own start program in place of the console's, only for tests: it jumps into the game (sl31253.bin, sl90025.bin, sl31254.bin)
import sys
b=bytearray(1024); b[:3]=bytes([0x29,8,2])
for n in("sl31253.bin","sl90025.bin"): open(sys.argv[1]+"/"+n,"wb").write(b)
open(sys.argv[1]+"/sl31254.bin","wb").write(bytes(1024))
