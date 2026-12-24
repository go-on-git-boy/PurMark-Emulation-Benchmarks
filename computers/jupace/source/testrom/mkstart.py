# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: a computer that only waits
import sys,os
d=sys.argv[1]+"/jupace"; os.makedirs(d,exist_ok=True)
for n,l in (("rom-a.z1",4096),("rom-b.z2",4096),("dos 4.bin",4096),("sp0256-al2.ic1",2048)): open(d+"/"+n,"wb").write(b"\xf3\x18\xfe".ljust(l,b"\0"))
