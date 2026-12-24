# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
b=bytearray(4096); b[:4]=bytes([0xC3,3,0xE0,0xF3]); b[4:6]=b"\x18\xfe"; f=bytearray(1024)
for c,g in L.items():
    if ord(c)<128: f[ord(c)*8:ord(c)*8+8]=bytes([0]+[int(h,16)<<2 for h in g.split()])
d=sys.argv[1]+"/sorcerer"; os.makedirs(d,exist_ok=True)
for n,v in (("exmo1-1.1e",b[:2048]),("exmo1-2.2e",b[2048:]),("exchr-1.20d",f),("bruce.15b",bytes(32))): open(d+"/"+n,"wb").write(v)
