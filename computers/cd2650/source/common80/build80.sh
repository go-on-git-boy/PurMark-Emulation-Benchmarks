#!/bin/bash
# build80.sh : builds small.c for a computer with an 8080. Called by build.sh with O (the file) and HIGH. Needs z88dk 2.4 (Z88DK = its folder, or zcc in the PATH)
set -e
C=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); T=$(mktemp -d); K=$C/../common; [ -f $C/small.c ] && K=$C
cp $K/small.c $K/statics.py $K/letters.py $K/letters8.py $C/draw80.* $C/cells.asm $C/quads.asm $C/queue.asm $K/term.h "$T"/ 2>/dev/null || true; cp ./*.* "$T"/ 2>/dev/null || true; cd "$T"
export ZCCCFG=${ZCCCFG:-${Z88DK:-/tmp/nixz88dk}/share/z88dk/lib/config} PATH=$PATH:${Z88DK:-/tmp/nixz88dk}/bin
if [ -f letters6.py ]; then python3 letters6.py > letters.h; else python3 letters8.py > letters.h; fi; python3 statics.py small.c > s2.c; mv s2.c small.c
cat order.asm start.asm > first.asm
for f in small plat; do zcc +test -clib=8080 -O3 -Cc--opt-code-speed "$@" -c $f.c -o $f.o & P="$P $!"; done; for p in $P; do wait $p; done
cp $ZCCCFG/../clibs/8080_crt0.lib $ZCCCFG/../clibs/8080_clib.lib .
z88dk-z80asm -b -m -m8080 -DHIGH_=$HIGH $AFLAGS -l8080_crt0 -o=g.bin first.asm draw80.asm $EXTRA small.o plat.o
python3 pack.py "$O"; [ -n "$MAP" ] && cp g.symbols "$MAP"; [ -n "$LST" ] && cp -r "$T" "$LST"; cd /; rm -r "$T"
