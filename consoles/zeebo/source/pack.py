# pack.py GAME.elf GAME.bin ID OUT.zip : the finished package. The program with the list of places that hold addresses, the file that names it, both in the folders the console uses.
import struct,sys,zipfile
elf,flat,ident,out=sys.argv[1:]; e=open(elf,"rb").read(); image=bytearray(open(flat,"rb").read())
shoff,=struct.unpack_from("<I",e,32); shentsize,shnum=struct.unpack_from("<HH",e,46); sec=[struct.unpack_from("<10I",e,shoff+i*shentsize) for i in range(shnum)]
end=max(s[3]+s[5] for s in sec if s[2]&2); image+=bytes(-(-end//8)*8-len(image)) # the empty memory of the game is part of the file
fix=set()
for s in sec:
    if s[1]!=9 or not sec[s[7]][2]&2: continue
    sym=sec[s[6]]
    for o in range(s[4],s[4]+s[5],8):
        at,info=struct.unpack_from("<II",e,o); kind=info&255; shndx,=struct.unpack_from("<H",e,sym[4]+(info>>8)*16+14)
        if kind==2:
            if shndx not in (0,0xFFF1): fix.add(at)
            assert shndx!=0
        else: assert kind in (3,28,29,1,40),(kind,hex(at))
mark=struct.pack("<I",0x12345678); at=image.index(mark); assert image.count(mark)==1; struct.pack_into("<I",image,at,len(image))
image+=b"".join(struct.pack("<I",a) for a in sorted(fix))+struct.pack("<i",-1)
cls=0x0109B3C5; body=struct.pack("<5I",cls,0,1,0,0); table=0x20; first=table+8
mif=struct.pack("<4H6I",0x11,1,1,0,0x20,0,table,1,first,len(body))+struct.pack("<2I",first,first+len(body))+body
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
    for name,data in (("mod/%s/benchmark.mod"%ident,bytes(image)),("mif/%s.mif"%ident,mif)): i=zipfile.ZipInfo(name,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,data,compresslevel=9)
print("program",len(image),"addresses",len(fix))
