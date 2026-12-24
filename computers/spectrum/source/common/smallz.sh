#!/bin/bash
# smallz.sh : builds small.c for a computer with a Z80. Called by build.sh with OUT and CODE (first address of the program)
set -e
C=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); T=$(mktemp -d); cp $C/small.c $C/statics.py $C/noix.py $C/small80.s "$T"/; cp ./* "$T"/ 2>/dev/null || true; cd "$T"
M="-mz80 --max-allocs-per-node ${ALLOC:-20000} --opt-code-size --std-sdcc99 -I. --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 126 --disable-warning 84 --disable-warning 94"
[ -n "$STATICS" ] && python3 statics.py small.c > s2.c && mv s2.c small.c
sdasz80 -o start.rel start.s; [ -f small.inc ] && sdasz80 -o small80.rel small80.s; [ -f tiny80.s ] && sdasz80 -o tiny80.rel tiny80.s; for f in small plat; do { sdcc $M $OPT "$@" -S $f.c -o $f.asm; [ -n "$NOIX" ] && python3 noix.py $f.asm > n.$f && mv n.$f $f.asm; sdasz80 -plosgffw $f.rel $f.asm; } & done; wait
sdcc -mz80 --no-std-crt0 --code-loc $CODE ${DATA:+--data-loc $DATA} start.rel $([ -f small.inc ] && echo small80.rel) $([ -f tiny80.s ] && echo tiny80.rel) small.rel plat.rel -o g.ihx
[ -n "$LST" ] && cat small.asm plat.asm > "$LST"
[ -n "$MAP" ] && cp g.map "$MAP"; python3 pack.py g.ihx "$O"; cd /; rm -r "$T"
