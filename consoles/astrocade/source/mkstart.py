# mkstart.py OUT.zip : start program of our own for emulators that ask for the console's: jumps to the cartridge
import sys,zipfile
b=bytearray(b"\xff"*8192); b[0:4]=bytes([0xF3,0xC3,0,0x20])
z=zipfile.ZipInfo("astro.bin",(1980,1,1,0,0,0)); zipfile.ZipFile(sys.argv[1],"w").writestr(z,bytes(b))
