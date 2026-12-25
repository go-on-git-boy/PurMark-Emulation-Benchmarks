# pack.py game.bin OUT.zip : the start file as MAME looks for it
import sys,zipfile
b=open(sys.argv[1],'rb').read(); n=0x11b6b0; assert len(b)<=n,len(b)
with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as z: z.writestr(zipfile.ZipInfo('zaurus sl-b500 - 5600,zimage.bin',(2024,12,25,0,0,0)),b+bytes(n-len(b)),zipfile.ZIP_DEFLATED)
print(len(b),'bytes')
