# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: they wait until the emulator loads the program. For the picture card our own letters
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../common"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../common")
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from letters import L
d=sys.argv[1]+"/poly88"; os.makedirs(d,exist_ok=True); b=bytearray(1024); b[0:4]=bytes([0xF3,0xC3,1,0]); open(d+"/polymon4.bin","wb").write(b)
for n in ("tbasic_1.rom","tbasic_2.rom"): open(d+"/"+n,"wb").write(bytes(1024))
f=bytearray(2048)
for c in range(33,91):
    for i,h in enumerate(L[chr(c)].split()): f[c*16+1+i]=int(h,16)<<1
d=sys.argv[1]+"/polyvti"; os.makedirs(d,exist_ok=True); open(d+"/6571.bin","wb").write(f)
