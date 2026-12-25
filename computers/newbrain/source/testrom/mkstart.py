# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
L=dict(L); more={"[":"0E 08 08 08 08 08 0E","]":"0E 02 02 02 02 02 0E","\\":"10 10 08 04 02 01 01","_":"00 00 00 00 00 00 1F","#":"0A 0A 1F 0A 1F 0A 0A","'":"04 04 08 00 00 00 00",'"':"0A 0A 0A 00 00 00 00"}
for k,v in more.items(): L.setdefault(k,v)
f=bytearray(4096)		# line * 256 + letter; bit 7 is the left point, bit 0 marks lines that lie two lower and is not seen
for c,q in L.items():
    if ord(c)<128:
        for i,h in enumerate(q.split()[:7]): f[i*256+ord(c)]=f[i*256+ord(c)+128]=int(h,16)<<2&254
r=b"\xF3\xC3\x01\xE0".ljust(0x2000,b"\xff")
d=sys.argv[1]+"/newbrain"; os.makedirs(d,exist_ok=True)
for n,v in (("aben20.rom",b"\xff"*0x2000),("cd20tci.rom",b"\xff"*0x2000+r),("cop420-guw.ic419",bytes(1024)),("char eprom iss 1.ic453",f)): open(d+"/"+n,"wb").write(v)
