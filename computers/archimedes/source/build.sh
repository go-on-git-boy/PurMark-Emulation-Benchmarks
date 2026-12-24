#!/bin/bash
# build.sh [OUT] (.adf makes a disc and puts the plain program beside it) [-DPART=n] [-DTIMES] : needs gcc-arm-none-eabi, python3 with Pillow
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Archimedes Benchmark.adf}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD; G=arm-none-eabi
GEN="320 240 160 144 8"; T=$(mktemp -d); trap 'rm -rf $T' EXIT; cd $T; cp $C/*.py .; python3 gen.py $GEN > data.c; python3 -I $H/colours.py >> data.c
F="-march=armv4 -marm -mno-thumb-interwork -mfloat-abi=soft -mno-unaligned-access -ffixed-ip -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -fomit-frame-pointer -fno-builtin -fno-tree-loop-distribute-patterns -fno-jump-tables -fno-inline-functions-called-once -Wall -Wno-misleading-indentation -Wno-unused-variable -Wno-overflow -I. -I$H -I$C"
cc() { $G-gcc $F -S "$@" -o t.s; python3 -I $H/v2.py t.s u.s; $G-as -march=armv2 u.s -o $n.o; }
n=game; cc -DGAME -O2 "$@" $C/game.c; n=draw; cc -O2 $H/draw.c; n=music; cc -Os $C/music.c; n=plat; cc -O2 $H/plat.c; n=data; cc -Os data.c; $G-as -march=armv2 $H/start.s -o start.o
echo 'SECTIONS { . = 0x8000; .all : { *(.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); } _bss_start = .; .bss : { *(.bss*) *(COMMON) . = ALIGN(4); } _bss_end = .; /DISCARD/ : { *(.note*) *(.eh_frame*) *(.comment) *(.ARM*) } }' > p.ld
$G-ld -T p.ld -nostdlib --no-warn-rwx-segments -o p.elf start.o game.o draw.o music.o plat.o data.o; $G-objcopy -O binary p.elf a.bin; $G-size p.elf; [ -z "$MAP" ] || $G-nm p.elf > "$MAP"
if [ "${O%.adf}" = "$O" ]; then cp a.bin "$O"; else python3 -I $H/disc.py a.bin "$O"; cp a.bin "$(dirname "$O")/Benchmark,ff8"; fi
