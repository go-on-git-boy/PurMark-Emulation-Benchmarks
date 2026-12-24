# pack.py g.bin boot.bin OUT : four banks of 16 KB. Bank 0 starts, 1 and 2 hold the program for the memory from 2140 on, 3 the tables
import struct,sys
d=open(sys.argv[1],"rb").read(); m=bytearray(65536); i=0; top=0
while d[i]==0:
    n,a=struct.unpack(">HH",d[i+1:i+5]); assert not any(m[a:a+n]); m[a:a+n]=d[i+5:i+5+n]; i+=5+n
    if a<0xA000: top=max(top,a+n)
    print("%04X-%04X"%(a,a+n))
boot=open(sys.argv[2],"rb").read(); c=[bytearray(16384) for _ in range(4)]
assert top<0x9E00
c[0][:len(boot)]=boot; at=0x2140
for b in (1,2):
    c[b][:0xFF0]=m[at:at+0xFF0]; at+=0xFF0; n=min(0x3000,0x9E00-at); c[b][0x1000:0x1000+n]=m[at:at+n]; at+=n
assert at>=top; c[3][:]=m[0xB000:0xF000]; assert not any(c[3][0xFF0:0x1000]) 
for b in c: b[0x3FFE:]=struct.pack(">H",0xB000)
open(sys.argv[3],"wb").write(b"".join(c))
