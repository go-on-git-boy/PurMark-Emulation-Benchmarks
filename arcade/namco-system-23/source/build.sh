#!/bin/bash
# build.sh [OUTDIR] [-Dswitches] : Ubuntu 24.04 with gcc, gcc-mipsel-linux-gnu, gcc-h8300-hms, python3
set -e
cd "$(dirname "$0")"; O=${1:-../roms}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 letters.py > font.h; set -- -DTITLE='"SYSTEM 23 BENCHMARK"' "$@"
gcc -O2 -msse2 -mfpmath=sse -ffp-contract=off -fno-strict-aliasing -w -DHOST "$@" game.c stage.c -o maker -lm; ./maker
P=mipsel-linux-gnu-; F="-EB -march=mips2 -mabi=32 -mfp32 -G0 -mno-abicalls -fno-pic -O2 -ffreestanding -fno-builtin -fno-math-errno -ffp-contract=off -fno-strict-aliasing -fno-tree-loop-distribute-patterns -fomit-frame-pointer -w"
for f in game stage; do ${P}gcc $F "$@" -c $f.c -o $f.o; done; ${P}gcc $F -c start.S -o start.o; ${P}ld -EB -T game.ld start.o stage.o game.o -o g.elf; ${P}size g.elf | tail -1
${P}objcopy -O binary -j .boot g.elf boot.bin; ${P}objcopy -O binary -j .text g.elf game.bin
H=h8300-hms-; ${H}as sub.s -o sub.o; ${H}ld -mh8300h -Ttext=0 -e start sub.o -o sub.x; ${H}objcopy -O binary -j .text sub.x sub.bin
python3 pack.py boot.bin game.bin sub.bin "$O"; [ -n "$MAP" ] && cp g.elf "$MAP"; cd /; rm -r "$T"
