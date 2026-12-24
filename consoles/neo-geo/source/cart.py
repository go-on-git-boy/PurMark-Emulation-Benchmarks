# cart.py OUTDIR : the cartridge as one file (.neo) and our own start files (aes.zip)
import sys,os,re,struct,zipfile
O=sys.argv[1]; data=open("data.bin","rb").read(); at,n=map(int,re.search(r"#define PAGE 0,(\d+)ul,(\d+)",open("assets.h").read()).groups())
up=lambda b,k:b+bytes(k-len(b)); swap=lambda b:bytes(b[i^1] for i in range(len(b)))
P=up(open("game.bin","rb").read(),0x80000); assert n<=0x4000; S=up(up(data[at:at+n],0x4000)+open("stat.bin","rb").read(),0x20000); M=up(open("snd.bin","rb").read(),0x20000)
c=open("spr.bin","rb").read(); k=0x100000
while k<len(c): k*=2
C=bytearray(k)
for i in range(0,len(c),4): C[i],C[i+1],C[i+2],C[i+3]=c[i+1],c[i+3],c[i],c[i+2] # the two picture chips side by side
V=bytes(0x80000)
h=b"NEO\1"+struct.pack("<10I",len(P),len(S),len(M),len(V),0,len(C),2026,0,0,0x9999)+b"Benchmark".ljust(33,b"\0")+b"home made".ljust(17,b"\0")
open(O+"/Neo Geo Benchmark.neo","wb").write(h.ljust(4096,b"\0")+swap(P)+S+M+V+bytes(C))
# how lines are left out when the chip makes a picture lower: for each height 1 to 256 which of the 256 lines are shown, evenly spread. The console has a chip with such a list; this one is calculated
lo=bytearray(b"\xff"*0x10000)
for z in range(256):
    for i in range(z+1): lo[z<<8|i]=(2*i+1)*256//(2*(z+1))
F={"neo-epo.bin":swap(up(open("bios.bin","rb").read(),0x20000)),"000-lo.lo":bytes(lo)*2}
with zipfile.ZipFile(O+"/aes.zip","w",zipfile.ZIP_DEFLATED) as z:
    for f,b in F.items(): z.writestr(zipfile.ZipInfo(f,(2026,12,24,0,0,0)),b,zipfile.ZIP_DEFLATED)
print("program",len(open("game.bin","rb").read()),"pictures",len(c))
