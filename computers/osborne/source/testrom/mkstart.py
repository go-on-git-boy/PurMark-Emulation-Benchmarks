# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters and signs
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
G={}
for c,q in L.items():
    if ord(c)<128: G[ord(c)]=[0]+[int(h,16) for h in q.split()][:7]
T=[32,18,20,23,6,1,2,17,7,14,4,5,24,26,3,22]	# signs with quarters: 1 left upper, 2 right upper, 4 left lower, 8 right lower
f=bytearray(2048)
for c,g in G.items():
    for r,v in enumerate(g): f[(r+1)<<7|c]=v<<2&255
for i,c in enumerate(T):
    for r in range(10): f[r<<7|c]=((0xF0 if i&1 else 0)|(15 if i&2 else 0)) if r<5 else ((0xF0 if i&4 else 0)|(15 if i&8 else 0))
d=sys.argv[1]+"/osborne1"; os.makedirs(d,exist_ok=True); r=bytearray(4096); r[:3]=bytes([0xC3,0x40,0])
q=bytes([0x21,0x60,0,0x11,0,0xF8,1,16,0,0xED,0xB0,0xC3,0,0xF8]); r[0x40:0x40+len(q)]=q; r[0x60:0x65]=bytes([0xF3,0xD3,1,0x18,0xFE])
for n,v in (("3a10082-00rev-e.ud11",r),("rev1.43.ud11",r),("rev1.40.ud11",r),("7a3007-00.ud15",f),("char.ua15",f)): open(d+"/"+n,"wb").write(v)
