# disc.py HYPER.EXE OUT.bin : a data disc with one file, in whole sectors of 2352 bytes
import sys,struct
exe=open(sys.argv[1],'rb').read(); S=2048
both=lambda v:struct.pack('<I',v)+struct.pack('>I',v)
b16=lambda v:struct.pack('<H',v)+struct.pack('>H',v)
def rec(name,at,size,flag): n=33+len(name); n+=n&1; return (bytes([n,0])+both(at)+both(size)+bytes([99,1,1,0,0,0,0,flag,0,0])+b16(1)+bytes([len(name)])+name).ljust(n,b'\0')
ROOT,PATHS,FILE=22,21,24; end=FILE+(len(exe)+S-1)//S; total=max(end+150,600)
sec={}
p=bytearray(S); p[0:7]=b'\x01CD001\x01'; p[8:40]=b' '*32; p[40:72]=b'HYPERSCAN_BENCHMARK'.ljust(32); p[80:88]=both(total); p[120:124]=b16(1); p[124:128]=b16(1); p[128:132]=b16(S); p[132:140]=both(10); p[140:144]=struct.pack('<I',PATHS); p[148:152]=struct.pack('>I',PATHS+2); p[156:190]=rec(b'\0',ROOT,S,2); p[190:813]=b' '*623; p[813:881]=(b'0'*16+b'\0')*4; p[881]=1; sec[16]=bytes(p)
sec[17]=(b'\xffCD001\x01').ljust(S,b'\0')
sec[18]=(b'\0BEA01\x01').ljust(S,b'\0'); sec[19]=(b'\0NSR02\x01').ljust(S,b'\0'); sec[20]=(b'\0TEA01\x01').ljust(S,b'\0')
sec[PATHS]=(b'\x01\0'+struct.pack('<IH',ROOT,1)+b'\0\0').ljust(S,b'\0'); sec[PATHS+2]=(b'\x01\0'+struct.pack('>IH',ROOT,1)+b'\0\0').ljust(S,b'\0')
sec[ROOT]=(rec(b'\0',ROOT,S,2)+rec(b'\1',ROOT,S,2)+rec(b'HYPER.EXE;1',FILE,len(exe),0)).ljust(S,b'\0')
for i in range(FILE,end): sec[i]=exe[(i-FILE)*S:(i-FILE+1)*S].ljust(S,b'\0')
# the check sums that stand in every sector of a real disc
E=[0]*256
for i in range(256):
    e=i
    for _ in range(8): e=e>>1^(0xD8018001 if e&1 else 0)
    E[i]=e
F=[0]*256; B=[0]*256
for i in range(256): j=i<<1^(0x11D if i&0x80 else 0); F[i]=j; B[i^j]=i
def edc(b):
    e=0
    for v in b: e=e>>8^E[(e^v)&255]
    return struct.pack('<I',e)
def ecc(b,major,minor,mult,inc):
    size=major*minor; o=bytearray(major*2)
    for m in range(major):
        i=(m>>1)*mult+(m&1); x=y=0
        for _ in range(minor):
            t=b[i]; i+=inc
            if i>=size: i-=size
            x^=t; y^=t; x=F[x]
        x=B[F[x]^y]; o[m]=x; o[m+major]=x^y
    return bytes(o)
bcd=lambda v:v//10<<4|v%10
out=bytearray(); memo={}
for l in range(total):
    a=l+150; h=bytes([0]+[255]*10+[0,bcd(a//4500),bcd(a//75%60),bcd(a%75),1]); d=sec.get(l,bytes(S)); q=h+d; q+=edc(q)+bytes(8); q+=ecc(q[12:],86,24,2,86); q+=ecc(q[12:],52,43,86,88); out+=q
open(sys.argv[2],'wb').write(out); print("disc",len(out),"program",len(exe))
