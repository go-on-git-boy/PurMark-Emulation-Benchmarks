# pack.py g.ihx OUT.ace : a picture of the memory from 2000 to 7FFF with the registers, as the emulators of the Jupiter Ace know it. ED n v = n times v, ED 00 = the end
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
end=max(m); print("program",end+1-0x4000,"of",0x7600-0x4000); assert end<0x7600
b=bytearray(0x6000)
for a in m: b[a-0x2000]=m[a]
def w(a,v): b[a-0x2000:a-0x1FFE]=v.to_bytes(2,"little")
w(0x2080,0x8000); w(0x2118,0x7C70); w(0x211C,0x4000); w(0x2130,1); w(0x213C,0)	# memory, stack, start, interrupts off
o=bytearray(); i=0
while i<len(b):
    n=1
    while n<255 and i+n<len(b) and b[i+n]==b[i]: n+=1
    if n>3 or b[i]==0xED: o+=bytes([0xED,n if n!=1 else 2,b[i]]) if n>1 else bytes([0xED,1,0xED])
    else: o+=b[i:i+n]
    i+=n
open(sys.argv[2],"wb").write(o+b"\xed\0")
