# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing. It moves a short waiting program into the memory and switches the memory on, as the computer has it while BASIC runs. The test then puts the program of the tape into the memory
import sys,os
d=sys.argv[1]+"/spc1000"; os.makedirs(d,exist_ok=True)
b=bytes([0xF3,0x21,0,0,0x11,0,0,1,0x20,0,0xED,0xB0,	# di, copies itself to the memory at the same place
	0x01,0,0xA0,0xED,0x79,0x18,0xFE])		# port A000 switches over; waits
open(d+"/spcall.rom","wb").write(b.ljust(0x8000,b"\xff"))
