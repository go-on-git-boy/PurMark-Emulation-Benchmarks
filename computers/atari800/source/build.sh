#!/bin/bash
# build.sh OUT [-DVOL=n] : LLVM_MOS = llvm-mos folder
O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; L=${LLVM_MOS:-$HOME/dl/llvm-mos}; C="$L/bin/clang --config $L/bin/mos-common.cfg -w -fnonreentrant -DVOL=10"; T=$(mktemp -d)
set -e
$C ${SIMO:--Os} -fno-unroll-loops -fno-lto -mllvm -disable-lsr "$@" -c sim.c -o $T/sim.o
for f in game data; do $C -Oz -flto "$@" -c $f.c -o $T/$f.o; done
$C ${ASF:-} -c sys.s -o $T/sys.o
$C -nostartfiles -Oz -flto -T a8.ld $T/sys.o $T/game.o $T/sim.o $T/data.o -Wl,-Map=map.txt -o $O; rm -r $T
grep -E "__end|\.(zp|bss|text|rodata)$" map.txt | head
