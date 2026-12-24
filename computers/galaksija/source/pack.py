# pack.py g.ihx OUT.gal : the state of a Galaksija that is about to begin the game
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
print("size",len(m),"end",hex(max(m)))
assert max(m)<0x3D40,"too big"
W=lambda v:v.to_bytes(2,"little"); reg=W(0)*6+W(0x2A02)+W(0x4000)+W(0)*4   # AF BC DE HL IX IY PC SP and the second set
s=reg+bytes([4,0x2A,0,0])+bytes(12+2+2+2+1+1+4); assert len(s)==52
ram=bytes([255])*0x800+bytes(m.get(a,32 if a<0x2A00 else 0) for a in range(0x2800,0x4000))
open(sys.argv[2],"wb").write(s+ram)
