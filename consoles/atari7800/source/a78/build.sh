#!/bin/bash
# build.sh OUT.a78 : t6.py draws, make78.py packs (needs python3 with numpy), llvm-mos builds the program
set -e; cd "$(dirname "$0")"; [ -n "$SKIP" ] || python3 make78.py
C="$LLVM_MOS/bin/clang --config $LLVM_MOS/bin/mos-common.cfg -nostartfiles -w -Oz -fno-unroll-loops $D"
(cat tables.s engine.s) > all.s; $C -T a78.ld all.s main.c -Wl,-Map=/tmp/map.txt -o prog.bin; ls -l prog.bin | cut -d' ' -f5
python3 - "$1" <<'P'
import sys
d=open('data.bin','rb').read(); p=open('prog.bin','rb').read(); assert len(d)==124*4096 and len(p)==16384; r=d+p
h=bytearray(128); h[0]=1; h[1:10]=b'ATARI7800'; h[17:49]=b'PurMark Atari 7800'.ljust(32,b'\0'); h[49:53]=len(r).to_bytes(4,'big'); h[53]=16; h[54]=0x40; h[55]=1; h[56]=1; h[100:128]=b'ACTUAL CART DATA STARTS HERE'
open(sys.argv[1],'wb').write(h+r)
P
