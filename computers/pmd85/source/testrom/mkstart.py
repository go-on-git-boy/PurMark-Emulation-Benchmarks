# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: the memory in its usual order, then a computer that only waits
import sys,os
d=sys.argv[1]+"/pmd851"; os.makedirs(d,exist_ok=True)
open(d+"/pmd85-1.bin","wb").write(bytes([0xF3,0xC3,4,0x80,0x3E,0x8A,0xD3,0x87,0xC3,8,0x80]).ljust(4096,b"\0"))	# the first number for a port ends the start order of the memory
open(d+"/pmd85-1.bas","wb").write(bytes(9216))
