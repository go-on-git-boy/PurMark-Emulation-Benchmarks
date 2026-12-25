# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that shows the memory as CP/M has it and waits until the emulator puts the program there, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
G={}
for c,q in L.items():
    if ord(c)<128: G[ord(c)]=[0]+[int(h,16) for h in q.split()][:7]
G[0x22]=[0,10,10,10,0,0,0,0]; G[0x6F]=[0,0,0,14,17,17,17,14]
f=bytearray(2048)
for c,g in G.items():
    for r,v in enumerate(g): f[(c^0x80)<<3|r]=v&31
f=bytes(255-b for b in f)
d=sys.argv[1]+"/kayproii"; os.makedirs(d,exist_ok=True); r=bytearray(2048)
p=bytes([0xF3,0x3E,0xCF,0xD3,0x1D,0x3E,8,0xD3,0x1D,0x3E,0x43,0xD3,0x1C,0x3E,0xC3,0x32,0,0,0x32,5,0,0x21,0,0xFE,0x22,6,0,0x18,0xFE])	# port A of the system's chip: every line on its own, then the memory without the ROM; jumps at 0000 and 0005 as CP/M has them
q=bytes([0x21,0x60,0,0x11,0,0xFC,1,64,0,0xED,0xB0,0xC3,0,0xFC]); r[:len(q)]=q; r[0x60:0x60+len(p)]=p
for n,v in (("kaypro_ii-ins8048.bin",bytes(1024)),("81-149.u47",r),("81-149b.u47",r),("81-149c.u47",r),("81-232.u47",r+r),("81-146.u43",f)): open(d+"/"+n,"wb").write(v)
