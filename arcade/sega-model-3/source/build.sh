#!/bin/bash
# build.sh [OUTDIR] [-Dswitches] : Ubuntu 24.04 with gcc-powerpc-linux-gnu, gcc-m68k-linux-gnu, python3
set -e
cd "$(dirname "$0")"; O=${1:-../roms}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 letters.py > font.h
P=powerpc-linux-gnu-; F="-mcpu=603e -mbig -mno-altivec -msdata=none -fno-pic -ffp-contract=off -fno-stack-protector -mno-string -O2 -ffreestanding -fno-builtin -fno-math-errno -fno-tree-loop-distribute-patterns -fomit-frame-pointer -fno-strict-aliasing -w"
set -- -DTITLE='"MODEL 3 BENCHMARK"' "$@"
for f in game model3; do ${P}gcc $F "$@" -c $f.c -o $f.o; done; ${P}gcc $F -c start.S -o start.o; ${P}ld -T ppc.ld start.o model3.o game.o -o g.elf; ${P}size g.elf | tail -1; ${P}objcopy -O binary g.elf g.bin
M=m68k-linux-gnu-; ${M}gcc -m68000 -c start68.s -o s0.o; ${M}gcc -m68000 -O2 -ffreestanding -fno-pic -fomit-frame-pointer -fno-tree-loop-distribute-patterns -c sound.c -o s1.o; ${M}ld -T sound.ld s0.o s1.o -o s.elf; ${M}objcopy -O binary -j .text s.elf s.bin
${M}gcc -m68000 -c rom68.s -o r.o; ${M}objcopy -O binary -j .head r.o rom68.bin
python3 pack.py g.bin s.bin wave.bin "$O"; [ -n "$MAP" ] && cp g.elf "$MAP"; cd /; rm -r "$T"
