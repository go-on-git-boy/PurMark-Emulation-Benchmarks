#!/bin/bash
# build.sh OUT.gtr [-DPART=n] [-DTIME] : needs llvm-mos (LLVM_MOS=its folder), python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
python3 gen.py tables.c names.h
"$LLVM_MOS/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -mcpu=mosw65c02 -nostartfiles -w -O2 -fno-unroll-loops -Wl,-mllvm,-disable-lsr "$@" -T gt.ld fast.s game.c tables.c -Wl,-Map=map.txt,--no-check-sections -o rom.bin
grep -E "__end|^ *[0-9a-f]+ +[0-9a-f]+ .* \.(zp|bss|text|acp)$" map.txt; [ $(stat -c %s rom.bin) = 32768 ]
cp rom.bin "$O"; cd /; rm -r $B
