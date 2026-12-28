#!/bin/bash
# build.sh OUTDIR [-DPART=n] : needs gcc-m68k-linux-gnu, python3 with numpy and pillow, ffmpeg and gcc. Makes the three files of the game in OUTDIR
# FAST=1: takes the pictures as they lie here (assets.bin) and draws nothing. That gives the published files to the byte; drawing anew can differ in single points on another processor
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build "$O"; P=m68k-linux-gnu-
if [ -z "$FAST" ]; then [ -x render/cut ] || (cd render && gcc -O3 -march=native -ffast-math -w -fno-strict-aliasing cut.c -o cut -lm); python3 gen.py; fi
[ strings.s -nt strings.py -a strings.s -nt load.h ] || python3 strings.py
W="-Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused -Wno-overflow -Wno-array-bounds"
B="-m68000 -ffreestanding -fno-pic -fno-strict-aliasing -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv"
# the CD unit's program
python3 gensub.py build/gensub.h
${P}gcc -m68000 -c substart.s -o build/substart.o; ${P}gcc -m68000 -c lib.s -o build/lib.o; ${P}gcc $B -O2 $W "$@" -c sub.c -o build/sub.o; (cd build && ${P}ld -T ../sub.ld substart.o sub.o lib.o -o sub.elf 2>&1 | grep -v "RWX\|^$" || true); ${P}objcopy -O binary build/sub.elf build/sub.bin
# the cartridge
F="$B -O3 -fno-tree-pre $W"
T=build/c; mkdir -p $T; ${P}gcc -m68000 -c start.s -o $T/start.o; ${P}gcc -m68000 -c strings.s -o build/strings.o; ${P}gcc $F "$@" -c main.c -o $T/main.o; sed "s#build/start.o#$T/start.o#" md.ld > $T/md.ld
${P}ld -T $T/md.ld $T/start.o $T/main.o build/strings.o -o $T/game.elf 2>&1 | grep -v "GNU-stack\|deprecated" || true; ${P}size $T/game.elf | tail -1; ${P}objcopy -O binary $T/game.elf $T/game.bin
python3 -I -c "
import sys
N=8<<19; b=bytearray(open('$T/game.bin','rb').read()); assert len(b)<=N,len(b); print(len(b),'of',N); b+=bytes(N-len(b)); s=sum(b[i]<<8|b[i+1] for i in range(512,N,2))&65535; b[0x18E]=s>>8; b[0x18F]=s&255; open(sys.argv[1],'wb').write(b)" "$O/Sega CD Benchmark.gen"
python3 disc.py "$O/Sega CD Benchmark"
