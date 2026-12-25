# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(4096)
for c,q in L.items():
    if ord(c)<256:
        for i,h in enumerate(q.split()): f[ord(c)*16+3+i]=int(f"{int(h,16)<<2&255:08b}"[::-1],2)
r=bytearray(8192); r[:3]=bytes([0xC3,0x03,0xC0]); r[3:3+6]=bytes([0xF3,0x3A,0,0xC0,0xC3,3+4]); r[7:10]=bytes([0xC3,7,0xC0])
d=sys.argv[1]+"/dai"; os.makedirs(d,exist_ok=True)
for n,v in (("dai.bin",r),("dai00.bin",bytes(4096)),("dai01.bin",bytes(4096)),("dai02.bin",bytes(4096)),("dai03.bin",bytes(4096)),("nch.bin",f)): open(d+"/"+n,"wb").write(v)
