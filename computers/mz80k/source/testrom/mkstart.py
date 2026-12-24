# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits and hands interrupts on, and our own letters in the MZ-80K's order
import sys,os,io,contextlib
for p in ("/../../common","/../common"): sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+p)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
b=bytearray(4096); b[:3]=b"\xf3\x18\xfe"; b[0x38:0x3b]=b"\xc3\x38\x10"
f=bytearray(4096); code={**{chr(64+i):i for i in range(1,27)},**{str(i):32+i for i in range(10)},'.':0x2E,',':0x2F,'/':0x2D,'=':0x2B,':':0x4F,'-':0x2A}
for c,i in code.items(): f[i*8:i*8+8]=bytes([0]+[int(h,16)<<2 for h in L[c].split()])
f[0x43*8:0x44*8]=b"\xff"*8
for i in range(16):
    for y in range(8): f[(0xF0+i)*8+y]=0 if y%4==3 else (0xE0 if i>>(y//4*2)&1 else 0)|(0x0E if i>>(y//4*2+1)&1 else 0)
d=sys.argv[1]+"/mz80k"; os.makedirs(d,exist_ok=True); open(d+"/sp1002.rom","wb").write(b); open(d+"/mz80kfdif.rom","wb").write(bytes(1024)); open(d+"/80kcg.rom","wb").write(f[:2048]); open(d+"/80kcgf.rom","wb").write(f[:2048])
