# disc.py game.raw OUTDIR NAME : the disc, one track of data with an own head and an own small list of files
import sys,struct
raw,out,name=open(sys.argv[1],"rb").read(),sys.argv[2],sys.argv[3]
def both(v,n): return v.to_bytes(n,"little")+v.to_bytes(n,"big")
f=raw+bytes(-len(raw)%2048); at=22; n=at+len(f)//2048+150
def rec(nm,lba,size,flag): b=both(lba,4)+both(size,4)+bytes([124,1,1,0,0,0,0,flag,0,0])+both(1,2)+bytes([len(nm)])+nm+bytes((len(nm)+1)%2); return bytes([len(b)+2,0])+b
root=rec(b"\0",20,2048,2)
ip=bytearray(4096) # the head of the disc: the words emulators look for, and where the game goes. The console maker's start program is not here
ip[0:256]=b"SEGA SEGASATURN "+b"HOMEBREW        "+b"BENCH-001 V1.000"+b"20261224CD-1/1  "+b"JTUE            "+b"J               "+name.upper().encode().ljust(112)+bytes(16)+struct.pack(">8I",4096,0,0x060FF000,0x060FFF00,0x06004000,len(raw),0,0)
ip[0x100:0x10C]=ip[0xE00:0xE0C]=bytes.fromhex("D001402B0009000906004000")  # mov.l @(4,pc),r0; jmp @r0; nop; address
pvd=bytearray(2048); pvd[0:7]=b"\1CD001\1"; pvd[8:40]=b"SEGA SEGASATURN".ljust(32); pvd[40:72]=name.upper().replace(" ","_").encode().ljust(32); pvd[80:88]=both(n,4); pvd[120:124]=both(1,2); pvd[124:128]=both(1,2); pvd[128:132]=both(2048,2); pvd[132:140]=both(10,4); pvd[140:144]=(18).to_bytes(4,"little"); pvd[148:152]=(19).to_bytes(4,"big"); pvd[156:190]=root; pvd[190:813]=b" "*623; pvd[813:881]=(b"0"*16+b"\0")*4; pvd[881]=1
end=bytearray(2048); end[0:7]=b"\xffCD001\1"
d=bytearray(n*2048); d[0:4096]=ip; d[16*2048:17*2048]=pvd; d[17*2048:18*2048]=end; d[18*2048:18*2048+10]=b"\1\0"+(20).to_bytes(4,"little")+b"\1\0\0\0"; d[19*2048:19*2048+10]=b"\1\0"+(20).to_bytes(4,"big")+b"\0\1\0\0"
l=root+rec(b"\1",20,2048,2)+rec(b"0GAME.BIN;1",at,len(raw),0); d[20*2048:20*2048+len(l)]=l; d[at*2048:at*2048+len(f)]=f
# sectors as on the disc: sync, time, data, check numbers
E=[0]*256
for i in range(256):
    e=i
    for _ in range(8): e=(e>>1)^(0xD8018001 if e&1 else 0)
    E[i]=e
F=[0]*256; B=[0]*256
for i in range(256): j=(i<<1)^(0x11D if i&0x80 else 0); F[i]=j; B[i^j]=i
def ecc(s,ma,mi,mm,inc,to):
    size=ma*mi
    for a in range(ma):
        x=(a>>1)*mm+(a&1); p=q=0
        for _ in range(mi):
            t=s[12+x]; x+=inc
            if x>=size: x-=size
            p=F[p^t]; q^=t
        p=B[F[p]^q]; s[to+a]=p; s[to+a+ma]=p^q
bcd=lambda v:v//10<<4|v%10
o=bytearray()
for k in range(n):
    m=k+150; s=bytearray(b"\0"+b"\xff"*10+b"\0"+bytes([bcd(m//4500),bcd(m//75%60),bcd(m%75),1])+d[k*2048:k*2048+2048]+bytes(288)); e=0
    for b in s[:2064]: e=(e>>8)^E[(e^b)&255]
    s[2064:2068]=e.to_bytes(4,"little"); ecc(s,86,24,2,86,2076); ecc(s,52,43,86,88,2248); o+=s
open(f"{out}/{name}.bin","wb").write(o); open(f"{out}/{name}.cue","w").write(f'FILE "{name}.bin" BINARY\n  TRACK 01 MODE1/2352\n    INDEX 01 00:00:00\n')
