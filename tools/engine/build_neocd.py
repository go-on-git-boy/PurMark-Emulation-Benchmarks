# build_neocd.py PROG SOUNDPROG OUT.cue : the disc (ISO 9660). IPL.TXT says what the console loads where before the game starts
import sys,os,struct
L=2048; cue=os.path.abspath(sys.argv[3]); iso=os.path.splitext(cue)[0]+".iso"; rd=lambda n:open(n,"rb").read()
F={"BENCH.PRG":rd(sys.argv[1]),"BENCHD.PRG":rd("assets.bin"),"BENCH.FIX":rd("fix.bin"),"BENCH.Z80":rd(sys.argv[2]),"BENCH.PCM":rd("pcm.bin")}
assert len(F["BENCHD.PRG"])<=0xE0000,"tables too large for the program memory above 1.1 MB"
spr=rd("sprites.bin"); ipl=["BENCH.PRG,0,0","BENCHD.PRG,0,120000","BENCH.FIX,0,0"]
for k in range(0,len(spr),1<<20): F["BENCH%d.SPR"%(k>>20)]=spr[k:k+(1<<20)]; ipl.append("BENCH%d.SPR,%d,0"%(k>>20,k>>20))
ipl+=["BENCH.Z80,0,0","BENCH.PCM,0,0"]; F["IPL.TXT"]=("\r\n".join(ipl)+"\r\n\x1a").encode()
b2=lambda v,f:struct.pack("<"+f,v)+struct.pack(">"+f,v)
def rec(name,lba,size,d=0): r=b2(lba,"I")+b2(size,"I")+bytes((126,12,28,0,0,0,0,2 if d else 0,0,0))+b2(1,"H")+bytes((len(name),))+name; r+=b"\0"*(len(name)%2==0); return bytes((len(r)+2,0))+r
names=sorted(F); lba=23; pos={}
for f in names: pos[f]=lba; lba+=-(-len(F[f])//L)
total=max(lba,300)+150; root=rec(b"\0",20,L,1)+rec(b"\1",20,L,1)+b"".join(rec(f.encode()+b";1",pos[f],len(F[f])) for f in names)
s=lambda t,k:t.encode().ljust(k); date=b"2026122800000000\0"; none=b"0"*16+b"\0"
pvd=b"\1CD001\1\0"+s("",32)+s("PURMARK",32)+bytes(8)+b2(total,"I")+bytes(32)+b2(1,"H")+b2(1,"H")+b2(L,"H")+b2(10,"I")+struct.pack("<II",18,0)+struct.pack(">II",19,0)+rec(b"\0",20,L,1)+s("",128*4+37*3)+date+date+none+none+b"\1"
D=bytearray(total*L)
def put(l,b): D[l*L:l*L+len(b)]=b
put(16,pvd); put(17,b"\xffCD001\1"); put(18,b"\1\0"+struct.pack("<I",20)+b"\1\0\0\0"); put(19,b"\1\0"+struct.pack(">I",20)+b"\0\1\0\0"); put(20,root)
for f in names: put(pos[f],F[f])
open(iso,"wb").write(D); open(cue,"w",newline="\r\n").write('FILE "%s" BINARY\n  TRACK 01 MODE1/2048\n    INDEX 01 00:00:00\n'%os.path.basename(iso))
print("game: program %d KB, tables %d KB, sprites %d KB, disc %d KB"%(len(F["BENCH.PRG"])//1024,len(F["BENCHD.PRG"])//1024,len(spr)//1024,len(D)//1024))
