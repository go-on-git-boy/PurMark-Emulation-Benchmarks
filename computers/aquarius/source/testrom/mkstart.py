# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that starts a cartridge, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(2048)
for c in range(128):
    q=chr(c-32 if c>=96 else c)
    if q in L: f[c*8:c*8+8]=bytes([0]+[int(h,16)<<2 for h in L[q].split()])
for v in range(64):
    c=0xa0+(v&31)+(v>>5)*64
    f[c*8:c*8+8]=bytes((0xf0 if v>>(r*2)&1 else 0)|(15 if v>>(r*2+1)&1 else 0) for r in (0,0,0,1,1,2,2,2))
# waits a moment, then starts the cartridge at E010
b=bytes([0xf3,0x31,0xff,0x3f,0xaf,0xd3,0xff,0x01,0,0,0x0b,0x78,0xb1,0x20,0xfb,0xc3,0x10,0xe0])
d=sys.argv[1]+"/aquarius"; os.makedirs(d,exist_ok=True)
for n in ("aq_s2.u2","aq.u2"): open(d+"/"+n,"wb").write(b.ljust(8192,b"\0"))
open(d+"/aq2.u5","wb").write(f)
