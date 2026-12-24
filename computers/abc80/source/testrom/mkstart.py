# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: a program that keeps the clock and waits for the game, our own letters, and our own tables for the picture
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
BOFA=0xFE1C
b=bytearray(4096)
p=bytes([0xF3,0x31,0,0xFD,0x21,0,0xC0,0x36,0,0x22,BOFA&255,BOFA>>8,0x7E,0xB7,0x28,0xFC,0x06,0,0x10,0xFE,0xC3,0,0xC0]); b[:len(p)]=p
q=bytes([0xF5,0xE5,0x21,0xF0,0xFD,0x7E,0x35,0xB7,0x20,8,0x2C,0x7E,0x35,0xB7,0x20,2,0x2C,0x35,0xE1,0xF1,0xED,0x45]); b[0x66:0x66+len(q)]=q
h=bytearray(256); v=bytearray(512); a=bytearray(256); l=bytearray(512)
for x in range(64): h[x]=(4 if x==10 else 0)|(8 if 10<=x<50 else 0)|(2 if 11<=x<51 else 0)
for y in range(313):
    k=40<=y<280; v[y]=(8 if y>=40 else 0)|(2 if k else 0)|(4 if k and (y-40)%10==9 else 0); l[y]=(y-40)%10 if k else 15
for c in range(128): a[128+c]=(2 if c==0x17 else 4 if c==7 else 1|(8 if c&32 else 0))
f=bytearray(2560)
for c,g in L.items():
    if ord(c)<128:
        r=bytes([0]+[int(x,16)<<3 for x in g.split()]); f[ord(c)*10:ord(c)*10+8]=r
        if c.isalpha(): f[(ord(c)+32)*10:(ord(c)+32)*10+8]=r
d=sys.argv[1]+"/abc80"; os.makedirs(d,exist_ok=True); z=bytes(4096)
for n,w in (("za3506_9913.a5",b),("za3507_9913.a3",z),("za3508_9913.a4",z),("za3509_9913.a2",z),("abc80_11.k5",h),("abc80_21.k2",v),("abc80_12.j3",a),("abc80_22.k1",l),("abc80_13.e7",bytes(256)),("sn74s263",f),("053.z5",bytes(512))): open(d+"/"+n,"wb").write(w)
