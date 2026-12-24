#!/bin/bash
# build.sh OUT.a78 [-DPART=n] [-DTIME] : needs cc65, python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
python3 gen.py tables.s
cc65 -t none --cpu 6502 -Oirs --static-locals "$@" game.c -o game.s 2>&1 | grep -v Warning: || true; for f in fast game tables; do ca65 -t none --cpu 6502 $f.s -o $f.o 2>&1 | grep -v Warning: || true; done
ld65 ${MAPF:+-Ln $MAPF} -C a78.cfg -m map.txt fast.o game.o tables.o none.lib -o rom.bin; grep -A9 "^Segment list" map.txt
python3 - "$O" <<'P'
import sys
r=open('rom.bin','rb').read(); assert len(r)==49152
h=bytearray(128); h[0]=1; h[1:10]=b'ATARI7800'; h[17:37]=b'Atari 7800 Benchmark'; h[49:53]=(49152).to_bytes(4,'big'); h[55]=1; h[56]=1; h[100:128]=b'ACTUAL CART DATA STARTS HERE'
open(sys.argv[1],'wb').write(h+r)
P
cd /; rm -r $B
