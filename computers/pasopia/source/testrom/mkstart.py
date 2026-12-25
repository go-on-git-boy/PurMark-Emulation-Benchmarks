# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing: it waits until the emulator puts the program into the memory
import sys,os
d=sys.argv[1]+"/pasopia"; os.makedirs(d,exist_ok=True)
open(d+"/tbasic.rom","wb").write(bytes([0xF3,0x18,0xFE]).ljust(0x8000,b"\xff")); open(d+"/5t_2716.ic79","wb").write(bytes(2048))
