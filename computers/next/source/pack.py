# pack.py g.ihx OUT.nex : the file format of the Next: a head of 512 bytes, then banks of 16 KB in the order 5, 2, 0, 1
import sys
from ihx import read
m=read(sys.argv[1]); top=max(a for a in m if 0x4000<=a<0xC000); print("pictures",max(a for a in m if a<0x4000)+1,"program ends",hex(top)); assert top<0xBDBD
f=lambda a,b: bytes(m.get(i,0) for i in range(a,b))
h=bytearray(512); h[0:8]=b"NextV1.2"; h[8]=0; h[9]=3; h[10]=0; h[12:14]=(0xFF00).to_bytes(2,"little"); h[14:16]=(0x4000).to_bytes(2,"little"); h[18+5]=h[18+2]=h[18+1]=1; h[135:138]=bytes((3,0,0)); h[139]=0
open(sys.argv[2],"wb").write(bytes(h)+f(0x4000,0x8000)+f(0x8000,0xC000)+f(0,0x4000))
