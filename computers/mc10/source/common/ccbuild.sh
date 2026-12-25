#!/bin/bash
# ccbuild.sh : builds the game for a computer with a 6502. Called by build.sh with OUT, GEN (sizes for gen.py)
set -e
C=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); T=$(mktemp -d); cp $C/* ./* "$T"/ 2>/dev/null || true; cd "$T"
python3 gen.py $GEN > data.c
for f in game data draw6502 music plat; do cc65 -t none -Or -Cl $([[ " $INRAM " != *" $f "* ]] || echo --code-name RAMCODE) "$@" $f.c -o $f.s2; ca65 $f.s2 -o $f.o; done
for f in start m6502 tick6502; do ca65 $f.s -o $f.o; done
ld65 -Ln g.lbl -C link.cfg -m g.map -o g.bin start.o game.o data.o draw6502.o music.o plat.o m6502.o tick6502.o none.lib
python3 pack.py g.bin "$O"; [ -n "$MAP" ] && { sed 's/^al //; s/ \._/ _/' g.lbl; cat g.map; } > "$MAP"; cd /; rm -r "$T"
