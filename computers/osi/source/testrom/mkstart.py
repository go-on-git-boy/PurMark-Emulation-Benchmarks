# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and signs of our own (letters, and the blocks after the public list of the computer's signs)
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(2048)
for c,q in L.items(): f[ord(c)*8:ord(c)*8+7]=bytes([int(h,16)<<2 for h in q.split()])
for n,(a,b) in {0xA5:(0,15),0xA6:(15,0),0xA7:(0,240),0xA8:(240,0),0xA9:(240,15),0xAA:(15,240),0x9A:(0,255),0x9B:(255,0),0x9C:(240,240),0x9D:(15,15),0xA1:(255,255)}.items(): f[n*8:n*8+8]=bytes([a]*4+[b]*4)
m=bytearray(b"\xea"*2048); m[0x700:0x706]=bytes([0x78,0xD8,0x4C,0x02,0xFF,0xEA]); m[0x7FA:]=bytes([0,0xFF]*3)
d=sys.argv[1]+"/sb2m600b"; os.makedirs(d,exist_ok=True)
for n,v in (("basus01.u9",bytes(2048)),("basus02.u10",bytes(2048)),("basus03.u11",bytes(2048)),("basic3.rom",bytes(2048)),("basus04.u12",bytes(2048)),("monde01.u13",m),("chgsup2.u41",f),("c2 c4 synmon.rom",bytes(2048))): open(d+"/"+n,"wb").write(v)
