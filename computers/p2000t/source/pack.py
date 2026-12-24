# pack.py g.ihx OUT.cas : a tape with one BASIC line that starts the machine code behind it
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
B=0x6547; G=0x6580; b=bytes(m.get(i,0) for i in range(G,max(m)+1)); print("size",len(b),"end",hex(max(m)))
assert max(m)<0xB200
t=b"\xa3\xb5\xca&H6580:X\xca\xb5(0)"  # DEFUSR=&H6580:X=USR(0)
line=(B+4+len(t)+1).to_bytes(2,"little")+(10).to_bytes(2,"little")+t+b"\0"+b"\0\0"
assert len(line)<=G-B
f=line.ljust(G-B,b"\0")+b; n=len(f); w=lambda v:v.to_bytes(2,"little"); blocks=-(-n//1024); o=b""
for i in range(blocks):
    h=w(B)+w(n)+w(n)+b"BENCHMAR"+b"BASBN"+w(n)+b"\0\0"+b"K       "+bytes([blocks-i]); assert len(h)==32
    o+=bytes(48)+h+bytes(176)+f[i*1024:i*1024+1024].ljust(1024,b"\0")
open(sys.argv[2],"wb").write(o)
