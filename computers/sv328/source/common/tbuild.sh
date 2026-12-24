#!/bin/bash
# tbuild.sh : called by build.sh of a computer with CODE, RAM, FLAGS, CLK, SMALL (1: no picture of the land in the program), START (first address), PACK
set -e; B=$(mktemp -d); C=common; [ -d common ] || C=../common; cp $C/* ./* $B/ 2>/dev/null || true; cd $B
python3 gen.py coleco tables.c $CLK $SMALL; [ -z "$SLOWER" ] || sed -i 's/^\tnop$/\tnop\n\tnop/' start.z80   # a processor of 4 MHz has to wait longer for the picture chip
sdasz80 -o start.rel start.z80
F="-mz80 --opt-code-speed --max-allocs-per-node 3000 --disable-warning 85 --disable-warning 110 --disable-warning 126 --disable-warning 158 --disable-warning 154 $FLAGS"
R=; for f in game tables extra; do [ -f $f.c ] || continue; sdcc $F "$@" -c $f.c -o $f.rel & R="$R $f.rel"; done; wait
sdcc -mz80 --no-std-crt0 --code-loc $CODE --data-loc $RAM start.rel $R -o game.ihx
python3 pack.py game.ihx "$O"; grep -E "^ .*(l__DATA|l__BSS|s__BSS|s__DATA)" game.map | head -4; cd /; rm -r $B
