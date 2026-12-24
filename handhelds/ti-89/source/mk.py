# mk89.py GAME ENTRY(hex) OUT.zip : the 2 MB of flash memory with the game in it; the 68000 finds its first two addresses at 12088
import sys,zipfile
d=open(sys.argv[1],"rb").read(); r=bytearray(b"\xff"*0x200000); r[0x12088:0x12090]=(0x20000).to_bytes(4,"big")+int(sys.argv[2],16).to_bytes(4,"big"); r[0x12100:0x12100+len(d)]=d
r[0x104:0x108]=(0x200).to_bytes(4,"big"); r[0x200:0x204]=bytes(4) # no word about the kind of display: the first kind
z=zipfile.ZipFile(sys.argv[3],"w",zipfile.ZIP_DEFLATED); z.writestr(zipfile.ZipInfo("ti89v100.rom",(1996,12,24,0,0,0)),bytes(r),zipfile.ZIP_DEFLATED); z.close()
