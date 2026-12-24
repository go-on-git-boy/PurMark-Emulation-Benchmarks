# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
p=bytes([0xF3,0xAF,0x32,0,0x10,0x3A,0,0x10,0xB7,0x28,0xFA,0xC3,0,0x10]); b=p+bytes(2048-len(p)); f=bytearray(2048); g=bytearray(b"\xff"*2048)
for c,q in L.items():
    if ord(c)<128:
        f[ord(c)*16+2:ord(c)*16+9]=bytes([int(h,16)<<2 for h in q.split()])
        if c.isalpha(): f[ord(c)*16+0x202:ord(c)*16+0x209]=bytes([int(h,16)<<2 for h in q.split()])	# small letters look like the capitals here
for v in range(64):
    for y in range(14): r=0 if y<5 else 1 if y<9 else 2; g[0x400+v*16+y]=(0xF0 if v>>r&1 else 0)|(0x0F if v>>(r+3)&1 else 0)
d=sys.argv[1]+"/nascom2"; os.makedirs(d,exist_ok=True)
for n,v in (("nassys3.ic34",b),("basic.ic43",bytes(8192)),("nascom1.ic66",f),("nasgra.ic54",g)): open(d+"/"+n,"wb").write(v)
