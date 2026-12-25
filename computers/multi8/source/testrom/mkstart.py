# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(2048)
for c,q in L.items():
    if ord(c)<256:
        for i,h in enumerate(q.split()): f[ord(c)*8+i+1]=int(h,16)<<2&255
d=sys.argv[1]+"/multi8"; os.makedirs(d,exist_ok=True); r=bytearray(32768); r[:4]=bytes([0xF3,0xC3,1,0])
for n,v in (("basic.rom",r),("font.rom",f),("kanji.rom",bytes(131072)),("kbd.rom",bytes(256)),("disk.rom",bytes(4096))): open(d+"/"+n,"wb").write(v)
