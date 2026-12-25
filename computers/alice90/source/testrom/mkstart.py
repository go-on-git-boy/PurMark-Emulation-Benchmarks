# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters in the place of the picture chip's
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(8192)
for c,q in L.items():
    if ord(c)<128:
        for i,h in enumerate(q.split()): f[(ord(c)>>2)*64+(ord(c)&3)+4*(i+1)]=int(f"{int(h,16)<<2:08b}"[::-1],2)
b=bytearray(16384); b[0:3]=bytes([0x0F,0x20,0xFE])	# SEI, wait
for a in range(0x3FF0,0x4000,2): b[a:a+2]=b"\xC0\x00"
d=sys.argv[1]+"/alice32"; os.makedirs(d,exist_ok=True); open(d+"/alice32.rom","wb").write(b); open(d+"/charset.rom","wb").write(f)
