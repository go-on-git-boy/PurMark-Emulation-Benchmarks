# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that sets the picture chip and waits until the emulator puts the program into the memory, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(2048)
for c,q in L.items():
    if ord(c)<128:
        for i,h in enumerate(q.split()): f[ord(c)*8+i]=int(h,16)<<3&255
r=b"\xF3"+b"".join(bytes([0x3E,v,0xD3,0x60+n]) for n,v in enumerate((0x5C,0x79,0x3B,0x9F,6,12,0x1F)))+b"\xD3\x6E"; r+=bytes([0xC3,len(r),0])
d=sys.argv[1]+"/compclr2"; os.makedirs(d,exist_ok=True)
for n,v in (("v678.rom",r.ljust(0x4000,b"\xff")),("chargen.uf6",f[:1024]),("chargen.uf7",f[1024:]),("82s123.ua1",bytes(32))): open(d+"/"+n,"wb").write(v)
