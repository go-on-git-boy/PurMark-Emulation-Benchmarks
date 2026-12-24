# pack.py OUT.nds ARM9.bin ARM7.bin NAME : puts both programs, the icon and the name into one file for the DSi, as the console reads it.
# The place of the maker's picture (0C0-15B) stays empty but for two bytes, chosen so that its check sum is CF56: emulators ask for that number.
import sys,struct
def crc(b,c=0xffff):
    for x in b:
        c^=x
        for _ in range(8): c=c>>1^(0xA001 if c&1 else 0)
    return c
out,a9,a7,name=sys.argv[1:5]; a9=open(a9,"rb").read(); a7=open(a7,"rb").read()
pad=lambda b,n: b+bytes(-len(b)%n)
a9=pad(a9,4); a7=pad(a7,4); o9=0x1000; o7=(o9+len(a9)+511)&~511; ob=(o7+len(a7)+511)&~511
# the icon: 32 by 32 points in 16 colours, four bars, one for each scene
pal=[(255,0,255),(24,34,60),(240,240,240),(250,190,60),(90,160,250),(90,210,120),(240,90,90)]+[(0,0,0)]*9
px=[[1]*32 for _ in range(32)]
for k,h in enumerate((22,16,19,10)):
    for y in range(27-h,27):
        for x in range(4+k*6+k//2,9+k*6+k//2): px[y][x]=3+k
for x in range(3,29): px[27][x]=2
ic=b"".join(bytes(px[ty*8+y][tx*8+x]|px[ty*8+y][tx*8+x+1]<<4 for y in range(8) for x in range(0,8,2)) for ty in range(4) for tx in range(4))
ban=ic+b"".join(struct.pack("<H",r>>3|(g>>3)<<5|(b>>3)<<10) for r,g,b in pal)+(name+"\nPlays by itself\nFree, not for sale").encode("utf-16le").ljust(256,b"\0")*6
ban=struct.pack("<HH",1,crc(ban))+bytes(28)+ban; end=ob+len(ban); size=17
while (1<<size)<end: size+=1
h=bytearray(0x200); h[0:12]=b"BENCHMARK\0\0\0"; h[12:16]=b"####"; h[16:18]=b"00"; h[0x12]=3; h[0x14]=size-17
struct.pack_into("<8I",h,0x20,o9,0x2000000,0x2000000,len(a9),o7,0x3800000,0x3800000,len(a7))
struct.pack_into("<II",h,0x60,0x00586000,0x001808F8); struct.pack_into("<I",h,0x68,ob); struct.pack_into("<H",h,0x6E,0x051E); struct.pack_into("<II",h,0x80,end,0x1000)
base=crc(h[0xC0:0x15A])
for v in range(65536):
    if crc(struct.pack("<H",v),base)==0xCF56: break
struct.pack_into("<HH",h,0x15A,v,0xCF56); struct.pack_into("<H",h,0x15E,crc(h[:0x15E]))
d=bytearray(end); d[:0x200]=h; d[0x1AF]=3; struct.pack_into("<I",d,0x1B0,0xffffffff); d[0x1BF]=1; struct.pack_into("<I",d,0x210,end); d[o9:o9+len(a9)]=a9; d[o7:o7+len(a7)]=a7; d[ob:]=ban; open(out,"wb").write(pad(bytes(d),512))
