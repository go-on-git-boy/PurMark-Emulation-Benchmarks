# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(2048)
for c in range(128):
    q=chr(c-32 if c>=96 else c)
    if q in L: f[c*8:c*8+8]=bytes([0]+[int(h,16)<<2 for h in L[q].split()])
d=sys.argv[1]+"/pc8001"; os.makedirs(d,exist_ok=True); open(d+"/n80v110.rom","wb").write(b"\xf3\x18\xfe".ljust(0x6000,b"\0")); open(d+"/font.rom","wb").write(f)
for n in ("n80v101.rom","n80v102.rom"): open(d+"/"+n,"wb").write(b"\xf3\x18\xfe".ljust(0x6000,b"\0"))
for n in ("disk.rom","mk2fr_disk.rom"): open(d+"/"+n,"wb").write(b"\xf3\x18\xfe".ljust(2048,b"\0"))	# the disk drive has nothing to do
