# pack.py OUT.snp : the program for the memory from 0300 (hexadecimal) on, in the form that MAME loads
import sys
d=open("g.bin","rb").read(); assert 0x300+len(d)<0x3E00; print("program ends at %04X of 3E00"%(0x300+len(d)))
open(sys.argv[1],"wb").write(b"LOAD:\x03\x00DATA:"+d)
