# make.py ROM OUT.zip : control ROM and our own letters under the names that MAME wants
import sys,zipfile,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"common")); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"../common"))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import letters
g=bytearray()
for i in range(64):
    r=letters.L.get(chr(i if i>=32 else i+64),"0 0 0 0 0 0 0").split(); g+=bytes(int(x,16) for x in r)+b"\0"
z=zipfile.ZipFile(sys.argv[2],"w",zipfile.ZIP_DEFLATED)
rom=open(sys.argv[1],"rb").read(); assert len(rom)==512==len(g)
for n,d in(("scios_v1.bin",rom),("scios_v2.bin",rom),("dm8678cab.bin",bytes(g))): z.writestr(zipfile.ZipInfo(n,(1980,1,1,0,0,0)),d)
z.close()
