#!/bin/bash
# build.sh OUT.app [-DPART=n] : needs gcc-mipsel-linux-gnu, python3 with numpy and Pillow
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build; [ -n "$KEEP" ] || python3 gen.py build; X=mipsel-linux-gnu-
F="-EL -march=mips32 -mabi=32 -msoft-float -mno-abicalls -fno-pic -G0"
${X}gcc $F -O3 -std=gnu99 -ffreestanding -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -fno-strict-aliasing -Ibuild -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused -Wno-maybe-uninitialized "$@" -c main.c -o build/main.o; ${X}gcc $F -c start.S -o build/start.o
${X}ld -EL -T main.ld build/start.o build/main.o -o build/game.elf; python3 pack.py build/game.elf "$O"
