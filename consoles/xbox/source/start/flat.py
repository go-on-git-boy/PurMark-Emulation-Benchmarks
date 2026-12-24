"""flat.py PROGRAM BOOT OUTDIR : lays the start program out as it sits in memory from 80010000 on and writes the two files"""
import struct,sys
d=open(sys.argv[1],'rb').read(); pe=struct.unpack_from('<I',d,0x3c)[0]; n=struct.unpack_from('<H',d,pe+6)[0]; opt=struct.unpack_from('<H',d,pe+20)[0]; base=struct.unpack_from('<I',d,pe+24+28)[0]
img=bytearray(0x3F000); top=0
for i in range(n):
    s=pe+24+opt+i*40; vs,va,rs,rp=struct.unpack_from('<4I',d,s+8); a=base+va-0x80010000; print(d[s:s+8],hex(a),vs)
    assert a>=0 and a+vs<=0x3F000 and a+min(vs,rs)<=len(img); img[a:a+min(vs,rs)]=d[rp:rp+min(vs,rs)]; top=max(top,a+vs)
import re
e=int(re.search(r' _start_ +([0-9a-f]+)',open(sys.argv[1][:-3]+'map').read())[1],16)-0x80010000; img[0:5]=b'\xe9'+struct.pack('<i',e-5)
b=open(sys.argv[2],'rb').read(); n=struct.unpack_from('<H',b,2)[0]
for i in range(n):
    s=20+i*40
    if b[s:s+5]==b'.text': rs,rp=struct.unpack_from('<2I',b,s+16); t=b[rp:rp+rs]
assert len(t)==512,len(t)
open(sys.argv[3]+'/mcpx_1.0.bin','wb').write(t); f=bytes(img)+bytes(0x40000-len(img)-512)+t; open(sys.argv[3]+'/flash.bin','wb').write(f); print('memory used',top,len(f))
