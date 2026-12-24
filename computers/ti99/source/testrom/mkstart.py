# mkstart.py FOLDER : our own small start program for tests, in place of the system's (994a_rom_hb.u610 and others). It only does what the system's menu does with a cartridge: find the first program of its list and start it
import sys,os
w=[0x83E0,0x0024]+[0]*16  # working registers, first command
c=[0x0300,0x0000,        # LIMI 0
   0xC060,0x6006,        # MOV @>6006,R1  the list
   0xC061,0x0002,        # MOV @2(R1),R1  the start address of the first program
   0x0451]               # B *R1
b=b"".join(v.to_bytes(2,"big") for v in w+c).ljust(8192,b"\0")
o=os.path.join(sys.argv[1],"ti99_4a"); os.makedirs(o,exist_ok=True)
open(o+"/994a_rom_hb.u610","wb").write(b[0::2]); open(o+"/994a_rom_lb.u611","wb").write(b[1::2])
for n in ("994a_grom0.u500","994a_grom1.u501","994a_grom2.u502"): open(o+"/"+n,"wb").write(bytes(6144))
