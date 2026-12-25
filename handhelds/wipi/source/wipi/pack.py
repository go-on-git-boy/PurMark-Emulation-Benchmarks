# pack.py game.elf OUT.zip : the program (binary.mod) in a .jar, and app_info, the system's page about it, in a zip
import sys,zipfile,io
def add(z,n,b): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
j=io.BytesIO()
with zipfile.ZipFile(j,'w') as z: add(z,'META-INF/MANIFEST.MF',b'Manifest-Version: 1.0\r\n\r\n'); add(z,'binary.mod',open(sys.argv[1],'rb').read())
with zipfile.ZipFile(sys.argv[2],'w') as z: add(z,'app_info',b'AID:09000001\nPID:PD900001\nMClass:Clet\nName:WIPI Benchmark\n'); add(z,'09000001.jar',j.getvalue())
