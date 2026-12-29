# makes the start file: a program of our own that only jumps into the cartridge, and empty stand-ins for the letters and the sound chip's program, which the game does not use
import sys,zipfile
b=bytearray(4096); b[0:3]=bytes([0x54,0x01,0x80])
z=zipfile.ZipFile(sys.argv[1],"w",zipfile.ZIP_DEFLATED)
for n,d in (("upd7801g.s01",b),("epochtv.chr",bytes(1024)),("epochtv.chr.s02",bytes(1024)),("upd1771c-017.s03",bytes(1024))): z.writestr(zipfile.ZipInfo(n),bytes(d))
