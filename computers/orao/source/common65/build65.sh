#!/bin/bash
# build65.sh : builds small.c for a computer with a 6502. Called by build.sh with O (the file) and HIGH (more than 32 blocks). Needs cc65
set -e
C=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); T=$(mktemp -d); K=$C/../common; [ -f $C/small.c ] && K=$C
cp $K/small.c $K/statics.py $K/letters.py $K/letters8.py $C/* "$T"/ 2>/dev/null || true; cp ./*.* "$T"/ 2>/dev/null || true; cd "$T"
if [ -f letters6.py ]; then python3 letters6.py > letters.h; else python3 letters8.py > letters.h; fi; python3 statics.py small.c > s2.c; mv s2.c small.c
for f in small plat; do cc65 -t none -Dnear=near_ -Or -Cl "$@" $f.c -o $f.s2; ca65 $f.s2 -o $f.o; done
for f in start draw65; do ca65 -DHIGH_=$HIGH $f.s -o $f.o; done
ld65 -Ln g.lbl -C link.cfg -m g.map -o g.bin start.o small.o plat.o draw65.o none.lib
python3 pack.py "$O"; [ -n "$MAP" ] && { sed 's/^al //; s/ \._/ _/' g.lbl; cat g.map; } > "$MAP"; cd /; rm -r "$T"
