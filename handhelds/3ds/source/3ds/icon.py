# icon.py OUT.png : the icon, 48 by 48 points: four bars, one for each scene
import sys,zlib,struct
W=48; bg=(24,34,60); c=[(250,190,60),(90,160,250),(90,210,120),(240,90,90)]; px=[[bg]*W for _ in range(W)]
for k,h in enumerate((33,24,29,16)):
    for y in range(40-h,40):
        for x in range(6+k*9,13+k*9): px[y][x]=c[k]
for x in range(4,44): px[41][x]=(240,240,240)
raw=b"".join(b"\0"+b"".join(bytes(p) for p in r) for r in px); ch=lambda t,d: struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d))
open(sys.argv[1],"wb").write(b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",W,W,8,2,0,0,0))+ch(b"IDAT",zlib.compress(raw))+ch(b"IEND",b""))
