# pack.py g.ihx OUT.d88 : a disc of 40 tracks, 2 sides, 16 sectors of 256 bytes. The first sector (boot.s) loads the rest
import sys,subprocess
def ihx(n):
    m={}
    for l in open(n):
        k=int(l[1:3],16); a=int(l[3:7],16)
        if l[7:9]=="00":
            for i in range(k): m[a+i]=int(l[9+2*i:11+2*i],16)
    return m
m=ihx(sys.argv[1]); assert max(m)<0xC000; b=bytes(m.get(i,0) for i in range(0x4000,max(m)+1)); t=-(-len(b)//4096); print("size",len(b),"tracks",t)
open("boot2.s","w").write(open("boot.s").read().replace("TRACKS",str(t))); subprocess.check_call("sdasz80 -o boot.rel boot2.s && sdldz80 -i boot.ihx boot.rel",shell=True); q=ihx("boot.ihx"); s=bytes(q.get(i,0) for i in range(0xC000,max(q)+1)); assert len(s)<=256
D=bytearray(80*4096); D[:len(s)]=s; D[4096:4096+len(b)]=b
o=bytearray(0x2B0); o[:9]=b"BENCHMARK"; T=b""
for k in range(80):
    o[0x20+k*4:0x24+k*4]=(0x2B0+len(T)).to_bytes(4,"little")
    for s in range(16): T+=bytes([k//2,k%2,s+1,1,16,0,0,0,0,0,0,0,0,0])+(256).to_bytes(2,"little")+D[k*4096+s*256:k*4096+s*256+256]
o[0x1C:0x20]=(0x2B0+len(T)).to_bytes(4,"little"); open(sys.argv[2],"wb").write(o+T)
