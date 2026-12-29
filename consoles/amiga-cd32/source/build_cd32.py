# build_cd32.py PROG ROM FILM OUT.cue : writes the disc (OUT.cue, OUT.bin: one data track with the program BENCH, a start script for AmigaDOS, and from sector 700 the film and the song) and kick40060.CD32, our own start ROM
import sys,os,struct,subprocess,tempfile,shutil
prog,rom,film,cue=sys.argv[1:5]; cue=os.path.abspath(cue); out=os.path.splitext(cue)[0]; DATA=700 # sectors before the film; console_cd32.c says the same
b=open(rom,'rb').read(); open(os.path.join(os.path.dirname(cue),'kick40060.CD32'),'wb').write(bytes(524288)+b.ljust(524272,b'\0')+bytes([0,24,0,25,0,26,0,27,0,28,0,29,0,30,0,31]))
b=open(prog,'rb').read(); b+=bytes(-len(b)%4); n=len(b)//4; d=tempfile.mkdtemp(); os.mkdir(d+"/S"); open(d+'/BENCH','wb').write(struct.pack('>8I',0x3F3,0,1,0,0,n|0x40000000,0x3E9,n)+b+struct.pack('>I',0x3F2)); open(d+"/S/STARTUP-SEQUENCE","w").write("BENCH\n")
for r,_,f in os.walk(d):
    for n in f+["."]: os.utime(os.path.join(r,n),(1798502400,)*2)
subprocess.run(["genisoimage","-quiet","-V","PURMARK","-sysid","AMIGA","-appid","","-p","","-publisher","","-o",out+".iso",d],check=True,env={**os.environ,"SOURCE_DATE_EPOCH":"1798502400","TZ":"UTC"}); shutil.rmtree(d)
b=bytearray(open(out+".iso","rb").read()); os.remove(out+".iso")
stamp=b"2026122900000000"; 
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
f=open(film,'rb').read(); f+=bytes(-len(f)%2048); N=DATA+len(f)//2048+150 # and two seconds of nothing
b=b+f+bytes(150*2048)
with open(out+".bin","wb") as o:
    for l in range(N): o.write(sector(l,b[l*2048:l*2048+2048]))
open(cue,"w").write('FILE "%s.bin" BINARY\n  TRACK 01 MODE1/2352\n    INDEX 01 00:00:00\n'%os.path.basename(out)); print('game: program',len(open(prog,'rb').read())//1024,'KB, disc',N*2352>>20,'MB')
