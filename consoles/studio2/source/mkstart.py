# mkstart.py OUT.zip : a start program of our own for the Studio II. It only calls the cartridge's first routine, nothing of the console's maker is in it.
import sys,zipfile
b=bytearray(512); p=[0x71,0x00, 0xF8,0x04,0xBA,0xF8,0x00,0xAA, 0x4A,0xB3,0x4A,0xA3, 0xD3]; b[:len(p)]=bytes(p)
z=zipfile.ZipFile(sys.argv[1],"w")
for i,n in enumerate(("84932.ic11","84933.ic12","85456.ic13","85457.ic14")): z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),bytes(b) if i==0 else bytes([i])*512)
z.close()
