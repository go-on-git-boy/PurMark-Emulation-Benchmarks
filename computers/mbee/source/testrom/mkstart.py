# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
b=bytearray(8192); p=bytes([0xF3,0x3E,0x40,0xD3,8,0x3E,0x0F,0x32,0,0xF8,0xAF,0xD3,8,0x18,0xFE]); b[:len(p)]=p; f=bytearray(4096)
for c,g in L.items():
    if ord(c)<128: f[ord(c)*16:ord(c)*16+8]=bytes([0]+[int(h,16)<<2 for h in g.split()])
d=sys.argv[1]+"/mbeeic"; os.makedirs(d,exist_ok=True); z=bytes(8192); o=b"\xff"
for n,v in (("bas522e.ic5",b),("bas522e.ic10",z),("charrom.bin",f),("telcom10.mbn",o*4096),("wbee12.mbp",o*8192),("help1.mbp",o*8192),("82s123.ic7",b"\x3f"*32),("82s123.ic16",bytes(32))): open(d+"/"+n,"wb").write(v)
