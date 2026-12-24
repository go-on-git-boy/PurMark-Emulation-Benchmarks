#!/bin/sh
# needs gcc with -m32, nasm, python3, i686-w64-mingw32-gcc
set -e
cd "$(dirname "$0")"; mkdir -p o
C="-O2 -march=pentium -mfpmath=387 -ffreestanding -fno-builtin -fno-tree-loop-distribute-patterns -fno-stack-protector -fno-asynchronous-unwind-tables -fomit-frame-pointer -w"
python3 letters.py > font.h
gcc -m32 -fno-pic -fcf-protection=none $C $X -c game.c -o o/game32.o
gcc -m32 -fno-pic -fcf-protection=none $C $X -c dos.c -o o/dos.o
HOME16=0; for i in 1 2; do nasm -f elf32 -DHOME16=$HOME16 dos0.asm -o o/dos0.o; ld -m elf_i386 -T dos.ld -o o/dos32.elf o/dos0.o o/dos.o o/game32.o; objcopy -O binary o/dos32.elf o/dos32.bin; nasm -f bin -l o/dos.lst dos.asm -o o/dos16.bin; HOME16=0x$(awk '/home:/{print $2; exit}' o/dos.lst); done
W="i686-w64-mingw32-gcc $C -mno-stack-arg-probe $X"
$W -c game.c -o o/gamew.o; $W -c win.c -o o/win.o
i686-w64-mingw32-gcc -nostdlib -s -Wl,-e,_start -Wl,--subsystem,windows:4.0 -Wl,--major-os-version,4 -Wl,--minor-os-version,0 -Wl,--disable-dynamicbase -Wl,--disable-nxcompat -Wl,--no-seh -Wl,--no-insert-timestamp -o o/win.exe o/gamew.o o/win.o -lopengl32 -lgdi32 -luser32 -lwinmm -lkernel32
python3 join.py o/dos16.bin o/win.exe o/PC3D.EXE
