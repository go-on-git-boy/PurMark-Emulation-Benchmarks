# pack.py OUT.kim : the program as a tape of the KIM-1: KIM1, address, length, number of the program, bytes
import sys
b=open("g.bin","rb").read(); print("program",len(b),"of",0x3E00); open(sys.argv[1],"wb").write(b"KIM1"+bytes([0,0x20,len(b)&255,len(b)>>8,1])+b)
