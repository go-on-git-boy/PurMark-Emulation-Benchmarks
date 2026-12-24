#!/bin/bash
# build.sh [OUTDIR] [-DPART=n] : needs gcc-sh-elf, gcc-m68k-linux-gnu, python3 with numpy
set -e
cd "$(dirname "$0")"; O=${1:-..}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"; P=m68k-linux-gnu-; Q=sh-elf-
python3 gen.py > data.h
${P}gcc -m68000 -c start68.s -o s0.o; ${P}gcc -m68000 -O2 -ffreestanding -fno-pic -fomit-frame-pointer -fno-tree-loop-distribute-patterns -c sound.c -o s1.o; ${P}ld -T sound.ld s0.o s1.o -o s.elf; ${P}objcopy -O binary -j .text s.elf s.bin
python3 - >> data.h <<'X'
import struct
for n,f in (("snd68","s.bin"),("wave","wave.bin")):
    b=open(f,"rb").read(); b+=bytes(-len(b)%4); print(f"static const u16 {n}[]={{"+",".join(map(str,struct.unpack(f">{len(b)//2}H",b)))+"};")
X
${Q}gcc -m2 -mb -O2 -std=gnu99 -ffreestanding -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -fno-strict-aliasing -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused-function "$@" -c game.c -o game.o; ${Q}gcc -m2 -mb "$@" -x assembler-with-cpp -c start.s -o start.o
${Q}ld -T game.ld start.o game.o $(${Q}gcc -m2 -mb -print-libgcc-file-name) -o game.elf; ${Q}size game.elf | tail -1; ${Q}objcopy -O binary game.elf game.raw
python3 disc.py game.raw "$O" "Saturn Benchmark"; [ -n "$MAP" ] && cp game.elf "$MAP"; cp game.raw "$O"/.game.raw; ls -l "$O"/*.bin; cd /; rm -r "$T"
