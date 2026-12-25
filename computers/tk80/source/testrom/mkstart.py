# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: they wait until the emulator puts the program into the memory. The letters are ours too
import sys,os,io,contextlib
for k in ("/../common","/../../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+k)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
d=sys.argv[1]+"/tk80bs"; os.makedirs(d,exist_ok=True); put=lambda n,b,s: open(d+"/"+n,"wb").write(b+bytes(s-len(b)))
put("tk80.dummy",bytes([0xF3,0xC3,1,0]),0x800); put("ext.l1",b"",0x6E46); put("lv1basic.l1",b"",0x9A2); put("bsmon.l1",b"",0xDB0)
f=bytearray(4096)
for c in range(32,96):
    for i,h in enumerate(L[chr(c)].split()): f[c*8+1+i]=int(h,16)<<2
f[0x5F*8+7]=254
put("font.rom",bytes(f),4096)
