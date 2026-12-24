#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs gcc (x86), python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../PC-98 Benchmark.hdm}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD
T=$(mktemp -d); trap 'rm -rf $T' EXIT; cd $T; cp $C/*.py .; python3 gen.py 320 180 160 108 8 > data.c; sed -i "s,CONST u8 spr_data,u8 spr_data," data.c sprites.h; python3 -c "print(','.join(str(round(3993600/32/92.5/2**(n/12))) for n in range(52)))" > period.h; cp $C/com.ld .
F="-m16 -march=i386 -Os -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -fomit-frame-pointer -mno-sse -mno-mmx -fno-builtin -fcf-protection=none -Wall -I. -I$H -I$C"
gcc $F -DGAME -O2 "$@" -c $C/game.c -o game.o; for f in data.c $C/music.c $H/plat.c; do gcc $F -c $f -o $(basename $f .c).o; done; gcc $F -O2 -c $C/draw8.c -o draw.o; as --32 $H/start.s -o start.o
ld -m elf_i386 -T com.ld -nostdlib --no-warn-rwx-segments -o p.elf start.o game.o draw.o music.o plat.o data.o; objcopy -O binary p.elf p.bin; python3 -I $H/pack.py p.bin "$O" $H/boot.s; size p.elf; ls -l "$O"
