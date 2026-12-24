# pack.py FROM TO : puts start program and game into gp32.zip, always with the same date
import sys,zipfile
a,b=sys.argv[1:]; g=open(a+'/boot.bin','rb').read()+open(a+'/game.bin','rb').read(); assert len(g)<0x7ff00,len(g)
def add(z,n,d): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,d,compresslevel=9)
with zipfile.ZipFile(b+'/gp32.zip','w') as z:
    add(z,'gp32157e.bin',g+b'\xff'*(0x80000-len(g))); add(z,'x2c32.jed',(b'Not the maker\'s file. The benchmark does not need it. '*300)[:0x3bbb])
