# pack.py boot.bin game.bin sub.bin OUTDIR : the archive MAME looks for (names of an existing set, all the content is ours)
import sys,zipfile
R=lambda n:open(n,"rb").read()
boot,game,sub,out=R(sys.argv[1]),R(sys.argv[2]),R(sys.argv[3]),sys.argv[4]
swap=lambda b:bytes(x for i in range(0,len(b),2) for x in (b[i+1],b[i]))
prog=(boot.ljust(0x10000,b"\0")+game).ljust(1<<22,b"\xff"); assert len(prog)==1<<22
data=R("data.bin").ljust(1<<24,b"\0"); P=R("points.bin"); T=R("tiles.bin").ljust(1<<25,b"\0"); M=1<<23; Z=bytes(M); H=1<<22
half=lambda b,k:b"".join(b[i:i+2] for i in range(k,len(b),4)) # one half of each word
files=[("tss3verb.2",prog[0::2]),("tss3verb.1",prog[1::2]),("tss1vera.3",swap(sub.ljust(1<<19,b"\0"))),("tss1mtah.2j",data[0::2]),("tss1mtal.2h",data[1::2]),("tss1mtbh.2m",Z),("tss1mtbl.2f",Z)]
files+=[(n,T[k*M:k*M+M]) for k,n in enumerate(("tss1cgll.4m","tss1cglm.4k","tss1cgum.4j","tss1cguu.4f"))]+[("tss1ccrl.7f",R("map.bin")),("tss1ccrh.7e",bytes(1<<21))]
for k in range(3): p=P[k*M:k*M+M]; files+=[(f"tss1pt{k}h.{'754'[k]}a",swap(half(p,0))),(f"tss1pt{k}l.{'754'[k]}c",swap(half(p,2)))]
files+=[("tss1wavel.2c",R("wave.bin").ljust(M,b"\0")),("tss1waveh.2a",Z)]
files+=[("tssioprog.ic3",(b"\1\0"*128+b"\x40\xfe").ljust(0x40000,b"\0"))] # the board for guns and buttons: a program that does nothing
with zipfile.ZipFile(out+"/timecrs2.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n,b in files: i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
