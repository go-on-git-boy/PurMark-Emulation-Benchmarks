# pack.py GAME.bin BOOT.bin ROOT OUT.zip : the download. The game, our start file (gameking.zip, as MAME looks for it),
# license and bundling notes; fixed dates, so that the same parts give the same file
import sys,io,zipfile
game,boot,root,out=sys.argv[1:]
def z(f,files,date):
    with zipfile.ZipFile(f,"w") as a:
        for n,d in files:
            i=zipfile.ZipInfo(n,date); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; a.writestr(i,d,compresslevel=9)
b=open(boot,"rb").read(); assert len(b)==0x4000
s=io.BytesIO(); z(s,[("gm218.bin",bytes(0x4000)+b+bytes(0x78000))],(1980,1,1,0,0,0))
z(out,[("GameKing Benchmark.bin",open(game,"rb").read()),("gameking.zip",s.getvalue()),("LICENSE.txt",open(root+"/LICENSE","rb").read()),("BUNDLING.txt",open(root+"/BUNDLING.md","rb").read())],(2026,12,29,0,0,0))
