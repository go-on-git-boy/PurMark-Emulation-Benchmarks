#!/bin/bash
# build.sh OUT.gba [-DPART=n] [-DLEVEL=2] : needs gcc-arm-none-eabi, python3, python3-pil
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); shift; mkdir -p build; P=arm-none-eabi-
python3 gen.py
F="-mcpu=arm7tdmi -mthumb-interwork -O2 -ffreestanding -fno-strict-aliasing -fomit-frame-pointer -fno-tree-loop-distribute-patterns -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused-variable"
${P}gcc $F -mthumb "$@" -c main.c -o build/main.o
${P}gcc $F -marm -mlong-calls "$@" -c fast.c -o build/fast.o
${P}gcc -mcpu=arm7tdmi -c start.s -o build/start.o
${P}gcc -nostdlib -mcpu=arm7tdmi -mthumb-interwork -T gba.ld build/start.o build/main.o build/fast.o -lgcc -o build/game.elf
${P}size build/game.elf | tail -1; ${P}objcopy -O binary build/game.elf build/game.bin
python3 -I -c "
import sys
b=bytearray(open('build/game.bin','rb').read()); b[0xBD]=(-(sum(b[0xA0:0xBD])+0x19))&255; b+=bytes(-len(b)%0x10000); open(sys.argv[1],'wb').write(b); print(len(b),'bytes')" "$O"
