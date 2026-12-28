#!/bin/bash
# build_neocd.sh OUT.cue [-DPART=n|-DCOUNT] : needs gcc-m68k-linux-gnu, sdcc and python3. Runs in the folder that make.py wrote; makes OUT.cue and OUT.iso
set -e; O=$1; shift; T=$(mktemp -d); P=m68k-linux-gnu-
F="-m68000 -O3 -ffreestanding -fno-builtin -fno-pic -no-pie -fno-stack-protector -fno-strict-aliasing -fomit-frame-pointer -fno-asynchronous-unwind-tables -fno-tree-loop-distribute-patterns -fwrapv -w"
${P}gcc $F $DEF "$@" -I. -c console_neocd.c -o $T/game.o; ${P}as -m68000 start_neocd.s -o $T/start.o
${P}ld -T link_neocd.ld $T/start.o $T/game.o -o $T/game.elf; ${P}objcopy -O binary -j .text $T/game.elf $T/game.bin
cat snd_neocd.s pieces.s > $T/snd.s; sdasz80 -g -o $T/snd.rel $T/snd.s; sdldz80 -n -i $T/snd.ihx $T/snd.rel >/dev/null; sdobjcopy -I ihex -O binary $T/snd.ihx $T/snd.bin
python3 -I build_neocd.py $T/game.bin $T/snd.bin "$O"; rm -r $T
