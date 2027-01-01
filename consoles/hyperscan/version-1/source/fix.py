# fix.py HYPER.EXE < listing : "mfsr" names its register in one place, HyperScanEmu looks for it in another. The number is written into both, so it works either way
import sys,re,struct
b=bytearray(open(sys.argv[1],'rb').read()); n=0
for l in sys.stdin:
    m=re.match(r'\s*([0-9a-f]{8}):\s+([0-9a-f]{8})\s+mfsr\b',l)
    if m: at=int(m[1],16)-0xA00901FC; w=int(m[2],16); assert struct.unpack_from('<I',b,at)[0]==w; struct.pack_into('<I',b,at,w|(w>>21&31)<<16); n+=1
open(sys.argv[1],'wb').write(b); print("mfsr",n)
