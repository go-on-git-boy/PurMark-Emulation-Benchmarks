# pack.py g.ihx OUT.p : the memory of a ZX81 from 0x4009 on, with a program of two lines that starts by itself
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
code=bytes(m.get(i,0) for i in range(0x4082,max(m)+1)); print("size",len(code),"end",hex(max(m)))
line1=b"\0\1"+(len(code)+2).to_bytes(2,"little")+b"\xea"+code+b"\x76"; t=b"\xf9\xd4\x1d\x22\x21\x1d\x20\x7e\x8f\x01\x04\0\0\x76" # RAND USR 16514
line2=b"\0\2"+len(t).to_bytes(2,"little")+t; prog=line1+line2; dfile=0x407D+len(prog); d=b"\x76"+(b"\0"*32+b"\x76")*24; var=dfile+len(d); end=var+1
W=lambda v:v.to_bytes(2,"little")
s=bytearray(0x407D-0x4009)
def put(a,b): s[a-0x4009:a-0x4009+len(b)]=b
put(0x400A,W(2)); put(0x400C,W(dfile)); put(0x400E,W(dfile+1)); put(0x4010,W(var)); put(0x4014,W(end)); put(0x4016,W(end+4)); put(0x401A,W(end+5)*2); put(0x401F,W(0x405D)); put(0x4022,b"\2"); put(0x4023,W(2)); put(0x4025,b"\xff\xff\xff"); put(0x4028,b"\x37"); put(0x4029,W(0x407D+len(line1))); put(0x402B,W(0xfffe)); put(0x4030,W(0x0C8D)); put(0x4034,W(0xffff)); put(0x4038,b"\xbc\x21\x18\x40")
if end+40>0x7A80: print("TOO BIG",hex(end))
open(sys.argv[2],"wb").write(bytes(s)+prog+d+b"\x80")
