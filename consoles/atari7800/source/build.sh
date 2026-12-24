#!/bin/bash
# build.sh OUT.a78 [-DPART=n] [-DTIME] : needs llvm-mos (LLVM_MOS=its folder), python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
python3 gen.py tables.c
"$LLVM_MOS/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -nostartfiles -w -O2 -fno-unroll-loops -Wl,-mllvm,-disable-lsr "$@" -T a78.ld fast.s game.c tables.c -Wl,-Map=map.txt -o rom.bin
grep -E "__end|^ *[0-9a-f]+ +[0-9a-f]+ .* \.(zp|bss|text)$" map.txt
python3 - "$O" <<'P'
import sys
r=open('rom.bin','rb').read(); assert len(r)==49152
h=bytearray(128); h[0]=1; h[1:10]=b'ATARI7800'; h[17:37]=b'Atari 7800 Benchmark'; h[49:53]=(49152).to_bytes(4,'big'); h[55]=1; h[56]=1; h[100:128]=b'ACTUAL CART DATA STARTS HERE'
open(sys.argv[1],'wb').write(h+r)
P
cd /; rm -r $B
