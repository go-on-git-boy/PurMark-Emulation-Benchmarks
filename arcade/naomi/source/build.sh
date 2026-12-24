#!/bin/bash
# build.sh naomi|naomi2|atomiswave [OUTDIR] [-Dswitches] : needs gcc-sh4-linux-gnu, python3
set -e; K=$1; O=$(realpath -m "${2:-$(dirname "$0")/../roms}"); shift; shift || true; cd "$(dirname "$0")"; T=$(mktemp -d); N=${K^^}; [ $K = naomi2 ] && { N="NAOMI 2"; set -- -DELAN "$@"; }; mkdir -p "$O"; P=sh4-linux-gnu-
F="-ml -m4 -ffreestanding -nostdlib -static -fno-pic -no-pie -fno-builtin -w -Wl,--build-id=none -Wl,--no-warn-rwx-segments"
${P}gcc $F -O2 -ffast-math -ffp-contract=off -Wl,-T,l.ld -DSYSTEM="\"$N\"" "$@" benchmark.c -o $T/g.elf -lgcc; ${P}objcopy -O binary $T/g.elf $T/g.bin
echo 'ENTRY(_start) SECTIONS { . = 0xA0000000; .text : { *(.text.start) *(.text*) *(.rodata*) } /DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) *(.gnu*) } }' > $T/b.ld
${P}gcc $F -Os -D${K^^} -Wl,-T,$T/b.ld boot.S boot.c -o $T/b.elf -lgcc; ${P}objcopy -O binary $T/b.elf $T/b.bin
python3 pack.py $K $T/b.bin $T/g.bin "$O"; [ -n "$MAP" ] && cp $T/g.elf "$MAP"; rm -r $T; ls -l "$O"
