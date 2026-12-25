# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(2048)
for c,q in L.items():
    if ord(c)<128: f[ord(c)*16+4:ord(c)*16+11]=bytes([int(h,16)<<2 for h in q.split()])
m=bytearray(b"\xea"*2048); m[0x700:0x706]=bytes([0x78,0xD8,0x4C,0x02,0xFF,0xEA]); m[0x710]=0x40; m[0x7FA:]=bytes([0x10,0xFF,0,0xFF,0x10,0xFF])
for d,v in (("mt65",(("tanbug23.k3",m),("charset.rom",f))),("tanbus_tanex",[(n,bytes(s)) for n,s in (("basl.j2",4096),("basm.h2",4096),("bash.d3",2048),("toolkit.e2",2048),("xbug.g2",2048),("fforth.j2",4096),("fforth.h2",4096),("assem12.j2",4096),("hrgtkt.e2",2048),("vdutkt.e2",2048),("pgmtkt.e2",2048))]),("microtan_kbd_mt009",[("ascii_v1.bin",bytes(2048))])):
    d=sys.argv[1]+"/"+d; os.makedirs(d,exist_ok=True)
    for n,b in v: open(d+"/"+n,"wb").write(b)
