# pack.py IN OUT.jar : manifest, icon and classes in a fixed order with a fixed date; also writes OUT.jam, the phone's own description
import sys,zipfile,os
a,out=sys.argv[1:]; z=zipfile.ZipFile(a)
def add(z,n,b): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b,compresslevel=9)
with zipfile.ZipFile(out,'w') as o:
    add(o,'META-INF/MANIFEST.MF',b'Manifest-Version: 1.0\r\n\r\n')
    for n in sorted(z.namelist()):
        if n.endswith('.class'): add(o,n,z.read(n))
open(os.path.splitext(out)[0]+'.jam','w',newline='').write('\r\n'.join(['AppName = DoJa Benchmark','AppVer = 1.0','PackageURL = '+os.path.basename(out).replace(' ','%20'),'AppSize = %d'%os.path.getsize(out),'AppClass = Benchmark','DrawArea = 240x320','ProfileVer = DoJa-4.0','KvmVer = CLDC-1.1','LastModified = Thu, 01 Jan 2026 00:00:00'])+'\r\n')
