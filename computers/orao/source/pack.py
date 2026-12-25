# pack.py OUT.bin : the program as it lies in the memory from 0400 (hexadecimal) on, it starts there
import sys
b=open("g.bin","rb").read(); print("program",len(b),"of",0x5C00); open(sys.argv[1],"wb").write(b)
