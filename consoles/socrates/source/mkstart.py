"""mkstart.py OUT/socrates.zip : our own start file. boot.s looks for the cartridge and starts it. The files of the speaking cartridge are empty: newer versions of MAME don't start without them"""
import sys,subprocess,tempfile,zipfile,os,shutil
H=os.path.dirname(os.path.abspath(__file__)); T=tempfile.mkdtemp(); shutil.copy(H+'/boot.s',T); r=lambda *c:subprocess.run(c,cwd=T,check=True); r('sdasz80','-o','boot.rel','boot.s'); r('sdcc','-mz80','--no-std-crt0','boot.rel','-o','boot.ihx'); b=bytearray(b'\xff'*0x40000)
for l in open(T+'/boot.ihx'):
    d=bytes.fromhex(l.strip()[1:])
    if d[3]==0: a=d[1]*256+d[2]; b[a:a+d[0]]=d[4:4+d[0]]
z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED)
for n,c in (('27-00817-000-000.u1',bytes(b)),('speech_eng_internal.bin',bytes(0x2000)),('speech_eng_vsm1.bin',bytes(0x4000)),('speech_eng_vsm2.bin',bytes(0x4000)),('speech_eng_vsm3.bin',bytes(0x4000))): i=zipfile.ZipInfo(n,(1980,1,1,0,0,0)); i.external_attr=0o644<<16; i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,c)
z.close(); shutil.rmtree(T)
