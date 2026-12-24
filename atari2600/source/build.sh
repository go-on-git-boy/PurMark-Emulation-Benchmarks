#!/bin/bash
# build.sh OUT.a26 [ca65 options] : needs cc65 (ca65, ld65), python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
python3 gen.py; printf 'MEMORY { Z: start=0, size=$100; R: file=%%O, start=$F000, size=$1000, fill=yes; } SEGMENTS { CODE: load=R, type=ro; ZEROPAGE: load=Z, type=zp; }\n' > b.cfg
CHECK=${CHECK:-$(cat check.txt)}
for b in 0 1 2 3; do ca65 -D EXPECT=\$$CHECK "$@" -l b$b.lst b$b.s -o b$b.o; ld65 -C b.cfg b$b.o -o b$b.bin; done
cat b0.bin b1.bin b2.bin b3.bin > "$O"; [ $(stat -c %s "$O") = 16384 ] ; [ -z "$LST" ] || cp *.lst $LST/; cd /; rm -r $B
