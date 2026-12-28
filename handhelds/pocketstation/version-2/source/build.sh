#!/bin/bash
# build.sh OUT.mcr [CHECK] [ONLY] : the game on a memory card; the start program for emulators comes beside it as OUT's folder/pocketstation.bin. Needs python3 and gcc-arm-none-eabi
set -e; O=$(realpath -m "$1"); S=$(cd "$(dirname "$0")"; pwd); shift; T=$(mktemp -d); trap 'rm -rf $T' EXIT; A="-mcpu=arm7tdmi -nostdlib"
P=$S; [ -f "$P/ps.py" ] || P=$S/..; cd "$P"; python3 ps.py $T/logic.c "$@"; PYTHONPATH="$P" python3 "$S/card.py" icons $T; cd $T
arm-none-eabi-gcc $A -mthumb -mthumb-interwork -O2 -ffreestanding -fno-jump-tables -fno-tree-loop-distribute-patterns -fno-common -Wall -Wno-unused -I$T -c "$S/main.c" -o main.o
arm-none-eabi-gcc $A -I$T -c "$S/start.S" -o start.o; arm-none-eabi-gcc $A -T "$S/ps.ld" start.o main.o -o game.elf; arm-none-eabi-size game.elf
arm-none-eabi-objcopy -O binary -j .text game.elf game.bin; arm-none-eabi-gcc $A -Wl,-Ttext=0x04000000 -Wl,-e0 "$S/rom.S" -o rom.elf; arm-none-eabi-objcopy -O binary rom.elf rom.bin
PYTHONPATH="$P" python3 "$S/card.py" card game.bin rom.bin "$O"; [ -z "$KEEP" ] || cp game.elf "$KEEP"
