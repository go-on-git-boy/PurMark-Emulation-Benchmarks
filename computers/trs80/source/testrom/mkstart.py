# mkstart.py FOLDER : small start files of our own in place of the maker's BASIC, only for testing. They wait until the emulator puts the program into the memory. The picture file has only the blocks and our own letters
import sys,os
sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),p) for p in ("../common","../../common")]
src=[os.path.join(p,"letters.py") for p in sys.path[:2] if os.path.exists(os.path.join(p,"letters.py"))][0]; exec(open(src).read().split("print(")[0])
def font(rows):  # letters as in the first model's file: 8 lines a sign, five points wide
    o=bytearray(rows*8)
    for c,g in L.items():
        i=ord(c)
        for y,h in enumerate(g.split()): o[i*8+y]=int(h,16)
    return o
b=bytearray(0x3800); b[:9]=bytes([0xF3,0x31,0xF0,0x4F,0xFB,0x76,0x18,0xFD,0]); b[0x38:0x3B]=b"\xc3\x12\x40"; m3=bytearray(b); m3[0x125]=0x49
for m in (b,m3): m[0]=0xF3; m[1:4]=b"\xc3\x00\x01"; m[0x100:0x111]=bytes([0x31,0xF0,0x4F,0x3E,0xC9,0x32,0x12,0x40,0xDB,0xEC,0x18,0xFE]).ljust(17,b"\0")
m3[0x125]=0x49; b[0x125]=0
def w(m,n,d): os.makedirs(f"{sys.argv[1]}/{m}",exist_ok=True); open(f"{sys.argv[1]}/{m}/{n}","wb").write(d)
w("trs80m3","8041364.u104",m3[:0x2000]); w("trs80m3","8040332.u105",m3[0x2000:0x3000]); w("trs80m3","8040316c.u106",m3[0x3000:]); w("trs80m3","8044316a.u36",font(256)); w("trs80m3","8044316.u36",font(256))
for i,n in enumerate(("rom-a.z1","rom-b.z2","rom-c.z3")): w("trs80l2",n,b[i*0x1000:i*0x1000+0x1000])
w("trs80l2","mcm6670p.z29",font(128))
