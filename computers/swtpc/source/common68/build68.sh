#!/bin/bash
# build68.sh : builds small.c for a computer with a 6800, 6801 or 6803. Called by build.sh with O (the file), CPU, HIGH, BASE, ZP. Needs CC6303 (github.com/zu2/cc6303) in /opt/cc68 and the Fuzix-Bintools in /opt/fcc
set -e
C=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); T=$(mktemp -d); K=$C/../common; [ -f $C/small.c ] && K=$C
cp $K/small.c $K/statics.py $K/letters.py $K/letters8.py $K/term.h $C/* "$T"/ 2>/dev/null || true; cp ./*.* "$T"/ 2>/dev/null || true; cd "$T"
export PATH=/opt/cc68/bin:/opt/fcc/bin:$PATH
if [ -f letters6.py ]; then python3 letters6.py > letters.h; else python3 letters8.py > letters.h; fi; python3 statics.py small.c > s2.c; mv s2.c small.c
sed -i "s/HIGH_/$HIGH/g" draw68.s
for f in small plat; do cc68 -m$CPU -Dnear=near_ -O -Oi "$@" -c $f.c; done
for f in tables draw68 start ${EXTRA%.s}; do sed -i "s/;.*//; s/setcpu 6800/setcpu $CPU/" $f.s; as6800 -o $f.o $f.s; done
ld6800 -b -C 0x$BASE -Z 0x$ZP -m g.map -o g.bin tables.o start.o draw68.o ${EXTRA/%.s/.o} small.o plat.o $( [ $CPU = 6803 ] && echo /opt/cc68/lib/lib6803.a ) /opt/cc68/lib/lib6800.a
python3 pack.py "$O"; [ -n "$MAP" ] && cp g.symbols "$MAP"; [ -n "$LST" ] && cp -r "$T" "$LST"; cd /; rm -r "$T"
