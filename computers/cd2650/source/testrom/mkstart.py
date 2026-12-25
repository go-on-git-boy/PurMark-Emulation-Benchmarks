# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: they wait until the emulator starts the program. The letters are ours too
import sys,os,io,contextlib
for k in ("/../common","/../../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+k)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
d=sys.argv[1]+"/cd2650"; os.makedirs(d,exist_ok=True); open(d+"/cd2650.rom","wb").write(bytes([0x76,0x20,0x1F,0,0])+bytes(1019))
f=bytearray(512)
for c in range(64):
    r=(c&4)<<3|(c&2)<<3|(c&1)<<3|(c&8)>>1|(c&16)>>3|(c&32)>>5; k=chr(c|64 if c<32 else c)
    for i,h in enumerate(L[k].split()): f[r*8+i]=int(h,16)<<2
    if k=="_": f[r*8+7]=254
open(d+"/char.rom","wb").write(f)
