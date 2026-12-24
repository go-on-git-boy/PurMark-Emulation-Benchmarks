# mkstart.py FOLDER : our own small start files for tests, in place of the system's: they only wait until the emulator puts the game into memory
import sys,os
o=os.path.join(sys.argv[1],"einstein"); os.makedirs(o,exist_ok=True)
for n in "mos12.i023,mos121.i023".split(","): open(os.path.join(o,n),"wb").write(bytes.fromhex("F318FE").ljust(8192,b"\0")) # di; wait
