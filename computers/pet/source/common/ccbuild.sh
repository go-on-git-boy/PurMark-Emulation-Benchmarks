#!/bin/bash
# ccbuild.sh : builds the game for a computer with a 6502. Called by build.sh with OUT, GEN (sizes for gen.py)
set -e   # LAB=-g with MAP=file: also writes the names of all places, for prof65
C=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); T=$(mktemp -d); cp $C/* ./* "$T"/ 2>/dev/null || true; cd "$T"
python3 gen.py $GEN > data.c
for f in game data draw6502 music plat; do cc65 $LAB -t none -Or -Cl "$@" $f.c -o $f.s2; ca65 $LAB $f.s2 -o $f.o; done
for f in start m6502 tick6502; do ca65 $LAB $f.s -o $f.o; done
ld65 ${LAB:+-Ln "$MAP.l"} -C link.cfg -m g.map -o g.bin start.o game.o data.o draw6502.o music.o plat.o m6502.o tick6502.o none.lib
python3 pack.py g.bin "$O"; [ -n "$MAP" ] && cp g.map "$MAP"; cd /; rm -r "$T"
