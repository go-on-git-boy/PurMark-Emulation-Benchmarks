#!/bin/bash
# build.sh OUT.bin : needs gcc 4.9 and binutils for score-elf, python3. data.h and data.bin are made by make_hs.py
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); C="score-elf-gcc -mel -mscore7 -G0 -O2 -std=gnu99 -w -ffreestanding -fno-builtin -fomit-frame-pointer"
$C "$@" -c show.c -o $B/show.o; $C -c start.S -o $B/start.o
score-elf-ld -EL -T hs.ld -Map=$B/map $B/start.o $B/show.o -o $B/game.elf; [ -z "$MAP" ] || cp $B/map "$MAP"; score-elf-objcopy -O binary -R .bss $B/game.elf $B/HYPER.EXE; [ -z "$ELF" ] || cp $B/game.elf "$ELF"
score-elf-objdump -d $B/game.elf | python3 -I fix.py $B/HYPER.EXE; python3 -I disc.py $B/HYPER.EXE "$O"
