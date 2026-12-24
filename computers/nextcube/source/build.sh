#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs gcc-m68k-linux-gnu, python3 with Pillow
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../NeXT Benchmark.img}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD; G=m68k-linux-gnu
GEN="512 360 128 216 8"; T=$(mktemp -d); trap 'rm -rf $T' EXIT; cd $T; cp $C/*.py .; python3 gen.py $GEN > data.c; python3 -I $H/colours.py >> data.c; python3 -c "print(','.join(str(round(92.5*2**(n/12)*65536/22050)) for n in range(52)))" > period.h
F="-m68030 -mtune=68040 -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -fomit-frame-pointer -fno-builtin -fno-peephole -fno-peephole2 -fno-tree-loop-distribute-patterns -Wall -Wno-misleading-indentation -Wno-unused-variable -Wno-overflow -I. -I$H -I$C"
$G-gcc $F -DGAME -O2 "$@" -c $C/game.c -o game.o; $G-gcc $F -O2 -c $H/draw.c -o draw.o; $G-gcc $F -O2 -c $H/plat.c -o plat.o; $G-gcc $F -Os -c $C/music.c -o music.o; $G-gcc $F -Os -c data.c -o data.o; $G-as -m68040 --register-prefix-optional $H/start.s -o start.o
echo 'SECTIONS { . = 0x04380000; .all : { *(.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); } _bss_start = .; .bss : { *(.bss*) *(COMMON) . = ALIGN(4); } _bss_end = .; .stack : { *(.stack) } /DISCARD/ : { *(.note*) *(.eh_frame*) *(.comment) } }' > p.ld
$G-ld -T p.ld -nostdlib --no-warn-rwx-segments -o p.elf start.o game.o draw.o music.o plat.o data.o; $G-objcopy -O binary p.elf p.bin; $G-size p.elf; [ -z "$MAP" ] || $G-nm p.elf > "$MAP"; python3 -I $H/pack.py p.bin "$O"
