# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing. They wait until the emulator puts the program into the memory. The picture file has only the blocks and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
b=bytearray(0x3800); b[:6]=bytes([0xF3,0x31,0xF0,0x4F,0x18,0xFE]); f=bytearray(4096)
for c,g in L.items():
    for y,h in enumerate(g.split()): f[ord(c)*16+y+2]=int(h,16)
for i in range(64):
    for y in range(12): v=i>>(y//4*2); f[(128+i)*16+y]=(0x38 if v&1 else 0)|(7 if v&2 else 0)
d=sys.argv[1]+"/meritum2"; os.makedirs(d,exist_ok=True)
for i in range(7): open(d+"/%02d.ic%d"%(i+1,i+7),"wb").write(b[i*0x800:i*0x800+0x800])
open(d+"/chargen.ic72","wb").write(bytes(255-v for v in f))
