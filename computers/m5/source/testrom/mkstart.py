# mkstart.py FOLDER : our own small start file for tests, in place of the system's
import sys,os
o=os.path.join(sys.argv[1],"m5"); os.makedirs(o,exist_ok=True)
open(o+"/sordjap.ic21","wb").write(bytes.fromhex("F331007F2A0320E9").ljust(8192,b"\0")) # di; ld sp,7F00; ld hl,(2003); jp (hl)
open(o+"/sordfd5.rom","wb").write(bytes.fromhex("F318FE").ljust(16384,b"\0")) # the disk drive's processor waits
