# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing: it waits until the emulator puts the program into the memory, counts the lines of the picture at 0038 as the computer needs it, and has our own letters
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
r=bytearray(4096); r[:4]=bytes([0xF3,0xC3,1,0])
r[0x38:0x38+16]=bytes([0x0D,0xC2,0x45,0,0xE1,0x05,0xC8,0xCB,0xD9,0xED,0x4F,0xFB,0xE9,0xD1,0xC8,0x18]); r[0x48]=0xF8	# next line of points, or next line of signs
def sign(n,b): r[0xE00+n*8:0xE08+n*8]=bytes(b)
Q=lambda a,b: [a]*4+[b]*4
for n,a,b in ((2,0xF0,0xF0),(3,0,255),(4,0xF0,0),(5,15,0),(6,0,0xF0),(7,0,15),(8,15,0xF0)): sign(n,Q(a,b))
for i in range(4): r[0xE00+9*8+2*i]=0xAA; r[0xE00+9*8+2*i+1]=0x55
def letter(n,c): sign(n,[0]+[int(h,16)<<1&255 for h in L[c].split()][:7])
for c in range(26): letter(38+c,chr(65+c))
for c in range(10): letter(28+c,chr(48+c))
for n,c in ((14,":"),(21,"/"),(22,"="),(26,","),(27,".")): letter(n,c)
d=sys.argv[1]+"/zx80"; os.makedirs(d,exist_ok=True); open(d+"/zx80.rom","wb").write(r); open(d+"/aszmic.rom","wb").write(r)
