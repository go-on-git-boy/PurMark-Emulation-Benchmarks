# pack.py g.ihx OUT.2d : a disc (40 tracks, 2 sides, 16 sectors of 256 bytes) that the X1 starts by itself: the first sector says what to load where
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
assert max(m)<0xF000; b=bytes(m.get(i,0) for i in range(0x4000,max(m)+1)); print("size",len(b))
h=b"\x01"+b"BENCHMARK".ljust(13)+b"Sys"+b"\x20"+len(b).to_bytes(2,"little")+(0x4000).to_bytes(2,"little")*2+bytes([0x26,0xC4,0,0,0,0])+(16).to_bytes(2,"little")
D=bytearray(40*2*16*256); D[:len(h)]=h; D[16*256:16*256+len(b)]=b; open(sys.argv[2],"wb").write(D)
