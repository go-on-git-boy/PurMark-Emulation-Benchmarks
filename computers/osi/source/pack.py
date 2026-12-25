# pack.py OUT.bin : the program as it lies in the memory from 0300 (hexadecimal) on, it starts there
import sys
b=open("g.bin","rb").read(); print("program",len(b),"of",0x4700); open(sys.argv[1],"wb").write(b)
