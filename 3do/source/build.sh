#!/bin/bash
# build.sh OUT.iso [-DPART=n] : needs python3 with numpy and pillow, and a GNU C compiler that still knows the ARM6: tools.sh fetches one (6.3.1) into the folder tools, or TOOLS= says where it is
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build; T=${TOOLS:-$PWD/tools}; [ -x "$T/usr/bin/arm-none-eabi-gcc" ] || bash tools.sh "$T"; X=$T/usr/bin/arm-none-eabi-; export LD_LIBRARY_PATH=$T/usr/lib
[ -n "$KEEP" ] || env -u LD_LIBRARY_PATH python3 gen.py build
F="-mbig-endian -mcpu=arm6 -marm -mno-thumb-interwork -mfloat-abi=soft"
${X}gcc $F -O3 -std=gnu99 -ffreestanding -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -fno-strict-aliasing -Ibuild -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused -Wno-maybe-uninitialized "$@" -c main.c -o build/main.o; ${X}as -EB -mcpu=arm6 start.s -o build/start.o
${X}ld -EB -T main.ld build/start.o build/main.o -o build/game.elf; ${X}objcopy -O binary -j .all build/game.elf build/game.bin; ${X}objdump -d build/game.elf | grep -wE "ldrh|strh|ldrsb|ldrsh|umull|smull|bx|clz" && exit 1
python3 -I disc.py build/game.bin build/data.bin 0x150000 "$O"
