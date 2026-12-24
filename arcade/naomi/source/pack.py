# pack.py naomi|atomiswave boot.bin game.bin OUTDIR : the cartridge and the archives emulators look for
import sys,zipfile,struct
kind,boot,raw,out=sys.argv[1],open(sys.argv[2],"rb").read(),open(sys.argv[3],"rb").read(),sys.argv[4]
def put(name,files):
    with zipfile.ZipFile(f"{out}/{name}.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in files: i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
# the head of a cartridge as the board describes it: name, what to load where, where to start. Our own texts, no code of the maker
size=0x1000+len(raw)+31&~31; h=bytearray(b"\xff"*0x500); T={"naomi":b"NAOMI BENCHMARK","atomiswave":b"ATOMISWAVE BENCHMARK","naomi2":b"NAOMI 2 BENCHMARK"}[kind]
h[0:16]=b"NAOMI           " if kind=="naomi" else b"Naomi2          " if kind=="naomi2" else T[:16]; h[0x10:0x30]=b"HOMEBREW".ljust(32); 
for i in range(8): h[0x30+i*32:0x50+i*32]=T.ljust(32)
h[0x130:0x138]=struct.pack("<HBB",2026,12,24)+b"BNCH"; h[0x138:0x260]=bytes(0x128); h[0x260:0x360]=b"CREDIT TO START".ljust(32)*8
h[0x360:0x36C]=struct.pack("<3I",0,0x0C020000,size); h[0x3C0:0x3CC]=struct.pack("<3I",0,0x0C020000,size); h[0x420:0x428]=struct.pack("<2I",0x0C021000,0x0C021000); h[0x428:0x430]=bytes([255,15,7,3,0,0,255,255])
c=bytes(h).ljust(0x1000,b"\0")+raw; c=c.ljust(size,b"\0"); assert len(c)<=1<<22
if kind=="naomi":
    b=boot.ljust(1<<21,b"\0"); L="hgedcba"
    put("naomi",[(f"epr-2157{k}{l}.ic27",b) for k in "678" for l in L if (k,l) not in (("7","f"),)])
    open(f"{out}/Naomi Benchmark.bin","wb").write(c.ljust(1<<20,b"\xff"))
    put("cspike",[("epr-23210.ic22",c.ljust(1<<22,b"\xff"))]+[(f"mpr-{23197+i}.ic{i}"+"s"*(i==12),bytes(1<<23)) for i in range(1,13)]
        +[("315-6146.bin",b"\x18\xfe".ljust(2048,b"\0"))]+[(n,b"\x18\xfe".ljust(16384,b"\0")) for n in ("sp5001.bin","sp5001-a.bin","sp5001-b.bin","sp5002-a.bin","315-6215.bin")]+[("main_eeprom.bin",bytes(128)),("x76f100_eeprom.bin",bytes(132)),("315-6188.ic31",bytes(8244))]) # MAME asks for the button board's programs too: here they only wait
elif kind=="naomi2":
    b=boot.ljust(1<<21,b"\0"); put("naomi2",[(f"epr-2360{k}.ic27",b) for k in ("5b","5c","7b","7c","8b","8c","9b","5c_multi")])
    open(f"{out}/Naomi 2 Benchmark.bin","wb").write(c.ljust(1<<20,b"\xff"))
    put("wldrider",[("epr-23622.ic22",c.ljust(1<<22,b"\xff"))]+[(f"mpr-{23610+i}.ic{i}",bytes(1<<24)) for i in range(1,11)])
else:
    b=boot.ljust(1<<17,b"\0"); put("awbios",[("bios0.ic23",b),("bios1.ic23",b),("fpr-24363.ic48",b*4)])
    put("dolphin",[("ax0401p01.ic18",c.ljust(1<<23,b"\xff"))]+[(f"ax040{i}m01.ic{10+i}",bytes(1<<24)) for i in range(1,6)])
