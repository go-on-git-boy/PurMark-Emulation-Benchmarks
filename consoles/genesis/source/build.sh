#!/bin/bash
# build.sh OUT.md [-DPART=n] : needs gcc-m68k-linux-gnu, sdcc, python3 with numpy and PIL, and gcc for the drawing program
# FAST=1: takes the pictures and the music as they lie here (assets.bin, music.bin) and draws nothing. That gives the published file to the byte; drawing anew can differ in single points on another processor
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build; P=m68k-linux-gnu-
if [ -z "$FAST" ]; then [ -x render/cut ] || (cd render && gcc -O3 -march=native -ffast-math -w -fno-strict-aliasing cut.c -o cut -lm); python3 gen.py; python3 driver.py; python3 music.py ${MUSIC:-music.wav} ${GAIN:-}; fi
[ build/z80.bin -nt sound.s ] || { sdasz80 -o build/sound.rel sound.s; sdldz80 -i build/z80.ihx build/sound.rel >/dev/null; ${P}objcopy -I ihex -O binary build/z80.ihx build/z80.bin; }; [ "$(stat -c %s build/z80.bin)" -le 7400 ]
[ strings.s -nt strings.py -a strings.s -nt load.h ] || python3 strings.py
F="-m68000 -O3 -fno-tree-pre -ffreestanding -fno-pic -fno-strict-aliasing -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused -Wno-overflow -Wno-array-bounds"
T=${TD:-build/$$}; mkdir -p $T; ${P}gcc -m68000 -c start.s -o $T/start.o; [ build/strings.o -nt strings.s ] || ${P}gcc -m68000 -c strings.s -o build/strings.o; ${P}gcc $F "$@" -c main.c -o $T/main.o; sed "s#build/start.o#$T/start.o#" md.ld > $T/md.ld
${P}ld -T $T/md.ld $T/start.o $T/main.o build/strings.o -o $T/game.elf; ${P}size $T/game.elf | tail -1; ${P}objcopy -O binary $T/game.elf $T/game.bin
python3 -I -c "
import sys
N=8<<19; b=bytearray(open('$T/game.bin','rb').read()); assert len(b)<=N,len(b); b+=bytes(N-len(b)); s=sum(b[i]<<8|b[i+1] for i in range(512,N,2))&65535; b[0x18E]=s>>8; b[0x18F]=s&255; open(sys.argv[1],'wb').write(b); print(N,'bytes')" "$O"; [ -n "$KEEP" ] || rm -rf $T
