# mkstart.py OUT.zip : a start program of our own for the VideoBrain. It only jumps into the cartridge, nothing of the console's maker is in it.
import sys,zipfile
z=zipfile.ZipFile(sys.argv[1],"w")
for n,b in (("uvres_1n.d67",b"\x29\x10\x00"),("resn2.e5",b""),("expander1.bin",b"")): z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),b.ljust(2048,b"\0"))
z.close()
