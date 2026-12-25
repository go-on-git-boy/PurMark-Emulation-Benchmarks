#!/bin/bash
# zbuild.sh : builds the game for a computer with a Z80. Called by build.sh with OUT, CODE (first address of the program), DATA, GEN (sizes for gen.py), EXTRA
set -e
C=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); T=$(mktemp -d); cp $C/* ./* "$T"/ 2>/dev/null || true; [ -n "$LZ" ] && cp $LZ/*.[cs] "$T"/; cd "$T"
python3 gen.py $GEN > data.c; python3 letters8.py > letters.h
M="-mz80 --max-allocs-per-node ${ALLOC:-3000} ${OPT:---opt-code-speed} --std-sdcc99 -I. --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 126 --disable-warning 84 --disable-warning 94"
[ -n "$STATICS" ] && python3 statics.py game.c > game2.c && mv game2.c game.c
for f in start z80; do sdasz80 -o $f.rel $f.s; done
for f in game data draw1z music plat notes; do [ -f $f.c ] || continue; [ -n "$SKIP" ] && [[ " $SKIP " == *" $f "* ]] && continue; sdcc $M "$@" -c $f.c -o $f.rel & done; wait
R=; for f in start game data draw1z music plat notes z80; do [ -f $f.rel ] && R="$R $f.rel"; done
sdcc -mz80 --no-std-crt0 --code-loc $CODE --data-loc $DATA $R -o g.ihx
python3 pack.py g.ihx "$O"; [ -n "$MAP" ] && cp g.map "$MAP"; cd /; rm -r "$T"
