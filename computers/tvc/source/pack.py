# pack.py g.ihx OUT.cas : a tape file with one BASIC line (10 PRINT USR(6659)) and the machine code behind it
import sys
from ihx import read,flat
b=flat(read(sys.argv[1]),0x1a03,0x8000,0).rstrip(b"\0")
f=bytes.fromhex("0F0A00DD20555352963636353995FF0000000000"); assert len(f)==0x14; f+=b; n=len(f)
h=bytearray(128); h[0]=0x11; h[2:4]=((n+16+127)//128).to_bytes(2,"little"); h[4]=(n+16-1)%128+1
q=bytearray(16); q[1]=1; q[2:4]=n.to_bytes(2,"little"); q[4]=0xFF
o=bytes(h)+bytes(q)+f; open(sys.argv[2],"wb").write(o+bytes(-len(o)%128))
