# disc.py BENCH TUNE OUT : the disc: one data track with the program BENCH and a start script for AmigaDOS, and one track of music, as OUT.bin and OUT.cue
import sys,os,subprocess,tempfile,shutil
prog,tune,out=sys.argv[1:4]; DATA=700; GAP=150 # sectors; disc.h says the same
d=tempfile.mkdtemp(); os.mkdir(d+"/S"); shutil.copy(prog,d+"/BENCH"); open(d+"/S/STARTUP-SEQUENCE","w").write("BENCH\n")
for r,_,f in os.walk(d):
    for n in f+["."]: os.utime(os.path.join(r,n),(1766534400,)*2)
subprocess.run(["genisoimage","-quiet","-V","CD32BENCH","-sysid","AMIGA","-appid","","-p","","-publisher","","-o",out+".iso",d],check=True,env={**os.environ,"SOURCE_DATE_EPOCH":"1766534400","TZ":"UTC"}); shutil.rmtree(d)
b=bytearray(open(out+".iso","rb").read()); os.remove(out+".iso")
stamp=b"2025122400000000"; 
for k in range(4): b[0x8000+813+k*17:0x8000+813+k*17+17]=(stamp if k<2 else b"0"*16)+b"\0"
i=b.find(b"GENISOIMAGE"); b[0x8000+574:0x8000+702]=b" "*128
assert len(b)<=DATA*2048,len(b)//2048; b=bytes(b).ljust(DATA*2048,b"\0")
E=[0]*256; F=[0]*256; B=[0]*256
for i in range(256):
    j=(i<<1)^(0x11D if i&0x80 else 0); F[i]=j; B[i^j]=i; e=i
    for _ in range(8): e=(e>>1)^(0xD8018001 if e&1 else 0)
    E[i]=e
bcd=lambda v:(v//10<<4)|v%10; msf=lambda l:(bcd((l+150)//4500),bcd((l+150)//75%60),bcd((l+150)%75))
def parity(s,major,minor,mult,inc,at):
    size=major*minor; o=bytearray(2*major)
    for m in range(major):
        i=(m>>1)*mult+(m&1); a=c=0
        for _ in range(minor):
            t=s[12+i]; i+=inc
            if i>=size: i-=size
            a^=t; c^=t; a=F[a]
        a=B[F[a]^c]; o[m]=a; o[m+major]=a^c
    s[at:at+2*major]=o
def sector(l,d):
    s=bytearray(2352); s[0:12]=b"\0"+b"\xff"*10+b"\0"; s[12:16]=bytes(msf(l))+b"\1"; s[16:2064]=d; e=0
    for v in s[:2064]: e=(e>>8)^E[(e^v)&255]
    s[2064:2068]=e.to_bytes(4,"little"); parity(s,86,24,2,86,2076); parity(s,52,43,86,88,2248); return bytes(s)
open(out+".bin","wb").write(b"".join(sector(l,b[l*2048:l*2048+2048]) for l in range(DATA))+bytes(GAP*2352)+open(tune,"rb").read())
m=lambda l:"%02d:%02d:%02d"%(l//4500,l//75%60,l%75)
open(out+".cue","w").write('FILE "%s.bin" BINARY\n  TRACK 01 MODE1/2352\n    INDEX 01 00:00:00\n  TRACK 02 AUDIO\n    INDEX 00 %s\n    INDEX 01 %s\n'%(os.path.basename(out),m(DATA),m(DATA+GAP)))
