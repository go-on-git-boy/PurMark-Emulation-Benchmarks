#!/bin/bash
# build.sh OUTDIR [-DPART=n] : needs gcc-m68k-linux-gnu, sdcc, python3 with numpy and pillow. Makes the three files of the game in OUTDIR
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build "$O"; P=m68k-linux-gnu-
if [ -z "$KEEP" ]; then
sdasz80 -o build/zstart.rel zstart.s; sdcc -mz80 --opt-code-speed -c sound.c -o build/sound.rel; sdcc -mz80 --no-std-crt0 --code-loc 0x40 --data-loc 0x1C00 -o build/z80.ihx build/zstart.rel build/sound.rel; ${P}objcopy -I ihex -O binary build/z80.ihx build/z80.bin; [ "$(stat -c %s build/z80.bin)" -le 7168 ]
python3 gen.py build
fi
F="-m68000 -O2 -ffreestanding -fno-pic -fno-strict-aliasing -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused"
${P}gcc -m68000 -c lib.s -o build/lib.o; ${P}gcc -m68000 -c substart.s -o build/substart.o; ${P}gcc $F "$@" -c sub.c -o build/sub.o; ${P}ld -T sub.ld build/substart.o build/sub.o build/lib.o -o build/sub.elf 2>&1 | grep -v "RWX\|^$" || true; ${P}size build/sub.elf | tail -1; ${P}objcopy -O binary build/sub.elf build/sub.bin
${P}gcc -m68000 -Wa,--defsym,DEBUG=${DEBUG:-0} -c start.s -o build/start.o; ${P}gcc $F "$@" -c main.c -o build/main.o; ${P}ld -T main.ld build/start.o build/main.o build/lib.o -o build/game.elf 2>&1 | grep -v "RWX\|^$" || true; ${P}size build/game.elf | tail -1; ${P}objcopy -O binary build/game.elf build/game.bin
python3 -I - "$O" <<'P'
import sys
o=sys.argv[1]+"/Sega CD Benchmark"; b=bytearray(open("build/game.bin","rb").read()); assert len(b)<=1<<19,len(b); b+=bytes((1<<19)-len(b)); s=sum(b[i]<<8|b[i+1] for i in range(512,len(b),2))&65535; b[0x18E]=s>>8; b[0x18F]=s&255; open(o+".gen","wb").write(b)
# the disc: only so that emulators switch the CD unit on. 300 blocks of 2352 bytes with a line of text, nothing of the system's
t=b"SEGA CD BENCHMARK: THE GAME IS IN THE .GEN FILE, KEEP THE THREE FILES TOGETHER. ".ljust(2048,b" ")
bcd=lambda v:v//10<<4|v%10
d=b"".join(b"\0"+b"\xff"*10+b"\0"+bytes([bcd((i+150)//4500),bcd((i+150)//75%60),bcd((i+150)%75),1])+t+bytes(288) for i in range(300)); open(o+".bin","wb").write(d)
open(o+".cue","w",newline="").write('FILE "Sega CD Benchmark.bin" BINARY\r\n  TRACK 01 MODE1/2352\r\n    INDEX 01 00:00:00\r\n'); print("cartridge",len(b),"disc",len(d))
P
