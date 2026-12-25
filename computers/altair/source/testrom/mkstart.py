# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: they wait two seconds, in which the emulator puts the program into the memory, and jump to address 0
import sys,os
d=sys.argv[1]+"/al8800bt"; os.makedirs(d,exist_ok=True); b=bytes([0xF3,0x06,4,0x11,0,0,0x1B,0x7A,0xB3,0xC2,6,0xFD,5,0xC2,6,0xFD,0xC3,0,0])
open(d+"/turnmon.bin","wb").write(b+bytes(256-len(b))); open(d+"/88dskrom.bin","wb").write(bytes(256))
