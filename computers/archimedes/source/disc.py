# disc.py PROGRAM OUT : an 800 KB disc (ADFS format D, for all versions of the system) with the program as Benchmark and !Boot (shift and reset start that)
import sys
p=open(sys.argv[1],"rb").read(); d=bytearray(800*1024); w=lambda o,v,n: d.__setitem__(slice(o,o+n),v.to_bytes(n,"little"))
at=0xC00; e=0x405; d[0x400]=1; d[0x401:0x405]=b"Nick"
for n in (b"!Boot",b"Benchmark"):
    d[e:e+10]=n.ljust(10,b"\r"); w(e+10,0xFFFFF844,4); w(e+14,0x5A000000,4); w(e+18,len(p),4); w(e+22,at>>8,3); d[e+25]=0b00000011; e+=26   # type FF8, may be read and written
    d[at:at+len(p)]=p; at=(at+len(p)+1023)&~1023
t=0x400+2007; w(t+3,4,3); d[t+6:t+25]=b"Benchmark".ljust(19,b"\r"); d[t+25:t+35]=b"$".ljust(10,b"\r"); d[t+35]=1; d[t+36:t+40]=b"Nick"
r=lambda v: (v>>13|v<<19)&0xFFFFFFFF
c=0; n=e-0x400; i=0
while i<(n&~3): c=int.from_bytes(d[0x400+i:0x404+i],"little")^r(c); i+=4
while i<n: c=d[0x400+i]^r(c); i+=1
for i in range(2008,2044,4): c=int.from_bytes(d[0x400+i:0x404+i],"little")^r(c)
d[0x400+2047]=(c^c>>8^c>>16^c>>24)&255
w(0,at>>8,3); w(0x100,(len(d)-at)>>8,3); d[0xF7:0xFC]=b"Bnhak"; w(0xFC,len(d)>>8,3); d[0x1F6:0x1FB]=b"ecmr\0"; w(0x1FB,0x4242,2); d[0x1FD]=2; d[0x1FE]=3
for s in (0,0x100):
    c=255
    for i in range(254,-1,-1): c=(c&255)+(c>>8)+d[s+i]
    d[s+255]=c&255
open(sys.argv[2],"wb").write(d)
