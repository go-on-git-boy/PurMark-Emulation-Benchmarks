# pack.py g.ihx OUT.dsk : a disc (40 tracks of 9 sectors, the CPC's data format) with one program, BENCH.BIN
import sys
m={}
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00":
        for i in range(n): m[a+i]=int(l[9+2*i:11+2*i],16)
assert max(m)<0xA600; b=bytes(m.get(i,0) for i in range(0x4000,max(m)+1)); print("size",len(b))
h=bytearray(128); h[1:12]=b"BENCH   BIN"; h[18]=2; h[21:23]=(0x4000).to_bytes(2,"little"); h[24:26]=h[64:66]=len(b).to_bytes(2,"little"); h[26:28]=(0x4000).to_bytes(2,"little"); h[67:69]=sum(h[:67]).to_bytes(2,"little")
f=bytes(h)+b; D=bytearray(b"\xe5"*(40*9*512)); n=-(-len(f)//1024); D[2048:2048+len(f)]=f
blocks=list(range(2,2+n)); recs=-(-len(f)//128); e=0
while blocks: q=blocks[:16]; blocks=blocks[16:]; r=min(128,recs); recs-=r; D[e*32:e*32+32]=b"\0BENCH   BIN"+bytes([e,0,0,r])+bytes(q+[0]*(16-len(q))); e+=1
o=bytearray(b"MV - CPCEMU Disk-File\r\nDisk-Info\r\n".ljust(48,b"\0")+bytes([40,1])+(0x1300).to_bytes(2,"little")).ljust(256,b"\0")
for t in range(40): o+=(b"Track-Info\r\n".ljust(16,b"\0")+bytes([t,0,0,0,2,9,0x4E,0xE5])+b"".join(bytes([t,0,0xC1+s,2,0,0,0,0]) for s in (0,5,1,6,2,7,3,8,4))).ljust(256,b"\0")+b"".join(D[(t*9+s)*512:(t*9+s+1)*512] for s in (0,5,1,6,2,7,3,8,4))
open(sys.argv[2],"wb").write(o)
