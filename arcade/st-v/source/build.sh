#!/bin/bash
# build.sh [OUTDIR] [-Dswitches] : the ST-V version of the Saturn benchmark. SATURN=folder of its source (default ../saturn-source, the Saturn benchmark version 1). Needs gcc-sh-elf, gcc-m68k-linux-gnu, python3 with numpy
set -e; O=$(realpath -m "${1:-$(dirname "$0")/..}"); cd "$(dirname "$0")"; S=${SATURN:-../saturn-source}; shift || true; T=$(mktemp -d); Q=sh-elf-; mkdir -p "$O"
bash "$S/build.sh" $T/g -DSTV -falign-functions=32 "$@" | grep -i error || true
echo 'SECTIONS { . = 0; .text : { *(.head) *(.text*) *(.rodata*) } .bss 0x06001000 (NOLOAD) : { *(.bss*) *(COMMON) } /DISCARD/ : { *(.comment) *(.eh_frame*) } }' > $T/l.ld
${Q}gcc -m2 -mb -Os -ffreestanding -fomit-frame-pointer -fno-tree-loop-distribute-patterns -Wall -c boot.c -o $T/c.o; ${Q}as -big boot.s -o $T/s.o; ${Q}ld -T $T/l.ld $T/s.o $T/c.o $(${Q}gcc -m2 -mb -print-libgcc-file-name) -o $T/e.elf 2>/dev/null; ${Q}objcopy -O binary -j .text $T/e.elf $T/b.bin
python3 pack.py $T/b.bin $T/g/.game.raw "$O"; rm -r $T; ls -l "$O"/*.zip
