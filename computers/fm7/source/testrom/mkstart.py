# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing. Needs lwasm
import sys,os,subprocess
h=os.path.dirname(os.path.abspath(__file__)); o=sys.argv[1]+"/fm7"; os.makedirs(o,exist_ok=True)
def asm(f): subprocess.run(["lwasm","-f","raw","-o","/tmp/s.bin",f"{h}/{f}.s"],check=True); return open("/tmp/s.bin","rb").read()
b=asm("start").ljust(512,b"\xff")
for n,d in (("boot_bas.rom",b),("boot_dos_a.rom",b),("subsys_c.rom",asm("sub")),("fbasic300.rom",bytes(0x7c00)),("kanji.rom",bytes(0x20000)),("mb7053.ic139",bytes(512)),("mb88401.ic125",bytes(4096))): open(f"{o}/{n}","wb").write(d)
