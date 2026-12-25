# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: they wait until the emulator puts the program into the memory. The signs of the picture are our own letters
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../common"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../common")
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from letters import L
d=sys.argv[1]+"/sol20"; os.makedirs(d,exist_ok=True); b=bytearray(2048); b[0:4]=bytes([0xF3,0xC3,1,0xC0]); open(d+"/solos.bin","wb").write(b)
f=bytearray(2048)
for c in range(33,91):
    for i,h in enumerate(L[chr(c)].split()): f[c*16+1+i]=int(h,16)<<1
f[0x5F*16+8]=0xFE
for i in range(9): f[0x23*16+i]=0x28 if i not in (2,3,5,6) else 0xFE
open(d+"/6574.bin","wb").write(f); open(d+"/6575.bin","wb").write(f)
