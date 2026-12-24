# mkstart.py OUT.zip : start programs of our own for the Adventure Vision, nothing of the console's maker is in them.
# The first hands over to the cartridge, the second is the sound processor's: after its reset it reads a note (0: none) and plays it until the next reset.
import sys,zipfile
b=bytearray(1024); b[0:6]=bytes([0x15,0x23,0xFF,0x39,0x04,0x04]) # dis i; mov a,#$FF; outl p1,a: from here on the cartridge is read
c=bytearray([0x00]+[0x44]*3+[0x0F,0x33,0x2E,0x06,0x05,0x5F])
stop=len(c); c+=bytes([0xC0|stop])              # note 0: stays here
loop=len(c); c+=bytes([0x0E,0x05,0x40,0x06,0x33,0x3A,0x0F,0x05])
d=len(c); c+=bytes([0x51,0xC0|d,0xC0|loop])
z=zipfile.ZipFile(sys.argv[1],"w")
for n,v in (("ins8048-11kdp_n.u5",bytes(b)),("cop411l-kcn_n.u8",bytes(c).ljust(512,b"\0"))): z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),v)
z.close()
