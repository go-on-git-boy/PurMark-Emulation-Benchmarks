# pack.py boot.bin game.raw OUTDIR : the two archives emulators look for. The game stands in for the game chip of an existing set, whose name emulators need
import sys,zipfile,struct
boot,raw,out=open(sys.argv[1],"rb").read(),open(sys.argv[2],"rb").read(),sys.argv[3]
def put(name,files):
    with zipfile.ZipFile(f"{out}/{name}.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in files: i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
swap=lambda b: bytes(b[i^1] for i in range(len(b)))
b=swap(boot.ljust(524288,b"\0")); assert len(boot)<=524288
put("stvbios",[(n,b) for n in ("epr-23603.ic8","epr-20091.ic8","epr-19730.ic8","epr-17951a.ic8","epr-17952a.ic8","epr-17954a.ic8","epr-19854.ic8")]+[("epr-18022.ic2",bytes(65536))]) # the last one belongs to a sign on top of the cabinet: empty
c=(b"ST-V BENCHMARK 1"+struct.pack(">2I",0x06004000,len(raw)+3&~3)).ljust(256,b"\0")+raw; assert len(c)<=1<<20
put("bakubaku",[("fpr17969.13",c.ljust(1<<20,b"\0"))]+[(f"mpr1797{i}.{i+2}",bytes(4<<20)) for i in range(4)])
