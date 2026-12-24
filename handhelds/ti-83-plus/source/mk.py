# mk.py MODEL GAME OUTDIR : the 32 KB of the game become the start file
import sys,zipfile
m,g,o=sys.argv[1:]; d=open(g,"rb").read(); assert len(d)<=0x8000,len(d); d=d.ljust(0x8000,b"\xff")
size,name,also={"ti83p":(0x80000,"ti83pv116.bin",[0x1F]),"ti85":(0x20000,"ti85v100.bin",[])}[m]
r=bytearray(b"\xff"*size); r[:0x8000]=d
for p in also: r[p*0x4000:p*0x4000+0x4000]=d[:0x4000] # the page that is there when the power comes on
z=zipfile.ZipFile(f"{o}/{m}.zip","w",zipfile.ZIP_DEFLATED); z.writestr(zipfile.ZipInfo(name,(1996,12,24,0,0,0)),bytes(r),zipfile.ZIP_DEFLATED); z.close()
