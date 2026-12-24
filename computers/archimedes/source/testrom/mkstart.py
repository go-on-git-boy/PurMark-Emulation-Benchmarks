# mkstart.py FOLDER : our own test start files for MAME's Acorn Archimedes 310
import sys,os,subprocess as s,tempfile
H=os.path.dirname(os.path.abspath(__file__)); d=sys.argv[1]+"/aa310"; os.makedirs(d,exist_ok=True); t=tempfile.mkdtemp(); g="arm-none-eabi-"
s.check_call(f"{g}gcc -march=armv4 -marm -mno-thumb-interwork -ffixed-ip -ffreestanding -fno-builtin -O2 -fno-tree-loop-distribute-patterns -S -o {t}/a.s {H}/rom.c && python3 -I {H}/../v2.py {t}/a.s {t}/b.s && {g}as -march=armv2 -o {t}/b.o {t}/b.s && {g}as -march=armv2 -o {t}/c.o {H}/start.s && {g}ld -Ttext 0x3800000 -e 0 -o {t}/a.elf {t}/c.o {t}/b.o && {g}objcopy -O binary {t}/a.elf {t}/a.bin",shell=True)
b=open(t+"/a.bin","rb").read(); print(len(b),"bytes"); b=b.ljust(0x80000,b"\0")
for i,n in enumerate(("0277,022-02.rom","0277,023-02.rom","0277,024-02.rom","0277,025-02.rom")): open(d+"/"+n,"wb").write(b[i::4])
open(d+"/cmos_arthur.bin","wb").write(bytes(256))
open(d+"/acorn_0280,022-01_philips_8051ah-2.bin","wb").write(b"\x80\xfe".ljust(4096,b"\0"))
