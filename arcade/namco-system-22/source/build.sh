#!/bin/bash
# build.sh [OUTDIR] [-Dswitches] : Ubuntu 24.04 with gcc, g++-m68k-linux-gnu, python3
set -e
cd "$(dirname "$0")"; O=${1:-../roms}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 letters.py > font.h; set -- -DTITLE='"SUPER SYSTEM 22 BENCHMARK"' "$@"
gcc -O2 -msse2 -mfpmath=sse -ffp-contract=off -fno-strict-aliasing -w -DHOST "$@" game.c stage.c -o maker -lm; ./maker
P=m68k-linux-gnu-; F="-m68020 -msoft-float -O2 -funroll-loops -fno-pic -fno-pie -ffreestanding -fno-builtin -fno-exceptions -fno-rtti -fno-threadsafe-statics -fno-strict-aliasing -fno-tree-loop-distribute-patterns -fomit-frame-pointer -fno-asynchronous-unwind-tables -w"
for f in game stage; do ${P}g++ $F "$@" -x c++ -c $f.c -o $f.o; done; ${P}gcc -m68020 -c start.S -o start.o; ${P}ld -T game.ld start.o stage.o game.o -o g.elf; ${P}size g.elf | tail -1
${P}objcopy -O binary -j .text -j .data g.elf game.bin
python3 pack.py game.bin "$O"; [ -n "$MAP" ] && cp g.elf "$MAP"; cd /; rm -r "$T"
