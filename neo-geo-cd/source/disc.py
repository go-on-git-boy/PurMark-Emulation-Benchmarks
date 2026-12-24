# disc.py OUT.cue : puts the files on a disc (ISO 9660) with a list of contents
import sys,os,re,struct
L=2048; cue=sys.argv[1]; iso=os.path.splitext(cue)[0]+".iso"; at,n=map(int,re.search(r"#define PAGE 0,(\d+)ul,(\d+)",open("assets.h").read()).groups())
F={"IPL.TXT":b"BENCH.PRG,0,0\r\nBENCH.FIX,0,0\r\nLINE.FIX,0,4000\r\nBENCH.SPR,0,0\r\nBENCH.Z80,0,0\r\n\x1a","BENCH.PRG":open("game.bin","rb").read(),"BENCH.FIX":open("data.bin","rb").read()[at:at+n],"LINE.FIX":open("stat.bin","rb").read(),"BENCH.SPR":open("spr.bin","rb").read(),"BENCH.Z80":open("snd.bin","rb").read()}
b2=lambda v,f:struct.pack("<"+f,v)+struct.pack(">"+f,v)
def rec(name,lba,size,d=0): r=b2(lba,"I")+b2(size,"I")+bytes((126,12,24,0,0,0,0,2 if d else 0,0,0))+b2(1,"H")+bytes((len(name),))+name; r+=b"\0"*(len(name)%2==0); return bytes((len(r)+2,0))+r
names=sorted(F); lba=23; pos={}
for f in names: pos[f]=lba; lba+=-(-len(F[f])//L)
total=max(lba,300)+150; root=rec(b"\0",20,L,1)+rec(b"\1",20,L,1)+b"".join(rec(f.encode()+b";1",pos[f],len(F[f])) for f in names)
s=lambda t,k:t.encode().ljust(k); date=b"2026122400000000\0"; none=b"0"*16+b"\0"
pvd=b"\1CD001\1\0"+s("",32)+s("BENCHMARK",32)+bytes(8)+b2(total,"I")+bytes(32)+b2(1,"H")+b2(1,"H")+b2(L,"H")+b2(10,"I")+struct.pack("<II",18,0)+struct.pack(">II",19,0)+rec(b"\0",20,L,1)+s("",128*4+37*3)+date+date+none+none+b"\1"
D=bytearray(total*L)
def put(l,b): D[l*L:l*L+len(b)]=b
put(16,pvd); put(17,b"\xffCD001\1"); put(18,b"\1\0"+struct.pack("<I",20)+b"\1\0\0\0"); put(19,b"\1\0"+struct.pack(">I",20)+b"\0\1\0\0"); put(20,root)
for f in names: put(pos[f],F[f])
open(iso,"wb").write(D); open(cue,"w",newline="\r\n").write(f'FILE "{os.path.basename(iso)}" BINARY\n  TRACK 01 MODE1/2048\n    INDEX 01 00:00:00\n'); print("disc",len(D),{f:len(F[f]) for f in names})
