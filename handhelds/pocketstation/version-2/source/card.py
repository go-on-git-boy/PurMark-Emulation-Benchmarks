# card.py icons DIR : the small pictures of the memory card's screen; card GAME ROM OUT : a memory card of 128 KB with the game alone, and pocketstation.bin beside it
import sys,os
if sys.argv[1]=="icons":
    from pics import cell
    c=cell("ship",16); d=sys.argv[2]; v={" ":0,"#":1,".":2}
    open(d+"/icon4.bin","wb").write(bytes(v[r[x]]|v[r[x+1]]<<4 for r in c for x in range(0,16,2)))
    open(d+"/icon1.bin","wb").write(b"".join(sum(1<<x for x in range(32) if c[y//2][x//2]=="#").to_bytes(4,"little") for y in range(32)))
else:
    g=open(sys.argv[2],"rb").read(); r=open(sys.argv[3],"rb").read(); o=sys.argv[4]; n=(len(g)+8191)//8192; g=g[:3]+bytes([n])+g[4:]; assert len(r)<=16384
    k=bytearray(131072)
    def frame(i,b): b=bytearray(b.ljust(127,b"\0")); x=0; [x:=x^v for v in b]; k[i*128:i*128+128]=b+bytes([x])
    frame(0,b"MC"); frame(63,b"MC")
    for i in range(1,16):
        if i<=n: frame(i,bytes([0x51 if i==1 else 0x53 if i==n else 0x52,0,0,0])+(n*8192 if i==1 else 0).to_bytes(4,"little")+(i if i<n else 0xFFFF).to_bytes(2,"little")+(b"BXHOMEP00001BENCHMRK" if i==1 else b""))
        else: frame(i,b"\xA0\0\0\0\0\0\0\0\xFF\xFF")
    for i in range(16,36): frame(i,b"\xFF\xFF\xFF\xFF\0\0\0\0\xFF\xFF")
    k[8192:8192+len(g)]=g; open(o,"wb").write(k); open(os.path.join(os.path.dirname(o),"pocketstation.bin"),"wb").write(r.ljust(16384,b"\0")); print("game",len(g),"blocks",n,"start program",len(r))
