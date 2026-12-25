#!/bin/bash
# build.sh [OUTDIR] [-DPART=n] : needs gcc-mipsel-linux-gnu, python3 with numpy
set -e
cd "$(dirname "$0")"; O=${1:-..}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp -r ./* "$T"/; cd "$T"; P=mipsel-linux-gnu-
python3 gen.py > data.h 2> models.log || { tail -3 models.log; echo gen.py: error; exit 1; }
${P}gcc -c -march=r3000 -mabi=32 -mfp32 -msoft-float -G0 -mno-abicalls -fno-pic -mno-shared -O2 -fno-strict-aliasing -ffreestanding -fno-builtin -fno-tree-loop-distribute-patterns -fomit-frame-pointer -Wall -Wno-parentheses -Wno-unused-function -Wno-misleading-indentation "$@" game.c -o game.o
${P}gcc -c -march=r3000 -mabi=32 -msoft-float -G0 -mno-abicalls -fno-pic start.s -o start.o
${P}ld -T link.ld start.o game.o -o game.elf; ${P}size game.elf | tail -1; ${P}objcopy -O binary game.elf game.raw
python3 disc.py game.raw "$O" "PlayStation Benchmark" music.wav; ls -l "$O"/*.exe "$O"/*.bin; [ -n "$MAP" ] && cp game.elf "$MAP"; cd /; rm -r "$T"
