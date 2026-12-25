#!/bin/bash
# build.sh OUT.sfc [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), gcc, python3 with Pillow and numpy
: "${LLVM_MOS:?the folder of llvm-mos}"
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); shift; mkdir -p build
[ -f dreamcast/libdc.so ] || (cd dreamcast; python3 port.py game > dc.c; gcc -O2 -shared -fPIC -w -o libdc.so dc.c -lm) # draws the pictures of the Dreamcast version on this computer
[ -n "$KEEP" ] || python3 gen.py
"$LLVM_MOS/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -nostartfiles -w -mcpu=mosw65816 -O3 -fnonreentrant "$@" -T snes.ld start.s main.c -o build/game.bin
python3 rom.py build/game.bin assets.bin "$O"
