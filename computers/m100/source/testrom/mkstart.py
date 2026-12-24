# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing: it does nothing until the emulator puts the program into the memory
import sys,os
d=sys.argv[1]+"/trsm100"; os.makedirs(d,exist_ok=True); open(d+"/m100rom.m12","wb").write(bytes([0xF3,0xC3,1,0])+bytes(32764))
