# build_neogeo.py PROG SOUNDPROG STARTPROG OUT.neo : the cartridge as one file (.neo, as Geolith opens it) and our own start files (aes.zip) beside it
import sys,os,struct,zipfile
rd=lambda n:open(n,"rb").read(); O=os.path.abspath(sys.argv[4])
up=lambda b,k:b+bytes(k-len(b)); swap=lambda b:bytes(b[i^1] for i in range(len(b)))
def power(b,least):
    k=least
    while k<len(b): k*=2
    return up(b,k)
prog,tables=rd(sys.argv[1]),rd("assets.bin"); assert len(prog)<=0x100000 and len(tables)<=0x100000
P=up(prog,0x100000)+up(tables,0x100000)      # the second megabyte is seen from 0x200000 on
S=power(rd("fix.bin"),0x20000); M=power(rd(sys.argv[2]),0x20000); V=power(rd("pcm.bin"),0x80000)
c=rd("sprites.bin"); C=bytearray(power(c,0x100000))
C[0::4],C[1::4],C[2::4],C[3::4]=C[1::4],C[3::4],C[0::4],C[2::4]     # from the order of the CD console to that of the two picture chips side by side
h=b"NEO\1"+struct.pack("<10I",len(P),len(S),len(M),len(V),0,len(C),2026,0,0,0x9999)+b"Benchmark".ljust(33,b"\0")+b"home made".ljust(17,b"\0")
open(O,"wb").write(h.ljust(4096,b"\0")+swap(P)+S+M+V+bytes(C))
# how lines are left out when the chip makes a picture lower: the console has a chip with such a list, this one is calculated
lo=bytearray(b"\xff"*0x10000)
for z in range(256):
    for i in range(z+1): lo[z<<8|i]=(2*i+1)*256//(2*(z+1))
F={"neo-epo.bin":swap(up(rd(sys.argv[3]),0x20000)),"000-lo.lo":bytes(lo)*2}
with zipfile.ZipFile(os.path.join(os.path.dirname(O),"aes.zip"),"w") as z:
    for f,b in F.items(): z.writestr(zipfile.ZipInfo(f,(2026,12,24,0,0,0)),b,zipfile.ZIP_DEFLATED)
print("game: program %d KB, tables %d KB, sprites %d KB, sound %d KB, cartridge %d KB"%(len(prog)//1024,len(tables)//1024,len(c)//1024,len(rd("pcm.bin"))//1024,os.path.getsize(O)//1024))
