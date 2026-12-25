# pack.py boot.bin last.bin sound.bin OUTDIR : makes the archive that MAME looks for (the names of an existing set, all the content is ours). Files hold 16 bits at a time, the low byte first
import sys,zipfile
boot,last,snd=(open(f,"rb").read() for f in sys.argv[1:4]); out=sys.argv[4]; data,models,wave=(open(f,"rb").read() for f in ("data.bin","models.bin","wave.bin"))
def turn(b): b=bytearray(b); b[0::2],b[1::2]=b[1::2],b[0::2]; return bytes(b)
def half(b,k): return bytes(x for i in range(k,len(b),4) for x in b[i:i+2])     # every second 16 bits
prg=bytearray(b"\xff"*0x200000); prg[-0x20000:-0x20000+len(boot)]=boot; prg[-4:]=last; assert len(boot)<0x1FFF0
F=[("837c01.27p",turn(prg))]
def add(name,b,size): assert len(b)<=size,name; F.append((name,b.ljust(size,b"\0")))
add("837a04.16t",turn(half(data,0)),0x200000); add("837a05.14t",turn(half(data,2)),0x200000)
add("837a13.24u",turn(half(models,0)),0x400000); add("837a14.32u",turn(half(models,2)),0x400000)
for n in ("837a15.24v","837a16.32v"): add(n,b"",0x400000)
add("837a08.7s",turn(snd+bytes(len(snd)&1)),0x80000); add("837a09.16p",wave,0x400000); add("837a10.14p",b"",0x400000); add("m48t58y-70pc1_jac",b"",0x2000); add("security_eeprom_ja",b"",0x224)
with zipfile.ZipFile(out+"/gradius4.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n,b in F: i=zipfile.ZipInfo(n,(2026,12,25,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
