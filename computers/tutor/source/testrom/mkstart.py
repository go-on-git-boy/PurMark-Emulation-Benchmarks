# mkstart.py FOLDER : our own small start program for tests, in place of the system's: it clears nothing, checks the cartridge's first word and jumps to 8002, as the cartridge line of the menu does
import sys,os
w=[0xF000,0x0080]+[0]*62
c=[0x0300,0x0000,          # LIMI 0
   0xC020,0x8000,          # MOV @>8000,R0
   0x0280,0x5555,          # CI R0,>5555
   0x16FF,                 # JNE itself
   0x0460,0x8002]          # B @>8002
o=os.path.join(sys.argv[1],"tutor"); os.makedirs(o,exist_ok=True)
open(o+"/tutor1.bin","wb").write(b"".join(v.to_bytes(2,"big") for v in w+c).ljust(32768,b"\0")); open(o+"/tutor2.bin","wb").write(bytes(16384))
