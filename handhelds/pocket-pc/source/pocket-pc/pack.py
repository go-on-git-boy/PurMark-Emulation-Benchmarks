# pack.py CODE OUT.bin : a start file in the form "B000FF" that emulators and loaders of Windows CE devices take. It holds the program and the smallest table of contents
# such a file needs (no module, no file). Nothing in it comes from Microsoft.
import struct,sys
code=open(sys.argv[1],'rb').read(); FIRST=0x80000000; CODE=0x1000; code+=bytes(-len(code)%4096); end=CODE+len(code)
img=bytearray(end); img[CODE:]=code
hdr=0x100; img[0x40:0x4c]=b'ECEC'+struct.pack('<II',FIRST+hdr,hdr)
img[hdr:hdr+84]=struct.pack('<17I2H3I',0,0,FIRST,FIRST+end,0,FIRST+end,FIRST+end+0x400000,FIRST+0x4000000,0,0,0,0,0,0,0,0,0,0x1c2,0,0,0,0)
rec=struct.pack('<III',FIRST,len(img),sum(img)&0xffffffff)+bytes(img)+struct.pack('<III',0,FIRST+CODE,0)
open(sys.argv[2],'wb').write(b'B000FF\n'+struct.pack('<II',FIRST,len(img))+rec); print(len(rec)+15,'bytes')
