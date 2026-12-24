# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits, and our own letters
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../common"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../common")
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from letters import L
d=sys.argv[1]+"/cgenie"; os.makedirs(d,exist_ok=True)
for i,n in enumerate(("cg_rom1.z1","cg_rom2.z2","cg_rom3.z3","cg_rom4.z4")): open(d+"/"+n,"wb").write(bytes([0xF3,0x18,0xFE] if i==0 else []).ljust(4096,b"\0"))
f=bytearray(2048)
for c in range(128):
    q=chr(c-32 if c>=96 else c)
    if q in L: f[c*8:c*8+8]=bytes([0]+[int(h,16)<<2 for h in L[q].split()])
for n in ("cgenie1.fnt","cgenieg.fnt"): open(d+"/"+n,"wb").write(f)
