# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory, and our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
f=bytearray(512)
for c,q in L.items():
    c=ord(c)
    if 32<=c<96: c=c&31|((c^64)&64)>>1; f[c*8+1:c*8+8]=bytes([int(h,16)<<1 for h in q.split()][:7])
f[0x2D*8+4]=0; f[0x2D*8+3]=0x3E
def own(c,*r): c=ord(c); c=c&31|((c^64)&64)>>1; f[c*8:c*8+8]=bytes([0]+[v<<1 for v in r])
own("#",10,10,31,10,31,10,10); own("@",14,17,23,21,23,16,14); own("*",0,21,14,31,14,21,0); own("%",25,25,2,4,8,19,19); own("$",4,15,20,14,5,30,4); own("&",12,18,20,8,21,18,13); own("+",0,4,4,31,4,4,0)
r=bytearray(b"\xea"*256); r[0:5]=bytes([0x78,0xD8,0x4C,2,0xFF]); r[0xFA:]=bytes([0,0xFF]*3)
d=sys.argv[1]+"/apple1"; os.makedirs(d,exist_ok=True)
open(d+"/apple-a2.a2","wb").write(bytes(b>>4 for b in r)); open(d+"/apple-a1.a1","wb").write(bytes(b&15 for b in r)); open(d+"/s2513.d2","wb").write(f)
