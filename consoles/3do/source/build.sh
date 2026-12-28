#!/bin/bash
# build.sh OUT.iso [-DPART=n -DPACE0=n ..] : needs python3 with numpy and Pillow, and a GNU C compiler that still knows the ARM6: tools.sh fetches one (6.3.1) into the folder tools, or TOOLS= says where it is
set -e; O=$(realpath -m "$1"); shift; S=$(cd "$(dirname "$0")" && pwd); T=${TOOLS:-$S/tools}; [ -x "$T/usr/bin/arm-none-eabi-gcc" ] || bash "$S/tools.sh" "$T"; X=$T/usr/bin/arm-none-eabi-
B=$(mktemp -d); trap 'rm -rf "$B"' EXIT; cp "$S"/*.* "$B"/; cd "$B"
python3 gen.py > models.log 2>&1 || { tail -20 models.log; exit 1; }
export LD_LIBRARY_PATH=$T/usr/lib
F="-mbig-endian -mcpu=arm6 -marm -mno-thumb-interwork -mfloat-abi=soft"
${X}gcc $F -O3 -std=gnu99 -ffreestanding -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -fno-strict-aliasing -w "$@" -c main.c -o main.o
for a in start fast data; do ${X}as -EB -mcpu=arm6 $a.s -o $a.o; done
${X}ld -EB -T main.ld start.o main.o fast.o data.o -o game.elf; ${X}objcopy -O binary -j .all game.elf game.bin
if ${X}objdump -d main.o start.o fast.o | grep -wE "ldrh|strh|ldrsb|ldrsh|umull|smull|bx|clz"; then echo "instructions the ARM60 does not have"; exit 1; fi
python3 -I disc.py game.bin music.bin "$O"
[ -z "$ELF" ] || cp game.elf "$ELF"
