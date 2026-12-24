# pack.py p.bin boot.bin OUT.rpk [OUT.bin] : the cartridge, four parts of 8 KB, each with the same beginning; an .rpk is a zip file with a description for the emulator MAME
import sys,zipfile
p=open(sys.argv[1],"rb").read(); b=open(sys.argv[2],"rb").read()[:128].ljust(128,b"\0"); print("program",len(p),"of",24574); assert len(p)<=24574
p=p.ljust(4*8064,b"\0"); r=b"".join(b+p[i*8064:i*8064+8064] for i in range(4)); assert len(r)==32768
x='<?xml version="1.0" encoding="utf-8"?>\n<romset version="1.0"><resources><rom id="romimage" file="benchmark8.bin"/></resources><configuration><pcb type="paged378"><socket id="rom_socket" uses="romimage"/></pcb></configuration></romset>\n'
z=zipfile.ZipFile(sys.argv[3],"w",zipfile.ZIP_STORED)
for n,d in (("benchmark8.bin",r),("layout.xml",x.encode())): z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),d)
z.close()
if sys.argv[3][-4:]==".rpk": open(sys.argv[3][:-4]+"8.bin","wb").write(r)
