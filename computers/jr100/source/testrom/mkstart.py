# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing: our letters, then a program that waits until one is in the memory at 1000 and starts it
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+p for p in ("/..","/../common","/../../common")]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from letters import L
d=sys.argv[1]+"/jr100"; os.makedirs(d,exist_ok=True); b=bytearray(8192)
for c in range(33,91): b[(c-32)*8:(c-32)*8+7]=bytes(int(h,16)<<2 for h in L[chr(c)].split())
b[0x1000:0x1016]=bytes([0x0F,0x8E,0x3F,0xFF,0x7F,0x10,0,0xB6,0x10,0,0x81,0x7E,0x26,0xF9,0xCE,0,0,9,0x26,0xFD,0x7E,0x10])+b""; b[0x1016]=0
for a in range(0x1FF0,0x2000,2): b[a:a+2]=b"\xF0\x00"
open(d+"/jr100.ic5","wb").write(b)
