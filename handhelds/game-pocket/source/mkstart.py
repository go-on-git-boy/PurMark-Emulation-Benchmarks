# makes the start file: a program of our own that jumps into the cartridge and passes the timer's interrupt on to it
import sys,zipfile
b=bytearray(4096); b[0:3]=bytes([0x54,0x20,0x40]); b[8:11]=bytes([0x54,0x0F,0x40])
z=zipfile.ZipFile(sys.argv[1],"w",zipfile.ZIP_DEFLATED); z.writestr(zipfile.ZipInfo("egpcboot.bin"),bytes(b))
