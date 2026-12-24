# startfile.py OUT.zip : a start program of our own for the APF MP1000: it only jumps into the cartridge. Nothing of the console's maker is in it.
import sys,zipfile
b=bytearray(2048); b[0:3]=bytes([0x7E,0x80,0x01]); b[0x7F8:0x800]=bytes([0x40,0]*4)
z=zipfile.ZipFile(sys.argv[1],"w"); z.writestr(zipfile.ZipInfo("apf_4000.rom",(2026,1,1,0,0,0)),bytes(b)); z.close()
