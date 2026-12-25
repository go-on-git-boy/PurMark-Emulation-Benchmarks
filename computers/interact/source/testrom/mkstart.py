# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing. They wait, the test puts the program into the memory
import sys,os
for n,f,k in (("interact","interact.rom",0x800),("hector1","hector1.rom",0x1000)):
    d=sys.argv[1]+"/"+n; os.makedirs(d,exist_ok=True); open(d+"/"+f,"wb").write(b"\xF3\x31\x00\x80\xC3\x04\x00".ljust(k,b"\xff"))
