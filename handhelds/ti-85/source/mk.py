# mk85.py GAME(from 8000 on) OUTDIR : the snapshot with the game, and a start file that only waits
import sys,zipfile
d=open(sys.argv[1],"rb").read(); o=sys.argv[2]; assert len(d)<=0x7600,len(d)
s=bytearray(32976); s[0x94:0x94+len(d)]=d; r=0x40; s[r+0x18:r+0x1A]=(0xA000).to_bytes(2,"little"); s[r+0x1C:r+0x1E]=(0xF600).to_bytes(2,"little")
h=0x8094; s[h+0x28:h+0x2A]=(0xFC00).to_bytes(2,"little"); s[h+0x30]=0x10; s[h+8]=1
open(f"{o}/TI-85 Benchmark.sav","wb").write(s)
z=zipfile.ZipFile(f"{o}/ti85.zip","w",zipfile.ZIP_DEFLATED); z.writestr(zipfile.ZipInfo("ti85v100.bin",(1996,12,24,0,0,0)),bytes([0xF3,0x18,0xFE])+bytes([0xFF])*(0x20000-3),zipfile.ZIP_DEFLATED); z.close()
