# mkstart.py FOLDER : our own small start files for tests, in place of the system's: they only wait until the emulator puts the game into memory
import sys,os
o=os.path.join(sys.argv[1],"mtx512"); os.makedirs(o,exist_ok=True)
for n in "mtx1a.9h,mtx2a.9h,mtx1b.8h,mtx1c.10h,mtx2b.8h,danish.rom,finnish.rom".split(","): open(os.path.join(o,n),"wb").write(bytes.fromhex("F318FE").ljust(8192,b"\0")) # di; wait
open(os.path.join(o,"memotech-mtx512.bin"),"wb").write(bytes(279)) # a logic chip, not used by MAME
