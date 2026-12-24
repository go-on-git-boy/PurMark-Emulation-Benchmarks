#!/bin/bash
# build.sh [OUTDIR] [-Dswitches] : Ubuntu 24.04 with gcc, gcc-m68k-linux-gnu, python3, and a compiler for the i960 (compiler.sh makes one; I960 says where it is)
set -e
cd "$(dirname "$0")"; O=${1:-../roms}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); I=${I960:-$HOME/i960}; T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 letters.py > font.h; set -- -DTITLE='"MODEL 2 BENCHMARK"' "$@"
gcc -O2 -msse2 -mfpmath=sse -ffp-contract=off -fno-strict-aliasing -w -DHOST "$@" game.c stage.c -o maker -lm; ./maker
F="-std=gnu99 -mkb -O2 -funroll-loops -finline-functions -ffreestanding -fno-builtin -fno-math-errno -fno-strict-aliasing -fsingle-precision-constant -w"; P=$I/bin/i960-elf-
for f in game stage; do $I/gcc/xgcc -B$I/gcc/ $F "$@" -S $f.c -o $f.s; ${P}as -AKB $f.s -o $f.o; done; $I/gcc/xgcc -B$I/gcc/ -E -x assembler-with-cpp start.S -o start.s; ${P}as -AKB start.s -o start.o; ${P}ld -T game.ld start.o stage.o game.o -o g.elf; ${P}size g.elf | tail -1; ${P}objcopy -O binary -j .text -j .data g.elf game.bin
M=m68k-linux-gnu-; ${M}gcc -m68000 -c start68.s -o s0.o; ${M}gcc -m68000 -O2 -ffreestanding -fno-pic -fomit-frame-pointer -fno-tree-loop-distribute-patterns -c sound.c -o s1.o; ${M}ld --no-warn-rwx-segments -T sound.ld s0.o s1.o -o s.elf; ${M}objcopy -O binary -j .text s.elf s.bin; ${M}gcc -m68000 -c rom68.s -o r.o; ${M}objcopy -O binary -j .head r.o rom68.bin
python3 pack.py game.bin s.bin wave.bin rom68.bin "$O"; [ -n "$MAP" ] && cp g.elf "$MAP"; cd /; rm -r "$T"
