# pack.py game.bin sound.bin wave.bin rom68.bin OUTDIR : the archive MAME looks for (names of an existing set, all the content is ours)
import sys,zipfile
R=lambda n:open(n,"rb").read()
game,s,w,head,out=R(sys.argv[1]),R(sys.argv[2]),R(sys.argv[3]),R(sys.argv[4]),sys.argv[5]
import struct
a=struct.unpack("<8I",game[:32]); game=game[:16]+struct.pack("<I",-(a[0]+a[1]+a[3])&0xFFFFFFFF)+game[20:]
swap=lambda b:bytes(x for i in range(0,len(b),2) for x in (b[i+1],b[i]))
half=lambda b,k:b"".join(b[i:i+2] for i in range(k,len(b),4)) # one half of each word
head=head.ljust(0x40,b"\0"); assert len(head)==0x40 and len(s)<=0x1800; snd=(head+s.ljust(0x2000,b"\0")+w); assert len(snd)<=0x20040; snd=snd.ljust(1<<19,b"\0")
M=1<<21; Z=bytes(M); prog=game.ljust(1<<19,b"\xff"); assert len(prog)==1<<19
data=R("data.bin").ljust(1<<24,b"\0"); P=R("points.bin"); T=R("tiles.bin"); assert len(P)==6*M and len(T)==2*M
files=[]
def two(a,b,d): files.extend([(a,half(d,0)),(b,half(d,2))])
two("epr-18385.12","epr-18386.13",prog[:1<<18]); two("epr-18387.14","epr-18388.15",prog[1<<18:])
for k,(a,b) in enumerate((("mpr-17560.10","mpr-17561.11"),("mpr-17558.8","mpr-17559.9"),("mpr-17566.6","mpr-17567.7"),("mpr-17564.4","mpr-17565.5"))): two(a,b,data[k*2*M:k*2*M+2*M])
for k,(a,b) in enumerate((("mpr-17554.16","mpr-17548.20"),("mpr-17555.17","mpr-17549.21"),("mpr-17556.18","mpr-17550.22"))): two(a,b,P[k*2*M:k*2*M+2*M])
two("mpr-17553.25","mpr-17552.24",T); files+=[("mpr-17547.27",Z),("mpr-17546.26",Z),("epr-17574.30",swap(snd))]
files+=[(n,Z) for n in ("mpr-17573.31","mpr-17572.32","mpr-17571.36","mpr-17570.37")]
files+=[(n,bytes(1<<17)) for n in ("opr-14742a.45","opr-14743a.46","opr-14744.58","opr-14745.59","opr-14746.62","opr-14747.63")]+[(n,bytes(1<<19)) for n in ("mpr-16310.15","mpr-16311.16","mpr-16312.14")]
files+=[("epr-18022.ic2",bytes((0xF3,0x18,0xFE)).ljust(1<<16,b"\0"))] # the lamp board: a program that does nothing
with zipfile.ZipFile(out+"/vf2.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n,b in files: i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
