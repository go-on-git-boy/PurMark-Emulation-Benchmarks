# disc.py PROGRAM OUTDIR NAME MUSIC.WAV : the program as a file (.exe) and on a disc (.bin and .cue). The disc has no boot picture or license text of the maker of the console, so a console with its own start program refuses it unless it's changed for that; emulators start it
import sys,struct
import wave; raw=open(sys.argv[1],'rb').read(); out,name=sys.argv[2:4]; w=wave.open(sys.argv[4]); assert w.getparams()[:3]==(2,2,44100); song=w.readframes(w.getnframes()); song+=bytes(-len(song)%2352); raw+=bytes(-len(raw)%2048)
exe=(b'PS-X EXE'+bytes(8)+struct.pack('<IIII',0x80010000,0,0x80010000,len(raw))+bytes(16)+struct.pack('<II',0x801FFFF0,0)).ljust(2048,b'\0')+raw
open(f'{out}/{name}.exe','wb').write(exe)
b16=lambda v:struct.pack('<H',v)+struct.pack('>H',v); b32=lambda v:struct.pack('<I',v)+struct.pack('>I',v); DATE=bytes([123,12,23,0,0,0,0])
def rec(n,lba,size,d): r=bytes([0,0])+b32(lba)+b32(size)+DATE+bytes([2 if d else 0,0,0])+b16(1)+bytes([len(n)])+n+(b'' if len(n)&1 else b'\0')+bytes([0,0,0,0,0x0D if not d else 0x8D,0x55 if d else 0x11,0x58,0x41])+bytes(6); return bytes([len(r)])+r[1:]
cnf=b'BOOT = cdrom:\\BENCH.EXE;1\r\nTCB = 4\r\nEVENT = 10\r\nSTACK = 801FFFF0\r\n'; root=22; fcnf=23; fexe=24; total=fexe+len(exe)//2048+150; total+=-total%75 # the music starts on a whole second, because the console tells places only that exactly
s={}; pad=lambda t,n:t.encode().ljust(n)
pvd=b'\1CD001\1\0'+pad('PLAYSTATION',32)+pad('BENCHMARK',32)+bytes(8)+b32(total)+bytes(32)+b16(1)+b16(1)+b16(2048)+b32(10)+struct.pack('<II',18,19)+struct.pack('>II',20,21)+rec(b'\0',root,2048,1)
pvd=pvd.ljust(190,b' ')+pad('BENCHMARK',128)+pad('',128)+pad('',128)+pad('PLAYSTATION',128)+pad('',37*3); pvd+=(b'2023122300000000\0'*2+b'0'*16+b'\0'+b'0'*16+b'\0')+b'\1\0'; pvd=pvd.ljust(1024,b'\0')+b'CD-XA001'; s[16]=pvd; s[17]=b'\xffCD001\1'
for k,e in ((18,'<'),(19,'<'),(20,'>'),(21,'>')): s[k]=struct.pack('BB',1,0)+struct.pack(e+'IH',root,1)+b'\0\0'
s[root]=rec(b'\0',root,2048,1)+rec(b'\1',root,2048,1)+rec(b'BENCH.EXE;1',fexe,len(exe),0)+rec(b'SYSTEM.CNF;1',fcnf,len(cnf),0); s[fcnf]=cnf
for i in range(len(exe)//2048): s[fexe+i]=exe[i*2048:i*2048+2048]
ET=[]
for i in range(256):
    c=i
    for _ in range(8): c=c>>1^(0xD8018001 if c&1 else 0)
    ET.append(c)
def edc(d):
    c=0
    for x in d: c=c>>8^ET[(c^x)&255]
    return struct.pack('<I',c)
F=[(i<<1)^(0x11D if i&128 else 0) for i in range(256)]; B=[0]*256
for i in range(256): B[i^F[i]]=i
def ecc(d,ma,mi,mu,inc):
    a=bytearray(ma); b=bytearray(ma); size=ma*mi
    for j in range(ma):
        k=(j>>1)*mu+(j&1); x=y=0
        for _ in range(mi):
            t=d[k]; k+=inc
            if k>=size: k-=size
            x=F[x^t]; y^=t
        x=B[F[x]^y]; a[j]=x; b[j]=x^y
    return bytes(a+b)
bcd=lambda v:v//10<<4|v%10
with open(f'{out}/{name}.bin','wb') as f:
    for i in range(total):
        d=s.get(i,b'').ljust(2048,b'\0'); sub=bytes([0,0,8,0])*2; body=sub+d; body+=edc(body); z=b'\0\0\0\0'+body; z+=ecc(z,86,24,2,86); z+=ecc(z,52,43,86,88); m=i+150
        f.write(b'\0'+b'\xff'*10+b'\0'+bytes([bcd(m//4500),bcd(m//75%60),bcd(m%75),2])+z[4:])
    f.write(bytes(2352*150)+song) # track 2: two seconds of silence, then the music
msf=lambda n:f'{n//4500:02}:{n//75%60:02}:{n%75:02}'
open(f'{out}/{name}.cue','w').write(f'FILE "{name}.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n  TRACK 02 AUDIO\n    INDEX 00 {msf(total)}\n    INDEX 01 {msf(total+150)}\n')
