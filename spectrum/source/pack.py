# pack.py g.ihx OUT.tap : a tape with a BASIC line that loads and starts the game
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
b=bytes(m.get(i,0) for i in range(0x8000,max(m)+1)); print("size",len(b),"end",hex(max(m)))
assert max(m)<0xD800
def blk(f,d): d=bytes([f])+d; x=0; [x:=x^c for c in d]; d+=bytes([x]); return len(d).to_bytes(2,"little")+d
def head(t,name,n,p1,p2): return blk(0,bytes([t])+name.ljust(10).encode()+n.to_bytes(2,"little")+p1.to_bytes(2,"little")+p2.to_bytes(2,"little"))
num=lambda v:str(v).encode()+b"\x0e\0\0"+v.to_bytes(2,"little")+b"\0"
line=b"\xfd"+num(24575)+b":\xef\"\"\xaf:\xf9\xc0"+num(32768)+b"\r"; bas=b"\0\x0a"+len(line).to_bytes(2,"little")+line
open(sys.argv[2],"wb").write(head(0,"BENCHMARK",len(bas),10,len(bas))+blk(255,bas)+head(3,"GAME",len(b),32768,32768)+blk(255,b))
