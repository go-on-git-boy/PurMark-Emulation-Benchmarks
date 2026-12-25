# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing. They wait, the test puts the program into the memory
import sys,os
for n,f in (("hec2hrp","hector2hrp.rom"),("hec2hrx","hector2hrx.rom"),("hec2hr","2hr.bin")):
    d=sys.argv[1]+"/"+n; os.makedirs(d,exist_ok=True); open(d+"/"+f,"wb").write(b"\xF3\x31\xFE\xBF\x18\xFE".ljust(0x1000 if n=="hec2hr" else 0x4000,b"\xff"))
open(sys.argv[1]+"/hec2hrx/d800k.bin","wb").write(b"\xF3\x18\xFE".ljust(0x1000,b"\xff"))
