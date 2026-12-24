# pack.py g.bin OUT.d77 : a disk that starts itself: the first sector (boot.s), then the program
import struct,sys,subprocess
d=open(sys.argv[1],"rb").read(); m=bytearray(65536); i=0; q=[]
while d[i]==0:
    n,a=struct.unpack(">HH",d[i+1:i+5]); assert not any(m[a:a+n]); m[a:a+n]=d[i+5:i+5+n]; i+=5+n
    if n: q.append([a,a+n])
q.sort(); r=[]
for a,b in q:
    if r and r[-1][1]==a: r[-1][1]=b
    else: r.append([a,b])
t="list	EQU *\n"; body=b""
for a,b in r:
    print("%04X-%04X"%(a,b)); n=(b-a+255)//256; assert a+n*256<=0x9E00 or 0xA000<=a and a+n*256<=0xFC00
    t+=f"\tFDB ${a:04X}\n\tFCB {n}\n"; body+=bytes(m[a:a+n*256])
open("list.s","w").write(t+"\tFDB 0\n"); subprocess.run("lwasm -f raw -o boot.bin boot.s",shell=True,check=True)
b=open("boot.bin","rb").read(); assert len(b)<=256; img=(b+bytes(256-len(b))+body).ljust(40*2*16*256,b"\0")
o=b""; offs=[]
for t in range(80):
    offs.append(0x2B0+len(o))
    for s in range(16): o+=struct.pack("<BBBBHBBB5xH",t//2,t&1,s+1,1,16,0,0,0,256)+img[(t*16+s)*256:(t*16+s+1)*256]
h=b"BENCHMARK".ljust(17,b"\0")+bytes(9)+b"\0\0"+struct.pack("<I",0x2B0+len(o))+b"".join(struct.pack("<I",x) for x in offs+[0]*84)
assert len(h)==0x2B0; open(sys.argv[2],"wb").write(h+o)
