#!/bin/bash
# build.sh OUT.gba [-DPART=n] : needs gcc-arm-none-eabi, python3, python3-pil, python3-numpy, ffmpeg, gcc
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); shift; mkdir -p build; P=arm-none-eabi-
[ -n "$CUT" ] || { CUT=$PWD/build/cut; [ -d "$CUT" ] || bash cut/cut.sh dreamcast "$CUT"; }
[ -n "$NOGEN" ] || python3 gen.py "$CUT"
F="-mcpu=arm7tdmi -mthumb-interwork -O2 -ffreestanding -fno-strict-aliasing -fomit-frame-pointer -fno-tree-loop-distribute-patterns -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused-variable"
${P}gcc $F -marm "$@" -c main.c -o build/main.o
${P}gcc -mcpu=arm7tdmi -c build/assets.s -o build/assets.o
${P}gcc -mcpu=arm7tdmi -c start.s -o build/start.o
${P}gcc -nostdlib -mcpu=arm7tdmi -mthumb-interwork -T gba.ld build/start.o build/main.o build/assets.o -lgcc -o build/game.elf
${P}size build/game.elf | tail -1; ${P}nm build/game.elf | grep -E " (_bss_end|_e[0-3]|_ov)$" | sort | cut -c5- | tr "\n" " "; echo; ${P}objcopy -O binary build/game.elf build/game.bin
python3 -I -c "
import sys
b=bytearray(open('build/game.bin','rb').read()); b[0xBD]=(-(sum(b[0xA0:0xBD])+0x19))&255; b+=bytes(-len(b)%0x10000); open(sys.argv[1],'wb').write(b); print(len(b),'bytes')" "$O"
