# pack.py GAME.raw START.zip : the start file for MAME. The console's 4 MB hold our game; the small helper processor (68HC05) gets four instructions that let the main processor start
import sys,zipfile
g=open(sys.argv[1],"rb").read(); assert len(g)<=4<<20; g=g.ljust(4<<20,b"\0")
c=bytearray(0x1100); p=bytes([0x3F,0x02,0xA6,0x08,0xB7,0x06,0x16,0x02,0x20,0xFE]) # clr portc; lda #8; sta ddrc; bset 3,portc; stay
c[0:len(p)]=p; c[0x10FE]=0x0F; c[0x10FF]=0x00
z=zipfile.ZipFile(sys.argv[2],"w",zipfile.ZIP_DEFLATED)
for n,v in (("bandai pippin,19960920 - kinka 1.3,- 3e6b3ee4-a52528e9ce8c.rom",g),("341s0060.bin",bytes(c)),("cuda_nvram.bin",bytes(256)),("504par4.0i.ic7",bytes(65536))): z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),v,zipfile.ZIP_DEFLATED)
z.close()
