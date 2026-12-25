# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, our own letters, and the table that turns the letters 0A and 0C into the orders of the screen chip
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(1024)
for c,q in L.items():
    if ord(c)<128:
        for i,h in enumerate(q.split()[:7]): f[ord(c)*8+1+i]=int(h,16)<<1&255
# the picture letters that the game uses: 18 the upper lines, 19 the lower ones (the first line of a letter comes again under it), 7A all
f[0x18*8:0x18*8+8]=b"\0"+b"\xff"*7; f[0x19*8:0x19*8+8]=b"\xff"+b"\0"*7; f[0x7A*8:0x7A*8+8]=b"\xff"*8
def swap(v): return sum((v>>i&1)<<b for i,b in zip(range(7,-1,-1),(4,3,5,2,6,1,7,0)))	# the lines of this file are mixed on the board
g=bytes(swap(v) for v in f[:256]+f[768:]); t=bytearray(b"\x0f"*256)
for c in range(32): t[c]=t[c+128]=3
for c,v in ((0x0A,2),(0x0C,0)): t[c]=t[c+128]=v
d=sys.argv[1]+"/triton72"; os.makedirs(d,exist_ok=True)
w=lambda n,v: open(d+"/"+n,"wb").write(v)
w("monitor_7.2a.rom",b"\xF3\xC3\x01\x00".ljust(1024,b"\xff")); w("monitor_7.2b.rom",b"\xff"*1024)
for c in "abcdefgh": w(f"trap_2.1{c}.rom",b"\xff"*1024); w(f"basic_l7.2{c}.rom",b"\xff"*1024)
w("vducontrol.ic54",t); w("cgr-001.ic69",f[512:768]+f[256:512]); w("graphics.ic70",g); w("lowercase.ic70",g)
