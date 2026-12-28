# pack.py GAME.bin BOOT.bin ROOT OUT.zip : the download. The game, our start file (gamate.zip, as MAME looks for it),
# license and bundling notes; fixed dates, so that the same parts give the same file
import sys,io,zipfile
game,boot,root,out=sys.argv[1:]
def z(f,files,date,method):
    with zipfile.ZipFile(f,"w") as a:
        for n,d in files:
            i=zipfile.ZipInfo(n,date); i.compress_type=method; i.external_attr=0o644<<16; a.writestr(i,d,compresslevel=9 if method else None)
b=open(boot,"rb").read(); assert len(b)==4096
s=io.BytesIO(); z(s,[("gamate_bios_umc.bin",b),("gamate_bios_bit.bin",b)],(1980,1,1,0,0,0),zipfile.ZIP_STORED)
z(out,[("Gamate Benchmark.bin",open(game,"rb").read()),("gamate.zip",s.getvalue()),("LICENSE.txt",open(root+"/LICENSE","rb").read()),("BUNDLING.txt",open(root+"/BUNDLING.md","rb").read())],(2026,12,28,0,0,0),zipfile.ZIP_DEFLATED)
