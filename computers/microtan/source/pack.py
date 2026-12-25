# pack.py OUT.m65 : the memory from 0000 to the end of the program and the state of the chips, as Microtan emulators save it
import sys
b=open("g.bin","rb").read(); m=bytes(0x200)+b" "*0x200+b; n=len(m)-1; r=bytes([0,4,0x24,0,0,0,0xff])	# the program starts at 0400
bits=bytes(52)+r+bytes(5)	# MAME 0.289 takes the registers twelve bytes too early, so they are there as well
print("program",len(b)); open(sys.argv[1],"wb").write(bytes([1,0,n&255,n>>8])+m+bytes(16*3+2+32)+bits+r)
