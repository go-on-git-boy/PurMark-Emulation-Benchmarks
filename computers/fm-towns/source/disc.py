# disc.py PROG BOOT TUNE OUT : one data track (the program from sector 32 on) and one track of music, as OUT.bin and OUT.cue; with one word less, prints where the tune will be
import sys,os,struct
prog=open(sys.argv[1],"rb").read(); n=(len(prog)+2047)//2048; data=32+n; data=max(data,300); gap=150
bcd=lambda v:(v//10<<4)|v%10; msf=lambda l:(l:=l+150,(bcd(l//4500),bcd(l//75%60),bcd(l%75)))[1]
if len(sys.argv)<5:
    f=lambda l:"0x%02X%02X%02X"%msf(l); t=os.path.getsize(sys.argv[2])//2352; print(f"/* made by disc.py: where the tune is on the disc */\n#define TUNE_FROM {f(data+gap)}\n#define TUNE_TO {f(data+gap+t-1)}"); sys.exit()
E=[0]*256; F=[0]*256; B=[0]*256
for i in range(256):
    j=(i<<1)^(0x11D if i&0x80 else 0); F[i]=j; B[i^j]=i; e=i
    for _ in range(8): e=(e>>1)^(0xD8018001 if e&1 else 0)
    E[i]=e
def parity(s,major,minor,mult,inc,at):
    size=major*minor; o=bytearray(2*major)
    for m in range(major):
        i=(m>>1)*mult+(m&1); a=b=0
        for _ in range(minor):
            t=s[12+i]; i+=inc
            if i>=size: i-=size
            a^=t; b^=t; a=F[a]
        a=B[F[a]^b]; o[m]=a; o[m+major]=a^b
    s[at:at+2*major]=o
def sector(l,d):
    s=bytearray(2352); s[0:12]=b"\0"+b"\xff"*10+b"\0"; s[12:16]=bytes(msf(l))+b"\1"; s[16:2064]=d.ljust(2048,b"\0"); e=0
    for v in s[:2064]: e=(e>>8)^E[(e^v)&255]
    s[2064:2068]=struct.pack("<I",e); parity(s,86,24,2,86,2076); parity(s,52,43,86,88,2248); return bytes(s)
d=(open(sys.argv[2],"rb").read().ljust(32*2048,b"\0")+prog).ljust(data*2048,b"\0"); o=sys.argv[4]
open(o+".bin","wb").write(b"".join(sector(l,d[l*2048:l*2048+2048]) for l in range(data))+b"\0"*(gap*2352)+open(sys.argv[3],"rb").read())
m=lambda l:"%02d:%02d:%02d"%(l//4500,l//75%60,l%75)
open(o+".cue","w").write('FILE "%s.bin" BINARY\n  TRACK 01 MODE1/2352\n    INDEX 01 00:00:00\n  TRACK 02 AUDIO\n    INDEX 00 %s\n    INDEX 01 %s\n'%(os.path.basename(o),m(data),m(data+gap)))
