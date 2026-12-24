# pack.py IN OUT.jar : manifest, icon and classes in a fixed order with a fixed date; also writes OUT.jad
import sys,zipfile,zlib,struct,os
a,out=sys.argv[1:]; z=zipfile.ZipFile(a)
def png(): # a small own picture: hills under a sky with a sun
    n=32; d=b''
    for y in range(n):
        d+=b'\0'
        for x in range(n):
            h=20-((x*7)%19)//3+abs(x-14)//4; c=(255,210,70) if (x-23)**2+(y-8)**2<16 else (60+y*4,120+y*4,230) if y<h else (40,130-(y-h)*3,50); d+=bytes(c)
    ch=lambda t,b: struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+ch(b'IDAT',zlib.compress(d,9))+ch(b'IEND',b'')
head=['MIDlet-1: Java Phone Benchmark, /icon.png, Benchmark','MIDlet-Name: Java Phone Benchmark','MIDlet-Version: 1.0.0','MIDlet-Vendor: Emulator Benchmark ROMs','MicroEdition-Configuration: CLDC-1.0','MicroEdition-Profile: MIDP-2.0']
def add(z,n,b): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b,compresslevel=9)
with zipfile.ZipFile(out,'w') as o:
    add(o,'META-INF/MANIFEST.MF',('\r\n'.join(['Manifest-Version: 1.0']+head)+'\r\n\r\n').encode()); add(o,'icon.png',png())
    for n in sorted(z.namelist()):
        if n.endswith('.class'): add(o,n,z.read(n))
open(os.path.splitext(out)[0]+'.jad','w',newline='').write('\r\n'.join(head+['MIDlet-Jar-URL: '+os.path.basename(out).replace(' ','%20'),'MIDlet-Jar-Size: %d'%os.path.getsize(out)])+'\r\n')
