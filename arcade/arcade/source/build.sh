#!/bin/bash
# build.sh OUTDIR [-DPART=n] : makes OUTDIR/pnickj.zip. Needs gcc-m68k-linux-gnu, sdcc, python3 with numpy and pillow
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build "$O"; P=m68k-linux-gnu-
[ -n "$KEEP" ] || python3 gen.py build
sdasz80 -o build/zstart.rel zstart.s; sdcc -mz80 --opt-code-speed -c sound.c -o build/sound.rel; sdcc -mz80 --no-std-crt0 --code-loc 0x40 --data-loc 0xD000 -o build/z80.ihx build/zstart.rel build/sound.rel; ${P}objcopy -I ihex -O binary build/z80.ihx build/z80.bin
F="-m68000 -O3 -ffreestanding -fno-pic -fno-strict-aliasing -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused"
${P}gcc -m68000 -c start.s -o build/start.o; ${P}gcc $F "$@" -c main.c -o build/main.o; ${P}ld -T arc.ld build/start.o build/main.o -o build/game.elf; ${P}objcopy -O binary build/game.elf build/game.bin
python3 romset.py build "$O/pnickj.zip"
