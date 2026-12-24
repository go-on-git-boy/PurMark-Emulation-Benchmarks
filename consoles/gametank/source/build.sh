#!/bin/bash
# build.sh OUT.gtr [-DPART=n] [-DTIME] : needs cc65, python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
python3 gen.py tables.s names.h
cc65 -t none --cpu 65C02 -Oirs --static-locals "$@" game.c -o game.s 2>&1 | grep -v Warning: || true; for f in fast game tables; do ca65 -t none --cpu 65C02 $f.s -o $f.o 2>&1 | grep -v Warning: || true; done
ld65 ${MAPF:+-Ln $MAPF} -C gt.cfg -m map.txt fast.o game.o tables.o none.lib -o rom.bin; grep -A9 "^Segment list" map.txt
cp rom.bin "$O"; cd /; rm -r $B
