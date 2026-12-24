import sys,zipfile,dcs
K,b,out=sys.argv[1],open(sys.argv[2],"rb").read(),sys.argv[3]
def put(name,files):
    with zipfile.ZipFile(f"{out}/{name}.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,d in files: i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,d)
def disk(name):    # the hard disk the board has to have: an empty one, nothing reads it
    import os,struct,hashlib
    hunk=4096; cyl,heads,secs=8,4,16; size=cyl*heads*secs*512; n=size//hunk; meta=f"CYLS:{cyl},HEADS:{heads},SECS:{secs},BPS:512".encode()+b"\0"
    raw=hashlib.sha1(bytes(size)).digest(); head=b"MComprHD"+struct.pack(">II",124,5)+bytes(16)+struct.pack(">QQQII",size,124,124+4*n,hunk,512)+raw+hashlib.sha1(raw+b"GDDD"+hashlib.sha1(meta).digest()).digest()+bytes(20)
    os.makedirs(f"{out}/{name}",exist_ok=True); open(f"{out}/{name}/{name}.chd","wb").write(head+bytes(4*n)+b"GDDD"+struct.pack(">I",1<<24|len(meta))+bytes(8)+meta)
if K=="viper":
    b=bytes(0x100)+b; assert len(b)<=1<<18; b=b.ljust(1<<18,b"\xff")
    put("kviper",[("941b01.u25",b),("941a01.u25",b),("ds2430.u3",bytes(40))]); sys.exit()
assert len(b)<=1<<19; b=b.ljust(1<<19,b"\xff"); sound=dcs.b.ljust(1<<15,b"\0")
if K=="seattle": put("blitz99",[("bltz9910.u32",b),("sound102.u95",sound),("481_blitz-99.u96",bytes(1<<13))]); disk("blitz99")
if K=="vegas": put("gauntleg",[("legend15.bin",b),("vegassio.bin",sound),("322_gauntlet.u37",bytes(1<<13))]); disk("gauntleg")
