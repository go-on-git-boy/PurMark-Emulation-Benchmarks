# mkstart.py FOLDER : our own small start program for tests, in place of the system's (ipl.rom). It only jumps to the cartridge
import sys,os
o=os.path.join(sys.argv[1],"rx78"); os.makedirs(o,exist_ok=True); open(o+"/ipl.rom","wb").write(bytes.fromhex("F331F0EBC30020").ljust(8192,b"\0"))
