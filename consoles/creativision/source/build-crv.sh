#!/bin/bash
# build-crv.sh OUT.rom [-DPART=n] [-DTIME] : needs llvm-mos (LLVM_MOS=its folder), python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
cp names_v.h names.h; python3 gen.py crv tables.c
"$LLVM_MOS/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -nostartfiles -w ${OPT:--Oz} -DCRV "$@" -T crv.ld start.s game.c tables.c -Wl,-Map=map.txt -o rom.bin
grep -E "__end|^ *[0-9a-f]+ +[0-9a-f]+ .* \.(zp|bss|text|low)$" map.txt; [ $(stat -c %s rom.bin) = 18432 ]
cp rom.bin "$O"; cd /; rm -r $B
